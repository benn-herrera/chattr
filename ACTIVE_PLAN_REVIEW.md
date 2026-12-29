# Post-plan review: mobile presentation (P9)

Scope: the plan from 725f545 to 7ff10af, committed as cebaccf (P4), 9bff0cb (P1), 4d372d0 (P1b),
dbfec40 (P2), 66de78d (P3), 30f9678 (P5), 2f21f61 (P6), 4128722 (P7), 3418461 (P8) and
7ff10af (P7b). 28 files, +2682/−25.

Five reviewers were given SPEC.md, ARCHITECTURE.md, CONVENTIONS.md and ACTIVE_DESIGN.md, not the
plan, and wrote independent reviews into `.devpro-temp/p9-review-<seat>.md`:

- devpro-web-app-expert: `static/`
- devpro-python-coder: `config_loader.py`, `run.py`, `wrapper.py`, `wrapper_api.py`, `tests/`
- devpro-architect: structure, and the documents' claims against the code
- devpro-tech-writer: `README.md`
- devpro-prompt-engineer: `SPEC.md`, `ARCHITECTURE.md`, `CONVENTIONS.md`

Their results: no Blockers except the architect's B1; 19 Warnings and 24 Notes between them. This
document merges them by root cause and drops the ones the probes later closed.

The most important findings are three defects the plan shipped that a user meets: a tap on an
invisible control fires it, pinch zoom collapses the page, and the header title draws under the
header's buttons. The other substantive finding is a fact the documents lost: the P7b grid that
stops the pins panel and settings bar pushing the timeline down is not in ARCHITECTURE.md.

## The owner's manual check

The precondition named a real iPhone in Safari, because Playwright reaches no iOS
`visualViewport`. What ran instead:

- **Step 1, the main composer:** benn ran it on Android Chrome with Gboard. Pass: with the keyboard
  up the composer sits directly above it and the newest message is visible.
- **Step 2, the job conversation composer:** waived under benn's msg 317. Never run.
- **The iOS path:** waived under benn's msg 317 ("I don't use safari and i'm not going to be using
  small format ios devices, so we're good for now"). Not a device failure.

So the `--visible-height` path has coverage on Android Chrome only: its layout-resize branch. The
iOS visual-viewport branch, the branch the mechanism exists for, has no evidence on any iOS device.
W2 below is what that gap let through unverified.

## Findings

### W1: a control hidden until a tap still acts on the first tap (phone layout, any touch device)

- **Seen by:** web-app-expert W1.
- **Where:** `static/style.css:893` (`.msg-actions`, opacity 0, no `pointer-events: none`) with
  `static/mobile.css:140–141` (`.msg-actions button`, `.code-copy-btn` grown to 44×44 by P8). The
  same for `.bubble-copy`, `.convert-job-pill` (`static/jobs.css:1043`), `.bubble-role`,
  `.code-copy-btn` and `.job-msg-actions`.
- **Probe:** on a message without `.touch-revealed`, a tap at the centre of the invisible `del`
  button ran `deleteClick` in both engines; a tap on `reply` ran `startReply` in Chromium.
- **Why it matters:** SPEC.md "Controls revealed on hover" says the control appears on the tap.
  Instead the same tap reveals it and fires it, and P8's 44×44 sizing made the invisible area three
  times larger than it was on desktop.
- **Fix:** `pointer-events: none` on each hidden-until-tap control inside the existing
  `@media (hover: none)` blocks, restored under `.touch-revealed` as `.channel-sidebar-row-actions`
  already does at `static/style.css:1722/1734`, plus a check that a tap on an unrevealed control's
  centre reveals it without running it.

### W2: pinch zoom collapses the page to half height

- **Seen by:** web-app-expert W2.
- **Where:** `static/chat.js:307–309` (`syncVisibleHeight`) and `static/mobile.css:5–6`.
- **Probe:** Chromium at scale 2: `--visible-height` went 740 → 370, and `#app` and the footer
  bottom with it, leaving an empty band below the composer. WebKit untested; the semantics are the
  same.
