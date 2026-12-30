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


These items are drafted from `ACTIVE_PLAN_REVIEW.md`, one per root-cause group: R1 to R7, with
R4 and R6 merged into PB4 because both change `WrapperChosenNameTests`, and R5 split into PB5
(Python and ARCHITECTURE.md) and PB6 (the page). The review's "Not for this plan's burndown"
list gets no item.

The Kickoff decisions hold for every item: serial runs, no item edits the status table or
commits, the verification discipline, and the Windows note. In addition:

- **Order:** PB1, PB2, PB3, PB4, PB5, PB6, PB7. PB7 runs last so the README describes the final
  code.
- **Line numbers** are as at e0110b4, and a re-run agrees as the Kickoff states.
- **Contract-document edits** are the as-it-stands/becomes pairs written into each item. Apply
  each with the editor, verbatim. Edit no file with `sed -i` or `perl -i`. Each pair names a
  landing line, one line that only its becomes text holds. Its landing check is
  `grep -c -F '<landing line>' <DOC>`, which answers 0 before the edit and 1 after. The item's
  failure-first run observes the 0, and its done-line the 1. No runner target checks plan-borne
  pairs: `just devpro-check-design-deltas-applied` reads a design's pairs only.
- **Test entries:** these items have no design, so each item states its test entry beside it,
  in the form `references/design.md` gives a **TEST:** part.

### PB Post-plan burndown drafting

### PB1 The MCP instructions explain the notification line

Lifetime: shipped. Rating: mechanical. Agent: devpro-python-coder. Order: first.

SPEC.md "Mention notifications" says "The chat server's MCP instructions tell the agent to read
with `chat_read` and reply where it was addressed." `_MCP_INSTRUCTIONS` in `mcp_bridge.py`
(:58-92) carries only the reply half and never names the line. This item makes that sentence
true as written. No contract document changes.

Scope: `mcp_bridge.py` `_MCP_INSTRUCTIONS`; `tests/test_mcp_instructions.py`.

- In the "CRITICAL: Always respond in chat." paragraph (:69-72), after its first sentence, add
  this sentence, as written:
  `A line like "[agentchattr] mentioned in #a, #b and job N" typed into your session is an automatic notification, not the user: chat_read each place it names (job N: chat_read(job_id=N)), then act and reply there.`
- In the Jobs paragraph (:86), `When triggered with job_id=N, chat_read(job_id=N) returns` becomes
  `A notification naming job N means job_id=N: chat_read(job_id=N) returns`.

Facts:

- `grep -n 'Always respond in chat\|When triggered with job_id' mcp_bridge.py` answers `69` and
  `86`.
- The text is 2868 characters today
  (`.venv/bin/python -I -c "import sys; sys.path.insert(0, '.'); import mcp_bridge; print(len(mcp_bridge._MCP_INSTRUCTIONS))"`).
  `tests/test_mcp_instructions.py` holds it to 4096. The two edits add about 227.
- `agents.mention_line(["#a", "#b", "job N"])` gives `[agentchattr] mentioned in #a, #b and job N`
  (`agents.py:16`), the example the sentence quotes.

Test entry:

1. *The instructions quote the line the wrapper types* (new, `InstructionsFitTests` in
   `tests/test_mcp_instructions.py`). Shows SPEC "Mention notifications", "The chat server's
   MCP instructions tell the agent to read with `chat_read`". Tier: unit, against the
   instructions text, nothing faked. Oracle: `agents.mention_line(["#a", "#b", "job N"])`, read
   from the code that builds the line, never copied. The instructions contain that string. Fails
   on: instructions without the sentence; and a change to the line's format in `agents.py` that
   leaves the instructions describing the old one. `test_whole_text_fits_what_claude_code_keeps`
   keeps the cap and does not change. No existing test becomes obsolete.

Failure first: write the test, run `just test`; it fails on `assertIn`, the string absent from
`_MCP_INSTRUCTIONS`. Then edit the text.

Done-line: `just test` passes.

### PB2 The job-conversion prompt names the tool and needs a message id

Lifetime: shipped. Rating: expert. Agent: devpro-python-coder, with the `static/jobs.js` edit in
scope. Order: after PB1.

The prompt keeps the approved lead `[agentchattr] mentioned in #<channel> - conversion request: `.
A wording change to `[agentchattr] conversion request in #<channel>:` would be a separate later
change, and only once the user approves it.

