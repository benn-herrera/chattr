# Plan: message controls take no width at phone width

Release: none — the work lands on the `local-dev` branch.

At phone width, a chat message's reply, todo and del controls (`.msg-actions`) stop reserving
width beside the bubble, so the bubble gets the message row's width. Facts below were read at
HEAD 2106388.

## Kickoff decisions

- **Order:** P1, then P2, then the burndown section's ticket.
- **No checkpoint commit** is made with P1's done-line failing.

## Verification discipline (every package brief carries it)

Verification is proportionate to the edit: the default is reading the file. A test runs only
where the edit's correctness is genuinely in doubt, and then the smallest test that could fail.
The done-line runs once, at the package's end, after the failure-first run the package names.
P1's CSS geometry is genuinely in doubt in two engines, and only the whole `just test-browser`
covers it: between the failure-first run and the done-line, `just test-browser` may run where a
CSS change's geometry is in doubt. A done-line that fails in a check P1 adds or changes is fixed
within P1's scope and the done-line rerun. A failure outside the behavior P1 states it changes
is reported as a finding, never edited to pass. Measured battery costs: `just test` about 20
seconds, `just test-browser` about 90 seconds.

## P1 Message controls out of the row's flow at phone width

Lifetime: shipped. Rating: expert. Agent: devpro-web-app-expert.

Today `.msg-actions` is an in-flow flex item of `.message`, after `.chat-bubble`, hidden only by
`opacity: 0`; `mobile.css` lays it out as a row and gives each of its three buttons a 44 by 44
minimum, so about 150px is reserved beside every bubble at phone width, revealed or not.
`command grep -n 'msg-actions' static/style.css static/mobile.css` answers:

```
static/style.css:893:.msg-actions {
static/style.css:901:.message:hover .msg-actions {
static/style.css:906:    .message.touch-revealed .msg-actions {
static/style.css:997:#messages.delete-mode .msg-actions .delete-btn {
static/mobile.css:160:.msg-actions button,
static/mobile.css:168:.job-msg-actions.confirming .job-msg-confirm-yes,
static/mobile.css:169:.job-msg-actions.confirming .job-msg-confirm-no,
static/mobile.css:188:.msg-actions {
static/mobile.css:192:.msg-actions button {
```

Facts the placement must work with:

- `.message` is already `position: relative` (`static/style.css`, the `.message` rule at :713).
  The message markup in `static/chat.js` (:1320) gives `.message` the children `.todo-strip`,
  the `.avatar-wrap` for another sender's message only, `.chat-bubble`, and `.msg-actions`.
  A message the page's own user sends carries `.self`, which reverses the row
  (`.message.self { flex-direction: row-reverse; }`) and has no avatar.
- The strip a revealed bubble reserves, and the convert-to-job pill placed in it, are
  `(hover: none)` rules in `static/jobs.css`. `command grep -n 'touch-revealed .chat-bubble\|touch-revealed .convert-job-pill' static/jobs.css`
  answers:

  ```
  1059:    .message.touch-revealed .chat-bubble { padding-bottom: 32px; }
  1060:    .message.touch-revealed .convert-job-pill { opacity: 0.8; top: auto; bottom: 6px; }
  ```

  The pill's base rule places it at `right: 30px` inside the bubble (`static/jobs.css` :1037).
  The strip is 32px tall; the buttons' minimum is 44px (`static/mobile.css` :160-180).
- At phone width a bubble has no minimum width: `command grep -n -A1 '^\.chat-bubble {' static/mobile.css`
  answers `196:.chat-bubble {` and `197-    min-width: 0;`. A short message's bubble is
  therefore narrower than the three controls and the pill side by side, and the strip of such a
  bubble cannot hold both. The outcome below holds for short bubbles too. The controls may
  reach past the bubble's edge into the row's free space inside `.message`, or a revealed
  bubble may widen at phone width to hold them. That choice is this package's.
- The tap-to-reveal capture listener in `static/chat.js` (:350-376) reveals a `.message` on a
  tap anywhere in it, and on a tap at a hidden control it reveals the message and stops the
  click. Its selector list still names `.msg-actions button`, which a touch device wider than
  the breakpoint (a phone in landscape) still uses. The listener's code does not change. Its
  opening comment, `command grep -n 'Capture phase' static/chat.js` answering
  `349:    // Capture phase: a hidden control stays a hit target, so the first tap on one reveals its`,
  stops being true for `.msg-actions` at phone width.
- Under a pointer that can hover, the pill keeps its base placement at the bubble's top
  (`top: 6px`, `static/jobs.css` :1037, shown by `.message:hover .convert-job-pill` at :1053);
  the strip and the pill's move to it exist only under `(hover: none)`.
- The `mobile.css` link: `command grep -n 'mobile.css?v' static/index.html` answers
  `11:          href="/static/mobile.css?v=7">`.

Scope:

- `static/mobile.css`: the rules carrying out the **CODE:** part below. Every `.msg-actions`
  change lives here, so a wider viewport, a landscape phone included, keeps today's layout.
  `static/style.css` and `static/jobs.css` do not change.
- `static/chat.js`: the capture listener's two-line comment (:349-350) becomes these three
  lines, at the same indentation; no other line of `static/chat.js` changes:

  ```
      // Capture phase: a hidden control stays a hit target (except .msg-actions in the phone
      // layout, which mobile.css makes inert), so the first tap on one reveals its item and
      // every later click handler, the control's and the item's, is kept from firing.
  ```
- `static/index.html`: bump `mobile.css?v=7` to `?v=8`, or by one from whatever it holds when
  the package starts.
- `ARCHITECTURE.md`, section "Responsive layout", bullet "Tap to reveal": apply the two pairs
  below verbatim and change nothing else in the file.
- `tests/browser/phone_layout.py`: the edits the **TEST:** part names, and nothing else.

ARCHITECTURE.md pair 1, **As it stands:**

```
  A control hidden until its user reveals its item stays a hit target at all times, so a tap's
  `click` reaches it and not the item around it. The delegated listener runs on `document` in
```

**Becomes:**

```
  A control hidden until its user reveals its item stays a hit target at all times, so a tap's
  `click` reaches it and not the item around it; the one exception is a `.message`'s
  `.msg-actions` in the phone layout, below. The delegated listener runs on `document` in
```

ARCHITECTURE.md pair 2, **As it stands:**

```
  `#reply-preview`, which shortens `#timeline`, `startReply` calls `scrollToBottom` after the
  render.
```

**Becomes:**

```
  `#reply-preview`, which shortens `#timeline`, `startReply` calls `scrollToBottom` after the
  render.
  In the phone layout, `mobile.css` takes a `.message`'s `.msg-actions` out of the row's flow,
  positioned absolutely against the `.message`, so the controls reserve no width beside the
  bubble and the bubble's width is bounded only by its own `max-width`. A revealed message
  shows them at the height of the strip at its bubble's bottom, beside `.convert-job-pill`,
  overlapping neither the pill nor the bubble's content, with each button's hit area at least
  44 by 44 CSS pixels. Under a pointer that can hover, a hovered message shows them at the same
  position against the bubble's bottom; the strip is reserved, and the pill moved into it,
  under `(hover: none)` alone, so there the pill keeps its base placement and the controls may
  cover the bubble's bottom. While its message is neither revealed nor hovered, `.msg-actions` is not a
  hit target and keeps its box inside the `.message`: a tap where its buttons sit reaches what
  lies under them, and the listener reveals the message through the tap on the item.
