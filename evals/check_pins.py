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
# D-077; Amendment 1 = v1.20's START MANIFEST, D-078). Founder-amendment-only
# (E19.7 v1.20); re-pinned here in the same act as each written amendment.
# History: bb8b5149… (D-077 seating) → this value (v1.20, D-078).
CONTRACT_SHA256 = "f508e55a2a06fe66c1e952d596c8b0b41b3c5f2bd1d38adbd2064887c0e2b1ba"

# The ratified AC floors of record (exchange/MERGED_FLOORS_PROPOSAL.md, D-058)
# — a START MANIFEST member (v1.20, D-078): the acceptance basis may not
# drift; lowering any floor requires a founder-recorded amendment with
# evidence (the artifact's own law), re-pinned here in that same act.
FLOORS_SHA256 = "7b3892ba160d2e33f5ebed7e05d8e1997b4c594f5b4ba8c45a518cfa64403532"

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
        "the mission contract is founder-amendment-only (E19.7 v1.20); re-pin only with his written amendment (D-077/D-078)",
    ) and ok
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
