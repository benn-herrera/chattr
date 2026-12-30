# Chosen agent names: `--name` replaces `--label`

A person who launches an agent wrapper with `--name=<name>` gets an agent known by exactly that
name everywhere the room records or shows it. That covers the sender stored on its messages, its
message bubbles, the @mention that reaches it, its status indicator, the identity its chat tools act
as, and its wrapper's console. The name holds from the agent's first registration through every
re-registration, and no server-assigned name appears in between. A name the server cannot grant
stops the wrapper with a message saying why; the agent never runs under a different name. No path,
from the command line or the web page, shows an agent under display text its message history
does not record. `--label` is removed. A wrapper whose agent CLI exits now exits with it, unless
the person launched it with `--restart`, which replaces `--no-restart`. A mention reaches an
agent as one short line tagged `[agentchattr]`, with no identity hint.

The preceding is a summary of the detailed design below. Summaries are unavoidably lossy. The summary text is not to be consistency checked. The design is authoritative.

## SPEC delta

### SPEC.md, section "Agent identity"

This section is new, appended to SPEC.md after the section "Server bind address". Its whole text:

```markdown
## Agent identity

An agent's family is the kind of agent its wrapper is launched for, named by the wrapper's first
argument and configured under `[agents.<family>]` in `config.toml`, as `claude`. A wrapper
registers its agent with the server when it starts, which puts the agent in the room, and
deregisters it when it stops, which takes it out. An agent's chat tools are the MCP tools it
posts and reads through, such as `chat_send`.

Each agent in the room has one name. Every message the agent posts records it as the sender, its
message bubbles show it, an @mention reaches the agent by it, the agent's chat tools act as it,
and the agent's wrapper reports it in its console. The agent's status indicator in the header
shows the name too, with one exception. A name of the server-assigned form, the family's name
alone or followed by a hyphen and a number, shows the family's display name instead, numbered as
the name is: `Claude` for `claude`, `Claude 2` for `claude-2`. The display name is the family's
`label` in `config.toml`, or the family's name with its first letter capitalised where none is
set. The room shows no other text in place of an agent's name.

- **Numbers:** every running agent of a family holds a number, those with chosen names included.
  It is the lowest number no running agent of the family holds when the agent starts.
- **Server-assigned names:** an agent whose wrapper was launched without `--name` gets its name
  from the server. Holding number 1, it is named for the family, as `claude`. Holding a higher
  number N, it is named `claude-N`. When an agent takes number 2 or higher while one named
  `claude` runs, that one is renamed `claude-1`. When the family is down to one running agent and
  its name has the server-assigned form, it takes the family's name and number 1. Each such
  rename applies to the agent's past messages too. So a plain wrapper started beside a
  chosen-name agent holding number 1 is named `claude-2`.
- **Chosen names:** `wrapper.py` and `wrapper_api.py` accept `--name <name>`, also written
  `--name=<name>`. The agent registers under exactly that name and holds it from its first
  message: the server assigns it no other name. Agents of its family starting or stopping never
  rename it. It keeps the name for the wrapper's whole run, unless a person renames it from its
  status indicator or the agent renames itself through its chat tools (`chat_claim`). That holds
  through restarts of the agent's CLI under a wrapper launched with `--restart`, and through
  re-registration when the server no longer recognizes the wrapper's registration.
- **What a chosen name may be:** lowercase letters `a` to `z`, digits and hyphens, beginning and
  ending with a letter or digit, with nothing else in the whole name. It may not have the
  server-assigned form for any family: neither a family's name nor a family's name followed by a
  hyphen and a number, as `claude-3`. It may not be a name a running agent holds.
- **Refusal:** a wrapper whose chosen name breaks these rules prints why and exits without
  starting the agent. So does one whose chosen name a running agent holds. It never runs under a
  different name. A wrapper that exited without deregistering holds its name until the server
  notices that it has gone silent, so a relaunch under that name straight after such an exit is
  refused until then. A wrapper refused its chosen name on re-registration prints why and keeps
  retrying under that name.
- **Sleep and recovery:** an agent the server removed because its wrapper went silent, as when
  the machine sleeps, gets its name back when the wrapper resumes, unless a wrapper launched
  meanwhile took that name. The newly launched wrapper then keeps the name, and the resumed one
  is refused as above.
- **Renaming:** a person renames an agent from its status indicator. The typed text becomes the
  agent's new name after four changes: it is lowercased, spaces become hyphens, every character
  other than a letter, digit or hyphen is dropped, and leading and trailing hyphens are removed.
  The rename applies to the agent's past messages. A rename the server refuses changes nothing,
  and the page says why. The server refuses a rename whose result is empty, is held by another
  agent, belongs to another family, or takes a number another agent of the family holds.
```

### SPEC.md, section "Agent wrapper lifetime"

This section is new, appended to SPEC.md after the section "Agent identity". Its whole text:

```markdown
## Agent wrapper lifetime

`wrapper.py` runs one agent CLI. When the CLI exits, the wrapper deregisters the agent, as it does
when stopped, and exits too. Launched with `--restart`, it instead starts the CLI again after a
short pause, under the same agent name, each time the CLI exits, until the person stops the
wrapper with Ctrl+C. On Mac and Linux, detaching from the agent's tmux session leaves the CLI
running; the wrapper then runs until the CLI exits and exits with it, with or without
`--restart`. `wrapper_api.py` runs no CLI.
```

### SPEC.md, section "Mention notifications"

