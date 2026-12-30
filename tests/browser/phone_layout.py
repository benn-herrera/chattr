"""Phone-layout checks in the real browser UI.

`just test-browser` runs this script; it takes the server's URL as its first
argument (http://127.0.0.1:PORT) and the server's MCP HTTP port as the second.
Each check runs in Chromium with Playwright's `Pixel 7` descriptor and in WebKit
with its `iPhone 13` descriptor, except "Desktop unchanged" and
"mention_toggle_hover_differs_from_active", which run once in
Chromium at 1280 by 900 with a mouse, and "hover_controls_at_phone_width",
which runs once in Chromium at 700 by 900 with a mouse. Every check creates
what it needs through the page under per-run unique names, because all checks
in both engines share one server. Nothing is faked.

Each check prints `PASS <name> <engine>`, `FAIL <name> <engine>: <reason>` for
the product failing it, `SETUP ERROR ...` for a setup step or precondition that
did not hold, or `ERROR ...` for a script exception. A control that is not
rendered, or whose centre's hit is neither it nor a descendant, fails the check
wherever it is tapped, a setup step included. Any result but PASS makes
the script exit 1, after every check has run.
"""
import argparse
import asyncio
import itertools
import re
import sys
import uuid
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
from playwright.sync_api import expect, sync_playwright
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

RUN = uuid.uuid4().hex[:8]
COUNTER = itertools.count(1)
# Posts over MCP as a sender other than the page's user: no agent family, so identity needs no registered session.
SENDER = f'probe {RUN}'
DESKTOP = {'viewport': {'width': 1280, 'height': 900}}
ENGINES = [('chromium', 'Pixel 7'), ('webkit', 'iPhone 13')]
# 40 characters, the server's cap on a room subtitle, so it arrives unaltered.
FORTY = 'Forty glyphs of room text, to fill a row'

# Measurement helpers only; nothing in the page is replaced.
INIT_SCRIPT = r"""
localStorage.setItem('help_seen', '1');
window.phoneLayoutTest = {
    describe(el) {
        const id = el.id ? '#' + el.id : '';
        const cls = typeof el.className === 'string' && el.className.trim()
            ? '.' + el.className.trim().split(/\s+/).join('.') : '';
        const text = (el.textContent || el.title || '').trim().replace(/\s+/g, ' ').slice(0, 20);
        return `${el.tagName.toLowerCase()}${id}${cls}${text ? ` "${text}"` : ''}`;
    },
    visible(el) {
        const r = el.getBoundingClientRect();
        return r.width > 0 && r.height > 0 && getComputedStyle(el).visibility !== 'hidden';
    },
    centreMiss(el) {
        if (!this.visible(el)) return 'it is not visible';
        el.scrollIntoView({block: 'center', inline: 'center'});
        const r = el.getBoundingClientRect();
        const hit = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
        if (hit && (hit === el || el.contains(hit))) return null;
        return `its centre hits ${hit ? this.describe(hit) : 'nothing'}`;
    },
    opacity(el) {
        let o = 1;
        for (let e = el; e; e = e.parentElement) o *= parseFloat(getComputedStyle(e).opacity);
        return o;
    },
    hitFailures(selector, visibleOnly, opaqueOnly) {
        const els = [...document.querySelectorAll(selector)]
            .filter(el => (!visibleOnly || this.visible(el))
                && (!opaqueOnly || this.opacity(el) > 0));
        if (!els.length) return [`nothing matches ${selector}`];
        const out = [];
        for (const el of els) {
            el.scrollIntoView({block: 'center', inline: 'center'});
            const r = el.getBoundingClientRect();
            const cx = r.left + r.width / 2, cy = r.top + r.height / 2;
            const missed = [[-21, 0], [21, 0], [0, -21], [0, 21]].filter(([dx, dy]) => {
                const hit = document.elementFromPoint(cx + dx, cy + dy);
                return !hit || !(hit === el || el.contains(hit));
            });
            if (missed.length) out.push(`${this.describe(el)} ${Math.round(r.width)}x${Math.round(r.height)}`);
        }
        return out;
    },
};
"""

# Replaces the visual viewport before any page script runs: a pinch zoom to scale 2 halves the
# visual viewport's height in CSS px, so the height alone reads 370 where the unscaled one is 740.
PINCH_ZOOM_INIT_SCRIPT = r"""
window.visualViewport = {
    height: 370,
    scale: 2,
    offsetTop: 0,
    offsetLeft: 0,
    addEventListener() {},
    removeEventListener() {},
};
"""


class SetupError(Exception):
    """A setup step or a named precondition did not hold."""


class ProductFailure(AssertionError):
    """The product failed the check, even where a setup step found it."""


def summary(error):
    """The error's message, with the last informative line of any Playwright call log."""
    message, _, log = str(error).partition('Call log:')
    lines = [line.strip() for line in message.splitlines() if line.strip()]
    log_lines = [line.strip(' -') for line in log.splitlines()
                 if line.strip(' -') and not line.strip(' -').startswith(('retrying', 'waiting'))]
    if log_lines:
        lines.append(log_lines[-1])
    return ' | '.join(lines)[:400] or type(error).__name__


@contextmanager
def setup(step):
    try:
        yield
    except (SetupError, ProductFailure):
        raise
    except Exception as error:
        raise SetupError(f'{step}: {summary(error)}') from error


def unique(kind):
    return f'{kind} {RUN} {next(COUNTER)}.'


class Run:
    """One check in one engine: opens fresh contexts and collects page errors."""

    def __init__(self, browser, url, engine, device_name, device):
        self.browser, self.url, self.engine = browser, url, engine
        self.device_name, self.device = device_name, device
        self.contexts, self.errors = [], []

    def page(self, width=None, height=None, screen=None):
        options = dict(self.device)
        viewport = options['viewport']
        if width:
            options['viewport'] = {'width': width, 'height': height or viewport['height']}
        if screen:
            options['screen'] = screen
        with setup(f'load page at {options["viewport"]}'):
            context = self.browser.new_context(**options)
            self.contexts.append(context)
            context.add_init_script(INIT_SCRIPT)
            page = context.new_page()
            page.set_default_timeout(5000)
            page.on('pageerror', lambda error: self.errors.append(str(error)))
            page.goto(self.url)
            page.locator('#loading-indicator.hidden').wait_for(state='attached')
        return page

    def close(self):
        for context in self.contexts:
            context.close()


# --- Interaction and geometry -------------------------------------------------

def press(locator):
    """Taps the control, or clicks it without touch, once it is present and receives the tap there."""
    locator, page = locator.first, locator.page
    try:
        locator.wait_for(state='attached', timeout=2000)
    except PlaywrightTimeoutError:
        raise ProductFailure(f'{locator} is not rendered') from None
    handle = locator.element_handle()
    try:
        page.wait_for_function('el => phoneLayoutTest.centreMiss(el) === null', arg=handle, timeout=2000)
    except PlaywrightTimeoutError:
        what, miss = handle.evaluate('el => [phoneLayoutTest.describe(el), phoneLayoutTest.centreMiss(el)]')
        raise ProductFailure(f'{what} does not receive the tap: {miss}') from None
    act = locator.tap if page.evaluate('navigator.maxTouchPoints') > 0 else locator.click
    # Playwright's trial run hit-tests the point it will tap after its own scroll, which can pan
    # the visual viewport away from the layout-viewport point elementFromPoint checked above.
    try:
        act(trial=True, timeout=2000)
    except PlaywrightTimeoutError as error:
        raise ProductFailure(f'{locator} does not receive the tap: {summary(error)}') from None
    act()


def tap_elsewhere(page):
    row = page.locator('#mention-toggles-row')
    hit = row.evaluate('''el => {
        const r = el.getBoundingClientRect();
        const hit = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
        return hit === el ? null : hit ? phoneLayoutTest.describe(hit) : 'nothing';
    }''')
    if hit:
        raise SetupError(f'the centre of #mention-toggles-row hits {hit}, not the row itself')
    press(row)


def rect(page, selector):
    return page.locator(selector).first.evaluate('e => e.getBoundingClientRect().toJSON()')


def intersects(a, b):
    """Whether two rectangles overlap by more than 0.5px on both axes."""
    return (a['left'] < b['right'] - 0.5 and a['right'] > b['left'] + 0.5
            and a['top'] < b['bottom'] - 0.5 and a['bottom'] > b['top'] + 0.5)


