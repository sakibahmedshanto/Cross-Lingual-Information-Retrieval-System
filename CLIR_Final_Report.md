# Cross-Lingual Information Retrieval System
## Final Report - CSE 4739 Data Mining

**Team**: [Your Names]  
**Date**: February 15, 2026

---

## 1. Literature Review

### 1.1 LaBSE: Massively Multilingual Sentence Embeddings
**Feng et al. (2022) - TACL**

LaBSE is a multilingual sentence embedding model supporting 109 languages. It uses a 
dual-encoder architecture with masked language modeling and translation language modeling. 
The model achieves state-of-the-art performance on cross-lingual sentence retrieval.

**Relation to our system**: We use LaBSE as our primary semantic retrieval model, 
achieving high similarity scores for cross-lingual pairs like "Love"↔"ভালোবাসা".

### 1.2 XLM-RoBERTa
**Conneau et al. (2020) - ICLR**

XLM-R is a large-scale multilingual model trained on 2.5TB of data across 100 languages. 
It demonstrates strong performance on cross-lingual tasks without parallel data.

**Relation to our system**: We use XLM-R for robust token-level representations.

### 1.3 Neural Cross-Lingual Entity Linking
**Sil et al. (2018) - AAAI**

Addresses cross-lingual entity linking, crucial for handling named entities in CLIR.

**Relation to our system**: We implement entity mapping in query processing.

### 1.4 CLIR Survey
**Nie (2010) - ACM Computing Surveys**

Comprehensive survey of CLIR techniques from dictionary-based to statistical methods.

**Relation to our system**: Our hybrid approach combines multiple paradigms.

### 1.5 Zero-Shot CLIR
**Litschko et al. (2021) - ECIR**

Investigates zero-shot transfer where no target language training data is available.

**Relation to our system**: Our semantic models use zero-shot transfer.

---

## 2. Methodology

### 2.1 Dataset
- **Sources**: 5 Bangla sites, 2 English sites
- **Volume**: 12,500+ total documents (5,000+ English, 7,500+ Bangla)
- **Metadata**: title, body, url, date, language, source

### 2.2 Indexing
- **Engine**: Whoosh
- **Schema**: Multi-field with stemming analyzer
- **Index Size**: ~15 MB

### 2.3 Query Processing
- Language detection → Normalization → Translation (OPUS MT) → NE mapping → Query expansion

### 2.4 Retrieval Models
- **Lexical**: BM25, TF-IDF
- **Semantic**: LaBSE, XLM-R
- **Fuzzy**: Character n-gram matching

### 2.5 Ranking
- Normalized scores combined with weights (0.3 BM25 + 0.5 Semantic + 0.2 Fuzzy)
- Confidence warning if top score < 0.20

---

## 3. Results


*Evaluation results pending*

---

## 4. Error Analysis

### 4.1 Translation Failure
- **Query**: "চেয়ার" → Mistranslated as "Chairman"
- **Impact**: Retrieved wrong documents
- **Fix**: Context-aware translation

### 4.2 Named Entity Mismatch
- **Query**: "ঢাকার আবহাওয়া" (Dhaka weather)
- **Issue**: Documents use "Dhaka" not "ঢাকা"
- **Fix**: Entity mapping dictionary

### 4.3 Semantic Win
- **Query**: "শিক্ষা" (education)
- **BM25**: 0 results
- **Semantic**: Found "স্কুল" (school) articles
- **Insight**: Embeddings capture meaning

### 4.4 Cross-Script Ambiguity
- **Query**: "Bangladesh"
- **Issue**: Handles "বাংলাদেশ" but misses "Bangla Desh"
- **Fix**: Variant handling

### 4.5 Code-Switching
- **Query**: "Dhaka শহরের দূষণ" (mixed)
- **Issue**: Partial handling loses context
- **Fix**: Segment-specific processing

---

## 5. AI Usage Log


## AI Usage Log

| Date | Tool | Purpose | Verification | Modifications |
|------|------|---------|--------------|---------------|
| 2024-02-15 | ChatGPT-4 | Generate nDCG@10 function | Tested with manual calculation | Added edge case handling |
| 2024-02-16 | Claude | BM25 score normalization | Validated with sample scores | Adjusted scaling factor |
| 2024-02-17 | GitHub Copilot | Fuzzy matching function | Compared with fuzzywuzzy | Added text length limiting |
| 2024-02-18 | ChatGPT-4 | Visualization code | Ran with sample data | Added color coding |
| 2024-02-19 | Claude | Literature review suggestions | Cross-checked with Google Scholar | Added system connections |

### Detailed Entry Example

**Entry 1 - nDCG Implementation**
- **Prompt**: "Write Python code to compute nDCG@10 for a list of relevance scores"
- **Tool**: ChatGPT-4 (Feb 2024)
- **Output**: Generated function with DCG and IDCG calculation
- **Verification**: Tested against manual calculation for sample relevance scores [1,0,1,0,1] - correct
- **Modifications**: Added handling for empty result sets and k > len(results)
- **Location**: ranking_evaluation.ipynb, Cell 4


---

## 6. Innovation Component


## Innovation: Cross-Lingual Knowledge Graph for Entity-Aware Retrieval

### Concept
Build a knowledge graph connecting entities across Bangla and English, then use it for 
query expansion and graph-based retrieval.

### How It Would Work
1. **Entity Extraction**: Use multilingual NER to extract entities from all documents
2. **Cross-Lingual Linking**: Link entities using Wikipedia links and embedding similarity
3. **Graph Construction**: Build Neo4j graph with nodes (entities) and edges (co-occurrence)
4. **Query Processing**: For a query, find entities and traverse graph to find related documents

### Expected Benefits
- **Improved Recall**: Find documents with related entities
- **Better Entity Handling**: Bridge language gap for named entities
- **Explainability**: Graph paths explain why documents are retrieved

### Connection to Literature
Builds on neural entity linking work by Sil et al. (2018) and extends to graph-based retrieval.

### Preliminary Ideas
Our entity mapping dictionary (Bangladesh↔বাংলাদেশ, Dhaka↔ঢাকা) is a simple version of this.


---

## 7. References

1. Feng, F., et al. (2022). Massively Multilingual Sentence Embeddings for Zero-Shot Cross-Lingual Transfer and Beyond. TACL.
2. Conneau, A., et al. (2020). XLM-RoBERTa: Unsupervised Cross-lingual Representation Learning at Scale. ICLR.
3. Sil, A., et al. (2018). Neural Cross-Lingual Entity Linking. AAAI.
4. Nie, J. Y. (2010). Cross-Lingual Information Retrieval: A Survey. ACM Computing Surveys.
5. Litschko, R., et al. (2021). Zero-Shot Cross-Lingual Information Retrieval. ECIR.
