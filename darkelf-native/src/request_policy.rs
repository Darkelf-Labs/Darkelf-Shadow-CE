// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;
const YOUTUBE_SAFE: &[&str] = &[
    "youtube.com",
    "youtu.be",
    "youtubei.googleapis.com",
    "ytimg.com",
    "googlevideo.com",
    "gstatic.com",
    "youtube-nocookie.com",
    "i.ytimg.com",
];
const SAFE_INFRA: &[&str] = &[
    "cloudfront.net",
    "awswaf.com",
    "token.awswaf.com",
    "gstatic.com",
    "googleapis.com",
    "cloudflare.com",
];
const SAFE_DOMAINS: &[&str] = &[
    "bbc.co.uk",
    "bbci.co.uk",
    "github.com",
    "githubusercontent.com",
    "walmart.com",
    "youtube.com",
];
const VIDEO_PLAYER_HOSTS: &[&str] = &["vjs.zencdn.net", "cdn.jsdelivr.net"];
const VIDEO_PLAYER_SCRIPTS: &[&str] = &["video.js", "videojs-contrib-quality-levels.js"];
const TRACKER_SUBDOCUMENT_HOSTS: &[&str] = &["trackersimulator.org", "eviltracker.net"];
const AD_SUBDOCUMENT_HOSTS: &[&str] = &[
    "doubleclick.net",
    "googlesyndication.com",
    "googleadservices.com",
    "adnxs.com",
    "criteo.com",
    "taboola.com",
    "outbrain.com",
    "pubmatic.com",
    "openx.net",
    "rubiconproject.com",
    "casalemedia.com",
    "amazon-adsystem.com",
    "media.net",
    "adroll.com",
    "3lift.com",
    "sharethrough.com",
    "revcontent.com",
    "mgid.com",
    "content-ad.net",
    "teads.tv",
    "spotxchange.com",
    "freewheel.tv",
    "tremorhub.com",
    "connatix.com",
];
const HARD_TRACKERS: &[&str] = &[
    "adnxs.com",
    "criteo.com",
    "taboola.com",
    "outbrain.com",
    "quantserve.com",
    "doubleclick.net",
    "googlesyndication.com",
    "googleadservices.com",
    "adswizz.com",
    "megaphone.fm",
    "teads.tv",
    "spotxchange.com",
    "freewheel.tv",
    "tremorhub.com",
    "connatix.com",
    "amazon-adsystem.com",
    "media.net",
    "adroll.com",
    "pubmatic.com",
    "openx.net",
    "rubiconproject.com",
    "casalemedia.com",
    "revcontent.com",
    "mgid.com",
    "content-ad.net",
    "zemanta.com",
    "ntv.io",
    "sharethrough.com",
    "3lift.com",
    "unity3d.com",
    "applovin.com",
    "supersonicads.com",
    "vungle.com",
    "chartboost.com",
    "inmobi.com",
    "rayjump.com",
    "fyber.com",
    "smaato.net",
    "google-analytics.com",
    "hotjar.com",
    "mxpnl.com",
    "amplitude.com",
    "segment.com",
    "heapanalytics.com",
    "fullstory.com",
    "crazyegg.com",
    "ads-twitter.com",
    "ads.linkedin.com",
    "licdn.com",
    "pinterest.com",
    "analytics.tiktok.com",
    "sc-static.net",
    "bluekai.com",
    "id5-sync.com",
    "crwdcntrl.net",
    "scorecardresearch.com",
    "imrworldwide.com",
    "rlcdn.com",
    "adsrvr.org",
    "agkn.com",
    "tapad.com",
];
const HIGH_SIGNAL: &[&str] = &[
    "pagead",
    "adsystem",
    "adservice",
    "adserver",
    "gampad",
    "prebid",
    "openrtb",
    "criteo",
    "taboola",
    "outbrain",
    "adnxs",
];
const EASYLIST_TYPES: &[&str] = &[
    "image",
    "other",
    "ping",
    "script",
    "subdocument",
    "xmlhttprequest",
];
const SUPPLEMENTAL_TRACKER_HOSTS: &[&str] = &[
    "adtago.s3.amazonaws.com",
    "advice-ads.s3.amazonaws.com",
    "analytics.s3.amazonaws.com",
    "analyticsengine.s3.amazonaws.com",
];
fn group(host: &str, domains: &[&str]) -> bool {
    domains
        .iter()
        .any(|d| host == *d || host.strip_suffix(*d).is_some_and(|p| p.ends_with('.')))
}
#[pyfunction]
pub fn request_policy(
    req_host: &str,
    fp_host: &str,
    req_type: &str,
    filename: &str,
    same_site: bool,
    third_party: bool,
) -> (u8, Option<String>) {
    let allow = (1, None);
    let block = |label: &str| (2, Some(format!("{label}: {req_host}")));
    if same_site
        && [
            "script",
            "xmlhttprequest",
            "stylesheet",
            "font",
            "media",
            "ping",
            "other",
        ]
        .contains(&req_type)
    {
        return allow;
    }
    if ["media", "font", "stylesheet"].contains(&req_type) || group(req_host, YOUTUBE_SAFE) {
        return allow;
    }
    if SUPPLEMENTAL_TRACKER_HOSTS.contains(&req_host) {
        return block("SUPPLEMENTAL_TRACKER_HOSTS");
    }
    if req_host.ends_with(".amazonaws.com") || group(req_host, SAFE_INFRA) {
        return allow;
    }
    if group(fp_host, SAFE_DOMAINS) {
        return allow;
    }
    if req_type == "script"
        && group(req_host, VIDEO_PLAYER_HOSTS)
        && VIDEO_PLAYER_SCRIPTS.iter().any(|n| filename.contains(*n))
    {
        return allow;
    }
    if req_type == "subdocument" && third_party {
        if group(req_host, TRACKER_SUBDOCUMENT_HOSTS) {
            return block("TRACKER_SUBDOCUMENT");
        }
        if group(req_host, AD_SUBDOCUMENT_HOSTS) {
            return block("AD_SUBDOCUMENT");
        }
    }
    if third_party && group(req_host, HARD_TRACKERS) {
        return block("HARD_TRACKER");
    }
    if third_party
        && ["script", "xmlhttprequest"].contains(&req_type)
        && HIGH_SIGNAL.iter().any(|k| req_host.contains(*k))
        && !group(fp_host, &["youtube.com"])
    {
        return block("HEURISTIC");
    }
    if !EASYLIST_TYPES.contains(&req_type) {
        return allow;
    }
    (0, None)
}
