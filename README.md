# Duplicate Listing Finder

A conservative marketplace entity-resolution prototype using Python, character-level TF-IDF, cosine similarity and product attribute constraints.

## Run locally

```bash
python -m pip install -r requirements.txt
python main.py
python -m streamlit run app.py
```

## Approach
1. Combine title and details, normalize units, known spelling errors and promotional text.
2. Block candidates by brand and category.
3. Extract critical numeric attributes, colors, model variants, pack size and condition.
4. Compute character n-gram TF-IDF cosine similarity within each block.
5. Group only when critical signatures agree and similarity to every existing member is at least 0.78. This avoids transitive chaining.
6. Export one group ID per listing and minimum within-group similarity per matched listing.

## Results on supplied dataset
- 500 listings
- 172 estimated distinct products
- 127 duplicate groups
- 45 singleton groups
- Mean matched similarity: 1.000 (rounded; normalized titles match very closely)

`outputs/groups.csv` is the required submission format. `outputs/matching_report.csv` contains additional diagnostics. Similarity is not a calibrated probability or measured accuracy.

## Design note: 20 million listings, 100,000 new daily
- Store canonical product records and normalized attributes in a partitioned database; ingest new listings through a durable queue.
- Retrieve a bounded candidate set using brand/category blocks and an inverted or approximate nearest-neighbor index rather than comparing all pairs.
- Verify model, capacity, size, color, pack count and condition before accepting matches; route ambiguous cases to review.
- Process incremental batches with parallel workers, idempotent writes and versioned group assignments.
- Measure pairwise precision/recall and group quality on human-labeled samples; monitor false merges, missed duplicates and drift by category.
- Track latency, throughput, queue backlog and review rate; version normalization rules and support rollback and periodic re-indexing.

## Limitations and assumptions
This prototype uses dataset-specific normalization rules. It assumes brand/category fields are reliable, treats refurbished and new products separately, and treats selected color names as aliases. Those assumptions require business validation. Missing attributes may cause missed matches; the threshold is heuristic, not tuned on labeled data. No ground-truth labels were supplied, so accuracy is unknown. The production architecture is a proposal, not a load-tested implementation. Price is not used as an identity constraint because sellers can charge different prices.

## Data privacy
The assessment dataset and generated outputs should only be published if the company permits it. Otherwise keep the repository private and grant the evaluator access.
