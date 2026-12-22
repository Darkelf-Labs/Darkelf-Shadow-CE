# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

from darkelf_native import RemoveParamEngine

engine = RemoveParamEngine(
    [
        "$removeparam=utm_source\n||example.com^$removeparam=ref\n@@||safe.example.com^$removeparam=ref\n$removeparam=x\n$removeparam=x,badfilter"
    ]
)
if not (engine.clean("example.com", "a=%26&ref=1&utm_source=z&x=2") == "a=%26&x=2"):
    raise AssertionError("removeparam_smoke.py:4 validation failed")
if not (engine.clean("safe.example.com", "ref=1&utm_source=z") == "ref=1"):
    raise AssertionError("removeparam_smoke.py:5 validation failed")
if not (engine.clean("notexample.com", "ref=1") == "ref=1"):
    raise AssertionError("removeparam_smoke.py:6 validation failed")
print("removeparam smoke passed")
engine = RemoveParamEngine(["||example.com^$removeparam=/^utm_/\n||other.test^$removeparam=~keep"])
if not (engine.clean("example.com", "utm_a=1&keep=2") == "keep=2"):
    raise AssertionError("removeparam_smoke.py:9 validation failed")
if not (engine.clean("other.test", "drop=1&keep=2") == "keep=2"):
    raise AssertionError("removeparam_smoke.py:10 validation failed")

engine = RemoveParamEngine(["$removeparam=/^utm_.*=yes$/"])
if engine.clean("example.com", "utm_a=yes&utm_b=no") != "utm_b=no":
    raise AssertionError("parameter value regex failed")
if engine.clean("example.com", "utm_a=yes&X-Amz-Signature=abc") != "utm_a=yes&X-Amz-Signature=abc":
    raise AssertionError("signed URL protection failed")

engine = RemoveParamEngine(["$removeparam=ref,3p\n$removeparam=local,1p"])
if engine.clean("example.com", "ref=1&local=2", True) != "local=2":
    raise AssertionError("third-party parameter rule failed")
if engine.clean("example.com", "ref=1&local=2", False) != "ref=1":
    raise AssertionError("first-party parameter rule failed")
if engine.clean("example.com", "ref=1&local=2") != "ref=1&local=2":
    raise AssertionError("unknown party must not trigger scoped removal")
