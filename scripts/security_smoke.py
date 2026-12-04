#!/usr/bin/env python3
"""Unauthenticated security checks against a running deployment (Stage 6).

It checks that private endpoints refuse anonymous callers, that browser
protection headers are present, that an unknown website cannot read responses,
and that health answers do not expose settings. It never sends a token.

    python scripts/security_smoke.py --base https://ops.example.com/api
"""

import argparse
import json
import sys
import urllib.error
import urllib.request


def call(url, method="GET", origin=None):
    headers = {"Accept": "application/json"}
    if origin:
        headers["Origin"] = origin
    data = b"{}" if method == "POST" else None
    if data:
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=10) as reply:
            return reply.status, dict(reply.headers), reply.read(5000)
    except urllib.error.HTTPError as error:
        return error.code, dict(error.headers), error.read(5000)
    except Exception as error:
        return 0, {}, str(error).encode()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="http://localhost:8000/api")
    args = parser.parse_args()
    base = args.base.rstrip("/")
    failures = []
    checks = 0

    def expect(name, condition, detail=""):
        nonlocal checks
        checks += 1
        if condition:
            print(f"ok   {name}")
        else:
            print(f"FAIL {name} {detail}")
            failures.append(name)

    for path in ("/query/", "/actions/pending/", "/mcp/servers/", "/events/"):
        status, _, _ = call(base + path)
        expect(f"{path} refuses anonymous callers", status in (401, 403), f"got {status}")

    status, _, body = call(base + "/health/")
    expect("/health/ is available", status == 200, f"got {status}")
    expect("health has no settings or paths", b"SECRET" not in body and b"/app" not in body)

    if status:
        headers = {key.lower(): value for key, value in call(base + "/health/")[1].items()}
        expect(
            "X-Content-Type-Options is nosniff",
            headers.get("x-content-type-options") == "nosniff",
        )
        expect("X-Frame-Options denies framing", headers.get("x-frame-options", "").upper() == "DENY")

    status, headers, _ = call(base + "/health/", origin="https://evil.invalid")
    allowed = {key.lower(): value for key, value in headers.items()}.get(
        "access-control-allow-origin", ""
    )
    expect("an unknown website is not allowed to read answers", allowed != "https://evil.invalid")

    status, _, body = call(base + "/ready/")
    if status not in (200, 503):
        expect("/ready/ answers", False, f"got {status}")
    else:
        try:
            payload = json.loads(body)
            expect("readiness names no internals", set(payload) <= {"status", "unavailable"})
        except ValueError:
            expect("readiness returns JSON", False)

    print(f"\n{checks - len(failures)}/{checks} checks passed")
    if failures:
        print("FAILED: " + ", ".join(failures), file=sys.stderr)
        return 1
    print("PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
