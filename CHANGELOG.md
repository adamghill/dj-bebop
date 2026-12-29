# Changelog

## Unreleased

## 0.2.0

- Add dj-encore, so `JsonResponse`, `json_script`, `JSONField(encoder=DjangoJSONEncoder)` and the
  JSON serializers encode in Rust, with the same output as stock. `DJ_ENCORE = {"ENABLED": False}`
  turns it off.

## 0.1.0

First release: faster Django in one line, with output identical to stock Django.

- Add `"dj_bebop"` for `INSTALLED_APPS`. It sets up dj-mint (faster ORM reads) and dj-fresco
  (faster form widgets, dates and numbers), each with its own settings and `ENABLED` switch.
- Add the `[spry]` extra for development, which installs dj-spry and its fast-reloading server,
  `manage.py dev`.
- Add support for Python 3.11 to 3.15 and Django 5.2, 6.0 and 6.1.
