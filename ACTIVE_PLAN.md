# Plan: chosen agent names, opt-in restart, tagged mention line

Release: none — the work lands on the `local-dev` branch.

This plan implements the active design, `ACTIVE_DESIGN.md`. A wrapper launched with `--name`
runs its agent under exactly that name or not at all. A wrapper exits with its agent CLI unless
launched with `--restart`. A mention reaches an agent as one line tagged `[agentchattr]`. Facts
below were read at HEAD a616032.

## Kickoff decisions

- **Order:** P1, P2, P3, P4, P5, P6, P7, then the burndown section's ticket. Every package runs
  in the one shared working tree, and P1 to P4 all run the same Python suite through `just test`.
  So the packages run serially: one package lands before the next is dispatched.
- **Why this order:**
  - P1 comes before P3 because P3 deletes `RuntimeRegistry.set_label` and `rename`'s `label`
    parameter. P1 removes every `app.py` caller of both.
  - P3 comes before P4 because P3 adds the `RoomTestCase` POST-route helper in
    `tests/test_unclear_tags.py`, and P4's test 18 uses it.
  - P2 comes before P3 because the SPEC.md section "Agent identity", which P3 applies, states
    restarts under `--restart`, and P2 implements those.
- **Doc deltas move with their code.** Each SPEC.md or ARCHITECTURE.md entry is applied by the
  package whose code makes it true. ARCHITECTURE.md sections that P1 and P3 apply name SPEC.md
  "Agent identity" in plain text. P3 applies that section, so between P1's commit and P3's that
  name points at no section. The plan accepts this; P3 resolves it.
- **No package edits a status table.** No package creates or edits `ACTIVE_PLAN_STATUS.md`.
  The dispatching session writes every row.
- **Line numbers** are as at a616032. An earlier package's edits shift them. A re-run search
  agrees with the answer stated here when it names the same files and symbols with the same
  number of hits.
- **Closing commit:** each package closes in one commit carrying its work and a body, with the
  attribution paragraph the devpro development skill's *Commits and pull requests* states. The
  dispatching session makes that commit after accepting the package. No package agent commits or
  runs the checkpoint gate; a package agent runs only its failure-first run and its done-line.
- **Checkpoint gate** (CONVENTIONS.md: `checkpoint gate: test, test-browser, devpro-check-plan`):
  `just test`, `just test-browser`, `just devpro-check-plan`. The dispatching session runs it
  before a checkpoint commit, never between edits.
- **Doc entries are applied verbatim with the editor.** Every SPEC.md and ARCHITECTURE.md entry
  in the design is a new section whose whole text is the entry's one fenced block. The package
  that applies an entry appends that block's text, unchanged, to the end of its document, with
  one blank line before the new `##` heading. Sections are appended in package order, and
  within a package in the order the package lists them. That order differs from the design's
  "appended after" sentences; each section is self-contained, and no package reorders sections.
  `grep -n '^## ' <DOC>` then lists the package's new sections last, in the order it appended
  them. The package's report quotes the heading of each section it appended. No runner target
  checks that a whole-section entry landed: `just devpro-check-design-deltas-applied` checks
  as-it-stands/becomes pairs only, and these entries hold none. The dispatching session reads
  the appended text against the design at acceptance.
- **Windows:** `tests/test_identity_contract.py`'s `WrapperWindowsCompatibilityTests` is
  `@unittest.skipUnless(sys.platform == "win32", ...)` (:393). On this macOS host it is skipped,
  so its result is unverified here. A package that changes it reports it as unverified, not
  passed, and its skip is not a breakage.

## Verification discipline (every package brief carries it)

Each package's failure-first run is required, whatever the rest of this section says. Beyond
the failure-first run and the done-line each package names, verify by reading the file; run no
other test. No runner recipe takes a test selection: `just test` runs the whole suite. So each
package runs its battery twice: first the failure-first run, then the done-line, once, at the
package's end. Measured costs:

- `just test`: about 21 seconds (`277 passed, 1 skipped, 3 warnings in 20.63s` in
  `.devpro-temp/close-gate-test.log`), plus interpreter startup. P3 adds about 30 seconds to it.
