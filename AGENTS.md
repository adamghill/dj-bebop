# AGENTS.md

This folder has two jobs:

1. **Home repo for the dj-bebop libraries.** Start agent sessions here for work that touches more
   than one library. The base conventions live in `../django-lib-conventions`; the dj-bebop
   layer on top of them lives in `docs/`. Each library's own rules stay in that library's
   `AGENTS.md`.
2. **The dj-bebop package.** It installs every dj-bebop library behind one `INSTALLED_APPS`
   entry. See "dj-bebop" below.

## Repos

`REPOS.md` describes each repo: what it is, its path, remote, package and settings names,
layout and commands. Before you change a repo, read its `AGENTS.md`.

- dj-mint (Rust fast path for ORM reads): `../dj-mint`. Clone from `git@github.com:adamghill/dj-mint.git` if missing.
- dj-fresco (fast paths for widgets, dates and numbers): `../dj-fresco`. Clone from `git@github.com:adamghill/dj-fresco.git` if missing.
- dj-spry (fast-reloading dev server, `manage.py dev`): `../dj-spry`. Clone from `git@github.com:adamghill/dj-spry.git` if missing.
- dj-encore (DjangoJSONEncoder in Rust, byte-identical): `../dj-encore`. Clone from `git@github.com:adamghill/dj-encore.git` if missing.
- django-lib-conventions (the base conventions, Claude Code hooks, Django-suite recipes, templates and `just audit`): `../django-lib-conventions`.
- dj-lsp (a Django language server; follows the base conventions only): `../dj-lsp`.
- dj-bebop (this folder, `git@github.com:adamghill/dj-bebop.git`): installs dj-mint, dj-fresco and dj-encore, plus dj-spry as the `[spry]` extra.
- Django source (optional): the local `django/django` clone at `$DJANGO_SRC`, a tag mirror for the Django-suite recipes. See `REPOS.md`.

Commit in the repo you changed. A change that spans repos is one commit per repo. When you add,
rename or move a repo, update `REPOS.md` and this list. A repo that isn't public yet goes in
`REPOS.local.md` instead (gitignored).

## Shared docs

- `../django-lib-conventions/docs/conventions.md`: the base rules every library follows
  (tooling, hooks, Django-suite runs, packaging and release). `just audit` there reports where a
  library has drifted from its templates.
- `docs/conventions.md`: the dj-bebop layer on top, for its drop-in libraries (the identity
  contract, testing against stock, the `ENABLED` kill switch). Read both before you start a new
  library or change how one is tested.

A rule that holds for every library goes in django-lib-conventions; one that holds for the
dj-bebop libraries goes in `docs/`; one that holds for one library goes in its `AGENTS.md`.

## dj-bebop

dj-bebop adds no code paths of its own. `dj_bebop.apps` runs each library's own
`AppConfig.ready()`, so each library's settings and kill switch behave as if it were listed.
`manage.py dev` re-exports dj-spry's command.

```bash
just sync                  # uv sync: sibling checkouts as editable path deps (builds two Rust extensions)
just test                  # configuration tests + admin pages and JSON identical to stock
just bench                 # admin page timings: stock, mint, fresco, bebop
just bench-json            # JSON timings: stock, mint, encore, bebop
just bench-asv             # Django's own benchmarks (django-asv): stock vs bebop
just lint                  # ruff check + format --check; `just fmt` fixes
just type                  # ty on src/ (tests are left out)
just check                 # lint + type + test: run before you commit
just test-django-suite      # Django's own suite with every library installed (the venv's Django)
just test-django-suite-all  # the same on Django 5.2, 6.0 and 6.1
```

The README's benchmark tables say when they were measured. Re-run `just bench`, `just bench-json` and
`just bench-asv`, against the released libraries, and update them when a library's fast paths change.

The homepage, bebop.adamghill.com, is in the adamghill.com repo (`sites/bebop/`). It repeats the
README's benchmark numbers, and its `llms.txt` repeats the install steps, settings and supported
versions, so update it when those change.
