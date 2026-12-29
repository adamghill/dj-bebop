from django.apps import AppConfig, apps


class DjBebopConfig(AppConfig):
    name = "dj_bebop"
    verbose_name = "dj-bebop"

    def ready(self):
        from . import LIBRARIES

        for name in LIBRARIES:
            if apps.is_installed(name):
                # Listed in INSTALLED_APPS on its own too: Django runs its ready().
                continue
            # Run the library's own AppConfig.ready(), so its settings (DJ_MINT,
            # DJ_FRESCO, DJ_ENCORE) and kill switches behave exactly as if it were listed.
            # The config is not registered: none of these apps has models,
            # templates, static files or commands.
            AppConfig.create(name).ready()
