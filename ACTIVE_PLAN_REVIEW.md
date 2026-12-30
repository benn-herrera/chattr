# Post-plan review: message controls take no width at phone width

Reviewed: `git diff 2106388 373579f` (P1, commit 373579f), by devpro:web-app-expert (`static/`),
devpro:python-coder (`tests/browser/phone_layout.py`), devpro:architect (structure and
ARCHITECTURE.md's claims) and devpro:prompt-engineer (ARCHITECTURE.md text). Findings are grouped by
root cause; each names its sources.

## R1 Resolved proposal cards are covered by the revealed controls

Source: web-app-expert C1, architect W2.

Resolved job and rule proposals render `.msg-actions` (`static/chat.js` :1209, :1234) beside a
`.proposal-card`, with no `.chat-bubble`. The phone-width rule in `static/mobile.css` (:190-201)
positions every `.msg-actions` absolutely at the message's bottom left, and no strip is reserved on
the card, so on reveal or hover REPLY and DEL cover the card's bottom-left text (its
Accepted/Dismissed status). `message_controls_take_no_width` has no proposal case.

## R2 The controls are placed against the message row, not the bubble

Source: web-app-expert W1, architect N1, python-coder W1.

`left: 0; bottom: 0` (`static/mobile.css` :192-194) measures from `.message`. For another sender the
first button sits under the avatar column and the row straddles the bubble's left border; for a
short own message the controls float left of the bubble, outside it. No test checks that the buttons
lie inside the bubble's strip: a `top: 0` placement passes every assertion on a short own message.
Decision (layout, delegated to the session): revealed controls lie inside the bubble's rectangle, in
its bottom strip, at the bubble's start edge, away from `.convert-job-pill` at its end.

## R3 The strip's height, gate and owner are split across two stylesheets

Source: architect W1, N2; web-app-expert Note 1, W2; prompt-engineer 1, 2.

`static/jobs.css` :1058-1059 reserves a 32px strip under `@media (hover: none)`; `static/mobile.css`
:203-205 sets 44px with no `(hover: none)` gate, winning only by link order. The 44px is the touch
target size written a second time. Under a mouse at phone width, hovered controls are hit targets but
no strip is reserved, so they take clicks meant for the bubble's last line, decision choices and
links (DEL enters delete mode). Decision (layout, delegated): at phone width the strip is reserved
for a revealed or hovered message alike, its height has one home, and ARCHITECTURE.md's statement
that reveal CSS lives outside `mobile.css` gains the phone-layout exception.

## R4 ARCHITECTURE.md's new text omits or misstates what the CSS does

Source: prompt-engineer 1-7, architect W3, web-app-expert Note 3.

- The bullet's opening (:91-92) says the reveal lives outside `mobile.css`; the new paragraph puts
  part of it there (also R3).
- "Bounded only by its own `max-width`" omits the reveal-time widening of another sender's bubble
  (`static/mobile.css` :207-210), on which the no-overlap-with-the-pill claim depends.
- Line 129 is 103 characters, over the file's 100-column wrap.
- The hover sentence (~50 words) restates :112-114; the 44-by-44 clause restates :87-90.
- "Keeps its box inside the `.message`" does not name `pointer-events: none`, the property doing the
  work; the `chat.js` comment's "inert" overstates it (the buttons stay focusable).

## R5 Test structure

Source: python-coder W2, W3, N1, N2, N4, N5, N6.

- The 700px hover pass sits inside `desktop_unchanged` (:1136-1155): its failures report under the
  wrong check's name and an earlier failure skips it. It belongs in its own check.
- Setup calls the page global `scrollToBottom(true)` (:1020-1022); pressing `#scroll-anchor` runs the
  same function through the shipped surface.
- The unrevealed-button hit test inlines `phoneLayoutTest.centreMiss`'s logic (:1210-1217).
- The `long self` max-width check (:1043-1056) handles only `%` and `px`, so a `min()`/`calc()`
  refactor turns it into a setup error, and it mostly repeats the removal check.
- Behaviour is chosen by matching label strings; the short self message's code block is unexplained;
  the trailing hide assertion repeats `tap_reveals_hover_controls`; the MCP URL is built twice
  (:412, :425) and `SENDER`'s comment no longer matches its use.
- The `pin` label is the only todo label measured; `done?` and `unpin` are wider (architect N3).

## R6 `chat.js` changed without a `?v=` bump

Source: web-app-expert Note 2.

ARCHITECTURE.md :14-15 requires a changed static file's `?v=` bumped; 373579f changed a comment in
`static/chat.js` and left `chat.js?v=291`.

## Outside this plan

- The timeline stops following new messages when one arrives during the smooth scroll to a tall
  message, or after the composer is filled with several lines: `main#timeline` has
  `scroll-behavior: smooth` (`static/style.css`) and `setupScroll` in `static/chat.js` sets
  `autoScroll = distFromBottom < 60` on every intermediate frame (P1 coder, python-coder W2). It
  predates P1; recorded in ROADMAP.md.
- Not verified on hardware: real iOS/Android devices, Firefox, 320px phones, an enlarged default
  font (web-app-expert).
