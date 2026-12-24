// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;
use sha2::{Digest, Sha256};
use std::collections::VecDeque;

const TRUSTED_HOMEPAGE_CAPACITY: usize = 64;

/// Decode one hexadecimal digit without interpreting UTF-8.
fn homepage_hex_digit(value: u8) -> Option<u8> {
    match value {
        b'0'..=b'9' => Some(value - b'0'),
        b'a'..=b'f' => Some(value - b'a' + 10),
        b'A'..=b'F' => Some(value - b'A' + 10),
        _ => None,
    }
}

/// Match urllib.parse.unquote_to_bytes semantics:
/// decode valid escapes once, preserve malformed escapes and plus signs.
fn homepage_payload_digest(payload: &[u8]) -> [u8; 32] {
    let mut hasher = Sha256::new();
    let mut i = 0;
    let mut start = 0;

    while i < payload.len() {
        if payload[i] == b'%'
            && i + 2 < payload.len()
            && let (Some(high), Some(low)) = (
                homepage_hex_digit(payload[i + 1]),
                homepage_hex_digit(payload[i + 2]),
            )
        {
            hasher.update(&payload[start..i]);
            hasher.update([(high << 4) | low]);
            i += 3;
            start = i;
        } else {
            i += 1;
        }
    }

    hasher.update(&payload[start..]);
    hasher.finalize().into()
}

const LOCKDOWN_SECONDS: f64 = 120.0;
const PANIC_SECONDS: f64 = 300.0;

#[derive(Clone)]
struct SecurityEvent {
    url: String,
    timestamp: f64,
    datetime: String,
    threats: Vec<String>,
    risk: String,
    upgrade: Option<String>,
}

impl SecurityEvent {
    fn as_dict<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, pyo3::types::PyDict>> {
        use pyo3::types::PyDictMethods;
        let d = pyo3::types::PyDict::new(py);
        d.set_item("url", &self.url)?;
        d.set_item("timestamp", self.timestamp)?;
        d.set_item("datetime", &self.datetime)?;
        d.set_item("threats", &self.threats)?;
        d.set_item("risk_level", &self.risk)?;
        if let Some(upgrade) = &self.upgrade {
            d.set_item("upgrade_to", upgrade)?;
        }
        Ok(d)
    }
}

#[pyclass]
#[derive(Default)]
pub struct NativeSentinelState {
    #[pyo3(get, set)]
    tracker_hits: u64,
    #[pyo3(get, set)]
    suspicious_hits: u64,
    #[pyo3(get, set)]
    malware_hits: u64,
    #[pyo3(get, set)]
    exploit_attempts: u64,
    #[pyo3(get, set)]
    fingerprint_attempts: u64,
    #[pyo3(get, set)]
    intrusion_attempts: u64,
    #[pyo3(get, set)]
    http_blocks_attempts: u64,
    #[pyo3(get, set)]
    lockdown_active: bool,
    #[pyo3(get, set)]
    panic_mode_active: bool,
    #[pyo3(get, set)]
    lockdown_triggered_at: Option<f64>,
    #[pyo3(get, set)]
    panic_triggered_at: Option<f64>,
    trusted_homepages: VecDeque<[u8; 32]>,
    critical_events: VecDeque<f64>,
    events: VecDeque<SecurityEvent>,
    domains: std::collections::HashMap<String, u64>,
}

#[pymethods]
impl NativeSentinelState {
    #[new]
    fn new() -> Self {
        Self::default()
    }

    fn record_critical(
        &mut self,
        now: f64,
        window: f64,
        lockdown: usize,
        panic: usize,
    ) -> (bool, bool) {
        if self.critical_events.len() == 20 {
            self.critical_events.pop_front();
        }
        self.critical_events.push_back(now);
        let count = self
            .critical_events
            .iter()
            .filter(|&&t| now - t < window)
            .count();
        let engaged = count >= lockdown && !self.lockdown_active;
        if engaged {
            self.lockdown_active = true;
            self.lockdown_triggered_at = Some(now);
        }
        (engaged, count >= panic)
    }

    fn request_block_mode(&self) -> u8 {
        if self.panic_mode_active {
            2
        } else if self.lockdown_active {
            1
        } else {
            0
        }
    }

    fn engage_panic(&mut self, now: f64) -> bool {
        if self.panic_mode_active {
            return false;
        }
        self.panic_mode_active = true;
        self.lockdown_active = true;
        self.panic_triggered_at = Some(now);
        true
    }