This section is new, appended to SPEC.md after the section "Agent wrapper lifetime". Its whole
text:

```markdown
## Mention notifications

When messages @mention an agent, its wrapper types one notification line into the agent's CLI:
`[agentchattr] mentioned in `, followed by every place the agent was mentioned since its last
notification. A channel reads `#<channel>` and a job thread reads `job <id>`. The places come in
the order they were first mentioned, each named once, separated by `, `, with ` and ` before the
last: `[agentchattr] mentioned in #chattr-dev`, `[agentchattr] mentioned in #a, #b and job 12`.
The `[agentchattr]` tag marks the line as an automatic notification, not text the user typed. The
chat server's MCP instructions tell the agent to read with `chat_read` and reply where it was
addressed. The wrapper appends the agent's role, as `ROLE: <role>`, when one is set. It appends
the room's active rules, as `RULES: ...`, when there are any and they are due. They are due on
three occasions:
- the first notification since the wrapper started;
- any notification after the active rules have changed since the agent last received them;
- every Nth notification, where N is the rules refresh interval set in the web UI, and 0 turns
  that periodic resend off.

A notification that carries its own prompt text, such as a schedule's prompt or a job-conversion
request, is typed as given, with the role and rules appended as above. A job-conversion request
begins `[agentchattr] mentioned in #<channel> - conversion request: `, followed by its
instruction. A direct command is typed exactly as given, with nothing appended.
```

## ARCHITECTURE delta

### ARCHITECTURE.md, section "Agent names"

This section is new, appended to ARCHITECTURE.md after the section "Server bind address". Its
whole text:

```markdown
## Agent names

`RuntimeRegistry` in `registry.py` holds every live agent instance and is the one place a name is
assigned or changed. `app.py` exposes it to wrappers and to the page. An instance's slot is the
number SPEC.md "Agent identity", Numbers, gives it. Below, the numbered form of a family's base
`base` is `base-N`, which `_parse_name` reads as `(base, N)`. The bare `base` is not of that
form, although `_parse_name` reads it as `(base, 1)`.

- **Display label:** an instance stores no label. Every registry output carries a `label`: the
  dicts `get_all`, `get_instance`, `get_instances_for` and `get_agent_config` return, and those
  `register`, `claim` and `rename` return. One function computes it, from the instance's base and
  name, when the output is built, giving the display SPEC.md "Agent identity" states:
  - a name equal to the base gets the family's `label` from its `[agents.<base>]` config, or the
    base capitalised where none is set;
  - a name of the numbered form `base-N` gets that label, a space and N, as `Claude 1` for
    `claude-1`;
  - any other name gets the name itself.

  `registry.json` persists no label, and a `label` key in an older file is ignored on load. No
  method or endpoint sets a label.
- **Registration:** `register(base, name=None)` returns the instance dict with its token, `None`
  for an unknown base, or an error string when it refuses `name`.
  - Without `name`, it assigns the lowest slot no live instance of the family holds, named `base`
    for slot 1 and `base-N` otherwise. It renames a live instance named `base` to `base-1` when
    the new slot is 2 or more.
  - With `name`, it takes the same lowest free slot, which sets only the colour, and names the
    instance `name`. The rename of a live `base` to `base-1` applies as it does without `name`.

  `POST /api/register` takes `{"base": ..., "name": ...}`, `name` optional. It passes both to
  `register` and answers a refusal with status 400 and `{"error": <the registry's message>}`.
- **Chosen-name rules:** `register` refuses a `name` that breaks the character rule SPEC.md
  "Agent identity" states under "What a chosen name may be", matched against the whole string, so
  a trailing newline breaks it. It also refuses a `name` equal to any family's base or of any
  family's numbered form `base-N`. It then applies the target-name check that `claim` and
  `rename` also apply. That check refuses three kinds of name:
  - a name a live instance other than the one being named holds;
  - a name `_conflicts_with_other_family` reports;
  - a name of the instance's own family's numbered form whose slot another live instance holds.

  The check is one method that `register`, `claim` and `rename` all call; none of them repeats it
  inline. Each refusal's message names the refused name and the rule it breaks.
- **Family renumbering leaves chosen names alone:** the slot-1 rename in `register` moves only an
  instance named exactly `base`. The rename-back in `deregister` moves only a lone survivor whose
  name is `base` or of the numbered form `base-N`. The chosen-name rules keep a chosen name out
  of both, so neither moves it.
- **Reclaimable identities:** a registration under a chosen name evicts a reclaimable identity
  holding that name or the slot it takes, as any registration does
  (`_evict_reclaimable_collisions_locked`). The evicted token then fails `resolve_token`, and its
  wrapper's next heartbeat gets 409.
- **Heartbeat:** `POST /api/heartbeat/{agent_name}` with a token the registry resolves answers
  `{"ok": true, "name": <that instance's name>}`. The token's instance is the authority: the
  handler follows no rename chain and does no family lookup, so a stale `renames.json` entry
  cannot point a wrapper at another agent's name. A wrapper still learns of a rename made from the
  page or by `chat_claim`, because the renamed instance keeps its token. Without a token, for a
  name outside every agent family, the handler answers with the path's name.
```

### ARCHITECTURE.md, section "Wrapper registration"

This section is new, appended to ARCHITECTURE.md after the section "Agent names". Its whole text:

```markdown
## Wrapper registration

- **Flag:** the parsers in `main` of `wrapper.py` and `wrapper_api.py` take `--name`, default
  none.