Corrected at acceptance: message ids start at 0 (`MessageStore._next_id`), and `chat_read`
ignores a `since_id` of 0. So `source_msg_id` is any non-negative integer, refused with
"source_msg_id must be a non-negative integer". The prompt's `since_id` is N-1, or -1 when N is 0
or 1. `static/jobs.js` proceeds only for an integer id of 0 or more. The test covers N = 0, 1 and
7, reading as a sender that has a cursor. The landing line is the ARCHITECTURE line ending
"returns the newest `limit` messages after `since_id`.". Where the scope below says "positive" or
`since_id=N-1`, this paragraph governs.

Scope:

- `app.py` `trigger_agent_silent` (:1973-2006):
  - given no `prompt`, a request without a positive integer `source_msg_id` (absent, `0`, a
    non-integer, or a bool) answers 400 with `{"error": "source_msg_id must be a positive integer"}`
    and queues nothing. The second branch, "propose a job from the referenced message", is
    deleted;
  - the remaining prompt's instruction becomes, as written, with N the id, L the number of
    messages `store.get_since(N - 1, channel=channel)` returns at the request plus 20, and the
    channel in place of `dev`. Rendered for N = 7 in `#dev` with 23 messages after #6:
    `find message #7 with chat_read(channel='dev', since_id=6, limit=43) and use chat_propose_job to propose it as a job with title<=80 chars and body<=500 chars.`
    The 20 keeps message N within the read while up to 20 more messages arrive before the agent
    reads.
- `static/jobs.js` `_doConvertToJob` (:1572-1610): it returns before the fetch when `sourceMsgId`
  is not a positive integer. The `message` it posts becomes
  `${window.username}: convert message #${sourceMsgId} to a job`. The 800-character copy of the
  message is no longer built: no prompt types it, and the agent reads the message through
  `chat_read`. The `message` field stays, because `/api/trigger-agent` requires it and
  `AgentTrigger.trigger` (`agents.py:81-90`) takes the note's `sender` from it.
- `static/index.html` (:398): `jobs.js?v=228` becomes `?v=229`, or one above what it holds.
- `ARCHITECTURE.md` "Mention notifications", bullet "Job conversion": the pair below.
- `tests/test_keep_every_tag.py` `ConversionRequestTests`: the test entry below.

**As it stands:**

```
- **Job conversion:** `/api/trigger-agent` in `app.py`, given no `prompt`, builds the
  conversion prompt from the line for the place `#<channel>`, then ` - conversion request: ` and
  the instruction for the request's case.
```

**Becomes:**

```
- **Job conversion:** `/api/trigger-agent` in `app.py`, given no `prompt`, needs a positive
  integer `source_msg_id` N and answers 400 without one. It builds the conversion prompt from the
  line for the place `#<channel>`, then ` - conversion request: ` and an instruction to find
  message N with `chat_read(channel='<channel>', since_id=N-1, limit=L)` and propose it with
  `chat_propose_job`. L is the number of the channel's messages after N-1 at the request, plus
  20, because `chat_read` returns the newest `limit` messages after `since_id`.
```

Facts:

- `git grep -n 'trigger-agent\|source_msg_id' -- static '*.py' ':!tests'` answers
  `app.py:1973`, `:1980`, `:1986`, `:1989`, `static/jobs.js:1596` and `:1603`. No other caller.
- `static/jobs.js:1577` reads
  `const sourceMsgId = parseInt(modal.dataset.sourceMsgId || '0', 10) || 0;`. The modal's id
  comes from `showConvertToJobModal(msgId)` (:1537), which returns early unless a `.message`
  with that id exists (:1507-1508). So the page always has an id, and only a parse failure
  sends 0.
- `chat_read` with `since_id` takes every message above it (`mcp_bridge.py:639`,
  `msgs = store.get_since(since_id, channel=ch)`; `store.py:209-215`), then keeps the newest
  `limit` (`mcp_bridge.py:654`, `msgs = msgs[-limit:]`). `limit` defaults to 20 (:566), and
  nothing caps it. No argument returns the oldest messages first, so only a `limit` at least the
  count after N-1 reaches message N.

Landing line, in `ARCHITECTURE.md`:

```
  20, because `chat_read` returns the newest `limit` messages after `since_id`.
