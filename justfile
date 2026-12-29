import? '../django-lib-conventions/django-suite.justfile'
import? '../django-lib-conventions/release.justfile'

src := "src/dj_bebop"

# List commands
_default:
    just --list --unsorted --justfile {{ justfile() }}

# Install dependencies (sibling checkouts, editable; builds the Rust extensions of dj-mint and dj-encore)
sync:
    uv sync
    uvx prek install

# dj-bebop tests, including the admin identity check
test *ARGS:
    .venv/bin/python -m pytest {{ ARGS }}

# The lines and branches the tests miss: test them, delete them, or leave them on purpose
coverage *ARGS:
    .venv/bin/python -m pytest --cov=dj_bebop {{ ARGS }}

# The CI matrix (python x django) locally, via nox + uv, against the sibling checkouts.
# e.g. `just matrix -s tests-3.13`
matrix *ARGS="-s tests":
    uvx nox {{ ARGS }}

# Admin page timings: stock vs dj-mint vs dj-fresco vs dj-bebop
bench *ARGS:
    .venv/bin/python bench/admin_bench.py {{ ARGS }}

# JSON timings (JsonResponse, json_script, JSONField, serializers): stock vs dj-mint vs dj-encore vs dj-bebop
bench-json *ARGS:
    env -u PYTHONDONTWRITEBYTECODE .venv/bin/python bench/json_bench.py {{ ARGS }}

# Django's own benchmarks (django-asv): stock vs dj-bebop. `--quick`, `--all`, `--bench REGEX`
bench-asv *ARGS:
    .venv/bin/python bench/asv_bench.py {{ ARGS }}

# Lint Python
lint:
    .venv/bin/ruff check src tests bench ci noxfile.py
    .venv/bin/ruff format --check src tests bench ci noxfile.py

# Format Python
fmt:
    .venv/bin/ruff format src tests bench ci noxfile.py
    .venv/bin/ruff check --fix src tests bench ci noxfile.py

# Functions with a cyclomatic complexity over MAX: a reason to look, not to split. Never fails
complexity MAX="10":
    .venv/bin/ruff check --select C901 --config "lint.mccabe.max-complexity={{ MAX }}" --output-format concise --exit-zero src

# Type-check the package code with ty (tests are left out: Django's dynamic attributes)
type *ARGS="src":
    .venv/bin/ty check {{ ARGS }}

# Lint, type-check and test: run before you commit
check: lint type test

# Build the sdist and wheel into dist/
build:
    rm -rf dist && uv build

# Django's own test suite: test-django-suite, test-django-suite-all (django-lib-conventions'
# django-suite.justfile)
suite_settings := "djbebop_sqlite"
suite_runtests_args := "--parallel=auto"
suite_packages := '-e "$ROOT/../dj-mint" -e "$ROOT/../dj-fresco" -e "$ROOT/../dj-encore"'