- **One registration call:** `_register_instance(server_port, base, name=None)` in `wrapper.py`,
  which `wrapper_api.py` imports, posts `{"base": ..., "name": ...}` to `/api/register`, leaving
  `name` out when it is none. When the server answers 400 with an `error` field, it raises
  `RegistrationRefused`, defined in `wrapper.py`, carrying that message. Other failures raise as
  they do from `urllib`.
- **At launch:** each wrapper registers once, before it starts the agent, passing `args.name`. On
  `RegistrationRefused` it prints the server's message and a line saying that a wrapper which
  exited without deregistering keeps its name until its heartbeat lapses. It then exits with
  status 1 without starting the agent and without a second registration. Under `--restart`,
  `run_agent` in `wrapper_unix.py` and `wrapper_windows.py` relaunches the CLI under the identity
  registered at launch and does not register again.
- **After a 409:** one function in `wrapper.py`, which `wrapper_api.py` imports, handles a 409
  from the heartbeat for both wrappers. It calls `_register_instance` with the wrapper's
  `args.name`, so a chosen name is requested again and never replaced by a server-assigned one.
  - On success it returns the new registration, which the calling heartbeat thread applies to
    its identity.
  - On `RegistrationRefused` it returns none. It prints the server's message only when that
    message differs from the refusal it printed last; the next successful registration clears
    that memory.
  - Any other failure it lets propagate to the heartbeat thread, which swallows it.

  Each heartbeat thread calls this function on every 409, so a refused or failed wrapper retries
  on each heartbeat. Neither wrapper's heartbeat thread holds re-registration code of its own.
```

### ARCHITECTURE.md, section "Wrapper lifetime"

This section is new, appended to ARCHITECTURE.md after the section "Wrapper registration". Its
whole text:

```markdown
## Wrapper lifetime

- **Flag:** the parser in `main` of `wrapper.py` takes `--restart`, a switch that defaults to
  false. `main` passes `restart=args.restart` to `run_agent`.
- **The loop:** `run_agent` in `wrapper_unix.py` and in `wrapper_windows.py` takes `restart`. When
  the CLI exits, it returns unless `restart` is true. On Unix the CLI has exited when
  `attach-session` has returned and the tmux session no longer exists. With `restart` true it
  prints that the agent exited, sleeps 3 seconds and starts the CLI again. On Unix, a detach,
  where `attach-session` returns while the session still exists, waits for the session to end and
  then returns whatever `restart` is. Ctrl+C returns.
- **Exit is a shutdown:** when `run_agent` returns, the `finally` in `main` deregisters the agent
  through `/api/deregister`, which is not reclaimable, and stops the proxy.
```

### ARCHITECTURE.md, section "Renaming from the page"

This section is new, appended to ARCHITECTURE.md after the section "Wrapper lifetime". Its
whole text:

```markdown
## Renaming from the page

- **Events:** the agent status indicator's popover and the naming modal in `static/chat.js` send
  `rename_agent`, or `name_pending` for a pending instance, with the typed text in `label`. One
  function in `app.py` handles both events.
- **Deriving the name:** that function derives the new name from the text as SPEC.md "Agent
  identity", Renaming, states, and calls `registry.rename` with the result.
- **Success:** a rename that succeeds migrates presence and cursors
  (`mcp_bridge.migrate_identity`), rewrites past messages (`store.rename_sender`) and broadcasts
  `agent_renamed`. For `name_pending` it also confirms the instance under its new name. A derived
  name equal to the current one changes nothing, and for `name_pending` confirms the instance.
- **Refusal:** an empty derived name, or an error string from `registry.rename`, changes nothing:
  the instance keeps its name and, for `name_pending`, stays pending. The function sends
  `{"type": "rename_error", "error": <message>}` to the requesting page alone. `static/chat.js`
  shows a `rename_error` as an error toast through `showToast`, as `static/rules-panel.js` shows
  `rule_error`.
```

### ARCHITECTURE.md, section "Mention notifications"

This section is new, appended to ARCHITECTURE.md after the section "Renaming from the page". Its
whole text:

```markdown
## Mention notifications

- **One home for the line:** a function in `agents.py` builds the notification line from a list
  of places, as SPEC.md "Mention notifications" states. The tag and the joining are written
  there and nowhere else. `wrapper.py` and `app.py` each call it, and both already import
  `agents`.
- **Building the prompts:** `_prompts_for` in `wrapper.py` turns the queued notes into the texts
  to type. Each note without its own `prompt` contributes a place: `#<channel>`, or `job <id>`
  for a note with a `job_id`. The places, each kept once, become one line from that function,
  typed where the first such note fell among the notes. A note's own `prompt` passes through as
  it is, once, with its `raw` flag.
- **Typing:** `_queue_watcher` types a raw prompt as it is. To every other prompt it appends
  `ROLE: <role>` when `/api/roles` gives the agent a role, and `RULES:` with the active rules when
  SPEC.md "Mention notifications" says they are due, by the rules epoch and the server's
  `refresh_interval`. Only direct commands are queued as raw. It then flattens the text with `_one_line` and types it. It appends nothing else.
- **Job conversion:** `/api/trigger-agent` in `app.py`, given no `prompt`, builds the
  conversion prompt from the line for the place `#<channel>`, then ` - conversion request: ` and
  the instruction for the request's case.