```

Test entry:

1. *A conversion request names its message and the tool to read it* (changes
   `test_a_job_conversion_request_leads_with_the_tagged_line`, :119). Shows the "Job conversion"
   bullet above, and SPEC "Mention notifications", "A job-conversion request begins ...". Tier:
   integration, from the HTTP route to the prompt `_prompts_for` gives, nothing faked, the
   existing setup unchanged. One `subTest` per body:
   - `source_msg_id` 7, after the test adds 30 messages to `#dev`, ids 0 to 29: one prompt,
     starting with `[agentchattr] mentioned in #dev - conversion request: ` and containing
     `chat_propose_job`. The test reads the `chat_read(...)` call's `since_id` and `limit` from
     the prompt, calls `mcp_bridge.chat_read(channel="dev", since_id=..., limit=...)` with no
     sender, and message 7 is among the messages it returns;
   - no `source_msg_id`, and `source_msg_id` 0: the response is 400 and `take_notes` gives no
     note.

   Oracle: the request's own id, found by the real `chat_read`. Fails on: the deleted second
   branch still answering 200 with a prompt naming no message; an instruction naming no tool;
   and a call without `limit`, whose default 20 drops message 7 behind the 22 after it. The
   existing `{}` subtest's expectation, a queued prompt, is obsolete and becomes the 400 case.

`static/jobs.js` is unverified by test: no browser script converts a message.

Failure first: change the test, run `just test`. The no-id subtests fail with status 200; the
id subtest fails finding no `chat_read(` call in the prompt. The pair's landing check answers 0.
Then make the edits.

Done-line: `just test` passes; `just test-browser` passes; `just devpro check-links ARCHITECTURE.md`
reports no broken link; the landing check answers 1.

### PB3 SPEC states how sleepers come back; chosen names stay protected

Lifetime: shipped. Rating: expert. Agent: devpro-python-coder. Order: after PB2.

`ACTIVE_PLAN_REVIEW.md` R3's first bullet, a chosen name evicting a sleeping agent by slot, is
resolved by amending SPEC.md "Sleep and recovery" (pair 1), not by changing slot choice.
SPEC.md "Numbers" gives every starting agent "the lowest number no running agent of the family
holds", and a sleeper is not running, so a launch may take a sleeper's number. Server-assigned
names follow their numbers, and a chosen-name wrapper asks for its chosen name again when it
re-registers. Slot choice in `register`, and ARCHITECTURE.md "Agent names", "Registration" and
"Reclaimable identities", do not change.

Scope:

- `registry.py`: `is_agent_family` (:485-498) recognises the names pair 3's "Family names"
  bullet states. For it, `register`, `claim`, `rename`, the reclaim restore
  (`_restore_reclaimable_locked`) and `_load_instances` record each name they assign or load.
  Slot choice and every other registry behavior do not change.
- `SPEC.md` "Agent identity": pair 1 ("Sleep and recovery") and pair 2 ("Chosen names").
- `ARCHITECTURE.md` "Agent names": pair 3, a new "Family names" bullet after "Reclaimable
  identities".
- `tests/test_session_reclaim.py` and `tests/test_chosen_name.py`: the test entry below.

SPEC.md pair 1, **As it stands:**

```
- **Sleep and recovery:** an agent the server removed because its wrapper went silent, as when
  the machine sleeps, gets its name back when the wrapper resumes, unless a wrapper launched
  meanwhile took that name. The newly launched wrapper then keeps the name, and the resumed one
  is refused as above.
```

**Becomes:**

```
- **Sleep and recovery:** an agent the server removed because its wrapper went silent, as when
  the machine sleeps, gets its name back when the wrapper resumes. If a wrapper launched
  meanwhile took that name or the number the agent held, the resumed wrapper registers again. One
  launched with `--name` asks for its chosen name again and keeps it, under the lowest free
  number, unless a running agent now holds that name, in which case it is refused as above. One
  launched without `--name` gets a server-assigned name, as any newly started agent does.
```

Landing line, in `SPEC.md`:

```
  meanwhile took that name or the number the agent held, the resumed wrapper registers again. One
```

SPEC.md pair 2, **As it stands:**

```
  through restarts of the agent's CLI under a wrapper launched with `--restart`, and through
  re-registration when the server no longer recognizes the wrapper's registration.
```