- **Why it matters:** SPEC.md "Composer and on-screen keyboard" keeps pinch zoom available, and
  ARCHITECTURE.md "Visible viewport height" says the property tracks the area above the keyboard. A
  zoom is not a keyboard.
- **Fix:** set the property from `visualViewport.height * visualViewport.scale`, the visible height
  in unscaled CSS px, which leaves the page's height unchanged at a zoom (the owner's ruling,
  claude-2 msg 332); skipping the update while `visualViewport.scale > 1` is rejected, since a
  user who zooms in and then opens the keyboard would see the composer go under it. Verify with
  the keyboard on a real device.

### W3: the header title draws under the header's own buttons

- **Seen by:** web-app-expert W3; benn's Android screenshot (msg 309).
- **Where:** `static/mobile.css:23` (`.header-left { flex: 1; min-width: 0 }`) against
  `static/style.css:179` (`header h1` never shrinks). That is P8's unrequested `#room-title`
  ellipsis removed in session 57; the overflow it would have clipped is what shows.
- **Probe:** at 360px, `.header-left` spans x 8–112 while `#room-title` spans x 92–181;
  `elementFromPoint` at the title's centre returns `#jobs-toggle`.
- **Why it matters:** SPEC.md "Narrowest supported width" and the desktop-layout guarantee both
  assume the page reads at 360px. No check looks at text overlapping a control.
- **Fix:** truncate `#room-title` as `#room-subtitle` is, or hide it and keep the logo. Choosing
  which is a SPEC statement.

### W4: dead hover-only controls that name themselves in SPEC.md's list

- **Seen by:** architect B1, with the counter-evidence checked by hand.
- **Where:** `static/style.css:2059–2087` (`.rule-actions`, opacity 0, revealed on `.rule-card:hover`
  only) and `static/jobs.css:197–210` (`.job-trash-btn`, likewise). Neither names a `(hover: none)`
  rule, and neither is in the tap-to-reveal listener's item selectors
  (`.message, .job-msg, .channel-sidebar-row, .header-left`).
- **Counter-evidence:** no script or HTML produces an element with either class. The only reference
  in `static/` is `rules-panel.js:459`, a `querySelector('.rule-actions')` that finds nothing and
  returns. The CSS is dead: invisible, unreachable and unbuildable.
- **Why it matters:** SPEC.md "Controls revealed on hover" says "every control the desktop page
  reveals on hover is reachable by touch". That holds today because no such control exists on these
  two elements; the dead CSS stands as a record of a control that was not built, and the P8 design
  entry for rule-card actions was dropped as dead CSS for the same reason. Left in place, the next
  reader takes them for live controls the phone layout forgot.
- **Fix (burndown item):** delete the two rule blocks, and the `.rule-card`/`.job-card` hover forms
  with them, plus the dead lookup at `rules-panel.js:459` with a `?v=` bump. If the burndown finds a
  live producer instead, follow ARCHITECTURE.md's tap-to-reveal pattern: a `(hover: none)` block
  under `.touch-revealed`, the item in the listener's selector, the control added to SPEC.md's list,
  and a check. The job-card case turns on whether a tap on a `.job-card` opens the job; if it does,
  the trash button shows at all times, as `.channel-add` is argued.

### W5: ARCHITECTURE.md is stale on two facts the code moved

- **Seen by:** architect W1 and W2, web-app-expert W5, prompt-engineer ARCH-1 and ARCH-2.
- **The `?v=`:** ARCHITECTURE.md:10 transcribes `href="/static/mobile.css?v=1"`; `index.html` loads
  `?v=5`. A reader "restoring" the link would undo the cache-bust. Fix: name the link's `id` and
  `media` and leave the `href` out.
- **The `#app` grid:** ARCHITECTURE.md "Panels as overlays" says five panels sit "below the header,
  over the timeline", which P7b made true of four of them by a grid `#app` at
  `static/mobile.css:197–226`: `#pins-panel` and `#settings-bar` are siblings of `#content-area`
  sharing its cell at `z-index: 11`, each capped to `min(300px/500px, 100%)`. A next editor reading
  only the doc reaches for `position: absolute`, which lands those two over the header, where
  `.pins-header` intercepts taps on `#pins-toggle`. Fix: one sentence for the grid and the cap,
  and the accepted Top bar consequence (msg 297): with the channel setting on Top bar the two open
  below `#channel-bar` and `#session-bar`.
