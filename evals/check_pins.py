#!/usr/bin/env python3
"""check_pins.py — the canon-pins gate (Build Phase 1's first testable unit; D-009/D-076).

Check the Vision and ratified floor pins and the presence of the canonical
files. The fast checks call this program on the road to main
(3_Engineering.md, section 3).
"""
from __future__ import annotations
import hashlib, os, sys

# Changes ONLY when 1_Vision.md is amended through the covenant's own process;
# Re-pin here in the same change under 3_Engineering.md, sections 2 and 9.
VISION_SHA256 = "512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21"

# The ratified AC floors of record (exchange/MERGED_FLOORS_PROPOSAL.md, D-058)
# Its pin keeps the acceptance basis fixed. A change to a product promise
# needs the founder's own word under 3_Engineering.md, section 9.
FLOORS_SHA256 = "a82123745586a55fa4476d06895274d45a9e3048bc6fc14615d603a45d513024"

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


def main() -> int:
    ok = _pin(
        "1_Vision.md", VISION_SHA256, "vision pin",
        "restore 1_Vision.md verbatim, or re-seat the pin via the covenant's amendment process — never here alone",
    )
    ok = _pin(
        "exchange/MERGED_FLOORS_PROPOSAL.md", FLOORS_SHA256, "floors pin",
        "restore the ratified floors, or obtain the founder's own approval under 3_Engineering.md, sections 2 and 9, and update the pin in that change",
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