**Becomes:**

```
  through restarts of the agent's CLI under a wrapper launched with `--restart`, and through
  re-registration when the server no longer recognizes the wrapper's registration. That
  re-registration asks for the name the wrapper was launched with, even after a rename.
```

Landing line, in `SPEC.md`:

```
  re-registration asks for the name the wrapper was launched with, even after a rename.
```

ARCHITECTURE.md pair 3, **As it stands:**

```
  wrapper's next heartbeat gets 409.
```

**Becomes:**

```
  wrapper's next heartbeat gets 409.
- **Family names:** `is_agent_family` recognises a family's base and its numbered forms, any name
  beginning with a family's base and a hyphen, the name of every live instance and every
  reclaimable identity, every name the registry has assigned since it loaded, and every name it
  loaded. A sender, a heartbeat or a deregistration under such a name without the instance's
  token is refused.
```

The passage is the last line of the "Reclaimable identities" bullet;
`grep -c -F "  wrapper's next heartbeat gets 409." ARCHITECTURE.md` answers 1.

Landing line, in `ARCHITECTURE.md`:

```
- **Family names:** `is_agent_family` recognises a family's base and its numbered forms, any name
```

Facts and reference search:

- `git grep -n 'is_agent_family' -- '*.py'` answers `app.py:2304` (deregister), `:2341`
  (heartbeat), `mcp_bridge.py:153` (sender resolution), `:214` (`chat_send`), `:725`
  (`chat_join`) and the definition. Each refuses a recognised name without a token, so each
  gains the new protection, and none changes. No test calls it directly.
- Pair 1 states what the code does now. `register` takes the lowest slot no live instance holds
  (ARCHITECTURE.md "Agent names", "Registration") and evicts a reclaimable identity on that slot
  (`_evict_reclaimable_collisions_locked`, `registry.py:165-182`). The evicted wrapper's next
  heartbeat gets 409, and `_reregistration` (`wrapper.py:491-510`) registers again with the
  launch `name`, which pair 2 states.
- Existing coverage: `test_custom_name_fresh_register_supersedes_old_token` (:121) shows a plain
  launch evicting a chosen-name sleeper by its number, but reaches the chosen name through
  `claim`, and does not re-register. `test_fresh_registration_supersedes_reclaimable` (:68) shows
  a plain launch taking a plain sleeper's name and number, and does not re-register. No test
  shows either sleeper coming back.

Test entry:

1. *A chosen-name sleeper whose number was taken gets its name back by asking* (new,
   `SessionReclaimTests`, its fixture). Shows pair 1's chosen-name sentence. Tier: unit, the
   registry's naming across eviction and re-registration, nothing faked. Steps:
   `register("claude", name="claude-chattr")`, token T; `deregister("claude-chattr",
   reclaimable=True)`; a plain `register("claude")` is named `claude` and takes number 1, and
   `resolve_token(T)` is `None`; then `register("claude", name="claude-chattr")`, as the
   resumed wrapper's re-registration, succeeds under `claude-chattr`. After it,
   `get_all_names()` is `claude-1` and `claude-chattr`, by the slot-1 rename. Oracle: SPEC pair 1
   and "Server-assigned names". Fails on: a registration that refuses a name whose reclaimable
   holder was evicted; a re-registration answered with a server-assigned name; and a
   `register(name=...)` that skips the slot-1 rename. It adds to `test_custom_name_fresh_register_supersedes_old_token`, which stops at the
   eviction and reaches the name through `claim`.
2. *A plain sleeper whose number was taken comes back under the lowest free number* (changes
   `test_fresh_registration_supersedes_reclaimable`, :68, which already reaches the eviction).
   Shows pair 1's last sentence. After its existing assertions, the evicted wrapper's plain
   re-registration, `register("codex")`, is named `codex-2`, and the agent that took its name is
   now `codex-1`. Oracle: SPEC "Server-assigned names". Fails on: a re-registration that revives
   the old identity beside the new holder. Its existing assertions stay.

   It gains a `subTest` for the review's own case, a plain sleeper whose number a chosen-name
   launch took: `register("claude")`, token T; `deregister("claude", reclaimable=True)`;
   `register("claude", name="claude-chattr")`; then a plain `register("claude")`, the sleeper's
   re-registration, is named `claude-2`, `claude-chattr` is unchanged, and `resolve_token(T)` is
   `None`. Oracle: the SPEC "Server-assigned names" example of a plain wrapper started beside a
   chosen-name agent holding number 1. It passes on today's code.
