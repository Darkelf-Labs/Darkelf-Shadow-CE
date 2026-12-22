// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use crate::url_policy::is_domain;
use pyo3::prelude::*;

const CAPTCHA: &[&str] = &[
    "arkoselabs.com",
    "assets.hcaptcha.com",
    "awswaf.com",
    "brunhild.challenges.cloudflare.com",
    "challenges.cloudflare.com",
    "funcaptcha.com",
    "hcaptcha.com",
    "imgs.hcaptcha.com",
    "newassets.hcaptcha.com",
    "recaptcha.net",
    "token.awswaf.com",
];
const COMPAT: &[(&str, &str)] = &[
    ("accounts.google.com", "accounts.google.com"),
    ("accounts.google.com", "workspace.google.com"),
    ("darkelfbrowser.com", "darkelfbrowser.com"),
    ("discord.com", "discord.com"),
    ("discord.com", "discordapp.com"),
    ("discordapp.com", "discord.com"),
    ("discordapp.com", "discordapp.com"),
    ("gmail.com", "ggpht.com"),
    ("gmail.com", "gmail.com"),
    ("gmail.com", "google.com"),
    ("gmail.com", "googleapis.com"),
    ("gmail.com", "googlemail.com"),
    ("gmail.com", "googleusercontent.com"),
    ("gmail.com", "gstatic.com"),
    ("google.com", "ggpht.com"),
    ("google.com", "gmail.com"),
    ("google.com", "google.com"),
    ("google.com", "googleapis.com"),
    ("google.com", "googlemail.com"),
    ("google.com", "googleusercontent.com"),
    ("google.com", "gstatic.com"),
    ("jawa.gg", "brunhild.challenges.cloudflare.com"),
    ("jawa.gg", "challenges.cloudflare.com"),
    ("jawa.gg", "jawa.gg"),
    ("login.live.com", "live.com"),
    ("login.live.com", "microsoft.com"),
    ("login.live.com", "msauth.net"),
    ("login.live.com", "msftauth.net"),
    ("login.microsoftonline.com", "live.com"),
    ("login.microsoftonline.com", "microsoftonline.com"),
    ("login.microsoftonline.com", "msauth.net"),
    ("login.microsoftonline.com", "msftauth.net"),
    ("login.microsoftonline.com", "office.net"),
    ("open.spotify.com", "scdn.co"),
    ("open.spotify.com", "spotify.com"),
    ("open.spotify.com", "spotifycdn.com"),
    ("outlook.live.com", "live.com"),
    ("outlook.live.com", "microsoft.com"),
    ("outlook.live.com", "microsoftonline.com"),
    ("outlook.live.com", "msauth.net"),
    ("outlook.live.com", "msftauth.net"),
    ("outlook.live.com", "office.com"),
    ("outlook.live.com", "office.net"),
    ("outlook.live.com", "office365.com"),
    ("outlook.live.com", "outlook.live.com"),
    ("outlook.office.com", "live.com"),
    ("outlook.office.com", "microsoft.com"),
    ("outlook.office.com", "microsoftonline.com"),
    ("outlook.office.com", "msauth.net"),
    ("outlook.office.com", "msftauth.net"),
    ("outlook.office.com", "office.com"),
    ("outlook.office.com", "office.net"),
    ("outlook.office.com", "outlook.office.com"),
    ("outlook.office365.com", "live.com"),
    ("outlook.office365.com", "microsoft.com"),
    ("outlook.office365.com", "microsoftonline.com"),
    ("outlook.office365.com", "msauth.net"),
    ("outlook.office365.com", "msftauth.net"),
    ("outlook.office365.com", "office.com"),
    ("outlook.office365.com", "office.net"),
    ("outlook.office365.com", "office365.com"),
    ("outlook.office365.com", "outlook.office365.com"),
    ("radio.net", "api.radio.de"),
    ("radio.net", "radio.de"),
    ("radio.net", "radio.net"),
    ("sourceforge.net", "brunhild.challenges.cloudflare.com"),
    ("sourceforge.net", "challenges.cloudflare.com"),
    ("sourceforge.net", "fsdn.com"),
    ("sourceforge.net", "sourceforge.net"),
    ("tiktok.com", "tiktok.com"),
    ("tiktok.com", "tiktokcdn-us.com"),
    ("tiktok.com", "tiktokcdn.com"),
    ("tiktok.com", "tiktokv.com"),
    ("tiktok.com", "ttwstatic.com"),
    ("whatsapp.com", "whatsapp.com"),
    ("whatsapp.com", "whatsapp.net"),
    ("whatsapp.net", "whatsapp.com"),
    ("whatsapp.net", "whatsapp.net"),
    ("workspace.google.com", "accounts.google.com"),
    ("workspace.google.com", "workspace.google.com"),
    ("zalo.me", "zadn.vn"),
    ("zalo.me", "zalo.me"),
    ("zalo.me", "zaloapp.com"),
    ("zalo.me", "zdn.vn"),
    ("zaloapp.com", "zadn.vn"),
    ("zaloapp.com", "zalo.me"),
    ("zaloapp.com", "zaloapp.com"),
    ("zaloapp.com", "zdn.vn"),
];

fn boundary(host: &str, domain: &str) -> bool {
    host == domain || host.strip_suffix(domain).is_some_and(|p| p.ends_with('.'))
}

#[pyfunction]
pub fn interceptor_captcha_allowed(host: &str, path: &str) -> bool {
    let host = host.to_lowercase();
    let host = host.trim_end_matches('.');
    CAPTCHA.iter().any(|d| is_domain(host, d))
        || ((is_domain(host, "google.com") || is_domain(host, "gstatic.com"))
            && path.to_lowercase().contains("/recaptcha/"))
}

#[pyfunction]
pub fn interceptor_compat_allowed(first: &str, target: &str) -> bool {
    let first = first.to_lowercase();
    let target = target.to_lowercase();
    let first = first.trim_end_matches('.');
    let target = target.trim_end_matches('.');
    COMPAT
        .iter()
        .any(|(site, resource)| boundary(first, site) && boundary(target, resource))
}

#[pyfunction]
pub fn interceptor_https_action(scheme: &str, is_document: bool, known_host: bool) -> u8 {
    if scheme != "http" {
        return 0;
    }
    if !is_document {
        return 1;
    }
    if known_host {
        return 2;
    }
    0
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn policies() {
        assert!(interceptor_captcha_allowed(
            "www.google.com",
            "/recaptcha/api.js"
        ));
        assert!(!interceptor_captcha_allowed("google.com", "/other"));
        assert!(!interceptor_captcha_allowed("fakehcaptcha.com", "/"));
        assert!(interceptor_compat_allowed("GMAIL.COM.", "cdn.gstatic.com"));
        assert!(!interceptor_compat_allowed("fakegmail.com", "gstatic.com"));
        assert_eq!(interceptor_https_action("http", false, false), 1);
        assert_eq!(interceptor_https_action("http", true, true), 2);
        assert_eq!(interceptor_https_action("http", true, false), 0);
        assert_eq!(interceptor_https_action("https", false, true), 0);
    }
}
