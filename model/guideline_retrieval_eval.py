"""Score guideline_rag on the labelled set: recall@1, recall@3 and out-of-scope rejection."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import guideline_rag  # noqa: E402

EVAL = Path(__file__).resolve().parents[1] / "data" / "evaluation" / "guideline_retrieval_eval_v1.json"


def run(path=EVAL, k=3):
    cases = json.loads(Path(path).read_text(encoding="utf-8"))["cases"]
    in_scope = [c for c in cases if c["expected"]]
    oos = [c for c in cases if not c["expected"]]
    hit1 = hit_k = 0
    misses = []
    for c in in_scope:
        ids = [h["id"] for h in guideline_rag.search(c["q"], k=k)]
        hit1 += bool(ids) and ids[0] == c["expected"]
        hit_k += c["expected"] in ids
        if not ids or ids[0] != c["expected"]:
            misses.append({"q": c["q"], "expected": c["expected"], "got": ids})
    rejected = sum(not guideline_rag.search(c["q"], k=k) for c in oos)
    return {"in_scope": len(in_scope), "recall_at_1": hit1 / len(in_scope),
            f"recall_at_{k}": hit_k / len(in_scope), "out_of_scope": len(oos),
            "out_of_scope_rejected": rejected, "misses": misses}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
