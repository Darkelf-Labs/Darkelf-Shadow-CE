# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

"""Regression tests for lazy Qt request-property evaluation."""

import ast
from itertools import product
from pathlib import Path

import darkelf_native as native

ROOT = Path(__file__).resolve().parents[1]

tree = ast.parse(
    (ROOT / "shadow/interceptor.py").read_text()
)


def extract_condition(name):
    matches = []

    for node in ast.walk(tree):
        if not isinstance(node, ast.If):
            continue

        if any(
            isinstance(child, ast.Call)
            and isinstance(child.func, ast.Name)
            and child.func.id == name
            for child in ast.walk(node.test)
        ):
            matches.append(node.test)

    assert len(matches) == 1, (name, len(matches))

    expression = ast.Expression(body=matches[0])
    ast.fix_missing_locations(expression)

    return compile(
        expression,
        "<interceptor-condition>",
        "eval",
    )


class Probe:
    def __init__(self, values, calls, failure=None):
        self.values = values
        self.calls = calls
        self.failure = failure

    def read(self, name):
        self.calls.append(name)

        if name == self.failure:
            raise RuntimeError(name)

        return self.values[name]

    def path(self):
        return self.read("path")

    def scheme(self):
        return self.read("scheme")

    def host(self):
        return self.read("host")

    def requestMethod(self):
        return self.read("method")


class EngineHolder:
    engine = object()


class Environment:
    def __init__(self, enabled):
        self.environ = {
            "DARKELF_REMOVEPARAM": enabled
        }


def domain(host, target):
    host = host.lower().strip(".")
    target = target.lower().strip(".")

    return (
        host == target
        or host.endswith("." + target)
    )


original_shopify = compile(
    """
(
    is_domain(host, "cdn.shopify.com")
    and "/shopifycloud/storefront-forms-hcaptcha/"
    in qurl.path().lower()
)
""".strip(),
    "<original-shopify>",
    "eval",
)

original_replacement = compile(
    """
(
    scheme in ("http", "https")
    and req_type in {"script", "stylesheet", "image"}
    and bytes(info.requestMethod()) == b"GET"
    and fp_host
    and not any(
        is_domain(h, d)
        for h in (host, fp_host)
        for d in (
            "youtube.com", "youtu.be",
            "googlevideo.com", "ytimg.com"
        )
    )
)
""".strip(),
    "<original-replacement>",
    "eval",
)

original_removeparam = compile(
    """
(
    os.environ.get("DARKELF_REMOVEPARAM") == "1"
    and self.engine is not None
    and bytes(info.requestMethod()) == b"GET"
    and qurl.scheme() in ("http", "https")
    and not any(
        is_domain(qurl.host(), d)
        for d in (
            "youtube.com", "youtu.be",
            "googlevideo.com"
        )
    )
)
""".strip(),
    "<original-removeparam>",
    "eval",
)

current_shopify = extract_condition(
    "interceptor_shopify_captcha"
)

current_replacement = extract_condition(
    "interceptor_replacement_allowed"
)

current_removeparam = extract_condition(
    "interceptor_removeparam_allowed"
)


def evaluate(code, values, failure=None):
    calls = []

    probe = Probe(values, calls, failure)

    namespace = {
        "host": values["host"],
        "fp_host": values["first"],
        "scheme": values["scheme"],
        "req_type": values["resource"],
        "qurl": probe,
        "info": probe,
        "self": EngineHolder(),
        "os": Environment(values["enabled"]),
        "is_domain": domain,
        "interceptor_shopify_captcha":
            native.interceptor_shopify_captcha,
        "interceptor_replacement_allowed":
            native.interceptor_replacement_allowed,
        "interceptor_removeparam_allowed":
            native.interceptor_removeparam_allowed,
    }

    if not values["engine"]:
        namespace["self"].engine = None

    try:
        result = (
            "result",
            bool(eval(code, namespace)),
        )
    except RuntimeError as error:
        result = ("exception", str(error))

    return result, calls


def compare(
    original,
    current,
    values,
    failure=None,
    collapse_host_reads=False,
):
    expected, original_calls = evaluate(
        original, values, failure
    )

    actual, current_calls = evaluate(
        current, values, failure
    )

    assert actual == expected, (
        values, failure, expected, actual
    )

    if collapse_host_reads:
        normalized = []

        for name in original_calls:
            if (
                name == "host"
                and normalized
                and normalized[-1] == "host"
            ):
                continue

            normalized.append(name)

        original_calls = normalized

    assert current_calls == original_calls, (
        values, failure, original_calls, current_calls
    )


defaults = {
    "host": "example.com",
    "first": "example.org",
    "scheme": "https",
    "resource": "script",
    "method": b"GET",
    "path": "/",
    "enabled": "1",
    "engine": True,
}

cases = 0

for host, path, failure in product(
    [
        "cdn.shopify.com",
        "assets.cdn.shopify.com",
        "CDN.SHOPIFY.COM.",
        "fakecdn.shopify.com",
        "example.com",
        "",
    ],
    [
        "/",
        "/shopifycloud/storefront-forms-hcaptcha/main.js",
        "/SHOPIFYCLOUD/STOREFRONT-FORMS-HCAPTCHA/main.js",
    ],
    [None, "path"],
):
    values = dict(defaults, host=host, path=path)

    compare(
        original_shopify,
        current_shopify,
        values,
        failure,
    )

    cases += 1

print("PASS: Shopify lazy path evaluation")

for scheme, resource, method, host, first, failure in product(
    ["http", "https", "file", "data", ""],
    ["script", "stylesheet", "image", "document", "media"],
    [b"GET", b"POST", b"HEAD"],
    ["example.com", "youtube.com", "cdn.ytimg.com"],
    ["example.org", "youtu.be", ""],
    [None, "method"],
):
    values = dict(
        defaults,
        scheme=scheme,
        resource=resource,
        method=method,
        host=host,
        first=first,
    )

    compare(
        original_replacement,
        current_replacement,
        values,
        failure,
    )

    cases += 1

print("PASS: Replacement lazy HTTP method evaluation")

for enabled, engine, scheme, method, host, failure in product(
    ["1", "0", ""],
    [True, False],
    ["http", "https", "file", "data"],
    [b"GET", b"POST"],
    [
        "example.com",
        "youtube.com",
        "youtu.be",
        "googlevideo.com",
        "ytimg.com",
    ],
    [None, "method", "scheme", "host"],
):
    values = dict(
        defaults,
        enabled=enabled,
        engine=engine,
        scheme=scheme,
        method=method,
        host=host,
    )

    compare(
        original_removeparam,
        current_removeparam,
        values,
        failure,
        collapse_host_reads=True,
    )

    cases += 1

print("PASS: RemoveParam lazy scheme and host evaluation")

assert cases == 2346, cases

print(
    "PASS: Interceptor evaluation-order parity "
    f"({cases:,} cases)"
)
