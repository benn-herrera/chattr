# Specification

This document holds no mechanisms or code structure (ARCHITECTURE.md's) and no project-specific
process (CONVENTIONS.md's).

## Web UI on a phone

The web UI serves one page to every browser. The viewport's width alone chooses its layout: no
separate mobile site, no user-agent detection and no orientation-specific layout.

- **Breakpoint:** 48em, the width below which the desktop layout's panels stop fitting beside the
  timeline; it is not a device width. A viewport narrower than 48em gets the phone layout. A
  viewport 48em or wider gets the desktop layout. The em is the browser's default font size, so the
  breakpoint scales with the user's font setting; at the 16px default, 48em is 768 CSS pixels.
- **Desktop layout:** at or above the breakpoint, panels open beside the timeline, several may be
  open at once, and their widths are resizable by dragging. The header keeps the agent status
  indicators on its first row and shows the sender label and the keyboard-shortcut hint, and there
  is no channel menu button. None of the phone layout's behavior applies there, except what
  "Controls revealed on hover" states for a device that cannot hover.
- **Crossing the breakpoint:** when the viewport narrows from the desktop layout into the phone
  layout, as when a device rotates or a window is resized, every open panel closes. When it widens
  into the desktop layout, open panels stay open.
- **Narrowest supported width:** 360 CSS pixels. At every width from 360 CSS pixels up to the
  breakpoint, the page never scrolls horizontally.
- **What works:** in the phone layout a user can read the current channel, switch channels, and
  write and send a message. They can reach and use every panel: the channel list, the jobs panel
  and its job conversations, the rules panel, the pins panel, the settings bar, the session
  launcher and session bar, the schedule popover and the help guide.
- **Composer and on-screen keyboard:** while the on-screen keyboard is open, the composer sits
  directly above it and the newest message stays in view. The job conversation composer behaves
  the same way. Focusing a text field does not zoom the page, and pinch zoom stays available.
- **Panels are overlays:** in the phone layout the channel drawer, the jobs panel, the rules panel,
  the pins panel and the settings bar each open below the header at the full viewport width, over
  the timeline. The schedule popover, the session launcher and the help guide fit the viewport
  width; the help guide shows its cards stacked top to bottom without overlap, never anchored
  beside the controls they describe. Of these eight panels only one is open at a time: opening any
  closes the others. The header controls that open the channel drawer, the jobs panel, the rules
  panel, the pins panel and the settings bar show that their panel is open, and tapping one again
  closes its panel. The schedule popover, the session launcher and the help guide close from their
  own controls, as in the desktop layout.
- **Channel list:** with channels shown in a sidebar, the sidebar is a drawer from the left. A menu
  button at the header's left edge opens it, and choosing another channel closes it; tapping the
  current channel's row leaves the drawer open. With channels shown in a top bar, there is no menu
  button and the tabs scroll horizontally.
- **Back button:** opening a panel adds no browser-history entry, so the browser's back button and
  back gesture never close a panel; each panel closes from its own control.
- **Header and composer:** the agent status indicators scroll horizontally on a row of their own
  below the header's first row. The sender label and the keyboard-shortcut hint are not shown.
- **Touch targets:** in the phone layout every control a user taps has a hit area at least 44 by 44
  CSS pixels.
- **Controls revealed on hover:** on a device that cannot hover, at any width, every control the
  desktop page reveals on hover is reachable by touch. Most appear when the user taps their item
  and hide when the user taps elsewhere: a message's actions, its copy button, its convert-to-job
  button, its choose-a-role button and the copy buttons of its code blocks; a job message's
  actions; and a channel's row actions. The channel bar's add-channel button and a custom role's
  delete button in the role picker show at all times instead, because a tap on their item already
  switches the channel or picks the role. A long press keeps the browser's own text selection and
  context menu.

## Server bind address

The server listens on the host that `server.host` in `config.toml` names. The `--host <address>`
option of `run.py`, or the environment variable `CHATTR_HOST`, replaces that host for one
invocation. An empty value, passed to the option or set in the variable, is ignored as if it were
not given, so it replaces neither the configured host nor a value the other gives. Where both
are given with a value, the option wins. The
address, a host name or IP address, is used as given. `wrapper.py` and `wrapper_api.py` accept
`--host` as they accept the other per-invocation overrides; they bind nothing, so it changes
nothing they do. The resulting host, configured or replaced, decides the network-exposure guard:
a host other than `127.0.0.1`, `localhost` or `::1` prints a security warning, and the server
starts only when `--allow-network` is given and the user then types `YES`. A request's address is
the host name the client used to reach the server, as in the URL a browser opens. The web UI
accepts a request addressed to `localhost`, to any IP address, to the resulting host or to a name
listed in `server.allowed_hosts` in `config.toml`. It refuses a request addressed to any other
name: an HTTP request gets a 403 response.

## Agent wrapper lifetime

`wrapper.py` runs one agent CLI. When the CLI exits, the wrapper deregisters the agent, as it does
when stopped, and exits too. Launched with `--restart`, it instead starts the CLI again after a
short pause, under the same agent name, each time the CLI exits, until the person stops the
wrapper with Ctrl+C. On Mac and Linux, detaching from the agent's tmux session leaves the CLI
running; the wrapper then runs until the CLI exits and exits with it, with or without
`--restart`. `wrapper_api.py` runs no CLI.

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
  re-registration when the server no longer recognizes the wrapper's registration. That
  re-registration asks for the name the wrapper was launched with, even after a rename.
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
  the machine sleeps, gets its name back when the wrapper resumes. If a wrapper launched
  meanwhile took that name or the number the agent held, the resumed wrapper registers again. One
  launched with `--name` asks for its chosen name again and keeps it, under the lowest free
  number, unless a running agent now holds that name, in which case it is refused as above. One
  launched without `--name` gets a server-assigned name, as any newly started agent does.
- **Renaming:** a person renames an agent from its status indicator. The typed text becomes the
  agent's new name after four changes: it is lowercased, spaces become hyphens, every character
  other than a letter, digit or hyphen is dropped, and leading and trailing hyphens are removed.
  The rename applies to the agent's past messages. A rename the server refuses changes nothing,
  and the page says why. The server refuses a rename whose result is empty, is held by another
  agent, belongs to another family, or takes a number another agent of the family holds.

## Mention notifications

When messages @mention an agent, its wrapper types one notification line into the agent's CLI:
`[chattr] mentioned in `, followed by every place the agent was mentioned since its last
notification. A channel reads `#<channel>` and a job thread reads `job <id>`. The places come in
the order they were first mentioned, each named once, separated by `, `, with ` and ` before the
last: `[chattr] mentioned in #chattr-dev`, `[chattr] mentioned in #a, #b and job 12`.
The wrapper appends the agent's role, as `ROLE: <role>`, when one is set. It appends the room's
active rules, as `RULES: ...`, when there are any and they are due. They are due on
three occasions:
- the first notification since the wrapper started;
- any notification after the active rules have changed since the agent last received them;
- every Nth notification, where N is the rules refresh interval set in the web UI, and 0 turns
  that periodic resend off.

Every text the wrapper types into an agent's CLI starts with `[chattr] `, except a direct
command, which is typed as given with nothing added before or after it. The tag marks the text as
coming from the chat, not from someone at the agent's terminal. A notification that carries its
own prompt text, such as a session turn, a "Design a session" request or a job-conversion request,
is typed as the tag followed by that text, with the role and rules appended as above. A
job-conversion request begins `[chattr] conversion request in #<channel>: `, followed by its
instruction. The chat server's MCP instructions tell the agent two things about tagged text. For a
notification line, it reads each place with `chat_read` and replies where it was addressed. Any
other tagged text is a request from the chat, which the agent treats as a message addressed to it,
and which wins where it asks the agent to do something else with the latest message addressed to
it, such as proposing it as a job.

## Product name

The product is named `chattr`, and that is the one name it presents.

- **Page and room:** the web page's title is `chattr`, and so is the room title's default. A room
  title set to an empty value becomes `chattr`.
- **MCP server:** the chat server's MCP server is named `chattr`. So is the entry a wrapper writes
  for that server into an agent's MCP configuration, and so is the entry chattr's a0lite plugin adds
  to a0lite's. That entry's name is the name the agent's chat tools are listed under.
- **Environment variables:** every environment variable through which `run.py`, `wrapper.py` and
  `wrapper_api.py` take chattr's own settings begins `CHATTR_`. So does every variable the shipped
  `config.toml` has a wrapper set for the agent it launches.
- **tmux sessions:** on Mac and Linux, `wrapper.py` runs an agent in a tmux session named `chattr-`
  followed by the agent's name. Where `CHATTR_REPO_SLUG` is set to a non-empty value, the slug and
  a hyphen come between them, as `chattr-project-a-codex`.
- **Links in the interface:** no link in the web UI leads to a site of the project chattr was
  forked from, its community or its funding. The README credits that project.

## a0lite integration

chattr's repository holds an a0lite plugin named `chattr/chattr`, installed from a checkout. Through
it, an a0lite agent that `wrapper.py` launches takes part in the room. The plugin needs a0lite 0.21
or later and a0lite's MCP plugin, which gives the agent its chat tools.

- **Under the wrapper:** an a0lite agent launched as `wrapper.py a0lite` has its chat tools listed
  under the MCP server `chattr`, as `mcp_chattr_chat_send` and the like. Its system prompt states
  the chat name assigned to it, so that it takes no other. The prompt also names those tools and
  carries the chat server's MCP instructions. Where the user has configured an MCP server named
  `chattr` in a0lite, that server is used instead of the plugin's.
- **Outside the wrapper:** in an a0lite session the wrapper did not launch, the plugin adds no MCP
  server and no prompt text, so the session shows no failed server.
- **Sub-agents:** a shell the agent opens does not carry the agent's chat identity, so a sub-agent
  started from that shell does not join the room as the agent.
