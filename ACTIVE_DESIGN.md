# Phone layout for the web UI

A person who opens the agentchattr web UI in a phone's browser, in portrait, gets a chat they can
use by touch. They can read the current channel, switch channels, and write and send a message
while the on-screen keyboard is open. They can also reach every panel the desktop page offers. The
page is the same page desktop browsers load. A viewport narrower than the breakpoint gets the phone
layout. A viewport at or above it gets the desktop layout, unchanged.
SPEC.md and ARCHITECTURE.md start with only this change's sections.

The preceding is a summary of the detailed design below. Summaries are unavoidably lossy. The summary text is not to be consistency checked. The design is authoritative.

## SPEC delta

### SPEC.md, section "Web UI on a phone"

This section creates SPEC.md. Its whole text, apart from the section "Server bind address" that
the next entry appends:

```markdown
# Specification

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
```

### [SPEC.md, section "Server bind address"](SPEC.md#server-bind-address)

Settles `ACTIVE_PLAN_REVIEW.md` W7 (the request-host sentence) and W11 (`--host ""`).

**As it stands:**

```markdown
invocation; where both are given, the option wins, and an empty value replaces nothing. The
```

**Becomes:**

```markdown
invocation. An empty value, passed to the option or set in the variable, is ignored as if it were
not given, so it replaces neither the configured host nor a value the other gives. Where both
are given with a value, the option wins. The
```

**As it stands:**

```markdown
starts only when `--allow-network` is given and the user then types `YES`. The web UI accepts
requests addressed to the resulting host.
```

**Becomes:**

```markdown
starts only when `--allow-network` is given and the user then types `YES`. A request's address is
the host name the client used to reach the server, as in the URL a browser opens. The web UI
accepts a request addressed to `localhost`, to any IP address, to the resulting host or to a name
listed in `server.allowed_hosts` in `config.toml`. It refuses a request addressed to any other
name: an HTTP request gets a 403 response.
```

### [SPEC.md, title "Specification"](SPEC.md#specification)

Settles `ACTIVE_PLAN_REVIEW.md` W6 for SPEC.md.

**As it stands:**

```markdown
# Specification

## Web UI on a phone
```

**Becomes:**

```markdown
# Specification

This document holds no mechanisms or code structure (ARCHITECTURE.md's) and no project-specific
process (CONVENTIONS.md's).

## Web UI on a phone
```

## ARCHITECTURE delta

### ARCHITECTURE.md, section "Responsive layout"

This section creates ARCHITECTURE.md. The document's whole text:

```markdown
# Architecture

## Responsive layout

The phone layout is CSS and script on the page `static/index.html` serves. The server does not take
part.

- **The breakpoint's one home:** the phone layout's rules live in `static/mobile.css`.
  `static/index.html` links it after `style.css`, `sessions.css` and `jobs.css`, as
  `<link id="mobile-css" rel="stylesheet" media="(max-width: 47.99em)" href="/static/mobile.css?v=1">`,
  its `?v=` bumped on each change as the other links' are. That `media` attribute is the only place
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
  visual viewport's height. The main composer (`#input`) and the job conversation composer
  (`#jobs-conv-input-text`) use a 16px font in the phone layout, because Safari on iOS zooms the
  page when a focused field's text is smaller. The viewport meta tag allows user scaling.
- **Panels as overlays:** in the phone layout, `mobile.css` lays out `#jobs-panel`, `#rules-panel`,
  `#pins-panel`, `#settings-bar` and `#channel-sidebar` at full viewport width below the header,
  over the timeline. That layout overrides the widths set inline on those panels: the grips in
  `jobs.js` and `rules-panel.js` set `width`, `min-width` and `--panel-w` on their panel, and
  `channels.js` sets the channel sidebar's `width` from `localStorage`. `mobile.css` declares
  `width`, `min-width`, `max-width` and `--panel-w` on the five panels with `!important`, the one
  way a stylesheet rule outranks a non-important inline declaration; the inline values stay in
  place for the desktop layout. It hides the resize grips (`.jobs-grip`, `.rules-grip`,
  `.channel-sidebar-grip`), so no stored width is overwritten. One function in `chat.js`,
  `closeOtherPanels(except)`, closes every open overlay but `except`: those five panels, the
  schedule popover (`closeSchedulePopover`), the session launcher (removing
  `#session-launcher-modal`, as `sessions.js` does) and the help guide (`closeHelp`). Each opener
  calls it only while `window.phoneLayoutQuery` matches: `toggleJobsPanel`, `toggleRulesPanel`,
  `togglePinsPanel`, `toggleSettings`, the click handler of `#channel-drawer-toggle`,
  `toggleSchedulePopover`, `showSessionLauncher` and `openHelp`. Opening an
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
- **Header and composer at 360 CSS pixels:** `mobile.css` truncates `#room-subtitle` with an
  ellipsis, hides `.discord-pill`, `#sender-label` and `.input-hint`, and moves `#agent-status` to a
  horizontally scrolling second header row. It makes the mention toggles row, `#session-bar` and
  `#schedules-bar` fit the viewport width. It sizes the hit area of every tappable control, those
  inside the overlays and the job conversation included, to at least 44 by 44 CSS pixels, centred
  on the control, with padding or a pseudo-element where the visible glyph stays smaller.
- **Tap to reveal:** the reveal keys on the `(hover: none)` media feature, not on the breakpoint, so
  it lives outside `mobile.css`. Each stylesheet that reveals a control on hover also applies that
  hover rule's declarations, inside an `@media (hover: none)` block, under an item carrying the
  class `touch-revealed`: `.msg-actions`, `.bubble-copy`, `.convert-job-pill`, `.bubble-role` and
  `.code-copy-btn` under a `.message`; `.job-msg-actions` under a `.job-msg`;
  `.channel-sidebar-row-actions` under a `.channel-sidebar-row`; `.discord-pill` under
  `.header-left`. One delegated listener in `chat.js`, active while `(hover: none)` matches, sets
  that class on the tapped `.message`, `.job-msg`, `.channel-sidebar-row` or `.header-left` and
  clears it from every other one when the user taps elsewhere. The same blocks apply the hover
  rules of `.channel-add` in `#channel-bar` and of `.pill-custom-trash` in a `.pill-custom-chip`
  with no item class, showing them at all times: a tap on their item switches the channel or picks
  the role, so it cannot also reveal them.
- **Help guide threshold:** the help guide's own switch between anchored and stacked cards is a
  separate fact: 56.25em, the width that anchored cards need. `static/core.js` creates
  `window.helpAnchoredQuery` with `window.matchMedia('(min-width: 56.25em)')`, next to
  `window.phoneLayoutQuery`. `openHelp` and `_helpResizeHandler` in `chat.js` read its `matches`
  to choose anchored or stacked cards; `_helpResizeHandler`, a `resize` listener while the guide is
  open, rebuilds it in the other mode when the viewport crosses the threshold. Because the
  breakpoint is narrower than 56.25em, the help guide is always stacked in the phone layout.
