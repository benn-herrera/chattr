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

The items below were drafted from [ACTIVE_PLAN_REVIEW.md](ACTIVE_PLAN_REVIEW.md), one per root
cause the review's findings share. A W-number in an item names the review's finding it comes
from; nothing in the review is left without an owner.

### PBt1 Tap to reveal: a hidden control acts on the first tap

Lifetime: shipped. Rating: expert. Agent: devpro-web-app-expert.

Drafted from `ACTIVE_PLAN_REVIEW.md` W1 and the tap-to-reveal assertions in W10.

From W1: `.msg-actions` (`static/style.css:893`) is at `opacity: 0` (`:897`), revealed on
`(hover: none)` by `.message.touch-revealed` (`:904–908`), and is no `pointer-events: none`; so
the `del` and `reply` buttons of an unrevealed message stay tappable, and P8's 44×44 sizing
(`static/mobile.css:140–141`) trebled the area. The probe ran `deleteClick`, and `startReply` in
Chromium, from a tap at an invisible button's centre. The same holds wherever a control is
hidden until its item is tapped; the review names `.bubble-copy`, `.convert-job-pill`
(`static/jobs.css:1043`), `.bubble-role`, `.code-copy-btn` and `.job-msg-actions`, and the
tap-to-reveal listener's items (`static/chat.js:344–353`) add `.channel-sidebar-row` and
`.header-left`. `#channel-bar .channel-add` and `.pill-custom-chip .pill-custom-trash` already
show without a tap, and `.job-msg-actions.confirming` keeps its reveal.

