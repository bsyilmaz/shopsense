# 4. Technical Architecture

ShopSense combines lexical search, semantic search, hybrid ranking and LLM-based explanations in a single product search system.

![ShopSense Technical Architecture](../architecture.png)

*Figure 1. ShopSense system architecture.*

### Data Preparation
The Amazon ESCI dataset is processed using Pandas. The prepared dataset contains 10,063 products and 500 queries, divided into 100 development and 400 test queries. Products, queries and relevance labels are stored in Parquet files.

### Lexical Retrieval
TF-IDF and BM25 provide keyword-based search. These methods serve as baselines for comparison with semantic retrieval.

### Dense Retrieval
Dense retrieval converts product texts and user queries into numerical embeddings. Three embedding models were evaluated on the development set. BAAI/bge-small-en-v1.5 was selected because it achieved the highest Recall@10 and MRR. It generates 384-dimensional embeddings. FAISS IndexFlatIP performs cosine similarity search using normalized FP32 vectors. Embeddings are cached in local NumPy files to reduce startup time.

### Hybrid Retrieval
Reciprocal Rank Fusion (RRF) combines BM25 and dense retrieval rankings. It takes the top 100 candidates from each retriever and uses an RRF constant of 30; both values were tuned on the development split. The reranker then rescores the top 50 fused candidates.

### Reranking
The cross-encoder/ms-marco-MiniLM-L-6-v2 model evaluates query-product pairs and reranks retrieved candidates. The architecture specifies local CPU execution with default FP32 precision.

### LLM Explanations
The GPT-4o-mini model is accessed through the OpenAI API to explain the top five products on request. Explanations include matching features, missing features and a short summary. The architecture includes caching and a fallback mechanism. API model precision is undisclosed.

### User Interface and Data Flow
The Streamlit interface receives the user query and selected retrieval method. The retrieval pipeline returns the top ten products. Users can compare search methods and request explanations. Local retrieval components run on the laptop CPU, while LLM requests are processed through the external API.

### Evaluation
The evaluation pipeline measures Recall@10, Recall@50, MRR, nDCG@10, median latency and p95 latency. The development set is used for model selection, while the separate test set is reserved for final evaluation.
