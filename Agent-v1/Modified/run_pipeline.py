import pandas as pd
import json
from crewai import Crew
from search_agent import search_agent
from tasks import get_search_task
from scraper_agent_logic import AmazonProductScraper


def process_excel_with_crewai(excel_path):
    df = pd.read_excel(excel_path)
    scraper = AmazonProductScraper()
    all_results = []

    for idx, row in df.iterrows():
        sku = str(row["SKUNAME"])
        desc = str(row["DESCRIPTION"])

        # Create CrewAI task
        task = get_search_task(search_agent, sku, desc)
        crew = Crew(agents=[search_agent], tasks=[task])

        # Run search
        print(f"\n🔎 Searching for SKU: {sku}")
        search_output = crew.kickoff()
        print(f"🔗 Search Output:\n{search_output}")

        # Extract product URLs from search result
        urls = []
        for line in str(search_output).splitlines():
            if "http" in line:
                urls.append(line.strip())

        scraped_data = []
        for url in urls:
            print(f"🌐 Scraping URL: {url}")
            data = scraper.scrape_amazon_product(url)
            data["source_url"] = url
            scraped_data.append(data)

        all_results.append({
            "SKU": sku,
            "DESCRIPTION": desc,
            "SearchOutput": str(search_output),
            "ScrapedData": scraped_data
        })

        print(f"✅ Completed SKU: {sku}")

    # Save to JSON
    with open("crewai_scraped_results.json", "w", encoding="utf-8") as f:
        json.dump(all_results, f, indent=2, ensure_ascii=False)

    print("\n✅ All data saved to crewai_scraped_results.json")


if __name__ == "__main__":
    process_excel_with_crewai("KSA_Cereal_02.07.2025.xlsx")