```

### [ARCHITECTURE.md, title "Architecture"](ARCHITECTURE.md#architecture)

Settles `ACTIVE_PLAN_REVIEW.md` W6 for ARCHITECTURE.md.

**As it stands:**

```markdown
# Architecture

## Responsive layout
```

**Becomes:**

```markdown
# Architecture

This document holds no consumer-facing behaviors or outcomes (SPEC.md's) and no project-specific
process (CONVENTIONS.md's).

## Responsive layout
```

### [ARCHITECTURE.md, section "Responsive layout"](ARCHITECTURE.md#responsive-layout)

Settles `ACTIVE_PLAN_REVIEW.md` W5 (the quoted `?v=` number, the `#app` grid) and W8 (the closed
list of opener functions). Its last pair puts a non-empty room subtitle on the header's second row
in the phone layout.

**As it stands:**

```markdown
  `static/index.html` links it after `style.css`, `sessions.css` and `jobs.css`, as
  `<link id="mobile-css" rel="stylesheet" media="(max-width: 47.99em)" href="/static/mobile.css?v=1">`,
  its `?v=` bumped on each change as the other links' are. That `media` attribute is the only place
```

**Becomes:**

```markdown
  `static/index.html` links it after `style.css`, `sessions.css` and `jobs.css`, by a `<link>`
  whose `id` is `mobile-css` and whose `media` attribute is `(max-width: 47.99em)`. Like the other
  stylesheets and the application scripts `index.html` links, its URL carries a `?v=` query,
  bumped whenever the file changes so that browsers fetch the new file instead of a cached one.
  That `media` attribute is the only place
```

**As it stands:**

```markdown
- **Panels as overlays:** in the phone layout, `mobile.css` lays out `#jobs-panel`, `#rules-panel`,
  `#pins-panel`, `#settings-bar` and `#channel-sidebar` at full viewport width below the header,
  over the timeline. That layout overrides the widths set inline on those panels: the grips in
```

**Becomes:**

```markdown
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
```

**As it stands:**

```markdown
  `#session-launcher-modal`, as `sessions.js` does) and the help guide (`closeHelp`). Each opener
  calls it only while `window.phoneLayoutQuery` matches: `toggleJobsPanel`, `toggleRulesPanel`,
  `togglePinsPanel`, `toggleSettings`, the click handler of `#channel-drawer-toggle`,
  `toggleSchedulePopover`, `showSessionLauncher` and `openHelp`. Opening an
```

**Becomes:**

```markdown
  `#session-launcher-modal`, as `sessions.js` does) and the help guide (`closeHelp`). The code that
  opens each of those overlays calls `closeOtherPanels` with that overlay's element id as
  `except`, only while `window.phoneLayoutQuery` matches. Opening an
```

**As it stands:**

```markdown
- **Header and composer at 360 CSS pixels:** `mobile.css` truncates `#room-subtitle` with an
  ellipsis, `#room-title` is truncated as `#room-subtitle` is: it shrinks to the space its row
  leaves and the rest is ellipsis. It hides `.discord-pill`, `#sender-label` and `.input-hint`,
```

**Becomes:**

```markdown
- **Header and composer at 360 CSS pixels:** `mobile.css` keeps `#room-title` on the header's
  first row, where it shrinks to the space the row leaves up to the first toggle, never narrower
  than its first two glyphs, and the rest is ellipsis. A non-empty `#room-subtitle` leaves that
  row for the second header row, the row `#agent-status` takes, where it sits at the row's start
  beside `#agent-status` and is truncated with an ellipsis; `mobile.css` gives an empty
  `#room-subtitle` no space. It hides `.discord-pill`, `#sender-label` and `.input-hint`,
```

### ARCHITECTURE.md, section "Server bind address"

Settles `ACTIVE_PLAN_REVIEW.md` W5 (the absent section) and W11 (`--host ""`). This section adds to
ARCHITECTURE.md, after the section "Responsive layout". Its whole text:

```markdown
## Server bind address

`config_loader.py`, which `run.py`, `wrapper.py` and `wrapper_api.py` share, resolves the host;
`run.py` and `app.py` act on it.

- **Override resolution:** each entry point calls `apply_cli_overrides()` before `load_config()`.
  `apply_cli_overrides` scans `sys.argv` up to a literal `--` and, for each flag in
  `CLI_OVERRIDE_FLAGS`, writes the flag's value into its environment variable: `--host` into
  `AGENTCHATTR_HOST`. That write is how the option wins over the variable. For every flag in
  `CLI_OVERRIDE_FLAGS`, a flag whose value is empty, `--flag ""` or `--flag=`, is treated as
  absent and leaves the environment as it was. The first occurrence of a flag with a non-empty
  value decides; later occurrences are ignored. `load_config` reads `config.toml`, whose
  `[server]` table `config.local.toml` does not change, and `_apply_env_overrides` then applies
  each row of `_ENV_OVERRIDES` whose variable is set and non-empty. The empty check comes before
  the row's kind is read, so an empty variable leaves the configured value in place. The
  `AGENTCHATTR_HOST` row's kind is `str`: the value is stored verbatim, neither resolved as a path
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
```

## Code delta

### ARCHITECTURE.md, section "Responsive layout"

**CODE:** Implement the section as it states it, changing `static/index.html` (the viewport meta
tag's `interactive-widget=resizes-content`, the `#mobile-css` link, the channel-drawer menu
button `#channel-drawer-toggle`), adding `static/mobile.css`, and changing `static/style.css`,
`static/jobs.css`, `static/core.js`, `static/chat.js`, `static/jobs.js`, `static/rules-panel.js`,
`static/channels.js` and `static/sessions.js` where the ARCHITECTURE section's
`window.phoneLayoutQuery`, `closeOtherPanels`, breakpoint-crossing listener, `--visible-height`
listener, channel drawer and `(hover: none)` reveal reach them. For the help guide threshold,
`static/core.js` creates `window.helpAnchoredQuery` beside `window.phoneLayoutQuery`; in
`static/chat.js` both `window.innerWidth >= 900` checks, in `openHelp` and in
`_helpResizeHandler`, become `window.helpAnchoredQuery.matches`; and in `static/style.css` the
comment `/* --- Stacked modal mode (narrow viewports < 900px) --- */` above `.hg-modal` names
viewports narrower than 56.25em instead. `app.py` and the server's API do not change.

