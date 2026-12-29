"""dj-bebop: every library in the family behind one line in INSTALLED_APPS.

    INSTALLED_APPS = [..., "dj_bebop"]

- dj-mint: Rust fast path for ORM reads (configure with settings.DJ_MINT).
- dj-fresco: byte-identical fast paths for widgets, dates and numbers
  (configure with settings.DJ_FRESCO).
- dj-encore: Django's JSON encoder in Rust, byte-identical (configure with settings.DJ_ENCORE).
- dj-spry: `manage.py dev`, a fast-reloading runserver (install `dj-bebop[spry]`).

Each library keeps its own settings and kill switch; dj-bebop adds none.
"""

# The runtime libraries dj_bebop installs, by module name. dj-spry is not here: it is a
# management command, not a patch, and dj_bebop exposes it as `manage.py dev`.
LIBRARIES = ("dj_mint", "dj_fresco", "dj_encore")
