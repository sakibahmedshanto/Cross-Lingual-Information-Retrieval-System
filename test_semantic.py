
import time
from sentence_transformers import SentenceTransformer

print("Testing mSBERT loading...")
start = time.time()
try:
    model = SentenceTransformer('sentence-transformers/distiluse-base-multilingual-cased-v1')
    print(f"✓ mSBERT loaded in {time.time() - start:.2f}s")
    
    emb = model.encode("Hello world")
    print(f"✓ Encoding shape: {emb.shape}")
except Exception as e:
    print(f"❌ Error: {e}")
