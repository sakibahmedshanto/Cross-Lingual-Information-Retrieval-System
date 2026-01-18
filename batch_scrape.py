#!/usr/bin/env python3
"""
Batch scraping script to collect 2,500+ documents per language
Tests each scraper and skips ones that fail
"""
import sys
import time
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from app.services.scraper.all_scrapers import get_all_scrapers
from app.services.storage import CSVStorage
from app.utils import setup_logger
from app.config import get_settings

# Setup
settings = get_settings()
logger = setup_logger(settings.log_file, "INFO")
storage = CSVStorage()


def test_scraper(scraper, test_count=3):
    """Test if a scraper works by trying to get a few articles"""
    try:
        logger.info(f"Testing {scraper.site_name}...")
        docs = scraper.scrape_multiple(count=test_count)
        
        if docs and len(docs) > 0:
            logger.info(f"✓ {scraper.site_name} works! Got {len(docs)} articles")
            return True
        else:
            logger.warning(f"✗ {scraper.site_name} returned no articles")
            return False
            
    except Exception as e:
        logger.error(f"✗ {scraper.site_name} failed: {e}")
        return False


def batch_scrape(language, scrapers, target_count=2500):
    """
    Scrape documents from multiple sites until target is reached
    
    Args:
        language: 'en' or 'bn'
        scrapers: List of scraper instances
        target_count: Target number of documents
    """
    logger.info(f"\n{'='*60}")
    logger.info(f"Starting batch scrape for {language.upper()} - Target: {target_count} documents")
    logger.info(f"{'='*60}\n")
    
    # Test all scrapers first
    logger.info("Phase 1: Testing all scrapers...")
    working_scrapers = []
    
    for scraper in scrapers:
        if test_scraper(scraper, test_count=2):
            working_scrapers.append(scraper)
            time.sleep(3)  # Delay between tests
    
    if not working_scrapers:
        logger.error(f"No working scrapers found for {language}!")
        return 0
    
    logger.info(f"\n✓ {len(working_scrapers)}/{len(scrapers)} scrapers working")
    logger.info(f"Working scrapers: {[s.site_name for s in working_scrapers]}\n")
    
    # Phase 2: Batch scraping
    logger.info(f"Phase 2: Batch scraping to collect {target_count} documents...")
    
    total_scraped = 0
    current_counts = storage.get_document_count(language)
    existing_count = current_counts.get(language, 0)
    
    logger.info(f"Existing documents: {existing_count}")
    logger.info(f"Need to scrape: {target_count - existing_count}\n")
    
    if existing_count >= target_count:
        logger.info(f"Target already reached! ({existing_count}/{target_count})")
        return existing_count
    
    # Calculate documents per site
    remaining = target_count - existing_count
    docs_per_scraper = (remaining // len(working_scrapers)) + 50  # Add buffer
    
    logger.info(f"Will scrape ~{docs_per_scraper} docs from each site\n")
    
    # Scrape from each working site
    for scraper in working_scrapers:
        try:
            logger.info(f"\nScraping from {scraper.site_name}...")
            logger.info(f"Target: {docs_per_scraper} documents")
            
            # Scrape in batches of 50
            batch_size = 50
            site_total = 0
            
            for batch_num in range(0, docs_per_scraper, batch_size):
                batch_count = min(batch_size, docs_per_scraper - site_total)
                
                logger.info(f"  Batch {batch_num//batch_size + 1}: Scraping {batch_count} articles...")
                
                docs = scraper.scrape_multiple(count=batch_count)
                
                if docs:
                    saved = storage.save_documents(docs)
                    site_total += saved
                    total_scraped += saved
                    logger.info(f"  ✓ Saved {saved} documents (Site total: {site_total})")
                else:
                    logger.warning(f"  ✗ No documents retrieved")
                    break
                
                # Check if we've reached target
                current_total = existing_count + total_scraped
                if current_total >= target_count:
                    logger.info(f"\n🎉 Target reached! ({current_total}/{target_count})")
                    return current_total
                
                # Delay between batches
                time.sleep(5)
            
            logger.info(f"✓ Completed {scraper.site_name}: {site_total} documents")
            
            # Delay between sites
            time.sleep(10)
            
        except KeyboardInterrupt:
            logger.warning("\nScraping interrupted by user")
            break
        except Exception as e:
            logger.error(f"Error scraping {scraper.site_name}: {e}")
            continue
    
    final_count = existing_count + total_scraped
    logger.info(f"\n{'='*60}")
    logger.info(f"Scraping completed!")
    logger.info(f"Total documents: {final_count}/{target_count}")
    logger.info(f"New documents scraped: {total_scraped}")
    logger.info(f"{'='*60}\n")
    
    return final_count


def main():
    """Main scraping workflow"""
    logger.info("="*60)
    logger.info("CLIR Dataset Collection - Module A")
    logger.info("Target: 2,500+ documents per language")
    logger.info("="*60 + "\n")
    
    # Get all scrapers
    all_scrapers = get_all_scrapers()
    
    # Show initial counts
    counts = storage.get_document_count()
    logger.info(f"Current dataset:")
    logger.info(f"  English: {counts.get('en', 0)} documents")
    logger.info(f"  Bangla: {counts.get('bn', 0)} documents\n")
    
    # Scrape English
    logger.info("\n" + "="*60)
    logger.info("ENGLISH SCRAPING")
    logger.info("="*60)
    en_count = batch_scrape('en', all_scrapers['en'], target_count=2500)
    
    logger.info("\nWaiting 30 seconds before starting Bangla scraping...\n")
    time.sleep(30)
    
    # Scrape Bangla
    logger.info("\n" + "="*60)
    logger.info("BANGLA SCRAPING")
    logger.info("="*60)
    bn_count = batch_scrape('bn', all_scrapers['bn'], target_count=2500)
    
    # Final summary
    logger.info("\n" + "="*60)
    logger.info("FINAL DATASET SUMMARY")
    logger.info("="*60)
    logger.info(f"English documents: {en_count}")
    logger.info(f"Bangla documents: {bn_count}")
    logger.info(f"Total documents: {en_count + bn_count}")
    logger.info("="*60)
    
    logger.info(f"\nData saved to:")
    logger.info(f"  - {storage.en_file}")
    logger.info(f"  - {storage.bn_file}")
    
    if en_count >= 2500 and bn_count >= 2500:
        logger.info("\n🎉 SUCCESS! Module A requirements met!")
    else:
        logger.warning(f"\n⚠️  Target not fully reached. Collected {en_count + bn_count} total documents.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.warning("\n\nScript interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"\n\nFatal error: {e}", exc_info=True)
        sys.exit(1)
