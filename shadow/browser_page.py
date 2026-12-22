# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

import json
import os
import secrets
import platform

from darkelf_native import (
    canvas_compatibility_domains,
    canvas_compatibility_mode,
    canvas_mode,
    canvas_trusted_domains,
    fingerprint_script,
)

from shadow.browser_icons import detect_nav_platform
from shadow.script_runtime import install_anti_adblock
from shadow.compatibility_runtime import install_compatibility


from PySide6.QtWebEngineCore import (
    QWebEnginePage,
    QWebEngineScript,
    QWebEngineSettings,
)

from PySide6.QtWidgets import QMessageBox, QInputDialog, QLineEdit
from PySide6.QtCore import QTimer

# Optional terminal diagnostics; normal launches stay quiet.
# Enable for one launch with DARKELF_DIAGNOSTICS=1.
_DARKELF_DIAGNOSTICS = os.environ.get("DARKELF_DIAGNOSTICS", "").lower() in {"1", "true", "yes", "on"}


class SecondaryNavigationPage(QWebEnginePage):
    """
    Capture website-created secondary navigation.

    User-clicked links:
        Redirect into the current Shadow tab.

    Script-created popup/popunder navigation:
        Block.

    No site-specific domain exceptions are required.
    """

    def __init__(self, source_page, parent=None):
        super().__init__(source_page.profile(), parent)
        self._source_page = source_page

    def acceptNavigationRequest(self, url, navtype, isMainFrame):
        if not isMainFrame:
            return False

        destination = url.toString()

        try:
            source_url = self._source_page.url().toString()
        except Exception:
            source_url = ""

        print(f"[DarkelfAI] SECONDARY NAVIGATION: {source_url} -> {destination} type={navtype}")

        # ---------------------------------------------------------
        # USER-CLICKED LINK
        #
        # A genuine <a target="_blank"> click arrives as
        # NavigationTypeLinkClicked.
        #
        # Keep that navigation inside the current Shadow tab.
        # ---------------------------------------------------------

        if navtype == QWebEnginePage.NavigationType.NavigationTypeLinkClicked:
            print(f"[DarkelfAI] USER LINK -> CURRENT TAB: {destination}")

            self._source_page.setUrl(url)

            return False

        # ---------------------------------------------------------
        # SCRIPT-GENERATED SECONDARY NAVIGATION
        #
        # window.open(), popunders and similar script-created
        # secondary navigation are not user link-click navigation.
        # Block them rather than allowing them to create or replace
        # a Shadow tab.
        # ---------------------------------------------------------

        print(f"[DarkelfAI] SCRIPT POPUP BLOCKED: {source_url} -> {destination} type={navtype}")

        return False


