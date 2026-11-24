# Optional user test – time to find the right product

Gives the "time saved" figure for report section 6. About 20 minutes.

1. Pick **5 test queries** from the test split that have at least one Exact product.
2. **3 participants** (teammates who did not choose the queries). Each does all 5 queries with
   **both** methods; alternate which method comes first per participant (P1: BM25 first, P2: ShopSense first, …).
3. Show the query and the target product title. The participant uses the app (compare mode: left
   column only = BM25, right column only = ShopSense) and says "found" when they are sure the right
   product is on screen. Stop at 90 s → `found = 0`, `seconds = 90`.
4. Record each trial in `results/user_test.csv` (copy `docs/templates/user_test.csv`):
   `participant, query, method, seconds, found` (found = 1 or 0).
5. Run `python -m src.value.gain_value` – section 3 of `results/gain_value.md` gives mean time per
   method and the time saved.

State in the report that the sample is small (3 × 5) and the participants are team members.
