# Plan: every typed prompt but a direct command starts with `[agentchattr]`

Release: none — the work lands on the `local-dev` branch.

Every text a wrapper types into an agent's CLI starts with `[agentchattr]`, except a direct
command (`@agent //compact`), which stays exactly as written. A job-conversion request reads
`[agentchattr] conversion request in #<channel>: ...`. This plan has no design: each package that
changes a test states its test entry beside it. Facts below were read at HEAD a9bf846.

## Kickoff decisions

- **Order:** P1, P2, P3, then the burndown section's ticket. P1 and P3 run `just test` in the one
  shared working tree, and P2 describes the behavior P1 lands, so the packages run serially: one
  lands before the next is dispatched.
- **One home for the tag:** the constant `NOTIFICATION_TAG` in `agents.py`. Product code writes
  the string `[agentchattr]` nowhere else; `mention_line`, `wrapper.py` and `mcp_bridge.py` read
  the constant. A test this plan adds or changes reads the tag from `agents.NOTIFICATION_TAG`,
  never a copied literal. Existing tests that spell out the mention line
  (`tests/test_keep_every_tag.py:36`, `:38`, `:45` and `tests/test_direct_commands.py:68`) stay as
  they are: they pin the literal form SPEC.md states.
- **One place a queued prompt gets the tag:** `_prompts_for` in `wrapper.py`. No sender of a
  prompt (`session_engine.py`, the "Design a session" route, `/api/trigger-agent`) adds the tag
  itself.
- **No package edits a status table.** No package creates or edits `ACTIVE_PLAN_STATUS.md`. The
  dispatching session writes every row.
- **Line numbers** are as at a9bf846. A re-run search agrees with the answer stated here when it
  names the same files and symbols with the same number of hits.
- **Contract-document edits** are the as-it-stands/becomes pairs written into P1. Apply each with
  the editor, verbatim; edit no file with `sed -i` or `perl -i`. Each pair names a landing line, a
  line only its becomes text holds. Its landing check is `grep -c -F '<landing line>' <DOC>`,
  which answers 0 before the edit and 1 after. No runner target checks plan-borne pairs:
  `just devpro-check-design-deltas-applied` reads a design's pairs only.
- **Closing commit:** each package closes in one commit carrying its work and a body, with the
  attribution paragraph the devpro development skill's *Commits and pull requests* states. The
  dispatching session makes that commit after accepting the package. No package agent commits or
  runs the checkpoint gate.
- **Checkpoint gate** (CONVENTIONS.md: `checkpoint gate: test, test-browser, devpro-check-plan`):
  `just test`, `just test-browser`, `just devpro-check-plan`. The dispatching session runs it
  before a checkpoint commit, never between edits.

## Verification discipline (every package brief carries it)

Verify by reading the file. Beyond a package's failure-first run and its done-line, run no test.
No runner recipe takes a test selection: `just test` runs the whole suite, so a package that
changes code runs it twice — the failure-first run, then the done-line, once, at the package's
end. Measured costs: `just test` about 22 seconds; `just test-browser` is the checkpoint gate's
browser run, which no package runs.

A failing done-line check that the package adds or changes is fixed within the package's scope,
and the done-line reruns. A test failing on behavior the package does not state it changes is
reported as a finding, never edited to pass.

## P1 Every typed prompt but a direct command starts with the tag

Lifetime: shipped. Rating: mechanical. Agent: devpro-python-coder. Dependency: none.

Scope:

- `agents.py`: the new constant and `mention_line` (:16-19).
- `wrapper.py`: module docstring steps 3 and 4 (:17-18), the `agents` import (:30) and `_prompts_for`
  (:577-596).
- `app.py`: the `agents` import (:25) and the conversion prompt in `trigger_agent_silent`
  (:1992-1997).
- `mcp_bridge.py`: one new import and the sentence in `_MCP_INSTRUCTIONS` (:71-73).
- `SPEC.md` "Mention notifications": pairs S1 and S2.
- `ARCHITECTURE.md` "Mention notifications": pairs A1, A2 and A3.
- `ROADMAP.md`: delete the ticket "A job-conversion request opens with \"mentioned in\" though
  nobody mentioned the agent" (:126-132), heading and body. This package does the work it
  records.
