# Post-plan review: the a0lite plugin moves into chattr

Reviewed range: `git diff 91c997b..HEAD`, the work of P1–P5. Reviewers: devpro:python-coder
(`a0lite/`, `tests/test_a0lite_install.py`), devpro:shell-dsl-coder (`justfile`),
devpro:architect (structure and the documents' claims about the code), devpro:tech-writer
(`README.md`), devpro:prompt-engineer (SPEC.md, ARCHITECTURE.md, CONVENTIONS.md and the plugin's
model-facing text). No finding is blocking. Every claim in the new SPEC.md and ARCHITECTURE.md text
that the architect and prompt-engineer checked holds against the code, except where a finding below
says otherwise. `just test-a0lite` ran and passed for three reviewers.

Findings are grouped by root cause. Each names the reviewers that raised it and the severity they
gave it.

## R1 The installer can destroy an install it cannot replace, and installs where a0lite may not look

- **R1a — git runs after the destructive step** (python-coder, should-fix). `a0lite/install.py`
  removes `<a0home>/config/.a0lite/plugins/chattr`, copies, and only then calls git for the version
  stamp. If git fails (not on `PATH`, no `.git`, "dubious ownership"), the old install is gone, the
  new copy carries the source's `"version": "0.2.0"`, and the traceback hides git's stderr because
  the call captures it. Fix: compute the version before removing anything, and let a git failure
  report git's message.
- **R1b — the default a0lite home ignores `A0LITE_HOME`** (architect, should-fix). a0lite resolves
  its home as `A0LITE_HOME`, else `~/.a0lite` (`~/.a0lite/app/a0lite/core/paths.py:13`).
  `install.py`'s `--a0home` default and the `test-a0lite` recipe's two defaults hard-code
  `~/.a0lite`, so with `A0LITE_HOME` set the install reports success into a folder a0lite never
  reads. The layout rule is written in both files, and ARCHITECTURE.md "a0lite plugin", Install,
  states `~/.a0lite`. shell-dsl-coder notes the related nit that `MCP_PLUGIN`'s default does not
  follow an overridden `A0LITE_SRC`.
- **R1c — git-ignored files are copied and do not count as dirty** (python-coder, nit). The copy
  ignores only `__pycache__`, so `.DS_Store`, stray `*.pyc` or editor swap files under
  `a0lite/chattr/` are installed while the stamp says clean.
- **R1d — a relative `--a0home` resolves against the checkout** (shell-dsl-coder, python-coder,
  nit). `just` runs recipes from the justfile's directory, and the installer echoes the relative
  path, which hides where it went.

## R2 The install test passes on a copy that carries `__pycache__`

- (python-coder, should-fix; confirmed by a mutation probe: with `ignore=` deleted from
  `copytree`, `tests/test_a0lite_install.py` still passes 3 of 3.) `file_set` drops `__pycache__`
  paths from the installed tree as well as from the source, so the planted probe is filtered out of
  both sides. The design names "a copy that carries `__pycache__`" as a wrong implementation this
  test must fail on. Fix: compare the unfiltered installed file set with the filtered source set,
  or assert the installed tree holds no `__pycache__`.
- Not a finding to act on: the version-stamp oracle depends on checkout state and can race with
  another agent's edit under `a0lite/chattr` (python-coder, nit, no change required).

## R3 The checkpoint gate reports a pass when the a0lite suite never ran

- (architect, prompt-engineer: should-fix; shell-dsl-coder: nit, "a contract change, not a
  justfile fix".) `test-a0lite` exits 0 when a0lite or the MCP plugin is absent, and the gate's
  runs log to files read only on failure, so the `SKIP` line goes unseen. On such a machine the gate
  passes without the only check that the plugin and the wrapper agree on `CHATTR_MCP_URL` /
  `CHATTR_NAME`.
- Two remedies were proposed, and they combine:
  - move the name comparison into `tests/` as a pytest test that reads the plugin's two string
    literals with `ast`, so `just test` always runs it (architect). The design earlier kept the
    test in the a0lite suite, judging an `ast` read a form-only test; the architect seat now weighs
    the gate gap as the larger cost;
  - make a skip distinguishable from a pass at the gate: a distinct exit status or a fail-on-skip
    mode (prompt-engineer), which changes ARCHITECTURE "a0lite plugin", Runner targets, and
    CONVENTIONS.

## R4 The plugin's prompt section misleads the model in three cases

All in `section` and its caching in `a0lite/chattr/extensions/chattr.py`.
- **R4a — the chat name does not override the server instructions' identity rule**
  (prompt-engineer, should-fix). The appended server instructions derive a base name from the
  model's product and point to `chat_claim`. a0lite often runs non-Anthropic local models, which
  could claim another name. "the sender is filled in for you, so pass {name}" reads as
  self-contradictory.
- **R4b — the section restates the server's reply rule, and its copy has lost "or job"**
  (architect: should-fix; prompt-engineer: nit). `section` tells the model to answer "in the same
  channel"; the server's MCP instructions (`mcp_bridge.py`) say "in the same channel or job", so an
  a0lite agent is steered to answer a job mention in the channel. The architect recommends cutting
  the section to what only the plugin knows (the chat name, the `mcp_chattr_*` mapping, that the
  proxy fills in the sender) and stating the proxy dependency in ARCHITECTURE "Prompt section".
  `(@{name} or @all)` also differs from the server's "@all agents".
- **R4c — SPEC promises the server instructions unconditionally** (prompt-engineer, should-fix).
  `server_instructions` returns "" on any fetch failure, and the section built without them is
  cached in `chat.meta` for the chat's life. SPEC.md "a0lite integration" says the prompt carries
  them. Either SPEC says "when the server supplies them as the chat starts", or the code stops
  caching a section built without them.
- Pre-existing, outside the reviewed lines, recorded for the architect: after a mid-session rename
  (`wrapper.py` updates only the proxy's name), the cached section still states the old chat name
  (prompt-engineer); `chattr.py` swallows exceptions silently in two places (python-coder);
  `clientInfo.version` is a hard-coded `"0.2.0"`, and `plugin.json`'s `"version": "0.2.0"` is
  always overwritten at install (architect, python-coder, nit).

## R5 ARCHITECTURE.md restates code and defaults it should leave to the code

- **R5a** — "Install" and "Runner targets" record call names (`shutil.copytree`), JSON formatting
  and the exact `PYTHONPATH` order, which any harmless edit makes wrong (architect, nit).
- **R5b** — "Runner targets" calls the justfile "the one home of those defaults", then copies
  `A0LITE_SRC`'s default and not `MCP_PLUGIN`'s (prompt-engineer, should-fix).
- **R5c** — the import constraint is stated twice in the section (architect, prompt-engineer, nit).
- **R5d** — "removes plugins/chattr whole" leaves out the root, which is the point of "whole"
  (prompt-engineer, nit).
- **R5e** — SPEC.md "a0lite integration" has a stray line break mid-sentence (prompt-engineer, nit).

## R6 README's a0lite section does not let a first-time reader finish the job

All from tech-writer, should-fix unless marked.
- The section never says the server must be running before `python wrapper.py a0lite`.
- `just install-a0lite` is POSIX-only (it runs `.venv/bin/python`), and the section does not say
  so; Windows has no documented route.
- No way to verify the install: neither the install location nor what a successful launch looks
  like.
- The installer's `--a0home` and `--dry-run`, passed through the recipes, are undocumented, so a
  reader with a0lite outside `~/.a0lite` has no route. (P3 removed a paragraph on these as beyond
  the design's README bullet; this seat judges it needed.)
- Rerunning install is the update path and replaces the folder whole; install needs git (nit;
  architect R1-adjacent: the release zip ships this README section without `a0lite/` or the
  justfile, and recommends the README say the plugin installs from a git checkout only).
- The intro's list of built-in agents omits a0lite.
- "New a0lite sessions pick it up" is unverified (nit); the Requirements bullet for `just` covers
  only tests (nit); the section's shape differs from its numbered-step siblings (nit).
- README "Running tests" restates the `test-a0lite` defaults and skip text that ARCHITECTURE holds
  (architect, nit).

## R7 The `test-a0lite` recipe body breaks the shell house style, and nothing lints it

- (shell-dsl-coder, should-fix, low effort.) Unbraced variables, `[ ]` instead of `[[ ]]`, `echo`
  instead of `printf` for data; `shellcheck -o all` reports SC2250 and SC2292. Behavior is correct:
  every expansion is quoted.
- The project has no shell-lint runner target, so no gate lints recipe bodies (shell-dsl-coder,
  outside this diff's scope).

## Outside this plan's scope

- ARCHITECTURE.md has no section on `wrapper.py`'s `proxy_env` mode or the identity proxy
  (`mcp_proxy.py`), which the new "a0lite plugin" section relies on (architect, note; predates this
  plan).
- The planned repository reorganization (package layout, Homebrew install, data outside the repo)
  will meet the installer's dependence on a git checkout and on `CHECKOUT = parents[1]`, and SPEC's
  "installed from a checkout" (architect).

## Sound, to keep

- The plugin imports nothing from the repository; its shared names are tied to chattr by a test,
  not an import. The server entry is in memory only and added by `setdefault`.
- The rename is complete: no `agentchattr` remains in tracked sources.
- The suite resolves imports through the recipe's `PYTHONPATH`; no `sys.path` edits remain.
- The tool-name check's pattern correctly excludes `mcp_chattr_*` and catches a section naming a
  tool that does not exist.
- The uninstall and dry-run tests are strong; subprocess handling follows the suite's conventions.
- The recipes quote every expansion, pass arguments with spaces intact, and match ARCHITECTURE's
  Runner targets point for point. CONVENTIONS cites ARCHITECTURE instead of restating.
