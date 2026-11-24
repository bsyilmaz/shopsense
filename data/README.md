# Data

We use a small subset of the **Amazon Shopping Queries Dataset (ESCI)**
(github.com/amazon-science/esci-data). Check its license and cite it in the report.

Download these two files from the ESCI repository into this folder:

- `shopping_queries_dataset_examples.parquet` (query–product pairs with E/S/C/I labels)
- `shopping_queries_dataset_products.parquet` (product titles, descriptions, bullet points)

Then run `python -m src.data.prepare_esci`. It writes:

| File | Columns |
|---|---|
| `products.parquet` | `product_id`, `text` |
| `queries.parquet` | `query_id`, `query` |
| `qrels.parquet` | `query_id`, `product_id`, `relevance` (E=3, S=2, C=1, I=0) |

None of these files are committed to git.