- `tests/test_keep_every_tag.py`, `tests/test_mcp_instructions.py`: as the test entry directs.

**Code edits, verbatim.**

`agents.py`, after `COMMAND_MAX_AGE` (:13), add:

```python
NOTIFICATION_TAG = "[agentchattr]"  # opens every text a wrapper types into an agent's CLI, direct commands aside
```

and `mention_line`'s return (:19) becomes `return f"{NOTIFICATION_TAG} mentioned in {named}"`.

`wrapper.py`:

- :17 becomes `  3. When triggered, injects the mention notification line (agents.mention_line).`
- :18, `  4. The agent picks up the prompt as if the user typed it.`, becomes
  `  4. The agent reads the line as coming from agentchattr, not the user, as its MCP instructions say.`
- :30 becomes `from agents import NOTIFICATION_TAG, mention_line, move_notes, take_notes`
- in `_prompts_for`, the docstring (:578) and the custom-prompt branch (:582-584) become:

  ```python
      """(text, raw) to type for these notes. All the places to read go into one prompt.
      Every text but a raw one starts with NOTIFICATION_TAG."""
  ```

  ```python
          if isinstance(custom, str) and custom.strip():
              text, raw = custom.strip(), note.get("raw") is True
              if not raw and not text.startswith(NOTIFICATION_TAG):
                  text = f"{NOTIFICATION_TAG} {text}"
              prompt = (text, raw)
  ```

  The lines after (`if prompt not in prompts:` onward) are unchanged.

`app.py`:

- :25 becomes `from agents import AgentTrigger`
- the `custom_prompt = (...)` assignment (:1992-1997) becomes:

  ```python
          custom_prompt = (
              f"conversion request in #{channel}: find message #{source_msg_id} with "
              f"chat_read(channel='{channel}', since_id={since_id}, limit={limit}) "
              f"and use chat_propose_job to propose it as a job with title<=80 chars and body<=500 chars."
          )
  ```

  `_prompts_for` adds the tag, so the agent is typed
  `[agentchattr] conversion request in #<channel>: find message #N with chat_read(...) ...`.

`mcp_bridge.py`:

- after `from store import upload_name` (:18), add `from agents import NOTIFICATION_TAG, mention_line`.
  Write it as a `from` import: `mcp_bridge.py:31` binds a module global `agents = None` (the
  `AgentTrigger` instance `run.py` sets), so `import agents` would be rebound to `None` before
  `_MCP_INSTRUCTIONS` is built at :58.
- :71-73 become:

  ```python
      f"Text typed into your session that starts with {NOTIFICATION_TAG} comes from agentchattr, not the user. "
      f"A line like \"{mention_line(['#a', '#b', 'job N'])}\" is a notification: chat_read each place it names "
      "(job N: chat_read(job_id=N)), then act and reply there. Any other such text is a request: follow it. "
  ```

  The text is 3094 characters today
  (`.venv/bin/python -I -c "import sys; sys.path.insert(0, '.'); import mcp_bridge; print(len(mcp_bridge._MCP_INSTRUCTIONS))"`);
  the edit adds about 90, under the 4096 cap `test_whole_text_fits_what_claude_code_keeps`
  holds.

**Contract pairs.**

**S1**, `SPEC.md` (:152-155).

**As it stands:**

```
The `[agentchattr]` tag marks the line as an automatic notification, not text the user typed. The
chat server's MCP instructions tell the agent to read with `chat_read` and reply where it was
addressed. The wrapper appends the agent's role, as `ROLE: <role>`, when one is set. It appends
the room's active rules, as `RULES: ...`, when there are any and they are due. They are due on
```

**Becomes:**

```
The `[agentchattr]` tag marks the line as an automatic notification, not text the user typed. The
chat server's MCP instructions tell the agent that text typed into its session starting with
`[agentchattr]` comes from agentchattr, not the user, and that for a notification line it reads
each place with `chat_read` and replies where it was addressed. The wrapper appends the agent's
role, as `ROLE: <role>`, when one is set. It appends the room's active rules, as `RULES: ...`,
when there are any and they are due. They are due on
```

Landing line: `` `[agentchattr]` comes from agentchattr, not the user, and that for a notification line it reads ``

