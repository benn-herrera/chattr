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
  below the header's first row. The Discord link, the sender label and the keyboard-shortcut hint
  are not shown.
- **Touch targets:** in the phone layout every control a user taps has a hit area at least 44 by 44
  CSS pixels.
- **Controls revealed on hover:** on a device that cannot hover, at any width, every control the
  desktop page reveals on hover is reachable by touch. Most appear when the user taps their item
  and hide when the user taps elsewhere: a message's actions, its copy button, its convert-to-job
  button, its choose-a-role button and the copy buttons of its code blocks; a job message's
  actions; a channel's row actions; and, outside the phone layout, the header's Discord link, whose
  item is the header's logo and title. The channel bar's add-channel button and a custom role's
  delete button in the role picker show at all times instead, because a tap on their item already
  switches the channel or picks the role. A long press keeps the browser's own text selection and
  context menu.

## Server bind address

The server listens on the host that `server.host` in `config.toml` names. The `--host <address>`
option of `run.py`, or the environment variable `AGENTCHATTR_HOST`, replaces that host for one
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
