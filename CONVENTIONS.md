# Conventions

This document holds no consumer-facing behaviors or outcomes (SPEC.md's) and no mechanisms or code
structure (ARCHITECTURE.md's).

checkpoint gate: test, test-browser, test-a0lite, devpro-check-plan

## Tests

- `just test` runs the pytest suite under `tests/`; test files are `tests/test_*.py`.
- A browser test is a script in `tests/browser/`, which `just test-browser` runs against a
  throwaway server. Each script uses Playwright's synchronous API, takes that server's URL as its
  one argument, and exits non-zero on failure.
- Browser tests read the checkout's `config.toml` and `config.local.toml`; only data and uploads are isolated.
- `just test-a0lite` runs the a0lite plugin's suite, `a0lite/tests/test_chattr.py`. What it
  needs and what it does where they are absent are in ARCHITECTURE.md "a0lite plugin", Runner targets.
- Test dependencies and setup are in `README.md` "Running tests".

## Repository workflow

- `origin` (`github.com/benn-herrera/chattr`) is the upstream. Work happens on `develop`.
- To land work on `main`: merge `develop` into `main` with `git merge --no-ff develop`, switch back
  to `develop`, rebase it onto `main`, and continue on `develop`. Landing is the one exception to
  AGENTS.md *Shared working tree*: an agent may run its branch switches and rebase only while no
  other agent is editing this working tree.
- The live board runs from a separate clone at `../chattr-run`, checked out on `main` with the same
  `origin`. Updating it is `git pull` in that clone, which picks up only what has been pushed to
  `origin`'s `main`.
