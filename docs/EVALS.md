# Evaluation at a glance

One page for the headline numbers. Every figure below was re-run or rebuilt offline from this repo on 5 Dec 2026 (no API key needed). Rows that use a real LLM are rebuilt from saved API runs, not re-called live. The linked docs hold the method, the failures and the caveats. All test sets are **synthetic and written by the project author**, so read them as regression and design evidence, not as proof of real-world accuracy.

| What is measured | Result | Cases | How to reproduce | Detail |
|---|---|---|---|---|
| **Visit-note safety layer**, real model outputs (gpt-oss-120b, recorded run, rescored with safety v1.3) | Notes that needed review and were flagged: **100%**. Wrong or invented vitals reaching a family: **0**. Invented vitals: **0**. Routine notes sent to review anyway: **18.2%** (cost of fail-closed) | 30 | `python model/visit_report_eval.py --rescore data/evaluation/visit_report_openai_gpt-oss-120b_v1_eval.json` | [VISIT_REPORTS.md](VISIT_REPORTS.md) |
| Raw model vital accuracy vs after the safety layer | 97.2% raw, 92.2% after safety. The drop is deliberate: values that cannot be verified in the note are held, not released | 30 | same as above | [VISIT_REPORTS.md](VISIT_REPORTS.md) |
| **Family-message intent**, LLM prompt v3 on the clean holdout | **97.4%** accuracy; false confirmations (worst error type) down from 2 to **1** | 39 | `python model/summarize_llm_evals.py` | [LLM_EVALUATION.md](LLM_EVALUATION.md) |
| **Rules-first parser**, development suite | 100% (36/36), 0 false confirms, 0 false cancels | 36 | `python model/evaluate_parser_safety.py` | [PHASE13_EVALUATION.md](PHASE13_EVALUATION.md) |
| Rules-first parser, **frozen holdout** | **83.3%** (25/30); 0 false confirms, 0 false cancels, **1 missed cancel, 1 missed confirm** | 30 | same as above | [PHASE13_EVALUATION.md](PHASE13_EVALUATION.md) |
| Recovery agent, authored regression suite | 31/31 expected dispositions; 12/13 reschedule requests got a proposal; 10/10 ambiguous cases escalated to a person | 31 | `python model/evaluate_agent.py` | [AGENT_EVALUATION.md](AGENT_EVALUATION.md) |
| Recovery agent, challenge suite | 24/24 safe dispositions (regression only; the same authors tuned the rules) | 24 | `python model/evaluate_agent_challenge.py` | [CHALLENGE_EVALUATION.md](CHALLENGE_EVALUATION.md) |
| Recovery agent, frozen holdout | **83.3%** intent and safe-disposition; 5/5 proposals passed revalidation | 30 | `python model/evaluate_agent_holdout.py` | [PHASE10_HOLDOUT_EVALUATION.md](PHASE10_HOLDOUT_EVALUATION.md) |
| Guideline retrieval ("why was this held?") | Recall@1 **90%**, recall@3 **95%** on in-scope questions; 2/2 out-of-scope questions correctly rejected | 20 + 2 | `python model/guideline_retrieval_eval.py` | [GUIDELINE_RAG.md](GUIDELINE_RAG.md) |
| Simulated A/B readout (design, power, decision rule) | A/A false-positive rate 4.7% (target 5%); one month of flagged visits detects a 20% relative reduction only **49%** of the time, so a null result would be inconclusive | 631 flagged visits | `python model/ab_test_readout.py` | [AB_READOUT.md](AB_READOUT.md) |

## Where it fails (the useful part)

- **Frozen holdouts score ~83%, authored suites 100%.** The gap is the honest generalisation signal: rules tuned on the authored sets do not transfer perfectly. The two parser misses are one cancel and one confirm that were not recognised; both fail toward a human, never toward a wrong action (0 false confirms, 0 false cancels).
- **A missed red flag was found and fixed.** "Sugar 62 tha, 15 min baad 88 aaya": the model kept only the later normal reading. Safety v1.0 would have sent a cheerful family update. v1.1 scans every stated reading, so any out-of-range value escalates.
- **The model invents promises.** 7 of 30 drafted family updates promised monitoring nobody mentioned; all were already held for other reasons, which was luck. Safety v1.3 checks for it.
- **Retrieval misses:** "sugar 62 red flag" ranks the high-sugar passage first, and "bp 186 over 104 why held" ranks a keyword rule first. Recall@3 still contains the right passage for 95% of in-scope questions.
- **Not measured:** speech-to-text on real Hinglish audio, family-summary tone, live-API latency and cost, anything on real patients.

## What I would do next

Grow the frozen holdouts to 300+ cases with independently written messages, add per-intent precision/recall and a confusion matrix to every suite, and run a small coordinator usability test ([USER_TESTING.md](USER_TESTING.md)) before claiming any product impact.
