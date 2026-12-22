// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only


    const descriptor = Object.getOwnPropertyDescriptor(Element.prototype, 'attachShadow');
    if (descriptor && typeof descriptor.value === 'function') {
        const original = descriptor.value;
        try { Object.defineProperty(Element.prototype, 'attachShadow', { ...descriptor,
            value: function attachShadow(init) {
                const root = Reflect.apply(original, this, arguments);
                captured.set(this, root);
                return root;
            }
        }); } catch (_) {}
    }
