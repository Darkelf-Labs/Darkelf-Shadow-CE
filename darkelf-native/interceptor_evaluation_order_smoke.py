# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

"""Regression tests for lazy Qt request-property evaluation."""

import ast
import importlib.util
import tempfile
from itertools import product
from pathlib import Path

import darkelf_native as native

ROOT = Path(__file__).resolve().parents[1]

tree = ast.parse((ROOT / "shadow/interceptor.py").read_text())


def extract_condition(name):
    matches = []

    for node in ast.walk(tree):
        if not isinstance(node, ast.If):
            continue

        if any(
            isinstance(child, ast.Call) and isinstance(child.func, ast.Name) and child.func.id == name
            for child in ast.walk(node.test)
        ):
            matches.append(node.test)

    if not (len(matches) == 1):
        raise AssertionError((name, len(matches)))

    return matches[0]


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
        self.environ = {"DARKELF_REMOVEPARAM": enabled}


def domain(host, target):
    host = host.lower().strip(".")
    target = target.lower().strip(".")

    return host == target or host.endswith("." + target)


original_shopify = ast.parse(
    (
        '\n(\n    is_domain(host, "cdn.shopify.com"'
        ')\n    and "/shopifycloud/storefront-form'
        's-hcaptcha/"\n    in qurl.path().lower()\n'
        ')\n'
    ),
    mode="eval",
).body

original_replacement = ast.parse(
    (
        '\n(\n    scheme in ("http", "https")\n    a'
        'nd req_type in {"script", "stylesheet", '
        '"image"}\n    and bytes(info.requestMetho'
        'd()) == b"GET"\n    and fp_host\n    and n'
        'ot any(\n        is_domain(h, d)\n        '
        'for h in (host, fp_host)\n        for d i'
        'n (\n            "youtube.com", "youtu.be'
        '",\n            "googlevideo.com", "ytimg'
        '.com"\n        )\n    )\n)\n'
    ),
    mode="eval",
).body

original_removeparam = ast.parse(
    (
        '\n(\n    os.environ.get("DARKELF_REMOVEPAR'
        'AM") == "1"\n    and self.engine is not N'
        'one\n    and bytes(info.requestMethod()) '
        '== b"GET"\n    and qurl.scheme() in ("htt'
        'p", "https")\n    and not any(\n        is'
        '_domain(qurl.host(), d)\n        for d in'
        ' (\n            "youtube.com", "youtu.be"'
        ',\n            "googlevideo.com"\n        '
        ')\n    )\n)\n'
    ),
    mode="eval",
).body

current_shopify = extract_condition("interceptor_shopify_captcha")

current_replacement = extract_condition("interceptor_replacement_allowed")

current_removeparam = extract_condition("interceptor_removeparam_allowed")


def load_conditions():
    expressions = {
        "original_shopify": original_shopify,
        "original_replacement": original_replacement,
        "original_removeparam": original_removeparam,
        "current_shopify": current_shopify,
        "current_replacement": current_replacement,
        "current_removeparam": current_removeparam,
    }

    arguments = (
        "host",
        "fp_host",
        "scheme",
        "req_type",
        "qurl",
        "info",
        "self",
        "os",
        "is_domain",
        "interceptor_shopify_captcha",
        "interceptor_replacement_allowed",
        "interceptor_removeparam_allowed",
    )

    functions = []

    for name, expression in expressions.items():
        function = ast.FunctionDef(
            name=name,
            args=ast.arguments(
                posonlyargs=[],
                args=[ast.arg(arg=arg) for arg in arguments],
                kwonlyargs=[],
                kw_defaults=[],
                defaults=[],
            ),
            body=[ast.Return(value=expression)],
            decorator_list=[],
            type_params=[],
        )

        functions.append(function)

    module_ast = ast.Module(
        body=functions,
        type_ignores=[],
    )

    ast.fix_missing_locations(module_ast)

    with tempfile.TemporaryDirectory(prefix="darkelf-interceptor-parity-") as directory:
        path = Path(directory) / "conditions.py"
        path.write_text(
            ast.unparse(module_ast),
            encoding="utf-8",
        )

        spec = importlib.util.spec_from_file_location("darkelf_test_conditions", path)

        if spec is None or spec.loader is None:
            raise RuntimeError("Cannot load test conditions")

        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

    return module


conditions = load_conditions()

original_shopify = conditions.original_shopify
original_replacement = conditions.original_replacement
original_removeparam = conditions.original_removeparam

current_shopify = conditions.current_shopify
current_replacement = conditions.current_replacement
current_removeparam = conditions.current_removeparam


def evaluate(condition, values, failure=None):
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
        "interceptor_shopify_captcha": native.interceptor_shopify_captcha,
        "interceptor_replacement_allowed": native.interceptor_replacement_allowed,
        "interceptor_removeparam_allowed": native.interceptor_removeparam_allowed,
    }

    if not values["engine"]:
        namespace["self"].engine = None

    try:
        result = (
            "result",
            bool(condition(**namespace)),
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
    expected, original_calls = evaluate(original, values, failure)

    actual, current_calls = evaluate(current, values, failure)

    if not (actual == expected):
        raise AssertionError((values, failure, expected, actual))

    if collapse_host_reads:
        normalized = []

        for name in original_calls:
            if name == "host" and normalized and normalized[-1] == "host":
                continue

            normalized.append(name)

        original_calls = normalized

    if not (current_calls == original_calls):
        raise AssertionError((values, failure, original_calls, current_calls))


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

if not (cases == 2346):
    raise AssertionError(cases)

print(f"PASS: Interceptor evaluation-order parity ({cases:,} cases)")
