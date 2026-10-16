*Saved verbatim by Codex at 2026-10-16 13:10:34 IST; independent worker5174 round2 static review.*

STATIC PREPARATION REVIEW CLEAR.

The corrected source addresses the prior P1 finding: `NEW/candidate/tools/door.py::call_harness` applies the same compiled sensitive-marker expression to `result`, `subtype`, `stop_reason` and `error_code`. Sensitive status values are omitted. Both fictional marker shapes from the new tests pass V1’s identifier check and match the corrected suppression expression. This establishes the source-level correction; runtime confirmation remains owed. The prior finding and report remain unchanged.

Independently verified:

- All nine original and eleven round-2 artifact entries match their recorded hashes and sizes.
- Both BASE source objects and snapshots match.
- Both patches exactly represent their respective snapshot differences.
- Production AST outside the nonzero diagnostic branch remains identical to BASE.
- All 58 BASE methods and all 69 V1 methods remain unchanged by AST; corrected total is 71.
- The two added behavioral methods cover two marker shapes across three status fields, checking retained safe reasons, exit 2 and four output destinations.
- Both red controls contain the intended production snapshot and corrected tests.

Frozen identities:

- BASE: `fafca3cf05ba1b347f7acb46300c9fe9c4bc96e5`
- Full patch SHA256: `c515f31377ff0272bbc8382f620eca1d796d1834ca475722832bab2e371ec19b`
- Correction patch SHA256: `bab4620c60dc87f4689abebd1d06c87df12d9b9df7395bb57ec7650b1b0f7892`
- Manifest SHA256: `d0b577cc11dd4a9743b6a465cdfcd916941bf5c77eda130bad40ea8916d4dc46`
- Register draft SHA256: `67a0b0172bd5f9467d2e8075dc729d65edb3f5e0cf891997f716f8a2daf9f0b3`

Static inspection supports preserved exit/verdict separation, cap handling, stderr priority, current-token exclusion, safe-reason extraction, fallback and rendering controls. The register records the original defect, corrected boundary, coupled history-preserving reversal and owed final-base, heading, reviews and runtime evidence.

I built none of the candidate and made no writes. All runtime remains UNRUN. Suppression is heuristic and does not prove arbitrary secrets or person-data absent; no broader publication allowance is assumed. This is neither final landing approval nor the separate ruling-64(b) bypass review.