    fn reset_lockdown_state(&mut self, authorized: bool) -> bool {
        if !authorized {
            return false;
        }
        self.lockdown_active = false;
        self.lockdown_triggered_at = None;
        true
    }

    fn reset_panic_state(&mut self, authorized: bool) -> bool {
        if !authorized {
            return false;
        }
        self.lockdown_active = false;
        self.panic_mode_active = false;
        self.lockdown_triggered_at = None;
        self.panic_triggered_at = None;
        self.critical_events.clear();
        true
    }

    fn security_remaining_seconds(&self, now: f64) -> u64 {
        let (started, duration) = if self.panic_mode_active {
            (self.panic_triggered_at, PANIC_SECONDS)
        } else if self.lockdown_active {
            (self.lockdown_triggered_at, LOCKDOWN_SECONDS)
        } else {
            return 0;
        };
        started.map_or(0, |t| {
            (duration - (now - t)).clamp(0.0, duration).ceil() as u64
        })
    }

    fn expire_security_state(&mut self, now: f64) -> (bool, bool) {
        let lockdown = self.lockdown_active
            && !self.panic_mode_active
            && self
                .lockdown_triggered_at
                .is_some_and(|t| t != 0.0 && now - t >= LOCKDOWN_SECONDS);
        if lockdown {
            self.lockdown_active = false;
            self.lockdown_triggered_at = None;
            self.critical_events.clear();
        }
        let panic = self.panic_mode_active
            && self
                .panic_triggered_at
                .is_some_and(|t| t != 0.0 && now - t >= PANIC_SECONDS);
        if panic {
            self.reset_panic_state(true);
        }
        (lockdown, panic)
    }

    fn clear_critical(&mut self) {
        self.critical_events.clear();
    }

    #[pyo3(signature = (url, timestamp, datetime, threats, risk, upgrade=None))]
    fn record_event(
        &mut self,
        url: String,
        timestamp: f64,
        datetime: String,
        threats: Vec<String>,
        risk: String,
        upgrade: Option<String>,
    ) {
        if self.events.len() == 500 {
            self.events.pop_front();
        }
        self.events.push_back(SecurityEvent {
            url,
            timestamp,
            datetime,
            threats,
            risk,
            upgrade,
        });
    }

