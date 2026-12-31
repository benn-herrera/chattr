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
- **Line numbers and counts** are as at 91c997b. Commits that touch only `ACTIVE_*` files do not
  move them. A re-run search agrees with the answer stated here when it names the same files and
  symbols with the same number of hits. Where it does not agree, the package stops before its
  first edit, and its report quotes both answers.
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
  runs the gate before a checkpoint commit, never between edits. The checkpoint commits are these
  three:
  - P5's closing commit, which runs the new gate;
  - the commit that closes P6 by adding the review;
  - the commit that lands the plan.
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
  `build_release.py:70`, which copies the release archive's directories.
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

Done-line: `just test` passes. Two runs of the new recipes each exit 0 and print the path under
`.devpro-temp/a0home` that they would change:
- `just install-a0lite --dry-run --a0home .devpro-temp/a0home`
- `just uninstall-a0lite --dry-run --a0home .devpro-temp/a0home`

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

Precondition: P4 landed.

Scope: `CONVENTIONS.md`.

Facts:

- `CONVENTIONS.md:6` reads `checkpoint gate: test, test-browser, devpro-check-plan`.
- `CONVENTIONS.md` "## Tests" has four bullets. The last reads
  `- Test dependencies and setup are in `README.md` "Running tests".`

Edits:

- Line 6 becomes `checkpoint gate: test, test-browser, test-a0lite, devpro-check-plan`.
- A new bullet goes before the last "## Tests" bullet, exactly as follows:

  ```markdown
  - `just test-a0lite` runs the a0lite plugin's suite, `a0lite/tests/test_chattr.py`. What it
    needs and how it skips are in ARCHITECTURE.md "a0lite plugin", Runner targets.
  ```

The commit body states the reason for the gate change. A change to `a0lite/` or to `mcp_proxy.py`
breaks only this suite, and `just test` does not run it. The target skips by name where a0lite is
absent.

Tests: none.

Done-line: `git grep -n -F 'checkpoint gate:' -- CONVENTIONS.md` prints
`CONVENTIONS.md:6:checkpoint gate: test, test-browser, test-a0lite, devpro-check-plan`.

## P6 Post-plan review

Lifetime: persistent. Rating: expert. Agent: the post-plan reviewers below.

Precondition: P5 landed.

The reviewers are given `SPEC.md`, `ARCHITECTURE.md`, `CONVENTIONS.md` and `ACTIVE_DESIGN.md`,
not this plan. No `THESIS.md` exists. Each reviews
`git diff $(git log --diff-filter=A --format=%h -1 -- ACTIVE_PLAN.md)..HEAD` over its files. That
commit, 91c997b, added the design, this plan and its status table, and no reviewed file. So the
range holds exactly the changes P1–P5 landed.

- devpro:python-coder: `a0lite/`, `tests/test_a0lite_install.py`.
- devpro:shell-dsl-coder: `justfile`.
- devpro:architect: structure, and the project documents' claims about the code.
- devpro:tech-writer: `README.md`.
- devpro:prompt-engineer: `SPEC.md`, `ARCHITECTURE.md` and `CONVENTIONS.md`, and the plugin's
  model-facing text. That text is the prompt text `section` builds in
  `a0lite/chattr/extensions/chattr.py`, and the `description` in `a0lite/chattr/plugin.json`.

Each writes its review to `.devpro-temp/P6-review-<agent>.md`, where `<agent>` is the agent's
name without `devpro:`. The dispatching session synthesizes them into
`ACTIVE_PLAN_REVIEW.md`, as the devpro development skill's `references/post-plan-review.md`
states.

Done-line: `ACTIVE_PLAN_REVIEW.md` exists, and the checkpoint gate passes: `just test`,
`just test-browser`, `just test-a0lite`, `just devpro-check-plan`.

## Post-plan burndown

The items below are drafted from [ACTIVE_PLAN_REVIEW.md](ACTIVE_PLAN_REVIEW.md). Each item covers
one of the review's root-cause groups, except where noted:

| Item | Root-cause group |
| --- | --- |
| B1 | R2 |
| B2 | R1 |
| B3 | R3 and R7, with R1's `test-a0lite` defaults, because all three change the one recipe body |
| B4 | R4 |
| B5 | R5, with the contract text R1, R3 and R4 change |
| B6 | R6 |

