// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only


        (() => {
            if (window.__darkelfChallengeDetectorInstalled) return;
            window.__darkelfChallengeDetectorInstalled = true;

            const challengeHosts = [
                "challenges.cloudflare.com",
                "hcaptcha.com",
                "recaptcha.net",
                "arkoselabs.com",
                "funcaptcha.com",
                "awswaf.com",
                "token.awswaf.com"
            ];

            function isChallengeURL(value) {
                try {
                    const u = new URL(value, location.href);
                    const h = (u.hostname || "").toLowerCase();
                    if (challengeHosts.some(d => h === d || h.endsWith("." + d))) {
                        return true;
                    }
                    if ((h === "google.com" || h.endsWith(".google.com") ||
                         h === "gstatic.com" || h.endsWith(".gstatic.com")) &&
                        u.pathname.toLowerCase().includes("/recaptcha/")) {
                        return true;
                    }
                    if (u.pathname.toLowerCase().includes("/cdn-cgi/challenge-platform/")) {
                        return true;
                    }
                } catch (e) {}
                return false;
            }

            let challengeObserver = null;
            let challengeTimer = null;

            function stopChallengeObserver() {
                try {
                    if (challengeObserver) {
                        challengeObserver.disconnect();
                        challengeObserver = null;
                    }
                } catch (e) {}
                try {
                    if (challengeTimer) {
                        clearTimeout(challengeTimer);
                        challengeTimer = null;
                    }
                } catch (e) {}
            }

            function report(value) {
                if (!isChallengeURL(value)) return;
                if (window.__darkelfChallengeReported) return;
                window.__darkelfChallengeReported = true;
                stopChallengeObserver();
                console.warn("[DarkelfAI] HUMAN_VERIFICATION_DETECTED");
            }

            // The main document itself can be a provider challenge URL.
            report(location.href);

            function scan(root) {
                try {
                    if (root && root.querySelectorAll) {
                        root.querySelectorAll("iframe[src],script[src]").forEach(
                            el => report(el.src || el.getAttribute("src") || "")
                        );
                    }
                } catch (e) {}
            }

            if (document.documentElement) scan(document);

            if (!window.__darkelfChallengeReported) {
                challengeObserver = new MutationObserver(mutations => {
                    for (const mutation of mutations) {
                        for (const node of mutation.addedNodes) {
                            if (!node || node.nodeType !== 1) continue;
                            if (node.tagName === "IFRAME" || node.tagName === "SCRIPT") {
                                report(node.src || node.getAttribute("src") || "");
                                if (window.__darkelfChallengeReported) return;
                            }
                            scan(node);
                            if (window.__darkelfChallengeReported) return;
                        }
                    }
                });
                challengeObserver.observe(document, {childList: true, subtree: true});

                // Challenge widgets normally appear during initial page setup.
                // Stop watching a busy SPA after 15 seconds.
                challengeTimer = setTimeout(stopChallengeObserver, 15000);
            }
        })();
        