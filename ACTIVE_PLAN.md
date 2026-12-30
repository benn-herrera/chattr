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

### PB Post-plan burndown drafting

Drafted from `ACTIVE_PLAN_REVIEW.md` once the post-plan review lands.