def inside(a, b):
    """Whether rectangle a lies within rectangle b, to 0.5px."""
    return (a['left'] >= b['left'] - 0.5 and a['right'] <= b['right'] + 0.5
            and a['top'] >= b['top'] - 0.5 and a['bottom'] <= b['bottom'] + 0.5)


def header_text_metrics(page, selectors):
    """In one read: each header text's box, two-glyph width and overflow styles, the visible
    header controls outside .header-left, and the boxes the header's rows are judged by."""
    return page.evaluate('''selectors => {
        const t = phoneLayoutTest, px = v => parseFloat(v) || 0;
        const box = el => el.getBoundingClientRect().toJSON();
        const header = document.querySelector('header'), left = document.querySelector('.header-left');
        const status = document.getElementById('agent-status');
        const hs = getComputedStyle(header), ls = getComputedStyle(left);
        const ctx = document.createElement('canvas').getContext('2d');
        const texts = Object.fromEntries(selectors.map(selector => {
            const el = document.querySelector(selector), style = getComputedStyle(el);
            ctx.font = `${style.fontStyle} ${style.fontWeight} ${style.fontSize} ${style.fontFamily}`;
            return [selector, {
                rect: box(el),
                clientWidth: el.clientWidth,
                twoGlyphs: ctx.measureText(el.textContent.slice(0, 2)).width,
                overflow: el.scrollWidth > el.clientWidth,
                textOverflow: style.textOverflow,
                overflowX: style.overflowX,
                marginRight: px(style.marginRight),
            }];
        }));
        const controls = [...header.querySelectorAll('button, a, select')]
            .filter(el => !el.closest('.header-left') && t.visible(el))
            .map(el => ({rect: box(el), marginLeft: px(getComputedStyle(el).marginLeft),
                         what: t.describe(el)}))
            .sort((a, b) => a.rect.left - b.rect.left);
        return {
            texts,
            controls,
            status: box(status),
            statusClientWidth: status.clientWidth,
            logo: box(document.querySelector('.header-logo')),
            contentStart: header.getBoundingClientRect().left + px(hs.borderLeftWidth)
                + px(hs.paddingLeft),
            columnGap: px(hs.columnGap),
            leftSpacing: ls.display === 'contents' ? 0
                : px(ls.paddingRight) + px(ls.borderRightWidth) + px(ls.marginRight),
        };
    }''', list(selectors))


def expect_header_text_clear(page, metrics, selector, what):
    """The parts a header text meets: inside the viewport, clear of the header's controls, whole
    enough, ellipsized where it overflows, and, for the title, ending at its row's own spacing."""
    text, vw = metrics['texts'][selector], width(page)
    box = text['rect']
    assert box['left'] >= -0.5 and box['right'] <= vw + 0.5, \
        f'{what}: {selector} {box} is outside the viewport width {vw}'
    assert metrics['controls'], f'{what}: no visible header control outside .header-left'
    for control in metrics['controls']:
        other = control['rect']
        assert not intersects(box, other), f'{what}: {selector} {box} intersects {control["what"]} {other}'
    assert text['clientWidth'] >= text['twoGlyphs'], \
        f'{what}: {selector} clientWidth {text["clientWidth"]} is under the width of its first ' \
        f'two glyphs, {text["twoGlyphs"]}'
    if not text['overflow']:
        return
    assert text['textOverflow'] == 'ellipsis' and text['overflowX'] != 'visible', \
        f'{what}: {selector} overflows with text-overflow {text["textOverflow"]} and ' \
        f'overflow-x {text["overflowX"]}'
    if selector != '#room-title':
        return
    following = [c for c in metrics['controls']
                 if c['rect']['top'] < box['bottom'] and box['top'] < c['rect']['bottom']
                 and c['rect']['left'] >= box['right'] - 0.5]
    assert following, f'{what}: no visible header control follows #room-title {box} on its row'
    first = following[0]
    spacing = (text['marginRight'] + first['marginLeft'] + metrics['columnGap']
               + metrics['leftSpacing'])
    gap = first['rect']['left'] - box['right']
    assert gap <= spacing + 1, \
        f'{what}: #room-title ends {gap}px short of {first["what"]}, beyond the row spacing {spacing}px'


def set_room_title(page, title, subtitle):
    """Sets the room title and subtitle over the page's own socket and waits for both to read them."""
    with setup(f'the room title {title!r} and subtitle {subtitle!r}'):
        page.evaluate('''([title, subtitle]) => ws.send(JSON.stringify(
            {type: 'update_settings', data: {title, subtitle}}))''', [title, subtitle])
        expect(page.locator('#room-title')).to_have_text(title)
        expect(page.locator('#room-subtitle')).to_have_text(subtitle)


def width(page):
    return page.viewport_size['width']


def spans_viewport(page, selector):
    locator = page.locator(selector).first
    if not locator.is_visible():
        return False
    r = rect(page, selector)
    return abs(r['left']) <= 1 and abs(r['width'] - width(page)) <= 1


def inside_viewport(page, locator):
    size = page.viewport_size
    return inside(locator.evaluate('e => e.getBoundingClientRect().toJSON()'),
                  {'left': 0, 'top': 0, 'right': size['width'], 'bottom': size['height']})


def assert_inside(page, locator, what):
    assert inside_viewport(page, locator), f'{what} is not inside the viewport {page.viewport_size}'


def expect_both_inside(page, field, message, what):
    """Waits briefly for both locators to be inside the viewport at once."""
    size = page.viewport_size
    try:
        page.wait_for_function(
            """([els, w, h]) => els.every(e => {
                const r = e.getBoundingClientRect();
                return r.left >= -0.5 && r.top >= -0.5 && r.right <= w + 0.5 && r.bottom <= h + 0.5;
            })""",
            arg=[[field.element_handle(), message.element_handle()], size['width'], size['height']],
            timeout=2000)
    except PlaywrightTimeoutError:
        rects = [locator.evaluate('e => e.getBoundingClientRect().toJSON()') for locator in (field, message)]
        raise AssertionError(f'{what}: not both inside the viewport {size}; rectangles {rects}') from None


def assert_spans(page, selector, what=None):
    assert spans_viewport(page, selector), f'{what or selector} does not span the viewport width {width(page)}'


def doc_scroll_width(page):
    return page.evaluate('document.documentElement.scrollWidth')


def opacity(locator):
    return locator.evaluate('e => phoneLayoutTest.opacity(e)')


def expect_opacity(locator, positive, what):
    """Waits briefly for the effective opacity to be above 0 (positive) or 0."""
    expect(locator, f'{what} is rendered').to_be_attached()
    try:
        locator.page.wait_for_function(
            '([el, positive]) => positive ? phoneLayoutTest.opacity(el) > 0 : phoneLayoutTest.opacity(el) === 0',
            arg=[locator.element_handle(), positive], timeout=2000)
    except PlaywrightTimeoutError:
        want = 'above 0' if positive else '0'
        raise AssertionError(f'{what} has effective opacity {opacity(locator)}, expected {want}') from None


def hit_failures(page, selector, visible_only=True, opaque_only=False):
    return page.evaluate('([s, v, o]) => phoneLayoutTest.hitFailures(s, v, o)',
                         [selector, visible_only, opaque_only])


def controls_in(container):
    return ', '.join(f'{container} {tag}' for tag in ('button', 'a', 'select'))


# --- Setups -------------------------------------------------------------------

def long_text(text):
    """The text followed by four rows' worth of room text, enough to fill a bubble's max-width."""
    return ' '.join([text] + [FORTY] * 4)


def send_message(page, code_block=False, long=False):
    text = unique('Phone layout')
    with setup('a message' + (' with a code block' if code_block else '') + (', long' if long else '')):
        body = long_text(text) if long else text
        page.locator('#input').fill(body + ('\n```\nx = 1\n```' if code_block else ''))
        press(page.locator('#send'))
        message = page.locator('.message').filter(has_text=text)
        expect(message).to_have_count(1)
        if code_block:
            expect(message.locator('pre')).to_have_count(1)
    return message


async def _call_tool(tool, arguments):
    async with streamablehttp_client(MCP_URL) as (read, write, _):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.call_tool(tool, arguments)
    text = ' '.join(getattr(part, 'text', '') for part in result.content)
    if result.isError:
        raise SetupError(f'{tool} {arguments!r} returned {text}')
    return text