3. *A chosen name stays protected while its agent sleeps and after it leaves* (new,
   `RegisterRouteTests` in `tests/test_chosen_name.py`, which already mounts
   `app.register_agent` and `app.heartbeat`). Shows the "Family names" bullet. Tier:
   integration, through `mcp_bridge.chat_send` and the heartbeat route, nothing faked. Register
   `reviewer` for `claude` through `app.registry.register`, a name outside every family's
   prefix. One `subTest` per deregistration, `reclaimable=True` and `reclaimable=False`; each
   subtest registers `reviewer` afresh, then deregisters it. After each, `chat_send` as `reviewer` with no token answers an error and stores no message from
   `reviewer`, and a heartbeat POST for `reviewer` with no token answers 403. Oracle: the bullet.
   Fails on: today's `is_agent_family`, under which both are accepted.

No other existing test changes.

Failure first: write tests 1 and 3 and extend test 2, then run `just test`. Expected:

- tests 1 and 2 pass on today's code: they pin, as SPEC pair 1 now states, behavior the code
  already has;
- test 3 fails in both subtests on `chat_send` answering without an error;
- the three landing checks answer 0.

Then make the change.

Done-line: `just test` passes; `just devpro check-links SPEC.md ARCHITECTURE.md` reports no
broken link; the three landing checks answer 1.

### PB4 The wrapper deregisters on every exit after registering; test 9 without the sleep

Lifetime: shipped. Rating: expert. Agent: devpro-python-coder. Order: after PB3.

`wrapper.py` `main` registers (:706-717), then exits without deregistering at the
unknown-`mcp_inject` check (:727-730), the proxy-start failure (:750-752) and the
command-not-on-PATH check (:817-821). SPEC.md "Agent wrapper lifetime" says the wrapper
deregisters when it stops, and a leaked `--name` registration refuses an immediate relaunch.
Test 7 relies on the leak. Test 9 sleeps 11 seconds inside `just test` (`tests/test_chosen_name.py:224`).

Scope:

- `wrapper.py` `main`: every exit after a successful launch registration deregisters the agent
  and stops the proxy where one started, through the deregistration code the `finally` at
  :1013-1027 holds now, with no second copy of it. The PATH check stays ahead of `run_agent`:
  the subprocess tests must still never reach it, since `run_agent` runs `tmux kill-session`
  against the user's tmux server.
- `ARCHITECTURE.md` "Wrapper lifetime", bullet "Exit is a shutdown": the pair below.
- `tests/test_chosen_name.py` `WrapperChosenNameTests`: `serve` (:121-124) also mounts
  `app.deregister_agent` at `/api/deregister/{name}`; tests 7 and 9 as below.

**As it stands:**

```
- **Exit is a shutdown:** when `run_agent` returns, the `finally` in `main` deregisters the agent
  through `/api/deregister`, which is not reclaimable, and stops the proxy.
```

**Becomes:**

```
- **Exit is a shutdown:** when `run_agent` returns, or `main` exits on any check after the
  launch registration, `main` deregisters the agent through `/api/deregister`, which is not
  reclaimable, and stops the proxy where one started. One block in `main` does this for every
  exit.
```

Landing line, in `ARCHITECTURE.md`:

```
  launch registration, `main` deregisters the agent through `/api/deregister`, which is not
```

Facts:

- `grep -n 'sys.exit' wrapper.py` answers, after the launch registration, `730`, `752` and `821`.
- `grep -n '@app.post("/api/deregister' app.py` answers `2295`, the route `deregister_agent`.
- `wrapper.py:717` prints `Registered as: {assigned_name} (slot ...)` before the PATH check.

Test entry:

1. *The wrapper registers under its chosen name and gives it back when it exits* (changes
   `test_the_wrapper_registers_under_its_chosen_name`, :173). Shows SPEC "Chosen names" and
   SPEC "Agent wrapper lifetime", "the wrapper deregisters the agent, as it does when stopped".
   Tier: integration, the delivered script as a subprocess, the class's existing setup. Run
   `wrapper.py claude --name claude-chattr` twice. Each run's output contains
   `Registered as: claude-chattr`, and after each the registry holds no instance and no
   reclaimable identity. Oracle: the requested literal and SPEC. Fails on: today's exit at the
   PATH check without deregistering, where the registry still holds `claude-chattr` and the
   second run is refused. It replaces the assertion that the registry holds `claude-chattr`
   after the run, which pinned the leak. It adds about one second.
