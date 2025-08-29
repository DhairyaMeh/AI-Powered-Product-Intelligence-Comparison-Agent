# from playwright.sync_api import sync_playwright, TimeoutError
# from deep_translator import GoogleTranslator
# import time
# import re

# def scrape_amazon_product(url):
#     result = {
#         "url": url,
#         "title": "N/A",
#         "brand": "N/A",
#         "size": None,
#         "packaging": None,
#         "description": "N/A"
#     }

#     # Initialize translator
#     translator = GoogleTranslator(source='auto', target='en')

#     with sync_playwright() as p:
#         browser = p.chromium.launch(headless=False)
#         page = browser.new_page()
        
#         # Set user agent to avoid detection
#         page.set_extra_http_headers({
#             'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
#         })
        
#         try:
#             print(f"🔗 Visiting: {url}")
#             page.goto(url, timeout=60000)
#             page.wait_for_selector('#productTitle', timeout=15000)
            
#             # Wait for page to fully load
#             time.sleep(2)
            
#         except TimeoutError:
#             print("❌ Timeout while loading the product page.")
#             browser.close()
#             return result

#         # 🏷️ Title - Extract and translate more carefully
#         try:
#             title_element = page.locator('#productTitle').first
#             title_raw = title_element.text_content().strip()
            
#             # Only translate if text contains non-Latin characters
#             if any(ord(char) > 127 for char in title_raw):
#                 result['title'] = translator.translate(title_raw)
#             else:
#                 result['title'] = title_raw
                
#             print(f"📝 Title: {result['title']}")
#         except Exception as e:
#             print(f"❌ Failed to get title: {e}")

#         # 🏷️ Brand - Multiple extraction methods
#         brand_found = False
#         brand_selectors = [
#             # Method 1: Brand in product details table
#             "tr:has-text('Brand') td:last-child",
#             "th:has-text('Brand') + td",
#             "span:has-text('Brand') + span",
            
#             # Method 2: Brand in feature bullets
#             "#feature-bullets span:has-text('Brand')",
            
#             # Method 3: Brand link near title
#             "#bylineInfo a",
#             ".a-link-normal[href*='brand']",
            
#             # Method 4: Brand in breadcrumb
#             "#wayfinding-breadcrumbs_feature_div a",
#         ]
        
#         for selector in brand_selectors:
#             try:
#                 brand_element = page.locator(selector)
#                 if brand_element.count() > 0:
#                     brand_text = brand_element.first.text_content().strip()
                    
#                     # Clean up brand text
#                     brand_text = re.sub(r'^(Brand|Visit the|by)\s*:?\s*', '', brand_text, flags=re.IGNORECASE)
#                     brand_text = re.sub(r'\s+(Store|Shop)$', '', brand_text, flags=re.IGNORECASE)
                    
#                     if brand_text and len(brand_text) > 1 and brand_text.lower() not in ['brand', 'visit', 'by']:
#                         # Only translate if contains non-Latin characters
#                         if any(ord(char) > 127 for char in brand_text):
#                             result['brand'] = translator.translate(brand_text)
#                         else:
#                             result['brand'] = brand_text
#                         brand_found = True
#                         print(f"🏷️ Brand found: {result['brand']}")
#                         break
#             except Exception as e:
#                 continue
        
#         # Fallback: Extract brand from title if not found
#         if not brand_found:
#             try:
#                 # Look for known brand patterns in title
#                 title_words = result['title'].split()
#                 potential_brand = title_words[0]
                
#                 # Check if first word looks like a brand (capitalized, not common words)
#                 common_words = ['organic', 'natural', 'premium', 'fresh', 'new', 'best', 'top', 'super']
#                 if potential_brand.lower() not in common_words:
#                     result['brand'] = potential_brand
#                     print(f"🏷️ Brand extracted from title: {result['brand']}")
#             except Exception as e:
#                 print(f"⚠️ Could not extract brand from title: {e}")

#         # 📏 Size extraction from title and details
#         try:
#             size_patterns = [
#                 r'(\d+(?:\.\d+)?)\s*(g|kg|ml|l|oz|lb|grams?|kilograms?|liters?|milliliters?|ounces?|pounds?)\b',
#                 r'(\d+(?:\.\d+)?)\s*x\s*(\d+(?:\.\d+)?)\s*(g|kg|ml|l|oz|lb)',
#                 r'(\d+)\s*pack',
#                 r'(\d+)\s*count'
#             ]
            
