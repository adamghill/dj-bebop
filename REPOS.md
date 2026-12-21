# Repos

The dj-bebop libraries. Every repo is checked out next to this one, in the same parent folder. Each
is its own git repo with its own history and CI: commit in the repo you changed, one commit per
repo for a change that spans several. Read a repo's `AGENTS.md` before changing it.

A library that isn't public yet is listed in `REPOS.local.md` instead (gitignored), and isn't named
in a committed file or a commit message.

## dj-mint

Rust fast path for Django ORM reads: model hydration in Rust, and reuse of compiled SQL for query
shapes seen before.

- Path: `../dj-mint`
- Remote: `git@github.com:adamghill/dj-mint.git`. Clone it there if missing.
- Package: `dj-mint`, module `dj_mint`, settings `DJ_MINT`. Built with maturin, so it needs `cargo`.
- Layout: `src/` (Rust: `lib.rs`, `convert.rs`, `iter.rs`, ...), `python/dj_mint/` (the Python
  side), `tests/` (`unit`, fuzz, `bench`), `ci/` (Django-suite settings for SQLite and Postgres,
  valgrind), `.github/workflows/`.
- Commands: `just build`, `just test`, `just test-postgres`, `just matrix`, `just bench-table`,
  `just bench-calls`, `just test-django-suite`, `just test-django-suite-all`.
- In dj-bebop: a runtime dependency.

## dj-fresco