```

### Code and test entry: ARCHITECTURE.md "Responsive layout", bullet "Tap to reveal"

**CODE:** In `static/mobile.css`, `.msg-actions` is positioned absolutely against its
`.message`, keeping its row of buttons and their 44 by 44 minimum, so it takes no width in the
row. On a `.message.touch-revealed` (the class is set only while `(hover: none)` matches) the
controls are visible and are hit targets, placed at the height of the bubble's bottom strip and
beside the convert-to-job pill, overlapping neither the pill nor `.msg-text`, and inside the
viewport. On a hovered `.message` they are visible and hit targets at the same position against
the bubble as on a revealed one; the pill keeps its base placement there, so "beside the pill"
applies to a revealed message only. This holds for a short bubble and
a long one, and for a `.self` message and another sender's. Otherwise they keep effective
opacity 0 and are not hit targets. The hidden state is more than opacity: neither a tap nor a
hovering pointer at a hidden button's position reaches the button. It keeps a box inside the
`.message` and never uses `display: none`: a tap at a hidden button's centre must land on the
message and reveal it. A strip taller than jobs.css's 32px, for revealed messages at phone
width, is allowed where the 44px buttons need it. Above the breakpoint nothing changes.

**TEST:** Integration tier throughout: each test drives the served page in Chromium (Pixel 7)
and WebKit (iPhone 13) through `just test-browser`, with nothing faked. Each oracle is the
page's own geometry and hit testing, never a value copied from the stylesheets.

1. **New check `message_controls_take_no_width(run)`**, added to `PHONE_CHECKS`; runs in both
   engines at the device's portrait viewport (phone layout). It shows the statements "the
   controls reserve no width beside the bubble and the bubble's width is bounded only by its
   own `max-width`" and "a revealed message shows them ... beside `.convert-job-pill`,
   overlapping neither the pill nor the bubble's content". It raises `SetupError` unless
   `window.phoneLayoutQuery.matches`.
   - Setup: four messages, sent first, then `settle_timeline(page)`. A long `.self` message,
     sent through `send_message(page, long=True)`. A short `.self` message, from
     `send_message(page, code_block=True)`. A long and a short message from another sender,
     posted over MCP as `SENDER` through a new setup `send_agent_message(page, text)`. That
     setup sits beside `send_decision_card`, posts with `chat_send` as that function does, and
     returns the message's locator. `send_message` gains a keyword `long=False`; with it, the
     text is the unique text followed by `FORTY` four times, space-separated. The agent's long
     message uses the same text form. Reference search: `git grep -n 'send_message(' -- tests/`
     answers lines 371 (the definition), 550, 638, 821, 929, 994 and 1085 of
     `tests/browser/phone_layout.py`. No existing call passes `long`, so none changes. A new
     check rather than more of `tap_reveals_hover_controls`: that function's landscape pass
     runs in the desktop layout, where these outcomes do not hold. The cost is one more page
     load per engine, estimated at 2 to 4 seconds.
   - `<which>` in the messages below is the message's label: `long self`, `short self`,
     `long agent`, `short agent`. The messages are checked one at a time in that order, every
     step below for one message before the next. `<button>` is `phoneLayoutTest.describe(el)`
     of the button.
   - For each long message, before any tap: the bubble's width does not change when
     `.msg-actions` is taken out of the DOM. One `evaluate` reads the `.chat-bubble` width,
     removes `.msg-actions`, reads the width again, and puts the node back where it was. The
     two widths agree within 0.5px. Otherwise `AssertionError`
     `<which>: .chat-bubble is <w>px wide with .msg-actions in place and <w2>px without it`.
     This oracle does not care which side the avatar is on.
   - For the long `.self` message alone, the bubble reaches its own `max-width`. That is the
     computed `max-width` resolved against `.message`'s content box: a percentage of
     `clientWidth` less both paddings, or a px value as given. Any other form raises
     `SetupError`. The bubble's width is at least that less 0.5px. Otherwise `AssertionError`
     `<which>: .chat-bubble is <w>px wide, under its max-width <m>px`. This catches a width
     reserved for the controls on the bubble itself (a margin or padding), which the removal
     test passes. Another sender's message is left out: at 390px its avatar leaves the bubble
     0.3px under its `max-width`.
   - For each message: `press` its `.msg-text`, then `expect_opacity` of its `.reply-btn`
     positive. For each long message, the bubble's width after the reveal equals its width
     before, within 0.5px: `<which>: .chat-bubble is <w>px wide before the reveal and <w2>px
     after`. A short bubble may widen on reveal, so it gets no such check. Then, for every
     message, each of these holds or raises its `AssertionError`:
     - the revealed `.msg-actions` is inside the viewport (`inside_viewport`): `<which>:
       .msg-actions <rect> is not inside the viewport <size>`;
     - no `.msg-actions button` rectangle intersects `.convert-job-pill`'s: `<which>: <button>
       <rect> intersects .convert-job-pill <rect>`;
     - no `.msg-actions button` rectangle intersects `.msg-text`'s: `<which>: <button> <rect>
       intersects .msg-text <rect>`.

     Then `tap_elsewhere`, and `expect_opacity` of `.reply-btn` is 0 again. Rectangle
     intersection is one new helper `intersects(a, b)`, with the 0.5px tolerance the two inline
     copies use today. Those copies, in `expect_header_text_clear` and
     `tap_reveals_hover_controls` (`command grep -n "overlap = (box" tests/browser/phone_layout.py`
     answers 263 and 958), call it instead. Their messages and results do not change.
   - Wrong implementations it fails on. Today's in-flow controls fail the removal test. A
     margin reserved on the bubble fails the `max-width` test. Controls laid over the bubble's
     last line fail the `.msg-text` test. Controls anchored to one side for every message,
     colliding with the pill on another sender's short bubble, fail the pill test. Controls
     pushed past the screen edge fail the viewport test.
   - On today's code it fails in both engines with the removal-test message for `long self`,
     `<w2>` exceeding `<w>` by about the controls' width plus the row's 8px
     gap. The later assertions pass on today's code: the in-flow controls sit beside the bubble
     and inside the viewport.
2. **Change to `a_hidden_control_takes_no_tap`** (:1083; runs at 360px in both engines). It
   shows the statement "While its message is neither revealed nor hovered, `.msg-actions` is
   not a hit target". Before the existing `tap_at_centre(page, actions.locator('.reply-btn'))`
   (:1094), add a check for each of the three `.msg-actions` buttons: after
   `scrollIntoView({block: 'center', inline: 'center'})`, as `tap_at_centre` does, read the
   button's rectangle centre; `document.elementFromPoint` there is neither the button nor
   inside it. Otherwise `AssertionError` `the unrevealed <button> receives a tap at its centre`,
   where `<button>` is `phoneLayoutTest.describe(el)` of the button.
   The function's later assertions stay as they are, and now exercise the reveal through the
   item: the tap at the hidden `.reply-btn` sets no reply and reveals the message, and the tap
   at the hidden `.delete-btn` enters no delete mode and reveals the message. Those assertions
   fail if the hidden box lies outside the `.message`, or if it is `display: none`.
   - Wrong implementation it fails on: controls moved out of flow but hidden by opacity alone.
   - On today's code it fails in both engines with `the unrevealed button.reply-btn "reply"
     receives a tap at its centre`.
3. **Change to `desktop_unchanged`** (:992; Chromium at 1280 by 900 with a mouse). It shows
   "Under a pointer that can hover, a hovered message shows them at the same position against
   the bubble's bottom". It also shows the hover half of "not a hit target". The check reuses
   its page and message rather than loading another. At the end of the function, after its
   last statement (the `#channel-add-btn` hover check, which, like the
   `set_channel_setting(page, 'top')` before it, assumes the desktop viewport), set the
   viewport to 700 by 900, below the breakpoint, and confirm the phone layout
   applies (`window.phoneLayoutQuery.matches`, otherwise `SetupError`). Hover the message, then
   move the mouse to its `.reply-btn`'s centre. `.reply-btn` has effective opacity above 0, and
   `elementFromPoint` there is the button or inside it. Otherwise `AssertionError` `at 700px
   the hovered .reply-btn does not receive the pointer: <hit>`. Move the mouse to (1, 1).
   `.reply-btn` has effective opacity 0, and `elementFromPoint` at its centre is neither it nor
   inside it. Otherwise `AssertionError` `at 700px the hidden .reply-btn receives the pointer
   at its centre`.
   - Wrong implementation it fails on: a hidden state lifted only by `.touch-revealed`, which
     fails the hovered half. It also fails controls left as hit targets while hidden.
   - On today's code it fails in Chromium with `at 700px the hidden .reply-btn receives the
     pointer at its centre`. The hovered half passes.

Existing tests pinning the behavior, unchanged:

- `touch_targets` checks the revealed `.msg-actions button`, `.bubble-copy`,
  `.convert-job-pill` and `.code-copy-btn` of a short code-block `.self` message at 360px.
  It runs in both engines, sampling 21px out from each control's centre. That is the 44px hit
  area at the new placement, and it fails where a control's hit area is covered by the pill's
  or the code-copy button's. It passes on today's code.
- `tap_reveals_hover_controls` reveals and hides `.reply-btn` and acts on it. Its landscape
  pass runs above the breakpoint and pins the unchanged wide touch layout.
- `desktop_unchanged`'s 1280px hover block pins the unchanged desktop layout.

No existing test becomes obsolete.

Failure to observe first, with the three test edits in place and today's CSS: one
`just test-browser` run shows `message_controls_take_no_width` failing in both engines,
`a_hidden_control_takes_no_tap` failing in both engines, and `desktop_unchanged` failing in
Chromium. Each fails with the message its test above states. Record each failure in the report
with its numbers, then make the `mobile.css` edit.

Done-line, run once at the package's end: `just test-browser` passes and `just test` passes.

## P2 Post-plan review

Lifetime: persistent. Rating: expert. Agent: the post-plan reviewers below.

Precondition: P1 landed.

Reviewers, given `SPEC.md`, `ARCHITECTURE.md` and `CONVENTIONS.md`, not this plan:
devpro-web-app-expert (`static/`), devpro-python-coder (`tests/browser/phone_layout.py`),
devpro-architect (structure, and ARCHITECTURE.md's claims about the code),
devpro-prompt-engineer (`ARCHITECTURE.md`). Each reviews the diff from 2106388 to P1's commit,
`git diff 2106388 <P1's commit> -- <its paths>`, limited to the paths named beside it; the
architect's paths are every path the diff touches. Each writes its review to
`.devpro-temp/review-<agent>.md`, `<agent>` its agent name (for example
`.devpro-temp/review-devpro-web-app-expert.md`); the session synthesizes them into
`ACTIVE_PLAN_REVIEW.md`.

