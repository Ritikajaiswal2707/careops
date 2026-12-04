"""Guideline retrieval: explanatory only, verbatim passages, fails closed."""
import json

import pytest
from fastapi.testclient import TestClient

import guideline_rag
import guideline_retrieval_eval
import main
import visit_report


def _report(**vitals):
    base = {f: None for f in visit_report.VITAL_FIELDS}
    base.update(vitals)
    return {"vitals": base, "medications": [], "observations": [], "concerns": [],
            "family_summary": "The visit went smoothly today."}


def test_flagged_vital_cites_its_rule_passage():
    out = visit_report.apply_safety("Oxygen 89 tha.", _report(spo2_pct=89))
    ids = [r["id"] for r in out["guideline_references"]]
    assert "spo2-low" in ids
    ref = next(r for r in out["guideline_references"] if r["id"] == "spo2-low")
    assert ref["source"] and "92" in ref["text"]


def test_keyword_flag_cites_keyword_rule():
    out = visit_report.apply_safety("Papa bathroom mein gir gaye the.", _report())
    assert "keyword-fall" in [r["id"] for r in out["guideline_references"]]


def test_routine_note_has_no_references_and_is_still_released():
    out = visit_report.apply_safety("BP 126/80, oxygen 97.", _report(bp_systolic=126, bp_diastolic=80, spo2_pct=97))
    assert out["guideline_references"] == [] and out["family_summary"]


def test_references_never_change_routing():
    note, rep = "Oxygen 89 tha.", _report(spo2_pct=89)
    with_refs = visit_report.apply_safety(note, rep)
    assert with_refs["needs_coordinator_review"] is True and with_refs["family_summary"] is None


def test_retrieval_failure_fails_closed(tmp_path):
    assert guideline_rag.search("oxygen low", path=str(tmp_path / "missing.json")) == []
    bad = tmp_path / "bad.json"
    bad.write_text("{not json")
    assert guideline_rag.search("oxygen low", path=str(bad)) == []


def test_empty_and_off_topic_queries_return_nothing():
    assert guideline_rag.search("") == [] and guideline_rag.search("   ") == []
    assert guideline_rag.search("how to bake sourdough bread") == []


def test_every_passage_has_source_and_text():
    data = json.loads(guideline_rag.CORPUS_PATH.read_text(encoding="utf-8"))
    ids = [p["id"] for p in data["passages"]]
    assert len(ids) == len(set(ids))
    assert all(p["text"] and p["source"] for p in data["passages"])


def test_retrieval_eval_floor():
    res = guideline_retrieval_eval.run()
    assert res["recall_at_3"] >= 0.9
    assert res["out_of_scope_rejected"] == res["out_of_scope"]


def test_search_endpoint():
    client = TestClient(main.app)
    r = client.get("/api/guidelines/search", params={"q": "oxygen saturation below 92"})
    assert r.status_code == 200 and r.json()["results"][0]["id"] == "spo2-low"
    assert client.get("/api/guidelines/search", params={"q": "x"}).status_code == 422


@pytest.mark.parametrize("flag,expected", [
    ("spo2_pct=89", "spo2-low"), ("note mentions blood_sugar_mg_dl=62", "blood-sugar-low"),
    ("bp_systolic=186", "bp-systolic-high"), ("keyword:chakkar", "keyword-dizzy-confused"),
])
def test_flag_to_passage_mapping(flag, expected):
    assert guideline_rag.search(guideline_rag.query_for_flag(flag), k=1)[0]["id"] == expected