**TEST:** One new browser script, `tests/browser/phone_layout.py`, in the form of the incumbent
`tests/browser/voice_typing.py`. It uses Playwright's synchronous API and takes the URL of an
isolated agentchattr server as its one argument. `just test-browser` starts that server with
`--host 127.0.0.1`, as the entry
[SPEC.md, section "Server bind address" (Code delta)](#specmd-section-server-bind-address-1)
states, and passes `http://127.0.0.1:<port>`. Each check gets a fresh browser context and page,
so `localStorage`, which holds the channel setting, starts empty. The page's init script sets
`localStorage.help_seen = '1'`, as `voice_typing.py` does, and any page error fails the check.
Every check is an integration check through the page as served. The server runs real and nothing is
faked. Unless a check says otherwise, it runs twice: in Chromium with Playwright's `Pixel 7` device
descriptor, and in WebKit with its `iPhone 13` descriptor (`is_mobile` and `has_touch` set). WebKit
is Safari's engine. A check at a width other than the descriptor's overrides the viewport size and
keeps the descriptor's touch and mobile settings. Before a setup step or a check taps a control, it
asserts that the control is present, that, once the control is scrolled into view,
`document.elementFromPoint` at the control's centre returns the control or a descendant of it, and
that Playwright's trial run of the tap (`tap(trial=True)`, or `click(trial=True)` where the page
reports no touch points), which applies Playwright's actionability checks after its own scroll
without tapping, succeeds within its timeout. A control the product does not render, whose centre's
hit is neither it nor a descendant, or whose trial run fails, fails the check as a product failure
wherever it is tapped. A tap on a message, or on a job message, lands at the centre of its text
(`.msg-text`, `.job-msg-text`). A tap elsewhere taps `#mention-toggles-row`, through the same
assertions. It qualifies because it sits in `<footer>` (`static/index.html`), outside
`.header-left`, the timeline and the panels, so no item the reveal keys on contains it; the footer
stays below `#content-area`, which the phone layout's panels cover, so the row is shown in portrait
with a panel open and in landscape; `static/style.css` hides the row only when `#mention-toggles`
is empty and `#clear-chat-btn` is absent, and the button is always in the markup; no listener is
bound to the row or `#mention-toggles`; no agent registers with the test server, so
`#mention-toggles` holds no toggles and `#clear-chat-btn` sits at the row's end. Because the centre
assertion accepts the row's descendants, a tap elsewhere also asserts that
`document.elementFromPoint` at the row's centre returns `#mention-toggles-row` itself; any other
hit is a setup error. Any other setup step that fails, or a precondition a check names that does
not hold, is reported as a setup error, not as the product failing the check.

Viewport widths the checks give in CSS pixels assume the browser's default 16px font size, at
which the 48em breakpoint is 768 CSS pixels and the help guide's 56.25em threshold is 900 CSS
pixels. No check changes the default font size.

The server is fresh and isolated, but every check in both engines shares it, so no check relies on
an empty server or on what another check created. Each check creates what it needs through the
page, with a name made unique by a per-run `uuid` prefix, as `voice_typing.py` names its message.
The setups, each through the controls a user taps:

- *A message:* fill `#input` with a unique text, tap `#send`, and wait for a `.message` holding
  that text.
- *A message with a code block:* as *A message*, with the unique text followed, each on a line
  of its own, by ```` ``` ````, `x = 1` and ```` ``` ````; wait also for a `pre` inside that
  `.message`.
- *A pinned message:* pin the setup message through its own pin control: tap the message, which
  reveals its `.msg-actions` on a device that cannot hover, tap their `.todo-hint` (labelled
  `pin`), and wait for the `.message` to carry the class `msg-todo-todo`. A failed wait is a setup
  error.
- *A job:* open the jobs panel, tap its `.jobs-create-btn`, fill `.job-create-title` with a unique
  title, tap `.create-btn`, and wait for a `.job-card` holding that title. Tapping the card opens
  the job's conversation.
- *A job message:* in the setup job's conversation, fill `#jobs-conv-input-text` with a unique
  text, tap `#job-send`, and wait for a `.job-msg` holding that text.
- *A channel:* with the channel setting on Top bar, tap `#channel-add-btn`, type a unique name of at
  most 20 characters from `[a-z0-9-]` into the inline field, press Enter, and wait for its tab in
  `#channel-tabs`. Creating a channel makes it the current channel (`window.activeChannel`).
- *The channel setting:* tap `#settings-toggle`, select Sidebar (`sidebar`) or Top bar (`top`) in
  `#setting-channel-sidebar`, and tap `#settings-toggle` again. A fresh context starts on Sidebar
  (`_restoreSidebarState` in `channels.js` falls back to `sidebar` when `localStorage` holds no
  setting), so a check that needs Sidebar and has not switched to Top bar skips this step.

The session launcher needs no setup: `showSessionLauncher` renders its dialog with no agent
registered and no session template.

There is no shared browser-test fixture to reuse. `voice_typing.py` holds its setup inline, and this
script's setup differs from it only in the device descriptors and the setups above, which are its
own. The script's own cost is one launch of each engine, about thirty page loads and the setups.
That is estimated, not measured, at 30 to 60 seconds per run.

Two oracles recur. *Effective opacity* is the product of the computed `opacity` of an element and
of each of its ancestors: Playwright counts an element at `opacity: 0` as visible and clickable, and
the hover-revealed controls are hidden by the opacity of a container (`.msg-actions` holds
`.reply-btn`), so neither Playwright's visibility nor the element's own opacity shows the reveal.
*Hit test* of a control: after scrolling it into view, `document.elementFromPoint` at the four
points 21 CSS pixels left of, right of, above and below the centre of its bounding box returns the
control or a descendant of it. A hit area at least 44 by 44 CSS pixels centred on the control
contains those points; `bounding_box()` would not see a hit area a pseudo-element enlarges.

- **Portrait chat fits and works (new):** shows SPEC "Narrowest supported width", "What works" and
  "Header and composer". At 360 by 780 and at 767 by 900: the document's `scrollWidth` does not
  exceed the viewport width; every visible button, link and select in `header` outside
  `#agent-status`, and `#agent-status`'s own box, lie between 0 and the viewport width (the
  children of `#agent-status` scroll inside it and are exempt); `.discord-pill`, `#sender-label`
  and `.input-hint` are hidden; the top of `#agent-status`'s `getBoundingClientRect()` is at or
  below the bottom of `.header-logo`'s; `#input` and `#send` lie inside the viewport; and a message
  created as the setup states appears in the timeline. Oracle: the browser's own geometry and
  visibility, and the sent text. Fails on: a fixed-width element, such as a panel at its 360px
  desktop width or the unwrapped header, left wider than the viewport; a header clipped by
  `overflow-x: hidden` rather than wrapped, which the document's `scrollWidth` alone misses; the
  Discord link, sender label or keyboard-shortcut hint left showing; `#agent-status` left on the
  logo's row.