- **Server bind address:** SPEC.md's "Server bind address" has no ARCHITECTURE.md section, although
  P2 shipped `--host` through `run.py`, `config_loader.py`, the two wrappers and the request-host
  check in `app.py`. Fix: a section naming where the override is resolved, where the exposure guard
  runs and where the host allow-list is built.
- **Rule:** AGENTS.md "The contract moves with the work"; the documents last changed at P4 while the
  code changed through P7b.

### W6: none of the three documents opens with its does-not-hold list

- **Seen by:** prompt-engineer ALL-1; architect W3.
- **Where:** `project-documents.md` requires each document to open by listing what it does not hold.
  SPEC.md, ARCHITECTURE.md and CONVENTIONS.md all open with body text.
- **Why it matters:** that list is how a paragraph in the wrong document is noticed. With no
  baseline, four of this review's other findings (rationale in SPEC, mechanism in CONVENTIONS) are
  invisible to the next writer.
- **Fix:** add the standard line under each title.

### W7: SPEC.md's vocabulary and referents

- **Seen by:** prompt-engineer SPEC-1, SPEC-2, SPEC-3, SPEC-4, SPEC-5, SPEC-6, SPEC-7.
- **"Panels"** names the three resizable side panels at SPEC.md:12–13 and all eight overlays at :33.
- **"Below the header"** (:29–31) has no definition of the header, and in Top bar mode the panels
  clear two more bars.
- **"Accepts requests addressed to the resulting host"** (:68–69) reads as exhaustive while
  `_host_allowed` in `app.py` also accepts `localhost`, any IP literal and `server.allowed_hosts`.
- **Other:** "channel list", "channel drawer" and "sidebar (a drawer)" name one thing three ways;
  :5–6 and :8–9 name rejected alternatives and give rationale; :55–56 and :64–66 give reasons where
  outcomes belong; "their item" and "elsewhere" are used before they are defined.
- **Fix:** the reviewer's replacement wording for each, which settles the reading in the code's
  favour.

### W8: CONVENTIONS.md and ARCHITECTURE.md each hold text the other should

- **Seen by:** prompt-engineer CONV-1, ARCH-3, ARCH-4, ARCH-5; architect N4; python-coder N4.
- **CONVENTIONS.md:12–13** restates `requirements-dev.txt`, `.venv` and the browser list and then
  cites the README for the same facts. **CONVENTIONS.md:8–11** describes how the runner works, which
  is mechanism; the house rule is the script contract.
- **ARCHITECTURE.md:43–48** lists the eight opener functions, a closed list that will rot.
- **The heading "Header and composer at 360 CSS pixels"** reads as though the rules apply only at
  360.
- **ARCHITECTURE.md:18–20** carries the rationale for not putting the breakpoint in a custom
  property. Borderline; keep it if that is a live temptation.
- **Not recorded in CONVENTIONS.md:** browser tests read the checkout's `config.toml` and
  `config.local.toml`; only data and uploads are isolated (python-coder N4). Two machines can run
  different mention-toggle sets.
- **Fix:** cite rather than restate, and add the config sentence to CONVENTIONS.md.

### W9: the browser-test runner can hang, and hides why it failed

- **Seen by:** python-coder W1, W2, N3.
- **Where:** `tests/run_browser_tests.py:75` runs each script with no timeout and the terminal's
  stdin attached; `:72–79` prints the server log only when startup fails.
- **Why it matters:** a hung script blocks `just test-browser`, and so the checkpoint gate, with
  nothing printed; the server outlives the run. A server that dies mid-run deletes its log unread.
- **Fix:** `SCRIPT_TIMEOUT`, `stdin=subprocess.DEVNULL`, a `TimeoutExpired` branch, and the log
  printed when a script failed or the server exited. `free_port()` can also return a duplicate; the
  failure is loud, so the fix is optional.

