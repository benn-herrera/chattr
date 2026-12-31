# Plan: the chattr changeover

Implements the accepted design [ACTIVE_DESIGN.md](ACTIVE_DESIGN.md): its four SPEC delta entries,
its four ARCHITECTURE delta entries and its four Code delta entries, plus the rename of the three
`agentchattr` mentions in `ROADMAP.md` that the design leaves out.

Design acceptance and plan approval are skipped by the owner's direction: this plan runs from its
review to its landing without stopping for either.

## Kickoff decisions

- **Order:** P1, P2, P3, P4, P5, then the burndown section's ticket, one at a time: each lands
  before the next is dispatched. P1 and P2 share `just test-browser` in the one working tree. P2
  removes the `/api/version_check` route only after P1 has removed the page's one caller of it
  (`git grep -n version_check -- static` prints
  `static/chat.js:273:        const resp = await fetch('/api/version_check', {`). P3 describes
  what P1 and P2 land. P4 runs last of the work packages because its closing searches cover the
  whole tree.
- **Line numbers and counts** are as at HEAD 9e1963a. A re-run search agrees with the answer stated
  here when it names the same files and symbols with the same number of hits; where it does not,
  the package stops before its first edit, and its report quotes both answers.
- **The rename mapping** is the table in the design's
  [SPEC.md, Product name](ACTIVE_DESIGN.md#specmd-product-name-1) code entry, part 1. Every package
  that renames applies it to the sites its scope names. `README.md` line 3, the credit line, is
  never edited.
- **Removals:** each removal the design's part 2 names is deleted with every site that serves it.
  A site survives only where the package's report shows it serves something else.
- **Static file versions:** every file under `static/` that a package changes and that
  `static/index.html` references by `<link href>` or `<script src>` gets that reference's `?v=`
  raised by one, as ARCHITECTURE.md "Responsive layout" requires.
- **No package edits a status table.** No package creates or edits `ACTIVE_PLAN_STATUS.md`; the
  dispatching session writes every row.
- **Closing commit:** each package closes in one commit carrying its work and a body, with the
  attribution paragraph the devpro development skill's *Commits and pull requests* states. The
  dispatching session makes that commit after accepting the package. No package agent commits.
- **Checkpoint gate** (CONVENTIONS.md: `checkpoint gate: test, test-browser, devpro-check-plan`):
  `just test`, `just test-browser`, `just devpro-check-plan`. The dispatching session runs it
  before a checkpoint commit, never between edits.

## Verification discipline (every package brief carries it)

Verify by reading the file. Beyond a package's failure-first run and its done-line, run no test.
No runner recipe takes a test selection. Measured cost: `just test` about 22 seconds (the
previous plan's measurement, recorded in its text at commit 0e6bff2). `just test-browser` has no
measurement on record; P1's report states its measured seconds, and later briefs carry that
figure.

A failing done-line check that the package adds or changes is fixed within the package's scope,
and the done-line reruns. A test failing on behavior the package does not state it changes is
reported as a finding, never edited to pass.

## P1 Web UI: rename, stored keys, and no links to the original project

Lifetime: shipped. Rating: expert. Agent: devpro:web-app-expert.

Implements:

- [SPEC.md, Web UI on a phone](ACTIVE_DESIGN.md#specmd-web-ui-on-a-phone-1), code and test parts,
  whole.
- [SPEC.md, Product name](ACTIVE_DESIGN.md#specmd-product-name-1): part 1 for the `static/` and
  `tests/browser/` sites; part 2's "Support development" link (with `.github/FUNDING.yml`), the
  update pill's `static/` sites, and the containers those leave empty; the `?v=` bumps; its test
  part's `tests/browser/phone_layout.py` bullet.
- [ARCHITECTURE.md, Product name in stored state](ACTIVE_DESIGN.md#architecturemd-product-name-in-stored-state-1):
  its localStorage keys bullet, and its export bullet's fallback name in `static/chat.js`.

Scope: `static/index.html`, `static/style.css`, `static/mobile.css`, `static/chat.js`,
`static/channels.js`, `static/mentions.js`, `static/agent-order.js`, `static/core.js`,
`static/store.js`, `tests/browser/phone_layout.py`; delete `.github/FUNDING.yml`.

Facts:

- `git grep -n -i agentchattr -- static tests/browser` lists 33 lines: `static/agent-order.js` 1,
  `static/channels.js` 5, `static/chat.js` 15, `static/core.js` 1, `static/index.html` 4,
  `static/mentions.js` 3, `static/store.js` 1, `static/style.css` 1,
  `tests/browser/phone_layout.py` 2 (lines 561 and 589, room titles the header test sets and
  restores).
- `agentchattr-dismissed-version` (`static/chat.js:281`, `:299`) is deleted with
  `checkForUpdate` and `dismissUpdate`, not renamed.
- `git grep -n -i bcurts -- static .github` lists `.github/FUNDING.yml:1`,
  `static/chat.js:288` and `static/index.html:172`.
- Removal sites, from
  `git grep -n -i -E 'discord\.gg|discord-pill|buymeacoffee|channel-support|support-label|update-pill|update-dismiss|version_check|checkForUpdate|dismissUpdate|_updateSupportLabel|channel-bar-right|channel-sidebar-top' -- static tests/browser`:
  - `static/index.html`: `.discord-pill` anchor at 25; `.channel-bar-right` at 170 holding
    `#update-pill` at 171 and `.channel-support` at 172; `#channel-sidebar-top` at 190.
  - `static/chat.js`: the `// --- Update check ---` block, 269–302 (`checkForUpdate` at 271,
    `dismissUpdate` at 296); the `checkForUpdate();` call at 340.
  - `static/channels.js`: in `setChannelSidebarMode`, the lookups at 684–686, the relocation
    block at 693–703 with its comment, and the `_updateSupportLabel();` call at 710; the
    function `_updateSupportLabel` at 716–727 with its comment at 713–715; its call at 756 in
    `setupChannelSidebarGrip`.
  - `static/style.css`: `.discord-pill` 187, `.header-left:hover .discord-pill` 207, the
    `@media (hover: none)` block at 213–219, which holds only the
    `.header-left.touch-revealed .discord-pill` rule and goes whole; `.discord-pill:hover` 221;
    `.channel-bar-right` 576–585 with its comment at 575; the `@container (max-width: 170px)` query 587–590 with its comment
    at 586;
    `.channel-support` 592, `.channel-support.compact` 608, `.channel-support:hover` 610;
    `.update-pill` 616, 632, 637, 653, 655, with the `/* Update available pill */` comment at
    615; `#channel-bar .channel-bar-right` 1320–1322;
    `#channel-sidebar-top` 1783, `:empty` 1789, `.channel-support` 1792, `.support-label` 1802,
    `.update-pill` 1807.
  - `static/mobile.css`: `.discord-pill` 48–50; `.channel-support,` at 178 in the touch-target
    selector list (the line goes, the list stays).
  - `tests/browser/phone_layout.py`: `.discord-pill` in the selector tuple at 552; the
    `if orientation:` block at 1025–1029 that runs `reveal_cycle` on it.
- `static/style.css:1281–1283`: `#channel-bar` is `display: grid;` with
  `grid-template-columns: minmax(0, 1fr) auto;`. The `auto` column goes. The comment above
  `body.channels-in-sidebar #channel-bar` (1777–1778) stops naming the support link, the update
  pill and `#channel-sidebar-top`.
- `git grep -n -F '.header-left' -- static/chat.js` prints
  `static/chat.js:354:        const item = e.target.closest('.message, .job-msg, .channel-sidebar-row, .header-left');`.
  The selector becomes `.message, .job-msg, .channel-sidebar-row`.
- `?v=` references today (`git grep -n -E '\?v=' -- static/index.html`): `style.css?v=270`,
  `mobile.css?v=9`, `core.js?v=224`, `store.js?v=223`, `channels.js?v=228`, `mentions.js?v=1`,
  `agent-order.js?v=1`, `chat.js?v=294`. Each of those eight files is changed here, so each is
  raised by one.
- No pytest test reads `static/`: `git grep -n -E 'index\.html|static/' -- tests ':!tests/browser'`
  prints nothing.

Tests: as the two test parts cited above direct, in `tests/browser/phone_layout.py` only.

Checks: no check here shows new behavior. The removals take jobs away, and no test covers the
localStorage keys. The searches below are the package's completion record; before the edits each
prints the hits listed above.

- `git grep -n -i agentchattr -- static tests/browser` prints nothing.
- `git grep -n -i bcurts -- static .github` prints nothing.
- The removal search above prints nothing, and
  `git grep -n -F '.header-left' -- static/chat.js` prints nothing.

Done-line: `just test-browser` passes. The report states its measured seconds.

## P2 Server, wrapper, configuration and scripts: rename, stored names, no release check

Lifetime: shipped. Rating: mechanical. Agent: devpro:python-coder.

Precondition: P1 landed; `git grep -n version_check -- static` prints nothing.

Implements:

- [SPEC.md, Mention notifications](ACTIVE_DESIGN.md#specmd-mention-notifications-1): its code
  part except the README passages, and its test part, whole.
- [SPEC.md, Product name](ACTIVE_DESIGN.md#specmd-product-name-1): part 1 for every site in this
  scope; part 2's update pill and release check in `app.py`; its test part, every bullet except
  the `tests/browser/phone_layout.py` one.
- [ARCHITECTURE.md, Product name in stored state](ACTIVE_DESIGN.md#architecturemd-product-name-in-stored-state-1):
  its message log, paste buffers, export (`app.py`, `archive.py`) and release archive bullets,
  and its test part, whole.

Scope: `agents.py`, `app.py`, `archive.py`, `build_release.py`, `config.toml`,
`config_loader.py`, `mcp_bridge.py`, `mcp_proxy.py`, `run.py`, `wrapper.py`, `wrapper_api.py`,
`wrapper_unix.py`, `.gitignore`, every file under `macos-linux/` and `windows/` that the search
below lists, and the `tests/test_*.py` files it lists.

Facts:

- `git grep -c -i agentchattr -- '*.py' config.toml .gitignore macos-linux windows ':!tests/browser'`
  lists 237 lines in 60 files: `.gitignore` 1, `agents.py` 1, `app.py` 10, `archive.py` 2,
  `build_release.py` 3, `config.toml` 3, `config_loader.py` 23, `mcp_bridge.py` 5,
  `mcp_proxy.py` 1, `run.py` 5, `wrapper.py` 12, `wrapper_api.py` 1, `wrapper_unix.py` 4; under
  `macos-linux/`, `start_qwen.sh` and `start_qwen_yolo.sh` 2 each and the other 15 `start*.sh`
  1 each; under `windows/`, `start.bat` 1, `start_api_agent.bat`, `start_qwen.bat` and
  `start_qwen_yolo.bat` 3 each, and the other 12 `start*.bat` 2 each; and the tests
  `test_archive_feature.py` 1, `test_chosen_name.py` 2, `test_config_overrides.py` 48,
  `test_direct_commands.py` 1, `test_identity_contract.py` 12, `test_inject_transport.py` 4,
  `test_keep_every_tag.py` 3, `test_log_level.py` 3, `test_room_name.py` 3,
  `test_schedule_prompt_integrity.py` 1, `test_tmux_exact_names.py` 6,
  `test_wrapper_mcp_config.py` 5, `test_wrapper_proxy_env.py` 5,
  `test_wrapper_repo_sessions.py` 19.
- One home for the tag: `agents.py:14` is
  `NOTIFICATION_TAG = "[agentchattr]"  # opens every text a wrapper types into an agent's CLI, direct commands aside`.
- One home for the MCP server name: `wrapper.py:34` is `SERVER_NAME = "agentchattr"`; its readers
  are `wrapper.py` lines 77, 99, 126, 355 and 362 (`git grep -n SERVER_NAME -- '*.py'`).
- `wrapper.py:206` is `_AGENT_OVERRIDE_PREFIX = "AGENTCHATTR_AGENT_"`; `wrapper.py:990` reads
  `AGENTCHATTR_REPO_SLUG`.
- The release check is one block, `app.py` 2618–2725: from the comment
  `# --- Version check (GitHub release notifier) ---` through the closing `})` of the
  `/api/version_check` route's `version_check`.
  `git grep -n -E '_version_cache|_VERSION_CACHE_TTL|_read_local_version|_detect_install_kind|_fetch_latest_release|_compare_versions|version_check' -- ':!ACTIVE_*'`
  lists only `app.py` lines inside that block; its one other hit at HEAD 9e1963a,
  `static/chat.js:273`, is gone once P1 lands, as the precondition confirms. Its imports
  (`subprocess`, `time`, `urllib.request`, `packaging.version`) are local to its functions, so the
  block goes whole. `git grep -n -i bcurts -- app.py` lists `app.py:2643` and `app.py:2663`, both
  inside it. `VERSION` stays.
- `tests/test_direct_commands.py:68` is
  `self.assertTrue(typed[0].startswith("[agentchattr] mentioned in #dev"), typed[0])`; the file
  imports `from agents import AgentTrigger` at line 11, where `NOTIFICATION_TAG` joins it.

Tests: as the three test parts cited above direct.

Check, failure first: make the test edits first, then run `just test` before any product edit. It
fails in `tests/test_keep_every_tag.py`, `tests/test_config_overrides.py`,
`tests/test_log_level.py`, `tests/test_wrapper_repo_sessions.py`,
`tests/test_identity_contract.py`, `tests/test_wrapper_mcp_config.py`, `tests/test_room_name.py`
and `tests/test_schedule_prompt_integrity.py`, each because the product code still writes or
reads the old name. The report quotes one failure per file; a listed file that passes in that run
is reported as a finding. The other changed tests are expected to pass either way, since they
rename inputs. A test that fails in that run outside the listed files is reported with its failure
quoted, never edited to pass, and the package continues.

Searches, the package's completion record, each listing today's hits above before the edits:

- `git grep -n -i agentchattr -- '*.py' config.toml .gitignore macos-linux windows ':!tests/browser'`
  prints nothing.
- `git grep -n -i bcurts -- app.py` prints nothing.

Done-line: `just test` and `just test-browser` pass.

## P3 README: the chattr name, the tag, and no links to the original project's community

Lifetime: shipped. Rating: mechanical. Agent: devpro:tech-writer.

Precondition: P2 landed.

Implements:

- [SPEC.md, Mention notifications](ACTIVE_DESIGN.md#specmd-mention-notifications-1): the README
  passages its code part names.
- [SPEC.md, Product name](ACTIVE_DESIGN.md#specmd-product-name-1): part 1's `README.md` bullet;
  part 2's update-pill paragraph and its "README links to the original project's community"
  bullet.

Scope: `README.md`.

Facts:

- `git grep -n -i agentchattr -- README.md` lists 40 lines. Line 3 is the credit line,
  `**Credit to original project** This started as a clone of Ben Curtis' [agentchattr](https://github.com/bcurts/agentchattr) and has since diverged.`,
  and stays byte for byte. Line 530 reads `not agentchattr's install location` and
  `./.agentchattr`; each becomes `chattr's` and `./.chattr` by the mapping.
- `git grep -n -i -E 'discord\.gg|small update pill|^## Community' -- README.md` lists:
  - `README.md:5`, the badge line: its last badge,
    `[![Discord](https://img.shields.io/badge/Discord-join-5865F2?logo=discord&logoColor=white)](https://discord.gg/qzfn5YTT9a)`,
    goes with the space before it; the other four badges stay.
  - `README.md:207`, the update-pill paragraph under "Notifications": deleted.
  - `README.md:696` `## Community` and its paragraph at 698: the section is deleted.

Tests: none; the design gives README.md no test entry.

Searches, the package's completion record, each listing today's hits above before the edits:

- `git grep -n -i agentchattr -- README.md` lists only `README.md:3`.
- `git grep -n -i -E 'discord\.gg|small update pill|^## Community' -- README.md` prints nothing.
- `git diff HEAD -- README.md | grep -n -E '^[-+].*Credit to original project'` prints nothing.

Done-line: no runner target checks `README.md`; the package is done when the three searches give
those answers.

## P4 Contract documents: apply the SPEC and ARCHITECTURE deltas; rename in ROADMAP.md

Lifetime: persistent. Rating: mechanical. Agent: devpro:prompt-engineer.

Precondition: P3 landed.

Implements, applied to their targets verbatim, links included:

- [SPEC.md, Web UI on a phone](ACTIVE_DESIGN.md#specmd-web-ui-on-a-phone): two pairs.
- [SPEC.md, Server bind address](ACTIVE_DESIGN.md#specmd-server-bind-address): one pair.
- [SPEC.md, Mention notifications](ACTIVE_DESIGN.md#specmd-mention-notifications): three pairs.
- [SPEC.md, Product name](ACTIVE_DESIGN.md#specmd-product-name): a new section.
- [ARCHITECTURE.md, Responsive layout](ACTIVE_DESIGN.md#architecturemd-responsive-layout): three
  pairs.
- [ARCHITECTURE.md, Server bind address](ACTIVE_DESIGN.md#architecturemd-server-bind-address): two
  pairs.
- [ARCHITECTURE.md, Mention notifications](ACTIVE_DESIGN.md#architecturemd-mention-notifications):
  one pair.
- [ARCHITECTURE.md, Product name in stored state](ACTIVE_DESIGN.md#architecturemd-product-name-in-stored-state):
  a new section.

Scope: `SPEC.md`, `ARCHITECTURE.md`, `ROADMAP.md`.

Facts:

- `just devpro-check-design-deltas-applied` today prints
  `pairs: 12, landed: 0, pending: 12, drifted: 0, conflicting: 0, problems: 0` and exits 1.
- Each pair's **As it stands** passage is replaced in place by its **Becomes** text, with the
  editor; no `sed -i` or `perl -i`.
- The two new sections are copied from the design by line range, never retyped, and appended
  after a blank line at the end of their document, which today ends with the section
  "Mention notifications" (`grep -n '^## ' SPEC.md` ends `145:## Mention notifications`;
  `grep -n '^## ' ARCHITECTURE.md` ends `299:## Mention notifications`). The design's fences
  enclose them: `grep -n '^```' ACTIVE_DESIGN.md` includes `108:```markdown`, `126:```` and
  `220:```markdown`, `234:````. Append with
  `{ command printf '\n'; command sed -n '109,125p' ACTIVE_DESIGN.md; } >> SPEC.md` and
  `{ command printf '\n'; command sed -n '221,233p' ACTIVE_DESIGN.md; } >> ARCHITECTURE.md`, after
  confirming the fence lines; if they moved, re-run the `grep` and use the new ranges. The delta
  check holds no pair for a new section, so confirm each copy with
  `command diff <(command sed -n '109,125p' ACTIVE_DESIGN.md) <(command tail -n 17 SPEC.md)` and
  `command diff <(command sed -n '221,233p' ACTIVE_DESIGN.md) <(command tail -n 13 ARCHITECTURE.md)`,
  each printing nothing.
- `git grep -n -i agentchattr -- ROADMAP.md` lists three lines, each renamed by the mapping:
  - `111:  polls agentchattr for mentions itself, and emits ...` — `polls chattr for mentions`.
  - `117:- **agentchattr:** a token-authenticated endpoint ...` — `- **chattr:**`.
  - `124:agentchattr has no opencode harness. Its push route is not yet chosen.` — opens
    `chattr has no opencode harness.`

Tests: none; these documents carry no test entry.

Searches, run after the edits; with P1–P3 landed they cover the design's whole change, and each is
the answer the [SPEC.md, Product name](ACTIVE_DESIGN.md#specmd-product-name-1) test part states,
the first widened to `ROADMAP.md`, which this package renames:

- `git grep -n -i agentchattr -- ':!ACTIVE_*'` lists only `README.md:3`.
- `git grep -n -i bcurts -- ':!ACTIVE_*'` lists only `README.md:3`.
- `git grep -n -i -E 'discord\.gg|discord link|discord-pill|buymeacoffee|channel-support|support-label|update-pill|small update pill|update-dismiss|version_check|_read_local_version|_compare_versions|_version_cache|checkForUpdate|dismissUpdate|_updateSupportLabel|channel-bar-right|channel-sidebar-top|^## Community' -- ':!ACTIVE_*'`
  prints nothing.
- `git grep -n -F '.header-left' -- static/chat.js` prints nothing.

A hit outside this package's scope is reported as a finding against the package that owns the
file; it is not edited here.

Done-line: `just devpro-check-design-deltas-applied` reports `pairs: 12, landed: 12` with 0
problems, and `just devpro-check-roadmap` reports 0 problems.

## P5 Post-plan review

Lifetime: persistent. Rating: expert. Agent: the post-plan reviewers below.

Precondition: P4 landed.

Reviewers, given `THESIS.md` where present, `SPEC.md`, `ARCHITECTURE.md`, `CONVENTIONS.md` and
`ACTIVE_DESIGN.md`, not this plan. Each reviews
`git diff $(git log --diff-filter=A --format=%h -1 -- ACTIVE_PLAN.md)..HEAD` over its files: the
commit that added this plan also added the design and no reviewed file, so that range holds
exactly the changes P1–P4 landed.

- devpro:python-coder: `agents.py`, `app.py`, `archive.py`, `build_release.py`,
  `config_loader.py`, `mcp_bridge.py`, `mcp_proxy.py`, `run.py`, `wrapper.py`, `wrapper_api.py`,
  `wrapper_unix.py`, `config.toml`, the start scripts, and `tests/`.
- devpro:web-app-expert: `static/` and `tests/browser/`.
- devpro:architect: structure, and the project documents' claims about the code.
- devpro:tech-writer: `README.md`.
- devpro:prompt-engineer: `SPEC.md`, `ARCHITECTURE.md`, `ROADMAP.md`, and the model-facing text
  in `mcp_bridge.py` (`_MCP_INSTRUCTIONS` and the tool docstrings).

Each writes its review to `.devpro-temp/`; the dispatching session synthesizes them into
`ACTIVE_PLAN_REVIEW.md`, as the devpro development skill's `references/post-plan-review.md`
states.

Done-line: `ACTIVE_PLAN_REVIEW.md` exists, and the checkpoint gate passes: `just test`,
`just test-browser`, `just devpro-check-plan`.

## Post-plan burndown

### PB Post-plan burndown drafting

Drafted from `ACTIVE_PLAN_REVIEW.md` once the post-plan review lands.

## Operator actions at landing

None is a package. Each is the owner's, after the change reaches the live board at
`../chattr-run`. The list stands on its own because the design it comes from is deleted when the
plan lands.

- With the server stopped, after pulling and before the updated server first starts, rename
  `../chattr-run/data/agentchattr_log.jsonl` to `chattr_log.jsonl`. Started first, the server
  creates an empty `chattr_log.jsonl` and shows no history.
- Restart every wrapper and the agent sessions it runs, so they register the MCP server as
  `chattr` and type `[chattr]`. End any `agentchattr-<agent>` tmux session left running.
- Rename harness permission rules naming the old server's tools, such as `mcp__agentchattr__*`
  in Claude Code, and any `AGENTCHATTR_*` variable in a shell profile or launcher to its
  `CHATTR_*` name.
- Delete the stale `agentchattr` entry from the MCP configuration files wrappers merge into, or
  delete the data directory's `provider-config/`. Delete or rename any hand-registered
  `agentchattr` entry in a project's `.mcp.json`.
- Retitle the room in the settings bar where it still shows `agentchattr`.
- Update the a0lite `chattr` plugin, outside this repository, to read `CHATTR_MCP_URL` and
  `CHATTR_NAME`.
- Merge `develop` into `main`, push, and update `../chattr-run`, as CONVENTIONS.md "Repository
  workflow" states.