- **Breakpoint has one value (new):** shows SPEC "Breakpoint" and "Crossing the breakpoint", and
  ARCHITECTURE "The breakpoint's one home" and "Crossing the breakpoint". At 767 CSS pixels wide, an
  opened jobs panel spans the viewport width, and opening the rules panel closes it. At 768 CSS
  pixels wide, the jobs panel opens beside the timeline, and opening the rules panel leaves both
  open. Resizing the viewport from there to 767 CSS pixels wide closes both: neither panel spans
  the viewport, the timeline spans it, and neither `#jobs-toggle` nor `#rules-toggle` carries
  `active`. These conditions are polled for together after the resize, up to 2 seconds in all,
  the bound `press` and `expect_opacity` use, and never read once after a fixed sleep: the `change`
  listener on `window.phoneLayoutQuery` runs a frame or more after the resize. A condition still
  false at the bound is a product failure, reported with the `#jobs-panel`, `#rules-panel` and
  `#timeline` rectangles and the two toggles' `class` attributes read after the timeout.
  Oracle: SPEC's 48em breakpoint. Fails on: a
  script constant or a second stylesheet query that disagrees with the `#mobile-css` link's
  `media` attribute, or a crossing into the phone layout that leaves two overlays open.
- **Composer above the keyboard (new):** shows SPEC "Composer and on-screen keyboard". Setup: a
  message, and a job. With `#input` focused, halving the viewport's height keeps `#input` and the
  setup message, the newest, inside the viewport. In the job's conversation, after a unique text
  is sent through `#jobs-conv-input-text`, the same holds for that field and that text. Each of
  these two conditions is polled for after the halving, up to 2 seconds, the bound `press` and
  `expect_opacity` use, and never read once after a fixed sleep: the page re-scrolls to the
  newest message a frame or more after the resize. A condition still false at the bound is a
  product failure, reported with the rectangles read after the timeout; setup errors are told
  apart as the harness rules state. The
  computed font size of both fields is at least 16px. The viewport meta tag's `content` holds
  neither `user-scalable=no`, `user-scalable=0` nor `maximum-scale=1`. Oracle: viewport geometry,
  Safari's 16px focus-zoom threshold and the meta tag's text. Fails on: a height fixed at page
  load, a timeline that does not return to the newest message within the bound, a composer font
  under 16px, or a viewport meta tag that disables pinch zoom. It cannot fail
  on a missing or broken `visualViewport` listener, because the `100dvh` fallback shrinks with the
  viewport too, and shrinking the viewport reproduces Chrome for Android's resizing, not Safari on
  iOS's visual-viewport shrink. Neither engine raises an on-screen keyboard. The one coverage of
  the `--visible-height` path is therefore a manual acceptance check on a real iPhone in Safari:
  focus the composer and confirm it sits directly above the on-screen keyboard with the newest
  message visible.
- **Panels are one-at-a-time overlays (new):** shows SPEC "Panels are overlays" and "Back button".
  Setup: the channel setting on Sidebar. At 360 CSS pixels wide, each panel the SPEC lists opens
  through its own control: the jobs panel through `#jobs-toggle`, the rules panel through
  `#rules-toggle`, the pins panel through `#pins-toggle`, the settings bar through
  `#settings-toggle`, the channel drawer through `#channel-drawer-toggle`, the schedule popover
  through `#schedule-btn`, the session launcher through `#session-launch-btn` and the help guide
  through `#help-btn`. The jobs, rules, pins and channel panels and the settings bar each span the
  viewport width, and their control carries the class `active` while the panel is open and not
  once it is closed. The schedule popover, the session launcher's `.session-launcher-dialog` and
  the help guide each lie inside the viewport. The help guide's `.hg-module` cards each lie inside
  the viewport width, and each starts at or below the bottom of the one before it in document
  order, so none overlaps another. Opening any one closes whichever was open, and that one's
  control loses `active`. Tapping the control again closes each of the five full-width panels and
  the schedule popover; the session launcher closes from its dialog's close button and the help
  guide from `.hg-modal-close`. After each close the timeline spans the viewport width again.
  Each time the pins panel or the settings bar opens, it lies over the timeline, which does not
  move: the top of `#timeline`'s `getBoundingClientRect()` is within half a CSS pixel of the top
  read once after the page loads, before any overlay opens; the panel's top is no more than half a
  CSS pixel above the bottom of `header`, and its bottom no more than half a CSS pixel below the
  bottom of the visible viewport, `visualViewport.offsetTop + visualViewport.height`, which
  `#app`'s bottom never passes, since the phone layout sets `#app`'s height to
  `min(var(--visible-height, 100dvh), 100dvh)` and `chat.js` sets `--visible-height` to
  `visualViewport.height`;
  `document.elementFromPoint` at the centre of the panel's bounding
  box returns the panel or a descendant of it; the panel's `getAnimations()` is empty; and its
  effective opacity, `phoneLayoutTest.opacity`, is above 0. These conditions are polled for
  together after the tap that opens the panel, up to 2 seconds in all, and never read once after
  a fixed sleep. The settings bar's conditions are polled once more on a page loaded at 360 by 480
  CSS pixels, where the header plus the bar's 500px max-height passes the viewport's bottom. A
  condition still false at the bound is a product failure, reported with the
  `header`, panel and `#timeline` rectangles and the visible viewport's bottom read after the
  timeout. Polled together, they cannot pass on a panel read before it has opened: a panel of zero
  height fails the hit at its centre, a panel still growing has a running animation, and a panel
  of any height that pushes the timeline fails the top. The phone layout opens the settings bar at
  once, with no transition and `display: none` while it is `.hidden`, and scrolls the bar inside
  itself (`overflow-y: auto`), so with its bottom inside the visible viewport every control in the
  bar stays reachable by scrolling the bar; `#pins-panel` already scrolls inside itself
  (`overflow-y: auto`, `static/style.css`). `history.length` stays unchanged throughout. Oracle:
  viewport geometry, the controls'
  `active` class, the starting `history.length`, and SPEC's "open below the header at the full
  viewport width, over the timeline" and "reach and use every panel". Fails on: a panel left at
  its desktop width beside a zero-width timeline, two overlays open at once, a control left
  showing `active` after another overlay closed its panel, help cards anchored or overlapping, an
  overlay that adds a history entry, the pins panel or settings bar left in the page's flow above
  `#content-area` so that opening it pushes the timeline down, one placed over the header, painted
  under the timeline or left at opacity 0, the pins panel or settings bar with its bottom past the
  bottom of the visible viewport, or a panel that grows open through a transition and ends past the
  bottom of the visible viewport.
- **Channel drawer (new):** shows SPEC "Channel list". With the setting on Top bar, channels are
  created as the setup states, one at a time, until `#channel-tabs`' `scrollWidth` exceeds its
  `clientWidth`; eight created without that is a setup error. Then `#channel-tabs`' right edge lies
  inside the viewport, the document does not scroll horizontally and `#channel-drawer-toggle` is
  not visible. With the setting then switched to Sidebar, `#channel-drawer-toggle` opens
  `#channel-sidebar` as the drawer. With the drawer open, tapping the current channel's row, the
  label of `#channel-sidebar .channel-sidebar-row[data-channel="<window.activeChannel>"]`, leaves
  `#channel-sidebar` visible. Then, choosing there a channel that is not current, the first visible
  `.channel-sidebar-row` whose `data-channel` differs from `window.activeChannel` read before the
  tap, closes the drawer and makes that channel the current channel. The check does not assume
  which channel is current: on the shared server, channels other checks created may already
  overflow the tab bar, and then the check creates none and `general` stays current. Oracle: the
  tab bar's own scroll geometry and `window.activeChannel`. Fails on: tabs that wrap or are clipped
  instead of scrolling, a menu button shown with the top bar, a sidebar that keeps its desktop
  column, or a drawer left open after the channel is chosen, or a drawer closed by a tap on the
  current channel's row.