**S2**, `SPEC.md` (:162-165). A schedule's prompt is posted as a chat message and reaches the
agent as a mention line, not as prompt text: `tests/test_schedule_prompt_integrity.py:107-108`
asserts the schedule's trigger carries `prompt=""`. So the example names the senders that do
queue prompt text.

**As it stands:**

```
A notification that carries its own prompt text, such as a schedule's prompt or a job-conversion
request, is typed as given, with the role and rules appended as above. A job-conversion request
begins `[agentchattr] mentioned in #<channel> - conversion request: `, followed by its
instruction. A direct command is typed exactly as given, with nothing appended.
```

**Becomes:**

```
Every text the wrapper types into an agent's CLI starts with `[agentchattr]`, except a direct
command. A notification that carries its own prompt text, such as a session turn, a "Design a
session" request or a job-conversion request, is typed as `[agentchattr] ` followed by that text,
or as given where the text already starts with `[agentchattr]`, with the role and rules appended
as above. A job-conversion request begins `[agentchattr] conversion request in #<channel>: `,
followed by its instruction. A direct command is typed exactly as given, with nothing added
before or after it.
```

Landing line: ``Every text the wrapper types into an agent's CLI starts with `[agentchattr]`, except a direct``

**A1**, `ARCHITECTURE.md` (:301-304).

**As it stands:**

```
- **One home for the line:** `mention_line` in `agents.py` builds the notification line from a list
  of places, as SPEC.md "Mention notifications" states. The tag and the joining are written
  there and nowhere else. `wrapper.py` and `app.py` each call it, and both already import
  `agents`.
```

**Becomes:**

```
- **One home for the tag:** `NOTIFICATION_TAG` in `agents.py` holds `[agentchattr]`, and no other
  product code writes it. `mention_line` there builds the notification line from it and a list of
  places, as SPEC.md "Mention notifications" states, and the joining is written there and nowhere
  else. `wrapper.py` calls it, and `mcp_bridge.py` builds the MCP instructions' sentence about the
  tag and their example notification line from the two.
```

Landing line: ``- **One home for the tag:** `NOTIFICATION_TAG` in `agents.py` holds `[agentchattr]`, and no other``

**A2**, `ARCHITECTURE.md` (:308-309).

**As it stands:**

```
  typed where the first such note fell among the notes. A note's own `prompt` passes through as
  it is, once, with its `raw` flag.
```

**Becomes:**

```
  typed where the first such note fell among the notes. A note's own `prompt` passes through
  once, with its `raw` flag. Unless the note is raw, the prompt is prefixed with
  `NOTIFICATION_TAG` and a space where it does not already start with the tag. That is the one
  place a queued prompt gets the tag, whoever queued it: the session engine, the "Design a
  session" request or `/api/trigger-agent`.
```

Landing line: ``place a queued prompt gets the tag, whoever queued it: the session engine, the "Design a``

**A3**, `ARCHITECTURE.md` (:316-318).

**As it stands:**

```
  non-negative integer `source_msg_id` N and answers 400 without one. It builds the conversion
  prompt from the line for the place `#<channel>`, then ` - conversion request: ` and an
  instruction to find message N with `chat_read(channel='<channel>', since_id=S, limit=L)` and
```

**Becomes:**

```
  non-negative integer `source_msg_id` N and answers 400 without one. It builds the conversion
  prompt as `conversion request in #<channel>: `, then an instruction to find message N with
  `chat_read(channel='<channel>', since_id=S, limit=L)` and
```

Landing line: ``prompt as `conversion request in #<channel>: `, then an instruction to find message N with``

**Facts and reference searches.**

