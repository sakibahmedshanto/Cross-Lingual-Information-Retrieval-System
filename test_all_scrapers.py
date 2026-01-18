#!/usr/bin/env python3
"""
Quick test script to verify each scraper individually
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from app.services.scraper.all_scrapers import get_all_scrapers
from app.utils import setup_logger

logger = setup_logger("./logs/test_scrapers.log", "INFO")


def test_single_scraper(scraper):
    """Test a single scraper"""
    print(f"\n{'='*60}")
    print(f"Testing: {scraper.site_name} ({scraper.language})")
    print(f"URL: {scraper.base_url}")
    print('='*60)
    
    try:
        # Try to get 3 articles
        print("Attempting to scrape 3 articles...")
        docs = scraper.scrape_multiple(count=3)
        
        if docs:
            print(f"✓ SUCCESS! Scraped {len(docs)} articles\n")
            
            for i, doc in enumerate(docs, 1):
                print(f"Article {i}:")
                print(f"  Title: {doc.title[:80]}...")
                print(f"  URL: {doc.url}")
                print(f"  Body length: {len(doc.body)} chars")
                print(f"  Tokens: {doc.metadata.tokens_count if doc.metadata else 'N/A'}")
                print()
            
            return True
        else:
            print(f"✗ FAILED: No articles retrieved")
            return False
            
    except Exception as e:
        print(f"✗ ERROR: {e}")
        return False


def main():
    """Test all scrapers"""
    print("\n" + "="*60)
    print("SCRAPER VALIDATION TEST")
    print("="*60)
    
    all_scrapers = get_all_scrapers()
    
    results = {
        'en': {'passed': [], 'failed': []},
        'bn': {'passed': [], 'failed': []}
    }
    
    # Test English scrapers
    print("\n\n" + "="*60)
    print("ENGLISH SCRAPERS")
    print("="*60)
    
    for scraper in all_scrapers['en']:
        if test_single_scraper(scraper):
            results['en']['passed'].append(scraper.site_name)
        else:
            results['en']['failed'].append(scraper.site_name)
        print("\nWaiting 3 seconds before next test...")
        import time
        time.sleep(3)
    
    # Test Bangla scrapers
    print("\n\n" + "="*60)
    print("BANGLA SCRAPERS")
    print("="*60)
    
    for scraper in all_scrapers['bn']:
        if test_single_scraper(scraper):
            results['bn']['passed'].append(scraper.site_name)
        else:
            results['bn']['failed'].append(scraper.site_name)
        print("\nWaiting 3 seconds before next test...")
        import time
        time.sleep(3)
    
    # Summary
    print("\n\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    print("\nEnglish Scrapers:")
    print(f"  ✓ Passed: {len(results['en']['passed'])}/{len(all_scrapers['en'])}")
    for name in results['en']['passed']:
        print(f"    - {name}")
    if results['en']['failed']:
        print(f"  ✗ Failed: {len(results['en']['failed'])}")
        for name in results['en']['failed']:
            print(f"    - {name}")
    
    print("\nBangla Scrapers:")
    print(f"  ✓ Passed: {len(results['bn']['passed'])}/{len(all_scrapers['bn'])}")
    for name in results['bn']['passed']:
        print(f"    - {name}")
    if results['bn']['failed']:
        print(f"  ✗ Failed: {len(results['bn']['failed'])}")
        for name in results['bn']['failed']:
            print(f"    - {name}")
    
    total_passed = len(results['en']['passed']) + len(results['bn']['passed'])
    total_scrapers = len(all_scrapers['en']) + len(all_scrapers['bn'])
    
    print(f"\n{'='*60}")
    print(f"Total: {total_passed}/{total_scrapers} scrapers working")
    print(f"{'='*60}\n")
    
    if total_passed >= 5:  # At least 5 scrapers working
        print("✓ Sufficient scrapers working to meet dataset requirements")
    else:
        print("⚠️  May not have enough working scrapers")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(1)
