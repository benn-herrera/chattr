# Plan: phone layout for the web UI

Release: none — the work lands on the `local-dev` branch.

Implements the accepted design [ACTIVE_DESIGN.md](ACTIVE_DESIGN.md): its SPEC delta, its
ARCHITECTURE delta and its two Code delta entries, plus the test tooling that runs the entries'
tests and the checkpoint gate that binds them.

## Kickoff decisions

- **Test dependencies** live in a new `requirements-dev.txt` that includes `requirements.txt`,
  installed into the project's own `.venv` — the virtual environment the quickstart scripts
  create (`macos-linux/start.sh` line 23: `"$PYTHON_BIN" -m venv .venv`). No second environment.
  Browser binaries come from Playwright's own installer, Chromium and WebKit only. Measured on
  2026-12-28 from `https://pypi.org/pypi/<name>/json` and
  `https://pypistats.org/api/packages/<name>/recent`:

  | Package | Latest, released | Downloads last month | Status | Direct deps | License |
  | --- | --- | --- | --- | --- | --- |
  | `playwright` | 1.66.1, 2026-12-18 | 155,688,218 | active | 1 (`greenlet`, cp315 wheels published) | Apache-2.0 |
  | `pytest` | 9.2.0, 2026-10-27 | 1,071,075,310 | active | 4 on Python 3.11+ off Windows (`iniconfig`, `packaging`, `pluggy`, `pygments`) | MIT |

  Both licenses are compatible with the project's MIT `LICENSE`. Neither package is installed today:
  `command ls .venv/bin | command grep -E 'pytest|playwright'` prints nothing, and
  `requirements.txt` holds only `fastapi`, `uvicorn[standard]` and `mcp`.
- **Runner targets** call `.venv/bin/python`, the interpreter the quickstart scripts install
  dependencies into (`macos-linux/start.sh` line 27: `.venv/bin/python -m pip install -q -r
  requirements.txt`). The targets serve macOS and Linux.
- **The isolated browser-test server** is `run.py` started by a runner script with free ports, a
  throwaway data directory and upload directory, and a loopback bind address. `run.py` has no way to
  set the bind address today, and this checkout's `config.toml` binds every interface (`command git
  show HEAD:config.toml | command grep -n host` prints `3:host = "0.0.0.0"`), on which `run.py`
  exits unless given `--allow-network` and then waits for a typed `YES` (`run.py` lines 149-171). P2
  adds the `--host` override the design's entry "Server bind address" states, beside the existing
  `--port` and `--data-dir` overrides.
- **Throwaway files** of the browser-test runner go in a temporary directory under `build/`, which
  `.gitignore` already ignores (`command grep -n '^build/' .gitignore` prints `build/`).
- **Static file versions:** a change to a file `static/index.html` references, by `<link href>`
  or `<script src>`, bumps that reference's `?v=`, as the commits that changed `static/chat.js` do
  (`for c in $(command git log -4 --format=%h -- static/chat.js); do command git show --stat
  --format= $c | command grep -c static/index.html; done` prints 0, 1, 1, 1).
- **Order:** P1, P1b, P2, P3 run in sequence. P4 shares no file with any other package and may run
  beside P1–P3. P5 follows P3. P6 follows P4 and P5; P7 and P8 follow P6 in that order, one at a
  time: they share `static/mobile.css`, `static/chat.js` and `static/index.html`. P7b follows P8:
  it shares `static/mobile.css`, `static/index.html` and `tests/browser/phone_layout.py` with P7
  and P8. P9 follows P7b and the owner's manual iPhone check.
- **Expected red between packages:** from P5 until P8 lands, `just test-browser` fails on the
  `phone_layout.py` checks the later packages make pass. Each package's done-line names the checks
  it leaves failing. No checkpoint commit is made between P5 and P8.

## Verification discipline (every package brief carries it)

Verification is proportionate to the edit: the default is reading the file. A test runs only
where the edit's correctness is genuinely in doubt, and then the smallest test that could fail.
The done-line runs once, at the package's end. Battery costs: `just test`, the pytest suite under
`tests/`, has not been timed, because pytest is not installed today; P1's report records its
measured seconds and later briefs carry that figure. `just test-browser` is estimated at 30 to
60 seconds for `phone_layout.py` (the design's estimate, not measured) plus `voice_typing.py`'s
eleven page loads; P3's and P5's reports record the measured seconds.

## P1 Test dependencies and the `test` target

Lifetime: persistent. Rating: mechanical. Agent: devpro-python-coder.

Scope: new `requirements-dev.txt`; `justfile`; `README.md`.

- `requirements-dev.txt`, in `requirements.txt`'s style of lower bounds:

  ```
  -r requirements.txt
  pytest>=9.2
  playwright>=1.66
  ```
- `justfile` today holds one line,
  `import? '.a0lite/plugins/devpro/devpro/tools/runner-snippets/devpro.just'`. Keep it first and
  add after it:

  ```just
  # Unit and server tests (pytest suite under tests/)
  test:
      .venv/bin/python -m pytest tests
  ```
  `tests/browser/voice_typing.py` is not collected: pytest collects `test_*.py` by default.
- `README.md`: a new `## Running tests` section directly before `## Requirements` (today
  `command grep -n '^## Requirements' README.md` prints `635:## Requirements`), stating: install
  the test dependencies with `.venv/bin/python -m pip install -r requirements-dev.txt` and the
  browsers with `.venv/bin/python -m playwright install chromium webkit`; run `just test` for the
  pytest suite. P3 adds the browser-test paragraph to the same section.

