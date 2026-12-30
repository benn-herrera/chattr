# Post-plan review: chosen agent names, opt-in restart, tagged mention line

Synthesized from five reviews of `git diff a616032 f7c01fa`. The reviewers were
devpro-python-coder (`*.py`), devpro-architect (every path), devpro-web-app-expert (`static/`,
`tests/browser/`), devpro-tech-writer (`README.md`) and devpro-prompt-engineer (`SPEC.md`,
`ARCHITECTURE.md`, `ROADMAP.md` and the model-facing text). No reviewer found a Critical issue.

Findings are grouped by root cause. Each lists where it lives and what fixes it.

## R1. Nothing tells the agent what the notification line means

- **What is wrong:**
  - SPEC.md "Mention notifications" says the MCP instructions tell the agent to read with
    `chat_read` and reply where it was addressed. `_MCP_INSTRUCTIONS` in `mcp_bridge.py` carries
    only the reply half.
  - Nothing in the instructions names the `[agentchattr]` line or says to read each place it names.
  - The Jobs paragraph is cued on "When triggered with job_id=N", but the line now says `job N`.
    An agent may read a channel instead of `chat_read(job_id=N)` and reply in the channel.
- **Fix:** one sentence in the "Always respond in chat" paragraph of `_MCP_INSTRUCTIONS`: "A line
  `[agentchattr] mentioned in #a, #b and job N` in your session is an automatic notification, not
  the user: chat_read each place it names (job N: chat_read(job_id=N)), then act and reply there."
  The Jobs paragraph's cue becomes "A notification naming `job N` means job_id=N:". The text must
  stay under the 4096-character cap, which `tests/test_mcp_instructions.py` checks.

## R2. The job-conversion prompt points at things the agent cannot see

- **Wording (waiting for the owner):** the prompt opens "`[agentchattr] mentioned in #ch`", but
  nobody mentioned the agent. The proposal is `[agentchattr] conversion request in #ch: …`. This
  changes wording the user approved, so it is the user's call.
- **Dangling references** (in `trigger_agent_silent` in `app.py`, and in `static/jobs.js`):
  - "use chat history to find message #N" names no tool or argument.
  - The `message` field is queued but never typed, so the second branch's "the referenced message"
    points at nothing.
  - `static/jobs.js` sends `source_msg_id` 0 when it has no id. The second branch is unreachable
    from the page, and the first branch can say "find message #0".

## R3. Sleep recovery and impersonation, with chosen names

