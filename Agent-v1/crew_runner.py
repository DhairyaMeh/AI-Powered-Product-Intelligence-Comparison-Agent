# from crewai import Crew
# from agents.search_agent import search_agent
# from tasks.tasks_definition import get_search_task

# product_title = "Kellogg's Frosties Breakfast Cereal 500g x 2"
# task = get_search_task(search_agent, product_title)

# crew = Crew(
#     agents=[search_agent],
#     tasks=[task]
# )

# result = crew.kickoff()
# print("Search Result:\n", result)
# from scraper_agent_logic import scrape_amazon_product

# test_url = "https://amzn.eu/d/8dLDVZQ"
# scraped = scrape_amazon_product(test_url)
# print("🔍 Scraped Info:\n", scraped)

from crewai import Crew
from agents.search_agent import search_agent
from tasks.tasks_definition import get_search_task
from enhanced_scraper import AmazonProductScraper
import json

def run_complete_product_analysis():
    """
    Complete product analysis pipeline:
    1. Run CrewAI search task
    2. Run enhanced Amazon scraper
    3. Combine and format results
    """
    
    # Original product search with CrewAI
    print("🔍 Step 1: Running CrewAI Product Search...")
    print("="*60)
    
    product_title = "BONATO ORGANIC CHOCOLATE FILLED PILLOWS 300G"
    task = get_search_task(search_agent, product_title)

    crew = Crew(
        agents=[search_agent],
        tasks=[task]
    )

    search_result = crew.kickoff()
    print("CrewAI Search Result:\n", search_result)
    
    # Enhanced Amazon scraping
    print("\n" + "="*60)
    print("🔍 Step 2: Running Enhanced Amazon Scraper...")
    print("="*60)
    
    scraper = AmazonProductScraper()
    test_url = "https://amzn.eu/d/bO3F2Xu"
    
    scraped_data = scraper.scrape_amazon_product(test_url)
    
    # Format final results
    print("\n" + "="*60)
    print("📊 COMPLETE PRODUCT ANALYSIS RESULTS")
    print("="*60)
    
    # Combine results
    complete_results = {
        "search_results": str(search_result),
        "product_data": scraped_data,
        "analysis_summary": create_analysis_summary(scraped_data)
    }
    
    # Display formatted results
    print(f"\n🏷️  PRODUCT IDENTIFICATION:")
    print(f"   SKU Name: {scraped_data.get('SKUNAME', 'N/A')}")
    print(f"   Brand: {scraped_data.get('BRAND', 'N/A')}")
    print(f"   Manufacturer: {scraped_data.get('MANUFACTURER', 'N/A')}")
    print(f"   Sub-brand: {scraped_data.get('SUBBRAND', 'N/A')}")
    print(f"   Sub-series: {scraped_data.get('SUBSERIE', 'N/A')}")
    
    print(f"\n📦 PACKAGING & QUANTITY:")
    print(f"   Packaging: {scraped_data.get('PACKAGING', 'N/A')}")
    print(f"   Packed SKU Quantity: {scraped_data.get('PACKEDSKUQUANTITY', 'N/A')}")
    print(f"   Single SKU Size: {scraped_data.get('SINGLESKUSIZE', 'N/A')}")
    print(f"   Size Type: {scraped_data.get('SIZETYPE', 'N/A')}")
    print(f"   Packed Unit Quantity: {scraped_data.get('PACKEDUNITQUANTITY', 'N/A')}")
    
    print(f"\n🥗 DIETARY INFORMATION:")
    print(f"   Vegan: {scraped_data.get('VEGAN', 'N/A')}")
    print(f"   Gluten-Free: {scraped_data.get('GLUTEN', 'N/A')}")
    print(f"   Organic: {scraped_data.get('ORGANIC', 'N/A')}")
    
    print(f"\n🍓 FLAVOR & VARIETY:")
    print(f"   Flavor: {scraped_data.get('FLAVOUR', 'N/A')}")
    
    # Save to JSON file
    save_results_to_file(complete_results, "complete_product_analysis.json")
    
    return complete_results

def create_analysis_summary(scraped_data):
    """Create a summary of the scraped data"""
    summary = {
        "data_completeness": calculate_data_completeness(scraped_data),
        "key_attributes": [],
        "missing_data": []
    }
    
    # Identify key attributes found
    for key, value in scraped_data.items():
        if key != 'url' and value and value != 'N/A':
            summary["key_attributes"].append(f"{key}: {value}")
    
    # Identify missing data
    for key, value in scraped_data.items():
        if key != 'url' and (not value or value == 'N/A'):
            summary["missing_data"].append(key)
    
    return summary

def calculate_data_completeness(scraped_data):
    """Calculate what percentage of required fields were successfully extracted"""
    total_fields = len([k for k in scraped_data.keys() if k != 'url'])
    filled_fields = len([k for k, v in scraped_data.items() if k != 'url' and v and v != 'N/A'])
    
    completeness = (filled_fields / total_fields) * 100
    return f"{completeness:.1f}% ({filled_fields}/{total_fields} fields)"

def save_results_to_file(results, filename):
    """Save results to JSON file"""
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        print(f"\n💾 Results saved to: {filename}")
    except Exception as e:
        print(f"❌ Error saving results: {e}")

def run_batch_analysis(urls):
    """Run analysis on multiple URLs"""
    scraper = AmazonProductScraper()
    results = []
    
    for i, url in enumerate(urls, 1):
        print(f"\n{'='*60}")
        print(f"Processing URL {i}/{len(urls)}: {url}")
        print(f"{'='*60}")
        
        try:
            result = scraper.scrape_amazon_product(url)
            result['processing_order'] = i
            results.append(result)
            
            # Brief summary for each URL
            print(f"✅ Completed: {result.get('SKUNAME', 'Unknown Product')}")
            print(f"   Brand: {result.get('BRAND', 'N/A')}")
            print(f"   Size: {result.get('SINGLESKUSIZE', 'N/A')}")
            
        except Exception as e:
            print(f"❌ Error processing {url}: {e}")
            results.append({
                'url': url,
                'error': str(e),
                'processing_order': i
            })
    
    # Save batch results
    save_results_to_file(results, "batch_analysis_results.json")
    
    return results

if __name__ == "__main__":
    # Run complete analysis
    print("🚀 Starting Complete Product Analysis Pipeline...")
    results = run_complete_product_analysis()
    