"""Django's own benchmarks (django-asv): stock Django vs dj-bebop.

    .venv/bin/python bench/asv_bench.py [--quick] [--all] [--bench REGEX]

asv compares commits, and here both sides are the same Django. So this clones django-asv at
a pinned commit into .cache/, appends BENCH_EXTRA_APPS to its INSTALLED_APPS, and files each
side's results under its own commit, "stock" or "bebop", for `asv compare`. The passes
run stock, bebop, bebop, stock, so drift affects both sides equally.

The benchmarks throw their results away, so unlike admin_bench.py this can't check that the
output is identical to stock. `just test-django-suite` and `just bench` cover that.
"""

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO = "https://github.com/django/django-asv.git"
REVISION = "f44a8f6422759a8cfbd4c79e16bdf4c21cd7e4dc"
CACHE = Path(__file__).resolve().parent.parent / ".cache" / "asv"
CLONE = CACHE / "django-asv"

APPS = {"stock": "", "bebop": "dj_bebop"}
SETTINGS_PATCH = """
INSTALLED_APPS += [app for app in os.environ["BENCH_EXTRA_APPS"].split(",") if app]
"""

# What dj-bebop's libraries touch, then controls they don't (these should stay near 1.00).
DEFAULT_BENCHMARKS = [
    "form_render",
    "form_clean",
    "selectdatewidget",
    "query_all",
    "query_all_conv",
    "query_values_10000",
    "query_prefetch",
    "query_select_related",
    "query_raw",
    "query_raw_deferred",
    "query_get",
    "query_filter",
    "query_related_in",
    "save_new",
    "model_creation",
    "time_delete",
    "wsgi_handler",
    "time_template_render",
    "time_urlize",
    "time_reverse_path",
    "time_resolve_path",
]

ENV = {
    **{k: v for k, v in os.environ.items() if k != "PYTHONDONTWRITEBYTECODE"},
    "HOME": str(CACHE),  # asv writes ~/.asv-machine.json
    "GIT_CONFIG_GLOBAL": os.devnull,  # no signing or hooks for the throwaway commits
    "GIT_AUTHOR_NAME": "bench",
    "GIT_AUTHOR_EMAIL": "bench@localhost",
    "GIT_COMMITTER_NAME": "bench",
    "GIT_COMMITTER_EMAIL": "bench@localhost",
}


def git(*args):
    cmd = ["git", *args]
    return subprocess.run(
        cmd, cwd=CLONE, env=ENV, check=True, stdout=subprocess.PIPE, text=True
    ).stdout.strip()


def asv(command, *args, **env):
    cmd = [sys.executable, "-m", "asv", "--config", str(CACHE / "asv.conf.json"), command, *args]
    result = subprocess.run(cmd, cwd=CLONE, env={**ENV, **env}, capture_output=True, text=True)
    if result.returncode:
        sys.exit(f"asv {command} failed:\n{result.stdout}{result.stderr}")
    return result.stdout


def prepare():
    """Check out the pinned django-asv, patch it, and return {mode: commit}."""
    if not (CLONE / ".git").exists():
        CLONE.mkdir(parents=True, exist_ok=True)
        git("init", "--quiet")
    try:
        git("rev-parse", "--quiet", "--verify", f"{REVISION}^{{commit}}")
    except subprocess.CalledProcessError:
        git("fetch", "--quiet", "--depth=1", REPO, REVISION)
    git("checkout", "--quiet", "--force", "-B", "bench", REVISION)

    with (CLONE / "benchmarks" / "settings.py").open("a") as f:
        f.write(SETTINGS_PATCH)
    git("add", "benchmarks/settings.py")
    commits = {}
    for mode in APPS:
        git("commit", "--quiet", "--allow-empty", "-m", mode)
        git("tag", "--force", mode)
        commits[mode] = git("rev-parse", "HEAD")

    shutil.rmtree(CACHE / "results", ignore_errors=True)
    (CACHE / "asv.conf.json").write_text(
        """{
    "version": 1,
    "project": "Django",
    "repo": "django-asv",
    "branches": ["bench"],
    "environment_type": "existing",
    "benchmark_dir": "django-asv/benchmarks",
    "results_dir": "results",
    "env_dir": "env",
    "html_dir": "html"
}
"""
    )
    asv("machine", "--yes")
    return commits


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--quick", action="store_true", help="one pass per side instead of two")
    p.add_argument("--all", action="store_true", help="every django-asv benchmark")
    p.add_argument("--bench", metavar="REGEX", help="only the benchmarks that match")
    args = p.parse_args()

    pattern = args.bench or ("." if args.all else f"({'|'.join(DEFAULT_BENCHMARKS)})$")
    passes = ["stock", "bebop"] if args.quick else ["stock", "bebop", "bebop", "stock"]

    commits = prepare()
    for i, mode in enumerate(passes, 1):
        asv(
            "run",
            f"--bench={pattern}",
            "--attribute=rounds=1",
            "--attribute=repeat=5",
            "--attribute=warmup_time=0.05",
            "--append-samples",
            f"--environment=existing:{sys.executable}",
            f"--set-commit-hash={commits[mode]}",
            BENCH_EXTRA_APPS=APPS[mode],
        )
        print(f"pass {i}/{len(passes)} done ({mode})", file=sys.stderr)

    import django

    print(f"Django {django.get_version()}, Python {sys.version.split()[0]}, SQLite in memory")
    print("Ratio is dj-bebop / stock: lower is faster")
    print(asv("compare", "--factor=1.05", "stock", "bebop"))


if __name__ == "__main__":
    main()
