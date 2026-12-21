"""`manage.py dev` from dj-spry, available with only "dj_bebop" in INSTALLED_APPS."""

try:
    from dj_spry.management.commands.dev import Command
except ImportError:
    from django.core.management.base import BaseCommand, CommandError

    class Command(BaseCommand):
        help = "Fast-reloading development server (needs dj-bebop[spry])."

        def run_from_argv(self, argv):
            # Skip argument parsing: the real command accepts runserver's arguments.
            try:
                self.handle()
            except CommandError as e:
                self.stderr.write(str(e))
                raise SystemExit(1) from None

        def handle(self, *args, **options):
            raise CommandError(
                "dj-spry is not installed. Install it with: pip install 'dj-bebop[spry]'"
            )


__all__ = ["Command"]
