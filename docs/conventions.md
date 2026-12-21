# dj-bebop conventions

These rules hold for every dj-bebop library (dj-mint, dj-fresco, dj-spry, dj-encore). They
build on the base conventions in `../django-lib-conventions/docs/conventions.md` (tooling,
hooks, testing, packaging and release), and are stricter. They do not relax them. A library's
`AGENTS.md` adds its own rules and may be stricter still.

## The identity contract

- **Code using the library must not be able to tell it is installed.** It sees the same output,
  the same types, the same exceptions, the same queries and the same signals as stock Django.
  dj-spry's version: behave like stock `runserver`, only faster.
- **When the fast path can't prove it gives the same result, it falls back to stock.** A fast
  path that guesses wrong is a correctness bug, not a performance bug.
- **When unsure whether a difference is observable, assume it is.** A difference that nothing
  can observe goes in the library's `AGENTS.md`, under a heading such as "Accepted differences".
- **Never slower than stock.** A fast path that loses on any measured case is a regression.
  An exception needs a person's sign-off, an ADR in the library and a named benchmark case
  that the library's gate allows by name (dj-encore: ADR 0011, `KNOWN_SLOWER`).

## Testing

- **Compare against stock, not hand-written strings.** Run the same call with the library
  installed and with it uninstalled (`helpers.assert_same_as_stock`, `with stock():`), and
  compare the values, their exact types and any exceptions. These calls are protected: the
  library's `.claude/guard.json` lists them, so removing one asks a person.
- **Check that the fast path ran.** Correct output can come from a silent fallback, so assert
  with a spy or a counter that the fast path was taken.
- **Fuzz the differential.** Hypothesis builds random inputs and runs the same stock-vs-fast
  comparison. `HYPOTHESIS_PROFILE=thorough` runs more examples.
- Every benchmark checks that stock and fast give the same output before timing them.

## Settings

- The library's settings dict has an `"ENABLED"` kill switch. With the switch off, the library
  leaves Django unchanged.
- Adding the app to `INSTALLED_APPS` is the only setup needed.

## Code

- `except Exception` (`BLE001`) is for a call into Django or user code whose failure means
  "fall back to stock".
- **No runtime type checker** (typeguard) for now: its decorators would make the fast paths
  slower than stock, and there are few annotations for it to check yet. If annotations grow,
  the option is its pytest plugin in tests only (`--typeguard-packages`), never in the package.