**The settled rule (the owner's ruling, claude-2 msg 342).** A hidden control stays a hit target:
the tap lands on it, and the reveal listener is what stops it from acting. The reveal state has
one home, the item's `.touch-revealed`, and the listener reads it before setting it: a tap on a
control inside an item not yet revealed sets the class and stops the event, running neither the
control's handler nor the message's, where the item's hidden controls are opacity-hidden
(`.message`, `.job-msg` — the exemption's reason is in Scope below); any other tap passes
through as it does today. The implementer's earlier attempt, `pointer-events: none` on the
hidden controls with `.action-fire` stamping at render time and a document-wide class swap, is
dropped: it made the control no hit target at all, and kept the state a second place besides
the item's class.

The design's ARCHITECTURE.md "Tap to reveal" bullet states the mechanism P8 shipped and neither
the defect nor its fix: the review's fix gets its sentence, which is this item's design delta.
It touches no outcome SPEC.md states. In ARCHITECTURE.md's "Responsive layout" section, the
bullet "Tap to reveal" gains this closing sentence:

```
  A control hidden until its user reveals its item stays a hit target at all times, so a tap's
  `click` reaches it and not the item around it. The delegated listener runs on `document` in
  the capture phase. On a `click` at a button, a link or a select inside an item carrying no
  `touch-revealed` class — `.message`, `.job-msg`, `.channel-sidebar-row`, `.header-left` — it
  sets that class on the item and calls `stopPropagation()` and `preventDefault()`: the first
  tap reveals the item and no later `click` handler fires, and a tap anywhere else reveals or
  works as before. The class removal the listener already does for every other tap stays as it
  is.
```

Scope:

- `static/chat.js`: the capture-phase listener at `static/chat.js:344–353` is the one home of
  the reveal. Today it sets `.touch-revealed` on `e.target.closest('.message, .job-msg,
  .channel-sidebar-row, .header-left')` and clears it from every other element. It reads the
  state first: when the tap lands on a control in the item's hidden set — `.msg-actions button`,
  `.convert-job-pill`, `.bubble-copy` or `.code-copy-btn` in a `.message`; `.job-msg-actions
  button` in a `.job-msg` — and the item does not carry `.touch-revealed`, it adds the class to
  the item, then calls `e.stopPropagation()` and `e.preventDefault()`, and returns — the tap
  reveals and does nothing else. Any other tap, including one on a control the item shows
  without a reveal, proceeds as it does today.

  The set is the item's controls its hover rule hides, not every `button, a, select` it holds
  (claude-2 msg 352). `.msg-text`'s links and the `.decision-choice` buttons beside them are
  always visible — no rule hides them, and they are built at `static/chat.js:1301–1303` — so a
  tap on one acts on the first tap, as it did before the reveal existed. The same holds for
  `.job-msg-text`'s links (`static/jobs.js:1111`). `.suggestion-actions` is a job message's only
  such set (`static/jobs.js:1117`); no code builds a convert-to-job pill inside a job message
  today.

  The stop is on the `click` only, and a `click` is what "reaches it and not the item around
  it" claims: `pointerdown`, `pointerup` and focus have already run when the capture listener
  sees the event, and what it keeps from firing is every later `click` handler. `stopPropagation`
  at the document's capture phase ends propagation before the event descends, so no handler below
  the document runs — the target's or an ancestor's — whether the page registered it with
  `addEventListener` or in an `innerHTML` `onclick` attribute, which every handler these items
  build is (`.msg-actions` buttons at `static/chat.js:1306`, `.job-msg-actions` at
  `static/jobs.js:1099`). `.reply-btn`'s `startReply(msg.id, event)` and `.delete-btn`'s
  `deleteClick(msg.id, event)` are the two this item's check asserts on.

  The stop is scoped to the items whose hidden controls are only opacity-hidden, `.message` and
  `.job-msg`. `.channel-sidebar-row` and `.header-left` are exempt, and an exempt item keeps
  today's reveal: the tap sets `.touch-revealed` and passes on. Each is exempt because the
  control a tap would reach is no hit target before the reveal, so the first tap already lands
  on the item. `.channel-sidebar-row-actions` carries `pointer-events: none` until revealed
  (`static/style.css:1722`; lifted on hover at `:1728` and under `(hover: none)` at `:1733`),
  which is why `touch_targets` taps `.channel-sidebar-row-label`
  (`tests/browser/phone_layout.py:638–639`); a stop there would refuse that tap.
  `.header-left`'s only control hidden until a tap, `.discord-pill` (`static/index.html:25–30`),
  carries `pointer-events: none` (`static/style.css:204`; lifted on hover at `:210` and under
  `(hover: none)` at `:217`), and `static/mobile.css:29–31` hides it outright on the phone.
- `static/chat.js`: `Object.defineProperty(window, 'replyingTo', { get() { return replyingTo; } })`
  beside `static/chat.js:43`, `activeChannel`'s accessor; no script defines `window.replyingTo`
  today, and `replyingTo` is module scope at `static/chat.js:27`. The new check below reads it
  through `page.evaluate`, as `tap_reveals_hover_controls` already does
  (`tests/browser/phone_layout.py:666`): the first tap asserts it stays null, the second that it
  names the message. `hoverNoneQuery` (`static/chat.js:344`) stays a local `const` in `init()`,
  as at HEAD: no check reads it.
- `static/index.html`: a `?v=` bump for `chat.js`, by `<script src>` (today `chat.js?v=287`).
  No stylesheet changes.
- ARCHITECTURE.md: the sentence above. The implementer's uncommitted sentence there, with its
  "takes no pointer events", `pointer-events: none` and `.action-fire` clauses, is replaced by
  this one; the file has no other uncommitted change and the item does not revert it.
- `tests/browser/phone_layout.py`: a new check `a_hidden_control_takes_no_tap(run)`, appended to
  `PHONE_CHECKS` after `touch_targets` (whose member it follows at `:788`), run once per engine
  at `run.page(360)`. Its tap before a reveal is `tap_at_centre(page, control)`
  (`tests/browser/phone_layout.py:651`), which scrolls the control to the centre and sends a
  real touch at it through `touchscreen.tap`, or a mouse click where the engine reports no
  touch (`:661–665`).
  A message seeded as an open decision card holds the opposite: its `.decision-choice` carries no
  rule hiding it (`static/style.css:4067–4081`), so the first tap acts. `chat_send` with `choices`
  posts one (`mcp_bridge.py:305–315`: `msg_type` `decision`, `metadata.choices`, `resolved`
  false); no test-only endpoint is added. The tap is `tap_at_centre(page, choice)` on the card's
  `.decision-choice`: it leaves `replyingTo` null, `resolveDecision(msg.id, choice)`
  (`static/chat.js:1301–1303`) posts `/api/messages/<id>/resolve_decision`, and the server's
  `message_update` broadcast rewrites the card to `.decision-resolved`, "You chose:
  <strong>choice</strong>" (`static/chat.js:740–746`). The check polls for that element through
  `expect` rather than sleeping, and asserts its text names the choice; on a listener that
  `expect` rather than sleeping, and asserts its text names the choice; on a listener that
  swallowed the tap the card keeps its buttons and the poll times out. Seeding the card is the
  step left to build: no seed path the browser checks drive today opens one, and an in-page
  `appendMessage` call would not serve, because a message the server does not hold cannot
  resolve.
  `expect_opacity(..., False)` — effective opacity 0, the item's, never `.reply-btn`'s —
  follows: the first tap on its `.reply-btn` leaves
  `page.evaluate('() => replyingTo && String(replyingTo.id)')` null, asserted as
  `replyingTo is None`, and leaves the message's `.msg-actions` at `expect_opacity(...,
  True)`, the item revealed. `tap_elsewhere` hides it again,
  `press(message.locator('.reply-btn'))` sets `replyingTo.id` to the message's `data-id`,
  and `tap_elsewhere` returns the control to effective opacity 0. The opacity read is the
  item's, never `.reply-btn`'s: the control is no longer hidden by itself, and its
  effective opacity is 0 whichever way the message is. `press` on `#reply-preview
  .reply-cancel` (`static/chat.js:3134` calls `cancelReply()`) then leaves
  `expect(preview, ...)` at 0. The open reply grows the footer and shortens the timeline,
  so cancelling the reply is what a user does before the delete half; the scroll is not
  re-applied before that tap. `settle_timeline(page)` follows it: it polls until `#timeline`
  rests at its scroll bottom, `scrollHeight - clientHeight - scrollTop <= 1`, for up to 5 s,
  because the reused WebKit browser lays out a new batch of messages in steps, and a tap before
  that settles measures the delete button's centre against a footer that then grows and lands
  on the footer row. Then `tap_elsewhere(page)` clears `.touch-revealed`. `.delete-btn` follows
  the same cycle on its own message, its middle step `press` entering delete mode, which the
  page shows as `.delete-mode` on `#messages` (`deleteClick` at `static/chat.js:3204–3206`,
  `enterDeleteMode` adding the class at `:3208–3218`); the check asserts the first tap leaves
  `#messages` without that class. Only the tap before a reveal differs from `press`: it is a raw
  touch at the centre, sent regardless of what the hit test there returns.
  Failure to observe first: with the test edit in place and the listener unchanged, the check fails
  on its first assertion: the first tap on the unrevealed `.msg-actions` button sets
  `replyingTo.id` to the message, as HEAD a2fa164 does.
- `tests/run_browser_tests.py`: the harness gives each browser script the throwaway server's MCP
  HTTP port — the third script argument, after the URL, of the port its `--mcp-http-port`
  binds — because the `.decision-choice` half seeds its decision card with
  `chat_send(..., choices=[...])`, and that call reaches a server only through MCP. The change
  is one new optional argument in the harness's invocation; `tests/browser/voice_typing.py`
  does not read it and is unaffected.

Done-line: `just test-browser` passes, and `just test` passes.

### PBt2 Pinch zoom: `--visible-height` follows the zoom as well as the keyboard

Lifetime: shipped. Rating: expert. Agent: devpro-web-app-expert.

Drafted from `ACTIVE_PLAN_REVIEW.md` W2 and the iOS verification note in "The gap the plan
cannot close": the Playwright suite reaches no iOS `visualViewport`, so the check below stands in
for the device run, and that run is the ROADMAP.md ticket PBt7's scope names.

`syncVisibleHeight` (`static/chat.js:305–311`) writes `visualViewport.height`, which is the
visible area in CSS pixels divided by the zoom scale, so it halves at scale 2: the review's probe
saw `--visible-height` go 740 → 370 with `#app` and the footer, leaving an empty band below the
composer. A zoom is not a keyboard, and ARCHITECTURE.md "Visible viewport height" describes the
property as the area above the keyboard while SPEC.md keeps pinch zoom available. The design's
bullet keeps its account of the iOS branch and gains one sentence for the zoom.

**The settled rule (the owner's ruling, claude-2 msg 332).** The property is
`visualViewport.height × visualViewport.scale`: at scale s the visual viewport's height is the
visible area in CSS px divided by s (the probe read 740 at scale 1 and 370 at scale 2), so
multiplying back by s gives 740 at any zoom. The product is the visible height in unscaled CSS px,
invariant under a pinch zoom, and only the keyboard's resizing of the visual viewport lowers it.
Skipping updates while `scale > 1` is rejected: a user who zooms in and then opens the keyboard
would never see the property shrink and the composer would end up under the keyboard.

In ARCHITECTURE.md's "Responsive layout" section, the bullet "Visible viewport height" gains
this sentence before its `**Fails on:**` clause:

```
  In the phone layout the property is set from `visualViewport.height × visualViewport.scale`, the
  visible height in unscaled CSS px: a pinch zoom leaves it unchanged, and only the keyboard's
  resizing of the visual viewport lowers it.
```

Scope:

- `static/chat.js` `syncVisibleHeight`: the property becomes
  `window.visualViewport.height * window.visualViewport.scale + 'px'`, and the comment above the
  function (chat.js:304–305) is brought to what the code does; `?v=` bump in `static/index.html`
  (`chat.js?v=287`).
- ARCHITECTURE.md: the sentence above.
- `tests/browser/phone_layout.py`: a new check, `visible_height_is_unscaled`, added to
  `PHONE_CHECKS` after `composer_above_the_keyboard` and run in both engines. It opens a page of
  its own, because the injected viewport would disturb `composer_above_the_keyboard`'s halved-
  viewport assertions. The check makes its injection in a context of its own: `run.page()` gives
  it the device context and the `INIT_SCRIPT` the other checks share, so the check constructs
  `run.browser.new_context(**run.device)`, appends it to `run.contexts` for `Run.close`, calls
  `context.add_init_script` with a script that replaces `window.visualViewport` before
  `chat.js` runs — an object reporting `height: 370, scale: 2` and carrying `addEventListener`
  and `removeEventListener` as no-ops, since `init` (`static/chat.js:337`) subscribes to it —
  then `page.goto(run.url)` and waits `#loading-indicator.hidden` as `run.page()` does.
  `init`'s own `syncVisibleHeight()` call (`static/chat.js:338`) makes the page compute the
  property under the injected viewport, so the check needs no direct call and no listener event.
  It then reads `getComputedStyle(document.documentElement).getPropertyValue('--visible-height')`
  and asserts it is `740px`, asserting the injected
  `window.visualViewport.height * window.visualViewport.scale` it depends on first. The check
  runs at the device's own viewport, so `window.phoneLayoutQuery.matches` holds and
  `syncVisibleHeight` does not return early.

Failure to observe first: with the check in place and `static/chat.js` unchanged, the check fails
in both engines, its assertion reading `370px` against the expected `740px`.

Done-line: the new check passes in both engines, `just test-browser` passes, and `just test`
passes. The device run stays a `ROADMAP.md` ticket (PBt7), the owner having waived it (msg 317).

### PBt3 Header: the room title stays clear of the header's buttons at 360px

Lifetime: shipped. Rating: expert. Agent: devpro-web-app-expert.

Drafted from `ACTIVE_PLAN_REVIEW.md` W3 and the procuring owner's reading, claude-2 msg 321,
revised to the owner's ruling in claude-2 msg 427: the title fills the room its row leaves up to
the first header control and ellipsizes there, the how being the implementer's call; "No overlap
passes on a title collapsed to 12px, and that's as wrong as an overlap." The review's W12 item
"the composer placeholder is clipped mid-line" is not this cause — it is text clipped inside its
own field, not text drawn under a control — and is recorded as a Note under this section.

The cause is `.header-left` itself. In `static/style.css` it is a flex row — `display: flex;
align-items: center; gap: 10px` (:163–167) — whose children are the menu button, the logo
(`flex-shrink: 0`, :174) and `header h1` (:179); none of the three shrinks, and the row sets no
`min-width`, so nothing outside can compress them. `static/mobile.css:23–27` gives `.header-left`
`flex: 1; min-width: 0; gap: 8px`, which sizes the row, not its children. The row's box therefore
runs on past its allotted width into the toggles, and the title inside it is drawn over them: at
360px wide with the default title `#room-title` spans x 92–181.2 and intersects `#jobs-toggle`
and `#rules-toggle`. With the 40-glyph title the row overruns and the title is clipped, not
ellipsized: `#room-title` spans 92–131.3, intersects `#jobs-toggle`, `clientWidth` 39 =
`scrollWidth` 39 and computed `text-overflow` is `clip`. `min-width: 0; flex-shrink: 1` on
`.header-left` and `#room-title` alone is a no-op, for the same reason; `flex-basis: 0` on the
title collapses it to 0px, which the ruling rejects. ARCHITECTURE.md "Header and composer at 360
CSS pixels" truncates only `#room-subtitle`, so the design gains the rule the fix applies.

In ARCHITECTURE.md's "Responsive layout" section, the bullet "Header and composer at 360 CSS
pixels" gains this sentence:

```
  `#room-title` is truncated as `#room-subtitle` is: it shrinks to the space its row leaves and
  the rest is ellipsis.
```

(No hide rule: a title hidden by width is a control-free element, not a destroyed control, so it
is not added to the `(hover: none)` reveal list. No `px` width either: the space the first header
control leaves depends on the toggles' own widths, so a measured number would be a second home
for it. `header` is `flex-wrap: wrap` (`static/style.css:152–153`), so where `#agent-status` is
on its own row — which it is at 360, below — the toggles and the title have the first row to
themselves.)

Scope:

- `static/mobile.css`: under the existing header rules, add whatever shrink and ellipsis rules
  make the title end before the first header control and ellipsize there, covering
  `.header-left` (:22–28) and its children — the logo included, keeping its 24px. For
  example a shrinkable `.header-left` plus
  `#room-title { min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap }`,
  so the title is clipped at the row's edge rather than drawn over the toggles. The how is the
  implementer's; the outcome is fixed. No `max-width` in `px` or as a percentage, no media query
  and no hide rule: a `px` query would be a second home for a width, and `mobile.css`'s one
  breakpoint is the `media` attribute it is linked with, `(max-width: 47.99em)`
  (`static/index.html:10`).
  `ws.send(JSON.stringify({type: 'update_settings', data: {title: …}}))` from the page onto
  the page's own socket, `ws` (`static/chat.js:998` connects it with the session token as
  `?token=`; `sendMessage` at `:2909` sends over it like this). A socket opened from the page
  without that token is closed with code 4003. `app.py:1378–1379` applies the title to
  `room_settings["title"]`, `broadcast_settings` (`app.py:993`) sends it back, and
  `applySettings` (`static/chat.js:2247`) writes into `#room-title`; the settings UI sends no
  title, so this is the only path, and no test-only endpoint is added. `?v=` bump
  (`mobile.css?v=5`).
