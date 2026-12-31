# Conventions

This document holds no consumer-facing behaviors or outcomes (SPEC.md's) and no mechanisms or code
structure (ARCHITECTURE.md's).

checkpoint gate: test, test-browser, devpro-check-plan

## Tests

- `just test` runs the pytest suite under `tests/`; test files are `tests/test_*.py`.
- A browser test is a script in `tests/browser/`, which `just test-browser` runs against a
  throwaway server. Each script uses Playwright's synchronous API, takes that server's URL as its
  one argument, and exits non-zero on failure.
- Browser tests read the checkout's `config.toml` and `config.local.toml`; only data and uploads are isolated.
- Test dependencies and setup are in `README.md` "Running tests".