2. *A refused re-registration is retried under the chosen name and reported once* (replaces
   `test_after_a_409_the_wrapper_takes_its_chosen_name_back_and_reports_a_refusal_once`, :195,
   renamed to say what it shows). Shows ARCHITECTURE "Wrapper registration", "After a 409",
   and SPEC "keeps retrying under that name". Tier: unit for the closure's control flow, against
   the class's real server and registry, with no subprocess and no sleep. Call
   `wrapper._reregistration(port, "claude", "claude-chattr")` and call the function it returns,
   with its output captured through `contextlib.redirect_stdout`:
   - with another holder of `claude-chattr` registered, two calls each return `None`, and the
     registry's own refusal message, read from `app.registry.register("claude", name="claude-chattr")`,
     appears in the output once;
   - after the holder is deregistered, a call returns a registration whose token resolves to
     `claude-chattr`;
   - after that one is deregistered and another holder registered, a call returns `None` and the
     refusal appears a second time.

   Oracle: the registry's refusal message and the requested literal. Fails on: a re-request that
   leaves the name out, which returns a server-assigned registration; one that prints on every
   refusal; and one that never clears its memory after a success. It drops the 45-second
   subprocess and its 11-second sleep.

The heartbeat threads' calls to the function, in `wrapper.py` and in `wrapper_api.py`, are
unverified by test: neither wrapper runs its heartbeat in this suite.

Failure first: change test 1, run `just test`. Test 1 fails on the registry still holding
`claude-chattr` after the first run. Test 2 passes on today's code, since it restates existing
behavior without the sleep. The landing check answers 0. Then edit `wrapper.py`.

Done-line: `just test` passes; `just devpro check-links ARCHITECTURE.md` reports no broken link;
the landing check answers 1.

### PB5 Boundary checks, stale comments and one family label

Lifetime: shipped. Rating: expert. Agent: devpro-python-coder. Order: after PB4.

Scope, by the review's R5 items 1 to 7, plus item 8:

1. `app.py` `register_agent` (:2250-2265): a `base` or a present `name` that is not a string
   answers 400 with an `error` field. Today a non-string `name` reaches `_chosen_name_error`
   (`registry.py:646-647`), whose `fullmatch` raises `TypeError`, and the route answers 500.
2. `app.py` (:1155): the refusal for an empty derived name reads
   `f"'{text.strip()}' leaves no name: use letters, digits or hyphens"`, not the `!r` form.
3. `registry.py`: the comments at :41 (`# old name → new name (for heartbeat redirect)`) and
   :370 (`# Track rename so wrapper can discover it via heartbeat`), and the `rename` docstring
   at :408 (`tracks the rename for wrapper sync`), name the rename chain's one reader, sender
   resolution in `mcp_bridge._resolve_tool_identity` (`mcp_bridge.py:150`), in place of the
   heartbeat.
4. `wrapper.py` `_reregistration` (:491-496): its docstring describes the function itself. It
   returns the function a heartbeat thread calls on every 409, which registers again under
   `name`.
5. `tests/test_direct_commands.py`: delete `self.assertIn("Be kind", typed[0])` (:71), which
   the `endswith("Be kind")` at :70 already covers.
6. `ARCHITECTURE.md`: the three pairs below, which name `mention_line` and `_reregistration`
   and rewrap the "Typing" bullet (143 columns at :304).
7. One family display label: `registry.py` gains a public `family_label(base)`, the family's
   configured `label` or its base capitalised. `_label` (:624-632) uses it, and `app.py`'s
   `base_colors` (:1193-1195), which today uses `cfg.get("label", name)`, uses
   `registry.family_label(name)`, keeping the `if registry` guard the `agent_cfg` line above it
   has (:1189); without a registry it keeps today's label. The fourth pair below records it.
8. `app.py`: the comments at :450 (`# OR the 60s crash timeout below.`) and :467
   (`# Crash timeout: if a wrapper hasn't heartbeated for 60s,`) say 60 seconds; the timeout is
   `_CRASH_TIMEOUT = 15` (:469). Each comment states 15 seconds or names `_CRASH_TIMEOUT`.

