// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only


        (() => {
            try {
                const host = (location.hostname || "")
                    .toLowerCase()
                    .replace(/\.$/, "");

                const isDomain = (domain) =>
                    host === domain ||
                    host.endsWith("." + domain);

                const isYouTube =
                    isDomain("youtube.com") ||
                    isDomain("youtu.be") ||
                    isDomain("ytimg.com") ||
                    isDomain("googlevideo.com");

                if (!isYouTube) return;

                const UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko)";

                Object.defineProperty(navigator, "userAgent", {
                    get: () => UA,
                    configurable: true
                });

                Object.defineProperty(navigator, "appVersion", {
                    get: () => UA,
                    configurable: true
                });

                Object.defineProperty(navigator, "platform", {
                    get: () => "MacIntel",
                    configurable: true
                });

                Object.defineProperty(navigator, "vendor", {
                    get: () => "Apple Computer, Inc.",
                    configurable: true
                });

            } catch(e) {}
        })();
        