- ARCHITECTURE.md: the sentence above.
  The page-side test assertions in `tests/browser/phone_layout.py` keep their assertions
  inside `portrait_chat_fits_and_works`'s 360×780 run and add no endpoint or dev hook.
- `tests/browser/phone_layout.py`: `portrait_chat_fits_and_works`, in its 360×780 run only, checks
  the four parts below on the default title first. It then sets a 40-glyph title over the socket
  above, waits for `room-title` to read it, and checks the four parts again; then it sets
  `agentchattr` the same way, waits for it, and moves to the 767×900 run. Part 2, the floor,
  applies only to the default title: at 40 glyphs a title sharing one nowrap line with a 16px
  logo overflows, and truncating it is the design. Parts 1, 3 and 4 apply to both titles.
  Both title steps, the seeded one and the restore, and the waits for either title to show in
  `#room-title`, run under `setup(...)`, so a timeout stays a setup error and not a product
  failure.
  1. No visible `header` button intersects `#room-title`. The buttons are `header button`
     elements with no `.header-left` ancestor; visible is `phoneLayoutTest.visible`.
     Each button's `getBoundingClientRect()` is compared against the title's.
  2. The title shows at least its first two glyphs: its `clientWidth` is at least the width of a
     `document.createRange()` over the first two characters of its `textContent`
     (`selectNodeContents` on the `#room-title` text node, `setEnd(node, 2)`, then
     `getBoundingClientRect().width`; two glyphs in this font are under 20px, so it passes) —
     read through `page.locator("#room-title").evaluate(...)` from a helper in this file
     beside `rect`.
  3. Where its text overflows (`scrollWidth > clientWidth`), its computed `text-overflow` is
     `ellipsis`.
  4. Where its text overflows (`scrollWidth > clientWidth`), the title ends where the row's own
     spacing begins and not short of it: the distance from `#room-title`'s right edge to the left
     edge of the first visible `header` button outside `.header-left` is at most that spacing
     plus 1px. The spacing is read at run time from computed styles: the largest of
     `.header-left`'s computed `column-gap`, `header`'s computed `column-gap` and the `#room-title`
     margin-right the fix actually gets, plus any margin-right on the control. The values are
     never hard-coded: `header`'s `column-gap` and `.header-left`'s differ at HEAD, and a fix may
     change either; any element inserted between the title and the control (adding one is
     included as the outer bound) is measured instead.
  The existing `#agent-status` own-row assertion (`#agent-status`'s top at or below the logo's
  bottom) stays, and the 360×780 size stays part of the loop.

Failure to observe first: with the test edit in place and `static/mobile.css` unchanged, the new
assertion fails at 360×780 in both engines — in part 1 under the default title, `#room-title`
spanning x 92–181.2 across `#jobs-toggle` and `#rules-toggle`, and in part 1 under the 40-glyph
title too, `#room-title` spanning 92–510.5 across `#jobs-toggle` with `clientWidth` 419 equal to
`scrollWidth` 419 and computed `text-overflow` `clip`. Part 2 keeps the check honest against the
wrong fix the ruling names: a build that shrinks `.header-left`'s children without giving the
title the space it leaves collapses it to 12px, narrower than the two glyphs, and fails part 2
with parts 1 and 3 passing.
Parts 1, 3 and 4 fail under the 40-glyph title too, since the room set at 360px truncates the
truncated element instead of running on past it.

Part 4 separates the two wrong builds the ruling names: a title that stops short of the controls,
clamped to an intrinsic 12px, passes parts 1–3 and fails part 4, while a title ellipsized at the
controls passes all four.

Done-line: with the fix in place, `just test-browser` passes, `just test` passes, and the four
parts pass on the default title and on the 40-glyph title in both engines.

### PBt4 Dead CSS and dead lookups: the controls no script builds are removed

Lifetime: shipped. Rating: mechanical. Agent: devpro-web-app-expert.

