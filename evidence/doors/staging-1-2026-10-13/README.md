# `evidence/doors/staging-1-2026-10-13/`: the doors on STAGING-1, carried under rule 38

*Written by maker 5100 on 2026-10-13, as part of STAGING-1's landing package. The landing's window copies this file and the five reports into the landing clone. The landing carries the reports of door rounds 4 and 5 and the banner door's; the reports of door rounds 1 to 3 that its words quote are in the hand's checkout, and the register entry this landing carries records their verdicts.*

**What these files are.** Door reports on STAGING-1, every staged event kept by the schema. Maker 5100 built it on branch `claude/staging1-5100`:
- migration `0131_a_staged_event_is_kept.sql`: one function, `spine.a_staged_event_is_kept()`, and two ENABLE ALWAYS triggers on `spine.event_staging`, `staging_rows_are_kept` and `staging_never_truncated`;
- the witness `test_staging_kept.py`, the new class in `test_schema_immutability.py` and the apply harness's named probe;
- seven owner-run test cleanups re-shaped, which had deleted staged rows;
- the checker moves recorded in register entry 34, which was written as 32.

Ordinary door 5101, and door 5102 (rulings 64(b), 89, 235 and 123), read every door round. These are their reports of door rounds 4 and 5, and the report of the banner door that read the landing texts. Each report is a **check**, made by an agent that built none of what it judged.
- Each file is byte-equal (`cmp` exit 0) to the file of the same name that the orchestrating hand saved at `exchange/session-2026-10-11-claude/` in its session checkout. The window checks that before it stages the file.
- Nothing in them is changed. Each file's own first line says how it was saved.

| file here | door | what it judged | last line | sha256 (16 hex) |
|---|---|---|---|---|
| `DOOR-STAGING1-a-r4-5101.md` | ordinary door 5101, door round 4 | the re-key `bbdc90fe2..593176d83`, and the merge probe `23b1b72d9` (AC-10's probe `d7e6c0bd2` merged with `593176d83`) | SAFE | `7de934a8bea0dc25` |
| `DOOR-STAGING1-b-r4-5102.md` | door 5102 (rulings 64(b), 89, 235 and 123), door round 4 | the same | SAFE | `73d4bbe4fa85dceb` |
| `DOOR-STAGING1-a-r5-5101.md` | ordinary door 5101, door round 5 | the citations by symbol, `593176d83..fcffe8192`, and the merge probe `86aa496fb` | SAFE | `861e6b3c995f8e73` |
| `DOOR-STAGING1-b-r5-5102.md` | door 5102, door round 5 | the same | SAFE | `15d43d572264e779` |
| `DOOR-STAGING1-banner-r3-5121.md` | the banner door | the landing texts, before the window; its own first lines name what it read | SAFE | `644a0b62f1a8357a` |

**Door 5102 signed ruling 123 in both door rounds.** In its own words, door round 4: "RULING 123: `[]`"; door round 5: "RULING 123: `[]` — round 6's 4 files, the unit's 14 files and the probe against AC-10's probe (14 files) each intersect the 14 bound files in nothing." All four door-round reports record their blocking findings as "**None.**"

**What a reader may conclude, and what not.**
- **These are checks on the maker's branch and on its merge with main as the probes stood, not on the landing commit.** The branch was read at `593176d83` and `fcffe8192`. The merge probes were `23b1b72d9` and `86aa496fb`, both on AC-10's probe `d7e6c0bd2` (main `659efeedd` merged with AC-10's `77b93485c`).
- **What the landing carries.** Every branch-side file lands with the tip's git blob, except the files main changed too. `exchange/CHECKER_CHANGES.md` and `packages/spine/tests/test_migrations.py` are resolved by one rule, both sides whole and main's first, with one ENABLE ALWAYS assertion kept; `ARCHITECTURE_MAP.md` is regenerated; `db/apply_harness.py` merges clean, and its change over main equals the branch's. Door rounds 4 and 5 judged that resolution on the probes.
- **The doors of door rounds 1 to 3 are not carried.** Their reports are at `exchange/session-2026-10-11-claude/` in the hand's checkout. One of them refused: door 5102 in door round 1, on its B1. The landing message quotes that refusal's heading and door 5102's door-round-2 verdict; the register entry this landing carries records the verdicts of door rounds 1 to 3.
- **Each door lists what it could not verify, and that stands as written.**
- **Advisories, none blocking:** door 5101's door-round-4 A1 to A4 and door-round-5 A1 and A2, and door 5102's door-round-4 and door-round-5 A1. The landing message says which were taken, which left and which answered.
- A door's verdict covers what it read. It is never a verdict on the landing commit. The gate and CI judge that.

**The person-data guard** (`packages.spine.pii.non_fictional_pii`) returned `[]` for each of the four door-round files before they were copied, with or without the `_COMMIT_TRAILER` exemption. The window asks the same guard of the banner door's report. It refuses to stage one that returns anything once that exemption's single address is set aside.