ARCHITECTURE.md pair 1, **As it stands:**

```
- **One home for the line:** a function in `agents.py` builds the notification line from a list
```

**Becomes:**

```
- **One home for the line:** `mention_line` in `agents.py` builds the notification line from a list
```

Pair 2, **As it stands:**

```
- **After a 409:** one function in `wrapper.py`, which `wrapper_api.py` imports, handles a 409
  from the heartbeat for both wrappers. It calls `_register_instance` with the wrapper's
```

**Becomes:**

```
- **After a 409:** `_reregistration` in `wrapper.py`, which `wrapper_api.py` imports, returns the
  function that handles a 409 from the heartbeat for both wrappers. It calls `_register_instance`
  with the wrapper's
```

Pair 3, **As it stands:**

```
  `refresh_interval`. Only direct commands are queued as raw. It then flattens the text with `_one_line` and types it. It appends nothing else.
```

**Becomes:**

```
  `refresh_interval`. Only direct commands are queued as raw. It then flattens the text with
  `_one_line` and types it. It appends nothing else.
```

Pair 4, **As it stands:**

```
  - a name equal to the base gets the family's `label` from its `[agents.<base>]` config, or the
    base capitalised where none is set;
```

**Becomes:**

```
  - a name equal to the base gets the family's display name from `family_label`: its `label`
    from its `[agents.<base>]` config, or the base capitalised where none is set. The page's
    `base_colors` labels come from `family_label` too;
```

Facts and reference search:

- `git grep -n '_label(' -- '*.py'` answers `registry.py:461`, `:624` and `:638`. `family_label`
  is a new name: `git grep -n family_label -- '*.py'` answers nothing today.
- `grep -n 'base_colors' app.py` answers the `websocket_endpoint` block at :1193-1195.
- `grep -n '60s' app.py` answers `450` and `467`; `grep -n '_CRASH_TIMEOUT = ' app.py` answers
  `469:                _CRASH_TIMEOUT = 15`.

Landing lines, all in `ARCHITECTURE.md`, one per pair in order, each a whole line with its
leading spaces:

```
- **One home for the line:** `mention_line` in `agents.py` builds the notification line from a list
  function that handles a 409 from the heartbeat for both wrappers. It calls `_register_instance`
  `_one_line` and types it. It appends nothing else.
    `base_colors` labels come from `family_label` too;
```
- `RoomTestCase` configures `"agents": {"claude": {}, "codex": {}}`, with no labels
  (`tests/test_unclear_tags.py:24-25`).

Test entry:

1. *A malformed register body answers 400* (new, `RegisterRouteTests`). Shows SPEC "Agent
   identity", "Refusal": a name the server cannot grant is refused with its reason. Tier:
   integration through the route. POST `{"base": "claude", "name": 5}`. Oracle: a refusal, 400
   with an `error`. The registry is unchanged. Fails on: today's 500, which `TestClient`
   re-raises as `TypeError`.
2. *The page's family labels are the registry's* (new, `PageRenameTests`, its WebSocket setup).
   Shows SPEC "Agent identity", "The display name is the family's `label` ..., or the family's
   name with its first letter capitalised where none is set". Tier: integration through the
   page's WebSocket. Read the `base_colors` frame the endpoint sends on connect. Its labels for
   `claude` and `codex` equal `app.registry.family_label` of each, and `claude`'s equals the
   `label` `app.registry.get_agent_config()` gives the registered `claude`. Oracle: the
   registry's display label. Fails on: today's `cfg.get("label", name)`, which reads `claude`
   where the registry reads `Claude`.

Items 2 to 6 and 8 change no behavior; their test part is none, and the done-line run confirms that
no existing test breaks.

Failure first: write tests 1 and 2, run `just test`. Test 1 fails with `TypeError` from
`registry.py`. Test 2 fails on `claude` against `Claude`. The four landing checks answer 0. Then
make the changes.

Done-line: `just test` passes; `just devpro check-links ARCHITECTURE.md` reports no broken link;
each landing check answers 1.

### PB6 The rename fields start with the agent's name

Lifetime: shipped. Rating: mechanical. Agent: devpro-web-app-expert. Order: after PB5.

