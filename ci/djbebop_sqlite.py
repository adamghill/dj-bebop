# Django test-suite settings: test_sqlite + every dj-bebop library installed globally.
# Copied into the django checkout's tests/ directory by `just test-django-suite`.
# runtests.py builds INSTALLED_APPS itself, so each library is installed here directly,
# the same way the libraries' own suite settings do it.
import os

import dj_encore
import dj_fresco
import dj_mint
from test_sqlite import *  # noqa: F403

dj_mint.install()
dj_encore.install()
dj_fresco.install(
    ["WIDGETS", "DATES", "NUMBERS"],
    ignore_test_instrumentation=os.environ.get("DJ_FRESCO_RESPECT_INSTRUMENTATION") != "1",
)