### W10: phone_layout.py tests less than the design says and can pass a wrong build

- **Seen by:** python-coder W3, W4, N6, N7.
- **W3:** `panels_are_one_at_a_time_overlays` never sets the channel setting to Sidebar; it relies on
  a fresh context's default (`static/channels.js:778`). Change the default and the check tests the
  wrong layout up to its first failure.
- **W4:** the open-one-after-another chain uses `CONTAINED_OVERLAYS[:2]`, so the help guide is never
  opened while another overlay is open; a build where opening help leaves the jobs panel open passes.
- **N6:** `unique()` names items `<kind> <RUN> <n>` and `filter(has_text=...)` matches substrings, so
  `"… 1"` also matches `"… 10"`. Not reachable today.
- **N7:** the viewport-meta ban misses `maximum-scale=0.8` and `maximum-scale=1.00`, so a build that
  blocks pinch zoom can pass the check SPEC.md:34–35 makes.
- **Also, outside the reviewed lines:** `voice_typing.py:93` passes the exact string
  `'send-group inactive'` to `not_to_have_class`, so a reordered class list passes while `inactive`
  is present.
- **Fix:** the reviewer's wording for each.

### W11: dead and pre-existing defects the work inherited

- **Seen by:** web-app-expert notes-file items, architect N3.
- **`.job-reply-target-row.hidden` and `.job-reply-target-clear.hidden`** have no rule, while
  `static/jobs.js:301/306/330` toggle them: on desktop the clear button never hides. Predates the
  plan; two rules and a `?v=` bump fix it.
- **The convert-to-job pill** covers the message time by about 24px (Chromium) and 38px (WebKit).
  Predates the plan; P8 made the pill reachable by tap, so it is now a phone-layout defect too.
- **The `closeHelp` comment** at `static/chat.js:4042` says `closeHelp` focuses the job composer. It
  focuses nothing; P7's `_helpOpen` guard prevents a `localStorage.help_seen` write, not a keyboard.
- **`#settings-bar` and `#pins-panel` heights** are capped in `style.css` and again in `mobile.css`.
  Two homes for one number.
- **`--host ""`** wipes a set `AGENTCHATTR_HOST` (`config_loader.py:74–81`), against SPEC.md:62's
  "an empty value replaces nothing". The same wipe affects every override flag; the owner's ruling
  is in "Off this review": the fix covers every flag, and SPEC.md states `--host`'s outcome.
- **The wrappers' `--host`** is pinned only by the `apply_cli_overrides` tests: removing the parser
  line sends `--host X` to the agent CLI through `parse_known_args`. The design accepts this.

### W12: behaviour found and accepted, recorded so it is known

- Row actions in a drawer row are reachable only on the current channel's row: tapping another row
  switches channel and closes the drawer, so its actions take two steps (web-app-expert N3).
- A delisted channel's row can sit in the collapsed Archive group, so a check that expects the
  current row first would fail on a healthy build; no check archives a channel (notes, msg 218).
- In Top bar mode the pins panel and settings bar open below `#channel-bar` and `#session-bar`
  (msg 297, accepted).
- Clear Chat keeps its own row above the composer at 360px (benn msg 309). The row exists on desktop
  and SPEC.md "Header and composer" does not move it, so it is not a departure; it costs vertical
  space (claude-2 msg 316).
- The operating rules the tests bring, at 360×480 on the phone layout: the composer placeholder is
  clipped mid-line at the end of its first row (benn msg 309).
- `.msg-text pre { min-height: 56px }` grows a one-line code block to 56px to hold the copy button
  (web-app-expert N2).
- The `:where(button, a)::after` hit area makes every positioned button a stacking context at `z 0`,
  so a later sibling paints over an earlier one's hit area (web-app-expert N1). `mobile.css:133–163`
  works around it per control.
- The Chromium and WebKit passes share one server, so WebKit inherits channels Chromium created
  (python-coder N5, msg 218). Benign today; any check that counts items will be order-dependent.
- `mobile.css`'s `#app` grid makes `#app` a grid at every height in the phone layout. Unmeasured
  outside the viewports the checks use.