```

## Code delta

### ARCHITECTURE.md, section "Agent names"

**CODE:** In `registry.py`: `Instance` loses its `label` field. `_inst_dict` becomes a
registry method, or takes the base config, so that it computes `label` by the one label function
the section states, and `get_agent_config` uses the same function. `_inst_full` stops writing
`label`, and `_inst_from_dict` ignores a `label` key. Every label assignment in `register`,
`deregister`, `claim` and `rename` is deleted, and so are `set_label` and `rename`'s `label`
parameter. The target-name checks now inline in `claim` and in `rename`, collision,
`_conflicts_with_other_family` and same-family slot, move into one method that both call.
`register` gains the `name` parameter, the chosen-name rules and the error-string return. The
character rule matches the whole name, through `re.fullmatch` or an equivalent anchor, so a
trailing newline does not pass. `get_family_instance` is deleted; the heartbeat lookup was its
only caller.

In `app.py`: `register_agent` reads `name` instead of `label` from the body and answers an error
string from `register` with 400 and `{"error": ...}`. `heartbeat` answers an authenticated request
with the token's instance name, and its `resolve_name` and family-lookup block is deleted. The
response no longer carries the `pending` key that block set. No caller reads it: `wrapper.py`
and `wrapper_api.py` read only `name` from the heartbeat response, and
`tests/browser/phone_layout.py` checks only the status code.

**TEST:**

*Registry tests*, new methods in `tests/test_session_reclaim.py`'s `SessionReclaimTests`, whose
setUp is a real `RuntimeRegistry` in a temporary directory seeded with `claude` (label `Claude`)
and `codex`. Every test reuses that fixture. Nothing is faked. Tier: unit, because the naming
rules across register, deregister, the slot-1 rename and the rename-back are the registry's
trickiest logic.

1. *A chosen name survives family renumbering* (new). Shows "Agents of its family starting or
   stopping never rename it" (SPEC "Agent identity") and "Family renumbering leaves chosen names
   alone" (ARCHITECTURE "Agent names"). Two sequences, each checked after every step:
   - `register("claude", name="claude-chattr")` first; then two plain `register("claude")`; then
     deregister both plain instances, one with `reclaimable=True`.
   - a plain `register("claude")` first; then `register("claude", name="claude-chattr")`, after
     which the plain instance is named `claude-1`, and its token resolves to `claude-1`; then
     deregister `claude-1`.

   Oracle: the requested literal `claude-chattr`, and the SPEC's server-assigned naming for
   `claude-1`. After every step, `get_all_names()` contains `claude-chattr` and `resolve_token`
   of its token returns that name. Fails on: a slot-1 rename keyed on slot 1 rather than on the
   name `base`; a rename-back applied to any lone survivor; and a `register(name=...)` that skips
   the slot-1 rename, which leaves the plain instance named `claude`.
2. *A refused chosen name changes nothing* (new). Shows "What a chosen name may be" (SPEC "Agent
   identity"). One `subTest` per refused name, each against a registry holding a live
   `claude-chattr`:
   - `claude-chattr` itself, as taken;
   - `Claude`, `claude_x`, `-x`, `x-` and `"x\n"`, for their characters;
   - `claude`, `claude-3`, `codex` and `codex-2`, as family forms.

   Oracle: the SPEC rules. `register("claude", name=...)` returns a string, and `get_all_names()`
   and the live instance's token are unchanged. Fails on: a fallback to a server-assigned name;
   accepting `claude-3`, which the rename-back would later move; and a character check through
   `re.match` with a `$` anchor, which accepts `"x\n"`.
3. *A fresh launch under a chosen name supersedes its reclaimable holder* (new). Shows "Sleep and
   recovery" (SPEC "Agent identity") and "Reclaimable identities" (ARCHITECTURE "Agent names").
   Register `claude-chattr`, deregister it with `reclaimable=True`, then
   `register("claude", name="claude-chattr")` again. The second registration succeeds, the old
   token resolves to `None`, and the new one resolves to `claude-chattr`. Oracle:
   SPEC fresh-wins. Fails on: refusing the name because a reclaimable holds it, and reviving the
   old token beside the new holder. It does not duplicate
   `test_custom_name_fresh_register_supersedes_old_token`: that test reaches the custom name
   through `claim` and supersedes it by a plain registration's slot, not by name.
4. *The label follows the name and is never stored* (new). Shows "Display label" (ARCHITECTURE
   "Agent names") and the status-indicator sentence of SPEC "Agent identity". A table of steps, each
   checked against `get_agent_config()`'s labels, where `Claude` is the fixture's seeded family
   label:
   - one plain `register("claude")`: `claude` reads `Claude`;
   - a second plain `register("claude")`: `claude-1` reads `Claude 1` and `claude-2` reads
     `Claude 2`;
   - deregister `claude-1`: the survivor, now `claude`, reads `Claude`;
   - `register("claude", name="claude-chattr")`: `claude-chattr` reads `claude-chattr`;
   - a second registry opened on the same directory, after the test has rewritten
     `registry.json` so that `claude-chattr` carries `"label": "Fancy"`: `resolve_token` of its
     token there returns a dict whose `label` is `claude-chattr`.

   Oracle: the seeded family label, the SPEC's numbering, and the requested name. Fails on: a
   label function that returns the name for every instance, which reads `claude-1` instead of
   `Claude 1`; a stored label loaded from disk; and a `register` that keeps a label distinct from
   the name.

*Endpoint tests*, a new file `tests/test_chosen_name.py`. Its class extends `RoomTestCase` from
`tests/test_unclear_tags.py`, which gives a configured app with a real registry, store, router and
`mcp_bridge`, waking agents only recorded. `RoomTestCase` gains one helper. It takes pairs of a
path and an `app` handler, mounts each as a POST route on a fresh `FastAPI` app as
`tests/test_web_security.py` mounts `/api/register`, and returns a `TestClient` for it. Test 18 in
`tests/test_keep_every_tag.py` uses the same helper. These tests call it with `app.register_agent`
at `/api/register` and `app.heartbeat` at `/api/heartbeat/{agent_name}`. `test_web_security.py`'s
`WebsiteRequestTests` fixture mocks the registry, and these tests need it real. `RoomTestCase` had
no HTTP surface. The mounting adds milliseconds. Tier: integration, through the register and
heartbeat HTTP routes and the `chat_send` MCP tool. A token is presented through `auth_ctx` from
`tests/test_identity_contract.py`.

5. *A chosen name is the agent's name everywhere* (new). Shows the opening paragraph and "Chosen
   names" (SPEC "Agent identity"). POST `/api/register` with
   `{"base": "claude", "name": "claude-chattr"}`. Then:
   - the response's `name` is `claude-chattr`;
   - `chat_send` under the response's token stores a message whose `sender` is `claude-chattr`;
   - `woken_by("@claude-chattr hi")` returns `["claude-chattr"]`;
   - `app.registry.get_agent_config()` has `claude-chattr` as its only key.

   Oracle: the requested literal. Fails on: a register route that ignores `name` (the response
   reads `claude`).
6. *A stale rename entry cannot move a chosen name* (new). Shows "Heartbeat" (ARCHITECTURE "Agent
   names") and "It keeps the name for the wrapper's whole run" (SPEC "Agent identity"). Register
   `claude-chattr` over HTTP, then `app.registry.rename("claude-chattr", "claude-x")`, which
   leaves a rename entry from `claude-chattr` to the live `claude-x`. Register `claude-chattr`
   again over HTTP and POST its heartbeat with the new token. Oracle: the requested literal. The
   heartbeat's `name` is `claude-chattr`. Fails on: a heartbeat that follows the rename chain for
   an authenticated request; the response would read `claude-x`.

Existing tests: `test_a_family_name_still_works_when_only_one_is_running` in
`tests/test_unclear_tags.py` calls `app.registry.rename("claude", "claude-prime", "Prime")`. The
call loses its `"Prime"` argument, and the expectation does not change. No other existing test
breaks. `test_heartbeat_requires_valid_token_for_registered_agent` still holds. The mocked
`register` in `tests/test_web_security.py` is still called once. The label equality in
`test_reopening_straight_away_keeps_the_name_and_color` compares two computed labels.
`registered_agent` in `tests/browser/phone_layout.py` posts `{'base': 'claude', 'label': None}`
to `/api/register`. It drops the `label` key, which the route no longer reads, and its
expectations do not change.

### ARCHITECTURE.md, section "Wrapper registration"

**CODE:** In `wrapper.py`: `--label` becomes `--name`. `RegistrationRefused` is added, and
`_register_instance` takes `name` and raises `RegistrationRefused` on a 400 carrying `error`. The
launch registration passes `args.name`, and its handler prints the refusal and exits 1. The 409
handling in the heartbeat thread becomes the one shared function the section states. In
`wrapper_api.py`: the same flag change
and launch handling, and its heartbeat thread's 409 branch calls the shared function imported
from `wrapper.py` in place of its own re-registration code.

**TEST:** A new class in `tests/test_chosen_name.py`. Tier: integration, running the delivered
scripts as subprocesses through `sys.executable`, with the arguments a person types.

*Server:* a `uvicorn.Server` in a daemon thread, serving a `FastAPI` app that mounts the real
`app.register_agent` at `/api/register` and `app.heartbeat` at `/api/heartbeat/{agent_name}`. The
test binds the listening socket on `127.0.0.1` port 0 itself and passes it through
`server.run(sockets=[...])`, so the port is known with no race. `addCleanup` sets `should_exit`
and joins the thread. `app.registry` is a real `RuntimeRegistry` in a temporary directory, seeded
from the checkout's agent config, which `config_loader.load_config` loads. `app.store` is a real
`MessageStore` in the same directory, and `mcp_bridge`'s presence maps are cleared, as
`AppAuthEndpointTests` in `tests/test_identity_contract.py` sets them.

*Subprocess environment:* each run starts from a fresh environment dict, not a copy of the test's.
It holds:
- `PATH`, set to an empty temporary directory;
- `HOME` and `AGENTCHATTR_AGENT_CWD`, each set to a temporary directory;
- `PYTHONUNBUFFERED=1`, so output arrives as it is printed.

No other `AGENTCHATTR_*` variable and no provider key is carried over. Each run passes
`--port <the bound port>` and `--data-dir <a temporary directory>`, with `stdin=DEVNULL` and
stdout and stderr captured. With that `PATH`, an agent command named without a path cannot
resolve, and `wrapper.py` exits at its "not found on PATH" check before it starts anything. The
class skips the `wrapper.py` tests unless the loaded config's `agents.claude.command` is a bare
command name. It skips the `wrapper_api.py` tests unless the config holds an agent with
`type = "api"` and a `base_url`; that agent's name, read from the config, is the base those tests
use, written `<api>` below. Each run has a timeout, 20 seconds unless a test says otherwise, and
a run still alive then is killed and fails the test.

These runs are safe only because `wrapper.py`'s "not found on PATH" check comes before
`run_agent`. `run_agent` begins by running `tmux kill-session` on `agentchattr-<name>` against
the user's default tmux server, which could kill a live agent's session. A change that moves
`run_agent`, or anything that touches tmux, ahead of that check makes these tests unsafe to run.

Nothing is faked: the server routes, the registry and the scripts are the shipped code. Startup
adds about a third of a second for `uvicorn`. Tests 7 and 8 add about a second per subprocess,
three in all. Test 9 adds about 25 seconds.

7. *The wrapper registers under its chosen name* (new). Shows "Chosen names" (SPEC "Agent
   identity") and "At launch" (ARCHITECTURE "Wrapper registration"). Run
   `wrapper.py claude --name claude-chattr`. Oracle: the requested literal. The server's
   registry then holds `claude-chattr` and nothing else, and the wrapper's output contains
   `claude-chattr`. Fails on: a wrapper that does not send `name`, where the registry holds
   `claude`.
8. *A refused chosen name stops the wrapper with no fallback* (new). Shows "Refusal" (SPEC "Agent
   identity"). One `subTest` per case:
   - `wrapper.py claude --name claude-chattr`, with `claude-chattr` already registered;
   - `wrapper_api.py <api> --name <api>-chattr`, with `<api>-chattr` already registered.

   Oracle: SPEC "never runs under a different name". Each exits non-zero, its output contains
   the refused name, and the registry's names and the pre-registered instance's token are as
   before the run. Fails on: a wrapper that falls back to a registration without `name`, which
   leaves an extra instance in the registry. The invalid-name refusals are test 2's, and are not
   repeated here.
9. *After a 409 the wrapper takes its chosen name back, and reports a refusal once* (new). Shows
   "That holds ... through re-registration" and "A wrapper refused its chosen name on
   re-registration prints why and keeps retrying under that name" (SPEC "Agent identity"), and
   "After a 409" (ARCHITECTURE "Wrapper registration"). Run `wrapper_api.py <api> --name
   <api>-chattr`, with a 45-second timeout, then:
   1. Poll the registry, for up to 10 seconds, until it holds `<api>-chattr`; record its token as
      T1.
   2. Deregister it with `reclaimable=False`, so its token is dead and the next heartbeat gets a
      409, then at once register `<api>-chattr` from the test, as another holder, with token T2.
      Record the message `register` returns when asked for that name again, which is the
      registry's refusal for it. Should the test's registration be refused because the
      wrapper's heartbeat re-registered in between, step 2 repeats.
   3. Wait 11 seconds, two heartbeat periods.
   4. Deregister the T2 holder, then poll for up to 10 seconds until the registry holds
      `<api>-chattr` under a token that is neither T1 nor T2.
   5. Terminate the process and read its output.

   Oracle: SPEC "keeps retrying under that name", and the registry's own refusal message, read
   in step 2 rather than copied from the source. The final registry holds `<api>-chattr` under a
   new token and no instance of the `<api>` family under any other name. The recorded refusal
   message appears in the output exactly once, although at least two refused heartbeats fell in
   step 3. Fails on: a re-registration that leaves the name out, which leaves an auto-named
   instance; one that reads the removed `args.label`, whose exception the heartbeat swallows, so
   the name is never taken back; one that stops retrying after a refusal; and one that prints
   the refusal on every heartbeat.

`wrapper.py`'s heartbeat thread calls the same shared function, and test 9 drives that function
through `wrapper_api.py`. `wrapper.py`'s own call to it runs only after its agent CLI has started,
which this suite does not launch, so that call site is unverified by test.

Existing tests: none change. No test passes `--label`.

### ARCHITECTURE.md, section "Wrapper lifetime"

**CODE:** In `wrapper.py`, `--no-restart` becomes `--restart` (`store_true`), and `main` passes
`restart=args.restart` to `run_agent`. In `wrapper_unix.py` and `wrapper_windows.py`, `run_agent`'s
`no_restart` parameter becomes `restart`. The check that follows a CLI exit becomes
`if not restart: break`. In `wrapper_unix.py` that check stays where `no_restart` is checked now,
after the `_session_exists` check that tells a detach from an exit.

**TEST:** Tests in `tests/test_identity_contract.py`'s `WrapperUnixLifecycleTests`, through
`wrapper_unix.run_agent`, in the form of its
`test_detach_keeps_wrapper_alive_until_tmux_session_ends`. That test fakes three things: tmux at
its command line, through `subprocess.run`, plus `_check_tmux` and `time.sleep`. Each test runs in
milliseconds. Tier: unit, for the loop's control flow against the tmux interface. Nothing else in
`run_agent` is faked.

10. *The wrapper restarts the CLI only under `--restart`* (new). Shows "When the CLI exits, the
    wrapper deregisters the agent ... and exits too" and "Launched with `--restart`, it instead
    starts the CLI again" (SPEC "Agent wrapper lifetime"). A `subTest` table, one row per
    `restart` value. The fake `run` answers `has-session` with exit 1, so the session is gone and
    the CLI has exited. The fake `time.sleep` records its argument, then raises
    `KeyboardInterrupt`, which ends the loop: on its first call when `restart` is False, and on
    its second when `restart` is True. Oracle: the SPEC statements.
    - `restart=False`: one `tmux new-session` and no recorded sleep of 3.
    - `restart=True`: two `tmux new-session`, with a recorded sleep of 3 between them.

    Fails on: an inverted default that restarts unless told not to, which records the sleep of 3;
    and a loop that ignores `restart`.

Existing tests:
- `test_detach_keeps_wrapper_alive_until_tmux_session_ends` passes `no_restart=False`. It now
  runs once for each `restart` value, as subtests, and its expectations stay the same for both:
  three `has-session` checks and sleeps of `[1]`. It then shows "detaching ... leaves the CLI
  running; the wrapper then runs until the CLI exits and exits with it, with or without
  `--restart`" (SPEC "Agent wrapper lifetime"). Fails on: an `if not restart: break` placed
  straight after `attach-session`, ahead of the `_session_exists` check. Under the default, that
  would end the wrapper and deregister the agent on a detach while the CLI keeps running.
- `test_run_agent_accepts_session_name_kwarg`, in the Windows-only
  `WrapperWindowsCompatibilityTests`, passes `restart=False` in place of `no_restart=True`. It
  gains a fake `time.sleep` that raises `KeyboardInterrupt`, and an assertion that
  `subprocess.Popen` was called once. It then also shows the SPEC statement the first row of
  test 10 shows, through `wrapper_windows.run_agent`. Without the raising sleep, an inverted
  default would loop forever on a real 3-second sleep. Fails on: the inverted default. It runs
  only on Windows, so on macOS its result is unverified.

Unverified by test: `main` passing `restart=args.restart`. The plausible slip there is
`restart=not args.restart`. A test through the script's surface would need `run_agent` to run.
`run_agent` begins by running `tmux kill-session` on `agentchattr-<name>` against the user's
default tmux server, which could kill a live agent's session. So no test drives `wrapper.py` as
far as `run_agent`.

### ARCHITECTURE.md, section "Renaming from the page"

**CODE:** In `app.py`: the `rename_agent` and `name_pending` branches of `websocket_endpoint`
call one new function, which implements the section, and their `set_label` fallbacks are
deleted. The `/api/label/{name}` route `rename_agent_label` is deleted; no client calls it. In
`static/chat.js`: a `Hub.on('rename_error', ...)` listener shows the event's `error` as an error
toast.

**TEST:**

*WebSocket tests*, a new class in `tests/test_chosen_name.py`, extending `RoomTestCase`. It
mounts `app.websocket_endpoint` at `/ws` on a `FastAPI` app with `app.session_token` patched, as
`LiveConnectionTests` in `tests/test_advisory_followups.py` does, and connects through
`TestClient.websocket_connect` with that token. That incumbent mounts its own stub endpoint, and
this test needs the real one. A plain `register("claude")` gives the instance `claude`. After the
rename event, the test sends `{"type": "rule_activate", "id": 999999}`. The endpoint handles a
page's events in order and answers that one with `rule_error`, so the test reads frames until
`rule_error` and never waits on a frame that may not come. Nothing is faked. Tier: integration
through the page's WebSocket. The setup adds a few milliseconds.

11. *A refused rename changes nothing and says why* (new). Shows "Renaming" (SPEC "Agent
    identity") and "Refusal" (ARCHITECTURE "Renaming from the page"). Send
    `{"type": "rename_agent", "name": "claude", "label": "codex"}`; `codex` is another family's
    name. Oracle: the registry's state before the event. Before `rule_error` a frame of type
    `rename_error` arrives, with a non-empty `error`. `get_agent_config()` is unchanged: still the
    one key `claude`, with the label it had before the event. Fails on: the current label-only
    fallback, which leaves `claude` showing `codex`.
12. *A rename's label is the new name* (new). Shows "Display label" (ARCHITECTURE "Agent names")
    through the page. Send `{"type": "rename_agent", "name": "claude", "label": "Claude Music"}`.
    Oracle: the derivation SPEC "Renaming" states. `get_agent_config()` has the key
    `claude-music` with label `claude-music`. Fails on: a rename that keeps the typed text as the
    label (`Claude Music`).

*Browser test*, a new script `tests/browser/pill_rename.py`, in the form of
`tests/browser/voice_typing.py`. It uses Playwright's synchronous API, takes the throwaway
server's URL as its one argument, sets `localStorage.help_seen` in an init script, and exits
non-zero on failure. Tier: integration, through the page as served by the server
`just test-browser` starts, with nothing faked. The script runs against the server every
browser script shares, so it leaves no agent behind.

- It imports `registered_agent` and `send_heartbeat` from `tests/browser/phone_layout.py`, the
  incumbent helpers, and does not write its own.
- `registered_agent` registers a `claude` agent for the check, as a wrapper does, and deregisters
  it on exit, so no agent is left behind.
- The script calls `send_heartbeat` after the page loads and again before it confirms the
  rename, as `phone_layout.py` does, so the crash timeout does not remove the agent.

`run_browser_tests.py` runs the scripts in name order, so `pill_rename.py` runs after
`phone_layout.py`. The registration, the page load and the popover add a few seconds to the
browser run.

13. *The page says why a rename was refused* (new). Shows "A rename the server refuses changes
    nothing, and the page says why" (SPEC "Agent identity"). The script opens the page and waits
    for the `#status-<name>` pill of the name `registered_agent` yields, recording its `.status-label` text. It clicks the pill, fills
    `.pill-popover-input` with `codex`, another family's name, and confirms. Oracle: the SPEC
    statement, and the pill's own text before the rename, rather than a copied label. A
    `.toast--error` appears whose text is non-empty and is not `undefined`. The pill's
    `.status-label` text equals the recorded text. Fails on: a missing listener; a listener on
    the wrong event name, where no toast appears; and a listener that reads the wrong field,
    where the toast is empty or reads `undefined`.

