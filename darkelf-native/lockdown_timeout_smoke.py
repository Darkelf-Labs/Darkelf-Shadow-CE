# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

from darkelf_native import NativeSentinelState


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


state = NativeSentinelState()
state.record_critical(1000.0, 60.0, 1, 8)
require(state.request_block_mode() == 1, "Lockdown not active")
require(state.security_remaining_seconds(1000.0) == 120, "Wrong initial countdown")
require(state.security_remaining_seconds(1119.1) == 1, "Wrong final second")
require(state.expire_security_state(1119.9) == (False, False), "Early release")
require(state.expire_security_state(1120.0) == (True, False), "Missing release")
require(state.request_block_mode() == 0, "Lockdown still active")
state.record_critical(2000.0, 60.0, 1, 8)
state.engage_panic(2010.0)
require(state.security_remaining_seconds(2010.0) == 300, "Wrong panic duration")
require(state.expire_security_state(2120.0) == (False, False), "Panic released early")
require(state.request_block_mode() == 2, "Panic not active")
require(state.expire_security_state(2310.0) == (False, True), "Panic release failed")
require(state.request_block_mode() == 0, "Panic still active")
print("Lockdown and panic timeout parity passed")