Drafted from `ACTIVE_PLAN_REVIEW.md` W4 under the owner's ruling in claude-2 msg 321: delete the
dead CSS, with no SPEC change. The review's counter-evidence is confirmed here: `command grep
-rn 'rule-actions\|rule-status-dot' static/ app.py` finds `rule-status-dot` live and
`.rule-actions` only at `static/rules-panel.js:459`, and no script or HTML string builds either
class. W11's `.job-reply-target-row.hidden` / `.job-reply-target-clear.hidden` gap is the same
root cause — CSS out of step with the script that writes the classes — but it is a live control
missing a rule, and is therefore its own item, PBt5.

Scope:

- `static/style.css:2059–2087`: delete `.rule-actions`, `.rule-card:hover .rule-actions`,
  `.rule-actions button` and `.rule-actions button:hover`; `.rule-status-dot` rules elsewhere in
  the file stay.
- `static/jobs.css:197–210`: delete `.job-trash-btn`, `.job-card:hover .job-trash-btn` and
  `.job-trash-btn:hover`.
- `static/rules-panel.js:459` and the code that reads it through: `startDeleteRule`
  (`static/rules-panel.js:456`) guards on `!actions`, always true once the lookup is gone, and
  nothing calls it — `command grep -rn 'startDeleteRule' static/` prints its definition
  (:456) and its `window.startDeleteRule =` export (:551) and no caller; a rule is deleted
  through `deleteRule` (the `.delete-inline-btn` at :416 and the confirm at :465). Delete the
  lookup and `startDeleteRule` (:456–468), its export, and `cancelDeleteRule` (:487, exported at
  :553) with the string that calls it at :466 — the confirm block is the only reference to
  either (`command grep -rn 'startDeleteRule\|cancelDeleteRule' static/`) — keeping `deleteRule`.
- `static/index.html`: `?v=` bumps for `style.css` (267), `jobs.css` (226) and `rules-panel.js`
  (227).

Done-line: `just test-browser` passes, `just test` passes, and `command grep -rn
'rule-actions\|job-trash-btn\|startDeleteRule' static/` prints nothing.

### PBt5 The reply-target row hides its clear button on desktop

Lifetime: shipped. Rating: mechanical. Agent: devpro-web-app-expert.

Drafted from `ACTIVE_PLAN_REVIEW.md` W11, the `.job-reply-target-*` rules. The defect predates
the plan, but it is a control that cannot hide and one of its nested shapes is now in P8's
hit-area list (`static/mobile.css:147`), so the phone-layout release owns it.

`static/jobs.js:301`, `:306` and `:331` add or remove `hidden` on `#job-reply-target-row`
(`static/index.html:233`) and `:330` toggles it on `#job-reply-target-clear`
(`static/index.html:239`), and no rule hides either: `static/jobs.css:796` and `:831` set
`display: flex` and `display: inline-flex`, and no `.hidden` counterpart exists, so the clear
button shows when there is no target.

Scope:

- `static/jobs.css`: `.job-reply-target-row.hidden, .job-reply-target-clear.hidden
  { display: none; }` beside the two rules at :796 and :831; `?v=` bump in `static/index.html`
  (`jobs.css?v=226`).

Done-line: `just test-browser` passes, `just test` passes, and the report states the manual
desktop reading: with a job open and no reply target chosen, the clear button is not drawn.

### PBt6 The convert-to-job pill covers the message time on a phone

Lifetime: shipped. Rating: expert. Agent: devpro-web-app-expert.

P8 made the pill reachable by tap, so a desktop overlap that cost nothing now costs a phone user
the timestamp or the `#id` of every revealed message.

`.convert-job-pill` is absolute at `top: 6px; right: 30px` in `static/jobs.css` (the
"Convert to job" pill block, :1037), inside `.chat-bubble`, beside `.bubble-copy` at
`right: 6px`; its reveal is the one-line `@media (hover: none)` rule under
`.message.touch-revealed` in the same file (:1056). Measured with the test edit below in place
and today's CSS, the revealed pill overlaps the sender row in both engines:

- Chromium, Pixel 7 at 412px: the pill at x 258.75–344.0 overlaps `.msg-num` at x 242.1–271.0.
- WebKit, iPhone 13: the pill at x 220.7–314.0 overlaps `.msg-time` at x 182.0–228.7.

Placements already measured and rejected, which this item does not retry:

- **A `static/mobile.css` override.** `mobile.css` is linked with
  `media="(max-width: 47.99em)"`; a phone in landscape (844×390) is wider and still a touch
  device. The reveal keys on `(hover: none)`, outside `mobile.css` (ARCHITECTURE.md, "Tap to
  reveal"), and so does this placement.
- **The pill at the bubble's bottom edge at all times.** The hidden pill stays a hit target and
  sits over `.code-copy-btn`, which fails `touch_targets`.
- **Right padding on `.bubble-header`.** A bubble already at its maximum width does not widen,
  so the pill does not move.

A second cause, measured in WebKit portrait: starting a reply leaves the timeline short of the newest message. `startReply` (`static/chat.js:3098`) calls `renderReplyPreview`, which inserts `#reply-preview` and shrinks `#timeline` by 62px; no
scroll follows, so the newest message's bottom ends 45.5px below `#timeline`'s (535.5 against
490) while `autoScroll` stays true. The defect exists on today's code. The strip's 24px pushes the
distance from the bottom past `setupScroll`'s 60px `autoScroll` threshold (:3042), `#scroll-anchor`
appears over `#mention-toggles-row`, and the `.reply-btn` step's `tap_elsewhere` raises
`SetupError` on it. With no reply open, the reveal's scroll takes the distance from 24 to 0.

The outcome:

- Under `@media (hover: none)` in `static/jobs.css`, a revealed message,
  `.message.touch-revealed`, reserves a strip at its bubble's bottom, and the pill sits in that
  strip, clear of `.bubble-header` and of the bubble's content. An unrevealed message keeps
  today's layout, and the pill's base rule, which desktop uses, is unchanged.
- The strip makes the revealed message taller. When the timeline was following the newest
  message (`autoScroll`), it is scrolled to the bottom after the reveal, so the newest message's
  bottom edge stays in view and `#scroll-anchor` does not appear over `#mention-toggles-row`.
  This happens in `static/chat.js`'s capture listener, where `.touch-revealed` is added (about
  :358–369), through the existing `scrollToBottom` (:1408) — no new scroll mechanism. The
  listener adds the class on two paths, the first tap on a hidden control, which returns early,
  and a tap anywhere else on the item; it scrolls on either path, when the revealed item is a
  `.message` and `autoScroll` is true.
- Starting a reply keeps the timeline at its bottom when it was following the newest message.
  `startReply` reads `autoScroll` before `renderReplyPreview` runs and, when it was true, calls
  the existing `scrollToBottom()` immediately after the `renderReplyPreview()` call (:3105), not
  after `focus()`: the keyboard that `focus()` opens on a real phone is re-anchored by the
  existing `visualViewport` resize path (`syncVisibleHeight`, :310), which scrolls when
  `autoScroll` is true. A scroll before the render, or a test of `autoScroll` read after it,
  leaves the timeline short. `startReply` runs in every layout, so the desktop timeline
  re-anchors too.

The design's ARCHITECTURE.md "Tap to reveal" bullet lists the controls each `(hover: none)`
block reveals and says nothing of a revealed item's layout or of the timeline's scroll: the
strip and the two scrolls get their sentences. They touch no outcome SPEC.md states. In
ARCHITECTURE.md's "Responsive layout" section, the bullet "Tap to reveal" gains these closing
sentences, after "The class removal the listener already does for every other tap stays as it
is.":

```
  Under `(hover: none)`, a revealed `.message` reserves a strip at its bubble's bottom, and
  `static/jobs.css` places `.convert-job-pill` in that strip, clear of `.bubble-header` and of
  the bubble's content; an unrevealed message keeps the pill's base placement. When a reveal
  makes the newest message taller while the timeline was following it (`autoScroll`), the
  listener scrolls the timeline back to the bottom through `scrollToBottom`, on either path,
  when the revealed item is a `.message` and `autoScroll` is true. Starting a reply re-anchors
  the same way, in every layout: when `autoScroll` was true before `startReply` renders
  `#reply-preview`, which shortens `#timeline`, `startReply` calls `scrollToBottom` after the
  render.
