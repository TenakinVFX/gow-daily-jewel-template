"""
Game of War daily jewel claim - GitHub Actions version.
For each character: login -> pick character -> Vault -> open Daily Jewel Gift -> CLAIM NOW!
"""

import os
import re
import sys
import datetime
from pathlib import Path
from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout

LOGIN_URL = "https://www.gameofwar-fireage.com/en-us/login?target=%2Fcatalog%2Fmain"
GIFTS_URL = "https://www.gameofwar-fireage.com/en-us/catalog/main"
USER = os.environ["GOW_USER"].strip()
PASS = os.environ["GOW_PASS"].strip()
CHARACTERS = [c.strip() for c in os.environ.get("GOW_CHARACTERS", "").split(",") if c.strip()]

GIFT_TEXT = re.compile(r"collect your free daily jewel", re.I)
CLAIM_TEXT = re.compile(r"claim now", re.I)

SHOT_DIR = Path("screenshots")
SHOT_DIR.mkdir(exist_ok=True)


def log(msg):
    now = datetime.datetime.now(datetime.timezone.utc)
    print(f"[{now:%Y-%m-%d %H:%M:%S} UTC] {msg}", flush=True)


def shot(page, name):
    page.screenshot(path=str(SHOT_DIR / f"{name}.png"), full_page=True)


def settle(page, ms=2_000):
    try:
        page.wait_for_load_state("networkidle", timeout=20_000)
    except PWTimeout:
        pass
    page.wait_for_timeout(ms)


def dismiss_cookies(page):
    btn = page.get_by_role("button", name="Reject All")
    try:
        if btn.count() and btn.first.is_visible():
            btn.first.click(timeout=3_000)
            page.wait_for_timeout(500)
    except Exception:
        pass


def login(page, character, tag):
    page.goto(LOGIN_URL, timeout=60_000)
    settle(page)
    dismiss_cookies(page)

    email = page.get_by_role("textbox", name="Email")
    pw = page.get_by_role("textbox", name="Password")
    email.click()
    email.press_sequentially(USER, delay=60)
    pw.click()
    pw.press_sequentially(PASS, delay=60)
    page.wait_for_timeout(800)

    try:
        page.locator("button:has-text('Login')").last.click(timeout=10_000)
    except Exception:
        pw.press("Enter")
    log(f"[{character or 'default'}] Login submitted.")

    try:
        page.get_by_text(re.compile(r"signed in as", re.I)).first.wait_for(timeout=30_000)
    except PWTimeout:
        if "/login" in page.url:
            shot(page, f"{tag}_1_login_failed")
            log("Never got to the character screen - login failed. Check GOW_USER / GOW_PASS.")
            return False

    settle(page, 1_500)

    if character:
        char = page.get_by_text(character, exact=True)
        if not char.count():
            shot(page, f"{tag}_1_no_character")
            log(f"[{character}] Character not found - check the spelling in GOW_CHARACTERS.")
            return False
        char.last.click(timeout=10_000)
        log(f"[{character}] Picked character.")

    try:
        page.wait_for_url(lambda u: "/login" not in u, timeout=20_000)
    except PWTimeout:
        pass
    settle(page)
    return True


def collect(page, character, tag):
    name = character or "default"
    if "/catalog/main" not in page.url:
        page.goto(GIFTS_URL, timeout=60_000)
    settle(page, 3_000)
    dismiss_cookies(page)

    gift = page.get_by_text(GIFT_TEXT).first
    try:
        gift.wait_for(state="visible", timeout=30_000)
    except PWTimeout:
        shot(page, f"{tag}_2_no_gift")
        log(f"[{name}] Daily Jewel Gift never showed up.")
        return False

    claim = page.get_by_text(CLAIM_TEXT).first
    for _ in range(3):
        if claim.is_visible():
            break
        gift.scroll_into_view_if_needed()
        gift.click(timeout=10_000)
        try:
            claim.wait_for(state="visible", timeout=5_000)
        except PWTimeout:
            pass

    shot(page, f"{tag}_3_dropdown_open")

    if claim.is_visible():
        claim.click(timeout=10_000)
        page.wait_for_timeout(4_000)
        log(f"[{name}] Clicked CLAIM NOW! - jewels collected.")
        return True

    log(f"[{name}] No CLAIM NOW button - already claimed today.")
    return True


def run_character(p, character, tag):
    browser = p.chromium.launch(headless=True)
    ctx = browser.new_context(
        viewport={"width": 1280, "height": 900},
        user_agent=("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"),
    )
    page = ctx.new_page()
    try:
        return login(page, character, tag) and collect(page, character, tag)
    except Exception as e:
        log(f"[{character or 'default'}] Crashed: {e}")
        return False
    finally:
        browser.close()


def main():
    targets = CHARACTERS or [""]
    results = {}
    with sync_playwright() as p:
        for i, character in enumerate(targets, 1):
            results[character or "default"] = run_character(p, character, f"c{i}")
    for c, ok in results.items():
        log(f"{c}: {'OK' if ok else 'FAILED'}")
    return 0 if all(results.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
