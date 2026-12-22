// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;
use regex::Regex;
use std::sync::LazyLock;
const SUPPLEMENTAL_TRACKER_HOSTS: &[&str] = &[
    "adtago.s3.amazonaws.com",
    "advice-ads.s3.amazonaws.com",
    "analytics.s3.amazonaws.com",
    "analyticsengine.s3.amazonaws.com",
];
const ADBLOCK_TEST_BAIT_FILES: &[&str] =
    &["ads.js", "advertisement.js", "analytics.js", "pagead.js"];
const ADBLOCK_TEST_DOMAINS: &[&str] = &["adblocktester.pages.dev"];
const DECLARATIVE_TRACKER_HOSTS: &[&str] = &[
    "adc3-launch.adcolony.com",
    "adfox.yandex.ru",
    "ads-api.tiktok.com",
    "ads-api.twitter.com",
    "ads-sg.tiktok.com",
    "ads.youtube.com",
    "ads30.adcolony.com",
    "adtech.yahooinc.com",
    "adx.ads.oppomobile.com",
    "an.facebook.com",
    "analytics-sg.tiktok.com",
    "analytics.google.com",
    "analytics.pointdrive.linkedin.com",
    "analytics.query.yahoo.com",
    "analytics.yahoo.com",
    "api.ad.xiaomi.com",
    "api.bugsnag.com",
    "api.luckyorange.com",
    "api.mouseflow.com",
    "app.bugsnag.com",
    "app.getsentry.com",
    "appmetrica.yandex.ru",
    "bdapi-ads.realmemobile.com",
    "bdapi-in-ads.realmemobile.com",
    "books-analytics-events.apple.com",
    "browser.sentry-cdn.com",
    "business-api.tiktok.com",
    "cdn.luckyorange.com",
    "cdn.mouseflow.com",
    "ck.ads.oppomobile.com",
    "claritybt.freshmarketer.com",
    "click.googleanalytics.com",
    "cs.luckyorange.net",
    "data.ads.oppomobile.com",
    "data.mistat.india.xiaomi.com",
    "data.mistat.rus.xiaomi.com",
    "data.mistat.xiaomi.com",
    "events.reddit.com",
    "events.redditmedia.com",
    "events3alt.adcolony.com",
    "freshmarketer.com",
    "fwtracks.freshmarketer.com",
    "gemini.yahoo.com",
    "geo.yahoo.com",
    "grs.hicloud.com",
    "iadsdk.apple.com",
    "iot-eu-logser.realme.com",
    "iot-logser.realme.com",
    "js.sentry-cdn.com",
    "log.fc.yahoo.com",
    "logbak.hicloud.com",
    "logservice.hicloud.com",
    "logservice1.hicloud.com",
    "luckyorange.com",
    "metrics.icloud.com",
    "metrics.mzstatic.com",
    "metrics2.data.hicloud.com",
    "metrika.yandex.ru",
    "mouseflow.com",
    "notes-analytics-events.apple.com",
    "notify.bugsnag.com",
    "partnerads.ysm.yahoo.com",
    "pixel.facebook.com",
    "realtime.luckyorange.com",
    "samsung-com.112.2o7.net",
    "samsungads.com",
    "sdkconfig.ad.intl.xiaomi.com",
    "sdkconfig.ad.xiaomi.com",
    "sessions.bugsnag.com",
    "settings.luckyorange.net",
    "smetrics.samsung.com",
    "tools.mouseflow.com",
    "tracking.rus.miui.com",
    "udcm.yahoo.com",
    "upload.luckyorange.net",
    "w1.luckyorange.com",
    "wd.adcolony.com",
    "weather-analytics-events.apple.com",
];
static AD_NAME: LazyLock<Regex> = LazyLock::new(|| {
    Regex::new(r"(?:^|[_.-])(?:ads?|advertis(?:e|ing|ement)s?|banners?)(?:[_.-]|$)").unwrap()
});
#[pyfunction]
pub fn supplemental_match(
    req_host: &str,
    fp_host: &str,
    req_type: &str,
    request_path: &str,
) -> Option<String> {
    let filename = request_path.rsplit('/').next().unwrap_or("");
    if matches!(req_type, "image" | "xmlhttprequest" | "other" | "object")
        && [".gif", ".png", ".jpg", ".jpeg", ".webp", ".swf"]
            .iter()
            .any(|ext| filename.ends_with(*ext))
        && AD_NAME.is_match(filename)
    {
        let mut segments = request_path.trim_matches('/').rsplit('/');
        segments.next();
        if segments.any(|s| {
            matches!(
                s,
                "ad" | "ads" | "advert" | "advertising" | "advertisements" | "banner" | "banners"
            )
        }) {
            return Some("HIGH_CONFIDENCE_AD_ASSET".into());
        }
    }
    if req_type == "script"
        && matches!(filename, "bugsnag.min.js" | "bugsnag.js")
        && req_host != fp_host
        && !req_host.ends_with(&format!(".{fp_host}"))
    {
        return Some("THIRD_PARTY_BUGSNAG_SDK".into());
    }
    if matches!(req_type, "script" | "xmlhttprequest" | "subdocument")
        && SUPPLEMENTAL_TRACKER_HOSTS.contains(&req_host)
    {
        return Some(format!("SUPPLEMENTAL_TRACKER_HOSTS: {req_host}"));
    }
    if DECLARATIVE_TRACKER_HOSTS.contains(&req_host) {
        return Some(format!("DECLARATIVE_TRACKER_HOST: {req_host}"));
    }
    if req_type == "script"
        && ADBLOCK_TEST_BAIT_FILES.contains(&filename)
        && ADBLOCK_TEST_DOMAINS
            .iter()
            .any(|d| fp_host == *d || fp_host.strip_suffix(*d).is_some_and(|p| p.ends_with('.')))
    {
        return Some(format!("ADBLOCK_TEST_BAIT: {filename}"));
    }
    None
}
