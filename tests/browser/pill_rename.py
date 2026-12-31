"""A rename refused by the server changes nothing, and the page says why.

`just test-browser` runs this script; it takes the server's URL as its one
argument (http://127.0.0.1:PORT). It registers one `claude` agent for the check
and deregisters it on exit.
"""
import argparse

from playwright.sync_api import expect, sync_playwright

from phone_layout import registered_agent, send_heartbeat


def refused_rename_is_explained(page, url):
    with registered_agent(page, url) as (name, token):
        page.goto(url)
        page.locator('#loading-indicator.hidden').wait_for(state='attached')
        send_heartbeat(page, url, name, token)
        label = page.locator(f'#status-{name} .status-label')
        expect(label).to_be_visible()
        before = label.text_content()
        page.locator(f'#status-{name}').click()
        expect(page.locator('.pill-popover-input')).to_have_value(name)
        page.locator('.pill-popover-input').fill('codex')
        send_heartbeat(page, url, name, token)
        page.locator('.pill-popover-confirm').click()
        toast = page.locator('.toast--error')
        expect(toast).to_be_visible()
        text = toast.text_content().strip()
        assert text and text != 'undefined', f'error toast reads {text!r}'
        expect(label).to_have_text(before)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url', help='URL of the isolated test app')
    args = parser.parse_args()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            page = browser.new_page(viewport={'width': 1280, 'height': 900})
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.add_init_script("localStorage.setItem('chattr-help-seen', '1');")
            refused_rename_is_explained(page, args.url)
            assert not errors, errors
            print('PASS refused_rename_is_explained', flush=True)
        finally:
            browser.close()


if __name__ == '__main__':
    main()
