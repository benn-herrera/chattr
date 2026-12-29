# Conventions

checkpoint gate: test, test-browser, devpro-check-plan

## Tests

- `just test` runs the pytest suite under `tests/`; test files are `tests/test_*.py`.
- `just test-browser` runs every script in `tests/browser/` against a throwaway server it starts
  on free loopback ports with an empty data directory, and stops afterwards. Each script uses
  Playwright's synchronous API, takes that server's URL as its one argument, and exits non-zero
  on failure.
- Test dependencies are in `requirements-dev.txt`, installed into `.venv` with the browsers
  Chromium and WebKit, as `README.md` "Running tests" states.
