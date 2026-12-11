use pyo3::prelude::*;
use std::collections::VecDeque;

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
    critical_events: VecDeque<f64>,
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

    fn clear_critical(&mut self) {
        self.critical_events.clear();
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
