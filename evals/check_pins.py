#!/usr/bin/env python3
"""check_pins.py — the canon-pins gate (Build Phase 1's first testable unit; D-009/D-076).

Real checks only (E3.3): the Vision pin, the ratified floors and their source pins, and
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
FLOORS_SHA256 = "b7f9a9300fb7b332dd993214688b228942e44c63d98838684ceaa495784c9850"

# Exact published bytes. The first file is the kept enumeration (#476).
# Rulings 308–309 identify the packet and ruling 310 the AC-14 specification.
FLOOR_SOURCE_PINS = {
    "exchange/FLOOR-ENUMERATIONS.md": "d4a2ed4847871028594035bed2d34a4a4d30f73bd307037d6a330a82ee0cb6d2",
    "exchange/DERIVED-FLOORS-PACKET-r2.md": "93320b6aa4620479726d54fcc658a387bb61c09d290ed5ee46d6ce89056bef7b",
    "exchange/AC-14-DERIVED-SPECIFICATION-r3.md": "1c0686f01836296d5b35d3f0deb532348e78d250b4fd28af6da70c8c8a04318f",
}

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
    for path, digest in FLOOR_SOURCE_PINS.items():
        if os.path.islink(path) or not os.path.isfile(path):
            print(f"• floor source pin: ✗ {path} must be a regular file")
            ok = False
        else:
            ok = _pin(path, digest, path, "restore the exact keeper-approved source bytes") and ok
    missing = [f for f in CANONICAL if not os.path.exists(f)]
    if missing:
        print(f"• canonical set: ✗ missing {missing}")
        ok = False
    else:
        print("• canonical set: ✓ all present")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
