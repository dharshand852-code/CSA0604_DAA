"""DAA Assignment 1: linear, recursive binary, and chained hash search."""
from __future__ import annotations

import random
import statistics
import time


def linear_search(records: list[int], key: int) -> int | None:
    """Return key by sequential scan, or None when absent."""
    for value in records:
        if value == key:
            return value
    return None


def binary_search(records: list[int], key: int, low: int, high: int) -> int | None:
    """Recursive binary search over an ascending list."""
    if low > high:
        return None
    middle = (low + high) // 2
    if records[middle] == key:
        return records[middle]
    if key < records[middle]:
        return binary_search(records, key, low, middle - 1)
    return binary_search(records, key, middle + 1, high)


def build_hash(records: list[int]) -> list[list[int]]:
    """Build separate-chaining buckets with load factor below one half."""
    bucket_count = 2 * len(records) + 1
    buckets: list[list[int]] = [[] for _ in range(bucket_count)]
    for value in records:
        buckets[value % bucket_count].append(value)
    return buckets


def hash_search(buckets: list[list[int]], key: int) -> int | None:
    """Search one bucket and verify full-key equality."""
    for value in buckets[key % len(buckets)]:
        if value == key:
            return value
    return None


def main() -> None:
    rng = random.Random(42)
    print("DAA Assignment 1 - search algorithms")
    print("n       linear_us  binary_us  hash_us  sort_ms  hash_build_ms")
    for n in (1_000, 10_000, 100_000, 1_000_000):
        records = rng.sample(range(1, 20 * n), n)
        t0 = time.perf_counter()
        ordered = sorted(records)
        sort_ms = (time.perf_counter() - t0) * 1000
        t0 = time.perf_counter()
        buckets = build_hash(records)
        build_ms = (time.perf_counter() - t0) * 1000
        queries = [records[0], records[-1], ordered[n // 2], 0]
        queries += rng.sample(records, 16) + [-i for i in range(1, 21)]
        assert len(queries) == 40
        expected = lambda k: k if k > 0 else None
        methods = (
            lambda k: linear_search(records, k),
            lambda k: binary_search(ordered, k, 0, n - 1),
            lambda k: hash_search(buckets, k),
        )
        for method in methods:
            assert all(method(k) == expected(k) for k in queries)
        timings: list[float] = []
        for method in methods:
            trials = []
            for _ in range(5):
                t0 = time.perf_counter_ns()
                for key in queries:
                    method(key)
                trials.append((time.perf_counter_ns() - t0) / len(queries) / 1000)
            timings.append(statistics.median(trials))
        print(f"{n:<7} {timings[0]:>9.3f} {timings[1]:>10.3f} {timings[2]:>8.3f}"
              f" {sort_ms:>8.3f} {build_ms:>14.3f}")
    print("PASS: search results matched expected values at all four sizes.")
    print("Note: timings are machine-dependent microbenchmarks, not service SLOs.")


if __name__ == "__main__":
    main()