```

Scope:

- `static/jobs.css`: the strip and the pill's placement in it, beside the existing
  `@media (hover: none)` reveal rule for the pill.
- `static/chat.js`: the capture listener and `startReply`, nothing else.
- `static/index.html`: `?v=` bumps for `jobs.css` and `chat.js` (today `jobs.css?v=228` at line
  9, `chat.js?v=290` at line 404).
- ARCHITECTURE.md: the sentences above, verbatim.
- `tests/browser/phone_layout.py` `tap_reveals_hover_controls`, three assertions, in both
  engines and both orientations the function already runs:
  - Add, after the `.reply-btn` step's `assert replying == ...` and before its `tap_elsewhere`:
    with the reply that step's `press` started, the newest message's bottom edge lies within
    `#timeline`'s rectangle. The scroll may land after the `press` returns, so wait on the
    condition, as `settle_timeline` waits on the timeline's bottom, rather than reading it once;
    a timeout raises `AssertionError` `<at>: newest message's bottom <b> is below #timeline's <t>
    after starting a reply`, with the rectangles read after the wait. It is separate from the
    `.reply-btn` step because that step trips only past the 60px threshold.
  - Apply this edit; it adds, on the `send_message(page, code_block=True)` message, a
    `reveal_cycle` of the `.convert-job-pill`, then asserts its rectangle intersects neither
    `.msg-time`'s nor `.msg-num`'s, then taps elsewhere and expects it hidden again. It goes after
    the line `expect_opacity(message.locator('.code-copy-btn'), False, f'{at}: .code-copy-btn
    after a tap elsewhere')` and before `create_job(page)`, with a blank line on each side:

    ```python
        pill = message.locator('.convert-job-pill')
        reveal_cycle(page, pill, text, f'{at}: .convert-job-pill')
        box = pill.evaluate('e => e.getBoundingClientRect().toJSON()')
        for part in ('.msg-time', '.msg-num'):
            other = message.locator(part).evaluate('e => e.getBoundingClientRect().toJSON()')
            overlap = (box['left'] < other['right'] - 0.5 and box['right'] > other['left'] + 0.5
                       and box['top'] < other['bottom'] - 0.5 and box['bottom'] > other['top'] + 0.5)
            assert not overlap, f'{at}: .convert-job-pill {box} intersects {part} {other}'
        tap_elsewhere(page)
        expect_opacity(pill, False, f'{at}: .convert-job-pill after a tap elsewhere')
    ```

    The block sits inside the function's loop, indented as the surrounding lines are.
  - Add, between the intersection assertion and the `tap_elsewhere` that follows it: after
    revealing that message, the newest in the timeline, the timeline is still at its bottom — the
    message's bottom edge lies within `#timeline`'s rectangle. The reveal's scroll may land after
    the tap returns, so wait on the condition, as `settle_timeline` waits on the timeline's
    bottom, rather than reading it once; a timeout raises `AssertionError` `<at>: revealed newest
    message's bottom <b> is below #timeline's <t>`, with the rectangles read after the wait.

Failure to observe first, in this order, each recorded in the report:

1. The intersection assertion, with today's CSS: it fails with the pill intersecting `.msg-num`
   in Chromium and `.msg-time` in WebKit. This is already observed; record it.
2. The reply assertion, added on today's code: it fails with `<at>: newest message's bottom <b>
   is below #timeline's <t> after starting a reply` — it fails at least in WebKit portrait; the
   report names each engine and orientation where it fails and where it passes. It runs before the pill's step in the
   function, so it now fails first.
3. Make the `startReply` edit. The reply assertion passes, and the intersection assertion fails
   again, as in 1.
4. Add the strip, with no scroll in the capture listener: the scroll assertion fails with
   `<at>: revealed newest message's bottom <b> is below #timeline's <t>`. The reply step no
   longer trips `#scroll-anchor`, so this message is the one seen.
5. Add the listener's scroll: every assertion passes.

Done-line: `just test-browser` passes, `just test` passes.

### PBt7 The contract: project documents and README against the code

Lifetime: shipped — the package changes `config_loader.py`, which users run. Rating: expert.
Agent: devpro:architect for the design delta, devpro:python-coder for its test review,
devpro:prompt-engineer for its usability review, then devpro:python-coder for `config_loader.py`
and `tests/test_config_overrides.py`, devpro:prompt-engineer for CONVENTIONS.md and ROADMAP.md,
and devpro:tech-writer for README.md. The package's executor applies the SPEC.md and
ARCHITECTURE.md entries verbatim from the design.

Drafted from `ACTIVE_PLAN_REVIEW.md` W5 (:109), W6 (:130), W7 (:140), W8 (:154) and W13 (:239),
and the `--host ""` item of W11 (:198). SPEC.md and ARCHITECTURE.md change through a design delta
and its reviews, not an edit by the implementer of a package; CONVENTIONS.md and README.md change
by the seats named above, to the plan text below.

The findings, each as the review states it: W5's quoted cache-busting number at ARCHITECTURE.md:10
(`href="/static/mobile.css?v=1"`), the missing grid account of "Panels as overlays" with the Top
bar consequence, and the absent "Server bind address" section; W6's missing does-not-hold line
under the title of each of SPEC.md, ARCHITECTURE.md and CONVENTIONS.md; W7's request-host
sentence (the rest of W7 is a ROADMAP.md ticket, below); W8's text each of CONVENTIONS.md and
ARCHITECTURE.md holds that the other should; W13's README.md "Running tests"
assumptions.

The ARCHITECTURE.md link entry quotes no `?v=` number: any number it quotes goes stale with the
next bump of the file. The entry names the link's `id` and `media` and describes the mechanism —
each static file `static/index.html` links carries a `?v=` query that is bumped when the file
changes — and leaves the `href` value out.

**`--host ""`.** SPEC.md "Server bind address" says "where both are given, the option wins, and an
empty value replaces nothing": an empty override value is ignored. Today `apply_cli_overrides`
writes the empty value into the environment, in its loop over `CLI_OVERRIDE_FLAGS`:

```
            if arg == flag and i + 1 < len(scan):
                os.environ[env] = scan[i + 1]
                break
            if arg.startswith(flag + "="):
                os.environ[env] = arg.split("=", 1)[1]
                break
```

So `--host ""` or `--host=` sets `AGENTCHATTR_HOST` to `''`, wiping a value the user set;
`_apply_env_overrides` then skips the empty value (`if raw is None or raw == "": continue`, ahead
of every kind branch), and the host falls back to `server.host`. That is a defect against SPEC.md.
The SPEC.md entry rewords the sentence so it states that one reading — an empty value, from the
option or the variable, is ignored — and states no new outcome. The ARCHITECTURE.md entry's new
"Server bind address" section states the mechanism for every override flag: `apply_cli_overrides`
treats a flag with an empty value as absent, for every flag in `CLI_OVERRIDE_FLAGS`, and the first
non-empty occurrence of a flag decides.

The delta amends `ACTIVE_DESIGN.md`: its existing SPEC.md "Server bind address" entry (line 79)
is rewritten, and an ARCHITECTURE delta entry and a Code delta entry for ARCHITECTURE.md "Server
bind address" are added. The existing Code delta entry at line 471 is held to SPEC.md "Server bind
address", a different section, and stays as it is. The new Code delta entry carries the code
change as written here:

**CODE:** in `apply_cli_overrides`, a flag whose value is empty — `--flag ""` or `--flag=` — is
treated as absent: it leaves `os.environ` untouched and the scan for that flag goes on, so the
first non-empty occurrence decides (`--host "" --host x` sets `x`). One rule in the one loop over
`CLI_OVERRIDE_FLAGS`, applying to every flag in it; no `--host` special case. A later duplicate
after a non-empty occurrence is still ignored. No signature changes: `git grep -nE
"apply_cli_overrides|CLI_OVERRIDE_FLAGS" -- '*.py'` answers `config_loader.py:40`, `:41`, `:51`,
`:73`, `run.py:52`, `:56`, `:57`, `wrapper.py:640`, `:645`, `:656`, `wrapper_api.py:42`, `:49`,
`:66` and `tests/test_config_overrides.py`, and none of those call sites changes.