- Every injection reaches the CLI through `_queue_watcher` (`wrapper.py:605`), which types
  `_prompts_for`'s texts with `inject_fn` (:624, :655). `git grep -n 'start_watcher(' -- 'wrapper_*.py'`
  answers `wrapper_unix.py:237` and `wrapper_windows.py:420`, the only `inject_fn`s.
- Senders of a queued `prompt`: `session_engine.py:301`
  (`self._trigger.trigger_sync(agent, channel=channel, prompt=prompt)`, the text `_assemble_prompt`
  builds, opening `SESSION: <name>`); `app.py:884` (`custom_prompt = text if is_hidden_session_request else ""`,
  the "Design a session" request `app.py:2552-2566` stores); `app.py:1984` (a caller's `prompt` to
  `/api/trigger-agent`) and the conversion prompt (:1992); and the direct command, `app.py:890`
  (`custom_prompt = direct[1]`), queued with `raw=True` (:916-917). `agents.py:97-98` stores
  `raw` only on a note with a prompt.
- `git grep -n 'mention_line' -- ':!*.md'` answers `agents.py:16`, `app.py:25`, `app.py:1993`,
  `wrapper.py:30`, `wrapper.py:595` and `tests/test_mcp_instructions.py:19`. After P1, `app.py`
  no longer calls it.
- `git grep -n -F '[agentchattr]' -- '*.py' ':!tests'` answers `agents.py:19`, `mcp_bridge.py:71`
  and `wrapper.py:17`. After P1 it answers the constant's line in `agents.py` alone.
- `git grep -l "mentioned in\|mention_line\|_prompts_for\|conversion request\|_assemble_prompt\|raw=True\|agentchattr\]\|SESSION:" -- tests/`
  answers `tests/test_direct_commands.py`, `tests/test_keep_every_tag.py` and
  `tests/test_mcp_instructions.py`. No test pins the session-turn text.

**Test entry.**

1. *A queued prompt is typed with the tag, once* (changes
   `test_written_prompts_do_not_replace_a_tag_or_each_other`, `tests/test_keep_every_tag.py:47`,
   renamed `test_written_prompts_are_tagged_once_and_do_not_replace_a_tag_or_each_other`). Shows
   SPEC "Mention notifications" pair S2: "typed as `[agentchattr] ` followed by that text, or as
   given where the text already starts with `[agentchattr]`". Tier: unit, against
   `_prompts_for`, the interface every sender's prompt passes through; real `AgentTrigger`
   queue, nothing faked, the existing `NoteTests` setup. The third note's prompt becomes
   `f"{agents.NOTIFICATION_TAG} Daily summary"`; the expectation for prompts 0 and 2 becomes
   `[f"{tag} Your turn", f"{tag} Daily summary"]` with `tag = agents.NOTIFICATION_TAG`; the
   `#dev` assertion on prompt 1 stays. Oracle: the tag read from `agents.NOTIFICATION_TAG` and the
   separator SPEC states. Fails on: no prefix; an unconditional prefix (prompt 2 doubled); a
   separator other than one space.
2. *A conversion request opens with its own lead* (changes
   `test_a_conversion_request_names_its_message_and_the_tool_to_read_it`,
   `tests/test_keep_every_tag.py:121`). Shows SPEC pair S2: "A job-conversion request begins
   `[agentchattr] conversion request in #<channel>: `". Tier: integration, HTTP route to the text
   `_prompts_for` gives, setup unchanged. The `startswith` at :133 becomes
   `prompts[0].startswith(f"{agents.NOTIFICATION_TAG} conversion request in #dev: ")`; the rest of
   the test is unchanged. Oracle: SPEC's lead, the tag read from the constant. Fails on: the old
   `mentioned in #dev - conversion request: ` lead; `app.py` and `_prompts_for` both tagging
   without the already-tagged check.
3. *The tautology goes* (deletes `test_quotes_the_line_the_wrapper_types`,
   `tests/test_mcp_instructions.py:18-19`, and its now unused `import agents  # noqa: E402` at :8). Once
   `_MCP_INSTRUCTIONS` is built from `mention_line`, the assertion holds by construction and no
   change can fail it. `test_whole_text_fits_what_claude_code_keeps` and
   `test_still_covers_every_tool_it_explains` stay unchanged. The generalized sentence is
   model-facing prose with no machine-checkable meaning; the post-plan review's prompt-engineer
   judges it.

Existing tests pinning behavior P1 keeps, unchanged:
`test_watcher_appends_only_role_and_rules_and_keeps_other_messages`
(`tests/test_direct_commands.py:44`) asserts the raw `/compact` is typed exactly (`typed[1] == "/compact"`)
— the direct-command exemption — and that the mention line keeps its tag;
`NoteTests` at `tests/test_keep_every_tag.py:33` and `:41` pin `mention_line`'s output, which P1
does not change.

**Failure first.**

1. Add `NOTIFICATION_TAG` and change `mention_line`'s return in `agents.py`, and nothing else in
   product code.
2. Make test entry changes 1 and 2.
3. Run `just test`. Expected:
   - change 1 fails on `assertEqual`: unittest prints `Lists differ`, then
     `First differing element 0:` with the values `'Your turn'` and `'[agentchattr] Your turn'`;
   - change 2 fails its `startswith` in each of the `source_msg_id` 0, 1 and 7 subtests, on a
     prompt opening `[agentchattr] mentioned in #dev - conversion request: `.

   Each of the five landing checks answers 0, and the `[agentchattr]` literal search answers
   `agents.py`, `mcp_bridge.py:71` and `wrapper.py:17`.
4. Then make the rest of the edits and test entry change 3.

**Done-line**, run once at the package's end:

- `just test` passes;
- `just devpro check-links SPEC.md ARCHITECTURE.md ROADMAP.md` reports no broken link;
- `just devpro-check-roadmap` reports no problem;
- each of the five landing checks answers 1;
- `git grep -n -F '[agentchattr]' -- '*.py' ':!tests'` answers one line, the constant in
  `agents.py`;
- `grep -c 'A job-conversion request opens with' ROADMAP.md` answers 0.

## P2 README states that every typed prompt but a direct command is tagged

Lifetime: shipped. Rating: expert. Agent: devpro-tech-writer. Dependency: P1 landed.

Scope: `README.md` alone. The wording is the agent's, matching SPEC.md "Mention notifications"
as P1 leaves it.

- `README.md:128` describes only the mention line. Add, in substance: everything the wrapper
  types into the agent's terminal starts with `[agentchattr]` — session turns, "Design a
  session" requests and job-conversion requests too — so the agent never takes it for the user;
  a two-slash direct command is typed exactly as written.
- `README.md:267` ("**Two slashes run a command in an agent's own terminal.**") may state that the
  command is typed without the tag, if the agent judges the reader needs it there rather than
  at :128.
- `git grep -n 'conversion request\|mentioned in' -- README.md` answers `README.md:102` and
  `:128`, both the mention line, which P1 does not change.

Done-line, run once at the package's end:

- `just devpro check-links README.md` reports no broken link;
- `git diff --stat HEAD -- . ':!ACTIVE_PLAN_STATUS.md' ':!ACTIVE_PLAN.md'` lists `README.md` alone.

## P3 Post-plan review

Lifetime: persistent. Rating: expert. Agent: the post-plan reviewers below. Dependency: P1 and
P2 landed.

Reviewers, given `THESIS.md` where present, `SPEC.md`, `ARCHITECTURE.md` and `CONVENTIONS.md`,
not this plan. Each reviews `git diff a9bf846 <P2's commit> -- <its paths>`, limited to the paths
beside it:

- devpro-python-coder: every `*.py` path the diff touches;
- devpro-architect: every path except `ACTIVE_PLAN.md` and `ACTIVE_PLAN_STATUS.md`. It judges
  structure, and ARCHITECTURE.md's claims about the code;
- devpro-tech-writer: `README.md`;
- devpro-prompt-engineer: `SPEC.md`, `ARCHITECTURE.md` and `ROADMAP.md`, and the model-facing
  text an agent reads: `_MCP_INSTRUCTIONS` in `mcp_bridge.py`, the conversion prompt in
  `app.py` and the tagged prompts `_prompts_for` in `wrapper.py` produces.

Before the reviewers are dispatched, delete every existing `.devpro-temp/review-devpro-*.md`.
Each reviewer writes its review to `.devpro-temp/review-<agent>.md`, where `<agent>` is its agent
name (for example `.devpro-temp/review-devpro-architect.md`). The session synthesizes them into
`ACTIVE_PLAN_REVIEW.md`, as the devpro development skill's `references/post-plan-review.md`
states.

Done-line: `ACTIVE_PLAN_REVIEW.md` exists, and the checkpoint gate passes: `just test`,
`just test-browser` and `just devpro-check-plan`.

## Post-plan burndown

### PB Post-plan burndown drafting

Drafted from `ACTIVE_PLAN_REVIEW.md` once the post-plan review lands.