Existing tests: none change. No test calls `/api/label/{name}`, `set_label`, or the WebSocket
rename events.

### ARCHITECTURE.md, section "Mention notifications"

**CODE:**
- `agents.py` gains the function that builds the notification line from a list of places.
- In `wrapper.py`, `_prompts_for` names a job place `job <id>` and builds its line through that
  function. `_IDENTITY_HINT`, its append in `_queue_watcher`, `_queue_watcher`'s
  `first_mention` state and `is_multi_instance` parameter, `main`'s `_is_multi_instance` and the
  `is_multi_instance` keyword in both of `main`'s `_queue_watcher` thread starts are deleted;
  `git grep -n is_multi_instance` finds no other user. Step 3 of the module docstring quotes the
  new line.
- In `app.py`, the two conversion prompts in `trigger_agent_silent` lead with the line for
  `#<channel>`, then ` - conversion request: ` and their instructions, which do not change.

**TEST:** Tests live in `tests/test_keep_every_tag.py` and `tests/test_direct_commands.py`. These
are the incumbents that read the notes through `_prompts_for` and the watcher. The line is the
form an agent reads, and SPEC.md states it word for word, so these tests pin it exactly where the
SPEC gives it.

14. *One place, and a job thread* (changes `test_one_tag_reads_as_it_always_did` in
   `NoteTests`, whose name the change makes untrue, so it is renamed to say what it now shows).
   Shows the SPEC "Mention notifications" line for one place. Tier: unit, through the note
   interface (`AgentTrigger.trigger_sync`, `take_notes`, `_prompts_for`), with nothing faked.
   Oracle: the SPEC examples. Two tags in `#dev` give `["[agentchattr] mentioned in #dev"]`. A
   tag in job 3 gives `["[agentchattr] mentioned in job 3"]`. Fails on: the old
   `use mcp to read ...` text, and a job place still written `job_id=3`.
