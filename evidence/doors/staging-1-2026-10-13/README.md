# `evidence/doors/staging-1-2026-10-13/`: the doors on STAGING-1, carried under rule 38

*Written by maker 5100 on 2026-10-13 and last re-cut on 2026-10-14, in maker round 10, as part of STAGING-1's landing package. The landing's window copies this file and the ten reports into the landing clone. The landing carries the code doors' reports of door rounds 4 and 5, banner door 5121's three reports, records door 5135's report, the CI door's review of pull request #333 and the fresh banner door's report; the code doors' reports of door rounds 1 to 3 that its words quote are in the hand's checkout, and the register entry this landing carries records their verdicts.*

**What these files are.** Door reports on STAGING-1, every staged event kept by the schema. Maker 5100 built it on branch `claude/staging1-5100`:
- migration `0131_a_staged_event_is_kept.sql`: one function, `spine.a_staged_event_is_kept()`, and two ENABLE ALWAYS triggers on `spine.event_staging`, `staging_rows_are_kept` and `staging_never_truncated`;
- the witness `test_staging_kept.py`, the new class in `test_schema_immutability.py` and the apply harness's named probe;
- seven owner-run test cleanups re-shaped, which had deleted staged rows;
- the checker moves recorded in register entry 34, which was written as 32.

Ordinary door 5101, and door 5102 (rulings 64(b), 89, 235 and 123), read every door round. These are their reports of door rounds 4 and 5; banner door 5121's reports of its three door rounds; records door 5135's report on pull request #333 and the CI door's review of it; and the report of the fresh banner door that read the landing texts. Each report is a **check**, made by an agent that built none of what it judged.
- Each file is byte-equal (`cmp` exit 0) to the file of the same name that the orchestrating hand saved at `exchange/session-2026-10-11-claude/` in its session checkout. The window checks that before it stages the file.
- Nothing in them is changed. Each file's own first line says how it was saved.

| file here | door | what it judged | last line | sha256 (16 hex) |
|---|---|---|---|---|
| `DOOR-STAGING1-a-r4-5101.md` | ordinary door 5101, door round 4 | the re-key `bbdc90fe2..593176d83`, and the merge probe `23b1b72d9` (AC-10's probe `d7e6c0bd2` merged with `593176d83`) | SAFE | `7de934a8bea0dc25` |
| `DOOR-STAGING1-b-r4-5102.md` | door 5102 (rulings 64(b), 89, 235 and 123), door round 4 | the same | SAFE | `73d4bbe4fa85dceb` |
| `DOOR-STAGING1-a-r5-5101.md` | ordinary door 5101, door round 5 | the citations by symbol, `593176d83..fcffe8192`, and the merge probe `86aa496fb` | SAFE | `861e6b3c995f8e73` |
| `DOOR-STAGING1-b-r5-5102.md` | door 5102, door round 5 | the same | SAFE | `15d43d572264e779` |
| `DOOR-STAGING1-banner-5121.md` | banner door 5121, door round 1 | the landing package, as maker 5100's round 7 left it | REFUSED | `d0079647565fd567` |
| `DOOR-STAGING1-banner-r2-5121.md` | banner door 5121, door round 2 | the landing package, as maker 5100's round 8 left it | SAFE | `b3b78e5529862e17` |
| `DOOR-STAGING1-banner-r3-5121.md` | banner door 5121, door round 3 | the landing package, as maker 5100's round 9 left it | SAFE | `f7453db093467a6e` |
| `DOOR-STAGING1-records-5135.md` | records door 5135 | pull request #333, head `2bf521dfe` on base `4de20a160`: the landing package, as maker 5100's round 9 left it, gated and committed | REFUSED | `5462ba75e69ae96d` |
| `DOOR-CI-333-libration-door.md` | the CI door, libration-door, its review of pull request #333 (state APPROVED) | the same pull request's diff | RECORDS SAFE | `722d9153852bf5b0` |
| `DOOR-STAGING1-banner-5140.md` | the fresh banner door ruling 237 calls for after door 5121's round 1 and records door 5135 | the landing package, as maker 5100's round 10 left it | SAFE | `bcf192316a63a203` |

**Door 5102 signed ruling 123 in both door rounds.** In its own words, door round 4: "RULING 123: `[]`"; door round 5: "RULING 123: `[]` — round 6's 4 files, the unit's 14 files and the probe against AC-10's probe (14 files) each intersect the 14 bound files in nothing." All four code-door reports of door rounds 4 and 5 record their blocking findings as "**None.**"

**What a reader may conclude, and what not.**
- **The code doors' reports are checks on the maker's branch and on its merge with main as the probes stood, not on the landing commit.** The branch was read at `593176d83` and `fcffe8192`. The merge probes were `23b1b72d9` and `86aa496fb`, both on AC-10's probe `d7e6c0bd2` (main `659efeedd` merged with AC-10's `77b93485c`).
- **What the landing carries.** Every branch-side file lands with the tip's git blob, except the files main changed too. `exchange/CHECKER_CHANGES.md` and `packages/spine/tests/test_migrations.py` are resolved by one rule, both sides whole and main's first, with one ENABLE ALWAYS assertion kept; `ARCHITECTURE_MAP.md` is regenerated; `db/apply_harness.py` merges clean, and its change over main equals the branch's. Door rounds 4 and 5 judged that resolution on the probes.
- **The code doors' reports of door rounds 1 to 3 are not carried.** Their reports are at `exchange/session-2026-10-11-claude/` in the hand's checkout. One of them refused, door 5102 in door round 1: "**B1. The witness for the one admitted write does not measure its claim: a sabotage that narrows the whole-row comparison stays green in every witness.**" The landing message quotes the same heading and door 5102's door-round-2 verdict; the register entry this landing carries records the verdicts of door rounds 1 to 3.
- **The doors of the texts.** Banner door 5121, door round 1, REFUSED, `DOOR-STAGING1-banner-5121.md`: "**B1. The message says FOLD-ROLE-1's file is "a file not on main", and it is on main.**" and "**B2. The log entry says ruling 262 commits the closure of all four open ceilings, but its three closures reach only two of them.**" Its door rounds 2 and 3 ended SAFE. Pull request #333, the round-9 cut, was gated GREEN (the gate's capture is not carried; records door 5135's report quotes its result line) and approved by the CI door; records door 5135 REFUSED it, `DOOR-STAGING1-records-5135.md`: "**B1. The banner retells door 5102's round-1 refusal in the hand's words, with its scope changed, instead of copying it.**" The hand closed it the same day. The fresh banner door read the round-10 cut.
- **Each door lists what it could not verify, and that stands as written.**
- **Advisories:** door 5101's door-round-4 A1 to A4 and door-round-5 A1 and A2; door 5102's door-round-4 and door-round-5 A1; banner door 5121's advisories of its three door rounds; records door 5135's A1 to A11; and the CI door's R1 to R8. The landing message says which were taken, which left and which answered.
- A door's verdict covers what it read. It is never a verdict on the landing commit. The gate and CI judge that.

**The person-data guard** (`packages.spine.pii.non_fictional_pii`) returned `[]` for each of the nine fixed reports before they were copied, with or without the `_COMMIT_TRAILER` exemption. The window asks the same guard of the fresh banner door's report. It refuses to stage one that returns anything once that exemption's single address is set aside.
