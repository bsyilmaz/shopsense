# Dense Retriever Evaluation - Task 03

## Dataset
- Amazon ESCI
- Products: 10063
- Development queries: 100
- Device: CPU
- Embedding dimension: 384
- FAISS index: IndexFlatIP
- Embedding precision: FP32

## Evaluation commands

```powershell
$env:SHOPSENSE_DENSE_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
python -m src.eval.run_eval --split dev

$env:SHOPSENSE_DENSE_MODEL = "BAAI/bge-small-en-v1.5"
python -m src.eval.run_eval --split dev

$env:SHOPSENSE_DENSE_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
python -m src.eval.run_eval --split dev
```

## Results

| Model | Recall@10 | Recall@50 | MRR | nDCG@10 | Median latency (ms) | P95 latency (ms) |
|---|---:|---:|---:|---:|---:|---:|
| MiniLM | 0.5121 | 0.8204 | 0.6511 | 0.5977 | 5.7463 | 6.2595 |
| BGE-small | 0.5400 | 0.8627 | 0.7601 | 0.6529 | 8.7341 | 10.2241 |
| Multilingual MiniLM | 0.3579 | 0.6733 | 0.5544 | 0.4702 | 9.4649 | 10.5190 |

## Selected model

BAAI/bge-small-en-v1.5

BGE-small achieved the highest Recall@10, Recall@50, MRR and nDCG@10 on the development split.

## Cache verification

[Dense] Cache hit: emb_BAAI_bge-small-en-v1.5_43dc247769fbca08.npy
[Dense] Dimension: 384
[Dense] Products: 10063
[Dense] Indexing time: 1.354 s
[Dense] Index size: 14.741 MB

Toy application restart also confirmed a cache hit.

## Unit tests

Command:
python -m pytest -q -rs

Output:
36 passed, 10 skipped, 4 warnings in 10.67s

All Dense tests passed.
Skipped tests belong to unfinished Hybrid and Reranker components.

These results are from the development split, not the final test split.
