"""Browser smoke against a disposable local server started by the caller."""
import os
from uuid import uuid4
from playwright.sync_api import sync_playwright

base = "http://127.0.0.1:8084"
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH") or None)
    for width, height in [(390, 844), (768, 1024), (1440, 900)]:
        slug = "browser-" + uuid4().hex[:10]
        owner = browser.new_context(viewport={"width": width, "height": height}, base_url=base)
        page = owner.new_page()
        page.goto("/team/register")
        page.locator("#name").fill("Browser Organizer")
        page.locator("#workspace").fill(slug)
        page.locator("#email").fill(slug + "@example.org")
        page.locator("#password").fill(uuid4().hex)
        page.locator("button[type=submit]").click()
        page.wait_for_url("**/team")
        guest = browser.new_context(viewport={"width": width, "height": height}, base_url=base)
        booking = guest.new_page()
        booking.goto(f"/u/{slug}/book/intro")
        booking.locator(".slot-btn").first.click()
        booking.locator("#continue-btn").click()
        booking.locator("#guest-name").fill("Browser Guest")
        booking.locator("#guest-email").fill("browser-guest@example.org")
        booking.locator("#confirm-btn").click()
        booking.wait_for_url("**/confirmed/*")
        assert booking.get_by_text("Browser Guest", exact=False).count()
        assert booking.evaluate("document.documentElement.scrollWidth <= innerWidth")
        booking.get_by_role("link", name="Cancel meeting").click()
        booking.once("dialog", lambda dialog: dialog.accept())
        booking.locator('form button[type=submit]').click()
        assert booking.get_by_text("Booking cancelled", exact=False).first.is_visible()
        owner.close()
        guest.close()
        print(f"Verified signup, guest booking and cancellation at {width}x{height}")
    browser.close()