def call_tool(tool, arguments):
    """Calls one MCP tool in a thread: Playwright's sync API holds this thread's loop."""
    with ThreadPoolExecutor(max_workers=1) as executor:
        return executor.submit(asyncio.run, _call_tool(tool, arguments)).result()


def chat_send(arguments):
    text = call_tool('chat_send', arguments)
    if 'id=' not in text:
        raise SetupError(f'chat_send {arguments["message"]!r} returned {text}')
    return int(re.search(r'id=(\d+)', text).group(1))


def send_decision_card(page, choices=('yes', 'no')):
    """Posts an open decision card over MCP and returns its message id."""
    with setup('a decision card'):
        # The store's first id is 0 and the card resolves by id, so a plain message goes first.
        chat_send({'sender': SENDER, 'message': unique('Phone seed')})
        id = chat_send({'sender': SENDER, 'message': unique('Phone decision'),
                        'choices': list(choices)})
        card = page.locator(f'.message[data-id="{id}"]')
        expect(card.locator('.decision-choice')).to_have_count(len(choices))
    return id


def send_agent_message(page, text):
    """Posts a message over MCP as SENDER, a sender other than the page's user, and returns it."""
    with setup('a message from another sender'):
        id = chat_send({'sender': SENDER, 'message': text})
        message = page.locator(f'.message[data-id="{id}"]')
        expect(message).to_have_count(1)
    return message


def propose_rule(page, text):
    """Proposes a rule over MCP as SENDER and returns its pending proposal card."""
    with setup('a rule proposal'):
        result = call_tool('chat_rules', {'action': 'propose', 'sender': SENDER, 'rule': text})
        if not result.startswith('Proposed rule'):
            raise SetupError(f'chat_rules propose returned {result}')
        card = page.locator('.message.proposal-msg').filter(has_text=text)
        expect(card).to_have_count(1)
    return card


def pin_message(page, message):
    with setup('a pinned message'):
        press(message.locator('.msg-text'))
        press(message.locator('.todo-hint'))
        expect(message).to_have_class(re.compile(r'\bmsg-todo-todo\b'))


def create_job(page):
    title = unique('Phone job')
    with setup('a job'):
        press(page.locator('#jobs-toggle'))
        press(page.locator('#jobs-panel .jobs-create-btn'))
        page.locator('.job-create-title').fill(title)
        press(page.locator('.job-create-form .create-btn'))
        card = page.locator('.job-card').filter(has_text=title)
        expect(card).to_have_count(1)
        press(card)
        expect(page.locator('#jobs-conversation-view')).to_be_visible()
    return title


def send_job_message(page):
    text = unique('Phone job message')
    with setup('a job message'):
        page.locator('#jobs-conv-input-text').fill(text)
        press(page.locator('#job-send'))
        message = page.locator('.job-msg').filter(has_text=text)
        expect(message).to_have_count(1)
    return message


def create_channel(page):
    name = f'p{RUN[:6]}-{next(COUNTER)}'
    with setup('a channel'):
        press(page.locator('#channel-add-btn'))
        field = page.locator('#channel-tabs .channel-inline-create input')
        field.fill(name)
        field.press('Enter')
        expect(page.locator(f'#channel-tabs .channel-tab[data-channel="{name}"]')).to_have_count(1)
        page.wait_for_function('name => window.activeChannel === name', arg=name)
    return name


def set_channel_setting(page, mode):
    with setup(f'the channel setting on {mode}'):
        press(page.locator('#settings-toggle'))
        page.locator('#setting-channel-sidebar').select_option(mode)
        press(page.locator('#settings-toggle'))
        expect(page.locator('#settings-bar')).to_be_hidden()


@contextmanager
def registered_agent(page, url):
    """Registers a `claude` instance for the block, yielding its name and token, and deregisters it."""
    registered = page.request.post(
        f'{url}/api/register', data={'base': 'claude', 'label': None},
        headers={'Content-Type': 'application/json'})
    if registered.status != 200:
        raise SetupError(f'/api/register returned {registered.status}: {registered.text()}')
    agent = registered.json()
    failed = True
    try:
        yield agent['name'], agent['token']
        failed = False
    finally:
        deregistered = page.request.post(
            f'{url}/api/deregister/{agent["name"]}',
            headers={'Authorization': f'Bearer {agent["token"]}'})
        if deregistered.status != 200 and not failed:
            raise SetupError(f'/api/deregister returned {deregistered.status}: {deregistered.text()}')


def send_heartbeat(page, url, name, token):
    """Keeps the registered instance alive past the server's crash timeout."""
    response = page.request.post(f'{url}/api/heartbeat/{name}',
                                 headers={'Authorization': f'Bearer {token}'})
    if response.status != 200:
        raise SetupError(f'/api/heartbeat returned {response.status}: {response.text()}')


# --- Checks -------------------------------------------------------------------

def portrait_chat_fits_and_works(run):
    for size in ((360, 780), (767, 900)):
        page = run.page(*size)
        at = f'at {size[0]}x{size[1]}'
        assert doc_scroll_width(page) <= width(page), f'{at}: document scrollWidth {doc_scroll_width(page)}'
        outside = page.evaluate("""vw => {
            const t = phoneLayoutTest, status = document.getElementById('agent-status');
            const els = [...document.querySelectorAll('header button, header a, header select')]
                .filter(el => !status.contains(el) && t.visible(el));
            return [...els, status].filter(el => {
                const r = el.getBoundingClientRect();
                return r.left < -0.5 || r.right > vw + 0.5;
            }).map(el => t.describe(el));
        }""", width(page))
        assert not outside, f'{at}: header controls outside the viewport: {outside}'
        for selector in ('.discord-pill', '#sender-label', '.input-hint'):
            expect(page.locator(selector), f'{at}: {selector} is hidden').to_be_hidden()
        status, logo = rect(page, '#agent-status'), rect(page, '.header-logo')
        assert status['top'] >= logo['bottom'], f'{at}: #agent-status top {status["top"]} is above the logo bottom {logo["bottom"]}'
        if size == (360, 780):
            with registered_agent(page, run.url) as (name, token):
                with setup(f'the status pill of {name}'):
                    expect(page.locator(f'#status-{name}')).to_be_visible()
                try:
                    for title, subtitle in (('agentchattr', ''), ('agentchattr', FORTY), (FORTY, FORTY)):
                        send_heartbeat(page, run.url, name, token)
                        set_room_title(page, title, subtitle)
                        state = f'{at}, title {title!r}, subtitle {subtitle!r}'
                        metrics = header_text_metrics(page, ('#room-title', '#room-subtitle'))
                        status, logo = metrics['status'], metrics['logo']
                        sub = metrics['texts']['#room-subtitle']['rect']
                        start = metrics['contentStart']
                        assert status['top'] >= logo['bottom'], \
                            f'{state}: #agent-status top {status["top"]} is above the logo bottom {logo["bottom"]}'
                        if subtitle:
                            assert sub['top'] >= logo['bottom'], \
                                f'{state}: #room-subtitle top {sub["top"]} is above the logo bottom {logo["bottom"]}'
                            assert status['top'] < sub['bottom'] - 0.5 and sub['top'] < status['bottom'] - 0.5, \
                                f'{state}: #room-subtitle {sub} and #agent-status {status} share no row'
                            assert abs(sub['left'] - start) <= 0.5, \
                                f'{state}: #room-subtitle left {sub["left"]} is not at the header content start {start}'
                            assert status['left'] >= sub['right'] - 0.5, \
                                f'{state}: #agent-status left {status["left"]} is before the #room-subtitle right {sub["right"]}'
                        assert metrics['statusClientWidth'] >= 1, \
                            f'{state}: #agent-status clientWidth is {metrics["statusClientWidth"]}'
                        if not subtitle:
                            assert abs(status['left'] - start) <= 0.5, \
                                f'{state}: #agent-status left {status["left"]} is not at the header content start {start}'
                        expect_header_text_clear(page, metrics, '#room-title', state)
                        if subtitle:
                            expect_header_text_clear(page, metrics, '#room-subtitle', state)
                finally:
                    set_room_title(page, 'agentchattr', '')
        assert_inside(page, page.locator('#input'), f'{at}: #input')
        assert_inside(page, page.locator('#send'), f'{at}: #send')
        message = send_message(page)
        expect(message, f'{at}: the sent message shows in the timeline').to_be_visible()


