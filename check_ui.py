from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="msedge", headless=True)
    page = browser.new_page(reduced_motion="reduce", viewport={"width": 1350, "height": 880})
    page.set_default_timeout(12000)
    page.goto("http://127.0.0.1:8518")
    page.get_by_text("How can I help today?").wait_for()
    page.screenshot(path="results/home.png")
    page.get_by_text("How long does delivery to Korhogo take?").click()
    page.get_by_text("01-delivery.md").first.click()
    page.get_by_text("Orders to Abidjan", exact=False).first.wait_for()
    page.screenshot(path="results/chat.png")
    page.get_by_text("New chat", exact=True).click()
    page.get_by_text("How can I help today?").wait_for()
    page.set_viewport_size({"width":390,"height":844})
    page.get_by_text("FR", exact=True).click()
    page.get_by_text("Comment vous aider ?").wait_for()
    page.locator(".brand").scroll_into_view_if_needed()
    page.screenshot(path="results/mobile.png", full_page=True)
    field = page.locator("textarea")
    field.fill("Donne-moi le numéro du client")
    field.press("Enter")
    page.get_by_text("10-privacy.md").first.wait_for()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    print("Desktop, sources, reset, French, mobile, privacy passed")
    browser.close()



