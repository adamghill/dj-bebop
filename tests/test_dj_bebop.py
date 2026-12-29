"""INSTALLED_APPS is per process, so every configuration runs in a fresh interpreter."""

import json
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

BENCH = Path(__file__).resolve().parent.parent / "bench"

PROBE = """
import json, django
from django.conf import settings
settings.configure(
    INSTALLED_APPS={apps!r},
    DATABASES={{"default": {{"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}}}},
    {extra}
)
{before}
django.setup()
from django.db.models.query import ModelIterable
from dj_mint.iterables import MintModelIterable
import dj_encore
import dj_fresco
from django.core.management import get_commands
print(json.dumps({{
    "mint": ModelIterable.__iter__ is MintModelIterable.__iter__,
    "fresco": dj_fresco.is_installed(),
    "encore": dj_encore.installed(),
    "dev": get_commands().get("dev"),
}}))
"""


def probe(apps, extra="", before=""):
    code = PROBE.format(apps=apps, extra=extra, before=before)
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


def test_stock_patches_nothing():
    assert probe([]) == {"mint": False, "fresco": False, "encore": False, "dev": None}


def test_dj_bebop_installs_every_library():
    assert probe(["dj_bebop"]) == {
        "mint": True,
        "fresco": True,
        "encore": True,
        "dev": "dj_bebop",
    }


@pytest.mark.parametrize(
    "apps",
    [
        ["dj_bebop", "dj_mint", "dj_fresco", "dj_encore"],
        ["dj_mint", "dj_fresco", "dj_encore", "dj_bebop"],
        ["dj_mint", "dj_bebop"],
    ],
)
def test_listing_libraries_alongside_dj_bebop(apps):
    result = probe(apps)
    assert result["mint"] and result["fresco"] and result["encore"]


def test_each_library_keeps_its_kill_switch():
    off = '{"ENABLED": False}'
    extra = f"DJ_MINT={off}, DJ_FRESCO={off}, DJ_ENCORE={off},"
    assert probe(["dj_bebop"], extra=extra) == {
        "mint": False,
        "fresco": False,
        "encore": False,
        "dev": "dj_bebop",
    }


def test_dev_command_is_dj_sprys():
    from dj_spry.management.commands.dev import Command as DjSpryCommand

    from dj_bebop.management.commands.dev import Command

    assert Command is DjSpryCommand


def test_dev_command_without_dj_spry_explains_the_extra():
    code = textwrap.dedent("""
        import sys
        sys.modules["dj_spry"] = None  # as if dj-bebop[spry] were not installed
        import django
        from django.conf import settings
        settings.configure(INSTALLED_APPS=["dj_bebop"])
        django.setup()
        from django.core.management import execute_from_command_line
        execute_from_command_line(["manage.py", "dev", "--noreload"])
    """)
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    assert out.returncode == 1
    assert "pip install 'dj-bebop[spry]'" in out.stderr


def test_admin_pages_identical_to_stock():
    """Every library together: each benchmarked admin page renders byte-identical HTML."""
    sys.path.insert(0, str(BENCH))
    import admin_bench

    stock = admin_bench.run("stock", 0, 0)
    assert admin_bench.run("bebop", 0, 0) == stock


def test_json_identical_to_stock():
    """Every library together: each benchmarked JSON case gives byte-identical output."""
    sys.path.insert(0, str(BENCH))
    import json_bench

    stock = json_bench.run("stock", check=True)
    assert json_bench.run("bebop", check=True) == stock
