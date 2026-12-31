# Plan: the a0lite plugin moves into chattr

Implements the accepted design [ACTIVE_DESIGN.md](ACTIVE_DESIGN.md): its two SPEC delta entries,
its two ARCHITECTURE delta entries and its two Code delta entries. It also carries one CONVENTIONS
change that the design leaves to the plan. The user approves that change with this plan (P5).

## Kickoff decisions

- **Order:** P1, P2, P3, P4, P5, P6, then the burndown section's ticket. They run one at a time,
  and each lands before the next is dispatched.
  - P1 adds the `test-a0lite` recipe that P5's gate names.
  - P1 and P2 both edit `justfile`.
  - P3 documents the targets that P1 and P2 add.
  - P4 states in the contract documents what P1 and P2 land.
- **Line numbers and counts** are as at HEAD e6ffee8. A re-run search agrees with the answer
  stated here when it names the same files and symbols with the same number of hits. Where it does
  not agree, the package stops before its first edit, and its report quotes both answers.
- **The design is tracked with this plan.** `git status --porcelain` at e6ffee8 prints
  `?? ACTIVE_DESIGN.md`. The dispatching session commits `ACTIVE_DESIGN.md` together with this
  plan, before P1 is dispatched.
- **Pre-release:** the repository has no release tag. Every `agentchattr` name is replaced
  outright, with no shim, dual read or fallback to the old name.
- **No package edits a status table.** No package creates or edits `ACTIVE_PLAN_STATUS.md`; the
  dispatching session writes every row.
- **Closing commit:** each package closes in one commit. The commit carries the package's work and
  a body, with the attribution paragraph that the devpro development skill's *Commits and pull
  requests* states. The dispatching session makes that commit after accepting the package. No
  package agent commits.
- **Checkpoint gate:** until P5 lands, it is
  `checkpoint gate: test, test-browser, devpro-check-plan`, which CONVENTIONS.md binds today. From
  P5's landing on, it is the binding P5 writes, which adds `test-a0lite`. The dispatching session
  runs the gate before a checkpoint commit, never between edits.
- **mempro-lite is out of scope.** No package reads or edits `/Users/benn/projects/mempro-lite`.
  Removing the plugin from that repository is handled separately.

## Verification discipline (every package brief carries it)

Verify by reading the file. Run no test beyond a package's failure-first run and its done-line.
Measured cost:
- `just test`: about 22 seconds.
- `just test-browser`: about 57 seconds.
- `just test-a0lite`: no measurement on record yet. P1's report states its measured seconds, and
  later briefs carry that figure.

When a done-line check that the package adds or changes fails, fix it within the package's scope
and rerun the done-line. A test failing on behavior the package does not state it changes is
reported as a finding, never edited to pass.

## P1 The plugin under chattr's names, and its suite runnable here

Lifetime: shipped. Rating: expert. Agent: devpro:python-coder.

Implements:

- [SPEC.md a0lite integration](ACTIVE_DESIGN.md#specmd-a0lite-integration-1), code and test
  parts, whole.
- [ARCHITECTURE.md a0lite plugin](ACTIVE_DESIGN.md#architecturemd-a0lite-plugin-1), code part:
  only the `justfile` bullet's `test-a0lite` recipe.

Scope: `a0lite/chattr/extensions/chattr.py`, `a0lite/chattr/plugin.json`,
`a0lite/tests/test_chattr.py`, `justfile` (the `test-a0lite` recipe only).

Facts:

- `git grep -n -i -c agentchattr -- a0lite` prints:
  - `a0lite/chattr/extensions/chattr.py:11`
  - `a0lite/chattr/plugin.json:1`
  - `a0lite/tests/test_chattr.py:14`
- `chattr.py:23` reads `URL_VAR, NAME_VAR = "AGENTCHATTR_MCP_URL", "AGENTCHATTR_NAME"`.
- `chattr.py:67` reads `        servers.setdefault("agentchattr", {"url": url})`.
- `chattr.py:49–52` hold the section text naming `mcp_agentchattr_*` and
  `mcp_agentchattr_chat_send`.
- Reference search for the changed constants: `git grep -n -E 'URL_VAR|NAME_VAR' -- ':!ACTIVE_*'`
  lists only `a0lite/chattr/extensions/chattr.py` (lines 23, 59, 72, 77, 90, 91) and
  `a0lite/tests/test_chattr.py` (lines 90, 94, 95, 108, 113, 121, 123, 129, 142, 153). Both files
  are in scope. `SERVER` is new.
- The suite mutates `sys.path` at `test_chattr.py:26`, which reads
  `sys.path[:0] = [str(SRC / "a0lite"), str(HERE / "chattr" / "extensions")]`, and at `:136`, which
  reads `    sys.path.insert(0, str(AGENTCHATTR))`. Both go.
- The suite reads defaults for its paths at three lines, and all three go:
  - `:23` reads a default for `A0LITE_SRC`.
  - `:24` reads a default for `MCP_PLUGIN`.
  - `:25` reads `AGENTCHATTR = Path(os.environ.get("AGENTCHATTR", HERE.parents[2] / "agentchattr")).expanduser()`.
- `test_chattr.py:115` reads
  `        assert "Your chat name is a0lite-2" in text and INSTRUCTIONS in text, text`.
- `main()` at `test_chattr.py:162` calls `test_spawn_strips()` at `:165`.
- The wrapper side's names. `config.toml:171` reads `mcp_env_var = "CHATTR_MCP_URL"`, and
  `config.toml:172` reads `mcp_name_env_var = "CHATTR_NAME"`. `agents.py:15` reads
  `MCP_SERVER_NAME = "chattr"`, followed by a trailing comment.
- `config_loader.load_config(root)` reads `root / "config.toml"`, then `config.local.toml` beside
  it (`config_loader.py:111–130`). It and `agents.py` import only the standard library.
- a0lite and its MCP plugin are installed on this machine:
  `command ls -d ~/.a0lite/app/a0lite ~/.a0lite/app/.venv/bin/python ~/.a0lite/config/.a0lite/plugins/malaga82/a0_mcp_plugin`
  lists all three. `~/.a0lite/app/.venv/bin/python --version` prints `Python 3.15.3`.
- `justfile` has no `test-a0lite` recipe today: `grep -n test-a0lite justfile` prints nothing.

Tests: as the test part of
[SPEC.md a0lite integration](ACTIVE_DESIGN.md#specmd-a0lite-integration-1) directs, in
`a0lite/tests/test_chattr.py` only.

Failure first: write the suite changes and the `test-a0lite` recipe first. Then run
`just test-a0lite` before editing `chattr.py:23`. It must fail in `test_names_match_wrapper` with
an `AssertionError` comparing `AGENTCHATTR_MCP_URL` with `CHATTR_MCP_URL`. Then complete the
rename. The report quotes that failure.

Completion search: `git grep -n -i agentchattr -- a0lite` prints nothing. Before the edits it
prints the 26 lines counted above.

Done-line: `just test-a0lite` passes. Its output ends `ALL OK` and holds no `SKIP` line. The
report states its measured seconds.

## P2 The install mechanism: `a0lite/install.py` and its targets

Lifetime: shipped. Rating: expert. Agent: devpro:python-coder.

Precondition: P1 landed.

Implements:

- [ARCHITECTURE.md a0lite plugin](ACTIVE_DESIGN.md#architecturemd-a0lite-plugin-1), code part:
  the `a0lite/install.py` bullet, and the `justfile` bullet's `install-a0lite` and
  `uninstall-a0lite` recipes. Its test part, whole.

Scope: `a0lite/install.py` (new), `justfile` (the two install recipes only),
`tests/test_a0lite_install.py` (new).

Facts:

- `command ls a0lite` lists `chattr` and `tests`; `a0lite/install.py` does not exist.
- No installer to reuse is in this repository. `git grep -n copytree -- '*.py'` lists only
  `build_release.py:70`, which copies the release archive's directories. a0lite's own
  `/plugins install` takes a GitHub source and fetches `plugin.json` from the repository root
  (`~/.a0lite/app/a0lite/extensions/github.py:61`).
- a0lite runs an `install.py` it finds in a plugin folder
  (`~/.a0lite/app/a0lite/extensions/plugins.py:229`). The installer therefore stays at
  `a0lite/install.py`, outside `a0lite/chattr/`.
- The installed copy today is `~/.a0lite/config/.a0lite/plugins/chattr/chattr`, and its
  `plugin.json` holds `"version": "2381829"`. No package runs the installer against the real
  `~/.a0lite`. The tests use only temporary `--a0home` directories.
- The subprocess conventions the tests follow are at `tests/test_chosen_name.py:188–189`:
  `subprocess.run(argv, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", timeout=timeout)`.
- Git ignores `__pycache__/`, so the probe file in the tests leaves `git status --porcelain`
  unchanged. `.gitignore` holds `__pycache__/`.

Tests: as the test part of
[ARCHITECTURE.md a0lite plugin](ACTIVE_DESIGN.md#architecturemd-a0lite-plugin-1) directs, in
`tests/test_a0lite_install.py` only.

Failure first: write the tests and an `a0lite/install.py` that removes and copies but does not yet
set `version`. Then run `just test`. The install test must fail on its `version` assertion, with
the copied `plugin.json` still holding `0.2.0`. Then add the version stamp. The report quotes that
failure.

Done-line: `just test` passes.

## P3 README: installing the a0lite plugin, and its suite

Lifetime: shipped. Rating: expert. Agent: devpro:tech-writer.

Precondition: P2 landed.

Implements:

- [ARCHITECTURE.md a0lite plugin](ACTIVE_DESIGN.md#architecturemd-a0lite-plugin-1), code part:
  the `README.md` bullet, whole.

Scope: `README.md`.

Facts:

- `grep -n -E '^## Advanced setup|^### API agents|^\| .config\.toml.|^## Running tests' README.md`
  prints these lines:
  - `339:## Advanced setup`
  - `547:### API agents (local models)`
  - `652:| `config.toml` | All configuration (agents, ports, routing) |`
  - `656:## Running tests`

  The new "### a0lite" subsection goes under "## Advanced setup". The "Key files" row goes in the
  table that holds line 652. The `test-a0lite` sentence goes in the "Running tests" paragraph.
- `git grep -n -i a0lite -- README.md` prints nothing today.
- The facts the README states, each with its source:
  - a0lite 0.21 or later: `a0lite/chattr/plugin.json` holds `"a0lite": ">=0.21"`.
  - The MCP plugin's install source: `~/.a0lite/config/.a0lite/plugins/malaga82/a0_mcp_plugin/.install.json`
    holds `"source": "github:malaga82/a0-mcp-plugin"`, so the a0lite command is
    `/plugins install malaga82/a0-mcp-plugin`.
  - The target names and variables are the ones the P1 and P2 recipes in `justfile` define. Read
    them there.

Tests: none; the design gives `README.md` no test entry.

Done-line: no runner target checks `README.md`. The package is done when
`git grep -n -E 'install-a0lite|uninstall-a0lite|test-a0lite|a0-mcp-plugin' -- README.md` lists
at least one line for each of the four names.

## P4 Contract documents: apply the SPEC and ARCHITECTURE deltas

Lifetime: persistent. Rating: mechanical. Agent: devpro:prompt-engineer.

Precondition: P3 landed.

Implements, applied to their targets verbatim, links included:

- [SPEC.md Product name](ACTIVE_DESIGN.md#specmd-product-name): one pair.
- [SPEC.md a0lite integration](ACTIVE_DESIGN.md#specmd-a0lite-integration): a new section, placed
  right after "## Product name".
- [ARCHITECTURE.md a0lite plugin](ACTIVE_DESIGN.md#architecturemd-a0lite-plugin): a new section,
  placed right after "## Product name in stored state".
- [ARCHITECTURE.md Product name in stored state](ACTIVE_DESIGN.md#architecturemd-product-name-in-stored-state):
  one pair.

Scope: `SPEC.md`, `ARCHITECTURE.md`.

Facts:

- `just devpro-check-design-deltas-applied` today prints
  `pairs: 2, landed: 0, pending: 2, drifted: 0, conflicting: 0, problems: 0` and exits 1.
- Each pair's **As it stands** passage is replaced in place by its **Becomes** text, with the
  editor; no `sed -i` or `perl -i`.
- Each document's placement section is its last. `grep -n '^## ' SPEC.md` ends
  `170:## Product name`, and `grep -n '^## ' ARCHITECTURE.md` ends
  `327:## Product name in stored state`. So "right after" means appended at the end. Both files end
  in a single newline.
- The two new sections are copied from the design by line range, never retyped. The design's
  fences enclose them. `grep -n '^```' ACTIVE_DESIGN.md` includes `33:```markdown` and `50:````,
  and `56:```markdown` and `106:````. Confirm the fence lines first. If they moved, re-run the
  `grep` and use the new ranges. Then append with
  `{ command printf '\n'; command sed -n '34,49p' ACTIVE_DESIGN.md; } >> SPEC.md` and
  `{ command printf '\n'; command sed -n '57,105p' ACTIVE_DESIGN.md; } >> ARCHITECTURE.md`. Make
  the appends after the pair edits, so the pair in "Product name in stored state" is not displaced.
- The delta check holds no pair for a new section. Confirm each copy with
  `command diff <(command sed -n '34,49p' ACTIVE_DESIGN.md) <(command tail -n 16 SPEC.md)` and
  `command diff <(command sed -n '57,105p' ACTIVE_DESIGN.md) <(command tail -n 49 ARCHITECTURE.md)`.
  Each must print nothing.

Tests: none; these documents carry no test entry.

Done-line: `just devpro-check-design-deltas-applied` reports `pairs: 2, landed: 2` with 0
problems, and both `diff` commands above print nothing.

## P5 CONVENTIONS: the a0lite suite joins the checkpoint gate

Lifetime: persistent. Rating: mechanical. Agent: devpro:prompt-engineer.

Precondition: P4 landed, and the user approved this change with the plan. The change is a
CONVENTIONS change, and a design carries no CONVENTIONS delta, so this plan carries it.

The gate gains `just test-a0lite` because a change to `a0lite/` or to `mcp_proxy.py` breaks only
that suite, and `just test` does not run it. The target skips by name where a0lite is absent, so
the gate still passes on a machine without a0lite and says why.

Scope: `CONVENTIONS.md`.

Facts:

- `CONVENTIONS.md:6` reads `checkpoint gate: test, test-browser, devpro-check-plan`.
- `CONVENTIONS.md` "## Tests" has four bullets. The last reads
  `- Test dependencies and setup are in `README.md` "Running tests".`

Edits:

- Line 6 becomes `checkpoint gate: test, test-browser, test-a0lite, devpro-check-plan`.
- A new bullet goes before the last "## Tests" bullet, exactly as follows:

  ```markdown
  - `just test-a0lite` runs the a0lite plugin's suite, `a0lite/tests/test_chattr.py`, under the
    Python of an installed a0lite (`A0LITE_SRC`, default `~/.a0lite/app`). The suite also needs
    a0lite's MCP plugin (`MCP_PLUGIN`, default
    `~/.a0lite/config/.a0lite/plugins/malaga82/a0_mcp_plugin`), and takes chattr's code from this
    checkout, or from `CHATTR_SRC` where it is set. Where a0lite, its Python or the MCP plugin is
    absent, the target prints a line naming the suite and the absent dependency and runs nothing;
    it never skips silently.
  ```

Tests: none.

Done-line: `git grep -n -F 'checkpoint gate:' -- CONVENTIONS.md` prints
`CONVENTIONS.md:6:checkpoint gate: test, test-browser, test-a0lite, devpro-check-plan`, and
`just devpro-check-plan` reports 0 problems.

## P6 Post-plan review

Lifetime: persistent. Rating: expert. Agent: the post-plan reviewers below.

Precondition: P5 landed.

The reviewers are given `SPEC.md`, `ARCHITECTURE.md`, `CONVENTIONS.md` and `ACTIVE_DESIGN.md`,
not this plan. No `THESIS.md` exists. Each reviews
`git diff $(git log --diff-filter=A --format=%h -1 -- ACTIVE_PLAN.md)..HEAD` over its files. The
commit that added this plan also added the design and no reviewed file, so that range holds
exactly the changes P1–P5 landed.

- devpro:python-coder: `a0lite/`, `tests/test_a0lite_install.py`, `justfile`.
- devpro:architect: structure, and the project documents' claims about the code.
- devpro:tech-writer: `README.md`.
- devpro:prompt-engineer: `SPEC.md`, `ARCHITECTURE.md` and `CONVENTIONS.md`, and the
  model-facing text in `a0lite/chattr/extensions/chattr.py`: `section`'s text and the
  `plugin.json` description.

Each writes its review to `.devpro-temp/`. The dispatching session synthesizes them into
`ACTIVE_PLAN_REVIEW.md`, as the devpro development skill's `references/post-plan-review.md`
states.

Done-line: `ACTIVE_PLAN_REVIEW.md` exists, and the checkpoint gate passes: `just test`,
`just test-browser`, `just test-a0lite`, `just devpro-check-plan`.

## Post-plan burndown

### PB Post-plan burndown drafting

Drafted from `ACTIVE_PLAN_REVIEW.md` once the post-plan review lands.