#             text_to_search = result['title']
#             for pattern in size_patterns:
#                 matches = re.findall(pattern, text_to_search, re.IGNORECASE)
#                 if matches:
#                     if len(matches[0]) == 2:  # Single size
#                         result['size'] = f"{matches[0][0]}{matches[0][1]}"
#                     elif len(matches[0]) == 3:  # Multiple items
#                         result['size'] = f"{matches[0][0]}x{matches[0][1]}{matches[0][2]}"
#                     else:
#                         result['size'] = matches[0][0]
#                     break
            
#             print(f"📏 Size: {result['size']}")
#         except Exception as e:
#             print(f"⚠️ Could not extract size: {e}")

#         # 📦 Packaging extraction
#         try:
#             packaging_keywords = ['bottle', 'can', 'box', 'bag', 'packet', 'jar', 'tube', 'pouch', 'container', 'pack']
#             text_to_search = result['title'].lower()
            
#             for keyword in packaging_keywords:
#                 if keyword in text_to_search:
#                     result['packaging'] = keyword.capitalize()
#                     break
            
#             print(f"📦 Packaging: {result['packaging']}")
#         except Exception as e:
#             print(f"⚠️ Could not extract packaging: {e}")

#         # 📋 Description - Enhanced extraction
#         try:
#             description_selectors = [
#                 '#feature-bullets ul',
#                 '#feature-bullets .a-list-item',
#                 '#productDescription',
#                 '#aplus_feature_div',
#                 '.a-section.a-spacing-medium'
#             ]
            
#             description_text = ""
#             for selector in description_selectors:
#                 try:
#                     desc_element = page.locator(selector)
#                     if desc_element.count() > 0:
#                         desc_raw = desc_element.first.text_content().strip()
#                         if desc_raw and len(desc_raw) > 50:  # Only use substantial descriptions
#                             # Clean up description
#                             desc_raw = re.sub(r'\s+', ' ', desc_raw)  # Remove extra whitespace
#                             desc_raw = re.sub(r'^(About this item|Product Description|Features?:?)\s*', '', desc_raw, flags=re.IGNORECASE)
                            
#                             # Only translate if contains non-Latin characters
#                             if any(ord(char) > 127 for char in desc_raw):
#                                 description_text = translator.translate(desc_raw[:500])  # Limit length for translation
#                             else:
#                                 description_text = desc_raw[:500]
#                             break
#                 except Exception:
#                     continue
            
#             if description_text:
#                 result['description'] = description_text
#                 print(f"📋 Description: {result['description'][:100]}...")
#         except Exception as e:
#             print(f"❌ Failed to get description: {e}")

#         browser.close()

#     return result

# # Additional utility function for better text cleaning
# def clean_text(text):
#     """Clean and normalize text"""
#     if not text:
#         return text
    
#     # Remove extra whitespace
#     text = re.sub(r'\s+', ' ', text).strip()
    
#     # Remove common prefixes/suffixes
#     text = re.sub(r'^(Visit the|by|Brand:?)\s*', '', text, flags=re.IGNORECASE)
#     text = re.sub(r'\s+(Store|Shop)$', '', text, flags=re.IGNORECASE)
    
#     return text

# # Test function
# def test_scraper():
#     """Test the scraper with multiple URLs"""
#     test_urls = [
#         "https://amzn.eu/d/fdylBqv",
#         # Add more test URLs here
#     ]
    
#     for url in test_urls:
#         print(f"\n{'='*50}")
#         print(f"Testing: {url}")
#         print(f"{'='*50}")
        
#         result = scrape_amazon_product(url)
#         for key, value in result.items():
#             print(f"{key.upper()}: {value}")

# if __name__ == "__main__":
#     test_scraper()

from playwright.sync_api import sync_playwright, TimeoutError
from deep_translator import GoogleTranslator
import time
import re
from typing import Dict, Any, Optional

