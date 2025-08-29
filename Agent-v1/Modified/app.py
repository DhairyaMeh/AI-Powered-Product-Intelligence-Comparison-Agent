# crew_runner.py

import pandas as pd
import json
import time
from scraper_agent_logic import AmazonProductScraper
from playwright.sync_api import sync_playwright


def get_first_product_url(search_url, product_selector, base_url=None):
    """
    Opens the search URL and extracts the first product URL.
    """
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(ignore_https_errors=True)
        page = context.new_page()

        # Set a realistic User-Agent
        page.set_extra_http_headers({
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            )
        })

        print(f"🔎 Searching: {search_url}")

        try:
            page.goto(search_url, timeout=60000, wait_until="domcontentloaded")
            page.wait_for_selector(product_selector, timeout=20000)
        except Exception as e:
            print(f"❌ No products found or page error: {e}")
            browser.close()
            return None

        href = page.locator(product_selector).first.get_attribute("href")

        browser.close()

        if not href:
            return None
        if href.startswith("http"):
            return href
        if base_url:
            return base_url + href
        return href


def process_excel_and_scrape(excel_path):
    # Load Excel
    df = pd.read_excel(excel_path)
    scraper = AmazonProductScraper()
    results = []

    for idx, row in df.iterrows():
        sku = str(row["SKUNAME"])
        desc = str(row["DESCRIPTION"])

        query = f"{sku} {desc}".replace(" ", "+")

        # AnaNinja search URL
        ninja_search = f"https://ananinja.com/sa/en/product/search?q={query}"
        ninja_url = get_first_product_url(
            ninja_search,
            "a.product-item-link",
            base_url="https://ananinja.com"
        )
        time.sleep(1)

        # Noon search URL
        noon_search = f"https://www.noon.com/uae-en/search?q={query}"
        noon_url = get_first_product_url(
            noon_search,
            "a.productContainer",
            base_url="https://www.noon.com"
        )
        time.sleep(1)

        # Scrape product details
        ninja_data = scraper.scrape_amazon_product(ninja_url) if ninja_url else {"error": "No Ninja product found"}
        noon_data = scraper.scrape_amazon_product(noon_url) if noon_url else {"error": "No Noon product found"}

        results.append({
            "SKU": sku,
            "DESCRIPTION": desc,
            "NinjaURL": ninja_url,
            "NinjaData": ninja_data,
            "NoonURL": noon_url,
            "NoonData": noon_data
        })

        print(f"✅ Processed SKU: {sku}")

    # Save results to JSON
    with open("scraped_results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print("✅ All data saved to scraped_results.json")


if __name__ == "__main__":
    # Update this to your actual Excel filename
    process_excel_and_scrape("KSA_Cereal_02.07.2025.xlsx")