**TEST:** four new test methods, one per argv below (an argv and the environment it starts from),
in the existing class `CliOverrideExtractionTests` (`tests/test_config_overrides.py`), beside its
`apply_cli_overrides` tests; no new file. `git grep
-n apply_cli_overrides -- tests/` answers:

```
tests/test_config_overrides.py:123:    """apply_cli_overrides() extracts CLI flags into env vars.
tests/test_config_overrides.py:143:        config_loader.apply_cli_overrides(argv)
tests/test_config_overrides.py:149:        config_loader.apply_cli_overrides(argv)
tests/test_config_overrides.py:155:        config_loader.apply_cli_overrides(argv)
tests/test_config_overrides.py:161:        config_loader.apply_cli_overrides(argv)
tests/test_config_overrides.py:175:        config_loader.apply_cli_overrides(argv)
tests/test_config_overrides.py:184:        config_loader.apply_cli_overrides(["run.py", "--host", "Bind-Test.Example"])
tests/test_config_overrides.py:198:        config_loader.apply_cli_overrides(argv)
tests/test_config_overrides.py:210:        config_loader.apply_cli_overrides(argv)
```

The cases, each argv run through `apply_cli_overrides`:

- `AGENTCHATTR_HOST` set to `10.0.0.5`: `['run.py', '--host', '']` leaves it `10.0.0.5`, and
  `['run.py', '--host=']` leaves it `10.0.0.5`. Shows SPEC.md "Server bind address", "An empty
  value, passed to the option or set in the variable, is ignored as if it were not given".
- `AGENTCHATTR_HOST` unset: `['run.py', '--host', '', '--host', '10.0.0.7', '--host', '10.0.0.8']`
  sets it to `10.0.0.7`. Shows the ARCHITECTURE.md statement that the first non-empty occurrence
  decides, and that later occurrences are ignored.
- `AGENTCHATTR_PORT` set to `9000`: `['run.py', '--port', '']` leaves it `9000`. Shows the
  ARCHITECTURE.md statement that `apply_cli_overrides` ignores an empty value for every flag.

Tier: unit — `apply_cli_overrides` is the interface `run.py`, `wrapper.py` and `wrapper_api.py`
share. Oracle: the SPEC.md sentence and ARCHITECTURE.md statements each case names; the expected
value is the environment as the case set it before the call, or the non-empty value the argv
passes. Setup: the class's own `setUp` and `tearDown`, which save, clear and restore every
`ENV_VARS` name, `AGENTCHATTR_HOST` and `AGENTCHATTR_PORT` among them; the real `os.environ`,
nothing faked. Wrong implementations it fails on: today's code, which writes the empty value; a
fix that skips the empty value but still stops at the flag's first occurrence (the `10.0.0.7` case
reads unset); a fix that lets the last non-empty occurrence win (the case reads `10.0.0.8`); and
a `--host`-only special case (the `--port` case reads `''`). Failure first: with
the cases written and `config_loader.py` not yet changed, `just test` fails all four. Judged from
the loop as written, which writes the first occurrence's value and then `break`s: the two `--host`
empty-value cases read `AGENTCHATTR_HOST` as `''`; the `10.0.0.7` case reads `''` too, the scan
stopping at the empty first occurrence; the `--port` case reads `AGENTCHATTR_PORT` as `''`. That
failure is observed before the `config_loader.py` edit. No
existing test changes or becomes obsolete: `test_missing_flags_do_not_touch_env` and
`test_host_option_reaches_config_and_wins` pass unchanged.

SPEC.md's "Server bind address" is otherwise settled by the code. The plan changed no host check,
so the entry documents what `_host_allowed` (`app.py:212–231`) and the allow-list
(`app.py:257–258`) already do — the set that opens the UI is `localhost`, any IP address literal,
the resulting host, and every name in `server.allowed_hosts`; any other name gets a 403. SPEC.md's
closing sentence, "The web UI accepts requests addressed to the resulting host.", is rewritten to
state that set and that refusal.

Scope of the design delta: one entry each for SPEC.md and ARCHITECTURE.md, each carrying the
finding numbers it settles, plus the `## Code delta` entry above. The SPEC.md and ARCHITECTURE.md
entries reword outcomes already stated; no new outcome is introduced.

CONVENTIONS.md, edited by devpro:prompt-engineer: add the does-not-hold line under its title (W6);
add the sentence the browser tests need, "Browser tests read the checkout's `config.toml` and
`config.local.toml`; only data and uploads are isolated"; and drop its restatement of requirements,
citing the README instead (W8).

README.md, recommended wording that devpro:tech-writer applies or rejects with its own (W13):
`just` listed as a requirement, the POSIX-only justfile recipes named, the `.venv` that the start
scripts create named, `--host` and `--allow-network` described together, and the `pip install`
contradiction removed.

Out of scope: Windows support in the justfile. The justfile's recipes stay POSIX-only in this
plan, and README.md documents no Windows workaround.

Scope of the ROADMAP.md notes: the other override flags (`--data-dir`, `--port`,
`--mcp-http-port`, `--mcp-sse-port` and `--upload-dir` in `config_loader.py`'s
`CLI_OVERRIDE_FLAGS`), whose empty-value behaviour the code change covers but no SPEC.md sentence
states, get a ROADMAP.md note; and a ticket "verify the iOS visualViewport branch on a device",
since the iOS path is waived (`ACTIVE_PLAN_REVIEW.md`, "The gap the plan cannot close") and
`syncVisibleHeight`'s branch has no device evidence; and a ticket "settle SPEC.md 'Web UI on a
phone' vocabulary ('panels' used for both the side panels and all overlays; one name for the
channel drawer; define the header; move rationale and forward references out of SPEC)".

One commit, in this order: the design delta; its devpro:python-coder test review; the
devpro:architect revision; its devpro:prompt-engineer usability review; the devpro:architect
revision; SPEC.md and ARCHITECTURE.md applied from the design; the `config_loader.py` change and
its tests; CONVENTIONS.md; README.md; ROADMAP.md; then `just test` and `just test-browser` re-run.
`?v=` bumps are not part of it.

Done-line: `just devpro-check-design` and `just devpro-check-design-deltas-applied` pass, `just
devpro-check-roadmap` passes, CONVENTIONS.md carries the stated sentence, the failure above was
observed before the `config_loader.py` edit, `just test` and `just test-browser` pass, and the
report states the tech-writer's README.md disposition and names the commit.

### PBt8 The browser-test runner: a hung script or a dead server fails loudly

Lifetime: persistent. Rating: mechanical. Agent: devpro-python-coder.

Drafted from `ACTIVE_PLAN_REVIEW.md` W9. `tests/run_browser_tests.py:75` runs each script with
no timeout and the terminal's stdin attached, so a hung script blocks `just test-browser` and
the checkpoint gate with nothing printed; `:72–79` prints the server log only when startup
fails, so a server that dies mid-run deletes its log unread.

Scope:

- `tests/run_browser_tests.py`: `SCRIPT_TIMEOUT = 600` as a module constant; the script run as
  `subprocess.run([...], cwd=ROOT, stdin=subprocess.DEVNULL,
  timeout=SCRIPT_TIMEOUT)`, which catches `subprocess.TimeoutExpired`, prints `<script name>
  timed out after <n>s`, and appends it to `failed` as the zero-status path does; after the loop,
  and inside the `try`, when any script failed or `server.poll() is not None`, print `server
  exited during the run with status <n>` (when it did) and the log's text under `--- server
  output ---`, as the startup path already does.

Done-line: `just test-browser` passes, `just test` passes, and the report states the
forced-timeout run: with `SCRIPT_TIMEOUT` set to 1 for one run only, the output is the timeout
line and the server log, and no server process is left (`pgrep -f run.py` finds none it
started).

### PBt9 `phone_layout.py` covers the layout the design names, and its lookups are exact

Lifetime: persistent. Rating: expert. Agent: devpro-python-coder.

Drafted from `ACTIVE_PLAN_REVIEW.md` W10 — W3 (the channel setting), W4 (the help guide never
opened over another overlay), N6 (`unique()`'s numeric suffix) and N7 (the viewport-meta ban) —
with `voice_typing.py:93`'s exact-string class check.

The review's fixes, with what the code needs beyond them:

- `panels_are_one_at_a_time_overlays` (`tests/browser/phone_layout.py:498`):
  `set_channel_setting(page, 'sidebar')` after `page = run.page(360)` and before `history` and
  `timeline_top` are read, so the setup's two settings-bar taps are outside both baselines.
  `FULL_WIDTH_PANELS` is at `:429–435`.
- The open-one-after-another chain's order is
  `CONTAINED_OVERLAYS[0][:2], CONTAINED_OVERLAYS[2][:2], CONTAINED_OVERLAYS[1][:2]` — the
  schedule popover, then the help guide, then the session launcher. At each step the chain
  asserts, in this order: the previous overlay not open, then the opener pressed, then the overlay
  open. The step opening the help guide therefore begins with
  `assert_overlay_closed(page, '#schedule-btn',
  '#schedule-popover')`, after the schedule step left it open; the help guide opens while no
  other overlay is open, which is W4's claim. The open-panel predicate is per overlay, since
  `assert_overlay_closed` on its own only covers `#*` panels: for a contained overlay the "previous
  panel open" check is `expect(page.locator(panel).first).to_be_visible()`, its "previous panel
  closed" check `assert_overlay_closed(page, opener, panel)`. The pair builds the wrong way round
  (schedule popover, then help, then the closed-help-panel check on the schedule popover left open)
  fails at the help step: `#schedule-popover` is still visible, since on a phone layout the help
  tap opens the help guide without closing it. With the order put right but the predicate left as
  the panels' one, nothing asserts the schedule popover at all and the build passes. If the help
  modal covers the launcher's opener, close the guide with `close_help(page)` before pressing the
  launcher, or, if neither works, record the omission in the design's TEST text as the review
  allows.
- `unique(kind)` (:111–112): `f'{kind} {RUN} {next(COUNTER)}.'`; then
  `command grep -n 'has_text=' tests/browser/phone_layout.py`, and for every `filter(has_text=…)`
  given a `unique()` value confirm the terminator reaches it.
- `composer_above_the_keyboard`'s viewport-meta assertion (:396–400): parse the content's tokens
  into a dict and assert `props.get('user-scalable', 'yes') not in ('no', '0')` and
  `float(props.get('maximum-scale', '10')) > 1`, so `maximum-scale=0.8` and `maximum-scale=1.00`
  fail; a malformed token raises `SetupError` naming the content.
- `tests/browser/voice_typing.py:93`: `not_to_have_class('send-group inactive')` becomes
  `not_to_have_class(re.compile(r'(?:^|\s)inactive(?:\s|$)$'))` on `.send-group`, with `import re`
  present at the top of the file.

PBt1 adds its own check to the same file; this item and PBt1 change different functions, and
this item runs after PBt1 lands so its edits are made against PBt1's list and imports.

Done-line: `just test-browser` passes, and the report names three builds it made and saw fail: a
build where opening the help guide leaves the schedule popover open, a build where opening the help
guide leaves the jobs panel open, and a build whose viewport meta carries `maximum-scale=0.8`.

### PBt11 Accepted phone-layout defects, recorded

Lifetime: persistent. Rating: mechanical. Agent: none.

Drafted from `ACTIVE_PLAN_REVIEW.md` W12, these are Notes, not items: no design change is
wanted and no behaviour changes. Coverage: W3 by PBt3, W4 PBt4, W5–W8, W13 and W11's
`--host ""` item PBt7, W1 PBt1, W2 PBt2, W9 PBt8, W10 PBt9, W12 here.

- **Clear Chat keeps its own row above the composer at 360px** (benn msg 309, accepted in
  claude-2 msg 316): the row exists on desktop and SPEC.md "Header and composer" does not move
  it. It is not a departure; it costs vertical space. No SPEC change is in scope.
- **In Top bar mode the pins panel and settings bar open below `#channel-bar` and
  `#session-bar`** (msg 297, accepted). Desired behaviour, recorded so it is known.
- **The composer placeholder is clipped mid-line** at 360×480 (benn msg 309): text clipped inside
  its own field, not drawn under a control; no outcome in SPEC.md is breached.
- **Row actions in the channel drawer take two steps** on a row that is not current: reachable,
  so SPEC.md is met.
- **`.msg-text pre { min-height: 56px }`** grows a one-line code block to 56px on phones.
- **The `:where(button, a)::after` hit area** makes every positioned button a stacking context
  at z 0; `mobile.css:133–163` works around it per control, and the workaround list grows.
- **`mobile.css`'s `#app` grid** applies at every height in the phone layout, unmeasured outside
  the checks' viewports.
- **A delisted channel's row may sit in the collapsed Archive group**, so a check that expects
  the current row first would fail on a healthy build; no check archives a channel (msg 218).
- **The two engines share one server**, so WebKit inherits channels Chromium created (msg 218).
  Benign today; a check that counts items will be order-dependent.
- **A rule's or job card's hover-only actions**, should either control ever be built: the
  phone layout's tap-to-reveal pattern (PBt1) is the route, not a new mechanism.

### PBt12 A mention toggle's hover state shares the active state's border and text colour

Lifetime: shipped. Rating: mechanical. Agent: devpro-web-app-expert.

Today a resting `.mention-toggle` (`static/style.css:3236`) is filled `var(--bg-subtle)` with a
`var(--border)` border and `var(--text-dim)` text, and `.mention-toggle:hover`
(`static/style.css:3256`) changes only its border and text colour, to the agent colour — the pair
`.mention-toggle.active` (`static/style.css:3261`) also sets — while the background stays the
resting one, so under the pointer an inactive toggle shows the active state's border and text
colour, and clicking an active toggle off changes only its background.
`.mention-toggle.in-channel` (`static/style.css:3250`) already carries the intended stronger state
— a `color-mix(in srgb, var(--text) 14%, transparent)` background, a `var(--border-strong)` border
and `var(--text)` text. `grep -n "^\.mention-toggle" static/style.css` answers `3236:`, `3250:`
`.in-channel`, `3256:` `:hover`, `3261:` `.active`.

Scope:

- **CODE:** `static/style.css`: `.mention-toggle:hover` (`:3256`) takes the same three
  declarations as `.mention-toggle.in-channel` (`:3250`), replacing its agent-colour border and
  text. The rest of the rule is unchanged. `.mention-toggle.active` (`:3261`) is untouched, so an
  active toggle under the pointer still shows its own agent-colour treatment;
  `.mention-toggle.dragging` and the `.drop-left`/`.drop-right` box shadows (`:4617–4619`) are
  untouched.