    fn statistics<'py>(
        &self,
        py: Python<'py>,
        uptime: f64,
        threshold: u64,
        fingerprint_apis: &Bound<'py, pyo3::types::PyDict>,
    ) -> PyResult<Bound<'py, pyo3::types::PyDict>> {
        use pyo3::types::{PyDict, PyDictMethods};
        let result = PyDict::new(py);
        let lockdown = PyDict::new(py);
        lockdown.set_item("active", self.lockdown_active)?;
        lockdown.set_item("threshold", threshold)?;
        lockdown.set_item("triggered_at", self.lockdown_triggered_at)?;
        let threats = PyDict::new(py);
        threats.set_item("trackers", self.tracker_hits)?;
        threats.set_item("suspicious", self.suspicious_hits)?;
        threats.set_item("malware", self.malware_hits)?;
        threats.set_item("exploits", self.exploit_attempts)?;
        threats.set_item("intrusions", self.intrusion_attempts)?;
        threats.set_item("fingerprinting", self.fingerprint_attempts)?;
        threats.set_item("http_blocks", self.http_blocks_attempts)?;
        let panic = PyDict::new(py);
        panic.set_item("active", self.panic_mode_active)?;
        panic.set_item("triggered_at", self.panic_triggered_at)?;
        result.set_item("uptime_seconds", uptime)?;
        result.set_item("total_events", self.event_count())?;
        result.set_item("unique_domains", self.unique_domain_count())?;
        result.set_item("threat_score", self.threat_score())?;
        result.set_item("lockdown", lockdown)?;
        result.set_item("threats", threats)?;
        result.set_item("fingerprinting_apis", fingerprint_apis.copy()?)?;
        result.set_item("recent_threats", self.recent_threats(py)?)?;
        result.set_item("panic", panic)?;
        Ok(result)
    }

    fn event_count(&self) -> usize {
        self.events.len()
    }

    fn clear_events(&mut self) {
        self.events.clear();
    }

    fn event_snapshot<'py>(
        &self,
        py: Python<'py>,
    ) -> PyResult<Vec<Bound<'py, pyo3::types::PyDict>>> {
        self.events.iter().map(|event| event.as_dict(py)).collect()
    }

    fn recent_threats<'py>(
        &self,
        py: Python<'py>,
    ) -> PyResult<Vec<Bound<'py, pyo3::types::PyDict>>> {
        self.events
            .iter()
            .skip(self.events.len().saturating_sub(10))
            .filter(|event| matches!(event.risk.as_str(), "high" | "critical"))
            .map(|event| event.as_dict(py))
            .collect()
    }

    fn event_urls(&self) -> Vec<String> {
        self.events.iter().map(|event| event.url.clone()).collect()
    }

    fn domain_report<'py>(
        &self,
        py: Python<'py>,
        domains: Vec<String>,
    ) -> PyResult<Vec<(String, Bound<'py, pyo3::types::PyDict>)>> {
        use pyo3::types::PyDictMethods;
        if domains.len() != self.events.len() {
            return Err(pyo3::exceptions::PyValueError::new_err(
                "domain count mismatch",
            ));
        }
        let mut rows: Vec<(String, [u64; 5], usize)> = Vec::new();
        let mut index = std::collections::HashMap::new();
        for (domain, event) in domains.into_iter().zip(&self.events) {
            let i = *index.entry(domain.clone()).or_insert_with(|| {
                rows.push((domain, [0; 5], 0));
                rows.len() - 1
            });
            let (_, counts, risk) = &mut rows[i];
            for threat in &event.threats {
                let category = if threat.contains("TRACKER") {
                    Some(0)
                } else if threat.contains("FINGERPRINT") {
                    Some(1)
                } else if threat.contains("MALWARE") || threat.contains("EXPLOIT") {
                    Some(2)
                } else if threat.contains("INTRUSION") || threat.contains("TOOL") {
                    Some(3)
                } else if threat.contains("HTTP_AUTO_UPGRADE") {
                    Some(4)
                } else {
                    None
                };
                if let Some(j) = category {
                    counts[j] += 1;
                }
            }
            *risk = (*risk).max(match event.risk.as_str() {
                "critical" => 3,
                "high" => 2,
                "medium" => 1,
                _ => 0,
            });
        }
        rows.sort_by_key(|row| std::cmp::Reverse(row.1.iter().sum::<u64>()));
        rows.into_iter()
            .map(|(domain, counts, risk)| {
                let d = pyo3::types::PyDict::new(py);
                for (key, count) in [
                    "trackers",
                    "fingerprinting",
                    "malware",
                    "intrusions",
                    "http_blocks",
                ]
                .into_iter()
                .zip(counts)
                {
                    d.set_item(key, count)?;
                }
                d.set_item("risk_level", ["low", "medium", "high", "critical"][risk])?;
                Ok((domain, d))
            })
            .collect()
    }

    fn observe_domain(&mut self, domain: &str) -> bool {
        if domain.is_empty() {
            return false;
        }
        let count = self.domains.entry(domain.to_owned()).or_default();
        let seen = *count > 0;
        *count = count.saturating_add(1);
        seen
    }

    fn unique_domain_count(&self) -> usize {
        self.domains.len()
    }

    fn classify_intrusion(
        &mut self,
        matches: Vec<(String, String)>,
        tools: Vec<String>,
        regex_hits: Vec<String>,
        domain: &str,
        bad_domains: Vec<String>,
        tlds: Vec<String>,
    ) -> (Vec<String>, String) {
        let mut threats = Vec::new();
        let mut risk = "low".to_owned();
        for (key, pat) in matches {
            self.intrusion_attempts += 1;
            threats.push(format!("INTRUSION:{}:{pat}", key.to_uppercase()));
            if self.intrusion_attempts >= 3 {
                risk = "critical".into();
                self.intrusion_attempts = 0;
            }
            if matches!(
                key.as_str(),
                "sql_injection" | "path_traversal" | "command_injection" | "exfil"
            ) {
                risk = "critical".into();
            } else if matches!(key.as_str(), "xss" | "phishing" | "malware" | "exploit")
                && risk == "low"
            {
                risk = "high".into();
            }
        }
        for tool in tools {
            self.intrusion_attempts += 1;
            threats.push(format!("TOOL:{}", tool.to_uppercase()));
            risk = "critical".into();
        }
        for hit in regex_hits {
            threats.push(format!("INTRUSION-REGEX:{hit}"));
            if hit == "critical" || risk == "low" {
                risk = hit;
            }
        }
        if !domain.is_empty() {
            for bad in bad_domains {
                if domain == bad || domain.ends_with(&format!(".{bad}")) {
                    threats.push(format!("HIGH_RISK_DOMAIN:{bad}"));
                    if risk == "low" {
                        risk = "medium".into();
                    }
                }
            }
            if tlds.iter().any(|tld| domain.ends_with(tld)) {
                threats.push("HIGH_RISK_TLD".into());
                if risk == "low" {
                    risk = "medium".into();
                }
            }
        }
        (threats, risk)
    }

    fn classify_passive(
        &mut self,
        flags: (bool, bool, bool, bool),
        fingerprints: Vec<String>,
        tracker_burst: usize,
        mut risk: String,
    ) -> (Vec<String>, String) {
        let (malware, exploit, phishing, tracker) = flags;
        let mut threats = Vec::new();
        if malware {
            self.malware_hits += 1;
            threats.push("MALWARE".into());
            risk = "critical".into();
        }
        if exploit {
            self.exploit_attempts += 1;
            threats.push("EXPLOIT".into());
            risk = "critical".into();
        }
        if phishing {
            self.suspicious_hits += 1;
            threats.push("PHISHING".into());
            if matches!(risk.as_str(), "low" | "medium") {
                risk = "high".into();
            }
        }
        if tracker {
            self.tracker_hits += 1;
            if tracker_burst > 25 {
                threats.push("TRACKER_STORM".into());
                risk = "high".into();
            }
            threats.push("TRACKER".into());
            if risk == "low" {
                risk = "medium".into();
            }
        }
        for key in fingerprints {
            self.fingerprint_attempts += 1;
            threats.push(format!("FINGERPRINT:{key}"));
            if risk == "low" {
                risk = "medium".into();
            }
        }
        (threats, risk)
    }

    fn classify_anomaly(
        &self,
        counts: (usize, usize),
        thresholds: (usize, usize),
        exempt: bool,
        mut risk: String,
    ) -> (Vec<String>, String) {
        let (requests, redirects) = counts;
        let (burst, flood) = thresholds;
        let mut threats = Vec::new();
        if requests > burst && !exempt {
            threats.push("ANOMALY:burst".into());
            if matches!(risk.as_str(), "low" | "medium") {
                risk = "high".into();
            }
        }
        if requests > flood && !exempt {
            threats.push("ANOMALY:REQUEST_FLOOD".into());
            risk = "critical".into();
        }
        if redirects > 7 {
            threats.push("ANOMALY:redirect_loop".into());
            if matches!(risk.as_str(), "low" | "medium") {
                risk = "high".into();
            }
        }
        (threats, risk)
    }

    /// Evaluate ordered intrusion indicators and update native counters.
    #[allow(clippy::too_many_arguments)]
    fn evaluate_intrusion(
        &mut self,
        focus: &str,
        tool_focus: &str,
        domain: &str,
        patterns: Vec<(String, Vec<String>)>,
        tools: Vec<String>,
        bad_domains: Vec<String>,
        tlds: Vec<String>,
    ) -> (Vec<String>, String) {
        let (matches, tools, regex_hits) =
            crate::miniai::sentinel_intrusion_hits(focus, tool_focus, patterns, tools);

        self.classify_intrusion(
            matches,
            tools,
            regex_hits.into_iter().map(str::to_owned).collect(),
            domain,
            bad_domains,
            tlds,
        )
    }

    /// Apply the existing critical-event eligibility rule.
    fn critical_event_eligible(&self, risk: &str, threats: Vec<String>) -> bool {
        risk == "critical"
            && threats.iter().any(|threat| {
                let upper = threat.to_uppercase();
                ["INTRUSION", "MALWARE", "EXPLOIT", "TOOL"]
                    .iter()
                    .any(|keyword| upper.contains(keyword))
            })
    }

    /// Preserve trusted CDN and static asset anomaly exemptions.
    fn anomaly_exempt(
        &self,
        domain: &str,
        path: &str,
        trusted_domains: Vec<String>,
        static_extensions: Vec<String>,
    ) -> bool {
        trusted_domains
            .iter()
            .any(|candidate| crate::miniai::sentinel_domain_matches(domain, candidate))
            || static_extensions.iter().any(|ext| path.ends_with(ext))
    }

    /// Register an exact UTF-8 homepage digest.
    /// Duplicate registrations do not refresh FIFO position.
    fn register_homepage(&mut self, html: &str) {
        let digest: [u8; 32] = Sha256::digest(html.as_bytes()).into();

        if self.trusted_homepages.contains(&digest) {
            return;
        }

        if self.trusted_homepages.len() >= TRUSTED_HOMEPAGE_CAPACITY {
            self.trusted_homepages.pop_front();
        }

        self.trusted_homepages.push_back(digest);
    }

    /// Authenticate only the existing exact data URL format.
    fn is_trusted_homepage(&self, encoded_url: &[u8]) -> bool {
        let Some(separator) = encoded_url.iter().position(|&value| value == b',') else {
            return false;
        };

        let header = &encoded_url[..separator];

        if !header.eq_ignore_ascii_case(b"data:text/html;charset=utf-8") {
            return false;
        }

        let payload = &encoded_url[separator + 1..];
        let digest = homepage_payload_digest(payload);

        self.trusted_homepages.contains(&digest)
    }

    /// Render the existing MiniAI threat report in Rust.
    fn threat_report<'py>(
        &self,
        py: Python<'py>,
        uptime: f64,
        fingerprint_apis: &Bound<'py, pyo3::types::PyDict>,
        domains: Vec<String>,
    ) -> PyResult<String> {
        use pyo3::types::PyDictMethods;
        use std::fmt::Write;

        let status = if self.panic_mode_active {
            "🚨 PANIC"
        } else if self.lockdown_active {
            "🔴 LOCKDOWN"
        } else {
            "🟢 STANDBY"
        };

        let fingerprint = |key: &str| -> PyResult<u64> {
            fingerprint_apis
                .get_item(key)?
                .ok_or_else(|| pyo3::exceptions::PyKeyError::new_err(key.to_owned()))?
                .extract()
        };

        let rows = self.domain_report(py, domains)?;

        let mut report = format!(
            concat!(
                "\n",
                "╔══════════════════════════════════════════════════════════╗\n",
                "║         DARKELF MiniAI - THREAT REPORT                   ║\n",
                "╚══════════════════════════════════════════════════════════╝\n",
                "Session Uptime:     {:.1} min\n",
                "Total Events:       {}\n",
                "Unique Domains:     {}\n",
                "Lockdown Status:    {}\n",
                "THREAT SUMMARY:\n",
                "├─ Trackers:        {}\n",
                "├─ Suspicious:      {}\n",
                "├─ Malware:         {}\n",
                "├─ Exploits:        {}\n",
                "├─ Intrusions:      {}\n",
                "├─ HTTP Blocks:     {}\n",
                "└─ Fingerprinting:  {}\n",
                "FINGERPRINTING DEFENSE STATUS:\n",
                "├─ Canvas:          {} attempts → NOISE\n",
                "├─ WebGL:           {} attempts → SPOOFED\n",
                "├─ Audio:           {} attempts → ZEROED\n",
                "├─ Font:            {} attempts → HIDDEN\n",
                "├─ Battery:         {} attempts → SPOOFED\n",
                "├─ Geolocation:     {} attempts → BLOCKED\n",
                "├─ Media Devices:   {} attempts → EMPTY\n",
                "└─ WebRTC:          {} attempts → DISABLED\n",
                "TOP 10 THREAT DOMAINS:\n",
            ),
            uptime / 60.0,
            self.event_count(),
            self.unique_domain_count(),
            status,
            self.tracker_hits,
            self.suspicious_hits,
            self.malware_hits,
            self.exploit_attempts,
            self.intrusion_attempts,
            self.http_blocks_attempts,
            self.fingerprint_attempts,
            fingerprint("canvas")?,
            fingerprint("webgl")?,
            fingerprint("audio")?,
            fingerprint("font")?,
            fingerprint("battery")?,
            fingerprint("geolocation")?,
            fingerprint("media_devices")?,
            fingerprint("webrtc")?,
        );

        for (index, (domain, threats)) in rows.into_iter().take(10).enumerate() {
            let count = |key: &str| -> PyResult<u64> {
                threats
                    .get_item(key)?
                    .ok_or_else(|| pyo3::exceptions::PyKeyError::new_err(key.to_owned()))?
                    .extract()
            };

            let trackers = count("trackers")?;
            let fingerprints = count("fingerprinting")?;
            let malware = count("malware")?;
            let intrusions = count("intrusions")?;
            let http = count("http_blocks")?;

            let risk: String = threats
                .get_item("risk_level")?
                .ok_or_else(|| pyo3::exceptions::PyKeyError::new_err("risk_level"))?
                .extract()?;

            let color = match risk.as_str() {
                "critical" => "🔴",
                "high" => "🟠",
                "medium" => "🟡",
                _ => "⚪",
            };

            let short_domain: String = domain.chars().take(45).collect();

            let icon = |value: u64, active: &'static str| {
                if value > 0 { active } else { "⚪" }
            };

            write!(
                report,
                concat!(
                    "\n{:2}. {} {:<45}\n",
                    "    Track: {} {:2}",
                    " | FP: {} {:2}",
                    " | Mal: {} {:2}",
                    " | Intru: {} {:2}",
                    " | HTTP: {} {:2}",
                ),
                index + 1,
                color,
                short_domain,
                icon(trackers, "🔴"),
                trackers,
                icon(fingerprints, "🟡"),
                fingerprints,
                icon(malware, "🚨"),
                malware,
                icon(intrusions, "⛔"),
                intrusions,
                icon(http, "🔒"),
                http,
            )
            .expect("writing to String cannot fail");
        }

        let recent: Vec<&SecurityEvent> = self
            .events
            .iter()
            .skip(self.events.len().saturating_sub(10))
            .filter(|event| matches!(event.risk.as_str(), "high" | "critical"))
            .collect();

        write!(report, "\n\nRECENT HIGH-RISK EVENTS: {}", recent.len())
            .expect("writing to String cannot fail");

        for event in recent.iter().skip(recent.len().saturating_sub(5)) {
            let indicators = event
                .threats
                .iter()
                .take(2)
                .map(String::as_str)
                .collect::<Vec<_>>()
                .join(", ");

            write!(
                report,
                "\n  • {} | {} | {}",
                event.datetime,
                event.risk.to_uppercase(),
                indicators,
            )
            .expect("writing to String cannot fail");
        }

        report.push('\n');
        report.push_str(&"=".repeat(62));

        if self.panic_mode_active {
            report.push_str("\n  🚨 PANIC MODE ACTIVE - Browser compromised state");
        } else if self.lockdown_active {
            report.push_str("\n  🔴 LOCKDOWN ACTIVE - All requests blocked");
        } else {
            report.push_str("\n  ✅ No fingerprint leaks. All tracker attempts defended.");
        }

        report.push('\n');
        report.push_str(&"=".repeat(62));

        Ok(report)
    }

    /// Record an HTTP upgrade using existing replacement semantics.
    fn record_http_upgrade(&mut self, url: &str, timestamp: f64, datetime: String) -> String {
        let upgraded = url.replacen("http://", "https://", 1);

        self.http_blocks_attempts += 1;

        self.record_event(
            url.to_owned(),
            timestamp,
            datetime,
            vec!["HTTP_AUTO_UPGRADE".into()],
            "medium".into(),
            Some(upgraded.clone()),
        );

        upgraded
    }

    /// Record events before evaluating critical security decisions.
    #[allow(clippy::too_many_arguments)]
    fn record_network_event(
        &mut self,
        url: String,
        timestamp: f64,
        datetime: String,
        threats: Vec<String>,
        risk: String,
        window: f64,
        lockdown: usize,
        panic: usize,
    ) -> (bool, bool, bool) {
        self.record_event(
            url,
            timestamp,
            datetime,
            threats.clone(),
            risk.clone(),
            None,
        );

        let eligible = self.critical_event_eligible(&risk, threats);

        if !eligible {
            return (false, false, false);
        }

        let (engaged, panic_required) = self.record_critical(timestamp, window, lockdown, panic);

        (true, engaged, panic_required)
    }

    /// Clear event history only after authorized lockdown reset.
    fn reset_lockdown_and_events(&mut self, authorized: bool) -> bool {
        if !self.reset_lockdown_state(authorized) {
            return false;
        }

        self.clear_events();

        true
    }

    fn threat_score(&self) -> u64 {
        self.tracker_hits
            + self.suspicious_hits
            + self.fingerprint_attempts * 2
            + self.intrusion_attempts * 4
            + self.malware_hits * 6
            + self.exploit_attempts * 6
            + self.http_blocks_attempts
    }
}