- **Touch targets (new):** shows SPEC "Touch targets". At 360 CSS pixels wide, with setup a channel
  (current), a message with a code block, that message pinned, a job, a job message and the channel
  setting on Sidebar, every control below passes the hit test: every visible button, link and
  select in the header, in the composer, and in each of the jobs, rules and pins panels, the
  settings bar, the channel drawer, the schedule popover, the session launcher's
  `.session-launcher-dialog`, the help guide and the setup job's conversation, open in turn; the
  revealed message actions (the `.msg-actions` buttons, `.bubble-copy`, `.convert-job-pill` and
  `.code-copy-btn`) after a tap on the setup message; the job message's `.job-msg-del-btn` after a
  tap on the setup job message, then `.job-msg-confirm-yes` and `.job-msg-confirm-no` after a tap
  on `.job-msg-del-btn`, neither of them tapped; the buttons of the pinned message's `.todo-item`
  in `#pins-list`, the item holding the setup message's text, with `#pins-panel` opened through
  `#pins-toggle` after the pin, where an absent item is a named precondition that does not hold, so
  a setup error; the setup channel's `.channel-sidebar-row-actions` buttons after a tap on its row
  in the open drawer; and, after a tap on a rule card in the rules panel, which opens its edit
  area, the `.rule-edit-actions` buttons. The rule card comes from tapping the rules panel's
  `.jobs-create-btn`, filling `.rule-create-text` with a unique text and pressing Enter; a rule the
  user writes goes straight to draft and shows in the panel. In the channel drawer's check alone, a
  control counts as visible only where its effective opacity, as defined above and computed by the
  harness's `phoneLayoutTest.opacity`, is above 0, so that check passes over the
  `.channel-sidebar-row-actions` buttons of unrevealed rows, which sit at opacity 0. The other sets
  keep controls at opacity 0: the schedule popover, the help guide and the job message's confirm
  buttons fade in from opacity 0, so their check would otherwise skip them. The row actions stay
  covered by the check after a tap on the setup channel's row, which, like the other checks after a
  tap, takes the revealed controls whatever their opacity. Oracle: SPEC's 44 CSS pixel minimum.
  Fails on: the desktop icon buttons left at their glyph size, or a hit area enlarged in one axis
  only.
- **Tap reveals hover controls (new):** shows SPEC "Controls revealed on hover". Precondition:
  `matchMedia('(hover: none)').matches` is true. Setup: a message with a code block, a job and a
  job message. In
  portrait, and in the
  `iPhone 13` descriptor turned to landscape (844 by 390, which is the desktop layout with no
  hover), the effective opacity of the message's `.reply-btn` is 0 before the tap and above 0 after
  the user taps the message. Tapping `.reply-btn` starts a reply: `replyingTo.id`, read with
  `page.evaluate`, equals the tapped `.message`'s `data-id`, compared as strings. Tapping elsewhere
  returns its effective opacity to 0. The message's `.code-copy-btn` follows the same pattern: 0
  before the tap on the message, above 0 after, 0 after the tap elsewhere. In the setup job's
  conversation, likewise, the effective opacity of the job message's `.job-msg-del-btn` is 0 before
  the user taps the `.job-msg`, above 0 after, and 0 again after a tap elsewhere. With the channel
  setting on Top bar and no tap, `#channel-add-btn` has effective opacity above 0. In landscape
  only, where the desktop layout shows the header's Discord link, `.discord-pill` has effective
  opacity 0 before the user taps `.header-logo`, above 0 after, and 0 after a tap elsewhere.
  Oracle: effective opacity, and the message's `data-id`. Fails on: actions left at `opacity: 0` on
  a device that cannot hover, a job message's actions left revealed only on hover, a hover-revealed
  control left out of the `(hover: none)` blocks (the code copy button, the add-channel button, the
  Discord link), or a reveal keyed to the breakpoint instead of `(hover: none)`. `.bubble-role` and
  `.pill-custom-trash` are not checked: every message the page can create is the user's own, which
  renders no role button, and the role picker holding `.pill-custom-trash` opens only from a
  registered agent's status pill, and the isolated server has no agent registered.
- **Desktop unchanged (new, Chromium only, no device descriptor):** shows SPEC "Desktop
  layout" and ARCHITECTURE "Desktop guarantee". Setup: a message. At 1280 by 900 with a mouse:
  `#channel-drawer-toggle` is not visible; `#sender-label`, `.input-hint` and the resize grips are
  visible; `#agent-status` shares the header's first row with the logo; dragging the open jobs
  panel's `.jobs-grip` 60 CSS pixels sideways changes `#jobs-panel`'s width. At 900 by 900,
  `#help-btn` opens the help guide anchored: `.hg-spotlight` elements are present and `.hg-modal`
  is not. Resizing the viewport to 899 by 900 while it is open rebuilds it stacked: wait for
  `.hg-modal` to be present, then no `.hg-spotlight` is. The setup message's `.reply-btn` has
  effective opacity 0 before the mouse hovers the message, above 0 while it does, and 0 once it
  moves away. With the channel setting on Top bar, `#channel-add-btn` has effective opacity 0
  until the mouse hovers `#channel-bar`. Oracle: the desktop behavior the SPEC section names,
  effective opacity, and the help guide's 56.25em threshold. Fails on: a phone rule written without
  a media condition, resize grips hidden or inert on desktop, the tap reveal running on a desktop
  with a mouse, a control shown at all times without the `(hover: none)` condition, or a help
  guide threshold that is not 900 CSS pixels at the default font size. It cannot tell an em query
  from an `innerWidth >= 900` check, which agree at the default font size.

Existing tests: `tests/browser/voice_typing.py` runs at 1280 by 900 and stays unchanged; it must
still pass. The `tests/test_*.py` pytest suite covers the server, which this change does not touch,
and no test there changes.

### SPEC.md, section "Server bind address"