- **CODE:** `static/index.html`: a `?v=` bump for `style.css` (today `style.css?v=268` at line 7).
- **TEST:** one new function, `mention_toggle_hover_differs_from_active`, in
  `tests/browser/phone_layout.py`. It runs in a desktop run (`DESKTOP`, `phone_layout.py:36`):
  `main()` runs it with `run_check(..., Run(browser, args.url, engine, None, DESKTOP))` beside
  `desktop_unchanged`, inside the same `if engine == 'chromium':` block, and it is not added to
  `PHONE_CHECKS`. Coverage: Chromium only, as `desktop_unchanged` is; WebKit does not run it.

  Setup: the browser-test server registers no agent, and `buildMentionToggles`
  (`static/chat.js:3488`) builds toggles only from registered instances, so the check registers
  one through the endpoint wrappers use and removes it after.

  - Register, after `run.page()` returns: `POST <run.url>/api/register` with the JSON body
    `{"base": "claude", "label": null}` and `Content-Type: application/json`, sent with the page's
    Playwright request context (`page.request.post`) — the body and header `_register_instance`
    sends (`wrapper.py:449–458`). No token is needed: the middleware admits `/api/register` and
    `/api/deregister/` from loopback without the session token (`app.py:290–297`), and the test
    server listens on `127.0.0.1` (`tests/run_browser_tests.py:61`). `claude` is a base the
    checkout's `config.toml` defines (`[agents.claude]`, `config.toml:13`); browser tests read that
    config, per CONVENTIONS.md. A non-200 response raises `SetupError` with the status and body.
    The response (`register_agent`, `app.py:2287–2327`) carries the instance's `name` and `token`
    (`registry.py:742–743`); fresh registrations are `active`, not `pending`
    (`registry.py:230`), so `buildMentionToggles` does not skip them.
  - Deregister, in a `finally` around everything after registration: `POST
    <run.url>/api/deregister/<name>` with an empty body and `Authorization: Bearer <token>`, as the
    wrapper sends it (`wrapper.py:980–986`). The token is required: `claude` is an agent family,
    and an unauthenticated deregister of one gets 403 (`app.py:2339–2340`). A non-200 deregister
    raises `SetupError` with the status and body only when no exception is already propagating; a
    409 means the check overran the crash-timeout window. Without it the
    instance would leak into the WebKit phone checks, which run after the Chromium `DESKTOP` run on
    the same server.
  - Window: registration touches the instance's presence once (`app.py:2304`), and the server's
    crash timeout deregisters an instance 15 seconds after its last heartbeat (`_CRASH_TIMEOUT =
    15`, `app.py:469`). The check sends no heartbeat, so it registers only after the page is open
    and finishes inside that window.
  - Wait for the toggle: `expect(page.locator('.mention-toggle[data-agent="<name>"]'))
    .to_be_visible()`, `<name>` being the registered `name`.

  Setup guard: the registered agent's toggle exists and is not active, else `SetupError`: `no
  inactive .mention-toggle on the page`.

  It hovers that toggle with Playwright `hover()`, then reads the toggle's computed `borderColor`
  and `color`. Keeping the pointer on it, it adds `active` to the same toggle with
  `page.evaluate` — the class `static/chat.js` sets at `:3502` and `:3510` and toggles at
  `:3482`; no layout change — and reads the same two properties again. `.mention-toggle` carries
  `transition: all 0.2s`, so each reading waits until the toggle's `getAnimations()` is empty
  before it reads. The values compared are `getComputedStyle`'s, never the CSS text.

  Before comparing, the toggle's resolved agent colour differs from the resolved
  `--border-strong` and from `--text`, so a pass cannot come from colours that happen to
  coincide; else it raises `SetupError` with `agent colour equals --border-strong` (or `--text`)
  for <toggle>. The agent colour resolved is the active reading's `borderColor`; `--border-strong`
  and `--text` are resolved as the computed `color` of a probe `<span>` appended to
  `document.body` and removed after it is read, styled `color: var(--border-strong)` and `color:
  var(--text)`.

  The assertions: the hovered inactive reading's `borderColor` differs from the active reading's,
  failing with `hovered inactive toggle's borderColor equals the active toggle's`; and its `color`
  differs from the active reading's, failing with `hovered inactive toggle's color equals the
  active toggle's`.

  Failure first: today both readings are `var(--agent-color, var(--accent))` — the
  `.mention-toggle:hover` rule and the `.mention-toggle.active` rule set the same pair — so the
  check fails with `hovered inactive toggle's borderColor equals the active toggle's`. After hover
  takes the `.in-channel` treatment, the hovered inactive toggle reads `var(--border-strong)` and
  `var(--text)` while the active one keeps the agent colour, so it passes.

  The computed `background-color` already differs today, between the resting fill, the active
  20% tint and the `.in-channel` 14% tint; the check does not assert on it, because its passing
  proves nothing about the fix.

Done-line: `just test`, `just test-browser` and `just devpro-check-plan` pass, and the report
quotes that failure, observed before the style.css edit.

### PBt13 Header: the room subtitle takes the second row at phone width

Lifetime: shipped. Rating: expert. Agent: devpro-web-app-expert.

This package implements two design entries. The first is the last pair of
[ARCHITECTURE.md, section "Responsive layout"](ACTIVE_DESIGN.md#architecturemd-section-responsive-layout-1),
which rewrites the title and subtitle sentences of the bullet "Header and composer at 360 CSS
pixels". The second is the Code delta entry
[ARCHITECTURE.md, section "Responsive layout"](ACTIVE_DESIGN.md#architecturemd-section-responsive-layout-3),
whose **CODE:** and **TEST:** parts this package carries out as written. The entries say what
changes, and this package says only where and in what order.

Order: PBt9, in progress, also edits `tests/browser/phone_layout.py`; this package starts after
PBt9 lands and re-runs the searches below.

Scope:

- `static/mobile.css`: the header rules the Code delta entry's **CODE:** part names. At HEAD
  9b1511d, `git show HEAD:static/mobile.css | grep -n -E 'header-left > \*|flex-shrink: 0|flex-basis'`
  answers:

  ```
  36:.header-left > * {
  37:    flex-shrink: 0;
  61:    flex-basis: 100%;
  ```

  Line 61 is inside the `#agent-status` rule.
- `static/index.html`: a `?v=` bump on the `mobile.css` link. At HEAD 9b1511d, `git show
  HEAD:static/index.html | grep -n 'mobile.css?v'` answers `11:          href="/static/mobile.css?v=6">`.
  Bump whatever number the file holds when this package starts by one.
- ARCHITECTURE.md: apply the ARCHITECTURE delta pair verbatim. Its **As it stands:** block is
  the first three lines of the bullet "Header and composer at 360 CSS pixels". Change nothing else
  in the file.
- `tests/browser/phone_layout.py`: the 360×780 block of `portrait_chat_fits_and_works` and the four
  helpers the **TEST:** part names. Also the registration context manager it names, which
  `mention_toggle_hover_differs_from_active` now uses for its registration in place of its inline
  calls; that function's assertions do not change. No other function changes. At HEAD 9b1511d,
  `git grep -n -E
  'title_metrics|title_header_controls|expect_title_stays_clear|set_room_title' HEAD -- tests/`
  answers:

  ```
  HEAD:tests/browser/phone_layout.py:208:def title_metrics(page):
  HEAD:tests/browser/phone_layout.py:227:def title_header_controls(page):
  HEAD:tests/browser/phone_layout.py:250:def expect_title_stays_clear(page, what, floor=True):
  HEAD:tests/browser/phone_layout.py:253:    metrics, row = title_metrics(page), title_header_controls(page)
  HEAD:tests/browser/phone_layout.py:277:def set_room_title(page, title):
  HEAD:tests/browser/phone_layout.py:474:            expect_title_stays_clear(page, f'{at}: the default title')
  HEAD:tests/browser/phone_layout.py:475:            set_room_title(page, 'The room title written to fill forty glyphs')
  HEAD:tests/browser/phone_layout.py:476:            expect_title_stays_clear(page, f'{at}: the 40-glyph title', floor=False)
  HEAD:tests/browser/phone_layout.py:477:            set_room_title(page, 'agentchattr')
  ```


Observe the entry's **Failure first** before any `mobile.css` edit; the report records each
engine's message with its numbers, and the entry's **Owed in the coder's report**.

Done-line, run once at the package's end: `just test-browser` passes, `just test` passes, and
`just devpro-check-design-deltas-applied` reports every pair landed.

### PB Post-plan burndown drafting

Drafted from `ACTIVE_PLAN_REVIEW.md` once the post-plan review lands.
