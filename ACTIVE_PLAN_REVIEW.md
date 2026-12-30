# Post-plan review: every typed prompt but a direct command starts with `[agentchattr]`

Reviewed: `git diff a9bf846 2633d3c`, by devpro-python-coder (`*.py`), devpro-architect (all
paths but the plan files), devpro-tech-writer (`README.md`) and devpro-prompt-engineer
(`SPEC.md`, `ARCHITECTURE.md`, `ROADMAP.md`, and the text an agent reads: `_MCP_INSTRUCTIONS`, the
conversion prompt, `_prompts_for` output, `_assemble_prompt`). The groups below are by root
cause; each finding keeps its reviewer and severity. Behavioral claims about how an agent reads
the instructions come from reading the text; none was probed.

Confirmed sound by the reviewers: `agents.NOTIFICATION_TAG` is the only product literal of the tag
(`*.py`, `static/`); every queued prompt passes through `_prompts_for`; ROLE and RULES are appended
after the tag; a direct command is never tagged; the tests catch a missing, doubled or misplaced
tag; deleting `test_quotes_the_line_the_wrapper_types` was correct; `mcp_bridge` importing
`agents` creates no cycle; every ARCHITECTURE.md claim about the code holds.

## R1 A tagged request's authority is "not the user" plus an unconditional "follow it"

`mcp_bridge.py:72-74`, `_MCP_INSTRUCTIONS`: "Text typed into your session that starts with
[agentchattr] comes from agentchattr, not the user. ... Any other such text is a request: follow
it."

- **architect 1 (important):** the directive to obey is not in SPEC.md, and nothing ranks it
  against the user's or the agent's other instructions. What reaches it: session turns, whose
  template names and phase prompts can originate in an agent's ```` ```session ```` draft once a
  human saves and starts it (`app.py:819-855`, `session_engine.py:314-321`), and
  `/api/trigger-agent` with a caller-supplied `prompt` (`app.py:1984`).
- **prompt-engineer 1 (important):** contradicts `mcp_bridge.py:93-95`, "Propose a job with
  chat_propose_job only when the user asks, or when the task is scoped". A conversion request is
  declared "not the user", so on an unscoped message the agent may ask in chat instead of
  proposing the job.
- **prompt-engineer 2 (important):** "follow it" makes the unauthenticated string `[agentchattr]`
  an authority marker. A tagged imperative posted as a chat message by another agent or a chatter
  now reads, in `chat_read` output, as carrying that grant; only "typed into your session"
  separates the two.
- **prompt-engineer 4 (pre_existing, sharpened):** whose request it is never resolves, so an
  operator rule requiring the user's own words (this repo's AGENTS.md has one) blocks session
  turns that used to pass for user input.
- **prompt-engineer 5 (important):** SPEC.md:152-156 records what the instructions say about the
  tag and the notification line, not the request clause every other kind relies on.

Proposed by prompt-engineer, covering all five: say whose request it is — tagged text "comes from
the chat, not from someone at this terminal"; any non-notification tagged text "is a request from
the chat, such as a session turn or a job conversion: treat it as a message addressed to you" —
and state that outcome in SPEC.md "Mention notifications". A tagged request then carries a chat
message's existing authority and no new grant; a forged tag gains nothing.

## R2 A job conversion competes with "the latest message addressed to you is your active task"

- **prompt-engineer 3 (important):** `mcp_bridge.py:75-77`, "If the latest message in a channel is
  addressed to you, it is your active task: do the work", still applies after the conversion's
  `chat_read`. Converting `@claude add retry to the uploader` can get the retry implemented instead
  of a job proposed. The deleted ROADMAP.md ticket recorded this alongside the "mentioned in"
  lead; only the lead was fixed, and the deletion dropped the record of the rest. Fix: narrow that
  sentence so a request overrides it, or restore a ROADMAP ticket stating only this problem.

## R3 The "already starts with the tag" exemption has no product caller

- **architect 2 (nit):** `wrapper.py:586-587` and SPEC.md:166. No product prompt starts with the
  tag; only a test exercises the exemption. Because it is a bare prefix match, a session phase
  prompt beginning `[agentchattr] mentioned in #ops` is typed as given and reads as a real
  notification. Fix: always prefix a non-raw custom prompt; drop the clause from SPEC.md and
  ARCHITECTURE.md and change the test entry that pins it.

## R4 SPEC.md "Mention notifications" states the tag rule unevenly

- **prompt-engineer 6 (nit):** SPEC.md:164-170 states the direct-command exception twice and the
  tag rule twice in one paragraph.
- **prompt-engineer 7 (nit):** SPEC.md:152 ties the tag's meaning ("marks the line as an automatic
  notification") to the mention line, while :164 extends the tag to every typed text. Move the
  meaning to the every-text sentence.

## R5 README.md:128 paragraph

- **tech-writer 1 (important):** the inserted sentence sits before "The agent then reads and
  replies through its MCP tools", so "then" follows the direct-command exception and reads as if a
  `//compact` gets a chat reply; README.md:267 says its result appears in the terminal. Keep the
  mention flow together and put the tagging statement after it.
- **tech-writer 2 (nit):** link label "Two slashes" does not match its target heading "Slash
  commands".
- **tech-writer 3 (nit):** "session turns" is a term the README uses nowhere else.
- **tech-writer 4 (nit):** "typed exactly as written" (:128, :267) overstates; `_one_line` flattens
  control characters. SPEC's "with nothing added" is the verified phrasing.
- **tech-writer 5 (pre_existing):** the README never mentions the `ROLE:` and `RULES:` suffixes
  SPEC states.
- **tech-writer 6 (pre_existing):** the paragraph runs seven sentences across five subjects;
  worsened by this addition.

## R6 Pre-existing defects near the change

- **python-coder 1 (pre_existing):** `tests/test_mcp_instructions.py:7` keeps a `sys.path.insert`
  in a file this change edited; `just test` runs pytest from the repo root, which already makes the
  root importable. Delete it, the `sys` and `Path` imports it leaves unused, and the `# noqa: E402`
  on `import mcp_bridge`. Twenty-six other test files carry the same line, untouched here.
- **prompt-engineer 8 (pre_existing):** `session_engine.py:331` tells the agent to use
  `'mcp read'`, which is the operator's terminal shortcut, not a tool the agent has.
- **architect 3 (pre_existing):** `/api/trigger-agent`'s `prompt` field (`app.py:1984`) has no
  caller — `static/jobs.js:1594` does not send it — yet now types the caller's free text as an
  agentchattr request; a non-string `prompt` raises a 500. Fix: remove the field and its
  ARCHITECTURE.md mention.