Several review points are not items:
- R1c, a nit: the copy installs git-ignored files.
- R2's note on the version oracle.
- The pre-existing points under R4.
- R7's missing lint target.
- R3's `ast`-based name test. Failing the target on an absent dependency closes the gate gap that
  test was proposed for.
- The review's "Outside this plan's scope" section.

Where a fix changes the contract, ACTIVE_DESIGN.md's entries are amended to state the new form, and
the item implements them.

- **Order:** B1, B2, B3, B4, B5, B6, one at a time. Each lands before the next is dispatched.
  - B1 and B2 both change `tests/test_a0lite_install.py`. B1 lands first, so that B2 starts from
    the strengthened test.
  - B5 states in the contract documents what B2–B4 land.
  - B6 documents B2's and B3's behavior.
- **Kickoff decisions** above apply to every item as written, with one change: line numbers and
  counts here are as at commit 63720e3. A re-run search agrees with the answer stated here when it
  names the same files and symbols with the same number of hits, even where an earlier item has
  moved a line. Where it does not agree, the item stops before its first edit, and its report
  quotes both answers.
- **Checkpoint gate:** `checkpoint gate: test, test-browser, test-a0lite, devpro-check-plan`
  (`CONVENTIONS.md:6`).
- **Verification discipline:** as the section above states. Measured cost:
  - `just test`: about 22 seconds.
  - `just test-browser`: about 57 seconds.
  - `just test-a0lite`: about 1 second.
- **No item edits a status table**, and no item agent commits. The dispatching session makes each
  item's one closing commit after accepting it.

### PB Post-plan burndown drafting

### B1 The install test fails on a copy that carries `__pycache__`

Lifetime: persistent. Rating: mechanical. Agent: devpro:python-coder.

Precondition: PB landed.