- **A chosen name evicts a sleeping plain agent.** It does so although it did not take that agent's
  name (`registry.py:202-233`).
  - `register(base, name=…)` takes the lowest slot no live instance holds, then evicts any
    reclaimable instance on that slot. A sleeping `claude` comes back as `claude-2`. The probe is
    `.devpro-temp/p7probe/sleep_probe.py`.
  - This breaks SPEC.md "Agent identity", Sleep and recovery, which says the agent gets its name
    back "unless a wrapper launched meanwhile took that name".
  - ARCHITECTURE.md "Agent names", Reclaimable identities, describes the eviction ("or the slot it
    takes"). SPEC.md states the outcome, so it governs.
  - **Fix:** a chosen-name registration skips slots held by reclaimable instances, and
    ARCHITECTURE.md drops "or the slot it takes". Add a registry test: register plain, deregister
    reclaimable, register a chosen name; the old token still resolves to `claude`.
- **A chosen name outside its family's prefix loses protection.** It applies to a name like
  `reviewer` while its agent is reclaimable, or after it deregisters.
  - `is_agent_family` (`registry.py:485-498`) recognises only live instances, numbered forms and
    `<family>-` prefixes.
  - So a caller with no token can post as that name, through `mcp_bridge.py:150-155` and `:214`,
    and heartbeat it (`app.py:2341`).
  - **Fix:** `is_agent_family` also recognises names in `_reclaimable`, plus names the registry has
    issued since it loaded. ARCHITECTURE.md "Agent names" states what it recognises.
- **SPEC gap:** SPEC.md "Chosen names" leaves open which name a 409 re-registration asks for after
  a person renamed the agent from the page. The code asks for the launch name
  (`wrapper.py:491-510`).
  - **Fix:** SPEC.md states that re-registration asks for the launch name, which matches the
    design's intent and the shipped code.

## R4. The wrapper exits without deregistering on its early checks

- **What is wrong:**
  - `wrapper.py` registers, then exits without deregistering at the unknown-`mcp_inject` check
    (`:728-731`), the proxy-start failure (`:750-752`) and the command-not-on-PATH check
    (`:817-821`).
  - So with `--name`, an immediate relaunch is refused its own name for about 15 seconds.
  - SPEC.md "Agent wrapper lifetime" says the wrapper deregisters when it stops.
- **Test 7 depends on the leak:** `test_the_wrapper_registers_under_its_chosen_name`
  (`tests/test_chosen_name.py`) asserts the server still holds the name after the wrapper exited.
- **Fix:**
  - Route those exits through deregistration, or move the checks ahead of registration.
  - Test 7 asserts the wrapper's `Registered as: claude-chattr` output, and that the registry is
    empty after exit.
  - The wrapper subprocess tests must still never reach `run_agent`.

## R5. Boundary checks and stale text in the shipped code

1. `/api/register` answers 500 for a non-string `name` (`app.py:2258`, which reaches
   `registry.py:647`). It should answer 400.
2. The refusal for an empty derived name shows a Python repr (`app.py:1155`). Use
   `'{text.strip()}'`.
3. Three comments still say the rename chain feeds the heartbeat: `registry.py:41`, `:370` and
   `:408`. Its only reader is sender resolution at `mcp_bridge.py:150`.
4. The `_reregistration` docstring describes the function it returns, not itself
   (`wrapper.py:491-496`).
5. A duplicate assertion: `assertIn("Be kind", …)` after `endswith("Be kind")` in
   `tests/test_direct_commands.py`.
6. ARCHITECTURE.md describes `mention_line` and `_reregistration` without naming them. Its "Typing"
   bullet runs to 143 columns.
7. A second definition of the family display label: `app.py:1195` builds `base_colors` labels with
   `cfg.get("label", name)`, in lowercase, while `RuntimeRegistry._label` capitalizes.
8. The naming modal and the pill popover pre-fill the display label, not the name
   (`static/chat.js:1771-1772`, `:1839`). A configured label such as `Gemini CLI` would rename the
   agent on an unedited confirm.

## R6. A fixed 11-second sleep in the unit suite

- **Where:** test 9 (`tests/test_chosen_name.py:224`) sleeps 11 s inside `just test`, to span two
  heartbeats.
- **Fix:** drive the `_reregistration` closure directly for the refusal-printed-once and
  re-request checks. The subprocess run then only has to cover the launch path.

## R7. README.md stale or incomplete against SPEC.md

- **:179, the `--name` bullet:**
  - It sits under the launcher text, but the launchers pass no `--name`.
  - It omits "begins and ends with a letter or digit".
  - It omits that an immediate relaunch after an unclean exit is refused for about 15 s.
  - It omits that the refusal covers every configured family.
  - It omits that `wrapper_api.py` also takes `--name`.
- **:178:** "same default name back" is stale against the lowest-free-number and renumbering rules.
- **:183:** renaming from the pill omits the normalization and the refusal.
- **:63 and :421:** omit that after a detach the wrapper keeps running and exits with the CLI,
  whatever `--restart` is set to, and that a restart pauses briefly and keeps the same name.
- **:628:** the `registry.py` row omits chosen-name validation and display labels.
- **:7:** says the server injects the prompt; the wrapper types it.
- **:128:** add the format example `#a, #b and job 12`, and trim the last sentence.

The tech-writer review's suggested wording for each is in `.devpro-temp/review-devpro-tech-writer.md`.

## Not for this plan's burndown

These are outside the shipped change or would change its design. They are recorded so a later
reader does not raise them again:

- The page closes the rename popover before the server answers, so a refused rename loses what was
  typed. Keeping it open until the answer arrives would be a design change; SPEC.md is met.
- `showToast` (`static/chat.js:2455`) sets no `role` or `aria-live`. This predates the change.
- The justfile has no lint or type-check recipe, and no Python floor is declared.
- `tests/browser/pill_rename.py` runs in desktop Chromium only, as the design directs.
- `just devpro-check-design-deltas-applied` cannot check whole-section entries. This is a gap in
  the devpro tooling.
