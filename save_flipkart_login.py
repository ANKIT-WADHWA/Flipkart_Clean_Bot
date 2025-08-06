# save_flipkart_login.py
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    context = p.chromium.launch_persistent_context(
        user_data_dir="flipkart_session",
        headless=False
    )
    page = context.new_page()
    page.goto("https://www.flipkart.com")
    print("🔐 Please log in manually. Close the browser when done.")
    input("⏳ Press Enter here after you've logged in and closed the browser tab...")
    context.storage_state(path="flipkart_cookies.json")
    print("✅ Cookies saved to flipkart_cookies.json")
