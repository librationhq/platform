#!/usr/bin/env python3
"""check_pins.py — the canon-pins gate (Build Phase 1's first testable unit; D-009/D-076).

Real checks only (E3.3): the Vision pin, the §19 mission-contract pin
(E19.1/E19.7 — the campaign's agent-unwritable anchor, D-077), and the
presence of the canonical file set. Workspace gates (tests, typecheck, lint,
build) join GATES as D-009 items 2–4 create the surfaces they run against.
"""
from __future__ import annotations
import hashlib, os, sys

# Changes ONLY when 1_Vision.md is amended through the covenant's own process;
# re-seat here in the same act that re-seats the constitution's pin (E4.1).
VISION_SHA256 = "19c6fc0a82a088af9187140b6eb7cd487ab3a40eaf833ab08d9e736ec1838ac0"

# The §19 campaign mission contract (CAMPAIGN_CONTRACT.md, seated 2026-07-31,
# D-077). Agent-unwritable while the campaign runs (E19.7); re-pin ONLY on
# the founder's written amendment, in the same act.
CONTRACT_SHA256 = "bb8b514901b12a4bd33cb5002df6d4a863f2bac134f42d28ec63f7c7f095c0b9"

CANONICAL = [
    "README.md", "GROUNDWORK.md", "GROUNDWORK_VERIFICATION.md",
    "ARCHITECTURE.md", "DECISIONS.md", "FORKS.md", "RESEARCH.md",
    "1_Vision.md", "3_Engineering.md", "CAMPAIGN_CONTRACT.md",
    "fix_plan.md",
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
        "CAMPAIGN_CONTRACT.md", CONTRACT_SHA256, "contract pin",
        "the mission contract is agent-unwritable (E19.7); re-pin only on the founder's written amendment (D-077)",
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
