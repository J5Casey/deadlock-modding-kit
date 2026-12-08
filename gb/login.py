#!/usr/bin/env python3
"""Open a real browser window on GameBanana. Log in by hand (captcha etc.), then close the window.
The session is saved to tools/gb/profile/ (gitignored) so upload scripts can reuse it without your password."""
from pathlib import Path
from playwright.sync_api import sync_playwright

PROFILE = Path(__file__).parent / "profile"
with sync_playwright() as p:
    ctx = p.chromium.launch_persistent_context(str(PROFILE), headless=False, viewport=None)
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    page.goto("https://gamebanana.com/members/account/login")
    print("Log in, then close the browser window.")
    page.wait_for_event("close", timeout=0)
    ctx.close()
