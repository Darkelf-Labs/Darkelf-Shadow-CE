// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only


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
        