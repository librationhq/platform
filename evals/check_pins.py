#!/usr/bin/env python3
"""check_pins.py — the canon-pins gate (Build Phase 1's first testable unit; D-009/D-076).

Real checks only (E3.3): the Vision pin, the pin of the ratified floors, and
the presence of the canonical file set. Workspace gates (tests, typecheck, lint,
build) join GATES as D-009 items 2–4 create the surfaces they run against.
"""
from __future__ import annotations
import hashlib, os, sys

# Changes ONLY when 1_Vision.md is amended through the covenant's own process;
# re-seat here in the same act that re-seats the constitution's pin (E4.1).
VISION_SHA256 = "512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21"

# The ratified AC floors of record (exchange/MERGED_FLOORS_PROPOSAL.md, D-058)
# — a START MANIFEST member (v1.20, D-078): the acceptance basis may not
# drift; lowering any floor requires a founder-recorded amendment with
# evidence (the artifact's own law), re-pinned here in that same act.
FLOORS_SHA256 = "a82123745586a55fa4476d06895274d45a9e3048bc6fc14615d603a45d513024"

CANONICAL = [
    "README.md",
    "ARCHITECTURE.md", "DECISIONS.md",
    "1_Vision.md", "3_Engineering.md",
]

def _pin(path: str, want: str, label: str, hint: str) -> bool:
    try:
        with open(path, "rb") as source:
            h = hashlib.sha256(source.read()).hexdigest()
    except FileNotFoundError:
        print(f"• {label}: ✗ {path} MISSING")
        return False
    if h == want:
        print(f"• {label}: ✓ intact")
        return True
    print(f"• {label}: ✗ MISMATCH {h}")
    print(f"  {hint}")
    return False


def main() -> int:
    ok = _pin(
        "1_Vision.md", VISION_SHA256, "vision pin",
        "restore 1_Vision.md verbatim, or re-seat the pin via the covenant's amendment process — never here alone",
    )
    ok = _pin(
        "exchange/MERGED_FLOORS_PROPOSAL.md", FLOORS_SHA256, "floors pin",
        "the ratified AC floors are a START MANIFEST member (D-058/D-078); lowering a floor requires a founder-recorded amendment with evidence, re-pinned in the same act",
    ) and ok
    missing = [f for f in CANONICAL if not os.path.exists(f)]
    if missing:
        print(f"• canonical set: ✗ missing {missing}")
        ok = False
    else:
        print("• canonical set: ✓ all present")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
