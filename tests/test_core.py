import pytest
from goldenrec.core import (build_golden, cleanse_address, cleanse_date,
                            cleanse_email, cleanse_name, cleanse_phone,
                            cleanse_record)
from goldenrec.data import northharvest_records, demo

def test_name_suffix_and_case_normalised():
    assert cleanse_name("Harvest Lane Foods, Inc.") == "Harvest Lane Foods"
    assert cleanse_name("HARVEST LANE FOODS LLC") == "Harvest Lane Foods"

def test_email_lowercased_and_validated():
    assert cleanse_email(" OPS@HarvestLane.example ") == "ops@harvestlane.example"
    assert cleanse_email("not-an-email") is None
    assert cleanse_email("") is None

def test_phone_digits_and_country_code():
    assert cleanse_phone("+1 (616) 555-0142") == "6165550142"
    assert cleanse_phone("555-0142") is None

def test_address_abbreviations_expanded():
    assert cleanse_address("44 Orchard Ave.") == "44 Orchard Avenue"
    assert cleanse_address("9 Pine St") == "9 Pine Street"

def test_date_formats_unified():
    assert cleanse_date("2019-03-04") == "2019-03-04"
    assert cleanse_date("4 Mar 2019") == "2019-03-04"
    assert cleanse_date("garbage") is None

def test_cleanse_record_reports_rejections():
    out, rejected = cleanse_record({"name": "Acme", "email": "bad", "phone": "12"})
    assert out["name"] == "Acme" and rejected == ["email", "phone"]

def test_golden_prefers_highest_priority_source():
    g = build_golden("K1", northharvest_records())
    assert g.provenance["name"] == "erp" and g.values["status"] == "active"

def test_golden_falls_back_when_top_source_blank():
    recs = {"erp": {"name": "Acme"}, "web": {"name": "Acme", "city": "Holland"}}
    g = build_golden("K2", recs)
    assert g.values["city"] == "Holland" and g.provenance["city"] == "web"

def test_alternatives_record_losing_values():
    g = build_golden("K1", northharvest_records())
    assert g.alternatives["email"] == {"web": "hello@harvestlane.example"}

def test_agreeing_sources_leave_no_alternatives():
    g = build_golden("K1", northharvest_records())
    assert g.alternatives["phone"] == {}   # erp and crm agree after cleansing

def test_confidence_reflects_real_disagreement():
    # Complete (7/7 fields) but sources disagree on several: confidence
    # must sit below a clean record, not pretend certainty.
    c = build_golden("K1", northharvest_records()).confidence
    assert 0.65 <= c < 0.85

def test_empty_input_rejected():
    with pytest.raises(ValueError): build_golden("K", {})

def test_unknown_source_ranks_last():
    recs = {"mystery": {"name": "Wrong Name"}, "crm": {"name": "Right Name"}}
    assert build_golden("K", recs).values["name"] == "Right Name"

def test_demo_shows_provenance():
    out = demo(); assert "from erp" in out and "Rejected" in out
