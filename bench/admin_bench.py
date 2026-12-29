"""Admin page timings: stock Django vs dj-mint, dj-fresco and dj-bebop (all three
libraries; dj-encore alone is left out: these pages encode no JSON it speeds up).

    .venv/bin/python bench/admin_bench.py [--quick] [--trials N] [--json out.json]

Each mode runs in its own process (BENCH_MODE picks INSTALLED_APPS; nothing is
patched in the stock process), and modes are interleaved across trials so drift
affects them equally. Every page is requested through the test Client as a logged-in
superuser, against the same deterministic data in in-memory SQLite. The reported time
per page is the best per-request mean over all rounds and trials.

Before timing, every page's HTML (CSRF tokens removed) must be identical in all modes.
"""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODES = ["stock", "mint", "fresco", "bebop"]
CSRF = re.compile(rb'(name="csrfmiddlewaretoken" value=")[^"]+"')


def normalize(content):
    return CSRF.sub(rb'\1"', content)


def setup(mode):
    os.environ["BENCH_MODE"] = mode
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "project.settings")
    sys.path.insert(0, str(HERE))
    import django

    django.setup()
    from django.test import Client

    from project import data

    client = Client()
    client.force_login(data.create())
    data.freeze_last_login()
    return client


def get(client, url):
    response = client.get(url)
    assert response.status_code == 200, (url, response.status_code)
    return response.content


def worker(mode, rounds, n):
    """Child process: print {page: best mean seconds} (or page hashes) as JSON."""
    from pages import PAGES

    client = setup(mode)
    if n == 0:
        out = {}
        for name, url in PAGES.items():
            out[name] = hashlib.sha256(normalize(get(client, url))).hexdigest()
        return out

    out = {}
    for name, url in PAGES.items():
        for _ in range(max(5, n // 5)):
            get(client, url)
        best = float("inf")
        for _ in range(rounds):
            t = time.perf_counter()
            for _ in range(n):
                get(client, url)
            best = min(best, (time.perf_counter() - t) / n)
        out[name] = best
    return out


def run(mode, rounds, n):
    cmd = [sys.executable, __file__, "--worker", mode, "--rounds", str(rounds), "--n", str(n)]
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=HERE)
    if result.returncode:
        sys.exit(f"{mode} worker failed:\n{result.stderr}")
    return json.loads(result.stdout)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--worker")
    p.add_argument("--rounds", type=int, default=5)
    p.add_argument("--n", type=int, default=30)
    p.add_argument("--trials", type=int, default=3)
    p.add_argument("--quick", action="store_true")
    p.add_argument("--json")
    args = p.parse_args()

    if args.worker:
        print(json.dumps(worker(args.worker, args.rounds, args.n)))
        return
    if args.quick:
        args.rounds, args.n, args.trials = 3, 10, 1

    hashes = {mode: run(mode, 0, 0) for mode in MODES}
    for page, digest in hashes["stock"].items():
        differ = [m for m in MODES if hashes[m][page] != digest]
        if differ:
            sys.exit(f"{page}: HTML differs from stock in {differ}")
    print(f"HTML identical to stock in all modes for {len(hashes['stock'])} pages.\n")

    best = {mode: {} for mode in MODES}
    for trial in range(args.trials):
        for mode in MODES:
            for page, secs in run(mode, args.rounds, args.n).items():
                best[mode][page] = min(best[mode].get(page, float("inf")), secs)
        print(f"trial {trial + 1}/{args.trials} done", file=sys.stderr)

    import django

    print(f"Django {django.get_version()}, Python {sys.version.split()[0]}, SQLite in memory")
    print("ms per request (best); speedup vs stock in parentheses\n")
    header = f"{'page':44} {'stock':>8} {'mint':>15} {'fresco':>15} {'dj-bebop':>15}"
    print(header)
    print("-" * len(header))
    for page in best["stock"]:
        s = best["stock"][page]
        cells = [f"{s * 1e3:8.2f}"]
        for mode in MODES[1:]:
            t = best[mode][page]
            cells.append(f"{t * 1e3:7.2f} ({s / t:4.2f}x)")
        print(f"{page:44} " + " ".join(cells))

    if args.json:
        Path(args.json).write_text(json.dumps(best, indent=2))


if __name__ == "__main__":
    main()