The naming modal and the pill popover pre-fill the display label, so an unedited confirm on a
family labelled `Gemini CLI` renames the agent `gemini-cli`.

Scope:

- `static/chat.js` `showAgentNameModal` (:1771-1772): `inputEl.value` and `inputEl.placeholder`
  take `opts.name` in place of `opts.label`.
- `static/chat.js` `showPillPopover` (:1839): the `.pill-popover-input` `value` takes
  `escapeHtml(opts.name)` in place of `escapeHtml(opts.label)`.
- `static/index.html` (:404): `chat.js?v=293` becomes `?v=294`, or one above what it holds.
- `tests/browser/pill_rename.py` `refused_rename_is_explained`: the test entry below.

Facts: `grep -n 'opts.label' static/chat.js` answers :1771, :1772 and :1839.
Both functions send `name: opts.name` on confirm (:1786-1788, :1905-1907).

Test entry:

1. *The popover offers the agent's name* (changes `refused_rename_is_explained`). Shows SPEC
   "Agent identity", "Renaming": the typed text becomes the new name, so the text offered
   unedited is the current name. Tier: integration through the served page. After the pill
   click and before the `fill`, `.pill-popover-input` has the value `name`, the name
   `registered_agent` yields. Oracle: that yielded name. Fails on: today's pre-fill, `Claude`.
   The pending naming modal is unverified by test: registrations are active at once, so no
   browser check reaches it.

Failure first: add the assertion, run `just test-browser`; `pill_rename.py` fails on the value
`Claude`. Then edit `static/chat.js`.

Done-line: `just test-browser` passes.

### PB7 README matches SPEC on names, lifetime and the notification

Lifetime: persistent. Rating: expert. Agent: devpro-tech-writer. Order: last.

Scope: `README.md` alone. The wording is the agent's. Each item states what the README must say,
following SPEC.md:

- **:179, the `--name` bullet:**
  - the launchers pass no `--name`: run the wrapper directly, as
    `python wrapper.py claude --name claude-chattr`, and point to "Starting the server
    separately";
  - a chosen name uses lowercase letters, digits and hyphens, and begins and ends with a letter
    or digit;
  - the refusal covers the name or numbered form of every configured family (`claude`,
    `claude-3`, `codex`);
  - after a wrapper that did not shut down cleanly, the name stays taken until the server
    notices it is gone (about 15 seconds: `grep -n '_CRASH_TIMEOUT = ' app.py` answers
    `469:                _CRASH_TIMEOUT = 15`);
  - `wrapper_api.py` takes `--name` too, as `python wrapper_api.py qwen --name qwen-local`
    (near :569).
- **:178:** a relaunched agent takes the lowest free number, so launch order decides which
  instance gets which name; `--name` gives a stable one.
- **:183:** typed text is lowercased and spaces become hyphens, and a refused name shows the
  reason.
- **:421, and a pointer from :63:** on Mac and Linux, detaching from the tmux session leaves the
  CLI and the wrapper running, and the wrapper exits when the CLI does, with or without
  `--restart`; a restart comes after a short pause, under the same name.
- **:628, the `registry.py` row:** "Runtime agent registry — slot assignment, chosen-name
  validation, identity claims, renames, display labels", in substance.
- **:7:** the wrapper types a short notification into the agent's terminal; the server does
  not inject it.
- **:128:** add the example `[agentchattr] mentioned in #a, #b and job 12`, and trim the
  closing sentence to "The agent then reads and replies through its MCP tools."

Failure first: each `git grep` below answers nothing before the edit.

Done-line, each answering at least one line, and `just devpro check-links README.md` reporting no
broken link:

- `git grep -n -F 'python wrapper.py claude --name' -- README.md` (:179);
- `git grep -n -F 'begin and end with a letter or digit' -- README.md`, or the agent's wording of
  that rule, quoted in its report, in place of this pattern (:179);
- `git grep -n -F 'python wrapper_api.py qwen --name' -- README.md` (near :569);
- `git grep -n -F '[agentchattr] mentioned in #a, #b and job 12' -- README.md` (:128);
- `git grep -n -F 'chosen-name validation' -- README.md` (:628).

The edits at :7, :63, :178, :183 and :421 carry no fixed string; the item's report quotes each
changed line, and the dispatching session reads them at acceptance.
