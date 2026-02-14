
import time
from pathlib import Path
import pandas as pd
import numpy as np

# Whoosh imports
from whoosh import index
from whoosh.qparser import MultifieldParser
from whoosh.scoring import BM25F, TF_IDF
from whoosh.query import And, Term

print("✓ All libraries imported successfully")

# Paths
INDEX_DIR = Path('whoosh_index')

print(f"\n📁 Whoosh index directory: {INDEX_DIR}")
print(f"📊 Index exists: {INDEX_DIR.exists()}")

if INDEX_DIR.exists():
    try:
        ix = index.open_dir(str(INDEX_DIR))
        print(f"✓ Index opened: {ix.doc_count_all()} documents")
    except Exception as e:
        print(f"❌ Error opening index: {e}")
        exit(1)
else:
    print("❌ Index not found!")
    exit(1)

# Test queries
test_queries = {
    'baseline_en': [('Bangladesh cricket team', 'en', 'Baseline English query')],
    'synonyms_en': [('Bangladesh game team', 'en', 'Synonym: cricket → game')],
    'cross_script': [('Dhaka university', 'en', 'Cross-script: Dhaka')]
}

def search_bm25(query_text, target_lang='en', top_k=3):
    start_time = time.time()
    results = []
    with ix.searcher(weighting=BM25F()) as searcher:
        parser = MultifieldParser(['title', 'body'], schema=ix.schema)
        parsed_query = parser.parse(query_text)
        lang_filter = Term('language', target_lang)
        final_query = And([parsed_query, lang_filter])
        search_results = searcher.search(final_query, limit=top_k)
        for hit in search_results:
            results.append({
                'score': hit.score,
                'title': hit.get('title', 'N/A')[:50]
            })
    return results, time.time() - start_time

print("\nTesting BM25...")
for query, lang, desc in test_queries['baseline_en']:
    print(f"Query: {query}")
    results, t = search_bm25(query, lang)
    print(f"Time: {t*1000:.2f}ms")
    print(f"Results: {results}")

print("\n✓ BM25 Test Complete")