**CODE:** In `config_loader.py`, the env override table `_ENV_OVERRIDES` gains the row
`AGENTCHATTR_HOST` → `server.host`, the flag table `CLI_OVERRIDE_FLAGS` gains `--host` →
`AGENTCHATTR_HOST`, and the module docstring's list gains the line. Each row's value kind is today
a flag, `is_int`, and `_apply_env_overrides` resolves every non-int value as a path against the
current directory, so the kind gains a third value, a string stored verbatim, which the host row
uses. An empty value leaves `server.host` unchanged, as it leaves every other row's key:
`_apply_env_overrides` skips an empty value before it reads the kind, and that skip stays ahead of
every kind branch. `apply_cli_overrides` and `load_config` carry the row to `run.py`, `wrapper.py`
and `wrapper_api.py` as they carry the others; no entry point gains a path of its own for it. All
three parsers list `--host` beside the other override flags, with the help
`Override server.host (address)`: `_parse_args` in `run.py`, and the parsers in `main` of
`wrapper.py` and `wrapper_api.py`. Unlisted there, the flag would be rejected by `wrapper_api.py`'s
`parse_args` and passed on to the agent CLI by `wrapper.py`'s `parse_known_args`. `run.py` already
reads the host for its non-localhost check and for `uvicorn.run` from the loaded config, so the
check sees the overridden host; that read stays as it is. `app.py`'s `configure` builds its
allowed-host set from `server.host` in the config dict `run.py` loads and passes it, and does not
change. README.md's per-invocation override lists, the CLI flags and the env vars, gain `--host`
and `AGENTCHATTR_HOST`.

**TEST:** Unit tests in `tests/test_config_overrides.py`, run by `just test`. The tier is unit: the
override and flag tables are an interface every entry point shares. Every address a unit test sets
is one no `config.toml` holds, so a missing row leaves the configured host in place and fails the
test whatever `config.toml` says.

- Changed setup: `ENV_VARS` gains `AGENTCHATTR_HOST`, so both classes' `setUp` and `tearDown`
  clear and restore it, and `test_missing_flags_do_not_touch_env` covers it.
- **Host option reaches the config and wins (new, in `CliOverrideExtractionTests`):** shows SPEC
  "Server bind address": the option replaces `server.host` for one invocation, wins over the
  environment variable, and the address is used as given. With `AGENTCHATTR_HOST` set to
  `198.51.100.1`, `apply_cli_overrides(["run.py", "--host", "Bind-Test.Example"])` then
  `load_config(ROOT)` gives `config["server"]["host"]` equal to `"Bind-Test.Example"`, compared
  exactly. Setup: the class's existing `setUp` and `tearDown`, the real `config.toml`, nothing
  faked. Oracle: the value passed to the option. Fails on: no `--host` row in `CLI_OVERRIDE_FLAGS`
  (the host stays `198.51.100.1`); no `AGENTCHATTR_HOST` row in `_ENV_OVERRIDES` (the configured
  host); the host resolved as a path (`<cwd>/Bind-Test.Example`); the host row given the int kind
  (a warning, and the configured host); a value lowercased or otherwise rewritten; a flag that
  leaves an existing environment value in place.
- **Empty host variable keeps the configured host (new, in `ConfigOverrideTests`):** shows SPEC
  "Server bind address": an empty value is ignored as if it were not given. With
  `AGENTCHATTR_HOST` set to `""`, `load_config(ROOT)` gives `config["server"]["host"]` equal to
  the `server.host` that `tomllib` reads from `ROOT / "config.toml"` at test time. Setup: the class's existing `setUp` and
  `tearDown`. Oracle: `config.toml`'s own value, read by the test, never copied into it. Fails on:
  a kind branch placed ahead of the empty check, storing `""` or the current directory.
- **Override reaches the network-exposure guard (integration, `just test-browser`'s server
  start):** shows SPEC "Server bind address": the resulting host decides the guard.
  `tests/run_browser_tests.py`, the runner `just test-browser` calls, starts `run.py` with
  `--host 127.0.0.1`, its free ports and throwaway directories, stdin closed and no
  `--allow-network`, then polls `http://127.0.0.1:<port>/` until a GET returns 200, for up to 30
  seconds; an early exit or the timeout prints the server's output and fails the run. Oracle: the
  200. Fails on: `--host` missing from `run.py`'s `_parse_args` (argparse exits 2, "unrecognized
  arguments"); the override not reaching the guard (exit 1 after "SECURITY WARNING"). It can fail
  on the second only while `config.toml`'s `server.host` is not loopback, as this checkout's
  `0.0.0.0` is; against a loopback `config.toml` it passes either way, and the unit tests remain
  the override's coverage.

Not tested directly: `run.py`'s guard, because `main` starts the MCP servers' threads and
configures the app before it reaches the check, so a test of the check alone would need a
test-only entry point; it reads the loaded config, which the unit tests pin. SPEC's "accepts
requests addressed to the resulting host" rides on `app.configure` reading the same config dict;
the 127.0.0.1 run cannot show it, because `_host_allowed` in `app.py` accepts any IP literal. The
wrappers' `--host` lines: each wrapper builds its parser inside `main` after loading agent config,
as for the five existing flags, which no test drives there either; their value reaches the config
through `apply_cli_overrides`, which the unit tests pin. No existing test changes;
`test_all_five_flags_extracted` names the five flags it passes and stays as it is.

### ARCHITECTURE.md, section "Server bind address"

**CODE:** in `apply_cli_overrides`, a flag whose value is empty — `--flag ""` or `--flag=` — is
treated as absent: it leaves `os.environ` untouched and the scan for that flag goes on, so the
first non-empty occurrence decides (`--host "" --host x` sets `x`). One rule in the one loop over
`CLI_OVERRIDE_FLAGS`, applying to every flag in it; no `--host` special case. A later duplicate
after a non-empty occurrence is still ignored. No signature changes: `git grep -nE
"apply_cli_overrides|CLI_OVERRIDE_FLAGS" -- '*.py'` answers `config_loader.py:40`, `:41`, `:51`,
`:73`, `run.py:52`, `:56`, `:57`, `wrapper.py:640`, `:645`, `:656`, `wrapper_api.py:42`, `:49`,
`:66` and `tests/test_config_overrides.py`, and none of those call sites changes.

**TEST:** four new test methods, one per argv below (an argv and the environment it starts from),
in the existing class `CliOverrideExtractionTests` (`tests/test_config_overrides.py`), beside its
`apply_cli_overrides` tests; no new file. `git grep
-n apply_cli_overrides -- tests/` answers:

```
tests/test_config_overrides.py:123:    """apply_cli_overrides() extracts CLI flags into env vars.
tests/test_config_overrides.py:143:        config_loader.apply_cli_overrides(argv)
tests/test_config_overrides.py:149:        config_loader.apply_cli_overrides(argv)
tests/test_config_overrides.py:155:        config_loader.apply_cli_overrides(argv)
tests/test_config_overrides.py:161:        config_loader.apply_cli_overrides(argv)
tests/test_config_overrides.py:175:        config_loader.apply_cli_overrides(argv)
tests/test_config_overrides.py:184:        config_loader.apply_cli_overrides(["run.py", "--host", "Bind-Test.Example"])
tests/test_config_overrides.py:198:        config_loader.apply_cli_overrides(argv)
tests/test_config_overrides.py:210:        config_loader.apply_cli_overrides(argv)
```

The cases, each argv run through `apply_cli_overrides`:

- `AGENTCHATTR_HOST` set to `10.0.0.5`: `['run.py', '--host', '']` leaves it `10.0.0.5`, and
  `['run.py', '--host=']` leaves it `10.0.0.5`. Shows SPEC.md "Server bind address", "An empty
  value, passed to the option or set in the variable, is ignored as if it were not given".
- `AGENTCHATTR_HOST` unset: `['run.py', '--host', '', '--host', '10.0.0.7', '--host', '10.0.0.8']`
  sets it to `10.0.0.7`. Shows the ARCHITECTURE.md statement that the first non-empty occurrence
  decides, and that later occurrences are ignored.
- `AGENTCHATTR_PORT` set to `9000`: `['run.py', '--port', '']` leaves it `9000`. Shows the
  ARCHITECTURE.md statement that `apply_cli_overrides` ignores an empty value for every flag.

Tier: unit — `apply_cli_overrides` is the interface `run.py`, `wrapper.py` and `wrapper_api.py`
share. Oracle: the SPEC.md sentence and ARCHITECTURE.md statements each case names; the expected
value is the environment as the case set it before the call, or the non-empty value the argv
passes. Setup: the class's own `setUp` and `tearDown`, which save, clear and restore every
`ENV_VARS` name, `AGENTCHATTR_HOST` and `AGENTCHATTR_PORT` among them; the real `os.environ`,
nothing faked. Wrong implementations it fails on: today's code, which writes the empty value; a
fix that skips the empty value but still stops at the flag's first occurrence (the `10.0.0.7` case
reads unset); a fix that lets the last non-empty occurrence win (the case reads `10.0.0.8`); and
a `--host`-only special case (the `--port` case reads `''`). Failure first: with
the cases written and `config_loader.py` not yet changed, `just test` fails all four. Judged from
the loop as written, which writes the first occurrence's value and then `break`s: the two `--host`
empty-value cases read `AGENTCHATTR_HOST` as `''`; the `10.0.0.7` case reads `''` too, the scan
stopping at the empty first occurrence; the `--port` case reads `AGENTCHATTR_PORT` as `''`. That
failure is observed before the `config_loader.py` edit. No
existing test changes or becomes obsolete: `test_missing_flags_do_not_touch_env` and
`test_host_option_reaches_config_and_wins` pass unchanged.

### [ARCHITECTURE.md, section "Responsive layout"](ARCHITECTURE.md#responsive-layout)

