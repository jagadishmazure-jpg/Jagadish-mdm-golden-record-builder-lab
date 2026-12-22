"""Fictional NorthHarvest customer seen by four systems."""
from .core import build_golden

def northharvest_records():
    return {
        "erp":     {"name": "Harvest Lane Foods, Inc.", "email": "OPS@HarvestLane.example",
                    "phone": "+1 (616) 555-0142", "address": "44 Orchard Ave",
                    "city": "grand rapids", "status": "ACTIVE", "since": "2019-03-04"},
        "crm":     {"name": "HARVEST LANE FOODS", "email": "ops@harvestlane.example",
                    "phone": "6165550142", "address": "44 Orchard Avenue",
                    "city": "Grand Rapids", "status": "active", "since": "04/03/2019"},
        "support": {"name": "Harvest Lane Food", "email": "not-an-email",
                    "phone": "555-0142", "address": "44 Orchard Ave.",
                    "city": "Grand Rapids", "status": "active", "since": "4 Mar 2019"},
        "web":     {"name": "Harvest Lane Foods LLC", "email": "hello@harvestlane.example",
                    "phone": "", "address": "", "city": "GR",
                    "status": "prospect", "since": "2024-01-15"},
    }

def demo() -> str:
    g = build_golden("NH-CUST-0042", northharvest_records())
    lines = [f"Golden record {g.entity_key}  confidence={g.confidence}", "=" * 44]
    for f, v in g.values.items():
        alt = f"  (beat {g.alternatives[f]})" if g.alternatives[f] else ""
        lines.append(f"{f:<8} {str(v):<28} from {g.provenance[f]}{alt}")
    lines.append(f"Rejected in cleansing: {g.rejected}")
    return "\n".join(lines)