Implements: [ARCHITECTURE.md a0lite plugin](ACTIVE_DESIGN.md#architecturemd-a0lite-plugin-1),
test part, the second asserted fact of its install test. The relative file set under
`plugins/chattr/chattr`, every file counted, equals the source's set minus every `__pycache__`
path.

Scope: `tests/test_a0lite_install.py`.

Facts:

- `tests/test_a0lite_install.py:15–17` define `file_set(root)`, which drops every path holding
  `__pycache__`.
- `:73` reads `        self.assertEqual(file_set(installed), file_set(SOURCE))`. That filters the
  installed side as well, so the planted probe is dropped from both sides.
- `:21` defines `tree(root)`, which maps every file, unfiltered, to its text. `:96` and `:100` use
  it in `test_dry_run_changes_nothing`.
- `a0lite/install.py:47` reads
  `    shutil.copytree(SOURCE, target, ignore=shutil.ignore_patterns("__pycache__"))`.

Edit: add
`def all_files(root): return {p.relative_to(root) for p in root.rglob('*') if p.is_file()}` beside
`file_set`, and make `:73` read `self.assertEqual(all_files(installed), file_set(SOURCE))`. Do not
use `tree()`: it decodes file contents, and under the probe the copy would hold a `.pyc`.

Failure first, as a mutation probe:
1. With the test edited, delete `, ignore=shutil.ignore_patterns("__pycache__")` from
   `a0lite/install.py:47`.
2. Run `just test`. `test_install_replaces_folder_without_caches` must fail on the file-set
   assertion, naming an `extensions/__pycache__/install-probe-<pid>.txt` path.
3. Restore the line. `git diff --quiet -- a0lite/install.py` must then exit 0.

The report quotes the failure.

Done-line: `just test` passes, and `git diff --name-only -- ':!ACTIVE_*'` lists only
`tests/test_a0lite_install.py`.

### B2 The installer fails safe on git, and defaults to `A0LITE_HOME`

Lifetime: shipped. Rating: expert. Agent: devpro:python-coder.

Precondition: B1 landed.

Implements: [ARCHITECTURE.md a0lite plugin](ACTIVE_DESIGN.md#architecturemd-a0lite-plugin-1),
which states the behavior in its Install bullet:
- Its code part's `a0lite/install.py` bullet.
- Its test part's two new tests, "a git failure changes nothing" (a plain run and a `--dry-run`
  run) and "the home defaults to `A0LITE_HOME`, else `~/.a0lite`" (two cases), and the paragraph
  on the run helper and run time.

Scope: `a0lite/install.py`, `tests/test_a0lite_install.py`.

Facts:

- `a0lite/install.py:26` reads
  `    parser.add_argument("--a0home", default="~/.a0lite", help="a0lite home (default: ~/.a0lite)")`.
- `:31` builds `owner` from `Path(args.a0home).expanduser()`, with no `resolve()`.
- `:35–38` remove `owner` before `:50` calls `checkout_version()`.
- `git()` at `:12–14` runs with `check=True` and `capture_output=True`. A failure raises
  `CalledProcessError`, whose traceback does not show git's stderr. A missing `git` executable
  raises `FileNotFoundError`.
- a0lite resolves its home as `A0LITE_HOME`, else `~/.a0lite`
  (`~/.a0lite/app/a0lite/core/paths.py:13`).
- `tests/test_a0lite_install.py:31–38` is `run_command`, which asserts exit status 0. The new
  git-failure test needs a run that may exit non-zero; extend the helper so that a test can expect
  that.
- With `GIT_DIR` set to an empty directory, `git rev-parse --short HEAD` exits non-zero, and its
  stderr reads `fatal: not a git repository`.
- Reference search for the changed symbols: `git grep -n -E 'checkout_version|def git|a0home' -- '*.py'`
  lists only `a0lite/install.py` and `tests/test_a0lite_install.py`.

Tests: as that test part directs, in `tests/test_a0lite_install.py` only. The two tests are new.
The run helper changes as the paragraph above says. No existing test's expectation changes.

Failure first: write the two tests first. Then run `just test` before changing the installer.
- "a git failure changes nothing" must fail. On the plain run, either the `--a0home` tree differs,
  because the old install is gone, or stderr lacks `not a git repository`. The `--dry-run` run
  exits 0, because today's dry run reads no version.
- The `A0LITE_HOME` case of the home-default test must fail. The plugin lands under
  `<HOME>/.a0lite`, the test's second temporary directory, and not under `A0LITE_HOME`.
- The `~/.a0lite` fallback case already passes before the change, because today's default
  expands `~` through `HOME`. It pins the fallback, and no failure is expected from it.

Then change `a0lite/install.py`. The report quotes both failures.

Done-line: `just test` passes.

### B3 `test-a0lite` fails when it cannot run the suite, in the shell house style

Lifetime: persistent. Rating: expert. Agent: devpro:shell-dsl-coder.

Precondition: B2 landed.

Implements: [ARCHITECTURE.md a0lite plugin](ACTIVE_DESIGN.md#architecturemd-a0lite-plugin-1),
code part, the `justfile` bullet's `test-a0lite` sentences:
- the defaults taken from `${A0LITE_HOME:-${HOME}/.a0lite}`;
- the absent-dependency line and exit status 1;
- the house-style sentence.

Scope: `justfile`, the `test-a0lite` recipe and its comment line only.

Facts:

- `justfile:10` reads
  `# a0lite plugin suite (a0lite/tests/test_chattr.py) under an installed a0lite's Python; skips by name when a dependency is absent`.
  It stops saying "skips".
- `justfile:14–15` read
  `    export A0LITE_SRC="${A0LITE_SRC:-$HOME/.a0lite/app}"` and
  `    export MCP_PLUGIN="${MCP_PLUGIN:-$HOME/.a0lite/config/.a0lite/plugins/malaga82/a0_mcp_plugin}"`.
- `justfile:18–23` hold the dependency loop: `if [ ! -e "$dep" ]; then`, then
  `echo "SKIP a0lite/tests/test_chattr.py: $dep absent" >&2`, then `exit 0`.
- The rest of the body uses unbraced variables: `$checkout`, `$CHATTR_SRC` and `$A0LITE_SRC` at
  `:16–17` and `:24–25`.
- No other file reads the `SKIP` line: `git grep -n -F 'SKIP a0lite' -- ':!ACTIVE_*'` lists
  `justfile:20` and `README.md:677`. B6 rewrites the README line.

Tests: none. The design gives the recipe no test entry, and the done-line runs both of its paths.

Failure first: before the edit, run both done-line checks that the edit turns to failures:
- `A0LITE_SRC=/nonexistent just test-a0lite` prints
  `SKIP a0lite/tests/test_chattr.py: /nonexistent/a0lite absent` and exits 0.
- `A0LITE_HOME=/nonexistent just test-a0lite` ignores `A0LITE_HOME`, runs the suite and exits 0.

Record both exit statuses.

Done-line, each check run once at the end:
- `just test-a0lite` passes, ending `ALL OK`.
- `A0LITE_SRC=/nonexistent just test-a0lite` exits non-zero. Its stderr names
  `a0lite/tests/test_chattr.py` and `/nonexistent/a0lite`.
- `A0LITE_HOME=/nonexistent just test-a0lite` exits non-zero. Its stderr names a path under
  `/nonexistent`.

### B4 The prompt section states only what the plugin knows, and is kept only with the instructions

Lifetime: shipped. Rating: expert. Agent: devpro:python-coder.

Precondition: B3 landed.

Implements: [SPEC.md a0lite integration](ACTIVE_DESIGN.md#specmd-a0lite-integration-1), code
part, its second paragraph, on `section` and `chattr_section`. Also its test part's new
`test_section_kept_only_with_instructions`. The behavior is the one stated in ARCHITECTURE.md
"a0lite plugin", Prompt section, as amended in
[ARCHITECTURE.md a0lite plugin](ACTIVE_DESIGN.md#architecturemd-a0lite-plugin).

Scope: `a0lite/chattr/extensions/chattr.py`, `a0lite/tests/test_chattr.py`.

Facts:

- `chattr.py:49–54` is `section`. Its text tells the model where to answer, in the sentence
  "When a message is addressed to you (@{name} or @all), answer with mcp_{SERVER}_chat_send in
  the same channel: nobody sees your terminal." That sentence goes.
- The server carries its own rule on where to reply:
  `git grep -n -F 'same channel or job' -- mcp_bridge.py` prints
  `mcp_bridge.py:71:    "chat_send in the same channel or job. "`.
- `chattr.py:71–83` is `chattr_section`. `:76–82` keep the section in `chat.meta` whatever
  `server_instructions` returned.
- `chat.update` sets `chat.meta[key]` in memory (`~/.a0lite/app/a0lite/extensions/chat.py:185–190`).
  So the new test can read `chattr.chat.meta`.
- `test_through_proxy` asserts that every `mcp_<word>` tool name in the section is a key of
  `mcp.cache`. The fake `Upstream` lists only `chat_send` (`test_chattr.py`, the `tools/list`
  branch). So the section names no `mcp_{SERVER}_chat_claim`, and refers to `chat_claim` by its
  bare name.
- `test_chattr.py:160` asserts that the section names `mcp_chattr_chat_send` in full. The trimmed
  section keeps that name.
- `main()` at `test_chattr.py:177–187` calls `test_section(url)` at `:182`. The new test goes
  right after it. The suite imports no `socket` yet.

Tests: as that test part directs. `test_section_kept_only_with_instructions` is new. No existing
test's expectation changes.

Failure first: write the new test, all three calls, first. Then run `just test-a0lite` before
changing `chattr_section`. The new test must fail, either because `chat.meta` holds
`chattr.section` after the unreachable first call, or because the second call's result lacks
`INSTRUCTIONS`. The report quotes the failure.

Done-line: `just test-a0lite` passes, ending `ALL OK`.

### B5 Contract documents: the amended SPEC and ARCHITECTURE sections, and the CONVENTIONS citation

Lifetime: persistent. Rating: mechanical. Agent: devpro:prompt-engineer.

Precondition: B4 landed.

Implements, applied to their targets verbatim:

- [SPEC.md a0lite integration](ACTIVE_DESIGN.md#specmd-a0lite-integration): one pair, the whole
  section.
- [ARCHITECTURE.md a0lite plugin](ACTIVE_DESIGN.md#architecturemd-a0lite-plugin): one pair, the
  whole section.

It also makes one CONVENTIONS edit, because the gate's target no longer skips.

Scope: `SPEC.md`, `ARCHITECTURE.md`, `CONVENTIONS.md`.

Facts:

- `just devpro-check-design-deltas-applied` today prints
  `pairs: 4, landed: 2, pending: 2, drifted: 0, conflicting: 0, problems: 0` and exits 1.
- Each pair's **As it stands** passage is its document's whole last section:
  - `SPEC.md:188–203`, from `## a0lite integration` to the end of the file;
  - `ARCHITECTURE.md:347–395`, from `## a0lite plugin` to the end of the file.

  Both files end in a single newline.
- The **Becomes** blocks are `ACTIVE_DESIGN.md:57–71` and `ACTIVE_DESIGN.md:135–202`, inside the
  fences that `grep -n '^```' ACTIVE_DESIGN.md` lists at `56`/`72` and `134`/`203`. Confirm the
  fence lines first; if they moved, use the new ranges. Then replace each section by copying, never
  by retyping:
  - `{ command head -n 187 SPEC.md; command sed -n '57,71p' ACTIVE_DESIGN.md; } > .devpro-temp/B5-SPEC.md && command mv .devpro-temp/B5-SPEC.md SPEC.md`
  - `{ command head -n 346 ARCHITECTURE.md; command sed -n '135,202p' ACTIVE_DESIGN.md; } > .devpro-temp/B5-ARCH.md && command mv .devpro-temp/B5-ARCH.md ARCHITECTURE.md`
- `CONVENTIONS.md:15–16` read:

  ```markdown
  - `just test-a0lite` runs the a0lite plugin's suite, `a0lite/tests/test_chattr.py`. What it
    needs and how it skips are in ARCHITECTURE.md "a0lite plugin", Runner targets.
  ```

  "how it skips" becomes "what it does where they are absent", and nothing else changes.

Tests: none; these documents carry no test entry.

Done-line:
- `just devpro-check-design-deltas-applied` reports `pairs: 4, landed: 4` with 0 problems.
- `git grep -n -i skip -- CONVENTIONS.md` prints nothing.

### B6 README: a first-time reader can install and run the a0lite plugin

Lifetime: shipped. Rating: expert. Agent: devpro:tech-writer.

Precondition: B5 landed.

Implements: [ARCHITECTURE.md a0lite plugin](ACTIVE_DESIGN.md#architecturemd-a0lite-plugin-1),
code part, the `README.md` bullet, whole as amended.

Scope: `README.md`.

Facts:

- `README.md:608` is `### a0lite`, under `## Advanced setup`. The subsection runs to `:622`, the
  line before `## Architecture` at `:624`.
- `README.md:7` is the intro's list of agents with built-in support. It ends
  `**[MiniMax](https://platform.minimax.io)** — and any MCP-compatible agent can join.` and does
  not name a0lite.
- `README.md:677` is the "Running tests" paragraph on `just test-a0lite`. It restates the defaults
  and says the target prints `SKIP ...` and exits 0. After B3, the target exits non-zero instead.
- `README.md:685` is the Requirements bullet for `just`:
  `- **Running the tests (Mac/Linux only)**: [`just`](https://github.com/casey/just); see [Running tests](#running-tests)`.
- The installer's options and default home are in `a0lite/install.py`'s `argparse` setup (after
  B2). Read them there; the README states the default as `A0LITE_HOME`, else `~/.a0lite`.
- "New a0lite sessions pick it up" holds: a0lite fixes its loaded plugins until the process
  starts again (`~/.a0lite/app/a0lite/core/plugins.py:20`). The README keeps that sentence.
- `README.md:3`, the credit line, is not edited.

Tests: none; the design gives `README.md` no test entry.

Done-line: no runner target checks `README.md`. The package is done when these searches give these
answers:
- `git grep -n -F 'SKIP' -- README.md` prints nothing.
- `git grep -n -E 'A0LITE_HOME|--a0home|--dry-run' -- README.md` lists at least one line in the
  `### a0lite` subsection.
- `command sed -n 7p README.md | command grep -c a0lite` prints `1`.