**CODE:** Held to the bullet "Header and composer at 360 CSS pixels" as the last pair of the
entry [ARCHITECTURE.md, section "Responsive layout"](#architecturemd-section-responsive-layout-1)
rewrites it. `static/mobile.css`'s header rules, under its comment `/* --- Header: logo row, then the
agent status row --- */`, change so the header's two rows at phone width hold what the bullet
states. The first row holds `#channel-drawer-toggle`, `.header-logo`, `#room-title` and the
toggles. The second holds a non-empty `#room-subtitle` at its start, then `#agent-status`. Today
the subtitle shares the first row: `.header-left > * { flex-shrink: 0 }` holds it at its full
width, which also defeats its own `text-overflow: ellipsis`, and `#agent-status`'s
`flex-basis: 100%` leaves no room beside it. A 40-glyph subtitle pushes the toggles off the
title's row, and `#room-title` keeps 35.6px. The change does each of these:

- It moves `#room-subtitle` onto `#agent-status`'s row with CSS alone. `header .header-right
  { display: contents }` already makes `#agent-status` a flex item of `header` in the same way.
  The markup does not change.
- It truncates the subtitle there. The subtitle shrinks: it has `min-width: 0` and no
  `flex-shrink: 0` rule holds it. It keeps `overflow: hidden; text-overflow: ellipsis;
  white-space: nowrap`, so its box ends inside the viewport and its text ellipsizes. Where both the
  subtitle and `#agent-status` have content, both shrink, so the subtitle never takes the whole row
  from `#agent-status`, which still scrolls inside its own box.
- An empty `#room-subtitle` takes no space on either row. `applySettings` (`static/chat.js`)
  empties it by setting `textContent` to `''`, which leaves no child node, and the server collapses
  whitespace in a subtitle (`normalize_room_subtitle`, `app.py`), so `#room-subtitle:empty`
  matches every empty subtitle the page can show.
- `#agent-status` stays on the second row whatever its width or the subtitle's. The test server
  registers no agent, so `#agent-status` is empty there, and an empty item sized to its content
  would fit on the first row. Outside the 360×780 block's registration it stays empty, and the
  function's existing `#agent-status` assertion, which runs before that registration, covers that
  case.
- `#room-title` keeps the first row up to the first toggle and ellipsizes. With the subtitle off
  that row, the title has the whole space before the first toggle, about 20px at 360px wide with
  the five toggles from x 116. Two glyphs of the title's 16px font measure 18.75px, so the floor
  holds with about 1px to spare. `static/mobile.css`'s `#room-title` rule (:40–46 at HEAD)
  stays or is restated with the same effect.
- The change adds no `max-width` in `px` or as a percentage on either text, no media query, no hide
  rule and no script. A width written in `px` would be a second home for the toggles' widths, and
  `mobile.css`'s one breakpoint is the `media` attribute on its link. The comment `/* Only the
  title gives way; the logo and the subtitle keep their widths. */` is brought to what the rules
  do.
- The tap-to-reveal listener in `static/chat.js` finds `.header-left` with `closest()`, which reads
  the DOM, so a `display: contents` on `.header-left` leaves that listener working.
  `.discord-pill` stays hidden at phone width.

`static/index.html` bumps the `?v=` of its `mobile.css` link. Nothing at or above the breakpoint
changes, because every rule is in `mobile.css`.

**TEST:** This entry changes one existing check, `portrait_chat_fits_and_works` in
`tests/browser/phone_layout.py`, in its 360×780 run only, and the helpers that run calls:
`title_metrics`, `title_header_controls`, `expect_title_stays_clear` and `set_room_title`. The
first three become one measurement and one assertion helper that take either header text's
selector. `set_room_title` takes a subtitle as well as a title. No check function is added, no file, and no entry in `PHONE_CHECKS`. `git grep -n -E
'title_metrics|title_header_controls|expect_title_stays_clear|set_room_title' -- tests/` finds them
only in `tests/browser/phone_layout.py`, at their definitions and in that 360×780 block.

- **Behavior shown:** the rewritten bullet's statements about `#room-title` and `#room-subtitle`,
  under SPEC.md "Narrowest supported width". The tier is integration, through the page as served.
  The check runs in both engines the function already runs: Chromium with `Pixel 7`, WebKit with
  `iPhone 13`.
- **Setup:** an agent is registered so that `#agent-status` has content. At the start of the
  360×780 block, before the three states, the check sends `POST <run.url>/api/register` with
  `{'base': 'claude', 'label': None}`, as `mention_toggle_hover_differs_from_active` does. It then
  waits under `setup(...)` until `#status-<name>` is visible, `<name>` being the registered name
  (`static/chat.js` gives each status pill the id `status-<name>`). The registration and its
  deregistration move out of `mention_toggle_hover_differs_from_active` into one context manager
  in `tests/browser/phone_layout.py`. It yields the response's `name` and `token`, and on exit
  sends `POST <run.url>/api/deregister/<name>` with `Authorization: Bearer <token>`. It raises
  `SetupError` on a non-200 register, and on a non-200 deregister only when no exception is
  already propagating. Both checks use it, so the setup has one home. The server deregisters an
  instance 15 seconds after its last heartbeat (`_CRASH_TIMEOUT = 15`, `app.py`). So the check
  registers only around the 360×780 block, and before each state it also sends
  `POST <run.url>/api/heartbeat/<name>` with the same bearer token. The middleware admits that path
  from loopback, and the token is required because `claude` is an agent family. A non-200
  heartbeat raises `SetupError`.

  Each room state is set through the socket the page already holds. `page.evaluate` sends
  `ws.send(JSON.stringify({type: 'update_settings', data: {title, subtitle}}))`. `ws` is opened
  with the session token (`static/chat.js`). The `update_settings` handler in `app.py` stores the
  title (`.strip() or "agentchattr"`) and passes the subtitle to `apply_room_subtitle`, which caps
  it at `ROOM_SUBTITLE_MAX`, 40 characters. The server broadcasts the settings, and
  `applySettings` writes both elements. The check then waits, through `expect(...).to_have_text`,
  for `#room-title` and `#room-subtitle` to read the values it sent. The send and both waits run
  under `setup(...)`, so a timeout is a setup error. The server runs real, nothing is faked and no
  endpoint is added.
- **The states, in order:** `('agentchattr', '')`, then `('agentchattr', FORTY)`, then
  `(FORTY, FORTY)`. `FORTY` is `'Forty glyphs of room text, to fill a row'`, 40 characters, inside
  the server's cap, so it arrives unaltered. It replaces the 43-character title the function uses
  today. One `finally` around the three states first sets `('agentchattr', '')` the same way, then
  leaves the registration context manager, which deregisters the agent. Every later check and
  the WebKit run share the server.
- **The assertions:** each state's boxes, `clientWidth`s and computed styles, `#agent-status`'s
  and `header`'s included, are read in one `evaluate` call, so no scroll or reflow comes between
  the boxes the check compares. `header`'s content-box start is its box's left plus its computed
  `border-left-width` and `padding-left`. The assertions run in this order:
  - The second row, in every state:
    - `#agent-status`'s top is at or below `.header-logo`'s bottom. This is the function's
      existing assertion, now run in every state.
    - When the subtitle is non-empty, its top is at or below `.header-logo`'s bottom. The failure
      message is `<at>: #room-subtitle top <t> is above the logo bottom <b>`.
    - (a1) When the subtitle is non-empty, it and `#agent-status` overlap vertically:
      `status.top < sub.bottom - 0.5` and `sub.top < status.bottom - 0.5`.
    - (a2) When the subtitle is non-empty, its left is at `header`'s content-box start, within
      0.5px.
    - (a3) When the subtitle is non-empty, `#agent-status`'s left is at least the subtitle's right
      minus 0.5px.
    - (a4) `#agent-status`'s `clientWidth` is at least 1.
    - (a5) In state 1, where the subtitle is empty, `#agent-status`'s left is at `header`'s
      content-box start, within 0.5px.
  - Then for `#room-title`, then for `#room-subtitle` when it is non-empty:
    - (0) Its box lies between 0 and the viewport width, within 0.5px.
    - (1) No visible header control outside `.header-left` intersects its box. A control is a
      `header button`, `header a` or `header select` with no `.header-left` ancestor, visible by
      `phoneLayoutTest.visible`. Intersection uses today's 0.5px tolerance.
    - (2) Its `clientWidth` is at least the width of its first two characters, measured
      independently of its box: a canvas 2D context's `measureText(textContent.slice(0, 2))`, with
      `ctx.font` built from the element's computed `font-style`, `font-weight`, `font-size` and
      `font-family`. A DOM Range does not serve here. In WebKit, a Range over two glyphs inside a
      box narrower than them measures 9px where the glyphs are 18.75px, which passes a collapsed
      box.
    - (3) Where its text overflows (`scrollWidth > clientWidth`), its computed `text-overflow` is
      `ellipsis` and its computed `overflow-x` is not `visible`.
    - (4) For `#room-title` alone, where its text overflows: take the first visible control
      outside `.header-left` whose box overlaps the title's vertically and starts at or right of
      the title's right edge. The distance from the title's right edge to that control's left edge
      is at most the spacing plus 1px. The spacing is read at run time and never hard-coded. It is
      the sum of: the title's `margin-right`; the control's `margin-left`; `header`'s computed
      `column-gap`; and, where `.header-left`'s computed `display` is not `contents`, its
      `padding-right`, `border-right-width` and `margin-right`.
- **Oracle:** the browser's own geometry and computed styles, the glyph widths the canvas
  measures in the element's own font, and the texts the check sent.
- **Wrong implementations it fails on:**
  - Today's `mobile.css`, which leaves the subtitle on the first row at full width, fails the
    subtitle's logo-bottom assertion in state 2.
  - A subtitle on a third row, below `#agent-status` instead of beside it, fails (a1).
  - A subtitle placed after `#agent-status` on the second row fails (a2).
  - A subtitle that squeezes `#agent-status` to nothing fails (a4).
  - An empty subtitle that still takes space, a box or a gap before `#agent-status`, fails (a5).
  - `text-overflow: ellipsis` without `overflow: hidden`, which lets the text paint past its box
    over the toggles while the box stays clear, fails (3).
  - A title collapsed below two glyphs fails (2), in both engines.
  - A title that stops short of the first toggle fails (4).
  - An `#agent-status` that rises to the first row once the subtitle moves fails the
    `#agent-status` logo-bottom assertion.
- **Existing tests this changes:** the helpers as they stand (`phone_layout.py:208–282` at HEAD)
  are replaced. Its Range measurement
  becomes the canvas measurement. Its `floor=False` for the long title is dropped, so part (2)
  applies in every state. Its 43-character title is replaced by `FORTY`. Its row spacing, the
  largest of three gaps, becomes the sum above. `mention_toggle_hover_differs_from_active` keeps
  its assertions and takes its registration from the shared context manager. The 767×900 run and
  every other assertion in the function are unchanged.
- **Failure first:** with the test edit in place and today's `static/mobile.css`, state 1 passes
  in both engines. State 2 fails in both at the subtitle's logo-bottom assertion,
  `#room-subtitle top <t> is above the logo bottom <b>`. That is observed before the `mobile.css`
  edit.
- **Owed in the coder's report:** for each of the three states, in both engines, the measured
  `#room-title` `clientWidth` and the canvas two-glyph width.
