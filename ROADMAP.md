# Roadmap

## Contract

### SPEC.md states no empty-value outcome for the other override flags

`apply_cli_overrides` in `config_loader.py` ignores an empty value for every flag in
`CLI_OVERRIDE_FLAGS`: `--data-dir`, `--port`, `--mcp-http-port`, `--mcp-sse-port` and
`--upload-dir` as well as `--host`. SPEC.md states that outcome only for `--host`, in "Server bind
address"; no SPEC.md sentence states it for the other five.

### Settle SPEC.md "Web UI on a phone" vocabulary

SPEC.md "Web UI on a phone" needs these settled:

- "panels" names both the desktop layout's side panels and all eight overlays of "Panels are
  overlays";
- the channel drawer has more than one name ("channel list", "channel drawer", "sidebar (a
  drawer)"): give it one;
- "the header" is used without a definition;
- rationale and forward references move out of SPEC.md.

### ARCHITECTURE.md has no section on the `proxy_env` mode or the identity proxy

ARCHITECTURE.md describes neither `wrapper.py`'s `proxy_env` injection mode nor the identity proxy
in `mcp_proxy.py`, which adds the instance token and stamps the sender. Its "a0lite plugin" section
relies on both.

## Verification

### Verify the iOS visualViewport branch on a device

`syncVisibleHeight` in `static/chat.js` sets `--visible-height` from the visual viewport, the path
the phone layout depends on in Safari on iOS, where the on-screen keyboard shrinks only the visual
viewport. No iOS device has run it. Verified when, in Safari on an iPhone, the composer sits
directly above the open keyboard with the newest message in view, before and after a pinch zoom.

## Phone layout

### A one-line code block is 56px tall on a phone

`.msg-text pre` in `static/mobile.css` sets `min-height: 56px`, so a one-line code block in the
phone layout is 56px tall.

### Every positioned button is a stacking context at z-index 0 in the phone layout

The `:where(button, a)` rule and its `::after` hit area in `static/mobile.css` set
`position: relative; z-index: 0` on every button and link, so each positioned button is a
stacking context. `static/mobile.css` works around that per control, in the selector list below
the "Controls whose neighbours or clipping container leave no room" comment, which takes a
`min-width` and `min-height` of 44px in the layout instead of the hit area. The list grows with
each new control.

### The phone layout's `#app` grid is unmeasured outside the browser checks' viewports

The `#app` grid in `static/mobile.css` applies at every height in the phone layout. Only the
viewports `tests/browser/phone_layout.py` uses have been measured, among them 360 by 480.

### The composer placeholder is clipped mid-line at 360 by 480

At 360 by 480 the `#input::placeholder` text (`static/style.css`) is clipped mid-line inside its
own field. It is not drawn under a control.

### A wide room subtitle takes the header's second row and pushes `#agent-status` to a third

In the phone layout a non-empty `#room-subtitle` shares the header's second row with
`#agent-status`, and the subtitle keeps its content width (the `#room-subtitle` rule in
`static/mobile.css`). `ROOM_SUBTITLE_MAX` in `app.py` allows 40 characters. A subtitle of wide
glyphs, or one under a larger default font, can be wider than the row's about 344px at 360px,
and then takes the whole second row and pushes `#agent-status` to a third. No browser check
covers it: the check's 40-glyph subtitle measures about 216px.

### Hovering the newest message at phone width puts its controls below the visible timeline

Under a pointer that can hover, in a window narrower than the phone-layout breakpoint, a hovered
message reserves the controls' strip at its bubble's bottom (`static/mobile.css`). Hovering the
newest message, at the bottom of `#timeline`, grows it downward past the timeline's visible
bottom, and nothing scrolls on hover, so its controls sit behind the composer until the user
scrolls. A tap reveal does not have this: the reveal listener in `static/chat.js` scrolls a
following timeline to the bottom.

## Browser checks

### A delisted channel's row may sit in the collapsed Archive group

In the channel sidebar, `_addChannelArchive` in `static/channels.js` lists archived channels in
an Archive group that starts collapsed (`_archiveExpanded` is false). A check in `tests/browser/phone_layout.py`
that expects a delisted channel's row to be the first row would fail on a healthy build. No check
archives a channel today.

### The two engines share one server

`tests/browser/phone_layout.py` runs Chromium and WebKit against one server, so WebKit starts with
the channels Chromium created. A check that counts items depends on the order the engines ran in.

