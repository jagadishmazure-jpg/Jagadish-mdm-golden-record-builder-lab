"""Weakest-link eval over cleansing accuracy and harmonization quality."""
from .core import build_golden, cleanse_email, cleanse_name, cleanse_phone, cleanse_date
from .data import northharvest_records

THRESHOLD = 0.85

def evaluate() -> dict:
    cases = [cleanse_name("Acme Foods, Inc.") == "Acme Foods",
             cleanse_name("  BETA   ltd ") == "Beta",
             cleanse_email(" A@B.Example ") == "a@b.example",
             cleanse_email("nope") is None,
             cleanse_phone("+1 616 555 0142") == "6165550142",
             cleanse_phone("123") is None,
             cleanse_date("04/03/2019") is not None,
             cleanse_date("not a date") is None]
    cleansing = sum(cases) / len(cases)
    g = build_golden("NH-CUST-0042", northharvest_records())
    harmonize = sum([g.values["email"] == "ops@harvestlane.example",
                     g.provenance["name"] == "erp",
                     g.values["status"] == "active",
                     g.values["city"] == "Grand Rapids"]) / 4
    provenance = sum(1 for v in g.provenance.values() if v) / len(g.provenance)
    rejection = 1.0 if g.rejected.get("support") == ["email", "phone"] else 0.0
    dims = {"cleansing": cleansing, "harmonization": harmonize,
            "provenance_coverage": provenance, "invalid_rejection": rejection,
            "alternatives_kept": 1.0 if g.alternatives["email"] else 0.0}
    overall = min(dims.values())
    return {"dimensions": dims, "overall": overall, "threshold": THRESHOLD,
            "passed": overall >= THRESHOLD,
            "detail": "golden record built with full provenance; invalid values rejected"}