class AmazonProductScraper:
    def __init__(self):
        self.translator = GoogleTranslator(source='auto', target='en')
        
    def scrape_amazon_product(self, url: str) -> Dict[str, Any]:
        """
        Enhanced scraper to extract all required product information
        """
        result = {
            "url": url,
            "MANUFACTURER": "N/A",
            "BRAND": "N/A", 
            "SUBBRAND": "N/A",
            "SUBSERIE": "N/A",
            "PACKEDSKUQUANTITY": "N/A",
            "SINGLESKUSIZE": "N/A",
            "SIZETYPE": "N/A",
            "PACKEDUNITQUANTITY": "N/A",
            "PACKAGING": "N/A",
            "SKUNAME": "N/A",
            "VEGAN": "N/A",
            "GLUTEN": "N/A",
            "ORGANIC": "N/A",
            "FLAVOUR": "N/A"
        }

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False)
            page = browser.new_page()
            
            # Set realistic headers to avoid detection
            page.set_extra_http_headers({
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5',
                'Accept-Encoding': 'gzip, deflate',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1'
            })
            
            try:
                print(f"🔗 Visiting: {url}")
                page.goto(url, timeout=60000)
                page.wait_for_selector('#productTitle', timeout=15000)
                time.sleep(3)  # Allow page to fully load
                
            except TimeoutError:
                print("❌ Timeout while loading the product page.")
                browser.close()
                return result

            # Extract all product information
            result.update(self._extract_title_and_brand(page))
            result.update(self._extract_size_and_quantity(page))
            result.update(self._extract_packaging_info(page))
            result.update(self._extract_dietary_info(page))
            result.update(self._extract_flavor_info(page))
            result.update(self._extract_additional_details(page))
            
            browser.close()
            
        return result
    
    def _extract_title_and_brand(self, page) -> Dict[str, str]:
        """Extract title, brand, manufacturer, and related info"""
        result = {}
        
        # Extract title
        try:
            title_element = page.locator('#productTitle').first
            title_raw = title_element.text_content().strip()
            result['SKUNAME'] = self._translate_if_needed(title_raw)
            print(f"📝 Title/SKU Name: {result['SKUNAME']}")
        except Exception as e:
            print(f"❌ Failed to get title: {e}")
            result['SKUNAME'] = "N/A"
        
        # Extract brand and manufacturer
        brand_found = False
        brand_selectors = [
            # Product details table
            "tr:has-text('Brand') td:last-child",
            "th:has-text('Brand') + td",
            "tr:has-text('Manufacturer') td:last-child",
            "th:has-text('Manufacturer') + td",
            
            # Brand link near title
            "#bylineInfo a",
            ".a-link-normal[href*='brand']",
            
            # Feature bullets
            "#feature-bullets li:has-text('Brand')",
            "#feature-bullets li:has-text('Manufacturer')",
            
            # Breadcrumb
            "#wayfinding-breadcrumbs_feature_div a",
        ]
        
        for selector in brand_selectors:
            try:
                brand_element = page.locator(selector)
                if brand_element.count() > 0:
                    brand_text = brand_element.first.text_content().strip()
                    cleaned_brand = self._clean_brand_text(brand_text)
                    
                    if cleaned_brand and len(cleaned_brand) > 1:
                        result['BRAND'] = self._translate_if_needed(cleaned_brand)
                        result['MANUFACTURER'] = result['BRAND']  # Often same as brand
                        brand_found = True
                        print(f"🏷️ Brand/Manufacturer: {result['BRAND']}")
                        break
            except Exception:
                continue
        
        # Fallback: Extract brand from title
        if not brand_found:
            try:
                title_words = result.get('SKUNAME', '').split()
                if title_words:
                    potential_brand = title_words[0]
                    if not self._is_common_word(potential_brand):
                        result['BRAND'] = potential_brand
                        result['MANUFACTURER'] = potential_brand
                        print(f"🏷️ Brand extracted from title: {result['BRAND']}")
            except Exception as e:
                print(f"⚠️ Could not extract brand from title: {e}")
        
        # Extract sub-brand and sub-series from title
        if result.get('SKUNAME'):
            result.update(self._extract_subbrand_subseries(result['SKUNAME']))
        
        return result
    
    def _extract_size_and_quantity(self, page) -> Dict[str, str]:
        """Extract size, quantity, and related measurements"""
        result = {}
        
        # Get text from title and product details
        text_sources = []
        
        try:
            title = page.locator('#productTitle').first.text_content().strip()
            text_sources.append(title)
        except:
            pass
        
        try:
            # Check product details table
            details_table = page.locator('#productDetails_techSpec_section_1, #productDetails_detailBullets_sections1')
            if details_table.count() > 0:
                text_sources.append(details_table.first.text_content())
        except:
            pass
        
        # Combine all text for analysis
        full_text = " ".join(text_sources)
        
        # Size patterns
        size_patterns = [
            r'(\d+(?:\.\d+)?)\s*(g|kg|ml|l|oz|lb|grams?|kilograms?|liters?|milliliters?|ounces?|pounds?)\b',
            r'(\d+(?:\.\d+)?)\s*x\s*(\d+(?:\.\d+)?)\s*(g|kg|ml|l|oz|lb)',
            r'(\d+)\s*pack',
            r'(\d+)\s*count',
            r'(\d+)\s*piece',
            r'(\d+)\s*units?'
        ]
        
        for pattern in size_patterns:
            matches = re.findall(pattern, full_text, re.IGNORECASE)
            if matches:
                match = matches[0]
                if len(match) == 2:  # Single size
                    result['SINGLESKUSIZE'] = f"{match[0]}{match[1]}"
                    result['SIZETYPE'] = match[1].lower()
                elif len(match) == 3:  # Pack size
                    result['PACKEDSKUQUANTITY'] = match[0]
                    result['SINGLESKUSIZE'] = f"{match[1]}{match[2]}"
                    result['SIZETYPE'] = match[2].lower()
                    result['PACKEDUNITQUANTITY'] = match[0]
                break
        
        # Additional quantity extraction
        quantity_patterns = [
            r'(\d+)\s*x\s*(\d+(?:\.\d+)?)',
            r'pack\s*of\s*(\d+)',
            r'(\d+)\s*pack',
            r'multipack\s*(\d+)'
        ]
        
        for pattern in quantity_patterns:
            matches = re.findall(pattern, full_text, re.IGNORECASE)
            if matches:
                if not result.get('PACKEDSKUQUANTITY'):
                    result['PACKEDSKUQUANTITY'] = matches[0] if isinstance(matches[0], str) else matches[0][0]
                if not result.get('PACKEDUNITQUANTITY'):
                    result['PACKEDUNITQUANTITY'] = matches[0] if isinstance(matches[0], str) else matches[0][0]
                break
        
        print(f"📏 Size Info: {result}")
        return result
    
    def _extract_packaging_info(self, page) -> Dict[str, str]:
        """Extract packaging information"""
        result = {}
        
        # Get text from multiple sources
        text_sources = []
        
        try:
            title = page.locator('#productTitle').first.text_content().strip()
            text_sources.append(title)
        except:
            pass
        
        try:
            features = page.locator('#feature-bullets').first.text_content()
            text_sources.append(features)
        except:
            pass
        
        full_text = " ".join(text_sources).lower()
        
        # Packaging keywords
        packaging_keywords = [
            'bottle', 'bottles', 'can', 'cans', 'box', 'boxes', 'bag', 'bags',
            'packet', 'packets', 'jar', 'jars', 'tube', 'tubes', 'pouch', 'pouches',
            'container', 'containers', 'pack', 'packs', 'carton', 'cartons',
            'tin', 'tins', 'sachet', 'sachets', 'wrapper', 'wrappers'
        ]
        
        for keyword in packaging_keywords:
            if keyword in full_text:
                result['PACKAGING'] = keyword.capitalize()
                break
        
        print(f"📦 Packaging: {result.get('PACKAGING', 'N/A')}")
        return result
    
    def _extract_dietary_info(self, page) -> Dict[str, str]:
        """Extract dietary information (vegan, gluten-free, organic)"""
        result = {}
        
        # Get text from multiple sources
        text_sources = []
        
        try:
            title = page.locator('#productTitle').first.text_content().strip()
            text_sources.append(title)
        except:
            pass
        
        try:
            features = page.locator('#feature-bullets').first.text_content()
            text_sources.append(features)
        except:
            pass
        
        try:
            description = page.locator('#productDescription').first.text_content()
            text_sources.append(description)
        except:
            pass
        
        full_text = " ".join(text_sources).lower()
        
        # Dietary keywords
        dietary_keywords = {
            'VEGAN': ['vegan', 'plant-based', 'plant based'],
            'GLUTEN': ['gluten-free', 'gluten free', 'no gluten'],
            'ORGANIC': ['organic', 'bio', 'naturally grown']
        }
        
        for key, keywords in dietary_keywords.items():
            result[key] = "No"
            for keyword in keywords:
                if keyword in full_text:
                    result[key] = "Yes"
                    break
        
        print(f"🥗 Dietary Info: Vegan={result.get('VEGAN')}, Gluten-Free={result.get('GLUTEN')}, Organic={result.get('ORGANIC')}")
        return result
    
    def _extract_flavor_info(self, page) -> Dict[str, str]:
        """Extract flavor information"""
        result = {}
        
        # Get text from multiple sources
        text_sources = []
        
        try:
            title = page.locator('#productTitle').first.text_content().strip()
            text_sources.append(title)
        except:
            pass
        
        try:
            features = page.locator('#feature-bullets').first.text_content()
            text_sources.append(features)
        except:
            pass
        
        full_text = " ".join(text_sources)
        
        # Flavor patterns
        flavor_patterns = [
            r'flavou?r[:\s]*([a-zA-Z\s]+)',
            r'taste[:\s]*([a-zA-Z\s]+)',
            r'([a-zA-Z]+)\s*flavou?red?',
            r'([a-zA-Z]+)\s*taste'
        ]
        
        for pattern in flavor_patterns:
            matches = re.findall(pattern, full_text, re.IGNORECASE)
            if matches:
                flavor = matches[0].strip()
                if len(flavor) > 1 and not self._is_common_word(flavor):
                    result['FLAVOUR'] = flavor.title()
                    break
        
        # Also check for common flavors in title
        common_flavors = [
            'chocolate', 'vanilla', 'strawberry', 'banana', 'apple', 'orange',
            'lemon', 'cherry', 'grape', 'berry', 'mint', 'honey', 'caramel',
            'coconut', 'mango', 'peach', 'tropical', 'citrus', 'original',
            'natural', 'classic', 'traditional'
        ]
        
        if not result.get('FLAVOUR'):
            for flavor in common_flavors:
                if flavor in full_text.lower():
                    result['FLAVOUR'] = flavor.title()
                    break
        
        print(f"🍓 Flavor: {result.get('FLAVOUR', 'N/A')}")
        return result
    
    def _extract_additional_details(self, page) -> Dict[str, str]:
        """Extract any additional product details"""
        result = {}
        
        # Try to get more specific information from product details table
        try:
            details_rows = page.locator('#productDetails_techSpec_section_1 tr, #productDetails_detailBullets_sections1 tr')
            
            for i in range(details_rows.count()):
                row = details_rows.nth(i)
                try:
                    cells = row.locator('td, th')
                    if cells.count() >= 2:
                        key = cells.first.text_content().strip().lower()
                        value = cells.last.text_content().strip()
                        
                        # Map specific keys to our fields
                        if 'manufacturer' in key and not result.get('MANUFACTURER'):
                            result['MANUFACTURER'] = value
                        elif 'brand' in key and not result.get('BRAND'):
                            result['BRAND'] = value
                        elif 'weight' in key or 'size' in key:
                            if not result.get('SINGLESKUSIZE'):
                                result['SINGLESKUSIZE'] = value
                except:
                    continue
        except:
            pass
        
        return result
    
    def _extract_subbrand_subseries(self, title: str) -> Dict[str, str]:
        """Extract sub-brand and sub-series from title"""
        result = {}
        
        # Common sub-brand patterns
        subbrand_patterns = [
            r'([A-Z][a-z]+)\s+([A-Z][a-z]+)',  # Two capitalized words
            r'([A-Z][a-z]+)\s+(Pro|Plus|Max|Ultra|Premium|Select|Special)',
            r'([A-Z][a-z]+)\s+(Original|Classic|Traditional|Natural)'
        ]
        
        for pattern in subbrand_patterns:
            matches = re.findall(pattern, title)
            if matches:
                if len(matches[0]) == 2:
                    result['SUBBRAND'] = matches[0][1]
                    result['SUBSERIE'] = matches[0][0]
                break
        
        return result
    
    def _translate_if_needed(self, text: str) -> str:
        """Translate text if it contains non-Latin characters"""
        if not text:
            return text
        
        try:
            if any(ord(char) > 127 for char in text):
                return self.translator.translate(text)
            return text
        except:
            return text
    
    def _clean_brand_text(self, text: str) -> str:
        """Clean brand text from common prefixes/suffixes"""
        if not text:
            return text
        
        # Remove common prefixes
        text = re.sub(r'^(Brand|Visit the|by|Manufacturer):?\s*', '', text, flags=re.IGNORECASE)
        # Remove common suffixes
        text = re.sub(r'\s+(Store|Shop|Official)$', '', text, flags=re.IGNORECASE)
        
        return text.strip()
    
    def _is_common_word(self, word: str) -> bool:
        """Check if word is a common word that shouldn't be a brand"""
        common_words = [
            'organic', 'natural', 'premium', 'fresh', 'new', 'best', 'top',
            'super', 'great', 'delicious', 'tasty', 'healthy', 'pure',
            'original', 'classic', 'traditional', 'special', 'select'
        ]
        return word.lower() in common_words

# Enhanced crew runner
def run_enhanced_scraper():
    """Run the enhanced scraper with the URL from crew_runner.py"""
    scraper = AmazonProductScraper()
    
    # URL from your crew_runner.py
    test_url = "https://amzn.eu/d/8dLDVZQ"
    
    print("🚀 Starting enhanced Amazon product scraping...")
    print(f"🔗 Target URL: {test_url}")
    print("="*60)
    
    result = scraper.scrape_amazon_product(test_url)
    
    print("\n" + "="*60)
    print("📊 FINAL RESULTS:")
    print("="*60)
    
    for key, value in result.items():
        if key != 'url':
            print(f"{key:20}: {value}")
    
    return result

if __name__ == "__main__":
    run_enhanced_scraper()