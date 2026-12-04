#!/usr/bin/env python3
"""A small load check with no extra packages (Stage 6).

Example:
    python scripts/load_test.py --url https://ops.example.com/api/ready/ \
        --requests 500 --concurrency 25 --p95 0.5

It prints latency percentiles and the error rate, and exits nonzero when the
thresholds are missed. Point it at `/api/ready/` for a full check or at a
read-only API address with `--header "Authorization: Bearer ..."`.
"""

import argparse
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor


def one(url, headers, timeout):
    started = time.perf_counter()
    request = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=timeout) as reply:
            reply.read(1)
            code = reply.status
    except urllib.error.HTTPError as error:
        code = error.code
    except Exception:
        code = 0
    return code, time.perf_counter() - started


def percentile(values, fraction):
    if not values:
        return 0.0
    ordered = sorted(values)
    index = min(len(ordered) - 1, int(round(fraction * (len(ordered) - 1))))
    return ordered[index]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://localhost:8000/api/health/")
    parser.add_argument("--requests", type=int, default=200)
    parser.add_argument("--concurrency", type=int, default=20)
    parser.add_argument("--p95", type=float, default=0.5, help="seconds")
    parser.add_argument(
        "--max-error-rate", type=float, default=0.01, help="0.01 is one percent"
    )
    parser.add_argument("--timeout", type=float, default=10)
    parser.add_argument("--header", action="append", default=[])
    args = parser.parse_args()

    headers = {}
    for item in args.header:
        name, _, value = item.partition(":")
        if name.strip():
            headers[name.strip()] = value.strip()

    batches = (args.requests + args.concurrency - 1) // args.concurrency
    jobs = [args.url] * args.requests
    started = time.perf_counter()
    with ThreadPoolExecutor(max_workers=args.concurrency) as pool:
        results = list(pool.map(lambda url: one(url, headers, args.timeout), jobs))
    elapsed = time.perf_counter() - started

    latencies = [latency for _, latency in results]
    good = sum(1 for code, _ in results if 200 <= code < 300)
    errors = len(results) - good
    error_rate = errors / len(results) if results else 1.0
    p95 = percentile(latencies, 0.95)

    print(f"requests:   {len(results)} in {elapsed:.2f}s ({len(results)/elapsed:.1f}/s)")
    print(f"good:       {good}")
    print(f"errors:     {errors} ({error_rate:.2%})")
    print(f"latency:    p50={percentile(latencies, 0.5):.3f}s p95={p95:.3f}s "
          f"p99={percentile(latencies, 0.99):.3f}s")
    print(f"concurrency: {args.concurrency}  batches: {batches}")

    failed = error_rate > args.max_error_rate or p95 > args.p95
    if failed:
        print("FAILED: load thresholds were missed.", file=sys.stderr)
        return 1
    print("PASSED: load thresholds were met.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