class HardenedWebPage(QWebEnginePage):
    # ============================================================
    # CANVAS PRIVACY POLICY
    # ============================================================
    # PROTECTED: Qt canvas readback is enabled, while Darkelf's
    # deterministic canvas protection is scheduled. Compatibility documents
    # instead report COMPATIBLE because their injected defenses are bypassed.

    # TRUSTED: normal/native canvas behavior. Keep this list very small.
    CANVAS_TRUSTED_DOMAINS = frozenset(canvas_trusted_domains())

    # Path-scoped protected exceptions.

    COMPATIBILITY_MODE_DOMAINS = frozenset(canvas_compatibility_domains())

    def _compatibility_mode(self, host):
        return canvas_compatibility_mode(host or "")

    def __init__(self, parent=None, profile=None, canvas_seed=None):
        view = parent

        if profile is not None:
            try:
                super().__init__(profile, view)
            except TypeError:
                super().__init__(view)
        else:
            super().__init__(view)
        self._canvas_seed = canvas_seed or (secrets.randbits(32) & 0xFFFFFFFF)
        self._parent_view = view
        # install_video_adblock(self)

        # WebAuthn / passkey UX (Qt WebEngine 6.11+). Keep authentication
        # separate from Darkelf canvas trust and network-filter policy.
        self._webauth_request = None
        self._webauth_touch_box = None
        # Avoid the known compiled stateChanged connection recursion. Poll
        # only while a request is active, with state deduplication for dialogs.
        self._webauth_last_state = None
        self._webauth_handling_request = False
        self._webauth_polling = False
        self._webauth_pending_request = None
        self._webauth_poll_timer = QTimer(self)
        self._webauth_poll_timer.setInterval(100)
        self._webauth_poll_timer.timeout.connect(self._poll_webauth_state)
        if hasattr(self, "webAuthUxRequested"):
            self.webAuthUxRequested.connect(self._handle_webauth_request)

        # Session-only native canvas permissions. These are intentionally not
        # persisted to disk: closing Darkelf resets user-granted access.
        self._canvas_session_trusted = set()
        prof = self.profile()
        self.interceptor = getattr(prof, "_darkelf_interceptor", None)

        settings = self.settings()

        # Canvas privacy
        settings.setAttribute(QWebEngineSettings.WebAttribute.ReadingFromCanvasEnabled, False)

        # Disable hyperlink ping tracking
        settings.setAttribute(QWebEngineSettings.WebAttribute.HyperlinkAuditingEnabled, False)

        # Block insecure active content on HTTPS pages
        settings.setAttribute(QWebEngineSettings.WebAttribute.AllowRunningInsecureContent, False)

        # Harden local/file origins
        settings.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, False)

        settings.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessFileUrls, False)

        # Prevent website screen capture
        settings.setAttribute(QWebEngineSettings.WebAttribute.ScreenCaptureEnabled, False)

        # Restrict WebRTC to public interfaces
        settings.setAttribute(QWebEngineSettings.WebAttribute.WebRTCPublicInterfacesOnly, True)

        self.inject_darkelf_letterboxing()
        self.hw_concurrency_spoof = secrets.choice([2, 4, 6, 8])
        self.inject_all_scripts()
        install_compatibility(self)

    # ============================================================
    # WEBAUTHN / PASSKEY UX
    # ============================================================
    def _handle_webauth_request(self, request):
        """Attach a request without reading native state inside its signal."""
        if request is None or request is self._webauth_request:
            return
        if self._webauth_handling_request:
            self._webauth_pending_request = request
            return

        self._webauth_handling_request = True
        try:
            old = self._webauth_request
            # Install the replacement before cancelling: cancel can emit signals.
            self._webauth_request = request
            self._webauth_last_state = None
            self._close_webauth_touch_box()
            if old is not None:
                try:
                    old.cancel()
                except RuntimeError:
                    pass
            # Read state only after Qt returns from webAuthUxRequested.
            if not self._webauth_polling:
                self._webauth_poll_timer.start()
        finally:
            self._webauth_handling_request = False
            if self._webauth_pending_request is not None:
                QTimer.singleShot(0, self._drain_webauth_request)

    def _drain_webauth_request(self):
        request = self._webauth_pending_request
        self._webauth_pending_request = None
        if request is not None:
            self._handle_webauth_request(request)

    def _poll_webauth_state(self):
        # Modal PIN/account dialogs run nested Qt event loops. Suspend the timer
        # and guard the callback so those loops cannot recursively poll requests.
        if self._webauth_polling or self._webauth_handling_request:
            return
        request = self._webauth_request
        if request is None:
            self._webauth_poll_timer.stop()
            return

        self._webauth_polling = True
        self._webauth_poll_timer.stop()
        try:
            state = self._webauth_enum_name(request.state())
            if request is not self._webauth_request:
                return
            if state != self._webauth_last_state:
                self._webauth_last_state = state
                self._update_webauth_ux(request, state)
        except RecursionError:
            # RecursionError subclasses RuntimeError. Handle it explicitly,
            # rather than treating a binding failure as a deleted Qt object.
            self._finish_webauth_request(request)
            print("[Darkelf WebAuthn] Native request binding recursion; request UI stopped.")
        except RuntimeError:
            self._finish_webauth_request(request)
        finally:
            self._webauth_polling = False
            if self._webauth_request is not None:
                self._webauth_poll_timer.start()

    @staticmethod
    def _webauth_enum_name(value):
        """Return a stable enum name across PySide6 enum representations."""
        name = getattr(value, "name", None)
        if name:
            return str(name).split(".")[-1]
        return str(value).split(".")[-1]

    def _webauth_parent(self):
        return self._parent_view

    def _close_webauth_touch_box(self):
        box = self._webauth_touch_box
        self._webauth_touch_box = None
        if box is not None:
            try:
                box.close()
                box.deleteLater()
            except RuntimeError:
                pass

    def _finish_webauth_request(self, request):
        if request is self._webauth_request:
            self._webauth_request = None
            self._webauth_last_state = None
            self._webauth_poll_timer.stop()
            self._close_webauth_touch_box()

    def _update_webauth_ux(self, request, state_name):
        """Render the current Qt WebAuthn state without changing privacy policy."""
        if request is None or request is not self._webauth_request:
            return

        try:
            rp_id = request.relyingPartyId() or self.url().host() or "this site"
        except RuntimeError:
            self._finish_webauth_request(request)
            return

        # A state transition means any previous touch/security-key notice is stale.
        if state_name != "FinishTokenCollection":
            self._close_webauth_touch_box()

        if state_name == "NotStarted":
            return

        if state_name == "SelectAccount":
            try:
                accounts = list(request.userNames())
            except RuntimeError:
                accounts = []

            if not accounts:
                request.cancel()
                return

            account, ok = QInputDialog.getItem(
                self._webauth_parent(),
                "Darkelf Passkey",
                f"{rp_id} is requesting a passkey.\nChoose an account:",
                accounts,
                0,
                False,
            )
            if request is not self._webauth_request:
                return

            if ok and account:
                request.setSelectedAccount(account)
            else:
                request.cancel()
            return

        if state_name == "CollectPin":
            try:
                pin_request = request.pinRequest()
                min_len = int(pin_request.minPinLength())
                attempts = int(pin_request.remainingAttempts())
                reason_name = self._webauth_enum_name(pin_request.reason())
                error_name = self._webauth_enum_name(pin_request.error())
            except (AttributeError, RuntimeError, TypeError, ValueError):
                min_len = 0
                attempts = -1
                reason_name = "Challenge"
                error_name = "NoError"

            if reason_name == "Set":
                prompt = "Set a PIN for your security key."
            elif reason_name == "Change":
                prompt = "Enter a new PIN for your security key."
            else:
                prompt = "Enter the PIN for your security key."

            details = []
            if min_len > 0:
                details.append(f"Minimum length: {min_len}")
            if attempts >= 0 and reason_name == "Challenge":
                details.append(f"Attempts remaining: {attempts}")
            if error_name != "NoError":
                details.append(f"Authenticator response: {error_name}")
            if details:
                prompt += "\n\n" + "\n".join(details)

            pin, ok = QInputDialog.getText(
                self._webauth_parent(),
                "Darkelf Passkey — Security Key PIN",
                prompt,
                QLineEdit.EchoMode.Password,
            )
            if request is not self._webauth_request:
                return

            if ok:
                request.setPin(pin)
            else:
                request.cancel()
            return

        if state_name == "FinishTokenCollection":
            # This state can remain active while the user touches/inserts a FIDO
            # authenticator. Polling closes this modeless box when state changes.
            if self._webauth_touch_box is None:
                box = QMessageBox(self._webauth_parent())
                box.setIcon(QMessageBox.Icon.Information)
                box.setWindowTitle("Darkelf Passkey")
                box.setText(f"Complete passkey authentication for {rp_id}.")
                box.setInformativeText("Use Touch ID, your passkey device, or touch/insert your security key when prompted.")
                cancel_button = box.addButton(
                    "Cancel",
                    QMessageBox.ButtonRole.RejectRole,
                )
                box.buttonClicked.connect(
                    lambda button, req=request, cancel=cancel_button: req.cancel() if button is cancel else None
                )
                self._webauth_touch_box = box
                box.open()
            return

        if state_name == "RequestFailed":
            try:
                reason = self._webauth_enum_name(request.requestFailureReason())
            except RuntimeError:
                reason = "Unknown"

            box = QMessageBox(self._webauth_parent())
            box.setIcon(QMessageBox.Icon.Warning)
            box.setWindowTitle("Passkey authentication failed")
            box.setText(f"{rp_id} could not complete passkey authentication.")
            box.setInformativeText(f"Reason: {reason}")
            retry_button = box.addButton("Retry", QMessageBox.ButtonRole.AcceptRole)
            box.addButton("Cancel", QMessageBox.ButtonRole.RejectRole)
            box.exec()

            if request is not self._webauth_request:
                return

            if box.clickedButton() is retry_button:
                request.retry()
            else:
                request.cancel()
            return

        if state_name in ("Cancelled", "Completed"):
            self._finish_webauth_request(request)

    def inject_script(self, script_source, injection_point=None, subframes=True, name=None):
        scripts = self.scripts()
        # Remove old with same name if requested
        if name:
            for s in list(scripts.toList()):
                try:
                    if s.name() == name:
                        scripts.remove(s)
                except Exception as e:
                    print(e)
                    pass
        script_obj = QWebEngineScript()
        if name:
            script_obj.setName(name)
        # Authentication-sensitive first-party sites need Chromium's native
        # browser surface.  Do not inject Darkelf fingerprint modifications
        # into those documents or into their challenge/authentication frames.
        compat_domains = sorted(self.COMPATIBILITY_MODE_DOMAINS)
        compat_json = json.dumps(compat_domains)
        guarded_source = f"""
        (() => {{
            const __darkelfCompatDomains = {compat_json};
            const __darkelfMatches = (host) => {{
                host = (host || '').toLowerCase().replace(/\\.$/, '');
                return __darkelfCompatDomains.some(
                    d => host === d || host.endsWith('.' + d)
                );
            }};

            let __darkelfCompat = __darkelfMatches(location.hostname);

            // Challenge/auth frames are commonly cross-origin.  Their referrer
            // still identifies the compatibility-mode first party.
            if (!__darkelfCompat && window !== window.top && document.referrer) {{
                try {{
                    __darkelfCompat = __darkelfMatches(
                        new URL(document.referrer).hostname
                    );
                }} catch (e) {{}}
            }}

            if (__darkelfCompat) {{
                // Injected privacy modifications are bypassed in this document.
                // Native engine protections, if present, are independent.
                return;
            }}

            {script_source}
        }})();
        """
        script_obj.setSourceCode(guarded_source)
        script_obj.setInjectionPoint(injection_point or QWebEngineScript.DocumentCreation)
        script_obj.setRunsOnSubFrames(subframes)
        script_obj.setWorldId(QWebEngineScript.MainWorld)
        scripts.insert(script_obj)

    def inject_darkelf_letterboxing(self):
        script = """
        (() => {
            if (window.__darkelf_letterboxing_applied) return;

            try {
                Object.defineProperty(window, "__darkelf_letterboxing_applied", {
                    value: true,
                    configurable: false,
                    enumerable: false
                });
            } catch (e) {}

            /*
            * Darkelf screen normalization.
            *
            * Keep the reported physical screen stable while allowing Chromium
            * to report the REAL viewport dimensions through innerWidth /
            * innerHeight.
            *
            * This prevents contradictions such as:
            *
            * screen.width  = 1280
            * innerWidth    = 1280
            *
            * while Chromium's actual viewport is 1440px wide.
            */

            const SCREEN_WIDTH  = 1440;
            const SCREEN_HEIGHT = 900;

            const applyPatch = (win) => {
                try {
                    if (!win || !win.screen) return;

                    const safeDefine = (obj, key, getter) => {
                        try {
                            Object.defineProperty(obj, key, {
                                get: getter,
                                configurable: true,
                                enumerable: true
                            });
                        } catch (e) {}
                    };

                    /*
                    * ---------------------------------------------------------
                    * Screen
                    * ---------------------------------------------------------
                    */

                    safeDefine(
                        win.screen,
                        "width",
                        () => SCREEN_WIDTH
                    );

                    safeDefine(
                        win.screen,
                        "height",
                        () => SCREEN_HEIGHT
                    );

                    safeDefine(
                        win.screen,
                        "availWidth",
                        () => SCREEN_WIDTH
                    );

                    safeDefine(
                        win.screen,
                        "availHeight",
                        () => SCREEN_HEIGHT
                    );

                    /*
                    * ---------------------------------------------------------
                    * IMPORTANT:
                    *
                    * Do NOT override:
                    *
                    *     innerWidth
                    *     innerHeight
                    *
                    * Chromium should expose the real viewport.
                    * ---------------------------------------------------------
                    */


                    /*
                    * outerWidth / outerHeight
                    *
                    * Keep them bounded by the normalized screen rather than
                    * reporting a window larger than the screen.
                    */

                    safeDefine(
                        win,
                        "outerWidth",
                        () => SCREEN_WIDTH
                    );

                    safeDefine(
                        win,
                        "outerHeight",
                        () => SCREEN_HEIGHT
                    );

                } catch (e) {}
            };


            // Main browsing context
            applyPatch(window);


            /*
            * QWebEngineScript already runs with subframes=True. Each iframe
            * document therefore receives screen normalization directly.
            * Avoid a permanent DOM-wide MutationObserver on busy pages.
            */

            console.log(
                "[DarkelfAI] Screen normalization applied: " +
                SCREEN_WIDTH + "x" + SCREEN_HEIGHT
            );

        })();
        """

        self.inject_script(script, injection_point=QWebEngineScript.DocumentCreation, subframes=True)

    # --- Inject WebRTC block, geo override, and canvas noise all at DocumentCreation ---
    def stealth_webrtc_block(self):
        script = """
        (() => {
            const block = (target, key) => {
                try {
                    Object.defineProperty(target, key, {
                        get: () => undefined,
                        set: () => {},
                        configurable: false
                    });
                    delete target[key];
                } catch (e) {
                    // Silently ignore expected errors (e.g. non-configurable)
                }
            };

            const targets = [
                [window, 'RTCPeerConnection'],
                [window, 'webkitRTCPeerConnection'],
                [window, 'mozRTCPeerConnection'],
                [window, 'RTCDataChannel'],
                [navigator, 'mozRTCPeerConnection'],
                [navigator, 'mediaDevices']
            ];

            targets.forEach(([obj, key]) => block(obj, key));

            // subframes=True applies the same WebRTC protection inside iframe
            // documents directly, so no permanent DOM observer is needed.

            console.log('[DarkelfAI] WebRTC APIs neutralized.');
        })();
        """
        self.inject_script(script, injection_point=QWebEngineScript.DocumentCreation, subframes=True)

    def block_webrtc_sdp_logging(self):
        script = """
        (function() {
            if (!window.RTCPeerConnection) return;
            const OriginalRTCPeerConnection = window.RTCPeerConnection;
            window.RTCPeerConnection = function(...args) {
                const pc = new OriginalRTCPeerConnection(...args);
                const wrap = (method) => {
                    if (pc[method]) {
                        const original = pc[method].bind(pc);
                        pc[method] = async function(...mArgs) {
                            const result = await original(...mArgs);
                            if (result && result.sdp) {
                                result.sdp = result.sdp.replace(/(\\d{1,3}\\.){3}\\d{1,3}/g, "0.0.0.0");
                                result.sdp = result.sdp.replace(/ice-ufrag:.+\\r\\n/g, '');
                                result.sdp = result.sdp.replace(/ice-pwd:.+\\r\\n/g, '');
                            }
                            return result;
                        };
                    }
                };
                wrap("createOffer");
                wrap("createAnswer");
                return pc;
            };
        })();
        """
        self.inject_script(script, injection_point=QWebEngineScript.DocumentCreation, subframes=True)

    def inject_geolocation_override(self):
        script = """
        (function() {
            // Completely remove navigator.geolocation
            Object.defineProperty(navigator, "geolocation", {
                get: function () {
                    return undefined;
                },
                configurable: true
            });

            // Fake permissions API to return denied
            if (navigator.permissions && navigator.permissions.query) {
                const originalQuery = navigator.permissions.query;
                navigator.permissions.query = function(parameters) {
                    if (parameters.name === "geolocation") {
                        return Promise.resolve({ state: "denied" });
                    }
                    return originalQuery(parameters);
                };
            }
        })();
        """
        self.inject_script(script, injection_point=QWebEngineScript.DocumentCreation, subframes=True)

    def inject_human_verification_detector(self):
        """
        Detect embedded human-verification providers without maintaining a
        per-website allowlist. Detection only grants native canvas to the
        current first-party host for this Darkelf session.
        """
        script = r"""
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
        """
        self.inject_script(
            script,
            injection_point=QWebEngineScript.DocumentCreation,
            subframes=True,
            name="Darkelf Human Verification Detector",
        )

    def inject_canvas_protection(self):
        script = f"""
        (() => {{
            // Install once per JS world/document to prevent repeated attempts
            // to redefine non-configurable canvas methods.
            if (window.__darkelf_canvas_protection_installed) return;
            try {{
                Object.defineProperty(window, "__darkelf_canvas_protection_installed", {{
                    value: true, configurable: false, enumerable: false
                }});
            }} catch (e) {{
                if (window.__darkelf_canvas_protection_installed) return;
                window.__darkelf_canvas_protection_installed = true;
            }}

            // Trusted sites receive normal/native canvas behavior.
            const trustedDomains = {json.dumps(sorted(set(self.CANVAS_TRUSTED_DOMAINS)))};
            const currentHost = (location.hostname || "").toLowerCase().replace(/\\.$/, "");
            const isTrusted = trustedDomains.some(
                d => currentHost === d || currentHost.endsWith("." + d)
            );
            const sessionTrustedHosts = {json.dumps(sorted(self._canvas_session_trusted))};
            if (isTrusted || sessionTrustedHosts.includes(currentHost)) {{
                console.log("[DarkelfAI] Canvas JS protection bypassed for TRUSTED site: " + currentHost);
                return;
            }}

            // Per-tab random seed, provided by Python
            const tabSeed = {self._canvas_seed};

            // Per-domain hash
            function hashString(str) {{
                let h = 2166136261;
                for (let i = 0; i < str.length; i++) {{
                    h ^= str.charCodeAt(i);
                    h = Math.imul(h, 16777619);
                }}
                return h >>> 0;
            }}
            const domainHash = hashString(location.hostname);

            // FINAL seed is combination of tabSeed and domainHash
            const seed = tabSeed ^ domainHash;

            function pixelNoise(seed, index) {{
                let x = seed ^ index;
                x = Math.imul(x ^ (x >>> 15), 0x85ebca6b);
                x = Math.imul(x ^ (x >>> 13), 0xc2b2ae35);
                x = x ^ (x >>> 16);
                return (x & 0xff);
            }}

            function applyNoise(imageData) {{
                const data = imageData.data;
                for (let i = 0; i < data.length; i++) {{
                    const n = (pixelNoise(seed, i) % 12) - 4;
                    data[i] = Math.min(255, Math.max(0, data[i] + n));
                }}
            }}

            function cloneImageData(ctx, src) {{
                const copy = ctx.createImageData(src.width, src.height);
                copy.data.set(src.data);
                return copy;
            }}

            function reportReadback(method) {{
                try {{
                    const key = "__darkelf_canvas_reported_" + method;
                    if (!window[key]) {{
                        window[key] = true;
                        console.warn("[DarkelfAI] CANVAS_READBACK_ATTEMPT:" + method + ":" + currentHost);
                    }}
                }} catch (e) {{}}
            }}

            function safePatch(proto, method, wrapper) {{
                try {{
                    if (!proto || typeof proto[method] !== "function") return false;
                    const marker = "__darkelf_canvas_" + method + "_patched";
                    if (proto[marker]) return true;

                    const desc = Object.getOwnPropertyDescriptor(proto, method);
                    if (desc && desc.configurable === false) return false;

                    const original = proto[method];
                    Object.defineProperty(proto, method, {{
                        value: wrapper(original),
                        configurable: false,
                        writable: false
                    }});
                    try {{
                        Object.defineProperty(proto, marker, {{
                            value: true, configurable: false, enumerable: false
                        }});
                    }} catch (e) {{}}
                    return true;
                }} catch (e) {{
                    return false;
                }}
            }}

            // ---- Patch toDataURL ----
            safePatch(HTMLCanvasElement.prototype, 'toDataURL', function(original) {{
                return function() {{
                    reportReadback('toDataURL');
                    try {{
                        const ctx = this.getContext('2d');
                        if (!ctx) return original.apply(this, arguments);

                        const w = this.width;
                        const h = this.height;
                        if (!w || !h) return original.apply(this, arguments);

                        const originalData = ctx.getImageData(0, 0, w, h);
                        const modifiedData = cloneImageData(ctx, originalData);
        
                        applyNoise(modifiedData);
                        ctx.putImageData(modifiedData, 0, 0);

                        const result = original.apply(this, arguments);

                        ctx.putImageData(originalData, 0, 0);

                        return result;
                    }} catch (e) {{
                        return original.apply(this, arguments);
                    }}
                }};
            }});

            // ---- Patch toBlob ----
            safePatch(HTMLCanvasElement.prototype, 'toBlob', function(original) {{
                return function(callback, type, quality) {{
                    reportReadback('toBlob');
                    try {{
                        const ctx = this.getContext('2d');
                        if (!ctx) return original.apply(this, arguments);

                        const w = this.width;
                        const h = this.height;
                        if (!w || !h) return original.apply(this, arguments);

                        const originalData = ctx.getImageData(0, 0, w, h);
                        const modifiedData = cloneImageData(ctx, originalData);
    
                        applyNoise(modifiedData);
                        ctx.putImageData(modifiedData, 0, 0);

                        original.call(this, function(blob) {{
                            ctx.putImageData(originalData, 0, 0);
                            callback(blob);
                        }}, type, quality);

                    }} catch (e) {{
                        return original.apply(this, arguments);
                    }}
                }};
            }});

            // ---- Patch getImageData (non-mutating/read) ----
            safePatch(CanvasRenderingContext2D.prototype, 'getImageData', function(original) {{
                return function(x, y, w, h) {{
                    reportReadback('getImageData');
                    const imageData = original.call(this, x, y, w, h);
                    applyNoise(imageData);
                    return imageData;
                }};
            }});

        }})();
        """
        self.inject_script(script, injection_point=QWebEngineScript.DocumentCreation, subframes=True)

    def inject_fingerprint_hardware_protection(self):
        script = fingerprint_script("hardware")
        self.inject_script(script, injection_point=QWebEngineScript.DocumentCreation, subframes=True)

    def inject_webgl_fingerprint_per_domain(self):
        script = fingerprint_script("webgl")
        self.inject_script(script, injection_point=QWebEngineScript.DocumentCreation, subframes=True)

    def inject_audio_randomized_defense(self):
        script = fingerprint_script("audio")
        self.inject_script(script, injection_point=QWebEngineScript.DocumentCreation, subframes=True)

    def inject_battery_defense(self):
        script = fingerprint_script("battery")
        self.inject_script(script, injection_point=QWebEngineScript.DocumentCreation, subframes=True)

    def inject_font_protection(self):
        script = fingerprint_script("font")

        self.inject_script(script, injection_point=QWebEngineScript.DocumentCreation, subframes=True)

    def inject_resize_observer_suppressor(self):
        suppressor_js = """
        try {
          new ResizeObserver(() => {}).observe(document.body);
        } catch (e) {}
        window.addEventListener("error", function(e) {
          if (e && e.message && e.message.indexOf('ResizeObserver loop limit exceeded') > -1)
            e.preventDefault();
        }, true);
        """
        self.inject_script(suppressor_js, name="__darkelf_resize_observer_patch__")

    def inject_hw_concurrency_spoof(self):
        script = fingerprint_script("concurrency")
        self.inject_script(script, injection_point=QWebEngineScript.DocumentCreation, subframes=True)

    def inject_iframe_environment_harmonizer(self):
        spoof = {
            "platform": detect_nav_platform(),
            "vendor": "Google Inc.",
            "userAgent": None,
            "deviceMemory": None,
            "languages": ["en-US", "en"],
            "language": "en-US",
            "maxTouchPoints": 0,
        }

        js = f"""
        (() => {{
          if (window.__darkelf_iframe_harmonizer) return;
          window.__darkelf_iframe_harmonizer = true;

          const SPOOF = {json.dumps(spoof)};
          try {{ SPOOF.userAgent = navigator.userAgent; }} catch(e) {{}}

          function def(obj, prop, getter) {{
            try {{
              Object.defineProperty(obj, prop, {{
                get: getter,
                configurable: true
              }});
            }} catch(e) {{}}
          }}

          function applyToWindow(w) {{
            if (!w || w.__darkelf_spoofed) return;

            try {{ w.__darkelf_spoofed = true; }} catch(e) {{}}

            try {{
              const nav = w.navigator;
              if (!nav) return;

              const proto = Object.getPrototypeOf(nav);

              def(proto,"platform",() => SPOOF.platform);
              def(proto,"vendor",() => SPOOF.vendor);
              def(proto,"userAgent",() => SPOOF.userAgent);
              def(proto,"deviceMemory",() => SPOOF.deviceMemory);
              def(proto,"languages",() => SPOOF.languages.slice());
              def(proto,"language",() => SPOOF.language);
              def(proto,"maxTouchPoints",() => SPOOF.maxTouchPoints);

            }} catch(e) {{}}
          }}

          applyToWindow(window);

        }})();
        """
        self.inject_script(js, injection_point=QWebEngineScript.DocumentCreation, subframes=True)

    def inject_stealth_chrome_environment(self):
        script = fingerprint_script("environment")
        self.inject_script(script, injection_point=QWebEngineScript.DocumentCreation, subframes=True)

    def inject_youtube_js_spoof(self):
        script = """
        (() => {
            try {
                const host = location.hostname || "";

                const isYouTube =
                    host.includes("youtube.com") ||
                    host.includes("youtu.be") ||
                    host.includes("ytimg.com") ||
                    host.includes("googlevideo.com");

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
        """

        self.inject_script(script, injection_point=QWebEngineScript.DocumentCreation, subframes=True)

    def inject_global_chrome_spoof(self):
        system = platform.system()

        if system == "Darwin":
            platform_part = "Macintosh; Intel Mac OS X 10_15_7"

        elif system == "Windows":
            platform_part = "Windows NT 10.0; Win64; x64"

        elif system == "Linux":
            platform_part = "X11; Linux x86_64"

        else:
            platform_part = "X11; Linux x86_64"

        chrome_ua = f"Mozilla/5.0 ({platform_part}) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36"

        # IMPORTANT:
        self.profile().setHttpUserAgent(chrome_ua)

        script = f"""
        (() => {{
            try {{
                const UA = "{chrome_ua}";

                Object.defineProperty(navigator, "userAgent", {{
                    get: () => UA,
                    configurable: true
                }});

                Object.defineProperty(navigator, "appVersion", {{
                    get: () => UA,
                    configurable: true
                }});

                Object.defineProperty(navigator, "vendor", {{
                    get: () => "Google Inc.",
                    configurable: true
                }});

                Object.defineProperty(navigator, "platform", {{
                    get: () => "{platform_part}",
                    configurable: true
                }});

            }} catch(e) {{}}
        }})();
        """

        self.inject_script(script, injection_point=QWebEngineScript.DocumentCreation, subframes=True)

    def inject_all_scripts(self):
        install_anti_adblock(self)
        self.stealth_webrtc_block()
        self.block_webrtc_sdp_logging()
        self.inject_geolocation_override()
        self.inject_human_verification_detector()
        self.inject_canvas_protection()
        self.inject_fingerprint_hardware_protection()
        self.inject_audio_randomized_defense()
        self.inject_battery_defense()
        self.inject_webgl_fingerprint_per_domain()
        self.inject_font_protection()
        self.inject_resize_observer_suppressor()
        self.inject_hw_concurrency_spoof()
        self.inject_iframe_environment_harmonizer()
        self.inject_stealth_chrome_environment()
        self.inject_youtube_js_spoof()
        self.inject_global_chrome_spoof()

    def _canvas_mode(self, host, path=""):
        return canvas_mode(host or "", path or "", list(self._canvas_session_trusted))

    def _privacy_policy_status(self, host, path=""):
        """Describe configured policy, without claiming engine/runtime verification."""
        mode = self._canvas_mode(host, path)
        compatibility = self._compatibility_mode(host)
        return {
            "canvas_mode": mode,
            "canvas_readback": "disabled" if mode == "blocked" else "enabled",
            "canvas_js": "bypassed" if compatibility or mode == "trusted" else "scheduled",
            "webrtc_js": "bypassed" if compatibility else "scheduled",
            "webgl_js": "inactive",
            "native_webrtc": "not_verified",
            "native_webgl": "not_verified",
        }

    def _apply_canvas_readback_policy(self, url):
        """Apply readback policy and record compatibility exceptions accurately."""
        try:
            scheme = url.scheme().lower()

            if scheme == "data":
                self.settings().setAttribute(QWebEngineSettings.WebAttribute.ReadingFromCanvasEnabled, True)
                self._darkelf_canvas_mode = "protected"
                self._last_canvas_mode_log = ("internal:data", "protected")
                return

            if scheme not in ("http", "https"):
                self.settings().setAttribute(QWebEngineSettings.WebAttribute.ReadingFromCanvasEnabled, False)
                self._darkelf_canvas_mode = "blocked"
                log_key = (f"internal:{scheme}", "blocked")
                if getattr(self, "_last_canvas_mode_log", None) != log_key:
                    self._last_canvas_mode_log = log_key
                    print(f"[DarkelfAI] Canvas mode=BLOCKED for internal {scheme or 'unknown'} document")
                return

            host = url.host().lower().rstrip(".")
            path = url.path()
            self._darkelf_privacy_policy = self._privacy_policy_status(host, path)
            mode = self._darkelf_privacy_policy["canvas_mode"]

            # Preserve Darkelf's original randomized first-party-domain
            # canvas JavaScript exactly. Qt only enforces the hard BLOCKED tier:
            #   BLOCKED   -> native Qt readback disabled
            #   PROTECTED -> Qt readback enabled; original randomized JS applies
            #   COMPATIBLE -> Qt readback enabled; compatibility guard skips JS
            #   TRUSTED   -> Qt readback enabled; original JS bypasses protection
            self.settings().setAttribute(QWebEngineSettings.WebAttribute.ReadingFromCanvasEnabled, mode != "blocked")
            self._darkelf_canvas_mode = mode

            # Deduplicate diagnostics only; always apply the policy above.
            log_key = (host, mode)
            if getattr(self, "_last_canvas_mode_log", None) != log_key:
                self._last_canvas_mode_log = log_key
                print(
                    f"[DarkelfAI] Canvas mode={mode.upper()} "
                    f"for {host or '<no-host>'}{path}"
                    + (" (canvas JS bypassed for compatibility)" if mode == "compatible" else "")
                )

        except Exception as e:
            self.settings().setAttribute(QWebEngineSettings.WebAttribute.ReadingFromCanvasEnabled, False)
            self._darkelf_canvas_mode = "blocked"
            print(f"[DarkelfAI] Canvas policy error; defaulting to BLOCKED: {e}")

    def _host_matches_domain(self, host, domain):
        host = (host or "").lower().rstrip(".")
        domain = (domain or "").lower().rstrip(".")
        return bool(host) and bool(domain) and (host == domain or host.endswith("." + domain))

    def javaScriptConsoleMessage(self, level, message, lineNumber, sourceID):
        """
        Handle Darkelf privacy and human-verification messages from page JS.

        Canvas decisions are automatic:
            TRUSTED   -> native canvas allowed
            PROTECTED -> Darkelf canvas protection is scheduled
            COMPATIBLE -> native readback allowed; injected protection bypassed
            BLOCKED   -> native Qt canvas readback remains disabled

        No canvas permission dialog and no reload.
        """

        # ---------------------------------------------------------
        # HUMAN VERIFICATION
        # ---------------------------------------------------------
        # Preserved automatic MainWorld detection. This console marker is not
        # authenticated: page scripts can emit it. No isolated world or prompt.
        if isinstance(message, str) and message.startswith("[DarkelfAntiAdblock]"):
            import os

            if os.getenv("DARKELF_DIAGNOSTICS", "").lower() in {"1", "true", "yes", "on"}:
                print(message, flush=True)
            return

        challenge_marker = "[DarkelfAI] HUMAN_VERIFICATION_DETECTED"

        if isinstance(message, str) and message.startswith(challenge_marker):
            try:
                current_url = self.url()
                host = current_url.host().lower().rstrip(".")

                if host and self._canvas_mode(host, current_url.path()) != "trusted":
                    # Temporary compatibility grant: native canvas only for the
                    # current first-party host and only until Darkelf closes.
                    self._canvas_session_trusted.add(host)

                    self.inject_canvas_protection()
                    self._apply_canvas_readback_policy(current_url)

                    print(f"[DarkelfAI] Human verification detected; canvas session permission=TRUSTED for {host}")

                    # Never reload here. Persistent challenge widgets can be
                    # rediscovered on every document and create reload loops.
                    return

            except Exception as e:
                print(f"[DarkelfAI] Human verification compatibility error: {e}")

        # ---------------------------------------------------------
        # CANVAS READBACK
        # ---------------------------------------------------------
        marker = "[DarkelfAI] CANVAS_READBACK_ATTEMPT:"

        if isinstance(message, str) and message.startswith(marker):
            try:
                parts = message[len(marker) :].split(":", 1)
                method = parts[0] if parts else "canvas readback"

                current_url = self.url()
                host = current_url.host().lower().rstrip(".")
                path = current_url.path()

                if not host:
                    return

                mode = self._canvas_mode(host, path)

                # Darkelf now handles canvas readback automatically.
                #
                # TRUSTED:
                #     Native canvas behavior is allowed.
                #
                # PROTECTED:
                #     Qt readback is allowed, but Darkelf's deterministic
                #     per-tab/per-domain canvas noise remains active.
                #
                # BLOCKED:
                #     Qt native canvas readback remains disabled.
                #
                # No user prompt and no page reload are required.

                # Log each method once for the current host/mode. Keep the
                # cache bounded even if a page sends arbitrary console markers.
                log_key = (host, mode)
                if getattr(self, "_canvas_readback_log_key", None) != log_key:
                    self._canvas_readback_log_key = log_key
                    self._canvas_readback_logged_methods = set()
                logged_methods = self._canvas_readback_logged_methods
                if method in logged_methods or len(logged_methods) >= 16:
                    return
                logged_methods.add(method)

                if mode == "trusted":
                    print(f"[DarkelfAI] Canvas readback=AUTO-ALLOWED for {host} ({method})")

                elif mode == "compatible":
                    print(f"[DarkelfAI] Canvas readback=AUTO-COMPATIBLE for {host} ({method}); canvas JS bypassed")

                elif mode == "protected":
                    print(f"[DarkelfAI] Canvas readback=AUTO-PROTECTED for {host} ({method})")

                else:
                    print(f"[DarkelfAI] Canvas readback=AUTO-BLOCKED for {host} ({method})")

            except Exception as e:
                print(f"[DarkelfAI] Automatic canvas policy error: {e}")

        # Forward website warnings/errors only during an explicitly enabled
        # diagnostic launch. Keep ordinary console.log/debug messages silent.
        if (
            _DARKELF_DIAGNOSTICS
            and level
            in (
                QWebEnginePage.JavaScriptConsoleMessageLevel.WarningMessageLevel,
                QWebEnginePage.JavaScriptConsoleMessageLevel.ErrorMessageLevel,
            )
            and not message.startswith("[DarkelfAI]")
        ):
            severity = "ERROR" if level == QWebEnginePage.JavaScriptConsoleMessageLevel.ErrorMessageLevel else "WARNING"
            print(
                f"[Darkelf Diagnostic] JS {severity}: {message} ({sourceID}:{lineNumber})",
                flush=True,
            )
        return

    def acceptNavigationRequest(self, url, navtype, isMainFrame):

        if isMainFrame:
            self._apply_canvas_readback_policy(url)

        if url.scheme().lower() == "file":
            return False

        return super().acceptNavigationRequest(url, navtype, isMainFrame)

    def createWindow(self, _type):
        """
        Capture website-created secondary navigation without creating
        a visible Shadow tab.

        The destination is redirected into the current tab.
        """

        try:
            source = self.url().toString()
        except Exception:
            source = "unknown"

        print(f"[DarkelfAI] SECONDARY WINDOW REQUEST: source={source}")

        page = SecondaryNavigationPage(self, self._parent_view)

        return page
