# Post-plan review: the chattr changeover

Reviewers: devpro:python-coder, devpro:web-app-expert, devpro:architect, devpro:tech-writer,
devpro:prompt-engineer, each over `git diff 428e33a..HEAD` (P1–P4) for its files, given the project
documents and `ACTIVE_DESIGN.md`. No reviewer found a Critical defect.

Confirmed by more than one reviewer:

- The design's completion searches give their stated answers at f5c9945. `agentchattr` and
  `bcurts` appear only on `README.md:3`, which is byte-identical to 428e33a. The removal-term search
  and `.header-left` in `static/chat.js` print nothing.
- No interface link to the original project remains.
- The release check is gone from `app.py`, and nothing it used is left.
- The `[chattr]` tag has one home, `NOTIFICATION_TAG` in `agents.py`, and `mcp_bridge.py` builds its
  instructions from it.
- README commands, variables, MCP keys, tmux session names and launcher names match the code.
- Every changed static file has its `?v=` raised.

## Findings, grouped by root cause

### R1. "Product name in stored state" claims more than the code holds

- `ARCHITECTURE.md:329`: "Every name the code gives to state that outlives a run begins with
  `chattr`". The data directory's `settings.json`, `hats.json`, `roles.json`, `rules.json`,
  `jobs.json` and `registry.json` (`app.py:78–401`) do not carry the product name. A reader adds
  `chattr_` to new files, or renames these without a migration. Reword the sentence so it claims
  only names that carry the product name. (prompt-engineer 1, architect W1)
- `ARCHITECTURE.md:331`: every localStorage key is prefixed `chattr-`. But `static/chat.js:4921`
  and `:4935` use the key `help_seen`, which never carried the old prefix, so the design's key list
  missed it. Rename it to `chattr-help-seen` and raise `chat.js?v=`. (web W1, architect W1)

### R2. A renamed value with more than one home

- MCP server name: `wrapper.py:34` `SERVER_NAME` and `mcp_bridge.py:953` `FastMCP("chattr")`, with
  no test comparing them. Both modules already import from `agents.py`, so one constant there
  covers both. (python W1, architect W3, prompt-engineer note)
- Default room title: `app.py:53` and the empty-title fallback at `app.py:1408`. Make it one module
  constant. (python W2, architect W2)
- localStorage keys written as repeated literals: `'chattr-channel'` appears 7 times across
  `static/chat.js` and `static/channels.js`, and two other keys repeat the same way. Other keys in
  those files already have one constant each. (architect W5)

### R3. Code and markup left serving nothing

- `wrapper_unix.py:211`: the fallback session name `f"chattr-{agent}"` never runs, because its only
  caller always passes `session_name` (`wrapper.py:1013–1014`). Make `session_name` required and
  delete the fallback. (python W3, architect W4)
- `.channel-bar-left-spacer` (`static/index.html:161`, `static/style.css:1170–1172`) balanced the
  removed `.channel-bar-right`, and has been `display: none` since 0bb6ce5. Delete it and raise
  `style.css?v=`. (web W2, architect N1)
- `static/chat.js:3040–3041`, in `setupScroll`: the comment "Support button label collapses via
  CSS overflow…" describes the deleted support link. Delete it. (web W3)

### R4. Prose the mechanical rename left awkward or ambiguous

- `README.md:319` and `:681` open sentences with a lowercase "chattr". Replacements: "This design
  keeps coordination lightweight:" and "The server is designed for **localhost use only** and
  includes several protections:". (tech-writer)
- `ROADMAP.md:117`: the bullet "**chattr:**" (the server's mentions endpoint) now reads as the
  a0lite `chattr` plugin named at line 114. Replace it with "**The chattr server:**".
  (prompt-engineer 2)

## Not caused by this change

- `app.py:346–350` keeps the fallback that opens an older `room_log.jsonl` when the configured log
  is absent. `agentchattr_log.jsonl`, the name existing installs have, gets no fallback: the design
  renames it outright and hands the live board a manual rename step. Neither the live board's data
  directory nor this checkout's has a `room_log.jsonl`. (python N5, architect N3)
- `run.py:16` uses `sys.path.insert`. (python N4)
- README.md lacks the Requirements, Quick Start Guide and Third Party Acknowledgments sections that
  the README conventions require. (tech-writer)
- ROADMAP.md was renamed although the design left it to the plan. The plan carried it, so this is
  expected. (architect N2, prompt-engineer note)
