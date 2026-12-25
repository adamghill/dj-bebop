# dj-bebop

Faster Django in one line. dj-bebop installs every library in the family: the same Django, the
same output, less time per request.

| library | speeds up | status |
|---|---|---|
| [dj-mint](https://github.com/adamghill/dj-mint) | ORM reads: model hydration in Rust, compiled-SQL reuse | alpha |
| [dj-fresco](https://github.com/adamghill/dj-fresco) | `<input>` widgets, date/number formatting | alpha |
| [dj-spry](https://github.com/adamghill/dj-spry) | `runserver` reloads, forked from a pre-warmed process | development only: `[spry]` extra |

Each library promises output identical to stock Django and falls back to stock code
whenever it can't prove that. dj-bebop adds no code paths of its own; it only installs them.

**Alpha: not on PyPI yet.** To try it now, set up the checkouts in [Development](#development).
Once it's released, installing it will be:

```bash
pip install dj-bebop            # dj-mint + dj-fresco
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
```

Listing a library in `INSTALLED_APPS` next to `dj_bebop` is harmless: it is installed once.

## Admin benchmark

`just bench` (`bench/admin_bench.py`) requests eight admin pages as a logged-in superuser. Each
mode runs in its own process, modes are interleaved over 3 trials, and the best per-request
mean is reported. Before timing, it checks that every page's HTML (CSRF tokens removed) is
byte-identical to stock in every mode.

Data: 500 books (2 foreign keys, decimals, dates, datetimes, booleans), 120 authors,
51 users, 200 reviews. Django 6.1.4, Python 3.14, in-memory SQLite, macOS (Apple M1 Pro).
Measured 2026-12-18, with dj-mint `a578013` and dj-fresco 0.0.1.

| page | stock | dj-mint | dj-fresco | **dj-bebop** |
|---|---:|---:|---:|---:|
| index | 1.68 ms | 1.35x | 0.99x | **1.35x** |
| book changelist (100 rows, `list_editable`) | 53.08 ms | 1.01x | 1.80x | **1.86x** |
| book changelist, filtered + search | 13.02 ms | 1.03x | 1.36x | **1.43x** |
| book change form (10 inline reviews) | 23.49 ms | 1.03x | 2.01x | **2.16x** |
| book add form | 13.37 ms | 1.02x | 1.80x | **1.97x** |
| author changelist (100 rows) | 14.10 ms | 1.01x | 1.64x | **1.78x** |
| user changelist | 10.00 ms | 1.05x | 1.38x | **1.56x** |
| user change form | 7.86 ms | 1.08x | 1.39x | **1.56x** |

The admin spends most of its time rendering, not querying, so dj-fresco does most of the
work here: a 100-row `list_editable` changelist renders 300 widgets. dj-mint helps most on pages
with little rendering (index, user pages) and in ORM-heavy views such as APIs, which this
benchmark doesn't cover. Run-to-run noise is a few percent, so ratios within about 0.95x to
1.05x show no measurable change.

## Django's own benchmarks

`just bench-asv` (`bench/asv_bench.py`) runs benchmarks from
[django-asv](https://github.com/django/django-asv), the suite Django tracks its own performance
with, on stock Django and with dj-bebop installed. These time one operation each, so
the ratios are larger than a whole page's.

Django 6.1.4, Python 3.14, in-memory SQLite, macOS (Apple M1 Pro). Measured 2026-12-20, with
dj-mint `a578013` and dj-fresco `b3ef04f`.

| benchmark | stock | **dj-bebop** |
|---|---:|---:|
| render a 10-field form, 10 times | 11.8 ms | **5.5x** |
| render a 1-field form, 10 times | 1.47 ms | **5.0x** |
| `select_related()` | 5.09 ms | **3.3x** |
| `get()` | 1.53 ms | **3.0x** |
| `filter()` | 0.77 ms | **3.0x** |
| `iterator()` over 3,000 rows | 5.36 ms | **2.4x** |
| `values()` on 10,000 rows | 3.51 ms | **1.2x** |
| `filter().delete()`, 10 times | 0.74 ms | **0.85x** (slower) |

`filter().delete()` is a known regression, 10-19% slower than stock in repeated runs, and an
accepted trade-off
([ADR 0008](https://github.com/adamghill/dj-mint/blob/main/docs/adr/0008-writes-are-stock.md)):
dj-mint records the `filter()` in case a read follows, then leaves the write to stock Django, which
builds the filter again. That's about 10 µs per call.

There was no measurable change in `raw()` queries, `prefetch_related()`, saves, form cleaning,
`SelectDateWidget`, template rendering, the WSGI handler or URL resolving. `query_related_in`
shows 22x, but it only builds a queryset with 10,000 ids and never runs the query.

`--all` runs every django-asv benchmark, `--bench REGEX` picks some, and `--quick` does one pass
instead of two. django-asv discards the results it computes, so this doesn't check that they
match stock: `just bench` and `just test-django-suite` do.

## Tests

```bash
just test               # configuration tests + admin pages identical to stock
just test-django-suite  # Django's own test suite with every library installed
```

`test-django-suite` runs Django's test suite with dj-mint and dj-fresco both installed. Any
failure that stock doesn't also have must be in `ci/django_suite_allow.txt`, which holds the
two dj-mint tests that check stock internals.

## Development

The sibling checkouts (`../dj-mint`, `../dj-fresco`, `../dj-spry`) are editable path
dependencies via `[tool.uv.sources]`, so `uv sync` builds dj-mint's Rust extension and picks up
local changes to all three. Clone them side by side. You need [uv](https://docs.astral.sh/uv/),
[just](https://just.systems/) and a Rust toolchain:

```bash
for repo in dj-bebop dj-mint dj-fresco dj-spry django-lib-conventions; do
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