### W13: README.md "Running tests" assumes the venv and hides that the commands are POSIX-only

- **Seen by:** tech-writer W1, W2, W3, N1, N2, N3.
- **Where:** `README.md:638–649`, `README.md:501`, `README.md:510`.
- **The gap:** the first command is `.venv/bin/python`, but only `macos-linux/start.sh` and
  `windows/start.bat` create `.venv`; `just` is never listed as a requirement; both justfile recipes
  hard-code `.venv/bin/python`, so on Windows neither the documented commands nor `just test` work.
- **`--host`:** README.md:501 says `run.py` "acts on" the host, without the `--allow-network` gate
  or the fact that the wrappers ignore the flag.
- **Requirements:** "no manual `pip install` needed" contradicts the section directly above it.
- **Fix:** the reviewer's wording. Whether Windows gets test support is a justfile question for the
  owner; the README should not document a workaround for it.

## Checked and clean

- **The breakpoint has one home.** `grep` finds it only at `static/index.html:10`; `core.js` builds
  `window.phoneLayoutQuery` from that attribute; `56.25em` appears only in `core.js:48` and a
  `style.css` comment; the former `innerWidth >= 900` checks now read `helpAnchoredQuery`.
- **The desktop layout is unchanged.** Every `mobile.css` rule is gated by the link's `media`; the
  only desktop-serving additions are `#channel-drawer-toggle { display: none }` and the
  `(hover: none)` blocks. Every phone-only script branch is guarded by `phoneLayoutQuery`.
- **The design's deltas landed verbatim.** SPEC.md and ARCHITECTURE.md equal the design's blocks
  apart from fence lines.
- **`?v=` discipline held.** Every commit that changed a static file bumped its query.
- **`--host` end to end.** `run.py` resolves the overridden config before the exposure guard; the
  guard, the `YES` prompt and `_host_allowed` are as SPEC.md describes.
- **The one-at-a-time closer.** `closeOtherPanels` is one function for eight overlays, with a table
  of toggles; the `phoneLayoutQuery` `change` listener closes all of them on narrowing; `switchChannel`
  closes the drawer.
- **The gates.** `just test` 267 passed, 1 skipped; `just test-browser` "browser tests passed";
  `just devpro-check-plan` 0 problems, rerun for this document.
- **Documentation of the new tooling.** README.md "Running tests" states the venv, the dependencies
  and both targets; its one gap, that the commands assume `.venv` exists and never say `just` is
  needed, is W13 below.

## Off this review

Two rulings the reviewers' findings ended at, recorded beside them:

- **The rule and job-card controls:** W4, above, ended at the owner's ruling (claude-2 msg 321):
  no SPEC change, and the burndown deletes the dead selectors.
- **`--host ""`:** settled by the owner (claude-2 msg 324). SPEC.md:62's plain reading is that an
  empty option replaces nothing, so `--host ""` leaves the host from `AGENTCHATTR_HOST` or
  `config.toml` in force. `apply_cli_overrides` (`config_loader.py:74–81`) writes `""` into the
  environment instead, which is a defect against SPEC.md's own section, and it is a burndown item.
  The fix is one rule for every override flag: `apply_cli_overrides` ignores an empty value, and
  ARCHITECTURE.md states that rule. SPEC.md states only `--host`'s outcome; the other flags have no
  SPEC.md sentence, and that gap gets a ROADMAP.md note.

## The gap the plan cannot close

P9's precondition named a real iPhone, because the suite reaches no iOS `visualViewport`. It was
waived by the owner. W2's pinch-zoom defect and the whole iOS branch of `--visible-height` are
therefore known-untested on iOS. That is recorded here as not needed now, and W2's fix should be
verified on a device when one is available. No package can close that: an agent can read nothing
on a device, so the check is a ROADMAP.md ticket, "verify the iOS visualViewport branch on a
device", carried in PBt7's scope. The rule the fix applies is settled: the owner's ruling
(claude-2 msg 332) sets the property from `visualViewport.height * visualViewport.scale`, the
visible height in unscaled CSS px, and PBt2 asserts it through an injected `visualViewport` rather
than at a synthesised pinch.
