#!/usr/bin/env python3
"""check_pins.py — the canon-pins gate (Build Phase 1's first testable unit; D-009/D-076).

Real checks only (E3.3): the Vision pin — the one in-repo pin the oracle's
Card guard doesn't already cover — and the presence of the canonical file
set. Workspace gates (tests, typecheck, lint, build) join GATES as D-009
items 2–4 create the surfaces they run against.
"""
from __future__ import annotations
import hashlib, os, sys

# Changes ONLY when 1_Vision.md is amended through the covenant's own process;
# re-seat here in the same act that re-seats the constitution's pin (E4.1).
VISION_SHA256 = "19c6fc0a82a088af9187140b6eb7cd487ab3a40eaf833ab08d9e736ec1838ac0"

CANONICAL = [
    "README.md", "GROUNDWORK.md", "ARCHITECTURE.md", "DECISIONS.md",
    "FORKS.md", "RESEARCH.md", "1_Vision.md", "3_Engineering.md",
]


def main() -> int:
    ok = True
    try:
        h = hashlib.sha256(open("1_Vision.md", "rb").read()).hexdigest()
    except FileNotFoundError:
        print("• vision pin: ✗ 1_Vision.md MISSING")
        ok = False
    else:
        if h == VISION_SHA256:
            print("• vision pin: ✓ intact")
        else:
            print(f"• vision pin: ✗ MISMATCH {h}")
            print("  restore 1_Vision.md verbatim, or re-seat the pin via the covenant's amendment process — never here alone")
            ok = False
    missing = [f for f in CANONICAL if not os.path.exists(f)]
    if missing:
        print(f"• canonical set: ✗ missing {missing}")
        ok = False
    else:
        print("• canonical set: ✓ all present")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
