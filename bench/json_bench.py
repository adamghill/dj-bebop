"""JSON timings: stock Django vs dj-mint, dj-encore and dj-bebop (every library).

    .venv/bin/python bench/json_bench.py [--quick] [--trials N]

Like admin_bench.py: each mode runs in its own process, and modes are interleaved across
trials, in alternating order. The time per case is the median over batches, then over trials.
dj-fresco alone is left out: it doesn't touch JSON.

Before timing, every case's output must be identical in all modes.
"""

import argparse
import datetime as dt
import gc
import hashlib
import json
import os
import statistics
import subprocess
import sys
import time
import uuid
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODES = ["stock", "mint", "encore", "bebop"]
ROWS = 10_000
BASE = dt.datetime(2026, 3, 8, 7, 30, 15, 123456, tzinfo=dt.UTC)


def order(i):
    from project.shop.models import Order

    return Order(
        uuid=uuid.UUID(int=i),
        number=f"ORD-{i:05}",
        customer=f"Customer {i} é",
        quantity=1 + i % 15,
        total=Decimal(f"{i}.50"),
        created=BASE + dt.timedelta(seconds=i),
        updated=BASE + dt.timedelta(seconds=i, milliseconds=7),
        details={
            "discount": Decimal(f"{i % 20}.99"),
            "shipped_at": BASE - dt.timedelta(days=i % 365),
            "returns": dt.timedelta(days=30),
            "warehouse": uuid.UUID(int=i % 50),
            "tags": ["gift", "priority"],
        },
    )


def setup(mode):
    """Return {case: (function to time, function whose result is compared with stock's)}."""
    os.environ["BENCH_MODE"] = mode
    os.environ["DJANGO_SETTINGS_MODULE"] = "project.settings"
    sys.path.insert(0, str(HERE))
    import django

    django.setup()
    from django.core import serializers
    from django.db import connection, transaction
    from django.test import Client

    from project.shop.models import Order

    with connection.schema_editor() as editor:
        editor.create_model(Order)
    Order.objects.bulk_create([order(i) for i in range(ROWS)], batch_size=1000)
    client = Client()

    def get(url):
        def run():
            response = client.get(url)
            assert response.status_code == 200, (url, response.status_code)
            return response.content

        return run, run

    new = [order(ROWS + i) for i in range(1000)]

    def bulk_create():
        with transaction.atomic():
            Order.objects.bulk_create(new)
            transaction.set_rollback(True)  # each run starts from the same table

    def bulk_create_values():
        field = Order._meta.get_field("details")
        return repr([field.get_db_prep_save(o.details, connection) for o in new]).encode()

    def serialize():
        return serializers.serialize("json", Order.objects.all()[:1000]).encode()

    return {
        "JsonResponse, 1 row": get("/orders/1.json"),
        "JsonResponse, 25 rows": get("/orders.json?limit=25"),
        "JsonResponse, 100 rows": get("/orders.json?limit=100"),
        "JsonResponse, 1,000 rows": get("/orders.json?limit=1000"),
        "JsonResponse, 10,000 rows": get("/orders.json?limit=10000"),
        "json_script in a template, 100 rows": get("/orders?limit=100"),
        "JSONField bulk_create, 1,000 rows": (bulk_create, bulk_create_values),
        "serialize('json'), 1,000 rows": (serialize, serialize),
    }


def timed(fn, budget):
    """Median ms per call, over batches of ~20 ms for `budget` seconds after a warm-up."""
    for _ in range(3):
        fn()
    start = time.perf_counter()
    fn()
    number = max(1, int(0.02 / (time.perf_counter() - start)))
    times = []
    end = time.perf_counter() + budget
    while len(times) < 3 or time.perf_counter() < end:
        gc.collect()  # else a collection lands on some batches and not others
        start = time.perf_counter()
        for _ in range(number):
            fn()
        times.append((time.perf_counter() - start) / number * 1000)
    return statistics.median(times)


def worker(mode, budget):
    """Child process: {case: median ms}, or {case: output hash} when budget is 0."""
    cases = setup(mode)
    if budget == 0:
        return {name: hashlib.sha256(check()).hexdigest() for name, (_, check) in cases.items()}
    return {name: timed(fn, budget) for name, (fn, _) in cases.items()}


def run(mode, budget=0.2, check=False):
    cmd = [sys.executable, __file__, "--worker", mode, "--budget", str(0 if check else budget)]
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=HERE)
    if result.returncode:
        sys.exit(f"{mode} worker failed:\n{result.stderr}")
    return json.loads(result.stdout)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--worker")
    p.add_argument("--budget", type=float, default=0.2, help="seconds per case and trial")
    p.add_argument("--trials", type=int, default=6)
    p.add_argument("--quick", action="store_true")
    args = p.parse_args()

    if args.worker:
        print(json.dumps(worker(args.worker, args.budget)))
        return
    if args.quick:
        args.trials = 2

    hashes = {mode: run(mode, check=True) for mode in MODES}
    for case, digest in hashes["stock"].items():
        differ = [m for m in MODES if hashes[m][case] != digest]
        if differ:
            sys.exit(f"{case}: output differs from stock in {differ}")
    print(f"Output identical to stock in all modes for {len(hashes['stock'])} cases.\n")

    trials = {mode: [] for mode in MODES}
    for trial in range(args.trials):
        for mode in MODES if trial % 2 == 0 else reversed(MODES):
            trials[mode].append(run(mode, args.budget))
        print(f"trial {trial + 1}/{args.trials} done", file=sys.stderr)

    import django

    print(f"Django {django.get_version()}, Python {sys.version.split()[0]}, SQLite in memory")
    print("median ms; speedup vs stock in parentheses; spread is the widest across trials\n")
    header = f"{'case':36} {'stock':>8} {'mint':>15} {'encore':>15} {'dj-bebop':>15} {'spread':>7}"
    print(header)
    print("-" * len(header))
    for case in hashes["stock"]:
        times = {mode: [t[case] for t in trials[mode]] for mode in MODES}
        mid = {mode: statistics.median(ts) for mode, ts in times.items()}
        spread = max((max(ts) - min(ts)) / mid[mode] for mode, ts in times.items())
        cells = [f"{mid[m]:7.2f} ({mid['stock'] / mid[m]:4.2f}x)" for m in MODES[1:]]
        print(f"{case:36} {mid['stock']:8.2f} {' '.join(cells)} {spread:7.0%}")


if __name__ == "__main__":
    main()
