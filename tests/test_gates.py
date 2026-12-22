"""Gate tests: invalid values can never win a field, and provenance
can never be absent for a populated golden field."""
from goldenrec.core import build_golden
from goldenrec.evals import evaluate

def test_eval_gate_passes():
    r = evaluate(); assert r["passed"] and r["overall"] >= r["threshold"]

def test_invalid_email_in_top_source_cannot_win():
    recs = {"erp": {"email": "broken"}, "crm": {"email": "ok@acme.example"}}
    g = build_golden("K", recs)
    assert g.values["email"] == "ok@acme.example" and g.provenance["email"] == "crm"

def test_all_invalid_field_stays_empty_with_no_provenance():
    g = build_golden("K", {"erp": {"email": "broken"}, "web": {"email": "also bad"}})
    assert g.values["email"] is None and g.provenance["email"] is None

def test_populated_fields_always_have_provenance():
    g = build_golden("K", {"crm": {"name": "Acme", "city": "Holland"}})
    for f, v in g.values.items():
        assert (v is None) == (g.provenance[f] is None)

def test_blank_never_beats_populated():
    recs = {"erp": {"name": "  "}, "web": {"name": "Acme"}}
    assert build_golden("K", recs).values["name"] == "Acme"

def test_rejection_is_auditable_per_source():
    g = build_golden("K", {"support": {"email": "bad", "phone": "1"}})
    assert g.rejected == {"support": ["email", "phone"]}

def test_conflicting_values_lower_confidence():
    agree = build_golden("K", {"erp": {"name": "Acme"}, "crm": {"name": "Acme"}})
    clash = build_golden("K", {"erp": {"name": "Acme"}, "crm": {"name": "Beta"}})
    assert clash.confidence < agree.confidence

def test_no_field_invented_from_nothing():
    g = build_golden("K", {"web": {"name": "Acme"}})
    assert sum(1 for v in g.values.values() if v) == 1