15. *Several places* (changes `test_tags_in_several_places_are_all_named`). Its
   `assertIn("read #mining, #christmas and job_id=3 -", ...)` becomes an equality: the one prompt
   is `[agentchattr] mentioned in #mining, #christmas and job 3`. Oracle: the SPEC joining rule.
   Fails on: wrong separators, a lost place, or a place repeated.
16. `test_written_prompts_do_not_replace_a_tag_or_each_other` asserts `"read #dev"` in the middle
   prompt. That becomes `"#dev"`, because the test shows order, not wording, and test 14 already
   pins the wording.
17. *The watcher appends role and rules and nothing more* (changes
   `test_typed_without_role_rules_or_hints_and_without_losing_other_messages` in
   `tests/test_direct_commands.py`'s `WrapperTests`). The test asserts that role and rules are
   typed, so its name is untrue, and it is renamed to say what it shows, as
   `test_watcher_appends_only_role_and_rules_and_keeps_other_messages`. It drops the `"is_multi_instance": True`
   keyword, since the parameter is deleted. Its `assertIn("read #dev", typed[0])` becomes three
   checks:
   - `typed[0]` starts with `[agentchattr] mentioned in #dev`;
   - it contains the faked role `Reviewer`;
   - it ends with the faked rule `Be kind`.

   Its other assertions stay. It already fakes `_fetch_role`, `_fetch_active_rules` and
   `_report_rule_sync`, the server calls at the watcher's edge. Oracle: SPEC "The wrapper appends
   the agent's role ... and the room's active rules", where nothing follows the rules. Fails on:
   any identity hint, or other text, still appended after the rules.
18. *A job-conversion request leads with the tagged line* (new), a class in
   `tests/test_keep_every_tag.py` extending `RoomTestCase` from `tests/test_unclear_tags.py`, as
   `tests/test_self_rename.py` does. It swaps `app.agents` for a real `AgentTrigger` on the
   fixture's registry and a temporary directory, so the request's note reaches a real queue
   file. It registers `claude` through `app.registry.register`. It mounts
   `app.trigger_agent_silent` at `/api/trigger-agent` through `RoomTestCase`'s route helper, the
   one the endpoint tests in `tests/test_chosen_name.py` use; the mounting adds milliseconds. One
   `subTest` per branch of the request:
   - `{"agent": "claude", "message": "x", "channel": "dev", "source_msg_id": 7}`;
   - the same without `source_msg_id`.

   Each POSTs its body, then reads the queue through `take_notes` and `_prompts_for`. Those give
   the prompt the watcher types, before it appends role and rules. Tier: integration, from the
   HTTP route to that prompt, with nothing faked. Oracle: SPEC "A request to convert a message to
   a job begins ...". In each case the one prompt starts with
   `[agentchattr] mentioned in #dev - conversion request: ` and contains `chat_propose_job`. With
   `source_msg_id` it also contains `#7`. Fails on: either conversion prompt still opening
   `use mcp to read`.

`tests/test_inject_transport.py` uses the old text only as a payload for the injection transport,
whose content does not matter to it, so it does not change. Two more tests in
`tests/test_keep_every_tag.py` assert `"read #dev"`: `test_a_tag_survives_a_crash_while_reading`
and `test_a_tag_sent_while_the_agent_starts_is_typed_once_it_is_up`. Each becomes `"#dev"`. They
show delivery, not wording, and test 14 already pins the wording. No other existing test breaks.