Byte-identical fast paths for Django's UI layer: rendering of the built-in form widgets,
`dateformat` and number localisation. It does not replace the template engine (that is
django-rusty-templates' job).

- Path: `../dj-fresco`
- Remote: `git@github.com:adamghill/dj-fresco.git`. Clone it there if missing.
- Package: `dj-fresco`, module `dj_fresco`, settings `DJ_FRESCO` (switches `ENABLED`, `WIDGETS`,
  `DATES`, `NUMBERS`, `IGNORE_TEST_INSTRUMENTATION`, `ALLOW_UNTESTED_DJANGO`).
- Layout: `src/dj_fresco/` (`widgets.py`, `dates.py`, `numbers.py`, `patching.py`,
  `selfcheck.py`, `checks.py`), `tests/unit`, `tests/bench`, `tests/testapp`, `ci/`
  (`mutation_check.py`, Django-suite settings).
- Commands: `just test`, `just fuzz`, `just mutations`, `just bench`, `just bench-engines`,
  `just lint`, `just test-django-suite`, `just test-django-suite-all`.
- In dj-bebop: a runtime dependency.

## dj-spry

A Django dev server, `manage.py dev`. A *zygote* process holds the framework imports and the
listening socket, and forks a new server for each reload. It was called dj-dev before the rename.

- Path: `../dj-spry`
- Remote: `git@github.com:adamghill/dj-spry.git`. Clone it there if missing.
- Package: `dj-spry`, module `dj_spry`, console script `dj-spry`. Configured with environment
  variables (`DJ_SPRY_WARM`, `DJ_SPRY_PARTIAL`), not a settings dict.
- Layout: `src/dj_spry/` (`supervisor.py`, `zygote.py`, `child.py`, `preload.py`,
  `partial.py`), `example/` (a project to try it on; tests copy it, never edit it in place),
  `tests/`, `bench/reload.py`.
- Commands: `just sync`, `just test`, `just bench`, `just check`, as in its `AGENTS.md`.
- In dj-bebop: the `[spry]` extra. `dj_bebop` re-exports its `dev` command.

## dj-encore

Django's `DjangoJSONEncoder` in Rust: the same output as `json.dumps(obj,
cls=DjangoJSONEncoder)`, patched into `DjangoJSONEncoder.encode` and `.default`. Payloads of
builtins and Django's types are encoded in Rust (~7x on datetime-heavy rows), giving up to stock
before any user code runs; otherwise `default` is native (~3x). Design: `docs/plan.md`;
decisions: `docs/adr/`.

- Path: `../dj-encore`
- Remote: `git@github.com:adamghill/dj-encore.git`. Clone it there if missing.
- Package: `dj-encore`, module `dj_encore`, settings `DJ_ENCORE` (`ENABLED`, `PATCH`,
  `NATIVE_TYPES`, `NATIVE_ENCODE`). Builds with maturin, per-Python wheels (no abi3).
- Layout: `src/lib.rs` (the engine), `src/narrow.rs` (the narrow encoder), `python/dj_encore/` (`encoder.py`, `selfcheck.py`,
  `patching.py`, `conf.py`, `apps.py`), `tests/unit`, `tests/bench`, `ci/` (Django-suite settings, mutation check),
  `docs/plan.md`, `docs/adr/`, `docs/research/`.
- Commands: `just sync`, `just test`, `just fuzz`, `just matrix`, `just bench`,
  `just compare` (json, simplejson, ujson, orjson, msgspec), `just bench-micro`,
  `just mutation-check`, `just lint`,
  `just type`, `just rust`, `just check`, `just test-django-suite`.
- In dj-bebop: not yet; planned as a runtime dependency once the engine passes Django's suite.

## dj-bebop (this repo)

The home repo, and the package that installs all of the above behind one `INSTALLED_APPS`
entry. It adds no code paths of its own.

- Path: `.` (`../dj-bebop`)
- Remote: `git@github.com:adamghill/dj-bebop.git`.
- Package: `dj-bebop`, module `dj_bebop`. No settings of its own.
- Layout: `src/dj_bebop/` (`apps.py` runs each library's `ready()`,
  `management/commands/dev.py`), `tests/`, `bench/` (admin benchmark project),
  `ci/` (Django-suite settings), `docs/` (the dj-bebop layer of the conventions).
- Commands: `just sync`, `just test`, `just bench`, `just lint`, `just test-django-suite`,
  `just test-django-suite-all`.
- The siblings are editable path dependencies in `[tool.uv.sources]`, so `uv sync` picks up
  local changes in all three.
- To be published. `just matrix` runs against the sibling checkouts. CI installs the released
  libraries (`--no-sources`), so its `test` and `build` jobs are off until dj-mint and dj-fresco
  are on PyPI.

## django-lib-conventions

The base conventions every library follows, whether or not dj-bebop installs it: tooling,
Claude Code hooks, the Django-suite recipes, packaging and release.

- Path: `../django-lib-conventions`
- Remote: `git@github.com:adamghill/django-lib-conventions.git`.
- Not a package. Holds `docs/conventions.md`, `.claude/hooks/guard.py` (each library's
  `.claude/settings.json` runs it; per-repo settings in `.claude/guard.json`),
  `django-suite.justfile` (imported with `import?`), `templates/` and `audit.py`.
- Commands: `just sync`, `just audit [repo...]`, `just lint`, `just type`, `just test`,
  `just check`.

## dj-lsp

A Django language server (ORM completions and hover). Follows the base conventions only.

- Path: `../dj-lsp` (the Python project is under `python/`, audited as `dj-lsp/python`).
- Remote: `git@github.com:adamghill/dj-lsp.git`.

## Django source (optional)

A local clone of `django/django`, used only as a mirror of Django's release tags so that the
Django-suite recipes don't clone from GitHub. Its path differs per machine, so the recipes read
it from `DJANGO_SRC` (for example `set -Ux DJANGO_SRC ~/Source/djangoproject/django/django` in
fish). Without it they clone from GitHub.

- Remote: `git@github.com:django/django.git`.
- `just test-django-suite` reads the Django version installed in the venv, clones that tag into
  `.cache/django-<version>` from `$DJANGO_SRC`, and fetches the tag first if the mirror lacks it.
  What the checkout itself has checked out (e.g. `main`) doesn't matter.
- `just test-django-suite-all` does that for the latest release of each series in the
  justfile's `django_series` (5.2, 6.0, 6.1), each in its own venv under `.cache/`.