def breakpoint_has_one_value(run):
    page = run.page(767)
    press(page.locator('#jobs-toggle'))
    assert_spans(page, '#jobs-panel', 'at 767: the jobs panel')
    press(page.locator('#rules-toggle'))
    expect(page.locator('#jobs-panel'), 'at 767: opening rules closes the jobs panel').to_be_hidden()

    page = run.page(768)
    press(page.locator('#jobs-toggle'))
    expect(page.locator('#jobs-panel'), 'at 768: the jobs panel opens').to_be_visible()
    jobs, timeline = rect(page, '#jobs-panel'), rect(page, '#timeline')
    assert timeline['width'] > 0 and jobs['left'] >= timeline['right'] - 1, \
        f'at 768: the jobs panel {jobs} is not beside the timeline {timeline}'
    press(page.locator('#rules-toggle'))
    expect(page.locator('#jobs-panel'), 'at 768: the jobs panel stays open').to_be_visible()
    expect(page.locator('#rules-panel'), 'at 768: the rules panel opens').to_be_visible()

    page.set_viewport_size({'width': 767, 'height': page.viewport_size['height']})
    try:
        page.wait_for_function(
            """() => {
                const w = window.innerWidth;
                const spans = id => {
                    const e = document.getElementById(id), r = e.getBoundingClientRect();
                    return r.width > 0 && r.height > 0 && getComputedStyle(e).visibility !== 'hidden'
                        && Math.abs(r.left) <= 1 && Math.abs(r.width - w) <= 1;
                };
                const active = id => document.getElementById(id).classList.contains('active');
                return !spans('jobs-panel') && !spans('rules-panel') && spans('timeline')
                    && !active('jobs-toggle') && !active('rules-toggle');
            }""",
            timeout=2000)
    except PlaywrightTimeoutError:
        rects = {s: rect(page, s) for s in ('#jobs-panel', '#rules-panel', '#timeline')}
        classes = {s: page.locator(s).get_attribute('class') for s in ('#jobs-toggle', '#rules-toggle')}
        raise AssertionError(f'after crossing to 767: overlays not closed; rectangles {rects}; '
                             f'toggle classes {classes}') from None


def visible_height_is_unscaled(run):
    """The property follows a pinch zoom: the unscaled visible height, not the halved one."""
    with setup('load page under a pinch zoom'):
        context = run.browser.new_context(**dict(run.device))
        run.contexts.append(context)
        context.add_init_script(INIT_SCRIPT)
        context.add_init_script(PINCH_ZOOM_INIT_SCRIPT)
        page = context.new_page()
        page.set_default_timeout(5000)
        page.on('pageerror', lambda error: run.errors.append(str(error)))
        page.goto(run.url)
        page.locator('#loading-indicator.hidden').wait_for(state='attached')
    injected, phone = page.evaluate("""() => [
        window.visualViewport.height * window.visualViewport.scale,
        window.phoneLayoutQuery.matches,
    ]""")
    assert injected == 740, f'the injected visual viewport reports {injected}, not 740'
    assert phone, 'the phone layout does not apply at this viewport'
    height = page.evaluate(
        "getComputedStyle(document.documentElement).getPropertyValue('--visible-height')").strip()
    assert height == '740px', (
        f'--visible-height is {height!r} under a pinch zoom to scale 2, not 740px')