Done-line: `ACTIVE_PLAN_REVIEW.md` exists, and the checkpoint gate passes: `just test`,
`just test-browser`, `just devpro-check-plan`.

## Post-plan burndown

The items below are drafted from `ACTIVE_PLAN_REVIEW.md`, which reviewed 373579f (P1). PB1
restructures the test file and changes no product file; PB2 fixes the placement and carries every
product, document and new-assertion change. Order: PB1, then PB2. Facts were read at HEAD 82fd9a9,
where `static/` and `tests/` are as 373579f left them. Every package brief carries the plan's
*Verification discipline*.

### PB Post-plan burndown drafting

### PB1 phone_layout.py restructure, no assertion's meaning changed

Lifetime: persistent. Rating: mechanical. Agent: devpro-web-app-expert.

Source: `ACTIVE_PLAN_REVIEW.md` R5, all but its last bullet (the todo labels, which PB2 takes)
and its `#scroll-anchor` item (declined in the facts below).

Scope: `tests/browser/phone_layout.py` alone: the module docstring (:5-8, below), the module
globals `SENDER` (its comment) and `MCP_PORT`, the functions `_chat_send`, `chat_send`, `send_decision_card`, `send_agent_message`,
`message_controls_take_no_width`, `desktop_unchanged`, `a_hidden_control_takes_no_tap` and
`main`, and one new check `hover_controls_at_phone_width`. No file under `static/` changes.

Facts:

- The 700px pass is the tail of `desktop_unchanged`.
  `command grep -n "page.set_viewport_size({'width': 700" tests/browser/phone_layout.py` answers
  `1136:    page.set_viewport_size({'width': 700, 'height': 900})`; the function's last line, the
  `assert miss is not None` at :1155, ends the pass. The lines before :1136 end with the
  `#channel-add-btn` hover check at :1132-1134.
- `desktop_unchanged` runs only in Chromium, with the `DESKTOP` device and no touch:
  `command grep -n 'desktop_unchanged, Run' tests/browser/phone_layout.py` answers
  `1345:                        desktop_unchanged, Run(browser, args.url, engine, None, DESKTOP))`,
  inside `if engine == 'chromium':` (:1343). `Run.page(width, height)` (:146) replaces the
  device's viewport with `{'width': width, 'height': height}`.
- `message_controls_take_no_width` calls the page global, and keeps doing so:
  `command grep -n 'scrollToBottom' tests/browser/phone_layout.py` answers
  `1022:    page.evaluate('() => scrollToBottom(true)')`. The review's alternative, pressing
  `#scroll-anchor`, scrolls differently: `command grep -n 'id="scroll-anchor"' static/index.html`
  answers `260:        <div id="scroll-anchor" class="hidden" onclick="scrollToBottom()">…`, and
  `scrollToBottom()` without `true` scrolls with `behavior: 'auto'` (`static/chat.js` :1415-1420),
  which `#timeline`'s `scroll-behavior: smooth` makes smooth. The product scrolls instantly for
  this reason itself: `static/chat.js` :361-362, `// A revealed .message grows by the strip its
  convert-job pill sits in. Instant: a tap` / `// landing inside #timeline's smooth scroll leaves
  it short of the bottom.` So the instant call stays, and PB1 does not take R5's `#scroll-anchor`
  item.
