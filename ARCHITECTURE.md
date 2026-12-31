# Architecture

This document holds no consumer-facing behaviors or outcomes (SPEC.md's) and no project-specific
process (CONVENTIONS.md's).

## Responsive layout

The phone layout is CSS and script on the page `static/index.html` serves. The server does not take
part.

- **The breakpoint's one home:** the phone layout's rules live in `static/mobile.css`.
  `static/index.html` links it after `style.css`, `sessions.css` and `jobs.css`, by a `<link>`
  whose `id` is `mobile-css` and whose `media` attribute is `(max-width: 47.99em)`. Like the other
  stylesheets and the application scripts `index.html` links, its URL carries a `?v=` query,
  bumped whenever the file changes so that browsers fetch the new file instead of a cached one.
  That `media` attribute is the only place
  the breakpoint is written. No other stylesheet holds a width media query for the phone layout.
  Script that branches on the phone layout evaluates that attribute through one `MediaQueryList`,
  `window.phoneLayoutQuery`, which `static/core.js` creates with
  `window.matchMedia(document.getElementById('mobile-css').media)`. `core.js` is the first
  application script `index.html` loads, after the link in its `head`, so every later script can
  read `window.phoneLayoutQuery`, at load or inside a function. No script
  holds a width constant of its own for the phone layout. A CSS custom property cannot appear in a
  media query, so a breakpoint written in several stylesheets and in script would be several homes
  that must change together.
- **Desktop guarantee:** at or above the breakpoint the layout is what `style.css`, `sessions.css`
  and `jobs.css` give. No `mobile.css` rule applies there, and every phone-only script branch is
  guarded by `window.phoneLayoutQuery`. The only rules serving the phone layout that apply there
  are the `style.css` rule that hides `#channel-drawer-toggle` and the `(hover: none)` rules below,
  which no device that can hover matches.
- **Visible viewport height:** the viewport meta tag carries `interactive-widget=resizes-content`,
  so Chrome for Android resizes the layout to the area above the on-screen keyboard. Safari on iOS
  ignores that key and shrinks only the visual viewport. In the phone layout, therefore,
  `mobile.css` sizes `body` and `#app` from the custom property `--visible-height`, falling back to
  `100dvh`. A `window.visualViewport` `resize` listener in `chat.js` keeps the property equal to the
  visible viewport's height. In the phone layout the property is set from
  `visualViewport.height × visualViewport.scale`, the visible height in unscaled CSS px: a pinch
  zoom leaves it unchanged, and only the keyboard's resizing of the visual viewport lowers it. The
  main composer (`#input`) and the job conversation composer (`#jobs-conv-input-text`) use a 16px
  font in the phone layout, because Safari on iOS zooms the page when a focused field's text is
  smaller. The viewport meta tag allows user scaling.
- **Panels as overlays:** in the phone layout, `mobile.css` lays out `#jobs-panel`, `#rules-panel`,
  `#pins-panel`, `#settings-bar` and `#channel-sidebar` at full viewport width over
  `#content-area`, the region that holds the timeline. It makes `#app` a one-column grid whose rows
  hold, in order, the header, `#channel-bar`, `#session-bar`, `#content-area` and the footer.
  `#jobs-panel`, `#rules-panel` and `#channel-sidebar`, children of `#content-area`, are positioned
  absolutely to fill it. `#pins-panel` and `#settings-bar`, siblings of `#content-area` in `#app`,
  share its grid cell, aligned to its top and stacked above the timeline with `z-index: 11`; their
  `max-height` is `min(300px, 100%)` and `min(500px, 100%)`, where 100% is that cell's height.
  Positioned absolutely instead, those two would land over the header and take taps meant for
  `#pins-toggle`. So every panel opens below the header and below whichever of `#channel-bar` and
  `#session-bar` shows: with the channel setting on Top bar, the jobs panel, the rules panel, the pins panel and
  the settings bar open below `#channel-bar`. That layout overrides the widths set inline on those
  panels: the grips in
  `jobs.js` and `rules-panel.js` set `width`, `min-width` and `--panel-w` on their panel, and
  `channels.js` sets the channel sidebar's `width` from `localStorage`. `mobile.css` declares
  `width`, `min-width`, `max-width` and `--panel-w` on the five panels with `!important`, the one
  way a stylesheet rule outranks a non-important inline declaration; the inline values stay in
  place for the desktop layout. It hides the resize grips (`.jobs-grip`, `.rules-grip`,
  `.channel-sidebar-grip`), so no stored width is overwritten. One function in `chat.js`,
  `closeOtherPanels(except)`, closes every open overlay but `except`: those five panels, the
  schedule popover (`closeSchedulePopover`), the session launcher (removing
  `#session-launcher-modal`, as `sessions.js` does) and the help guide (`closeHelp`). The code that
  opens each of those overlays calls `closeOtherPanels` with that overlay's element id as
  `except`, only while `window.phoneLayoutQuery` matches. Opening an
  overlay never calls `history.pushState` or changes `location.hash`. The header toggles
  `#jobs-toggle`, `#rules-toggle`, `#pins-toggle` and `#settings-toggle` carry the class `active`
  exactly while their panel is open, as in the desktop layout, and `closeOtherPanels` clears it from
  the control of each panel it closes.
- **Crossing the breakpoint:** a `change` listener on `window.phoneLayoutQuery` in `chat.js` calls
  `closeOtherPanels(null)`, closing every open overlay, when the query starts matching. Nothing runs
  when it stops matching, so panels open in the phone layout stay open in the desktop layout.
- **Channel drawer:** `#channel-drawer-toggle`, a button at the header's left edge, opens
  `#channel-sidebar` as the drawer. `mobile.css` shows it only under `body.channels-in-sidebar`,
  the class `setChannelSidebarMode` in `channels.js` sets while the channel setting
  (`#setting-channel-sidebar`) is Sidebar. With the setting on Top bar it stays hidden and
  `#channel-tabs` keeps its horizontal scrolling. `#channel-drawer-toggle` carries the class
  `active`, styled as `.settings-btn.active`, exactly while the drawer is open. `switchChannel` in
  `channels.js` closes the drawer when it changes the current channel.
- **Header and composer at 360 CSS pixels:** `mobile.css` keeps `#room-title` on the header's
  first row, where it shrinks to the space the row leaves up to the first toggle, never narrower
  than its first two glyphs, and the rest is ellipsis. A non-empty `#room-subtitle` leaves that
  row for the second header row, the row `#agent-status` takes, where it sits at the row's start
  beside `#agent-status` and is truncated with an ellipsis; `mobile.css` gives an empty
  `#room-subtitle` no space. It hides `#sender-label` and `.input-hint`,
  and moves `#agent-status` to a horizontally scrolling second header row. It makes the mention
  toggles row, `#session-bar` and `#schedules-bar` fit the viewport width. It sizes the hit area
  of every tappable control, those inside the overlays and the job conversation included, to at
  least 44 by 44 CSS pixels, centred on the control, with padding or a pseudo-element where the
  visible glyph stays smaller.
- **Tap to reveal:** the reveal keys on the `(hover: none)` media feature, not on the breakpoint, so
  it lives outside `mobile.css`, apart from the phone layout's placement of `.msg-actions`, of the
  strip it sits in and of the revealed pill in that strip, below. Each stylesheet that reveals a
  control on hover also applies that hover rule's declarations, inside an `@media (hover: none)`
  block, under an item carrying the class `touch-revealed`: `.msg-actions`, `.bubble-copy`,
  `.convert-job-pill`, `.bubble-role` and `.code-copy-btn` under a `.message`; `.job-msg-actions`
  under a `.job-msg`; and `.channel-sidebar-row-actions` under a `.channel-sidebar-row`. One
  delegated listener in `chat.js`, active while `(hover: none)` matches, sets that class on the
  tapped `.message`, `.job-msg` or `.channel-sidebar-row` and clears it from every other one when
  the user taps elsewhere. The same blocks apply the hover
  rules of `.channel-add` in `#channel-bar` and of `.pill-custom-trash` in a `.pill-custom-chip`
  with no item class, showing them at all times: a tap on their item switches the channel or picks
  the role, so it cannot also reveal them.
  A control hidden until its user reveals its item stays a hit target at all times, so a tap's
  `click` reaches it and not the item around it; the one exception is a `.message`'s
  `.msg-actions` in the phone layout, below. The delegated listener runs on `document` in
  the capture phase. On a `click` at a button, a link or a select inside an item carrying no
  `touch-revealed` class — `.message`, `.job-msg`, `.channel-sidebar-row` — it
  sets that class on the item and calls `stopPropagation()` and `preventDefault()`: the first
  tap reveals the item and no later `click` handler fires, and a tap anywhere else reveals or
  works as before. The class removal the listener already does for every other tap stays as it
  is.
  Under `(hover: none)`, a revealed `.message` reserves a strip at its bubble's bottom, and
  `static/jobs.css` places `.convert-job-pill` in that strip, clear of `.bubble-header` and of
  the bubble's content; an unrevealed message keeps the pill's base placement. When a reveal
  makes the newest message taller while the timeline was following it (`autoScroll`), the
  listener scrolls the timeline back to the bottom through `scrollToBottom`, on either path,
  when the revealed item is a `.message` and `autoScroll` is true. Starting a reply re-anchors
  the same way, in every layout: when `autoScroll` was true before `startReply` renders
  `#reply-preview`, which shortens `#timeline`, `startReply` calls `scrollToBottom` after the
  render.
  In the phone layout, `mobile.css` takes a `.message`'s `.msg-actions` out of the row's flow, so
  the controls reserve no width beside the bubble: an unrevealed bubble's width is bounded only
  by its own `max-width`. A revealed message and a hovered one alike reserve the strip at the
  bubble's bottom, at a height `mobile.css` states once, overriding the `jobs.css` height by the
  link order above, and show the controls inside the bubble, in that strip, at the bubble's
  start edge, clear of `.convert-job-pill` at its end and of the bubble's content. Every revealed
  or hovered bubble, its own and another sender's alike, widens to its `max-width`. The offsets
  placing the controls read the row's padding and gap, the widths of `.todo-strip` and
  `.avatar-wrap` and the bubble's `max-width` from custom properties `style.css` declares once on
  `.message`. A resolved proposal card, which has no bubble, shows its controls clear of the
  card's text. While its message is neither revealed nor hovered, `.msg-actions` takes
  `pointer-events: none` and keeps its box inside the `.message`: a tap where its buttons sit
  reaches what lies under them, and the listener reveals the message through the tap on the
  item.
- **Help guide threshold:** the help guide's own switch between anchored and stacked cards is a
  separate fact: 56.25em, the width that anchored cards need. `static/core.js` creates
  `window.helpAnchoredQuery` with `window.matchMedia('(min-width: 56.25em)')`, next to
  `window.phoneLayoutQuery`. `openHelp` and `_helpResizeHandler` in `chat.js` read its `matches`
  to choose anchored or stacked cards; `_helpResizeHandler`, a `resize` listener while the guide is
  open, rebuilds it in the other mode when the viewport crosses the threshold. Because the
  breakpoint is narrower than 56.25em, the help guide is always stacked in the phone layout.

## Server bind address

`config_loader.py`, which `run.py`, `wrapper.py` and `wrapper_api.py` share, resolves the host;
`run.py` and `app.py` act on it.

- **Override resolution:** each entry point calls `apply_cli_overrides()` before `load_config()`.
  `apply_cli_overrides` scans `sys.argv` up to a literal `--` and, for each flag in
  `CLI_OVERRIDE_FLAGS`, writes the flag's value into its environment variable: `--host` into
  `CHATTR_HOST`. That write is how the option wins over the variable. For every flag in
  `CLI_OVERRIDE_FLAGS`, a flag whose value is empty, `--flag ""` or `--flag=`, is treated as
  absent and leaves the environment as it was. The first occurrence of a flag with a non-empty
  value decides; later occurrences are ignored. `load_config` reads `config.toml`, whose
  `[server]` table `config.local.toml` does not change, and `_apply_env_overrides` then applies
  each row of `_ENV_OVERRIDES` whose variable is set and non-empty. The empty check comes before
  the row's kind is read, so an empty variable leaves the configured value in place. The
  `CHATTR_HOST` row's kind is `str`: the value is stored verbatim, neither resolved as a path
  nor lowercased.
- **Parsers:** `_parse_args` in `run.py` and the parsers in `main` of `wrapper.py` and
  `wrapper_api.py` list `--host` beside the other override flags, so each accepts it. The value
  reaches the config only through `apply_cli_overrides`, and the wrappers read nothing from
  `server.host`.
- **Network-exposure guard:** `main` in `run.py` reads `server.host` from the loaded config. For a
  host other than `127.0.0.1`, `localhost` or `::1` it prints the security warning, exits unless
  `--allow-network` is in `sys.argv`, and then exits unless the line read from stdin is `YES`. It
  passes the same host to `uvicorn.run`.
- **Host allow-list:** `_install_security_middleware` in `app.py`, called from `configure` with the
  config `run.py` loaded, builds the allowed-host set from `localhost`, `server.host` and every
  name in `server.allowed_hosts`, each lowercased. `_host_allowed` accepts a request whose `Host`
  header names a host in that set or an IP address literal. `SecurityMiddleware` checks that first,
  on every path, and answers any other HTTP request with a 403; `WebSocketCheck` closes any other
  WebSocket connection with code 1008.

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

## Wrapper lifetime

- **Flag:** the parser in `main` of `wrapper.py` takes `--restart`, a switch that defaults to
  false. `main` passes `restart=args.restart` to `run_agent`.
- **The loop:** `run_agent` in `wrapper_unix.py` and in `wrapper_windows.py` takes `restart`. When
  the CLI exits, it returns unless `restart` is true. On Unix the CLI has exited when
  `attach-session` has returned and the tmux session no longer exists. With `restart` true it
  prints that the agent exited, sleeps 3 seconds and starts the CLI again. On Unix, a detach,
  where `attach-session` returns while the session still exists, waits for the session to end and
  then returns whatever `restart` is. Ctrl+C returns.
- **Exit is a shutdown:** when `run_agent` returns, or `main` exits on any check after the
  launch registration, `main` deregisters the agent through `/api/deregister`, which is not
  reclaimable, and stops the proxy where one started. One block in `main` does this for every
  exit.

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
  - a name equal to the base gets the family's display name from `family_label`: its `label`
    from its `[agents.<base>]` config, or the base capitalised where none is set. The page's
    `base_colors` labels come from `family_label` too;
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
- **Family names:** `is_agent_family` recognises a family's base and its numbered forms, any name
  beginning with a family's base and a hyphen, the name of every live instance and every
  reclaimable identity, every name the registry has assigned since it loaded, and every name it
  loaded. A sender, a heartbeat or a deregistration under such a name without the instance's
  token is refused.
- **Heartbeat:** `POST /api/heartbeat/{agent_name}` with a token the registry resolves answers
  `{"ok": true, "name": <that instance's name>}`. The token's instance is the authority: the
  handler follows no rename chain and does no family lookup, so a stale `renames.json` entry
  cannot point a wrapper at another agent's name. A wrapper still learns of a rename made from the
  page or by `chat_claim`, because the renamed instance keeps its token. Without a token, for a
  name outside every agent family, the handler answers with the path's name.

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
- **After a 409:** `_reregistration` in `wrapper.py`, which `wrapper_api.py` imports, returns the
  function that handles a 409 from the heartbeat for both wrappers. It calls `_register_instance`
  with the wrapper's
  `args.name`, so a chosen name is requested again and never replaced by a server-assigned one.
  - On success it returns the new registration, which the calling heartbeat thread applies to
    its identity.
  - On `RegistrationRefused` it returns none. It prints the server's message only when that
    message differs from the refusal it printed last; the next successful registration clears
    that memory.
  - Any other failure it lets propagate to the heartbeat thread, which swallows it.

  Each heartbeat thread calls this function on every 409, so a refused or failed wrapper retries
  on each heartbeat. Neither wrapper's heartbeat thread holds re-registration code of its own.

## Mention notifications

- **One home for the tag:** `NOTIFICATION_TAG` in `agents.py` holds `[chattr]`, and no other
  product code writes it. `mention_line` there builds the notification line from it and a list of
  places, as SPEC.md "Mention notifications" states, and the joining is written there and nowhere
  else. `wrapper.py` calls it, and `mcp_bridge.py` builds the MCP instructions' sentence about the
  tag and their example notification line from the two.
- **Building the prompts:** `_prompts_for` in `wrapper.py` turns the queued notes into the texts
  to type. Each note without its own `prompt` contributes a place: `#<channel>`, or `job <id>`
  for a note with a `job_id`. The places, each kept once, become one line from that function,
  typed where the first such note fell among the notes. A note's own `prompt` passes through
  once, with its `raw` flag. Unless the note is raw, the prompt is prefixed with
  `NOTIFICATION_TAG` and a space, whatever it starts with. That is the one
  place a queued prompt gets the tag, whoever queued it: the session engine, the "Design a
  session" request or `/api/trigger-agent`.
- **Typing:** `_queue_watcher` types a raw prompt as it is. To every other prompt it appends
  `ROLE: <role>` when `/api/roles` gives the agent a role, and `RULES:` with the active rules when
  SPEC.md "Mention notifications" says they are due, by the rules epoch and the server's
  `refresh_interval`. Only direct commands are queued as raw. It then flattens the text with
  `_one_line` and types it. It appends nothing else.
- **Job conversion:** `/api/trigger-agent` in `app.py` needs a non-negative integer
  `source_msg_id` N and answers 400 without one. It builds the conversion
  prompt as `conversion request in #<channel>: `, then an instruction to find message N with
  `chat_read(channel='<channel>', since_id=S, limit=L)` and
  propose it with `chat_propose_job`. S is N-1, or -1 when N is 0 or 1, because `chat_read`
  treats a `since_id` of 0 as not given. L is the number of the channel's messages after S at the
  request, plus 20, because `chat_read` returns the newest `limit` messages after `since_id`.

## Product name in stored state

The code puts the product name, `chattr`, in these names of state that outlives a run:

- the browser `localStorage` keys that the page's scripts read and write, each prefixed
  `chattr-`;
- the message log in the data directory, `chattr_log.jsonl`;
- the tmux paste buffers that `inject` in `wrapper_unix.py` creates and deletes, prefixed
  `chattr-inject-`;
- the export download, `chattr-export-<timestamp>.zip`, and its manifest's `product` field,
  `chattr`;
- the release archive that `build_release.py` writes, `chattr-<version>.zip`, whose top directory
  is `chattr-<version>`. `.gitignore` ignores `chattr-*.zip`;
- the a0lite plugin's name, `chattr/chattr`, which is also the folder under a0lite's `plugins/`
  that `a0lite/install.py` installs it in;
- the `chat.meta` key under which the a0lite plugin keeps its prompt section, `chattr.section`.

State named for what it holds, such as `settings.json` and `jobs.json` in the data directory,
carries no product name.

## a0lite plugin

The plugin runs inside a0lite's process, from a0lite's plugin directory. It imports no module of
this repository outside `a0lite/chattr/`.

- **The installable unit:** a0lite loads a plugin from a folder named `<author>/<repo>` under a
  config root's `plugins/`, so `a0lite/chattr/` is the unit that gets installed. As tracked files
  it holds only `plugin.json`, whose `name` is `chattr/chattr`, and `extensions/chattr.py`. In
  particular it holds no `install.py`, because a0lite's own plugin installer runs the `install.py`
  of a plugin folder. The installer, `a0lite/install.py`, and the plugin's suite, in
  `a0lite/tests/`, sit outside that folder.
- **Names shared with chattr:** `URL_VAR` and `NAME_VAR` in `chattr.py` are `CHATTR_MCP_URL` and
  `CHATTR_NAME`. They are the `mcp_env_var` and `mcp_name_env_var` that `[agents.a0lite]` in
  `config.toml` gives to `wrapper.py`'s `proxy_env` injection mode. `SERVER` in `chattr.py` is
  `chattr`, the value of `MCP_SERVER_NAME` in `agents.py`. Both sides hold these names as
  literals. `a0lite/tests/test_chattr.py` checks the plugin's against chattr's loaded config and
  against `agents.py`.
- **Server entry:** an `@after("core.config.load")` hook acts when `CHATTR_MCP_URL` is set. It adds
  `mcp.servers.<SERVER>`, set to `{"url": <CHATTR_MCP_URL>}`, to the config a0lite has loaded. It
  adds the entry in memory, by `setdefault`, so a user's own entry under that name wins. Nothing is
  written to a0lite's `config.json`. a0lite's MCP plugin lists the server's tools as
  `mcp_<SERVER>_<tool>`.
- **Prompt section:** an `@after("extensions.agent.sections")` hook also acts when `CHATTR_MCP_URL`
  is set. It adds a section keyed `chattr` that states only what the plugin knows:
  - the chat name, from `CHATTR_NAME`, or `a0lite` where that is unset, stated as assigned, so
    that the model chooses no other name and calls no `chat_claim`, whatever the server's
    instructions say about names;
  - the `mcp_<SERVER>_*` tool names;
  - that the identity proxy fills in the sender.

  How and where to reply is left to the server's instructions. The section carries them after its
  own text: the `instructions` of the server's MCP `initialize` reply, fetched through the proxy,
  because MCP clients that take only tools drop them. A section that carries them is kept in
  `chat.meta` under `chattr.section` for the rest of the chat, so the prompt stays cacheable. A
  section built without them, because the fetch failed, serves that turn only and is not kept, so
  the next turn fetches again.
- **Sub-agents:** an `@after("extensions.terminal.spawn")` hook removes `CHATTR_MCP_URL` and
  `CHATTR_NAME` from the environment of every shell the agent opens.
- **Install:** `a0lite/install.py` installs `a0lite/chattr/` as
  `<a0home>/config/.a0lite/plugins/chattr/chattr`. `<a0home>` is `--a0home`; by default it is
  `A0LITE_HOME`, else `~/.a0lite`, as a0lite resolves its own home. The installer prints the
  absolute paths it acts on.
  - Before it changes anything, an install, dry run included, reads the version: the checkout's
    short commit hash, followed by `-dirty` when `git status --porcelain a0lite/chattr` lists
    anything. Where git fails, the installer prints git's stderr or the error, exits non-zero and
    changes nothing.
  - It then removes `<a0home>/config/.a0lite/plugins/chattr` whole, copies the plugin there
    without `__pycache__`, and sets the copy's `plugin.json` `version`.
  - With `--uninstall`, it removes `<a0home>/config/.a0lite/plugins/chattr` and nothing else.
  - With `--dry-run`, it prints what it would remove and copy, and changes nothing.

  a0lite's own `/plugins install` is not used for this, because it takes a GitHub repository whose
  root holds `plugin.json`.
- **Runner targets:** `just install-a0lite` and `just uninstall-a0lite` run `a0lite/install.py`,
  without and with `--uninstall`, and pass their arguments on. `just test-a0lite` runs
  `a0lite/tests/test_chattr.py` under the Python of an installed a0lite, which needs a0lite's MCP
  plugin too.
  - The target holds the defaults for where a0lite, its MCP plugin and this checkout are. It
    derives a0lite's from `A0LITE_HOME` as the installer does. `A0LITE_SRC`, `MCP_PLUGIN` and
    `CHATTR_SRC` override them.
  - Where a0lite, its Python or the MCP plugin is absent, the target prints a line naming the
    suite and the absent dependency, and exits non-zero. A gate that names `test-a0lite`
    therefore fails, instead of passing without the suite.
  - The target sets the suite's `PYTHONPATH` to a0lite's code, the plugin's `extensions/` and
    `CHATTR_SRC`, from which the suite imports `mcp_proxy`, `agents` and `config_loader`. The suite
    changes no `sys.path`.

  `just test` does not collect the suite.
