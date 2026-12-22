"""Golden record builder: cleanse first, then harmonize.

Cleanse  - normalise each value (name suffixes, email case, phone
           digits, street abbreviations, date formats) and reject
           values that cannot be valid.
Harmonize- pick the surviving value per field by source priority,
           skipping blanks and rejected values, and record provenance
           (which source won, and what it beat).
"""
from __future__ import annotations
import re
from dataclasses import dataclass, field
from datetime import datetime

SUFFIXES = {"inc", "ltd", "llc", "corp", "co", "company", "gmbh", "plc"}
STREET = {"st": "street", "ave": "avenue", "rd": "road", "ln": "lane",
          "dr": "drive", "blvd": "boulevard"}
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
FIELDS = ("name", "email", "phone", "address", "city", "status", "since")
SOURCE_PRIORITY = ("erp", "crm", "support", "web")  # most trusted first

def cleanse_name(v):
    if not v: return None
    tokens = re.sub(r"[^a-z0-9 ]", " ", str(v).lower()).split()
    tokens = [t for t in tokens if t not in SUFFIXES]
    return " ".join(tokens).title() or None

def cleanse_email(v):
    if not v: return None
    e = str(v).strip().lower()
    return e if EMAIL_RE.match(e) else None      # invalid -> rejected

def cleanse_phone(v):
    if not v: return None
    d = re.sub(r"\D", "", str(v))
    if len(d) == 11 and d.startswith("1"): d = d[1:]
    return d if len(d) == 10 else None

def cleanse_address(v):
    if not v: return None
    tokens = re.sub(r"[^a-z0-9 ]", " ", str(v).lower()).split()
    return " ".join(STREET.get(t, t) for t in tokens).title() or None

def cleanse_date(v):
    if not v: return None
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%d %b %Y", "%Y/%m/%d"):
        try: return datetime.strptime(str(v).strip(), fmt).date().isoformat()
        except ValueError: pass
    return None

def cleanse_text(v):
    return str(v).strip().title() if v and str(v).strip() else None

CLEANSERS = {"name": cleanse_name, "email": cleanse_email,
             "phone": cleanse_phone, "address": cleanse_address,
             "city": cleanse_text, "status": lambda v: str(v).strip().lower() if v else None,
             "since": cleanse_date}

def cleanse_record(raw: dict) -> tuple:
    """Return (cleansed dict, list of rejected field names)."""
    out, rejected = {}, []
    for f in FIELDS:
        raw_v = raw.get(f)
        cleaned = CLEANSERS[f](raw_v)
        out[f] = cleaned
        if raw_v and cleaned is None:
            rejected.append(f)
    return out, rejected

@dataclass
class GoldenRecord:
    entity_key: str
    values: dict
    provenance: dict        # field -> winning source
    alternatives: dict      # field -> {source: losing value}
    rejected: dict          # source -> [fields rejected in cleansing]
    confidence: float

def build_golden(entity_key: str, records: dict) -> GoldenRecord:
    """records: {source_name: raw_record}. Unknown sources rank last."""
    if not records:
        raise ValueError("no source records supplied")
    rank = {s: i for i, s in enumerate(SOURCE_PRIORITY)}
    ordered = sorted(records, key=lambda s: rank.get(s, len(rank)))
    cleansed, rejected = {}, {}
    for s in ordered:
        cleansed[s], rejected[s] = cleanse_record(records[s])
    values, provenance, alternatives = {}, {}, {}
    for f in FIELDS:
        candidates = [(s, cleansed[s][f]) for s in ordered if cleansed[s][f]]
        if not candidates:
            values[f], provenance[f], alternatives[f] = None, None, {}
            continue
        winner_src, winner_val = candidates[0]
        values[f], provenance[f] = winner_val, winner_src
        alternatives[f] = {s: v for s, v in candidates[1:] if v != winner_val}
    filled = sum(1 for f in FIELDS if values[f])
    agree = sum(1 for f in FIELDS if values[f] and not alternatives[f])
    confidence = round((filled / len(FIELDS)) * 0.6
                       + (agree / max(filled, 1)) * 0.4, 3)
    return GoldenRecord(entity_key, values, provenance, alternatives,
                        {s: r for s, r in rejected.items() if r}, confidence)