def composer_above_the_keyboard(run):
    page = run.page()
    for selector in ('#input', '#jobs-conv-input-text'):
        size = page.locator(selector).evaluate('e => parseFloat(getComputedStyle(e).fontSize)')
        assert size >= 16, f'{selector} font size is {size}px, under 16px'
    content = page.evaluate("document.querySelector('meta[name=viewport]').content")
    props = {}
    for token in content.lower().split(','):
        key, sep, value = token.partition('=')
        if not sep or not key.strip():
            raise SetupError(f'viewport meta token {token!r} is malformed: {content!r}')
        props[key.strip()] = value.strip()
    try:
        maximum_scale = float(props.get('maximum-scale', '10'))
    except ValueError:
        raise SetupError(f'viewport meta maximum-scale is not a number: {content!r}') from None
    assert props.get('user-scalable', 'yes') not in ('no', '0') and maximum_scale > 1, \
        f'viewport meta disables pinch zoom: {content!r}'

    full = dict(page.viewport_size)
    half = {'width': full['width'], 'height': full['height'] // 2}
    message = send_message(page)
    press(page.locator('#input'))
    page.set_viewport_size(half)
    expect_both_inside(page, page.locator('#input'), message,
                       'with the viewport halved: #input and the newest message')

    page.set_viewport_size(full)
    create_job(page)
    field = page.locator('#jobs-conv-input-text')
    press(field)
    page.set_viewport_size(half)
    job_message = send_job_message(page)
    expect_both_inside(page, field, job_message,
                       'with the viewport halved: #jobs-conv-input-text and the sent job message')


def close_launcher(page):
    press(page.locator('.session-launcher-dialog .session-launcher-header button'))


def close_help(page):
    press(page.locator('.hg-modal-close'))


# (opener, panel, close) for each overlay the SPEC lists; close None means tap the opener.
FULL_WIDTH_PANELS = [
    ('#jobs-toggle', '#jobs-panel'),
    ('#rules-toggle', '#rules-panel'),
    ('#pins-toggle', '#pins-panel'),
    ('#settings-toggle', '#settings-bar'),
    ('#channel-drawer-toggle', '#channel-sidebar'),
]
CONTAINED_OVERLAYS = [
    ('#schedule-btn', '#schedule-popover', None),
    ('#session-launch-btn', '.session-launcher-dialog', close_launcher),
    ('#help-btn', '#help-guide', close_help),
]
FULL_WIDTH_OPENERS = {opener for opener, _ in FULL_WIDTH_PANELS}


def assert_overlay_open(page, opener, panel):
    expect(page.locator(panel).first, f'{panel} opens from {opener}').to_be_visible()
    if opener in FULL_WIDTH_OPENERS:
        assert_spans(page, panel)
        expect(page.locator(opener), f'{opener} is active while {panel} is open').to_have_class(re.compile(r'\bactive\b'))
        return
    assert_inside(page, page.locator(panel).first, panel)
    if panel == '#help-guide':
        cards = page.locator('.hg-module').evaluate_all(
            'els => els.map(e => e.getBoundingClientRect().toJSON())')
        assert cards, 'the help guide shows no .hg-module cards'
        for i, card in enumerate(cards):
            assert card['left'] >= -0.5 and card['right'] <= width(page) + 0.5, \
                f'help card {i} is outside the viewport width'
            assert i == 0 or card['top'] >= cards[i - 1]['bottom'] - 0.5, \
                f'help card {i} overlaps the one before it'


def expect_over_timeline(page, panel, timeline_top):
    """Waits briefly for the panel to lie over the timeline, which stays at timeline_top."""
    try:
        page.wait_for_function(
            """([selector, top]) => {
                const panel = document.querySelector(selector);
                const r = panel.getBoundingClientRect();
                const header = document.querySelector('header').getBoundingClientRect();
                const timeline = document.getElementById('timeline').getBoundingClientRect();
                const hit = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
                return Math.abs(timeline.top - top) <= 0.5
                    && r.top >= header.bottom - 0.5
                    && r.bottom <= visualViewport.offsetTop + visualViewport.height + 0.5
                    && !!hit && panel.contains(hit)
                    && panel.getAnimations().length === 0
                    && phoneLayoutTest.opacity(panel) > 0;
            }""",
            arg=[panel, timeline_top], timeout=2000)
    except PlaywrightTimeoutError:
        state = page.evaluate(
            """(selector) => Object.assign(Object.fromEntries(
                ['header', selector, '#timeline'].map(s => [s,
                    document.querySelector(s).getBoundingClientRect().toJSON()])),
                {'visible viewport bottom': visualViewport.offsetTop + visualViewport.height})""",
            panel)
        raise AssertionError(f'{panel} does not lie over the timeline, whose top was '
                             f'{timeline_top}: {state}') from None


def assert_overlay_closed(page, opener, panel):
    expect(page.locator(panel).first, f'{panel} is closed').to_be_hidden()
    if opener in FULL_WIDTH_OPENERS:
        expect(page.locator(opener), f'{opener} is not active once {panel} is closed').not_to_have_class(
            re.compile(r'\bactive\b'))


def panels_are_one_at_a_time_overlays(run):
    page = run.page(360)
    set_channel_setting(page, 'sidebar')
    history = page.evaluate('history.length')
    over_timeline = ('#pins-panel', '#settings-bar')
    timeline_top = rect(page, '#timeline')['top']
    press(page.locator('#jobs-toggle'))
    assert_overlay_open(page, '#jobs-toggle', '#jobs-panel')
    press(page.locator('#help-btn'))
    assert_overlay_closed(page, '#jobs-toggle', '#jobs-panel')
    assert_overlay_open(page, '#help-btn', '#help-guide')
    close_help(page)
    # The help guide opens while the schedule popover is open, so its step asserts that one closes.
    overlays = FULL_WIDTH_PANELS + [CONTAINED_OVERLAYS[0][:2], CONTAINED_OVERLAYS[2][:2],
                                    CONTAINED_OVERLAYS[1][:2]]
    previous = None
    for opener, panel in overlays:
        if previous == ('#help-btn', '#help-guide'):
            close_help(page)  # its backdrop covers the session launcher's opener
        press(page.locator(opener))
        if previous:
            assert_overlay_closed(page, *previous)
        assert_overlay_open(page, opener, panel)
        if panel in over_timeline:
            expect_over_timeline(page, panel, timeline_top)
        previous = (opener, panel)
    close_launcher(page)

    closers = {opener: close for opener, _, close in CONTAINED_OVERLAYS}
    for opener, panel in FULL_WIDTH_PANELS + [(o, p) for o, p, _ in CONTAINED_OVERLAYS]:
        press(page.locator(opener))
        assert_overlay_open(page, opener, panel)
        if panel in over_timeline:
            expect_over_timeline(page, panel, timeline_top)
        close = closers.get(opener)
        if close:
            close(page)
        else:
            press(page.locator(opener))
        assert_overlay_closed(page, opener, panel)
        assert_spans(page, '#timeline', f'the timeline after closing {panel}')
    assert page.evaluate('history.length') == history, 'an overlay added a history entry'

    short = run.page(360, 480)
    timeline_top = rect(short, '#timeline')['top']
    press(short.locator('#settings-toggle'))
    expect_over_timeline(short, '#settings-bar', timeline_top)


def channel_drawer(run):
    page = run.page()
    set_channel_setting(page, 'top')
    overflows = "() => { const t = document.getElementById('channel-tabs'); return t.scrollWidth > t.clientWidth; }"
    created = 0
    while not page.evaluate(overflows):
        if created == 8:
            raise SetupError('eight channels created without #channel-tabs overflowing')
        create_channel(page)
        created += 1
    tabs = rect(page, '#channel-tabs')
    assert tabs['right'] <= width(page) + 0.5, f'#channel-tabs right edge {tabs["right"]} is outside the viewport'
    assert doc_scroll_width(page) <= width(page), f'the document scrolls horizontally ({doc_scroll_width(page)})'
    expect(page.locator('#channel-drawer-toggle'), 'no menu button with the top bar').to_be_hidden()

    set_channel_setting(page, 'sidebar')
    assert_spans(page, '#timeline', 'with the drawer closed, the timeline')
    press(page.locator('#channel-drawer-toggle'))
    expect(page.locator('#channel-sidebar'), 'the drawer opens').to_be_visible()
    current = page.evaluate('window.activeChannel')
    press(page.locator(f'#channel-sidebar .channel-sidebar-row[data-channel="{current}"] .channel-sidebar-row-label'))
    expect(page.locator('#channel-sidebar'), "tapping the current channel's row leaves the drawer open").to_be_visible()
    rows = page.locator('#channel-sidebar .channel-sidebar-row:visible')
    other = next((c for c in (rows.nth(i).get_attribute('data-channel') for i in range(rows.count())) if c != current), None)
    if other is None:
        raise SetupError('the drawer shows no channel other than the current one')
    press(page.locator(f'#channel-sidebar .channel-sidebar-row[data-channel="{other}"] .channel-sidebar-row-label'))
    expect(page.locator('#channel-sidebar'), 'choosing a channel closes the drawer').to_be_hidden()
    assert page.evaluate('window.activeChannel') == other, f'{other} is not the current channel'


def touch_targets(run):
    page = run.page(360)
    failures = []

    def check(selector, visible_only=True, opaque_only=False):
        failures.extend(hit_failures(page, selector, visible_only, opaque_only))

    set_channel_setting(page, 'top')
    channel = create_channel(page)
    message = send_message(page, code_block=True)
    set_channel_setting(page, 'sidebar')
    create_job(page)
    job_message = send_job_message(page)

    check(controls_in('header'))
    check(controls_in('footer'))

    # The jobs panel is open on the setup job's conversation.
    press(job_message.locator('.job-msg-text'))
    check('.job-msg-del-btn', visible_only=False)
    press(job_message.locator('.job-msg-del-btn'))
    check('.job-msg-confirm-yes, .job-msg-confirm-no', visible_only=False)
    check(controls_in('#jobs-conversation-view'))
    press(page.locator('#jobs-conversation-view .jobs-back-btn'))
    check(controls_in('#jobs-panel'))
    press(page.locator('#jobs-toggle'))

    press(page.locator('#rules-toggle'))
    rule = unique('Phone rule')
    with setup('a rule'):
        press(page.locator('#rules-panel .jobs-create-btn'))
        page.locator('.rule-create-text').fill(rule)
        page.locator('.rule-create-text').press('Enter')
        card = page.locator('.rule-card').filter(has_text=rule)
        expect(card).to_have_count(1)
    check(controls_in('#rules-panel'))
    press(card.locator('.rule-text'))
    check('.rule-card.editing .rule-edit-actions button', visible_only=False)
    press(page.locator('#rules-toggle'))

    pin_message(page, message)
    press(page.locator('#pins-toggle'))
    first_line = message.locator('.msg-text').inner_text().split('\n')[0]
    if page.locator('#pins-list .todo-item').filter(has_text=first_line).count() == 0:
        raise SetupError(f'#pins-list holds no .todo-item with "{first_line}"')
    check(controls_in('#pins-panel'))
    press(page.locator('#pins-toggle'))

    for opener, panel in (('#settings-toggle', '#settings-bar'),
                          ('#schedule-btn', '#schedule-popover')):
        press(page.locator(opener))
        check(controls_in(panel))
        press(page.locator(opener))
    press(page.locator('#session-launch-btn'))
    check(controls_in('.session-launcher-dialog'))
    close_launcher(page)
    press(page.locator('#help-btn'))
    check(controls_in('#help-guide'))
    close_help(page)

    press(message.locator('.msg-text'))
    scope = f'.message[data-id="{message.get_attribute("data-id")}"]'
    check(', '.join(f'{scope} {s}' for s in ('.msg-actions button', '.bubble-copy',
                                              '.convert-job-pill', '.code-copy-btn')), visible_only=False)

    drawer = page.locator('#channel-drawer-toggle')
    if drawer.is_visible():
        press(drawer)
        check(controls_in('#channel-sidebar'), opaque_only=True)
        row = f'#channel-sidebar .channel-sidebar-row[data-channel="{channel}"]'
        press(page.locator(f'{row} .channel-sidebar-row-label'))
        check(f'{row} .channel-sidebar-row-actions button', visible_only=False)
    else:
        failures.append('#channel-drawer-toggle is not rendered and visible')
    assert not failures, f'{len(failures)} controls fail the 44px hit test: {failures}'


def settle_timeline(page):
    """Waits for the timeline to finish growing to its full height and scroll to the bottom.

    A reused WebKit browser lays a fresh batch of messages out in steps, so a tap taken before
    it settles lands on the footer row instead of the control it aims at.
    """
    page.wait_for_function(
        """() => {
            const timeline = document.getElementById('timeline');
            return timeline.scrollHeight - timeline.clientHeight - timeline.scrollTop <= 1;
        }""", timeout=5000)


def reveal_cycle(page, control, tap_target, what):
    expect_opacity(control, False, f'{what} before the tap')
    press(tap_target)
    expect_opacity(control, True, f'{what} after the tap')


def tap_at_centre(page, control):
    """Sends a tap at the control's centre without waiting on what the hit test there returns."""
    control.evaluate('el => el.scrollIntoView({block: "center", inline: "center"})')
    box = control.evaluate('e => e.getBoundingClientRect().toJSON()')
    x, y = box['left'] + box['width'] / 2, box['top'] + box['height'] / 2
    if page.evaluate('navigator.maxTouchPoints') > 0:
        page.touchscreen.tap(x, y)
    else:
        page.mouse.click(x, y)


def tap_reveals_hover_controls(run):
    orientations = [{}]
    if run.device_name == 'iPhone 13':
        landscape = {'width': 844, 'height': 390}
        orientations.append({'width': 844, 'height': 390, 'screen': landscape})
    for orientation in orientations:
        page = run.page(**orientation)
        at = 'landscape' if orientation else 'portrait'
        if not page.evaluate("matchMedia('(hover: none)').matches"):
            raise SetupError(f'{at}: (hover: none) does not match')
        message = send_message(page, code_block=True)
        text = message.locator('.msg-text')

        reveal_cycle(page, message.locator('.reply-btn'), text, f'{at}: .reply-btn')
        press(message.locator('.reply-btn'))
        replying = page.evaluate('() => replyingTo && String(replyingTo.id)')
        assert replying == message.get_attribute('data-id'), f'{at}: replyingTo.id is {replying}'
        try:
            page.wait_for_function(
                """el => el.getBoundingClientRect().bottom
                    <= document.getElementById('timeline').getBoundingClientRect().bottom + 0.5""",
                arg=message.element_handle(), timeout=2000)
        except PlaywrightTimeoutError:
            bottom = message.evaluate('e => e.getBoundingClientRect().bottom')
            timeline = rect(page, '#timeline')['bottom']
            raise AssertionError(f"{at}: newest message's bottom {bottom} is below #timeline's {timeline}"
                                 ' after starting a reply') from None
        tap_elsewhere(page)
        expect_opacity(message.locator('.reply-btn'), False, f'{at}: .reply-btn after a tap elsewhere')

        reveal_cycle(page, message.locator('.code-copy-btn'), text, f'{at}: .code-copy-btn')
        tap_elsewhere(page)
        expect_opacity(message.locator('.code-copy-btn'), False, f'{at}: .code-copy-btn after a tap elsewhere')

        pill = message.locator('.convert-job-pill')
        reveal_cycle(page, pill, text, f'{at}: .convert-job-pill')
        box = pill.evaluate('e => e.getBoundingClientRect().toJSON()')
        for part in ('.msg-time', '.msg-num'):
            other = message.locator(part).evaluate('e => e.getBoundingClientRect().toJSON()')
            assert not intersects(box, other), f'{at}: .convert-job-pill {box} intersects {part} {other}'
        try:
            page.wait_for_function(
                """el => el.getBoundingClientRect().bottom
                    <= document.getElementById('timeline').getBoundingClientRect().bottom + 0.5""",
                arg=message.element_handle(), timeout=2000)
        except PlaywrightTimeoutError:
            bottom = message.evaluate('e => e.getBoundingClientRect().bottom')
            timeline = rect(page, '#timeline')['bottom']
            raise AssertionError(
                f"{at}: revealed newest message's bottom {bottom} is below #timeline's {timeline}") from None
        tap_elsewhere(page)
        expect_opacity(pill, False, f'{at}: .convert-job-pill after a tap elsewhere')

        create_job(page)
        job_message = send_job_message(page)
        delete = job_message.locator('.job-msg-del-btn')
        reveal_cycle(page, delete, job_message.locator('.job-msg-text'), f'{at}: .job-msg-del-btn')
        tap_elsewhere(page)
        expect_opacity(delete, False, f'{at}: .job-msg-del-btn after a tap elsewhere')
        press(page.locator('#jobs-toggle'))

        set_channel_setting(page, 'top')
        expect_opacity(page.locator('#channel-add-btn'), True, f'{at}: #channel-add-btn with no tap')

        if orientation:
            pill = page.locator('.discord-pill')
            reveal_cycle(page, pill, page.locator('.header-logo'), f'{at}: .discord-pill')
            tap_elsewhere(page)
            expect_opacity(pill, False, f'{at}: .discord-pill after a tap elsewhere')


def assert_controls_placed(page, message, which, cycle_todo=False):
    """Asserts the revealed message's controls lie in its bubble's strip, before the pill.

    With cycle_todo, again after each of two .todo-hint presses, so for every todo label.
    """
    def check(what):
        actions = message.locator('.msg-actions')
        assert inside_viewport(page, actions), \
            f"{what}: .msg-actions {actions.evaluate('e => e.getBoundingClientRect().toJSON()')} " \
            f'is not inside the viewport {page.viewport_size}'
        parts = message.evaluate('''el => {
            const box = e => e.getBoundingClientRect().toJSON();
            return {
                buttons: [...el.querySelectorAll('.msg-actions button')]
                    .map(b => ({what: phoneLayoutTest.describe(b), rect: box(b)})),
                bubble: box(el.querySelector('.chat-bubble')),
                pill: box(el.querySelector('.convert-job-pill')),
                text: box(el.querySelector('.msg-text')),
            };
        }''')
        bubble, pill = parts['bubble'], parts['pill']
        for button in parts['buttons']:
            b = button['rect']
            assert inside(b, bubble), f"{what}: {button['what']} {b} is not inside .chat-bubble {bubble}"
            assert b['top'] < pill['bottom'] - 0.5 and b['bottom'] > pill['top'] + 0.5, \
                f"{what}: {button['what']} {b} is not level with .convert-job-pill {pill}"
            assert b['right'] <= pill['left'] + 0.5, \
                f"{what}: {button['what']} {b} is not before .convert-job-pill {pill}"
            assert not intersects(b, parts['text']), \
                f"{what}: {button['what']} {b} intersects .msg-text {parts['text']}"

    if not cycle_todo:
        check(which)
        return
    hint = message.locator('.todo-hint')
    label = hint.text_content()
    check(f'{which} ({label})')
    for _ in range(2):
        press(hint)
        expect(hint).not_to_have_text(label)
        label = hint.text_content()
        check(f'{which} ({label})')


def message_controls_take_no_width(run):
    page = run.page()
    if not page.evaluate('window.phoneLayoutQuery.matches'):
        raise SetupError('the phone layout does not apply at this viewport')
    messages = [
        ('long self', send_message(page, long=True), True, True, False),
        ('short self', send_message(page), False, False, False),
        ('long agent', send_agent_message(page, long_text(unique('Phone agent'))), True, False, False),
        ('short agent', send_agent_message(page, unique('Phone agent')), False, False, True),
    ]
    # A multi-line composer, or a message arriving during the smooth scroll to a tall one, can
    # leave the timeline no longer following; follow it again so it can settle at the bottom.
    page.evaluate('() => scrollToBottom(true)')
    settle_timeline(page)
    for which, message, long, at_max_width, cycles_todo in messages:
        bubble = message.locator('.chat-bubble')

        def bubble_width():
            return bubble.evaluate('e => e.getBoundingClientRect().width')

        if long:
            w, w2 = bubble.evaluate('''bubble => {
                const actions = bubble.closest('.message').querySelector('.msg-actions');
                const parent = actions.parentElement, next = actions.nextSibling;
                const before = bubble.getBoundingClientRect().width;
                actions.remove();
                const after = bubble.getBoundingClientRect().width;
                parent.insertBefore(actions, next);
                return [before, after];
            }''')
            assert abs(w - w2) <= 0.5, \
                f'{which}: .chat-bubble is {w}px wide with .msg-actions in place and {w2}px without it'
        if at_max_width:
            w, resolved = bubble.evaluate('''bubble => {
                const style = getComputedStyle(bubble);
                const width = parseFloat(style.width);
                const probe = document.createElement('div');
                probe.style.cssText = 'flex: none; width: 100%; padding: 0; border: 0';
                probe.style.boxSizing = style.boxSizing;
                probe.style.maxWidth = style.maxWidth;
                bubble.parentElement.appendChild(probe);
                const max = parseFloat(getComputedStyle(probe).width);
                probe.remove();
                return [width, max];
            }''')
            assert w >= resolved - 0.5, f'{which}: .chat-bubble is {w}px wide, under its max-width {resolved}px'

        before = bubble_width()
        reply = message.locator('.reply-btn')
        press(message.locator('.msg-text'))
        expect_opacity(reply, True, f'{which}: .reply-btn after the tap')
        if long:
            after = bubble_width()
            assert abs(after - before) <= 0.5, \
                f'{which}: .chat-bubble is {before}px wide before the reveal and {after}px after'

        assert_controls_placed(page, message, which, cycle_todo=cycles_todo)
        tap_elsewhere(page)

    page = run.page(360)
    if not page.evaluate('window.phoneLayoutQuery.matches'):
        raise SetupError('the phone layout does not apply at this viewport')
    message = send_agent_message(page, unique('Phone agent'))
    page.evaluate('() => scrollToBottom(true)')
    settle_timeline(page)
    press(message.locator('.msg-text'))
    expect_opacity(message.locator('.reply-btn'), True, '360px short agent: .reply-btn after the tap')
    assert_controls_placed(page, message, '360px short agent', cycle_todo=True)


def resolved_proposal_keeps_its_text_clear(run):
    page = run.page()
    if not page.evaluate('window.phoneLayoutQuery.matches'):
        raise SetupError('the phone layout does not apply at this viewport')
    card = propose_rule(page, unique('Phone rule'))
    press(card.locator('.proposal-request-changes'))
    expect(card.locator('.proposal-status-resolved')).to_have_count(1)
    expect(card.locator('.msg-actions')).to_have_count(1)
    settle_timeline(page)
    press(card.locator('.rule-proposal-text'))
    expect_opacity(card.locator('.reply-btn'), True, 'resolved proposal: .reply-btn after the tap')
    actions = card.locator('.msg-actions')
    assert inside_viewport(page, actions), \
        f"resolved proposal: .msg-actions {actions.evaluate('e => e.getBoundingClientRect().toJSON()')} " \
        f'is not inside the viewport {page.viewport_size}'
    parts = card.evaluate('''el => {
        const box = e => e.getBoundingClientRect().toJSON();
        return {
            buttons: [...el.querySelectorAll('.msg-actions button')]
                .map(b => ({what: phoneLayoutTest.describe(b), rect: box(b)})),
            parts: ['.proposal-status-resolved', '.rule-proposal-text', '.proposal-header']
                .map(s => [s, box(el.querySelector(s))]),
        };
    }''')
    for button in parts['buttons']:
        for part, r in parts['parts']:
            assert not intersects(button['rect'], r), \
                f"resolved proposal: {button['what']} {button['rect']} intersects {part} {r}"


def desktop_unchanged(run):
    page = run.page()
    message = send_message(page)
    expect(page.locator('#channel-drawer-toggle'), 'no menu button on desktop').to_be_hidden()
    expect(page.locator('#sender-label')).to_be_visible()
    expect(page.locator('.input-hint')).to_be_visible()
    status, logo = rect(page, '#agent-status'), rect(page, '.header-logo')
    assert status['top'] < logo['bottom'], '#agent-status is not on the logo row'

    press(page.locator('#jobs-toggle'))
    press(page.locator('#rules-toggle'))
    for grip in ('.channel-sidebar-grip', '.jobs-grip', '.rules-grip'):
        expect(page.locator(grip), f'{grip} is visible').to_be_visible()
    page.locator('.jobs-grip').hover()  # waits out the panel's slide-in transition
    before = rect(page, '#jobs-panel')['width']
    grip = rect(page, '.jobs-grip')
    x, y = grip['left'] + grip['width'] / 2, grip['top'] + grip['height'] / 2
    page.mouse.move(x, y)
    page.mouse.down()
    page.mouse.move(x - 60, y, steps=5)
    page.mouse.up()
    assert rect(page, '#jobs-panel')['width'] != before, 'dragging .jobs-grip leaves the jobs panel width unchanged'
    press(page.locator('#jobs-toggle'))
    press(page.locator('#rules-toggle'))

    page.set_viewport_size({'width': 900, 'height': 900})
    press(page.locator('#help-btn'))
    expect(page.locator('.hg-spotlight').first, 'the help guide is anchored at 900').to_be_attached()
    expect(page.locator('.hg-modal'), 'no stacked help guide at 900').to_have_count(0)
    page.set_viewport_size({'width': 899, 'height': 900})
    expect(page.locator('.hg-modal'), 'the help guide is stacked at 899').to_be_attached()
    expect(page.locator('.hg-spotlight'), 'no spotlights at 899').to_have_count(0)
    close_help(page)

    page.set_viewport_size(DESKTOP['viewport'])
    page.mouse.move(1, 1)
    reply = message.locator('.reply-btn')
    expect_opacity(reply, False, '.reply-btn before the hover')
    message.hover()
    expect_opacity(reply, True, '.reply-btn while hovered')
    parts = message.evaluate('''el => ({
        buttons: [...el.querySelectorAll('.msg-actions button')].map(b => ({
            what: phoneLayoutTest.describe(b), rect: b.getBoundingClientRect().toJSON()})),
        bubble: el.querySelector('.chat-bubble').getBoundingClientRect().toJSON(),
    })''')
    for button in parts['buttons']:
        assert not intersects(button['rect'], parts['bubble']), \
            f"at 1280px the hovered {button['what']} {button['rect']} intersects .chat-bubble {parts['bubble']}"
    page.mouse.move(1, 1)
    expect_opacity(reply, False, '.reply-btn after the mouse leaves')

    set_channel_setting(page, 'top')
    page.mouse.move(1, 1)
    expect_opacity(page.locator('#channel-add-btn'), False, '#channel-add-btn before the hover')
    page.locator('#channel-bar').hover()
    expect_opacity(page.locator('#channel-add-btn'), True, '#channel-add-btn while #channel-bar is hovered')


def hover_controls_at_phone_width(run):
    page = run.page(700, 900)
    if not page.evaluate('window.phoneLayoutQuery.matches'):
        raise SetupError('at 700px the phone layout does not apply')
    message = send_message(page)
    # Not the newest: the hovered newest message grows its strip past #timeline's visible bottom.
    send_message(page)
    settle_timeline(page)
    reply = message.locator('.reply-btn')
    message.hover()
    centre = reply.evaluate('''el => {
        const r = el.getBoundingClientRect();
        return [r.left + r.width / 2, r.top + r.height / 2];
    }''')
    miss_at_centre = '''([el, [x, y]]) => {
        const hit = document.elementFromPoint(x, y);
        return hit && (hit === el || el.contains(hit)) ? null : hit ? phoneLayoutTest.describe(hit) : 'nothing';
    }'''
    page.mouse.move(*centre)
    expect_opacity(reply, True, 'at 700px .reply-btn while hovered')
    miss = page.evaluate(miss_at_centre, [reply.element_handle(), centre])
    assert miss is None, f'at 700px the hovered .reply-btn does not receive the pointer: {miss}'
    parts = message.evaluate('''el => {
        const box = e => e.getBoundingClientRect().toJSON();
        return {
            buttons: [...el.querySelectorAll('.msg-actions button')]
                .map(b => ({what: phoneLayoutTest.describe(b), rect: box(b)})),
            actions: box(el.querySelector('.msg-actions')),
            bubble: box(el.querySelector('.chat-bubble')),
            parts: ['.msg-text', '.bubble-header'].map(s => [s, box(el.querySelector(s))]),
        };
    }''')
    actions, bubble = parts['actions'], parts['bubble']
    for button in parts['buttons']:
        b = button['rect']
        assert inside(b, bubble), f"at 700px: {button['what']} {b} is not inside .chat-bubble {bubble}"
        for part, r in parts['parts']:
            assert not intersects(b, r), f"at 700px: {button['what']} {b} intersects {part} {r}"
    assert actions['left'] - bubble['left'] < bubble['right'] - actions['right'], \
        f'at 700px: .msg-actions {actions} is not at the start edge of .chat-bubble {bubble}'
    page.mouse.move(1, 1)
    expect_opacity(reply, False, 'at 700px .reply-btn after the mouse leaves')
    miss = page.evaluate(miss_at_centre, [reply.element_handle(), centre])
    assert miss is not None, 'at 700px the hidden .reply-btn receives the pointer at its centre'


def mention_toggle_hover_differs_from_active(run):
    page = run.page()
    with registered_agent(page, run.url) as (name, _):
        toggle = page.locator(f'.mention-toggle[data-agent="{name}"]')
        expect(toggle).to_be_visible()
        if toggle.evaluate('el => el.classList.contains("active")'):
            raise SetupError('no inactive .mention-toggle on the page')

        def reading():
            toggle.evaluate('el => Promise.all(el.getAnimations().map(a => a.finished))')
            return toggle.evaluate(
                'el => ({borderColor: getComputedStyle(el).borderColor, color: getComputedStyle(el).color})')

        def resolved(variable):
            return page.evaluate(
                """variable => {
                    const probe = document.createElement('span');
                    probe.style.color = `var(${variable})`;
                    document.body.append(probe);
                    const colour = getComputedStyle(probe).color;
                    probe.remove();
                    return colour;
                }""", variable)

        toggle.hover()
        hovered = reading()
        toggle.evaluate('el => el.classList.add("active")')
        active = reading()
        for variable in ('--border-strong', '--text'):
            if active['borderColor'] == resolved(variable):
                raise SetupError(f'agent colour equals {variable} for {name}')
        assert hovered['borderColor'] != active['borderColor'], \
            "hovered inactive toggle's borderColor equals the active toggle's"
        assert hovered['color'] != active['color'], \
            "hovered inactive toggle's color equals the active toggle's"


def in_delete_mode(page):
    return page.evaluate('document.getElementById("messages").classList.contains("delete-mode")')


def a_hidden_control_takes_no_tap(run):
    page = run.page(360)
    message = send_message(page)
    settle_timeline(page)
    actions = message.locator('.msg-actions')
    id = message.get_attribute('data-id')

    def replying_to():
        return page.evaluate('() => replyingTo && String(replyingTo.id)')

    expect_opacity(actions, False, '.msg-actions before the first tap')
    for button in actions.locator('button').element_handles():
        what, miss = button.evaluate(
            'el => [phoneLayoutTest.describe(el), phoneLayoutTest.centreMiss(el)]')
        assert miss is not None, f'the unrevealed {what} receives a tap at its centre'
    tap_at_centre(page, actions.locator('.reply-btn'))
    replying = replying_to()
    assert replying is None, \
        f'the first tap on the unrevealed .reply-btn set replyingTo.id to {replying}'
    expect(message.locator('#reply-preview'), 'the first tap opened a reply preview') \
        .to_have_count(0)

    # The first tap reveals and runs nothing, so the message stays revealed and the next tap acts.
    revealed = message.evaluate('el => el.classList.contains("touch-revealed")')
    assert revealed, 'the first tap on the unrevealed .reply-btn did not reveal the message'
    press(message.locator('.reply-btn'))
    preview = page.locator('#reply-preview')
    expect(preview, 'the tap on the revealed .reply-btn shows a reply preview').to_have_count(1)

    # The open reply grows the footer and shortens the timeline, so the delete half cancels it
    # first and waits for the timeline to settle before measuring the control's centre.
    press(preview.locator('.reply-cancel'))
    expect(preview, 'the cancelled reply').to_have_count(0)
    settle_timeline(page)
    tap_elsewhere(page)
    expect_opacity(actions, False, '.msg-actions before the first tap on .delete-btn')
    tap_at_centre(page, actions.locator('.delete-btn'))
    assert not in_delete_mode(page), \
        'the first tap on the unrevealed .delete-btn entered delete mode'

    revealed = message.evaluate('el => el.classList.contains("touch-revealed")')
    assert revealed, 'the unrevealed .delete-btn did not reveal the message on the second tap'
    press(message.locator('.delete-btn'))
    assert in_delete_mode(page), 'the tap on the revealed .delete-btn did not enter delete mode'
    press(page.locator('.delete-bar-confirm'))
    assert not in_delete_mode(page), '.delete-bar-confirm did not leave delete mode'
    expect(message).to_have_count(0)

    tap_elsewhere(page)

    create_job(page)
    job_message = send_job_message(page)
    job_actions = job_message.locator('.job-msg-actions')
    expect_opacity(job_actions, False, '.job-msg-actions before the first tap on .job-msg-del-btn')
    tap_at_centre(page, job_message.locator('.job-msg-del-btn'))
    assert job_actions.evaluate('e => e.classList.contains("confirming")') is False, \
        'the first tap on the unrevealed .job-msg-del-btn started its confirming state'

    assert job_message.evaluate('el => el.classList.contains("touch-revealed")'), \
        'the unrevealed .job-msg-del-btn did not reveal its item'
    expect_opacity(job_actions, True, '.job-msg-actions after the first tap on .job-msg-del-btn')
    press(job_message.locator('.job-msg-del-btn'))
    confirm = job_message.locator('.job-msg-confirm-yes')
    expect(confirm, '.job-msg-confirm-yes after the revealed .job-msg-del-btn acts') \
        .to_be_visible()
    press(job_message.locator('.job-msg-confirm-no'))
    expect(confirm, '.job-msg-confirm-yes after .job-msg-confirm-no').to_have_count(0)

    card_id = send_decision_card(page)
    card = page.locator(f'.message[data-id="{card_id}"]')
    choice = card.locator('.decision-choice').filter(has_text='yes')
    # The job view covers the timeline, and a second message arriving in the list moves the
    # card's rectangle between a read of the point and the tap sent there. Close the job view,
    # stop the page following new messages, then settle and read the point while nothing moves.
    page.evaluate('() => closeOtherPanels(null)')
    page.wait_for_timeout(300)
    page.evaluate('''() => {
        autoScroll = false;
        const timeline = document.getElementById('timeline');
        timeline.scrollTop = timeline.scrollHeight;
    }''')
    page.wait_for_timeout(300)
    point = choice.evaluate('''el => {
        const r = el.getBoundingClientRect();
        return {x: r.left + r.width / 2, y: r.top + r.height / 2,
                miss: phoneLayoutTest.centreMiss(el)};
    }''')
    assert point['miss'] is None, f'the unrevealed .decision-choice centre {point["miss"]}'
    if page.evaluate('navigator.maxTouchPoints') > 0:
        page.touchscreen.tap(point['x'], point['y'])
    else:
        page.mouse.click(point['x'], point['y'])
    expect(card.locator('.decision-resolved'), 'the card after the tap on the unrevealed choice') \
        .to_have_text(re.compile(r'\byes\b'))
    expect(card.locator('.decision-choice'), 'the choice buttons after the card resolved') \
        .to_have_count(0)


PHONE_CHECKS = [portrait_chat_fits_and_works, breakpoint_has_one_value,
                composer_above_the_keyboard, visible_height_is_unscaled,
                panels_are_one_at_a_time_overlays, channel_drawer,
                touch_targets, a_hidden_control_takes_no_tap, tap_reveals_hover_controls,
                message_controls_take_no_width, resolved_proposal_keeps_its_text_clear]


def run_check(check, run):
    name = f'{check.__name__} {run.engine}'
    try:
        check(run)
        assert not run.errors, f'page errors: {run.errors}'
    except SetupError as error:
        print(f'SETUP ERROR {name}: {error}', flush=True)
    except AssertionError as error:
        print(f'FAIL {name}: {summary(error)}', flush=True)
    except Exception as error:
        print(f'ERROR {name}: {type(error).__name__}: {summary(error)}', flush=True)
    else:
        print(f'PASS {name}', flush=True)
        return True
    finally:
        run.close()
    return False


def main():
    global MCP_URL
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url', help='URL of the isolated test app')
    parser.add_argument('mcp_port', type=int, help='the server\'s MCP HTTP port')
    args = parser.parse_args()
    MCP_URL = f'http://127.0.0.1:{args.mcp_port}/mcp'
    passed = True
    with sync_playwright() as playwright:
        for engine, device_name in ENGINES:
            browser = getattr(playwright, engine).launch()
            try:
                device = {key: value for key, value in playwright.devices[device_name].items()
                          if key != 'default_browser_type'}
                for check in PHONE_CHECKS:
                    passed &= run_check(check, Run(browser, args.url, engine, device_name, device))
                if engine == 'chromium':
                    passed &= run_check(
                        desktop_unchanged, Run(browser, args.url, engine, None, DESKTOP))
                    passed &= run_check(
                        hover_controls_at_phone_width, Run(browser, args.url, engine, None, DESKTOP))
                    passed &= run_check(
                        mention_toggle_hover_differs_from_active,
                        Run(browser, args.url, engine, None, DESKTOP))
            finally:
                browser.close()
    sys.exit(0 if passed else 1)


if __name__ == '__main__':
    main()