- `just test-browser`: several minutes.

A failing done-line check that the package adds or changes is fixed within the package's scope,
and the done-line reruns. A test failing on behavior the package does not state it changes is
reported as a finding, never edited to pass.

## P1 Renaming from the page refuses instead of relabelling

Lifetime: shipped. Rating: expert. Agent: devpro-python-coder, with the `static/chat.js`
listener in scope. Dependency: none.

Design entries implemented:

- [ARCHITECTURE.md, section "Renaming from the page"](ACTIVE_DESIGN.md#architecturemd-section-renaming-from-the-page),
  applied verbatim.
- [Code delta: ARCHITECTURE.md, section "Renaming from the page"](ACTIVE_DESIGN.md#architecturemd-section-renaming-from-the-page-1),
  whose **TEST:** part is the test entry: tests 11, 12 and 13.

Scope:

- `app.py`:
  - one new function that both events call, carrying out the code entry;
  - the `rename_agent` branch (:1419) and the `name_pending` branch (:1451) of
    `websocket_endpoint`, which become calls to it;
  - deletion of the `/api/label/{name}` route `rename_agent_label` (:2364-2398).

  `registry.rename` is called with two arguments, old name and derived name. Its `label`
  parameter still exists, and P3 deletes it.
- `static/chat.js`: the `Hub.on('rename_error', ...)` listener. Also bump `chat.js?v=292` to
  `?v=293` in `static/index.html` (:404), or by one from whatever it holds when the package
  starts, as the page's other asset bumps do.
- `ARCHITECTURE.md`: append the section above.
- `tests/test_chosen_name.py`: new file, holding the WebSocket test class (tests 11, 12).
- `tests/browser/pill_rename.py`: new script (test 13).

Facts:

- `command grep -n 'set_label\|registry.rename(' app.py` answers:
  `1430`, `1432`, `1435`, `1466`, `1469`, `1472` (the two WebSocket branches) and `2382`, `2386`,
  `2389` (`rename_agent_label`). After P1, `set_label` has no caller in `app.py`.
- `git grep -n "api/label"` answers `app.py:2364` and the design only. No client calls the route.
- The page never sends an empty `label`. `git grep -n -B3 "name_pending" -- static` shows
  `if (!label) return;` at `static/chat.js:1783` and `:1902`, ahead of each send. The new function
  follows the section and treats an empty derived name as a refusal. Today's confirm-on-empty
  branch (`app.py:1455-1457`) has no page caller.
- `static/rules-panel.js:538` holds `Hub.on('rule_error', event => showToast(event.error, 'error'));`,
  which is the form the listener follows. `showToast` is defined at `static/chat.js:2455` and sets
  the class `toast toast--<type>`.
- The `rule_activate` probe the tests send gets `rule_error` from `app.py:1329-1334`.

Existing tests pinning the behavior: none, as the test entry states.

Failure first:

1. Write tests 11 and 12 and the script for test 13, with no `app.py` or `static/` change.
2. Run `just test`. Expected:
   - test 11 fails: no `rename_error` frame arrives before `rule_error`;
   - test 12 fails: the label reads `Claude Music`, not `claude-music`.
3. Run `just test-browser`. Expected: `pill_rename.py` fails waiting for a `.toast--error`.
4. Then make the `app.py` and `static/` edits.

Done-line, run once at the package's end:

- `just test` passes;
- `just test-browser` passes;
- `just devpro check-links ARCHITECTURE.md` reports no broken link.

## P2 Wrapper exits with its CLI unless `--restart`

Lifetime: shipped. Rating: mechanical. Agent: devpro-python-coder. Dependency: P1 landed (run
order only; P2 uses nothing P1 adds).

Design entries implemented:

- [SPEC.md, section "Agent wrapper lifetime"](ACTIVE_DESIGN.md#specmd-section-agent-wrapper-lifetime),
  applied verbatim.
- [ARCHITECTURE.md, section "Wrapper lifetime"](ACTIVE_DESIGN.md#architecturemd-section-wrapper-lifetime),
  applied verbatim.
- [Code delta: ARCHITECTURE.md, section "Wrapper lifetime"](ACTIVE_DESIGN.md#architecturemd-section-wrapper-lifetime-1),
  whose **TEST:** part is the test entry: test 10 and its two existing-test changes.

Scope:

- `wrapper.py`: in `main`, the `--no-restart` argument (:652) becomes `--restart`; in
  `run_kwargs` (:963), `no_restart=args.no_restart` becomes `restart=args.restart`.
- `wrapper_unix.py`: in `run_agent`, the `no_restart` parameter (:200) and its check (:275).
- `wrapper_windows.py`: in `run_agent`, the `no_restart` parameter (:410) and its check (:431).
- `tests/test_identity_contract.py`:
  - `WrapperUnixLifecycleTests`: test 10 added, and
    `test_detach_keeps_wrapper_alive_until_tmux_session_ends` changed as the entry directs;
  - `WrapperWindowsCompatibilityTests.test_run_agent_accepts_session_name_kwarg`: changed as the
    entry directs.
- `SPEC.md` and `ARCHITECTURE.md`: append the sections above.

Facts and reference search:

- `git grep -n -e 'no-restart' -e 'no_restart' -e 'args\.no_restart'` answers
  `wrapper.py:652`, `wrapper.py:963`, `wrapper_unix.py:200`, `wrapper_unix.py:275`,
  `wrapper_windows.py:410`, `wrapper_windows.py:431`, `tests/test_identity_contract.py:381` and
  `:409`, besides the design. Every one is in scope.
- `git grep -n 'run_agent(' -- '*.py'` answers `wrapper.py:977` (`run_agent(**run_kwargs)`),
  `wrapper_unix.py:193`, `wrapper_windows.py:410` and `tests/test_identity_contract.py:374` and
  `:402`.
- No file under `macos-linux/` or `windows/` passes `--no-restart`. The `git grep` above finds
  none. The launchers therefore stop when the agent exits once P2 lands. That outcome is
  intended.
- `wrapper_unix.py:270-278` checks the detach first, then the exit:

  ```
                  while _session_exists(session_name):
                      time.sleep(1)
                  break

              # Session gone — agent exited
              if no_restart:
                  break
  ```

  The new check stays at :275, after the detach branch.

Existing tests pinning the behavior: `test_detach_keeps_wrapper_alive_until_tmux_session_ends`
and the Windows `test_run_agent_accepts_session_name_kwarg`. Each changes as the test entry
directs.

Failure first:

1. Rename the parameter `no_restart` to `restart` in both `run_agent`s and in `run_kwargs`,
   keeping each check's logic as it reads today, so `if no_restart: break` becomes
   `if restart: break`. Rename the flag to `--restart` too. This is the inverted default that
   test 10 fails on.
2. Write test 10 and the two test changes.
3. Run `just test`. Expected: test 10 fails in both rows.
   - The `restart=False` row records a sleep of 3.
   - The `restart=True` row records one `tmux new-session`, not two.
4. Then make each check `if not restart: break`.

Done-line, run once at the package's end:

- `just test` passes;
- `just devpro check-links SPEC.md ARCHITECTURE.md` reports no broken link.

## P3 Chosen agent names: `--name` end to end

Lifetime: shipped. Rating: expert. Agent: devpro-python-coder. Dependency: P1 and P2 landed.

This package lands the registry, server and wrapper halves of chosen names together. Taking
`label` out of `/api/register` leaves the wrappers' `--label` inert, and `--name` is its
replacement. One commit removes the old mechanism only after the same commit's done-line shows
the new one doing the job (test 7).

Design entries implemented:

- [SPEC.md, section "Agent identity"](ACTIVE_DESIGN.md#specmd-section-agent-identity),
  applied verbatim.
- [ARCHITECTURE.md, section "Agent names"](ACTIVE_DESIGN.md#architecturemd-section-agent-names),
  applied verbatim.
- [ARCHITECTURE.md, section "Wrapper registration"](ACTIVE_DESIGN.md#architecturemd-section-wrapper-registration),
  applied verbatim.
- [Code delta: ARCHITECTURE.md, section "Agent names"](ACTIVE_DESIGN.md#architecturemd-section-agent-names-1):
  tests 1 to 6, the `RoomTestCase` helper, and its existing-test changes.
- [Code delta: ARCHITECTURE.md, section "Wrapper registration"](ACTIVE_DESIGN.md#architecturemd-section-wrapper-registration-1):
  tests 7 to 9.

Scope:

- `registry.py`:
  - `Instance` and `_inst_dict`, `_inst_full`, `_inst_from_dict`;
  - `register`, `deregister`, `claim`, `rename` and `get_agent_config`;
  - the new label function and the new target-name check method;
  - deletion of `set_label` and `get_family_instance`.
- `app.py`: `register_agent` (:2288) and `heartbeat` (:2401).
- `wrapper.py`:
  - `main`'s `--label` (:653), its launch registration (:676), and its heartbeat thread's 409
    branch (:839-841);
  - `_register_instance` (:449);
  - new: `RegistrationRefused` and the shared 409 function.
- `wrapper_api.py`: `main`'s `--label` (:65), launch registration (:106), and its heartbeat
  thread's 409 branch (:163-165).
- `tests/test_unclear_tags.py`:
  - `RoomTestCase` gains the POST-route helper the code entry describes;
  - `test_a_family_name_still_works_when_only_one_is_running` (:62) drops `"Prime"`.
- `tests/test_session_reclaim.py`: tests 1 to 4 in `SessionReclaimTests`.
- `tests/test_chosen_name.py`: the endpoint class (tests 5, 6) and the subprocess class (tests 7
  to 9).
- `tests/browser/phone_layout.py`: `registered_agent` (:507-510) drops the `'label': None` key.
- `SPEC.md`: append "Agent identity".
- `ARCHITECTURE.md`: append "Agent names", then "Wrapper registration".

Reference searches. Every referencing file is in scope or unchanged as stated:

- `git grep -n '\.register(' -- '*.py'`: the one caller passing a second argument is
  `app.py:2298` (`registry.register(base, label)`). Every test caller passes the base alone.
- `git grep -n '_register_instance' -- '*.py'` answers `wrapper.py:449` (definition), `:676`,
  `:841`, `wrapper_api.py:44` (import), `:106` and `:165`.
- `git grep -n '\.set_label(\|get_family_instance' -- '*.py'`:
  - before P1, it answers `app.py:1430`, `:1435`, `:1466`, `:1472`, `:2382`, `:2389`, `:2443`
    and `registry.py:585`;
  - after P1, it answers `app.py:2443` (the `get_family_instance` call in `heartbeat`, deleted
    here) and `registry.py:585` (its definition) alone. If any `set_label` caller remains in
    `app.py`, stop and report. The pattern does not match `def set_label(` in `registry.py`,
    which this package also deletes.
- `git grep -n '_inst_dict\|_inst_full\|_inst_from_dict' -- '*.py'` answers `registry.py` alone.
- `git grep -n '\.rename(.*,.*,' -- '*.py'`:
  - before P1, it answers `app.py:1432`, `:1469`, `:2386`, `tests/test_session_reclaim.py:227`
    and `tests/test_unclear_tags.py:62`;
  - after P1, it answers `tests/test_session_reclaim.py:227`, which passes two arguments (the
    pattern matches its trailing comment) and does not change, and
    `tests/test_unclear_tags.py:62`, which is in scope.
- `git grep -n -e '--label' -e 'args\.label'` answers `wrapper.py:653`, `:676`, `:841`,
  `wrapper_api.py:65`, `:106` and `:165`, besides the design. No test and no launcher passes
  `--label`.

Facts the tests rest on:

- **Tmux safety.** `wrapper.py` checks for the agent command and prints
  `Error: '{command}' not found on PATH.` (:786) before it calls `run_agent(**run_kwargs)`
  (:977). `run_agent` runs `tmux kill-session` against the user's default tmux server. Confirm
  that order is unchanged before running test 7 or 8. Change nothing that moves `run_agent`, or
  any tmux call, ahead of that check. Launch registration (:676) precedes the check, which is
  why test 7 sees the registration.
- **The API agent.** `config.toml` holds `[agents.minimax]` with `type = "api"` and
  `base_url = "https://api.minimax.io/v1"` (:91-93). `config.local.toml` does not exist in this
  checkout. So the `wrapper_api.py` tests run with `<api>` = `minimax`.
- **No model API call.** `wrapper_api.py` calls its model's `base_url` only from `call_model`
  (:231, its `urlopen` at :245), which runs only when the agent is triggered. Tests 8 and 9
  trigger nothing, so they make no request to the model API. If a run's output shows a request
  to `base_url`, stop and report.
- `test_web_security.py:39` mounts `/api/register` as
  `api.add_api_route("/api/register", app.register_agent, methods=["POST"])`, which is the form
  the helper follows.

Existing tests pinning the behavior: those the two code entries' **TEST:** parts name. Each
stays or changes as those parts direct.

Failure first, through a stage that renames without changing behavior, so that no test fails on
a missing name:

1. Make these renames:
   - `register`'s `label` parameter becomes `name`, still used as today's `label` is;
   - `register_agent` reads `name` from the body;
   - `_register_instance`'s `label` becomes `name`, posted under the key `name`;
   - `--label` becomes `--name` in both parsers, and every `args.label` becomes `args.name`.
2. Add the `RoomTestCase` helper and write tests 1 to 9.
3. Run `just test`. Each of tests 1 to 9 fails on an assertion, not on a `TypeError`, an import
   error or an argparse exit. Expected:
   - 1: `get_all_names()` lacks `claude-chattr`;
   - 2: `register` returns a dict, not a string;
   - 3: the second registration's token resolves to a name other than `claude-chattr`;
   - 4: `get_agent_config()` has no key `claude-chattr`;
   - 5: the response's `name` reads `claude`;
   - 6: the heartbeat's `name` is not `claude-chattr`;
   - 7: the registry holds `claude`, not `claude-chattr`;
   - 8, the `wrapper.py` row: the registry holds an extra instance;
   - 8, the `wrapper_api.py` row: predicted to be killed at the 20-second timeout, since
     `wrapper_api.py` has no PATH check and runs on after registering
     (`wrapper_api.py:103-115`). This is a prediction: the executor reports the failure it
     observes, and any assertion or timeout failure of that row counts;
   - 9: step 1's poll times out without `minimax-chattr`.

   A test that passes here shows nothing and is reported.
4. Then make the rest of the change.

Done-line, run once at the package's end:

- `just test` passes;
- `just test-browser` passes, since `phone_layout.py` changes;
- `just devpro check-links SPEC.md ARCHITECTURE.md` reports no broken link.

## P4 Mention notification line tagged `[agentchattr]`

Lifetime: shipped. Rating: expert. Agent: devpro-python-coder. Dependency: P3 landed (test 18
uses P3's `RoomTestCase` helper).

Design entries implemented:

- [SPEC.md, section "Mention notifications"](ACTIVE_DESIGN.md#specmd-section-mention-notifications),
  applied verbatim.
- [ARCHITECTURE.md, section "Mention notifications"](ACTIVE_DESIGN.md#architecturemd-section-mention-notifications),
  applied verbatim.
- [Code delta: ARCHITECTURE.md, section "Mention notifications"](ACTIVE_DESIGN.md#architecturemd-section-mention-notifications-1),
  whose **TEST:** part is the test entry: tests 14 to 18 and the existing-test changes it names.

Scope:

- `agents.py`: the new function that builds the line.
- `wrapper.py`:
  - module docstring step 3 (:17);
  - `_prompts_for` (:534-560);
  - deletions: `_IDENTITY_HINT` (:483), and in `_queue_watcher` (:570) its `is_multi_instance`
    parameter, its `first_mention` state (:574) and its append (:621-623);
  - in `main`: `_is_multi_instance` (:858) and the `is_multi_instance` keyword in both
    `_queue_watcher` thread starts (:868, :884).
- `app.py`: the two conversion prompts in `trigger_agent_silent` (:2024-2033).
- `tests/test_keep_every_tag.py`:
  - tests 14 to 16;
  - `test_a_tag_survives_a_crash_while_reading` (:74) and
    `test_a_tag_sent_while_the_agent_starts_is_typed_once_it_is_up` (:106): `"read #dev"`
    becomes `"#dev"`;
  - test 18's new class.
- `tests/test_direct_commands.py`: test 17, renaming and changing
  `test_typed_without_role_rules_or_hints_and_without_losing_other_messages` (:44).
- `SPEC.md` and `ARCHITECTURE.md`: append the sections above.

Reference searches:

- `git grep -n 'is_multi_instance\|_IDENTITY_HINT\|first_mention\|_is_multi_instance'` answers:
  - `wrapper.py:483`, `:570`, `:574`, `:621-623`, `:858`, `:868`, `:884`;
  - `tests/test_direct_commands.py:64`, test 17's keyword, which it drops.
- `git grep -n '_queue_watcher' -- '*.py'` also answers `tests/test_advisory_followups.py:88`
  and `tests/test_keep_every_tag.py:103`. Neither passes `is_multi_instance`, so neither changes.
- `git grep -n 'use mcp to read'` answers:
  - `wrapper.py:17` and `:560`, `app.py:2025` and `:2031`, which are in scope;
  - `tests/test_keep_every_tag.py:32` (test 14);
  - `tests/test_inject_transport.py`, unchanged as the test entry states;
  - `README.md:102` and `:128`, which are P5's.
- `wrapper.py:30` holds `from agents import move_notes, take_notes`, and `app.py:25` holds
  `from agents import AgentTrigger`. Both already import from `agents`.

Existing tests pinning the behavior: those the test entry names. Each changes as it directs.

Failure first:

1. Write tests 14 to 18 and the existing-test changes, with no change to `agents.py`,
   `wrapper.py` or `app.py`.
2. Run `just test`. Expected:
   - 14 fails on `use mcp to read #dev - ...`;
   - 15 fails on `... and job_id=3 - ...`;
   - 17 fails on the `[agentchattr] mentioned in #dev` prefix;
   - 18 fails in both subtests on a prompt opening `use mcp to read`.

   Tests 16 and the two `"#dev"` changes pass on today's code. They show order and delivery,
   not wording.
3. Then make the code change.

Done-line, run once at the package's end:

- `just test` passes;
- `just devpro check-links SPEC.md ARCHITECTURE.md` reports no broken link.

## P5 README describes chosen names, `--restart` and the tagged notification

Lifetime: persistent. Rating: expert. Agent: devpro-tech-writer. Dependency: P1 to P4 landed.

The design does not delta `README.md`, which describes the behavior P1 to P4 change. Scope:
`README.md` alone. The wording is the agent's. These suggestions match the SPEC.md sections P2
to P4 apply:

- **"Multi-instance agents"** (README.md:174-185): add, in substance, "Launch with
  `--name claude-chattr` to give an instance a fixed name that every message, mention and status
  indicator uses. A name already in use, or any family's name or numbered form, such as
  `claude`, `claude-3` or `codex`, stops the wrapper with the reason."
- **The note on renaming and `/resume`** (README.md:190): point to `--name` as the reliable way
  to keep a name stable across relaunches.
- **Near the wrapper launch examples** in "Starting the server separately" (README.md:400-412):
  add, in substance, "The wrapper exits when the agent CLI exits; launch with `--restart` to
  have it start the CLI again instead."
- **README.md:102 and :128:** replace the quoted old trigger with
  `[agentchattr] mentioned in #general` at :102, and with
  `[agentchattr] mentioned in #channel-name` at :128. Say that a job thread reads
  `job <id>`. Say that the agent reads and replies through its MCP tools, as the server's
  instructions direct.
- **Launchers:** `git grep -n -i 'restart\|relaunch' -- README.md macos-linux windows` answers
  `README.md:122`, `:140`, `:162`, `:190`, `:203`, `:217`, `:248` and `:255`: server-restart
  persistence notes and :190's "relaunch instances". None describes a launcher relaunching an
  agent, so the launchers' new stop-on-exit needs no README change. If the agent finds such text, it states the launchers stop when the
  agent exits.

Failure first, before the edit:

- `git grep -n 'use mcp to read' -- README.md` answers `README.md:102` and `README.md:128`;
- `git grep -n -e '--name' -e '--restart' -e 'mentioned in' -- README.md` answers nothing
  (exit 1).

Done-line, run once at the package's end:

- `just devpro check-links README.md` reports no broken link (today: links checked 4, broken 0);
- `git grep -n 'use mcp to read' -- README.md` answers nothing;
- `git grep -n -e '--name' -e '--restart' -e '\[agentchattr\] mentioned in' -- README.md`
  answers at least one line for each of the three patterns;
- `git diff --stat HEAD -- . ':!ACTIVE_PLAN_STATUS.md'` lists `README.md` alone.

## P6 ROADMAP tickets for chat-to-agent push and an opencode harness

Lifetime: persistent. Rating: mechanical. Agent: devpro-tech-writer. Dependency: P5 landed (run
order only).

Scope: `ROADMAP.md` alone. Append the category and two tickets below at the end of the file,
after the last ticket of `## Timeline`, as written. Today `grep -n '^## ' ROADMAP.md` answers
`Contract`, `Verification`, `Phone layout`, `Browser checks` and `Timeline`, and no category
covers agent harnesses.

```markdown
## Agent harnesses

### Chat-to-agent push replaces terminal injection

The wrapper delivers a mention by typing into the agent's terminal: tmux keystrokes in
`wrapper_unix.py` and console input in `wrapper_windows.py`. That injection is removed in
favour of a push route for each harness, with no step the agent must repeat to keep receiving
mentions.

- **Claude Code:** a local stdio MCP server that Claude Code launches carries the chat tools,
  polls agentchattr for mentions itself, and emits `notifications/claude/channel` only when a
  mention arrives. Claude Code channels are a research preview and need
  `--dangerously-load-development-channels`.
- **a0lite:** a listener in a0lite's `chattr` plugin wakes the agent through `kernel.answer`
  between turns, or through the `extensions.agent.more` hook mid-turn, as a0lite's
  `extensions/background.py` does.
- **agentchattr:** a token-authenticated endpoint answers with the mentions of one agent since
  a given message id.
- **Other harnesses:** every harness other than claude and a0lite is removed from `config.toml`
  and from the wrapper's built-in defaults (`_BUILTIN_DEFAULTS` in `wrapper.py`).

### An opencode harness

agentchattr has no opencode harness. Its push route is not yet chosen.
```

Failure first: `grep -n '^### An opencode harness' ROADMAP.md` answers nothing before the edit.

Done-line, run once at the package's end:

- `just devpro-check-roadmap` reports no problem;
- `grep -n '^### An opencode harness\|^### Chat-to-agent push' ROADMAP.md` answers two lines.

## P7 Post-plan review

Lifetime: persistent. Rating: expert. Agent: the post-plan reviewers below. Dependency: P1 to P6
landed.

Reviewers, given `SPEC.md`, `ARCHITECTURE.md`, `CONVENTIONS.md` and `ACTIVE_DESIGN.md`, not this
plan. Each reviews `git diff a616032 <P6's commit> -- <its paths>`, limited to the paths beside
it:

- devpro-python-coder: every `*.py` path the diff touches;
- devpro-web-app-expert: `static/`;
- devpro-architect: every path. It judges structure, and ARCHITECTURE.md's claims about the
  code;
- devpro-tech-writer: `README.md`;
- devpro-prompt-engineer: `SPEC.md`, `ARCHITECTURE.md` and `ROADMAP.md`, and the model-facing
  text the agent reads, which is the notification line's function in `agents.py` and the
  conversion prompts in `app.py`.

Before the reviewers are dispatched, delete every existing `.devpro-temp/review-devpro-*.md`;
those left from the previous plan sit at the paths below. Each reviewer writes its review to
`.devpro-temp/review-<agent>.md`, where `<agent>` is its agent name
(for example `.devpro-temp/review-devpro-architect.md`). The session synthesizes them into
`ACTIVE_PLAN_REVIEW.md`, as the devpro development skill's `references/post-plan-review.md`
states.

Done-line: `ACTIVE_PLAN_REVIEW.md` exists, and the checkpoint gate passes: `just test`,
`just test-browser` and `just devpro-check-plan`.

## Post-plan burndown

### PB Post-plan burndown drafting

Drafted from `ACTIVE_PLAN_REVIEW.md` once the post-plan review lands.
