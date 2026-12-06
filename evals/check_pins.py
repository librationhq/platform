#!/usr/bin/env python3
"""check_pins.py — the canon-pins gate (Build Phase 1's first testable unit; D-009/D-076).

The fast checks verify the pins and the presence of the canonical files
(3_Engineering.md, section 3).
"""
from __future__ import annotations
import hashlib, os, sys

# Changes ONLY when 1_Vision.md is amended through the covenant's own process;
# Re-pin here in the same change under 3_Engineering.md, sections 2 and 9.
VISION_SHA256 = "512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21"

# The ratified AC floors of record (exchange/MERGED_FLOORS_PROPOSAL.md, D-058)
# A lower floor needs the founder's approval and evidence for the change.
# Update this pin in the same change (3_Engineering.md, sections 2 and 9).
FLOORS_SHA256 = "b7f9a9300fb7b332dd993214688b228942e44c63d98838684ceaa495784c9850"

# Exact published bytes. The first file is the kept enumeration (#476).
# Rulings 308–309 identify the packet and ruling 310 the AC-14 specification.
FLOOR_SOURCE_PINS = {
    "exchange/FLOOR-ENUMERATIONS.md": "d4a2ed4847871028594035bed2d34a4a4d30f73bd307037d6a330a82ee0cb6d2",
    "exchange/DERIVED-FLOORS-PACKET-r2.md": "93320b6aa4620479726d54fcc658a387bb61c09d290ed5ee46d6ce89056bef7b",
    "exchange/AC-14-DERIVED-SPECIFICATION-r3.md": "1c0686f01836296d5b35d3f0deb532348e78d250b4fd28af6da70c8c8a04318f",
}

CANONICAL = [
    "README.md", "GROUNDWORK.md",
    "ARCHITECTURE.md", "DECISIONS.md", "FORKS.md",
    "1_Vision.md", "3_Engineering.md",
]

def _pin(path: str, want: str, label: str, hint: str) -> bool:
    try:
        h = hashlib.sha256(open(path, "rb").read()).hexdigest()
    except FileNotFoundError:
        print(f"• {label}: ✗ {path} MISSING")
        return False
    if h == want:
        print(f"• {label}: ✓ intact")
        return True
    print(f"• {label}: ✗ MISMATCH {h}")
    print(f"  {hint}")
    return False


def _has_symlink_component(path: str) -> bool:
    cur = os.path.normpath(path)
    while cur and cur not in (".", os.sep):
        if os.path.islink(cur):
            return True
        parent = os.path.dirname(cur)
        if parent == cur:
            break
        cur = parent
    return False


def main() -> int:
    ok = _pin(
        "1_Vision.md", VISION_SHA256, "vision pin",
        "restore 1_Vision.md verbatim, or re-seat the pin via the covenant's amendment process — never here alone",
    )
    ok = _pin(
        "exchange/MERGED_FLOORS_PROPOSAL.md", FLOORS_SHA256, "floors pin",
        "restore the ratified floors, or document the change and its evidence, obtain the founder's "
        "approval under 3_Engineering.md, sections 2 and 9, and update the pin in the same change",
    ) and ok
    for path, digest in FLOOR_SOURCE_PINS.items():
        if _has_symlink_component(path) or not os.path.isfile(path):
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
