# dj-bebop

Faster Django in one line. dj-bebop installs every library in the family: the same Django, the
same output, less time per request.

| library | speeds up | status |
|---|---|---|
| [dj-mint](https://github.com/adamghill/dj-mint) | ORM reads: model hydration in Rust, compiled-SQL reuse | alpha |
| [dj-fresco](https://github.com/adamghill/dj-fresco) | `<input>` widgets, date/number formatting | alpha |
| [dj-encore](https://github.com/adamghill/dj-encore) | JSON with `DjangoJSONEncoder`: `JsonResponse`, `json_script`, `JSONField(encoder=...)` | alpha |
| [dj-spry](https://github.com/adamghill/dj-spry) | `runserver` reloads, forked from a pre-warmed process | development only: `[spry]` extra |

Each library promises output identical to stock Django and falls back to stock code
whenever it can't prove that. dj-bebop adds no code paths of its own; it only installs them.

## Getting started

```bash
pip install dj-bebop            # dj-mint + dj-fresco + dj-encore
pip install "dj-bebop[spry]"   # + dj-spry, for development machines
```

```python
INSTALLED_APPS = [
    ...,
    "dj_bebop",
]
```

```bash
python manage.py dev   # dj-spry's server, same arguments as runserver (needs [spry])
```

## Settings

dj-bebop has no settings of its own. Each library keeps its own, kill switch included:

```python
DJ_MINT = {"ENABLED": True, "LAZY": True}
DJ_FRESCO = {"ENABLED": True, "WIDGETS": True, "DATES": True, "NUMBERS": True}
DJ_ENCORE = {"ENABLED": True, "PATCH": True, "ENCODE_PAYLOAD": True}
```

Listing a library in `INSTALLED_APPS` next to `dj_bebop` is harmless: it is installed once.

## Admin benchmark

`just bench` (`bench/admin_bench.py`) requests eight admin pages as a logged-in superuser. Each
mode runs in its own process, modes are interleaved over 3 trials, and the best per-request
mean is reported. Before timing, it checks that every page's HTML (CSRF tokens removed) is
byte-identical to stock in every mode.

Data: 500 books (2 foreign keys, decimals, dates, datetimes, booleans), 120 authors,
51 users, 200 reviews. Django 6.1.4, Python 3.14, in-memory SQLite, macOS (Apple M1 Pro).
Measured 2026-12-28, with dj-mint 0.2.0, dj-fresco 0.1.0 and dj-encore 0.1.0.

| page | stock | dj-mint | dj-fresco | **dj-bebop** |
|---|---:|---:|---:|---:|
| index | 1.70 ms | 1.36x | 1.06x | **1.45x** |
| book changelist (100 rows, `list_editable`) | 52.57 ms | 1.02x | 2.01x | **2.10x** |
| book changelist, filtered + search | 12.77 ms | 1.04x | 1.49x | **1.57x** |
| book change form (10 inline reviews) | 19.90 ms | 1.03x | 1.86x | **1.96x** |
| book add form | 11.97 ms | 1.04x | 1.73x | **1.83x** |
| author changelist (100 rows) | 13.96 ms | 1.04x | 2.09x | **2.24x** |
| user changelist | 9.54 ms | 1.05x | 1.64x | **1.81x** |
| user change form | 7.66 ms | 1.09x | 1.41x | **1.59x** |

The admin spends most of its time rendering, not querying, so dj-fresco does most of the
work here: a 100-row `list_editable` changelist renders 300 widgets. dj-mint helps most on pages
with little rendering (index, user pages). dj-encore has no column: these pages encode no JSON that
it speeds up. Run-to-run noise is a few percent, so ratios within about 0.95x to
1.05x show no measurable change.

## JSON benchmark

`just bench-json` (`bench/json_bench.py`) times what an app does with JSON: views that return rows
from `.values()` in a `JsonResponse`, a template with `json_script`, `JSONField` writes and
`serializers.serialize()`. The views are requested through the test client, so the times include
the query and the middleware. Each mode runs in its own process, modes are interleaved over 6
trials, and the median is reported. Before timing, it checks that every output is byte-identical
to stock in every mode.

Each row has two datetimes, a `Decimal`, a UUID, two strings and two integers. Django 6.1.4,
Python 3.14, in-memory SQLite, macOS (Apple M1 Pro). Measured 2026-12-28, with dj-mint 0.2.0,
dj-fresco 0.1.0 and dj-encore 0.1.0.

| case | stock | dj-mint | dj-encore | **dj-bebop** |
|---|---:|---:|---:|---:|
| `JsonResponse`, 1 row | 0.24 ms | 1.77x | 1.03x | **1.87x** |
| `JsonResponse`, 25 rows | 0.39 ms | 1.22x | 1.28x | **1.72x** |
| `JsonResponse`, 100 rows | 0.96 ms | 1.11x | 1.55x | **1.81x** |
| `JsonResponse`, 1,000 rows | 7.96 ms | 1.03x | 1.72x | **1.85x** |
| `JsonResponse`, 10,000 rows | 77.64 ms | 1.03x | 1.72x | **1.81x** |
| `json_script` in a template, 100 rows | 1.01 ms | 1.10x | 1.50x | **1.76x** |
| `JSONField(encoder=DjangoJSONEncoder)`, `bulk_create` of 1,000 rows | 20.33 ms | 1.00x | 1.22x | **1.21x** |
| `serializers.serialize("json")`, 1,000 rows | 27.20 ms | 1.09x | 1.09x | **1.19x** |

dj-mint saves a fixed cost per query, so it matters most for a few rows; dj-encore saves time on
every row. Rows with no datetimes, `Decimal`s or UUIDs gain less. Django REST framework's
`JSONRenderer` has its own encoder, so dj-encore doesn't change it.

## Django's own benchmarks

`just bench-asv` (`bench/asv_bench.py`) runs benchmarks from
[django-asv](https://github.com/django/django-asv), the suite Django tracks its own performance
with, on stock Django and with dj-bebop installed. These time one operation each, so
the ratios are larger than a whole page's.

Django 6.1.4, Python 3.14, in-memory SQLite, macOS (Apple M1 Pro). Measured 2026-12-28, with
dj-mint 0.2.0, dj-fresco 0.1.0 and dj-encore 0.1.0.

| benchmark | stock | **dj-bebop** |
|---|---:|---:|
| render a 10-field form, 10 times | 11.5 ms | **6.3x** |
| render a 1-field form, 10 times | 1.42 ms | **5.6x** |
| `select_related()` | 5.11 ms | **3.3x** |
| `filter()` | 0.76 ms | **3.0x** |
| `get()` | 1.54 ms | **2.9x** |
| `iterator()` over 3,000 rows | 5.26 ms | **2.3x** |
| `values()` on 10,000 rows | 3.49 ms | **1.2x** |
| render a template | 0.39 ms | **1.1x** |
| `filter().delete()`, 10 times | 0.72 ms | **0.86x** (slower) |

`filter().delete()` is a known regression, 10-19% slower than stock in repeated runs, and an
accepted trade-off
([ADR 0008](https://github.com/adamghill/dj-mint/blob/main/docs/adr/0008-writes-are-stock.md)):
dj-mint records the `filter()` in case a read follows, then leaves the write to stock Django, which
builds the filter again. That's about 10 µs per call.

There was no measurable change in `raw()` queries, `prefetch_related()`, saves, form cleaning,
`SelectDateWidget`, the WSGI handler or URL resolving. `query_related_in`
shows 22x, but it only builds a queryset with 10,000 ids and never runs the query.

`--all` runs every django-asv benchmark, `--bench REGEX` picks some, and `--quick` does one pass
instead of two. django-asv discards the results it computes, so this doesn't check that they
match stock: `just bench`, `just bench-json` and `just test-django-suite` do.

## Tests

```bash
just test               # configuration tests + admin pages and JSON identical to stock
just test-django-suite  # Django's own test suite with every library installed
```

`test-django-suite` runs Django's test suite with dj-mint, dj-fresco and dj-encore installed. Any
failure that stock doesn't also have must be in `ci/django_suite_allow.txt`, which holds the
two dj-mint tests that check stock internals.

## Development

The sibling checkouts (`../dj-mint`, `../dj-fresco`, `../dj-encore`, `../dj-spry`) are editable
path dependencies via `[tool.uv.sources]`, so `uv sync` builds the Rust extensions of dj-mint and
dj-encore and picks up local changes to all four. Clone them side by side. You need
[uv](https://docs.astral.sh/uv/), [just](https://just.systems/) and a Rust toolchain:

```bash
for repo in dj-bebop dj-mint dj-fresco dj-encore dj-spry django-lib-conventions; do
  git clone "https://github.com/adamghill/$repo.git"
done
cd dj-bebop
just sync
just check
```

django-lib-conventions is optional. It holds the Django-suite recipes and the conventions these
libraries follow.

## License

MIT