## Timeline

### The timeline stops following new messages after a smooth scroll is interrupted

`main#timeline` scrolls with `scroll-behavior: smooth` (`static/style.css`), and the scroll listener
in `setupScroll` (`static/chat.js`) sets `autoScroll` from `distFromBottom < 60` on every scroll
event, the smooth scroll's intermediate frames included. A message that arrives while the timeline
is still scrolling to a tall one, or a composer filled with several lines, leaves `autoScroll` false
short of the bottom; later messages then raise the unread badge instead of coming into view. A burst
of agent messages reaches it in normal use.

## Agent harnesses

### Chat-to-agent push replaces terminal injection

The wrapper delivers a mention by typing into the agent's terminal: tmux keystrokes in
`wrapper_unix.py` and console input in `wrapper_windows.py`. That injection is removed in
favour of a push route for each harness, with no step the agent must repeat to keep receiving
mentions.

- **Claude Code:** a local stdio MCP server that Claude Code launches carries the chat tools,
  polls chattr for mentions itself, and emits `notifications/claude/channel` only when a
  mention arrives. Claude Code channels are a research preview and need
  `--dangerously-load-development-channels`.
- **a0lite:** a listener in a0lite's `chattr` plugin wakes the agent through `kernel.answer`
  between turns, or through the `extensions.agent.more` hook mid-turn, as a0lite's
  `extensions/background.py` does.
- **The chattr server:** a token-authenticated endpoint answers with the mentions of one agent since
  a given message id.
- **Other harnesses:** every harness other than claude and a0lite is removed from `config.toml`
  and from the wrapper's built-in defaults (`_BUILTIN_DEFAULTS` in `wrapper.py`).

### An opencode harness

chattr has no opencode harness. Its push route is not yet chosen.

### The a0lite prompt section keeps the old chat name after a rename

When an agent is renamed mid-session, `wrapper.py` updates only the identity proxy's
`agent_name`. The a0lite plugin's prompt section (`chattr_section` in
`a0lite/chattr/extensions/chattr.py`) takes the name from `CHATTR_NAME`, set when the agent was
launched, and keeps the section in `chat.meta` under `chattr.section` for the rest of the chat, so
it goes on stating the old name.

### The a0lite plugin swallows exceptions silently

In `a0lite/chattr/extensions/chattr.py`, `server_instructions` returns `""` on any exception from
the server fetch, and `chattr_section` discards any exception from `chat.update`; neither records
the failure.

### The a0lite plugin's version numbers carry no meaning

`server_instructions` in `a0lite/chattr/extensions/chattr.py` sends `clientInfo.version` as a
fixed `"0.2.0"`. `a0lite/install.py` replaces the `"version"` in the installed `plugin.json` with
the checkout's commit at every install, so the `"version"` committed in
`a0lite/chattr/plugin.json` is never read.

### The a0lite installer copies git-ignored files under a clean version stamp

`a0lite/install.py` copies `a0lite/chattr/` leaving out only `__pycache__`, so git-ignored files
there, such as `.DS_Store`, are installed. The version stamp counts only `git status` changes,
which leave out ignored files, so it reports such an install as clean.

## Maintenance

### Restoring convo history on restart takes a long time

When there's long threads of chat history on multiple channels restarting the server takes a very
long time during the conversation restoration process.

### Homebrew tap installation

We already have multiple products that can be installed via our [brew tap](https://github.com/benn-herrera/homebrew-tap).
This project needs to be added to that set. This requires that the project: 

- is refactored into a conformant python module
  - standard sub-commands CLI design for running server and wrappers
  - standard linting and formatting (see ../devpro/ for example)
- stores data outside of the project directory. conversation data (~/.local/state/chattr/) and config data (~/.local/config/chattr/)
- a0lite plugin installation will need to be automatic when running the harness wrapper to launch an a0lite session
- see ../devpro/ for example of hosted homebrew-tap repo with utility targets surrounding it

### The a0lite installer depends on a git checkout

`a0lite/install.py` finds the plugin source from its own location (`CHECKOUT` is the parent of its
folder) and stamps the version with git, so it runs only from a git checkout. SPEC.md "a0lite
integration" states the plugin is "installed from a checkout". The Homebrew tap installation, with
config and data outside the repository, has to replace both.

### No runner target lints justfile recipe bodies

No runner target runs a shell linter such as shellcheck over the recipe bodies in `justfile`, so no
gate checks them.