- The unrevealed-button hit test inlines `centreMiss`:
  `command grep -n 'centreMiss(el) {' tests/browser/phone_layout.py` answers
  `57:    centreMiss(el) {`; the inline copy is the `button.evaluate` at :1210-1216. `press` (:182)
  already reads `[phoneLayoutTest.describe(el), phoneLayoutTest.centreMiss(el)]` in one evaluate.
- The `long self` max-width check parses the computed value:
  `command grep -n 'neither % nor px' tests/browser/phone_layout.py` answers
  `1053:                raise SetupError(f"{which}: .chat-bubble's computed max-width {max_width!r} is neither % nor px")`.
  Every element is `border-box` (`static/style.css` :112).
- Behaviour keyed on label text: `command grep -n "which.startswith('long')\|which == 'long self'" tests/browser/phone_layout.py`
  answers `1025:        long = which.startswith('long')` and `1043:        if which == 'long self':`.
- The removal test finds the controls as the bubble's sibling:
  `command grep -n ":scope > .msg-actions" tests/browser/phone_layout.py` answers
  `1033:                const actions = bubble.parentElement.querySelector(':scope > .msg-actions');`.
  PB2 may move `.msg-actions` into `.chat-bubble`; this lookup then finds nothing.
- The short self message has a code block with no stated reason: :1016,
  `('short self', send_message(page, code_block=True)),`.
- The trailing hide assertion: :1084, `expect_opacity(reply, False, f'{which}: .reply-btn after a tap elsewhere')`.
  `tap_reveals_hover_controls` asserts the same after its `tap_elsewhere` (:967).
- The MCP URL is built twice: `command grep -n "MCP_PORT" tests/browser/phone_layout.py` answers
  412, 425 (`url = f'http://127.0.0.1:{MCP_PORT}/mcp'`), 1328 (`global MCP_PORT`) and 1333
  (`MCP_PORT = args.mcp_port`).
