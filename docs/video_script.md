# Video script (about 2 minutes)

Screen recording of the running app with voice-over. Every number below is from `results/` (final
run of 30 November 2026).

## Before recording

1. Start the app (`streamlit run app.py`) and wait until the page has loaded.
2. Run one warm-up search (any query) so the models are loaded; the first search is slower.
3. Method box: **Hybrid + reranker**. Browser zoom about 110%, window full screen, other tabs closed.
4. Check that `.env` contains the API key (needed for "Explain matches"). Do not show `.env` on screen.

## Script

| Time | On screen | Voice-over | Speaker |
|---|---|---|---|
| 0:00–0:15 | Title slide, then the app's Search view | "Shoppers describe what they need in their own words, and keyword search often misses the right product and never says why a result matches. ShopSense is a product search for small online shops that finds products by meaning and explains each match." | Bayram |
| 0:15–0:35 | Architecture slide | "A query goes to two rankers: BM25 for exact words and a sentence-embedding model with a FAISS index for meaning. Reciprocal Rank Fusion merges both lists, a cross-encoder reranks the top 50, and an LLM explains the top five. Everything except the LLM runs locally." | Kutay |
| 0:35–0:55 | Search view: type `tv for cars`, press Search, scroll the top results | "We search for 'tv for cars'. The results are headrest monitors and car DVD players, although most of them do not contain these exact words." | Fares |
| 0:55–1:15 | Click **Explain matches**; show the ✓ / ✗ cards and the latency and cost line | "Explain matches asks the LLM which parts of the query each product meets and which it does not, using only the product text. Below the cards we show the measured latency and cost: about a tenth of a cent per search." | Bayram |
| 1:15–1:35 | Compare view: `square neck dresses for women` | "The Compare view puts the BM25 baseline on the left and ShopSense on the right. Products marked 'new' were found only by ShopSense." | Fares |
| 1:35–1:50 | Results slide (or the About tab) | "On 400 test queries from the Amazon ESCI dataset, nDCG@10 rises from 0.61 with BM25 to 0.71, plus 17 percent, and searches with no exact product in the top ten fall from 39 to 24." | Mehmet Emin |
| 1:50–2:00 | Search view: `ecografo` | "A limitation: our models are English-only, so this Spanish query fails. Multilingual models are future work. Thank you." | Enes |

Abdulkader presents the literature and the alternatives table in the live presentation (slides 3 and 4).

## After recording

Upload the video (YouTube unlisted or Drive with link sharing), then put the link on the cover page:

```
python scripts/build_report.py --video https://...
```
