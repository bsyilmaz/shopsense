# Data

We use a small subset of the **Amazon Shopping Queries Dataset (ESCI)**
(github.com/amazon-science/esci-data). License: Apache License 2.0 (LICENSE file of that repository).
Cite the dataset in the report.

Download these two files from the ESCI repository into this folder:

- `shopping_queries_dataset_examples.parquet` (query–product pairs with E/S/C/I labels)
- `shopping_queries_dataset_products.parquet` (product titles, descriptions, bullet points)

> ⚠️ **The parquet files are stored with Git LFS.** If you `git clone` the ESCI repo without LFS,
> you get tiny ~130-byte pointer files and `prepare_esci` fails with a parquet error. Either:
> - run `git lfs install` before cloning (or `git lfs pull` inside the clone), or
> - open each file on GitHub and click **Download raw file**.
>
> Check the size: the examples file is about 50 MB, not a few bytes.

Then run `python -m src.data.prepare_esci`. It writes:

| File | Columns |
|---|---|
| `products.parquet` | `product_id`, `text` |
| `queries.parquet` | `query_id`, `query`, `split` (`dev` or `test`) |
| `qrels.parquet` | `query_id`, `product_id`, `relevance` (E=3, S=2, C=1, I=0) |

Exact counts (seed 42, also written to `results/data_summary.txt`):

| | |
|---|---|
| Products | 10,063 |
| Queries | 500 (100 dev, 400 test) |
| Labels | 10,125 (E 4,261, S 3,821, C 359, I 1,684), 20.25 per query on average |
| Queries dropped because they have no Exact product | 0 |
| Products removed (not found or empty title) | 0 |
| Products sharing identical text with another product | 24 (kept: each has its own labels) |
| Average text length | 1,125.6 characters (cut at 3,000) |

Subset: US locale, ESCI "small version", ESCI `test` split, 500 sampled queries. Tune only on our `dev`
queries; the final table uses only our `test` queries.

None of these files are committed to git.