Before the done-line, install the dependencies with the two commands above; they are the
documented setup, not an ad-hoc substitute for a target.

Done-line: `just test` passes. A test failing in that first run, on code this package does not
touch, is reported with its failure quoted, never edited; the report also states the run's
measured seconds.

## P1b Scope the Windows-platform patch in the network-share test

Lifetime: persistent. Rating: mechanical. Agent: devpro-python-coder.

Scope: `tests/test_advisory_followups.py`, method
`NetworkPathTests.test_windows_shares_are_refused_before_anything_touches_them` only. `app.py` is
not edited.

Facts:

- The test patches the whole process's platform around each request:
  `command grep -n 'patch("sys.platform", "win32")' tests/test_advisory_followups.py` prints
  `26:        with patch("sys.platform", "win32"), patch.object(app, "Path") as touched:`.
  `TestClient` starts its event loop inside `client.post`, under that patch, and asyncio picks its
  loop policy from `sys.platform` on first use (`asyncio/events.py`, `_init_event_loop_policy`:
  `if sys.platform == 'win32': from .windows_events import _DefaultEventLoopPolicy`). Today
  `just test` fails the test's 5 subtests, one per path, each with `ModuleNotFoundError` for
  `_overlapped`, raised from `asyncio/windows_events.py`.
- `app.open_path` reads the platform through a function-local `import sys`, not a module global:
  `command sed -n 2483,2494p app.py` shows `    import sys` at line 2483, the refusal
  `    if sys.platform == "win32" and _is_network_path(path):` at line 2489 and
  `        if sys.platform == "win32":` at line 2494. `patch.object(app, "sys", ...)` therefore
  does not reach the handler; the patch stays on `sys.platform` and is narrowed in time instead.
- `sys.platform` is the only `sys` attribute `open_path` reads:
  `command sed -n 2474,2524p app.py | command grep -o 'sys\.[a-z_]*' | sort -u` prints
  `sys.platform` (its third use is `elif sys.platform == "darwin"` at line 2502).
- `open_path` holds no `await`: `command sed -n 2474,2524p app.py | command grep -c await` prints
  `0`. Its body runs start to finish without yielding to the event loop, so a patch entered and
  left inside a wrapper coroutine covers the handler and nothing else the loop runs.

**CODE:** inside the test method, before the `with` statement, define an async wrapper that
applies the platform patch only while `app.open_path` runs, and route `/open` to it on a fresh
app; drop `patch("sys.platform", "win32")` from the `with` statement and keep
`patch.object(app, "Path") as touched`. The method becomes:

```python
    def test_windows_shares_are_refused_before_anything_touches_them(self):
        async def open_path_as_windows(body: dict):
            with patch("sys.platform", "win32"):
                return await app.open_path(body)

        api = FastAPI()
        api.add_api_route("/open", open_path_as_windows, methods=["POST"])
        client = TestClient(api)
        with patch.object(app, "Path") as touched:
            for path in (r"\\evil\share", "//evil/share", r"\/evil\share", r"\\?\UNC\evil\share", r"\\.\pipe\x"):
                with self.subTest(path=path):
                    self.assertEqual(client.post("/open", json={"path": path}).status_code, 400)
            touched.assert_not_called()
```

`setUp` and `test_local_paths_and_wsl_folders_are_not_network_paths` are unchanged.

**TEST:** changes the existing test
`NetworkPathTests.test_windows_shares_are_refused_before_anything_touches_them`; no new test. It
still shows that on Windows `POST /api/open-path` refuses a network-share path with 400 before
any `Path` is built. Tier: integration, the real handler behind a real FastAPI route through
`TestClient`. Oracle: the refusal the handler's comment states ("Even checking that a share exists
makes Windows sign in to that computer, so refuse first"). Setup: real FastAPI, `TestClient` and
`app.open_path`; faked are `sys.platform`, for the handler's run alone, and `app.Path`, a `Mock`
whose calls are checked. Its own route, not `setUp`'s client, because the platform patch must sit
between the route and the handler; the added cost is one `FastAPI` instance per run. Its
assertions are unchanged: status 400 for each of the five paths, and `touched.assert_not_called()`.
Wrong implementation it fails on: `open_path` without the `win32` refusal, or with it after
`Path(path)`, returns 500 instead of 400 and calls the patched `Path`, failing the status
assertion and `assert_not_called`. No existing test becomes
obsolete.

Done-line: `just test` passes with 0 failures. The failure the 5 subtests give before the edit is
the `ModuleNotFoundError` for `_overlapped` stated above; observe it in the first `just test` run
before editing.

## P2 `--host` override

Lifetime: shipped. Rating: mechanical. Agent: devpro-python-coder.

