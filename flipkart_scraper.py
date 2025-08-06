from playwright.sync_api import sync_playwright
import csv
import logging
import os

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

OUTPUT_CSV = "flipkart_unique_brands.csv"

# Subcategories under Electronics to be skipped
SKIP_ELECTRONICS_SUBCATS = {
    "mobiles", "mi", "realme", "samsung", "infinix", "oppo", "apple",
    "vivo", "honor", "asus", "poco x2", "realme narzo 10", "infinix hot 9",
    "iqoo 3", "iphone se", "motorola razr", "realme narzo 10a", "motorola g8 power lite"
}

def scrape_unique_flipkart_brands():
    all_data = []
    seen_brands = set()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=200)
        context = browser.new_context(storage_state="flipkart_cookies.json")
        page = context.new_page()

        logging.info("🌐 Navigating to Flipkart search page...")
        page.goto("https://www.flipkart.com/search?q=r", timeout=60000)
        page.wait_for_timeout(4000)

        logging.info("📌 Locating navbar items...")
        navbar_items = page.query_selector_all("div.bpjkJb > span.TSD49J")

        for item in navbar_items:
            try:
                category_name = item.inner_text().strip()
                logging.info(f"🔽 Hovering over: {category_name}")
                item.hover()
                page.wait_for_timeout(2000)

                try:
                    page.wait_for_selector("div.wZsanD", timeout=6000)
                    sub_blocks = page.query_selector_all("div.wZsanD")
                except:
                    logging.warning(f"⚠️ Subcategories not loading immediately for: {category_name}")
                    page.wait_for_timeout(3000)
                    sub_blocks = page.query_selector_all("div.wZsanD")

                if not sub_blocks:
                    logging.warning(f"⚠️ No subcategories found for: {category_name}")
                    continue

                for block in sub_blocks:
                    links = block.query_selector_all("a.jBYtJt")
                    for link in links:
                        subcategory_name = link.get_attribute("title") or link.inner_text().strip()
                        href = link.get_attribute("href")

                        if not subcategory_name or not href:
                            continue

                        if category_name.lower() == "electronics" and subcategory_name.strip().lower() in SKIP_ELECTRONICS_SUBCATS:
                            logging.info(f"⏭️ Skipping Electronics → {subcategory_name}")
                            continue

                        subcategory_url = "https://www.flipkart.com" + href
                        logging.info(f"➡️ Visiting subcategory: {subcategory_name}")
                        sub_page = context.new_page()
                        sub_page.goto(subcategory_url, timeout=60000)
                        sub_page.wait_for_timeout(5000)

                        try:
                            sections = sub_page.query_selector_all("section.\\-5qqlC")
                            for section in sections:
                                header = section.query_selector("div.fxf7w6")
                                if not header or header.inner_text().strip().lower() != "brand":
                                    continue

                                logging.info(f"✅ Found 'Brand' section for: {subcategory_name}")

                                more_button = section.query_selector("div.e\\+xvXX span")
                                if more_button:
                                    more_button.click()
                                    sub_page.wait_for_timeout(2500)

                                brand_blocks = section.query_selector_all("div.ewzVkT")
                                for brand in brand_blocks:
                                    brand_name = brand.get_attribute("title") or brand.inner_text().strip()
                                    if brand_name and brand_name not in seen_brands:
                                        seen_brands.add(brand_name)
                                        all_data.append([
                                            brand_name,
                                            category_name,
                                            subcategory_name
                                        ])
                                break  # Exit after processing Brand section

                        except Exception as e:
                            logging.error(f"⚠️ Error fetching brands for {subcategory_name}: {e}")

                        sub_page.close()

            except Exception as e:
                logging.error(f"❌ Error on category '{category_name}': {e}")
                continue

        browser.close()
    return all_data

def save_to_csv(data):
    with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Brand Name", "Main Category", "Subcategory"])
        writer.writerows(data)
    logging.info(f"✅ CSV saved at: {os.path.abspath(OUTPUT_CSV)}")

if __name__ == "__main__":
    results = scrape_unique_flipkart_brands()
    save_to_csv(results)
    logging.info("🏁 Done!")
