# `evidence/makers/ac10-2026-10-13/`: maker 5021's record of AC-10, carried under rule 38

*Written by maker 5021 on 2026-10-13, as part of AC-10's landing package. The landing's window copies this file and the seven reports into the landing clone.*

**What these files are.** The reports of maker 5021, who built AC-10 on `claude/ac10-crash-5021`, for rounds 3 to 9:
- **round 3:** door 5075's round-2 B1 cured, in its own heading: “B1. The resend guarantees 0129 claims for `spine_app` have an undisclosed bypass through `spine.event_staging`. Measured: `spine_app` can resend a row twice, the first time unsealed.” (`DOOR-AC10-b-r2-5075.md:134`), with the loop and the exact witnesses;
- **round 4:** the record corrected from both round-3 doors, and the narrowed per-row catch;
- **round 5:** the refusals known by constraint name, and a foreign refusal counted on its row;
- **round 6:** the migration re-keyed from 0129 to 0130 after HARDENER-1 took 0129 on main, and the scratch merge that proved it;
- **round 7:** the entry-33 lines on the branch, and the landing package's first cut;
- **round 8:** the package's second cut: its basis, these carried records, and the window's GitHub-origin refusal;
- **round 9:** the cure of door 5074's round-7 refusal, the resolver's and the anchor's tightening for door 5075's round 7, the third cut's texts, and two dated register lines on the branch at `dd03c699c`.

**A maker's report is a claim, not a check.** It says what the agent that did the work says it did and measured. The checks are under `evidence/doors/ac10-2026-10-13/`.
- Each file is byte-equal (`cmp` exit 0) to the file of the same name that the orchestrating hand saved at `exchange/session-2026-10-11-claude/floors/` in its session checkout. The window checks each against its pinned sha256 and `cmp` before it stages it.
- Nothing in them is changed. Each file's own first line says how it was saved.

| file here | who wrote it | what it concerns | sha256 (16 hex) |
|---|---|---|---|
| `M-AC10-5021-round3-report.md` | maker 5021 | `e4717859e..b53f41209` | `d783737dfc0edbe7` |
| `M-AC10-5021-round4-report.md` | maker 5021 | `b53f41209..f2ae64dbd` | `50574a1aae5b0424` |
| `M-AC10-5021-round5-report.md` | maker 5021 | `f2ae64dbd..b999170f4` | `3632c7204fc35ca6` |
| `M-AC10-5021-round6-report.md` | maker 5021 | the re-key `b999170f4..77b93485c`, and the merge probe `d7e6c0bd2` | `d20dec9e05588f01` |
| `M-AC10-5021-round7-report.md` | maker 5021 | `436acf0de` (comment only), and the landing package's first cut | `a59862d2b5842e07` |
| `M-AC10-5021-round8-report.md` | maker 5021 | the landing package's second cut | `af462546aa077192` |
| `M-AC10-5021-round9-report.md` | maker 5021 | the landing package's third cut, and `dd03c699c` | `93fe5a8d20537086` |

**What a reader may conclude, and what not.**
- **Each report is a claim about the branch and the package as that round left them.** None is a claim about the landing commit.
- **The reports of rounds 7 to 9 describe packages this landing does not use as written.** Each later round changed the package, and the next report says what moved. Door 5074's round 7 (`DOOR-AC10-a-r7-5074.md:171`) refused, in its own heading: “B1. The landing window's origin check is not the hand's decision, and as built it admits a non-GitHub remote.”
- **The round-6 runs were on a probe merge with main at `659efeedd`.** The landing's base is later; the window makes the merge again there and checks it.
- **Not carried:** the maker's reports of rounds 1 and 2, and those of rounds 10 to 15, 13b, 14b, 15b and 15c among them (the package's fourth to ninth cuts). They are in the hand's records at `exchange/session-2026-10-11-claude/floors/`, files not on main.
- **The round-7 report quotes the landing message's attribution trailer.** That address is admitted only under `evidence/`, by the single `_COMMIT_TRAILER` row.

**The account name, said plainly.** All seven reports carry this machine's account name inside paths: a home-directory path, or the session scratchpad's encoded path. That is one or two occurrences in each, eleven in all. Door 5074's round-1 report under `evidence/doors/ac10-2026-10-13/` carries it once. The person-data guard returns `[]` for it, and the class already exists on main: door 5120 counted 288 files under `evidence/` at `659efeedd` that carry it (`DOOR-AC10-banner-5120.md:212`, carried under `evidence/doors/ac10-2026-10-13/`). The hand carries it here as that existing class, unredacted. RULINGS-1's README did not say so; this one does.

**The person-data guard** (`packages.spine.pii.non_fictional_pii`) returned `[]` for six of the seven reports. For the round-7 report it returned `['email']`, from the attribution address alone (one occurrence), and `[]` once that address is set aside, as the `_COMMIT_TRAILER` exemption sets it aside. The window stages every carried file and then asks the same guard of each; if one returns anything once that address is set aside, it refuses before READY.
