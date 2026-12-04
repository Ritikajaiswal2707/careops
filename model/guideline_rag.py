"""
Retrieval over the written rationale for CareOps' routing rules.

Purpose: when a visit report is held for a coordinator, show WHICH rule fired and
the source passage behind it, so the coordinator can check the reason instead of
trusting an opaque flag.

Design choices
--------------
- Retrieval only. No LLM writes the explanation, so nothing can be invented: the
  output is a stored passage, verbatim, with its source.
- TF-IDF (scikit-learn, already a dependency) over a small, versioned corpus
  (data/guidelines/threshold_rationale_v1.json). No new dependency, runs offline.
- Explanatory only. References never change needs_coordinator_review or release
  the family summary; routing stays with the deterministic rules in visit_report.py.
- Fails closed: a missing/corrupt corpus, an empty query or a weak match returns
  no references, never a guess.

Not validated for clinical use.
"""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel

CORPUS_PATH = Path(__file__).resolve().parents[1] / "data" / "guidelines" / "threshold_rationale_v1.json"
MIN_SCORE = 0.08  # below this a match is treated as no match

# Plain-language labels for the flags visit_report.apply_safety emits.
FIELD_WORDS = {
    "bp_systolic": "blood pressure systolic",
    "bp_diastolic": "blood pressure diastolic",
    "blood_sugar_mg_dl": "blood sugar glucose",
    "spo2_pct": "oxygen saturation spo2",
    "pulse_bpm": "pulse heart rate",
    "temperature_f": "temperature fever",
}


class _Index:
    def __init__(self, passages):
        self.passages = passages
        docs = [f"{p['topic']} {p['text']}" for p in passages]
        self.vectorizer = TfidfVectorizer(lowercase=True, stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
        self.matrix = self.vectorizer.fit_transform(docs)


@lru_cache(maxsize=1)
def _load_index(path: str = str(CORPUS_PATH)):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    passages = data["passages"]
    if not passages:
        raise ValueError("empty corpus")
    return _Index(passages), data.get("version")


def search(query: str, k: int = 3, min_score: float = MIN_SCORE, path: str = str(CORPUS_PATH)) -> list[dict]:
    """Top-k passages for a query, best first. [] on any failure or weak match."""
    if not (query or "").strip():
        return []
    try:
        index, version = _load_index(path)
        scores = linear_kernel(index.vectorizer.transform([query]), index.matrix)[0]
    except Exception:  # corpus missing/corrupt: fail closed
        return []
    ranked = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:k]
    return [
        {"id": index.passages[i]["id"], "text": index.passages[i]["text"],
         "source": index.passages[i]["source"], "url": index.passages[i]["url"],
         "score": round(float(scores[i]), 3), "corpus_version": version}
        for i in ranked if scores[i] >= min_score
    ]


def query_for_flag(flag: str) -> str:
    """Turn one apply_safety flag/reason string into a retrieval query."""
    flag = flag.replace("note mentions ", "")
    if flag.startswith("keyword:"):
        return flag.split(":", 1)[1] + " always red flag keyword"
    m = re.match(r"([a-z_0-9]+)=([\d.]+)", flag)
    if m and m.group(1) in FIELD_WORDS:
        value = float(m.group(2))
        field = m.group(1)
        direction = ""
        if field == "blood_sugar_mg_dl":
            direction = "low hypoglycaemia" if value < 70 else "high"
        elif field in ("bp_systolic",):
            direction = "low" if value < 90 else "high"
        elif field in ("spo2_pct",):
            direction = "low"
        return f"{FIELD_WORDS[field]} {direction} red flag".strip()
    return flag


def references_for_report(report: dict, per_flag: int = 1) -> list[dict]:
    """Source passages explaining why a report was held. One per distinct rule, deduplicated."""
    queries = [query_for_flag(f) for f in report.get("red_flags", [])]
    for reason in report.get("review_reasons", []):
        if reason.startswith("family update adds medical words"):
            queries.append("family update adds medical words not in the note")
        elif reason.startswith("vital value not found"):
            queries.append("vital value not found as a number in the note unverified")
    seen, out = set(), []
    for q in queries:
        for hit in search(q, k=per_flag):
            if hit["id"] not in seen:
                seen.add(hit["id"])
                out.append(hit)
    return out
