# Guideline retrieval ("why was this report held?")

> **Not validated for clinical use.** Explanatory only; routing is unchanged.

When a visit report is held for the coordinator, `guideline_references` in the response lists the stored passage behind each flag, with its source and link where one exists. `GET /api/guidelines/search?q=...` searches the same passages.

## How it works
- Corpus: `data/guidelines/threshold_rationale_v1.json`, 13 short passages restating the rules in `docs/THRESHOLDS.md` and the sources it cites (ACC/AHA 2017, NHS NEWS2, ADA 2025) or marking a rule as a product choice.
- Retriever: TF-IDF (unigrams + bigrams, English stop words) with scikit-learn. No new dependency and no network call.
- Output is the stored passage verbatim. No model writes the explanation, so it cannot invent a threshold or a source.
- References never change `needs_coordinator_review` or release the family summary.
- Fails closed: missing or corrupt corpus, empty query or weak match returns no references.

## Evaluation
`python model/guideline_retrieval_eval.py` scores 22 hand-labelled questions (`data/evaluation/guideline_retrieval_eval_v1.json`).

| Metric | Result |
|---|---|
| Recall@1 (20 in-scope) | 0.90 |
| Recall@3 (20 in-scope) | 0.95 |
| Off-topic questions returning nothing (2) | 2 of 2 |

The two recall@1 misses are lexical limits: "sugar 62" cannot tell low from high sugar without reading the number, and "bp 186 over 104" has no matching words. Flags from the safety layer avoid this because `query_for_flag` adds the direction from the value. Small, written-by-the-author eval set; treat it as a regression check, not a benchmark.