Implements the Code delta entry
[SPEC.md, section "Server bind address" (Code delta)](ACTIVE_DESIGN.md#specmd-section-server-bind-address-1).

Scope: `config_loader.py`, `run.py`, `wrapper.py`, `wrapper_api.py`,
`tests/test_config_overrides.py`, `README.md`.

Reference search, `command git grep -n -e _ENV_OVERRIDES -e CLI_OVERRIDE_FLAGS -e is_int`:

```
config_loader.py:29:# Mapping: env var name → (config section, key, is_int)
config_loader.py:30:_ENV_OVERRIDES = [
config_loader.py:39:CLI_OVERRIDE_FLAGS = [
config_loader.py:70:    for flag, env in CLI_OVERRIDE_FLAGS:
config_loader.py:83:    for env_var, section, key, is_int in _ENV_OVERRIDES:
config_loader.py:87:        if is_int:
```

Edits:

- `config_loader.py`: every non-int override is resolved as a path today (lines 93-99), which
  would turn `127.0.0.1` into a path under the working directory. Replace the tuple's fourth
  field `is_int` with `kind`, one of `"int"`, `"path"` or `"str"`: `AGENTCHATTR_DATA_DIR` and
  `AGENTCHATTR_UPLOAD_DIR` `"path"`, the three port variables `"int"`. Add
  `("AGENTCHATTR_HOST", "server", "host", "str")` to `_ENV_OVERRIDES` and
  `("--host", "AGENTCHATTR_HOST")` to `CLI_OVERRIDE_FLAGS`. In `_apply_env_overrides`, the
  empty-value skip (`if raw is None or raw == "": continue`, lines 85-86) stays ahead of every
  kind branch; `"int"` keeps today's int branch, `"path"` today's path branch, and `"str"` stores
  the value as given. Update the line 29 comment and add `AGENTCHATTR_HOST → server.host` to the
  module docstring's list.
- `run.py` `_parse_args` (beside lines 27-31), `wrapper.py` `main` (beside lines 642-646) and
  `wrapper_api.py` `main` (beside lines 68-72): add
  `parser.add_argument("--host", default=None, help="Override server.host (address)")` after the
  `--upload-dir` line, in each file's column alignment. `run.py`'s security check keeps reading
  the loaded host, so `--host 127.0.0.1` starts without it.
- `README.md`, section "Per-project isolation": add `AGENTCHATTR_HOST` — overrides `server.host`
  to the env var list, and after the CLI flags example one sentence that `--host` overrides
  `server.host` the same way, accepted by all three entry points and acted on by `run.py`, the
  one that binds.

Tests: the entry's **TEST:** part exactly as written. `ENV_VARS` gains `AGENTCHATTR_HOST`. "Host
option reaches the config and wins" goes in `CliOverrideExtractionTests`; "Empty host variable
keeps the configured host" goes in `ConfigOverrideTests` and reads `server.host` from
`ROOT / "config.toml"` with `tomllib` at test time. The addresses are the entry's
(`198.51.100.1` for the variable, `Bind-Test.Example` for the option). The entry's integration
check is `just test-browser`'s server start, which P3 builds. No existing test changes.

Failure to observe first: with the tests written and only the `AGENTCHATTR_HOST` and `--host`
rows added under today's `is_int=False`, `just test` fails "Host option reaches the config and
wins" with the host resolved to a path ending in `/Bind-Test.Example`; then make the kind change.
The empty-value test passes at that point too: it guards the kind change, not the rows.

Done-line: `just test` passes.

## P3 Browser-test runner, `test-browser` target and checkpoint gate

Lifetime: persistent. Rating: expert. Agent: devpro-python-coder.

Precondition: P2 landed.

Scope: new `tests/run_browser_tests.py`; `justfile`; new `CONVENTIONS.md`; `README.md`;
`tests/browser/voice_typing.py` (docstring only).

- `tests/run_browser_tests.py` (Python 3.11, stdlib only), run from the repository root:
  1. Takes three free loopback ports (bind a socket to `("127.0.0.1", 0)`, read the port, close)
     for the web UI, MCP HTTP and MCP SSE.
  2. Creates a `tempfile.TemporaryDirectory(prefix="browser-tests-", dir=<repo>/build)`, making
     `build/` if absent, with `data/` and `uploads/` inside.
  3. Starts `sys.executable run.py --host 127.0.0.1 --port P --mcp-http-port P2
     --mcp-sse-port P3 --data-dir <tmp>/data --upload-dir <tmp>/uploads` with stdin closed.
  4. Polls `http://127.0.0.1:P/` until a GET answers 200, up to 30 seconds; on timeout or early
     exit it prints the server's output and fails. The server's host check accepts an IP literal
     (`_host_allowed`, `app.py` lines 227-229), and `http://127.0.0.1:P` is in its allowed origins
     (`app.py` line 253). Steps 3 and 4 are the design entry's check "Override reaches the
     network-exposure guard": stdin stays closed and `--allow-network` is never passed.
  5. Runs each `tests/browser/*.py`, sorted, as `sys.executable <script> http://127.0.0.1:P`,
     streaming its output, and records each exit status.
  6. Terminates the server in a `finally` (terminate, wait up to 10 seconds, then kill), and the
     temporary directory goes with its context.
  7. Prints a one-line summary naming each failing script and exits 1 if any failed, else 0.
- `justfile`, after `test`:

  ```just
  # Browser tests (tests/browser/*.py) against a throwaway local server
  test-browser:
      .venv/bin/python tests/run_browser_tests.py
  ```
- `CONVENTIONS.md`, new:

  ```markdown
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
  ```
- `README.md` "Running tests": add `just test-browser` and what it runs, as `CONVENTIONS.md`
  states it.
- `tests/browser/voice_typing.py`: its docstring's first paragraph says to run an isolated server
  and pass its URL; say instead that `just test-browser` runs it, and that it takes the server's
  URL as its one argument.

Failure to observe first: with the runner complete, add a scratch `tests/browser/zz_probe.py`
holding `raise SystemExit(1)`, run `just test-browser`, and observe exit status 1 with
`zz_probe.py` named in the summary while `voice_typing.py` passes; delete the probe before the
done-line.

Done-line: `just test-browser` passes (`voice_typing.py` all `PASS`), `just test` passes, and
afterwards `command ls build` lists no `browser-tests-*` entry and
`command pgrep -f 'run.py --host 127.0.0.1'` prints nothing. The report states
`just test-browser`'s measured seconds.

## P4 Apply the SPEC and ARCHITECTURE deltas

Lifetime: persistent. Rating: mechanical. Agent: devpro-python-coder.

Scope: new `SPEC.md`, new `ARCHITECTURE.md`. Neither exists today (`command ls SPEC.md
ARCHITECTURE.md` reports both missing).

The design holds three document blocks and no other fences (`command grep -n '^```'
ACTIVE_DESIGN.md` prints `19:```markdown`, `77:````, `83:```markdown`, `95:````,
`103:```markdown`, `191:````). Copy each by line range, never by retyping:

- [SPEC.md, section "Web UI on a phone"](ACTIVE_DESIGN.md#specmd-section-web-ui-on-a-phone), then
  [SPEC.md, section "Server bind address"](ACTIVE_DESIGN.md#specmd-section-server-bind-address),
  which the design places after it:
  `command sed -n '20,76p' ACTIVE_DESIGN.md > SPEC.md; command printf '\n' >> SPEC.md;
  command sed -n '84,94p' ACTIVE_DESIGN.md >> SPEC.md`.
- [ARCHITECTURE.md, section "Responsive layout"](ACTIVE_DESIGN.md#architecturemd-section-responsive-layout):
  `command sed -n '104,190p' ACTIVE_DESIGN.md > ARCHITECTURE.md`.

Confirm the line ranges against the fence lines above before copying; if `ACTIVE_DESIGN.md` has
changed, re-run the `grep` and use the new ranges. `SPEC.md` opens with `# Specification` and
`ARCHITECTURE.md` with `# Architecture`. Then confirm the copies:
`command diff <(command sed -n '20,76p' ACTIVE_DESIGN.md; command printf '\n'; command sed -n
'84,94p' ACTIVE_DESIGN.md) SPEC.md` and
`command diff <(command sed -n '104,190p' ACTIVE_DESIGN.md) ARCHITECTURE.md` each print nothing.

The delta check holds no pair for a whole-document creation (today it prints `pairs: 0`), so it
cannot fail on these files; the copy by line range and the two `diff` commands carry their
fidelity.

Done-line: `just devpro-check-design-deltas-applied` reports 0 problems.

## P5 Phone-layout browser tests

Lifetime: persistent. Rating: expert. Agent: devpro-python-coder.

Precondition: P3 landed.

Scope: new `tests/browser/phone_layout.py`.

Implements the `**TEST:**` part of the design entry
[ARCHITECTURE.md, section "Responsive layout" (Code delta)](ACTIVE_DESIGN.md#architecturemd-section-responsive-layout-1)
exactly as written: its harness rules, setups, the two oracles (effective opacity, hit test) and
its eight checks — Portrait chat fits and works; Breakpoint has one value; Composer above the
keyboard; Panels are one-at-a-time overlays; Channel drawer; Touch targets; Tap reveals hover
controls; Desktop unchanged. Function names follow the checks' titles in snake case, as
`voice_typing.py` names its checks, and each prints `PASS <name> <engine>` or fails the script.
`tests/browser/voice_typing.py` does not change.

The product code does not exist yet, so a check cannot be shown passing here; review each against
its entry's "Fails on" clause instead. A setup error must be told apart from a product failure, as
the entry states. A control the product does not render, or one that does not receive the tap, is a
product failure under the entry's harness rules, so a missing element (such as
`#channel-drawer-toggle` before P7) or one Playwright cannot tap (such as `#settings-toggle` in
Chromium's `Pixel 7` profile: its centre hits its own svg, but Playwright's actionability check
after its own scroll finds `.header-right` intercepting pointer events) is reported as a product
failure, not as a setup error from a timed-out click.

Done-line: `just test-browser` runs `phone_layout.py` to completion, with "Desktop unchanged"
passing and each of the other seven checks failing on a product assertion, not on a setup error
or a script exception; `voice_typing.py` passes. Breakage left: those seven checks, resolved by
P6, P7 and P8. The report lists each check's result and states the measured seconds.

## P6 Breakpoint home, visible height, header and composer

Lifetime: shipped. Rating: expert. Agent: devpro-web-app-expert.

Precondition: P4 and P5 landed.

Implements, from the Code delta entry
[ARCHITECTURE.md, section "Responsive layout" (Code delta)](ACTIVE_DESIGN.md#architecturemd-section-responsive-layout-1),
the ARCHITECTURE.md bullets "The breakpoint's one home", "Desktop guarantee", "Visible viewport
height", "Header and composer at 360 CSS pixels" (all but its hit-area sentence, which is P8's)
and "Help guide threshold". Read `ARCHITECTURE.md` (P4) and `SPEC.md` for the statements.

Scope:

- `static/index.html`: the viewport meta tag (line 5,
  `<meta name="viewport" content="width=device-width, initial-scale=1.0">`) gains
  `interactive-widget=resizes-content`; the `#mobile-css` link, as ARCHITECTURE.md writes it,
  after the `jobs.css` link (line 9); `?v=` bumps for each changed file `static/index.html`
  references, by `<link href>` or `<script src>`.
- `static/mobile.css`, new: `body` and `#app` heights from `--visible-height` with the `100dvh`
  fallback; 16px font on `#input` and `#jobs-conv-input-text`; the header and composer rules.
- `static/core.js`: `window.phoneLayoutQuery` and `window.helpAnchoredQuery`.
- `static/chat.js`: the `visualViewport` `resize` listener setting `--visible-height`; the two
  `window.innerWidth >= 900` checks, `chat.js:4806` in `_helpResizeHandler` and `chat.js:4845` in
  `openHelp` (from `command grep -n 'innerWidth >= 900' static/chat.js`), become
  `window.helpAnchoredQuery.matches`.
- `static/style.css` line 4157, `/* --- Stacked modal mode (narrow viewports < 900px) --- */`,
  names viewports narrower than 56.25em.
- `tests/browser/phone_layout.py` `composer_above_the_keyboard`: after each
  `page.set_viewport_size(half)`, each pair of `assert_inside` reads (field and message) becomes
  one poll for both inside at once, the 2-second poll the "Composer above the keyboard" check's
  `**TEST:**` text states, a timeout raising `AssertionError` with the rectangles read after the
  timeout, as `expect_opacity` does; and the font-size and viewport-meta assertions move to the top
  of the function, immediately after `page = run.page()`. No other check changes.

Failure to observe first: P5's run shows "Portrait chat fits and works" failing; observe it still
failing, and "Composer above the keyboard" failing on a font size, once the `tests/browser/phone_layout.py`
edit is in place and `mobile.css` and the link exist, but before the header rules and the 16px
fonts are written.

Done-line: `just test-browser`, where "Portrait chat fits and works" and "Desktop unchanged" pass,
"Composer above the keyboard" fails, if at all, on a halved-viewport poll (a field or message not
inside the viewport), not on the font-size or viewport-meta assertion,
and `voice_typing.py` passes. Breakage left: "Breakpoint has one value", "Composer above the
keyboard" (the hidden `#jobs-panel`/`#rules-panel` min-widths keep `#timeline` wider than the
viewport until P7's panel rules), "Panels are one-at-a-time overlays" and "Channel drawer",
resolved by P7; "Touch targets" and "Tap reveals hover controls", resolved by P8.

## P7 Panels as overlays, channel drawer, crossing the breakpoint

Lifetime: shipped. Rating: expert. Agent: devpro-web-app-expert.

Precondition: P6 landed.

Implements, from the same Code delta entry, the ARCHITECTURE.md bullets "Panels as overlays",
"Crossing the breakpoint" and "Channel drawer".

Scope, with the openers' locations from `command grep -n 'function toggleJobsPanel\|function
toggleRulesPanel\|function togglePinsPanel\|function toggleSettings\|function
toggleSchedulePopover\|function closeSchedulePopover\|function showSessionLauncher\|function
openHelp\|function closeHelp\|function switchChannel\|function setChannelSidebarMode' static/*.js`:

```
static/channels.js:422:function switchChannel(name) {
static/channels.js:681:function setChannelSidebarMode(mode, persist = true) {
static/chat.js:2266:function toggleSettings() {
static/chat.js:3371:function togglePinsPanel() {
static/chat.js:3971:function toggleSchedulePopover(e) {
static/chat.js:3990:function closeSchedulePopover() {
static/chat.js:4839:function openHelp() {
static/chat.js:4855:function closeHelp() {
static/jobs.js:363:function toggleJobsPanel() {
static/rules-panel.js:89:function toggleRulesPanel() {
static/sessions.js:382:function showSessionLauncher() {
```

- `static/index.html`: `#channel-drawer-toggle`, a `.settings-btn` button at the header's left
  edge, before `.header-logo` (line 16); `?v=` bumps for each changed file `static/index.html`
  references, by `<link href>` or `<script src>`.
- `static/style.css`: a rule hiding `#channel-drawer-toggle` with no media condition; the
  `mobile.css` rule under `body.channels-in-sidebar` shows it.
- `static/mobile.css`: the five panels at full width below the header with `width`, `min-width`,
  `max-width` and `--panel-w` `!important`; `.jobs-grip`, `.rules-grip` and
  `.channel-sidebar-grip` hidden; `#channel-drawer-toggle` shown only under
  `body.channels-in-sidebar`, with `#channel-sidebar` as the left drawer.
- `static/chat.js`: `closeOtherPanels(except)`; its call, guarded by
  `window.phoneLayoutQuery.matches`, in `toggleSettings`, `togglePinsPanel`,
  `toggleSchedulePopover`, `openHelp` and the `#channel-drawer-toggle` click handler; the `change`
  listener on `window.phoneLayoutQuery`.
- `static/jobs.js` `toggleJobsPanel`, `static/rules-panel.js` `toggleRulesPanel`,
  `static/sessions.js` `showSessionLauncher`: the guarded call.
- `static/channels.js` `switchChannel`: closes the drawer only when it changes the current
  channel, after its early return `if (name === window.activeChannel) return;`
  (`static/channels.js:423` at HEAD, from `git show HEAD:static/channels.js | command grep -n
  'name === window.activeChannel) return'`), so tapping the current channel's row leaves the
  drawer open. The row `onclick` in `_channelRow` keeps its guard
  `if (name !== window.activeChannel) switchChannel(name);` (`static/channels.js:297` at HEAD,
  from `git show HEAD:static/channels.js | command grep -n 'if (name !== window.activeChannel)
  switchChannel'`). A tree that drops that guard, or closes the drawer before the early return,
  is restored to this.
- `tests/browser/phone_layout.py`, three test fixes, no other check changing:
  - the class assertions `not_to_have_class(r'.*\bactive\b.*')` in `breakpoint_has_one_value`
    and `assert_overlay_closed`, and `to_have_class(r'.*\bactive\b.*')` in `assert_overlay_open`
    (from `command grep -n 'have_class' tests/browser/phone_layout.py`: lines 355, 417, 434),
    become `re.compile(r'\bactive\b')`, with `import re` added: Playwright's Python API matches
    a `str` against the whole class attribute, never as a pattern, so the `to_have_class` call
    can never pass and the `not_to_have_class` calls pass whatever the page does;
  - `breakpoint_has_one_value`, after `page.set_viewport_size` to 767: the post-crossing
    conditions (neither panel spans the viewport, the timeline spans it, neither toggle carries
    `active`) are polled for together, up to 2 seconds in all, as the "Breakpoint has one value"
    check's `**TEST:**` text states, a timeout raising `AssertionError` with the `#jobs-panel`,
    `#rules-panel` and `#timeline` rectangles and the two toggles' `class` attributes read after
    the timeout, as `expect_both_inside` does; the two toggle-class assertions, already
    `re.compile(r'\bactive\b')` per the bullet above, take `timeout=2000` or move into the same
    `wait_for_function`;
  - `channel_drawer`: after the `'the drawer opens'` `to_be_visible` assertion
    (`phone_layout.py:484`) and before the row tap at `phone_layout.py:485`, `press` on
    `#channel-sidebar .channel-sidebar-row[data-channel="<window.activeChannel>"]
    .channel-sidebar-row-label`, then `expect(page.locator('#channel-sidebar')).to_be_visible()`,
    asserting that tapping the current channel's row leaves the drawer open; the tap on the
    `general` row (`phone_layout.py:485`) and the `window.activeChannel == 'general'` assertion
    after it become a tap on a channel that is not current and an assertion that that channel
    becomes current, as the "Channel drawer" check's `**TEST:**` text states.
Failure to observe first: P6's run shows the four checks failing; observe "Panels are
one-at-a-time overlays" still failing once the `mobile.css` panel rules exist but before
`closeOtherPanels` is called from the openers.

Done-line: `just test-browser`, where every `phone_layout.py` check but "Touch targets" and "Tap
reveals hover controls" passes, "Composer above the keyboard" included, and `voice_typing.py`
passes. Breakage left: those two checks, resolved by P8.

## P8 Touch targets and tap to reveal

Lifetime: shipped. Rating: expert. Agent: devpro-web-app-expert.

Precondition: P7 landed.

Implements, from the same Code delta entry, the hit-area sentence of "Header and composer at 360
CSS pixels" and the bullet "Tap to reveal".

Scope, with the hover sites from `command grep -n ':hover' static/style.css static/jobs.css |
command grep -E 'msg-actions|bubble-copy|convert-job-pill|channel-sidebar-row-actions|bubble-role|code-copy-btn|discord-pill|channel-add|pill-custom-trash'`:

```
static/style.css:207:.header-left:hover .discord-pill {
static/style.css:213:.discord-pill:hover {
static/style.css:873:.message:hover .bubble-copy { opacity: 0.5; }
static/style.css:874:.bubble-copy:hover { opacity: 1 !important; color: var(--text); background: var(--white-08); }
static/style.css:887:.message:hover .msg-actions {
static/style.css:1432:#channel-bar:hover .channel-add { opacity: 1; }
static/style.css:1433:.channel-add:hover { color: var(--accent); }
static/style.css:1705:.channel-sidebar-row:hover .channel-sidebar-row-actions {
static/style.css:1721:.channel-sidebar-row-actions button:hover {
static/style.css:2664:pre:hover .code-copy-btn { opacity: 1; }
static/style.css:2665:.code-copy-btn:hover { color: var(--text); background: var(--white-12); }
static/style.css:2942:.message:hover .bubble-role { opacity: 0.4; max-width: 120px; padding: 1px 6px; color: var(--bubble-color, var(--text-dim)); }
static/style.css:2943:.message:hover .bubble-role.has-role { opacity: 0.7; }
static/style.css:2944:.bubble-role:hover { opacity: 1 !important; background: color-mix(in srgb, var(--bubble-color, var(--text-dim)) 25%, transparent); }
static/style.css:3078:.pill-custom-chip:hover .pill-custom-trash { opacity: 0.8; }
static/style.css:3079:.pill-custom-trash:hover { opacity: 1 !important; color: var(--error-color); }
static/jobs.css:581:.job-msg:hover .job-msg-actions,
static/jobs.css:1055:.message:hover .convert-job-pill { opacity: 0.8; }
static/jobs.css:1056:.convert-job-pill:hover {
```

- `static/mobile.css`: hit areas of at least 44 by 44 CSS pixels, centred, on every tappable
  control in the phone layout, as ARCHITECTURE.md "Header and composer at 360 CSS pixels" states;
  the "Touch targets" check samples them.
- `static/style.css` and `static/jobs.css`: beside each item-level hover reveal above, an
  `@media (hover: none)` block applying the same declarations, as ARCHITECTURE.md "Tap to reveal"
  states: under `.touch-revealed` on `.message` (`.msg-actions`, `.bubble-copy`,
  `.convert-job-pill`, `.bubble-role`, `.code-copy-btn`), on `.job-msg` (`.job-msg-actions`), on
  `.channel-sidebar-row` (`.channel-sidebar-row-actions`) and on `.header-left`
  (`.discord-pill`); with no item class for `#channel-bar .channel-add` and
  `.pill-custom-chip .pill-custom-trash`. `.job-msg-actions.confirming` (jobs.css:582) keeps its
  reveal. A control's own `:hover` rule (such as `.bubble-copy:hover`) does not change, nor do
  the hover rules no element matches: `.rule-card:hover .rule-actions` (style.css:2040; no script
  creates `.rule-actions`) and `.job-card:hover .job-trash-btn` (jobs.css:209; no script creates
  `.job-trash-btn`).
- `static/chat.js`: the delegated listener, active while `(hover: none)` matches, that sets and
  clears `touch-revealed` on `.message`, `.job-msg`, `.channel-sidebar-row` and `.header-left`.
- `static/index.html`: `?v=` bumps for each changed file it references, by `<link href>` or
  `<script src>`.
- `tests/browser/phone_layout.py`: in `tap_elsewhere` (`command grep -n -A1 'def tap_elsewhere'
  tests/browser/phone_layout.py` answers `170:def tap_elsewhere(page):` and
  `171-    press(page.locator('#room-title'))`), `tap_elsewhere` taps `#mention-toggles-row`
  instead of `#room-title`, and first raises `SetupError` unless `document.elementFromPoint` at the
  row's centre returns the row itself, as ACTIVE_DESIGN.md's harness rules require. `#room-title`
  is inside `.header-left`, so tapping it reveals the Discord link instead of hiding it.
- `tests/browser/phone_layout.py`: in `touch_targets`, the pins panel is checked with the setup
  message pinned, as ACTIVE_DESIGN.md's setup *A pinned message* and its "Touch targets" check
  state. `command grep -n -B2 -A1 'for opener, panel in (' tests/browser/phone_layout.py` answers:

  ```
  557-    press(page.locator('#rules-toggle'))
  558-
  559:    for opener, panel in (('#pins-toggle', '#pins-panel'), ('#settings-toggle', '#settings-bar'),
  560-                          ('#schedule-btn', '#schedule-popover')):
  ```

  `('#pins-toggle', '#pins-panel')` leaves that loop's tuple. Between line 557 and the loop,
  `touch_targets` calls a new setup `pin_message(page, message)`, placed after `send_message` in
  the file's Setups section: inside `with setup('a pinned message'):` it presses the message's
  `.msg-text`, presses its `.todo-hint`, and waits with
  `expect(message).to_have_class(re.compile(r'\bmsg-todo-todo\b'))`. Then `touch_targets` presses
  `#pins-toggle`, raises `SetupError` unless `#pins-list .todo-item` filtered by the first line of
  the message's `.msg-text` inner text, its unique text, is present, runs
  `check(controls_in('#pins-panel'))`, and presses `#pins-toggle` again.
- `tests/browser/phone_layout.py`: the channel drawer's check alone passes over controls whose
  effective opacity is 0, as ACTIVE_DESIGN.md's "Touch targets" check states, so it skips
  unrevealed rows' `.channel-sidebar-row-actions` buttons. `command grep -n "hitFailures(selector,
  visibleOnly)\|filter(el => !visibleOnly\|^def hit_failures\|phoneLayoutTest.hitFailures(s,
  v)\|def check(selector\|failures.extend(hit_failures\|check(controls_in('#channel-sidebar'))"
  tests/browser/phone_layout.py` answers lines 60, 62, 249, 250, 530, 531 and 594. `hitFailures`
  takes a third parameter `opaqueOnly`, and line 62 becomes `.filter(el => (!visibleOnly ||
  this.visible(el)) && (!opaqueOnly || this.opacity(el) > 0));`. `hit_failures` and `check` each
  gain `opaque_only=False` and pass it through: `hit_failures` evaluates `([s, v, o]) =>
  phoneLayoutTest.hitFailures(s, v, o)` with `[selector, visible_only, opaque_only]`. Line 594
  becomes `check(controls_in('#channel-sidebar'), opaque_only=True)`. `visible` itself does not
  change, since `press`'s centre assertion uses it too. No other check passes `opaque_only`; the
  schedule popover, help guide and job confirm buttons are at opacity 0 while they fade in, and
  must stay checked.

Apart from these three `phone_layout.py` edits, nothing in the file changes.

Failure to observe first: P7's run shows both checks failing; observe "Tap reveals hover
controls" still failing once the `(hover: none)` blocks exist but before the listener is written.

Done-line: `just test-browser` passes, every `phone_layout.py` check and `voice_typing.py`
included, and `just test` passes.

## P7b Pins panel and settings bar over the timeline

Lifetime: shipped. Rating: expert. Agent: devpro-web-app-expert.

Precondition: P8 landed.

Implements, from the same Code delta entry, the pins panel's and the settings bar's part of the
ARCHITECTURE.md bullet "Panels as overlays", which P7 left unmet, and the sentences of the
"Panels are one-at-a-time overlays" check that begin "Each time the pins panel or the settings
bar opens". On the phone layout both panels stay in `#app`'s flex column above
`#content-area`, so opening either pushes `#timeline` down. `#app` is `display: flex;
flex-direction: column` (`static/style.css:143`), and its children, from `command grep -nE
'<header|<footer|id="(settings-bar|pins-panel|channel-bar|session-bar|content-area|scroll-anchor)"'
static/index.html`, run `header` (15), `#settings-bar` (67), `#pins-panel` (156),
`#channel-bar` (163), `#session-bar` (175), `#content-area` (187), `#scroll-anchor` (259),
`footer` (261). The jobs, rules and channel panels already overlay, positioned inside
`#content-area`.

Scope:

- `tests/browser/phone_layout.py`, in `panels_are_one_at_a_time_overlays`: after
  `run.page(360)`, the top of `#timeline`'s bounding box is read once; each time `#pins-panel` or
  `#settings-bar` opens, in both of the check's loops, after `assert_overlay_open` for it, the
  conditions the check's text states are polled for together with one `page.wait_for_function`,
  `timeout=2000`, a timeout raising `AssertionError` with the `header`, panel and `#timeline`
  rectangles and the visible viewport's bottom read after the timeout, as `expect_both_inside`
  does, and once more for `#settings-bar` on `run.page(360, 480)`. The other panels' assertions do
  not change, and nothing else in the file changes.
- `static/mobile.css`: `#pins-panel` and `#settings-bar` no longer each holding a row of `#app`'s
  column above `#content-area`, placed below the header at the full viewport width, painted over
  `#timeline`, each with its bottom inside the visible viewport, the settings bar's content beyond
  that scrolling inside the bar. `style.css`'s `max-height: 500px` on `#settings-bar`
  (`static/style.css:403`) is capped so the bar's bottom stays inside the visible viewport: on a
  visible viewport shorter than the header plus 500px, the uncapped bar's bottom would fall
  off-screen.
  Neither panel covers a header control: `press`'s centre assertion on `#pins-toggle` and
  `#settings-toggle` catches one that does. An absolutely positioned child
  of a flex container takes its static position as the container's sole item (CSS Flexible Box
  Layout Level 1, §4.1), so `position: absolute` with no `top` puts the panel over the header.
  The existing phone rules for `#settings-bar` and `#settings-bar.hidden, #pins-panel.hidden`
  stay in force. `static/style.css` does not change: the desktop layout keeps both panels in the
  flow.
- `static/index.html`: the `mobile.css` `?v=` bump (`?v=4` at line 10 from `command grep -n
  'mobile.css?v=' static/index.html`).

Failure to observe first: with the `phone_layout.py` edit made and `static/mobile.css`
unchanged, `just test-browser` reports "Panels are one-at-a-time overlays" failing in both
engines on `#pins-panel`, `#timeline`'s top below where it was read at load.

Done-line: the checkpoint gate passes: `just test`, `just test-browser` (every
`phone_layout.py` check and `voice_typing.py` included), `just devpro-check-plan`.

## P9 Post-plan review

Lifetime: persistent. Rating: expert. Agent: the post-plan reviewers below.

Precondition: P7b landed, and the owner's manual check on a real iPhone in Safari, against a
server built from P7b's commit that the phone can reach: focus the main composer, then a job
conversation's composer, and confirm each sits directly above the on-screen keyboard with the
newest message visible. This is the only coverage of the `--visible-height` path the design names.
The owner's result is recorded in the review document; a failure is a finding.

Reviewers, given `SPEC.md`, `ARCHITECTURE.md`, `CONVENTIONS.md` and `ACTIVE_DESIGN.md`, not this
plan: devpro-web-app-expert (`static/`), devpro-python-coder (`config_loader.py`, `run.py`,
`wrapper.py`, `wrapper_api.py`, `tests/`), devpro-architect (structure, and the project documents'
claims about the code), devpro-tech-writer (`README.md`), devpro-prompt-engineer (`SPEC.md`,
`ARCHITECTURE.md`, `CONVENTIONS.md`). Each writes its review to `.devpro-temp/`; the session
synthesizes them into `ACTIVE_PLAN_REVIEW.md`.

Done-line: `ACTIVE_PLAN_REVIEW.md` exists, records the manual iPhone check's result, and the
checkpoint gate passes: `just test`, `just test-browser`, `just devpro-check-plan`.

## Post-plan burndown

### PB Post-plan burndown drafting

Drafted from `ACTIVE_PLAN_REVIEW.md` once the post-plan review lands.
