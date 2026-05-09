"""
Task 4: Concurrent Image Size Checker
======================================

You need to check the HTTP status and Content-Length of a list of image URLs.
Doing it sequentially is slow — implement three concurrent approaches and
compare their execution time.

Requirements:
    1. `check_sequential(urls)` — check URLs one by one (baseline).
    2. `check_with_threads(urls)` — use ThreadPoolExecutor for I/O parallelism.
    3. `check_with_async(urls)` — use asyncio + aiohttp for async I/O.

Each function must return a list of dicts:
    {"url": str, "status": int, "content_length": int | None}

Compare the execution times of all three approaches.

NOTE: If you don't have aiohttp installed, you can install it:
    pip install aiohttp

Expected output:
    - Sequential: ~5-10s (depends on network)
    - Threads:    ~1-2s
    - Async:      ~1-2s
"""

import time
import asyncio
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen, Request


URLS = [
    "https://picsum.photos/200/300",
    "https://picsum.photos/400/600",
    "https://picsum.photos/800/600",
    "https://picsum.photos/1200/800",
    "https://picsum.photos/300/300",
    "https://picsum.photos/500/500",
    "https://picsum.photos/640/480",
    "https://picsum.photos/1920/1080",
]

HEADERS = {"User-Agent": "Mozilla/5.0 (task-4-concurrency)"}


# ---------------------------------------------------------------------------
# Helper: check a single URL (for sequential & threaded approaches)
# ---------------------------------------------------------------------------
def check_single_url(url: str) -> dict:
    try:
        req = Request(url, headers=HEADERS, method='GET')
        with urlopen(req, timeout=5) as response:
            return {
                "url": url,
                "status": response.status,
                "size": response.headers.get('Content-Length'),
                "error": None
            }
    except Exception as e:
        return {
            "url": url,
            "status": None,
            "size": None,
            "error": str(e)
        }

# ---------------------------------------------------------------------------
# Approach 1: Sequential
# ---------------------------------------------------------------------------
def check_sequential(urls: list[str]) -> list[dict]:
    results = []
    for url in urls:
        result = check_single_url(url)
        results.append(result)
    return results
# ---------------------------------------------------------------------------
# Approach 2: ThreadPoolExecutor
# ---------------------------------------------------------------------------
def check_with_threads(urls: list[str]) -> list[dict]:
    max_workers = min(len(urls), 8)

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        results = list(executor.map(check_single_url, urls))

    return results
# ---------------------------------------------------------------------------
# Approach 3: asyncio + aiohttp
# ---------------------------------------------------------------------------
async def check_single_url_async(session, url: str) -> dict:
    try:

        async with session.get(url, headers = HEADERS, timeout=5) as response:
            return {
                "url": url,
                "status": response.status,
                "size": response.headers.get('Content-Length'),
                "error": None
            }
    except Exception as e:
        return {
            "url": url,
            "status": None,
            "size": None,
            "error": str(e)
        }


async def check_with_async_impl(urls: list[str]) -> list[dict]:

    async with aiohttp.ClientSession() as session:
        tasks = [check_single_url_async(session, url) for url in urls]

        results = await asyncio.gather(*tasks)
    return results

def check_with_async(urls: list[str]) -> list[dict]:

    return asyncio.run(check_with_async_impl(urls))


# ---------------------------------------------------------------------------
# Benchmark helper
# ---------------------------------------------------------------------------
def benchmark(name: str, func, urls: list[str]):
    """Run a check function, measure time, print results."""
    print(f"\n{'=' * 50}")
    print(f"  {name}")
    print(f"{'=' * 50}")

    start = time.perf_counter()
    results = func(urls)
    elapsed = time.perf_counter() - start

    for r in results:
        length = r["content_length"] or "unknown"
        print(f"  [{r['status']}] {r['url'][:50]:50s} — {length} bytes")

    print(f"\n  ⏱ Time: {elapsed:.2f}s")
    return elapsed


# ---------------------------------------------------------------------------
# Run & compare
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("Checking", len(URLS), "URLs...\n")

    t_seq = benchmark("1. Sequential", check_sequential, URLS)
    t_thr = benchmark("2. ThreadPoolExecutor", check_with_threads, URLS)
    t_aio = benchmark("3. asyncio + aiohttp", check_with_async, URLS)

    print(f"\n{'=' * 50}")
    print(f"  Summary")
    print(f"{'=' * 50}")
    print(f"  Sequential:  {t_seq:.2f}s")
    print(f"  Threads:     {t_thr:.2f}s (x{t_seq / t_thr:.1f} faster)")
    print(f"  Async:       {t_aio:.2f}s (x{t_seq / t_aio:.1f} faster)")