- `SENDER`'s comment, :35, reads `# Seeds a decision card over MCP: no agent family, so identity
  needs no registered session.`; `send_agent_message` (:423) posts ordinary messages as it too.
- Reference search for the MCP helpers whose signatures change:
  `git grep -n '_chat_send\|chat_send(' -- tests/browser/` answers `tests/browser/phone_layout.py`
  lines 393 and 404 (the definitions), 407, 415, 416 and 427. No other file under `tests/`
  references them (`git grep -n '_chat_send' -- tests/` answers only those lines; the other
  `chat_send(` hits under `tests/` call `mcp_bridge.chat_send`).

#### Code and test entry: ARCHITECTURE.md "Responsive layout", bullet "Tap to reveal"

**CODE:** none. The product is untouched; every check keeps the statements it shows.

**TEST:** Integration tier, `just test-browser`, as P1's. Each change keeps its check's oracle,
its failure messages and its results on today's product, except where stated.

1. **Split `desktop_unchanged`.** Its 700px pass leaves `desktop_unchanged`, which then ends at
   the `#channel-add-btn` hover check (:1134). A new check `hover_controls_at_phone_width(run)`
   holds it: it loads its own page, `page = run.page(700, 900)`, raises
   `SetupError('at 700px the phone layout does not apply')` unless
   `window.phoneLayoutQuery.matches`, sends `message = send_message(page)`, sets
   `reply = message.locator('.reply-btn')`, and then runs :1139-1155 as written, from
   `message.hover()` to the closing `assert miss is not None`. :1136-1138 (the
   `set_viewport_size` and its `SetupError`) are not copied: the page load and the check above
   replace them. `main` runs it in the `if engine == 'chromium':` block, after
   `desktop_unchanged`, with `Run(browser, args.url, engine, None, DESKTOP)`. The at-point hit
   function `miss_at_centre` stays as it is: `centreMiss` scrolls the element into view, which
   would move the message under the stationary mouse. Shows what the pass showed; its failures
   now report under its own name, and a failure earlier in `desktop_unchanged` no longer skips
   it. Cost: one more page load in Chromium, about 2 to 4 seconds.

   The module docstring's sentence on where checks run (:5-8), **as it stands:**

   ```
   Each check runs in Chromium with Playwright's `Pixel 7` descriptor and in WebKit
   with its `iPhone 13` descriptor, except "Desktop unchanged" and
   "mention_toggle_hover_differs_from_active", which run once in
   Chromium at 1280 by 900 with a mouse. Every check creates what it needs through
   ```

   **Becomes:**

   ```
   Each check runs in Chromium with Playwright's `Pixel 7` descriptor and in WebKit
   with its `iPhone 13` descriptor, except "Desktop unchanged" and
   "mention_toggle_hover_differs_from_active", which run once in
   Chromium at 1280 by 900 with a mouse, and "hover_controls_at_phone_width",
   which runs once in Chromium at 700 by 900 with a mouse. Every check creates
   what it needs through
   ```

2. **`centreMiss` in `a_hidden_control_takes_no_tap`.** The `button.evaluate` at :1210-1216
   becomes `what, miss = button.evaluate('el => [phoneLayoutTest.describe(el),
   phoneLayoutTest.centreMiss(el)]')`, and the assertion `assert miss is not None, f'the
   unrevealed {what} receives a tap at its centre'`. Its message is unchanged.
3. **Max-width without parsing.** The `long self` check (:1043-1055) resolves the bubble's
   computed `max-width` in the bubble's own context, whatever its form: one `evaluate` reads
   the bubble's computed `width`, then appends to the bubble's `parentElement` a probe `div`
   styled `flex: none; width: 100%; padding: 0; border: 0`, with the bubble's computed
   `box-sizing` and its computed `max-width` copied onto it, reads the probe's computed
   `width`, removes the probe and returns both. The assertion and its message are unchanged:
   `<which>: .chat-bubble is <w>px wide, under its max-width <m>px`. The `SetupError` for a
   form other than `%` or `px` goes. What it catches, with every box `border-box` and the
   bubble's `max-width` 85% of the row's content: a reservation outside the bubble — a margin
   on it, or anything else taking row width the removal test does not remove — wider than the
   row's slack of 15%, which holds the bubble under its `max-width`. It does not catch padding
   reserved inside the bubble (under `border-box` the bubble's width stays at its `max-width`),
   nor a margin within the 15% slack.
4. **Flags, not label text.** The case list becomes 4-tuples `(which, message, long,
   at_max_width)`: `('long self', …, True, True)`, `('short self', …, False, False)`,
   `('long agent', …, True, False)`, `('short agent', …, False, False)`. `long` gates the
   removal and reveal-width checks; `at_max_width` gates the max-width check. `which` is used
   only in messages.
5. **Short self without a code block:** `('short self', send_message(page), False, False)`. A
   plain one-line message is the narrowest self bubble, the case the pill and viewport checks
   are for; `touch_targets` keeps the code-block message.
6. **Removal test lookup:** `bubble.parentElement.querySelector(':scope > .msg-actions')`
   becomes `bubble.closest('.message').querySelector('.msg-actions')`; the node still goes back
   to its own parent before its own next sibling. Passes wherever PB2 puts `.msg-actions`.
7. **Trailing hide assertion deleted** (:1084); the `tap_elsewhere(page)` before it stays, so
   each message is measured with no other revealed. Survivor: `tap_reveals_hover_controls`'s
   hide assertion.
8. **One MCP URL, one tool call.** `main` sets a module global `MCP_URL =
   f'http://127.0.0.1:{args.mcp_port}/mcp'` in place of `MCP_PORT` (its `global` line changes
   with it). `_chat_send(url, arguments)` and `chat_send(url, arguments)` become
   `_call_tool(tool, arguments)` and `call_tool(tool, arguments)`, which call the named MCP tool
   at `MCP_URL` (the thread wrapper as `chat_send` has it) and return the tool's text, raising
   `SetupError(f'{tool} {arguments!r} returned {text}')` when `result.isError`. A new
   `chat_send(arguments)` calls `call_tool('chat_send', arguments)` and returns the `id=` number
   as today, raising `SetupError(f'chat_send {arguments["message"]!r} returned {text}')` when the
   text holds no `id=`. `send_decision_card` and `send_agent_message` drop their `url` lines and
   call `chat_send(arguments)`. PB2's rule-proposal setup calls `call_tool`.
9. **`SENDER`'s comment** becomes `# Posts over MCP as a sender other than the page's user: no
   agent family, so identity needs no registered session.`

Existing tests: none obsolete; every check's verdict on today's product is unchanged.

Failure to observe first: none. PB1 adds no check for new behavior, and every check passes on
today's product before and after it.

Done-line, run once at the package's end: `just test-browser` passes, `hover_controls_at_phone_width
chromium` among its `PASS` lines.

Closes in one commit: its edits and its status row set `landed` (the session sets the row).

### PB2 Message controls inside the bubble's strip at phone width, and proposal cards clear

Lifetime: shipped. Rating: expert. Agent: devpro-web-app-expert.

Precondition: PB1 landed.

Source: `ACTIVE_PLAN_REVIEW.md` R1, R2, R3, R4, R6, and R5's last bullet (the todo labels).

One package: R1-R4 and R6 edit the same `mobile.css` rules, ARCHITECTURE.md paragraph and check,
and close in one commit.

Starting state: PB2's first attempt is in the working tree, uncommitted: a CSS-only placement in
`static/mobile.css`, the `chat.js` comment, the `index.html` bumps for `chat.js` and `mobile.css`,
ARCHITECTURE.md pair 1 applied as written and pair 2 in its first draft, and the **TEST:** edits
1-4. It passed the
done-line and failed acceptance on the three amendments below. The executor continues from that
tree and does not revert it (`git diff` shows it). The failure-first run already observed for the
existing test edits stands; the 360px pass of **TEST:** item 1 is new and needs its own
observation on that tree before any edit made to pass it.

Amendments settled after the first attempt (layout calls delegated to the session):

- One home per value. The CSS-only route's offsets restate five `style.css` values in
  `mobile.css`: `.message`'s side padding (10px) and bottom padding (2px), `.todo-strip`'s width
  (3px), the row's gap (8px), `.avatar-wrap`'s width (32px) and the bubble's `max-width` (85%).
  `style.css` declares each once as a custom property on `.message`, its own rules read them, and
  `mobile.css`'s offsets calc from them.
- Widening. Every revealed or hovered bubble at phone width widens to its `max-width`
  (`width: 100%`), its own and another sender's alike, not only a bubble too narrow for the
  controls.
- 360px, the narrowest width SPEC.md supports. The controls and the pill fit inside a revealed
  short other-sender bubble there with each todo label. If they cannot, the revealed pill at
  phone width may sit nearer the bubble's end edge than `jobs.css`'s `right: 30px`, set in
  `mobile.css`; that gap serves `.bubble-copy`, which sits at the bubble's top. Allowed, not
  required.

Decisions settled for this package, not reopened: revealed controls lie inside the bubble's
rectangle, in its bottom strip, at the bubble's start edge, away from `.convert-job-pill` at its
end, for own and other-sender, short and long messages (R2). At phone width the strip is
reserved for a revealed and a hovered message alike, and its height has one home (R3). Resolved
proposal cards are not covered: their controls stay in flow, or room is reserved for them (R1).
Every changed static file's `?v=` is bumped, `chat.js` included (R6).

Scope:

- `static/mobile.css`: the **CODE:** part below. The comment above `.chat-bubble ~ .msg-actions`
  names the custom properties its offsets read, not their values.
- `static/chat.js`: the capture listener's comment (:348-350) becomes these three lines, at the
  same indentation:

  ```
      // Capture phase: a hidden control stays a hit target (except .msg-actions in the phone
      // layout, which mobile.css removes from hit testing), so the first tap on one reveals its
      // item and every later click handler, the control's and the item's, is kept from firing.
  ```

  If the executor takes the markup route below, the chat message template (:1321) also moves
  `<div class="msg-actions">…</div>` to the end of `.chat-bubble`'s children. No other line
  changes; the proposal templates (:1209, :1234) keep `.msg-actions` outside their card.
- `static/style.css`: on the CSS-only route (the one the working tree takes), the custom
  properties of the first amendment, declared on `.message`, and the rules that read them: the
  `.message` rule's `padding` (:716) and `gap` (:717) in the rule at :713-722, `.todo-strip`'s
  `width` (:913-914), `.avatar-wrap`'s `width` (:730-732) and `.chat-bubble`'s `max-width`
  (:843). Every property but one holds the literal it replaces. The bubble's `max-width`
  property holds the unitless fraction `0.85`: `style.css` reads it as `calc(var(…) * 100%)`,
  which computes to the same 85%, and `mobile.css` as `calc(var(…) * (100% - 2 * <side-padding
  property>))`, because a percentage in `mobile.css`'s `left` resolves against `.message`'s
  padding box, not its content box. So the desktop's computed geometry does not change. On the markup route, the rule or rules keeping `.msg-actions`
  beside the bubble above the breakpoint, as today.
- `static/jobs.css`: unchanged. Its 32px `(hover: none)` strip still serves a touch device above
  the breakpoint.
- `static/index.html`: bump `chat.js?v=291` to `?v=292` and `mobile.css?v=8` to `?v=9` (the
  working tree has both), and `style.css?v=269` to `?v=270` (or by one from whatever it holds
  when the package resumes).
- `ARCHITECTURE.md`, section "Responsive layout", bullet "Tap to reveal": the pairs below,
  verbatim; nothing else in the file changes. Pairs 1 and 2 are written against the committed
  file and are already in the working tree: they are not reapplied. Apply pair 3, which brings
  the working tree's first draft of pair 2 to pair 2's final text, and pair 4 if the pill moves.
- `tests/browser/phone_layout.py`: the **TEST:** part's edits, and nothing else.

Facts:

The `mobile.css` line numbers below describe HEAD; the working tree has moved them (:155,
:182-183, :188-189). No action follows from that.

- Today's phone-width placement, `command grep -n 'msg-actions\|touch-revealed\|44px\|22px' static/mobile.css`:

  ```
  151:    inset: min(0px, calc(50% - 22px));
  160:.msg-actions button,
  168:.job-msg-actions.confirming .job-msg-confirm-yes,
  169:.job-msg-actions.confirming .job-msg-confirm-no,
  178:    min-width: 44px;
  179:    min-height: 44px;
  184:    height: 44px;
  185:    min-width: 44px;
  190:.msg-actions {
  198:.message:hover .msg-actions,
  199:.message.touch-revealed .msg-actions {
  203:.message.touch-revealed .chat-bubble {
  204:    padding-bottom: 44px;
  208:.message.touch-revealed:not(.self) .chat-bubble {
  212:.msg-actions button {
  ```

  `.msg-actions` (:190-196) is `position: absolute; left: 0; bottom: 0; pointer-events: none`;
  :198-200 restores `pointer-events: auto` on hover or reveal; :208-210 widens another sender's
  revealed bubble to `width: 100%`. :151 is the 44px hit area's half (the `:where(button,
  a)::after` rule, :146-152); :178-179 the touch-target minimum; :184-185 `select`'s size; :204
  the strip. Each writes the touch-target size by hand.
- The strip in `jobs.css`, `command grep -n 'touch-revealed .chat-bubble\|touch-revealed .convert-job-pill\|^\.message:hover .convert-job-pill' static/jobs.css`:

  ```
  1055:.message:hover .convert-job-pill { opacity: 0.8; }
  1059:    .message.touch-revealed .chat-bubble { padding-bottom: 32px; }
  1060:    .message.touch-revealed .convert-job-pill { opacity: 0.8; top: auto; bottom: 6px; }
  ```

  :1059-1060 sit in `@media (hover: none)` (:1058). The pill's base rule (:1037-1040) is
  `position: absolute; top: 6px; right: 30px`. Under a mouse the pill stays at the bubble's top.
- Containing blocks: `.message` is `position: relative` (`static/style.css` :719), and so is
  `.chat-bubble` (`static/style.css` :846, in the rule at :837). `.msg-actions` is today a child
  of `.message` after `.chat-bubble` (`static/chat.js` :1321), so an absolutely positioned
  `.msg-actions` resolves against `.message`, the row, not the bubble: `left: 0` is the row's
  left padding edge, under another sender's avatar and left of a short own bubble.
- Proposal cards: `command grep -n 'class="msg-actions"' static/chat.js` answers 1209, 1234 and
  1321. At 1209 (job proposal) and 1234 (rule proposal) `.msg-actions` follows a `.proposal-card`
  and is rendered only once the proposal is resolved; there is no `.chat-bubble`. The resolved
  card holds `.proposal-header`, its text (`.proposal-title` and `.proposal-body`, or
  `.rule-proposal-text`) and `.proposal-status-resolved`. A `.message` is `display: flex`
  (`static/style.css` :712-713), and the `.message.proposal-msg` rule (:2329-2333) adds
  `justify-content: center; align-items: center; padding: 8px 16px`.
- A rule proposal resolves through the page: `chat_rules(action='propose', sender, rule)`
  (`mcp_bridge.py` :777) posts a pending `rule_proposal` card; its `.proposal-request-changes`
  button "Add to drafts" calls `resolveRuleProposal(id, 'draft')` (`static/rules-panel.js` :477),
  the server sets `status` to `drafted` and broadcasts an `edit` (`app.py` :1939-1966), and the
  page re-renders the card in place (`static/chat.js` :940-960) with its `.msg-actions`. A job
  proposal's Accept updates its card without `.msg-actions` until a reload
  (`static/jobs.js` :1700-1706), so the test uses the rule proposal.
- Todo labels: `command grep -n -A4 'function todoStatusLabel' static/chat.js` answers
  `3174:function todoStatusLabel(status) {`, `3175-    if (!status) return 'pin';`,
  `3176-    if (status === 'todo') return 'done?';`, `3177-    return 'unpin';`. A press on
  `.todo-hint` calls `todoCycle` (:3180), which round-trips the server; `updateTodoState`
  (:3208-3221) then sets the label.
- Delete mode moves every direct child of a `.message` but `.delete-radio` by `translateX(30px)`
  and hides `.msg-actions .delete-btn` (`static/style.css` :989-999): both hold for a
  `.msg-actions` inside `.chat-bubble`, which moves with the bubble.
- `ARCHITECTURE.md` :14-15 (bullet "The breakpoint's one home") requires a changed static file's
  `?v=` bumped; `command grep -n 'chat.js?v\|mobile.css?v\|style.css?v' static/index.html`
  answers `7:…style.css?v=269">`, `11:…mobile.css?v=8">`, `404:…chat.js?v=291"></script>`.
  373579f changed `static/chat.js` and left `?v=291`.
- `ARCHITECTURE.md` :129 (`cover the bubble's bottom. While its message is neither revealed nor
  hovered, \`.msg-actions\` is not a`) is 103 characters; the file wraps at 100.

ARCHITECTURE.md pair 1, **As it stands:**

```
- **Tap to reveal:** the reveal keys on the `(hover: none)` media feature, not on the breakpoint, so
  it lives outside `mobile.css`. Each stylesheet that reveals a control on hover also applies that
```

**Becomes:**

```
- **Tap to reveal:** the reveal keys on the `(hover: none)` media feature, not on the breakpoint, so
  it lives outside `mobile.css`, apart from the phone layout's placement of `.msg-actions` and of
  the strip it sits in, below. Each stylesheet that reveals a control on hover also applies that
```

ARCHITECTURE.md pair 2, **As it stands:**

```
  In the phone layout, `mobile.css` takes a `.message`'s `.msg-actions` out of the row's flow,
  positioned absolutely against the `.message`, so the controls reserve no width beside the
  bubble and the bubble's width is bounded only by its own `max-width`. A revealed message
  shows them at the height of the strip at its bubble's bottom, beside `.convert-job-pill`,
  overlapping neither the pill nor the bubble's content, with each button's hit area at least
  44 by 44 CSS pixels. Under a pointer that can hover, a hovered message shows them at the same
  position against the bubble's bottom; the strip is reserved, and the pill moved into it,
  under `(hover: none)` alone, so there the pill keeps its base placement and the controls may
  cover the bubble's bottom. While its message is neither revealed nor hovered, `.msg-actions` is not a
  hit target and keeps its box inside the `.message`: a tap where its buttons sit reaches what
  lies under them, and the listener reveals the message through the tap on the item.
```

**Becomes:**

```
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
```

ARCHITECTURE.md pair 3, against the working tree's first draft of pair 2, **As it stands:**

```
  start edge, clear of `.convert-job-pill` at its end and of the bubble's content. A bubble too
  narrow to hold them, and on reveal the pill beside them, widens as far as its `max-width`
  allows. A resolved proposal card, which has no bubble, shows its controls clear of the card's
  text. While its message is neither revealed nor hovered, `.msg-actions` takes
```

**Becomes:**

```
  start edge, clear of `.convert-job-pill` at its end and of the bubble's content. Every revealed
  or hovered bubble, its own and another sender's alike, widens to its `max-width`. The offsets
  placing the controls read the row's padding and gap, the widths of `.todo-strip` and
  `.avatar-wrap` and the bubble's `max-width` from custom properties `style.css` declares once on
  `.message`. A resolved proposal card, which has no bubble, shows its controls clear of the
  card's text. While its message is neither revealed nor hovered, `.msg-actions` takes
```

ARCHITECTURE.md pair 4, only if `mobile.css` moves the revealed pill, against pair 1's applied
text, **As it stands:**

```
  it lives outside `mobile.css`, apart from the phone layout's placement of `.msg-actions` and of
  the strip it sits in, below. Each stylesheet that reveals a control on hover also applies that
  hover rule's declarations, inside an `@media (hover: none)` block, under an item carrying the
  class `touch-revealed`: `.msg-actions`, `.bubble-copy`, `.convert-job-pill`, `.bubble-role` and
  `.code-copy-btn` under a `.message`; `.job-msg-actions` under a `.job-msg`;
  `.channel-sidebar-row-actions` under a `.channel-sidebar-row`; `.discord-pill` under
  `.header-left`. One delegated listener in `chat.js`, active while `(hover: none)` matches, sets
  that class on the tapped `.message`, `.job-msg`, `.channel-sidebar-row` or `.header-left` and
```

**Becomes:**

```
  it lives outside `mobile.css`, apart from the phone layout's placement of `.msg-actions`, of the
  strip it sits in and of the revealed pill in that strip, below. Each stylesheet that reveals a
  control on hover also applies that hover rule's declarations, inside an `@media (hover: none)`
  block, under an item carrying the class `touch-revealed`: `.msg-actions`, `.bubble-copy`,
  `.convert-job-pill`, `.bubble-role` and `.code-copy-btn` under a `.message`; `.job-msg-actions`
  under a `.job-msg`; `.channel-sidebar-row-actions` under a `.channel-sidebar-row`; `.discord-pill`
  under `.header-left`. One delegated listener in `chat.js`, active while `(hover: none)` matches,
  sets that class on the tapped `.message`, `.job-msg`, `.channel-sidebar-row` or `.header-left` and
```

#### Code and test entry: ARCHITECTURE.md "Responsive layout", bullet "Tap to reveal"

**CODE:** At phone width, for a chat message (one with a `.chat-bubble`), revealed or hovered,
the controls lie inside the bubble's rectangle, in the strip at its bottom, at its start (left)
edge, every button before `.convert-job-pill` and, on a revealed message, level with it; clear
of `.msg-text` and `.bubble-header`; inside the viewport. This holds for a `.self` message and
another sender's, short and long, and for each of the three todo labels. The strip is reserved
on `.message.touch-revealed` and `.message:hover` alike; its height and the touch-target size are
one custom property declared once in `mobile.css`, which the hit-area inset (:151), the
touch-target minimum (:178-179), `select`'s size (:184-185) and the strip read. Every revealed or
hovered bubble, `.self` and another sender's alike, widens to its `max-width` (`width: 100%`); an
unrevealed bubble's width does not depend on the controls. Every `style.css` value the placement
depends on — `.message`'s side and bottom padding, the row's gap, `.todo-strip`'s and
`.avatar-wrap`'s widths, the bubble's `max-width` — is a custom property declared once on
`.message` in `style.css`, read there by the rules that used the literal and by `mobile.css`'s
offsets; `mobile.css` writes none of those values itself. A
resolved proposal card's controls, revealed or hovered, lie clear of the card's header, text and
status, inside the viewport: either they stay in the row's flow beside the card or room is
reserved for them. The hidden state is unchanged: `pointer-events: none`, effective opacity 0, a
box inside the `.message`, never `display: none`.

Mechanism, the executor's choice: a CSS-only placement in `mobile.css`, or the markup route —
`.msg-actions` moved to the end of `.chat-bubble` in the chat message template (`static/chat.js`
:1321), so the bubble is its containing block, with a `style.css` rule keeping the layout above
the breakpoint what it is today: the controls beside the bubble, not over it. Either way above
the breakpoint nothing changes, a landscape phone included. At 360px the three controls, with
each todo label, and the revealed pill fit inside a short other-sender bubble at its
`max-width`. Where they do not, the revealed pill at phone width may move nearer the bubble's end
edge than `right: 30px`, by a `mobile.css` rule under `(hover: none)` on
`.message.touch-revealed .convert-job-pill`; allowed, not required. If they still do not fit,
stop and report the widths as a finding; do not shrink a control under its 44 by 44 hit area.

**TEST:** Integration tier throughout, through `just test-browser`, nothing faked; each oracle is
the page's own geometry and hit testing, never a value copied from the stylesheets. "Inside"
and "intersects" carry `intersects`' 0.5px tolerance: a rectangle `a` is inside `b` when
`a.left >= b.left - 0.5`, `a.right <= b.right + 0.5`, `a.top >= b.top - 0.5` and
`a.bottom <= b.bottom + 0.5`; that is one new helper `inside(a, b)` beside `intersects`.
`inside_viewport` (:313), today the one containment test, written for the viewport alone,
becomes a call of `inside` with the rectangle `{left: 0, top: 0, right: width, bottom: height}`
of `page.viewport_size`, so containment is written once; its callers and results do not change.
`<button>` is `phoneLayoutTest.describe(el)` of the button, `<rect>` a rectangle's JSON.

1. **Change to `message_controls_take_no_width`** (both engines, portrait). Shows "show the
   controls inside the bubble, in that strip, at the bubble's start edge, clear of
   `.convert-job-pill` at its end and of the bubble's content". After the reveal, the per-button
   assertions become, in this order, for each `.msg-actions button`:
   - inside the `.chat-bubble`'s rectangle: `<which>: <button> <rect> is not inside .chat-bubble
     <rect>`;
   - its vertical span overlaps the pill's: `<which>: <button> <rect> is not level with
     .convert-job-pill <rect>`;
   - its right edge is at or left of the pill's left edge plus 0.5px: `<which>: <button> <rect>
     is not before .convert-job-pill <rect>`. This replaces the pill-intersection assertion,
     which the last two together imply;
   - the `.msg-text` intersection assertion, unchanged.

   The `.msg-actions` viewport assertion stays before them. The case tuples gain a fifth flag,
   `cycles_todo`, true for `short agent` alone, the narrowest bubble (its avatar takes row
   width). For it, after those assertions pass, press its `.todo-hint`, wait until the label
   differs from the one before (`expect(hint).not_to_have_text(before)`), and run the viewport
   and per-button assertions again; then once more, for the third label. Only this case's
   messages carry the label: `<which> (<label>): …`, `<label>` the `.todo-hint` text; every
   other case's messages open `<which>: ` as above.

   A 360px pass follows the device-width cases, in both engines: a second page,
   `run.page(360)` (portrait, 360 wide, the device's height), with the same `SetupError` check;
   one short message from another sender, `send_agent_message(page, unique('Phone agent'))`;
   `scrollToBottom(true)` and `settle_timeline(page)` as above; `press` its `.msg-text` and
   `expect_opacity` of its `.reply-btn` positive; then the viewport and per-button assertions
   (inside, level, before, `.msg-text`) for `pin`, and after each `.todo-hint` press for `done?`
   and `unpin`, exactly as the `cycles_todo` case runs them. The working tree has those
   assertions and the todo-cycle loop as a closure inside the per-case loop; they become one
   module function, `assert_controls_placed(page, message, which, cycle_todo=False)`, which the
   per-case loop and the 360px pass both call: with `cycle_todo` it runs the assertions for the
   current label and after each of two `.todo-hint` presses, messages `<which> (<label>): …`;
   without it, once, messages `<which>: …`. Its `which` is `360px short agent`,
   so messages read `360px short agent (<label>): …`. Cost: one more page load per engine, about
   2 to 4 seconds.
   - Wrong implementations it fails on. Controls placed against the row (today's `left: 0`)
     fail "inside" for `long self`. A placement at the bubble's top (`top: 0`) fails "level". A
     placement at the bubble's end fails "before". A bubble that does not widen for the
     controls fails "inside" or "before" on a short bubble. A row that fits `pin` but not
     `done?` or `unpin` fails on the cycled labels. A placement that fits at 390 and 412 but not
     at 360 fails the 360px pass.
   - On today's code (after PB1) it fails in both engines with `long self: button.reply-btn
     "reply" <rect> is not inside .chat-bubble <rect>`.
2. **New check `resolved_proposal_keeps_its_text_clear(run)`**, in `PHONE_CHECKS`, both
   engines at the device's portrait viewport; `SetupError` unless
   `window.phoneLayoutQuery.matches`. Shows "A resolved proposal card, which has no bubble,
   shows its controls clear of the card's text."
   - Setup: a new setup `propose_rule(page, text)` beside `send_agent_message`. Inside
     `with setup('a rule proposal'):` it calls `call_tool('chat_rules', {'action': 'propose',
     'sender': SENDER, 'rule': text})`, raises `SetupError(f'chat_rules propose returned
     {text}')` unless the returned text starts with `Proposed rule` (the success return,
     `mcp_bridge.py` :821, `return f"Proposed rule #{result['id']}: ...`), and returns
     `page.locator('.message.proposal-msg').filter(has_text=text)` once its count is 1.
     The check proposes `unique('Phone rule')`, presses the card's `.proposal-request-changes`
     ("Add to drafts"), waits for the card's `.proposal-status-resolved` and `.msg-actions`
     (count 1 each, the re-rendered card), `settle_timeline(page)`, presses its
     `.rule-proposal-text` and `expect_opacity` of its `.reply-btn` positive. A separate check,
     not a case of `message_controls_take_no_width`, so each shows its own failure first. Cost:
     one more page load per engine, about 2 to 4 seconds.
   - Assertions: `.msg-actions` inside the viewport (`resolved proposal: .msg-actions <rect> is
     not inside the viewport <size>`); then for each `.msg-actions button`, and for each of
     `.proposal-status-resolved`, `.rule-proposal-text` and `.proposal-header` in that order, no
     intersection: `resolved proposal: <button> <rect> intersects <part> <rect>`.
   - Wrong implementation it fails on: the proposal's controls placed by the chat message's
     out-of-flow rule with no room reserved, as today.
   - On today's code it fails in both engines with `resolved proposal: button.reply-btn "reply"
     <rect> intersects .proposal-status-resolved <rect>`.
3. **Change to `hover_controls_at_phone_width`** (PB1's check; Chromium, 700 by 900, mouse).
   Shows "A revealed message and a hovered one alike reserve the strip … and show the controls
   inside the bubble … at the bubble's start edge, clear of … the bubble's content". After its
   hovered-hit assertion and before the mouse leaves, for each `.msg-actions button`: inside
   the `.chat-bubble` (`at 700px: <button> <rect> is not inside .chat-bubble <rect>`), no
   intersection with `.msg-text` and then `.bubble-header` (`at 700px: <button> <rect>
   intersects <part> <rect>`); then the start-edge test
   `actions.left - bubble.left < bubble.right - actions.right`, `actions` and `bubble` the
   rectangles of `.msg-actions` and `.chat-bubble` (`at 700px: .msg-actions <rect> is not at
   the start edge of .chat-bubble <rect>`). The start edge is the left edge for a `.self`
   message and another sender's alike: the pill marks the end, at `right: 30px` in both
   (`static/jobs.css` :1037-1040), and no stylesheet sets `direction`, so there is no mirror.
   No pill assertion: under a mouse the pill stays at the bubble's top.
   - Wrong implementations it fails on: a strip reserved under `(hover: none)` alone, whose
     hovered controls cover the last line; controls placed against the row.
   - On today's code it fails with `at 700px: button.reply-btn "reply" <rect> is not inside
     .chat-bubble <rect>`.
4. **Change to `desktop_unchanged`** (Chromium, 1280 by 900). Pins the unchanged desktop
   layout against the markup route. In the 1280px hover block, after `expect_opacity(reply,
   True, '.reply-btn while hovered')`, no `.msg-actions button` rectangle intersects the
   message's `.chat-bubble`: `at 1280px the hovered <button> <rect> intersects .chat-bubble
   <rect>`. Passes on today's code: an invariant, not a failure to observe.
   - Wrong implementation it fails on: `.msg-actions` moved into the bubble with no rule keeping
     it beside the bubble on the desktop.

The `style.css` custom properties change no behavior and get no test of their own: a test of
their values would copy them from the stylesheet. The desktop's computed geometry is pinned by
`desktop_unchanged` (its 1280px hover block and **TEST:** item 4's no-intersection assertion)
and by the substitution itself, checked by reading the `style.css` diff: each property's
declared value is the literal it replaces (the `max-width` fraction `0.85` read as
`calc(var(…) * 100%)`, the same 85%), and each rule that held the literal now reads the
property. The executor's report lists each property, its declared value, the literal it
replaced and the rules that read it.

Existing tests pinning the behavior, unchanged: `touch_targets` (the revealed `.msg-actions
button` hit areas of a short code-block `.self` message at 360px, both engines);
`a_hidden_control_takes_no_tap` (the hidden state: no tap at a hidden button's centre, the tap
revealing through the item); `tap_reveals_hover_controls` (reveal and hide, and the landscape
pass above the breakpoint); `desktop_unchanged`'s hover block. None becomes obsolete. A failure
in any of them is a finding unless this package states the behavior it pins changes.

Failure to observe first, with the four test edits in place and today's `static/`: one
`just test-browser` run shows `message_controls_take_no_width` and
`resolved_proposal_keeps_its_text_clear` failing in both engines and
`hover_controls_at_phone_width` failing in Chromium, each with the message stated above, and
`desktop_unchanged` passing. Record each failure with its numbers, then make the `static/` edits.
That run is done (first attempt) and stands.

Failure to observe for the 360px pass, on the working tree as the package resumes, with the pass
added and before any edit made for it: one `just test-browser` run. The first attempt's coder
estimated, unmeasured, a bubble about 257px wide at 360 against about 270px the controls and the
pill need; if so, it fails in both engines with `360px short agent (<label>): <button> <rect> is
not before .convert-job-pill <rect>` or `... is not inside .chat-bubble <rect>`. It may pass
instead; then record that it passes, with the widths, and that no pill change is needed. The
style.css custom-property edit has no failure to observe: it changes no behavior.

Done-line, run once at the package's end: `just test-browser` passes and `just test` passes.

Closes in one commit: its edits and its status row set `landed` (the session sets the row).
`ACTIVE_PLAN_REVIEW.md` is not deleted in this commit: the session's separate landing commit
deletes `ACTIVE_PLAN.md`, `ACTIVE_PLAN_STATUS.md` and `ACTIVE_PLAN_REVIEW.md`.
