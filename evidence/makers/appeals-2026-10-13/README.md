# `evidence/makers/appeals-2026-10-13/`: maker 4976's record of the appeals, carried under rule 38

*Written by maker 4976 on 2026-10-14, as part of the appeals' landing package; re-pinned by maker 4976 in rounds 16 and 18, on 2026-10-15 and 2026-10-16; package text updated by maker 5161 on 2026-10-16. The landing's window copies this file and the fourteen reports into the landing clone.*

**What these files are.** The reports of maker 4976, who built the appeals, for every round from 1 to 13, 5a and 5b among them:
- the first cut, on `claude/appeals-4976` (rounds 1 to 5a);
- the re-cut onto MB-1's doored tip `db89321a7`, as `claude/appeals-recut-4976` (round 5b on);
- round 13's landing package, with the register's round-13 note at `9d049f2f6`.

**A maker's report is a claim, not a check.** It says what the agent that did the work says it did and measured. The checks are under `evidence/doors/appeals-2026-10-13/`.
- Each file is byte-equal (`cmp` exit 0) to the file of the same name that the orchestrating hand saved at `exchange/session-2026-10-11-claude/appeals/` in its session checkout. The window checks each of the fourteen against its pinned sha256 and last line before it copies, and `cmp` after.
- Nothing in them is changed by the carry. Each file's own first line says how it was saved, and each first line now ends with the sentence that discloses the hand's one substitution under ruling 287 (below).

| file here | who wrote it | round | its tip | what it concerns | sha256 (16 hex) |
|---|---|---|---|---|---|
| `M-APPEALS-report.md` | maker 4976 | 1 | `758fafd42` | the minimal appeals path (ruling 252), first cut | `9d3bbb3404a8aa4c` |
| `M-APPEALS-4976-round2-report.md` | maker 4976 | 2 | `8a8d15817` | after round 1's doors: 5011, REFUSED; 5012, REFUSED; 5013, SAFE | `83921bdcb56a8e2f` |
| `M-APPEALS-4976-round3-report.md` | maker 4976 | 3 | `d099d4a21` | door 5050's B1 and the second doors' advisories | `601f07e46cfbee90` |
| `M-APPEALS-4976-round4-report.md` | maker 4976 | 4 | `127cf5edf` | after doors 5063's and 5064's first reads, of round 3, each "**Verdict: REFUSED, on two blocking findings.**" | `d14ae77854bf5ccf` |
| `M-APPEALS-4976-round5a-report.md` | maker 4976 | 5a | `f18b868ee` | `127cf5edf..f18b868ee`, read by doors 5063 and 5064 in their round 3 | `f6fd720b107f7d37` |
| `M-APPEALS-4976-round5b-report.md` | maker 4976 | 5b | `3a45ca946` | the re-cut onto MB-1's `db89321a7` | `a61d71ef3c5f75b8` |
| `M-APPEALS-4976-round6-report.md` | maker 4976 | 6 | `39f4e7ac6` | the advisories of doors 5063 and 5064 on round 5b; journey 1 re-bound again | `c222e696e78c2564` |
| `M-APPEALS-4976-round7-report.md` | maker 4976 | 7 | `82fb510fa` | rulings 263 and 261 built: the why-not sentences and the contest form | `b0a98a91ab2eb37b` |
| `M-APPEALS-4976-round8-report.md` | maker 4976 | 8 | `f96b80351` | doors 5063's and 5064's round-6 refusals, of round 7, cured: the deflection page | `f0da2e6b2ad9deac` |
| `M-APPEALS-4976-round9-report.md` | maker 4976 | 9 | `3ccfd87c5` | doors 5063's and 5064's round-7 A1s, of round 8: the seal's database fault, the closed card | `73bd90a4ae178326` |
| `M-APPEALS-4976-round10-report.md` | maker 4976 | 10 | `1f069b85a` | doors 5063's and 5064's round-8 A1s, of round 9: the seal's fault logged, the sent-not-seen sentence | `055deec7d32c711a` |
| `M-APPEALS-4976-round11-report.md` | maker 4976 | 11 | `051965c62` | the migration re-keyed 0129 to 0132 | `0d8cdd638849c0eb` |
| `M-APPEALS-4976-round12-report.md` | maker 4976 | 12 | `edc2b102a` | the merged proof on STAGING-1's probe `d28928c9f` | `46bef13f62a3a3a7` |
| `M-APPEALS-4976-round13-report.md` | maker 4976 | 13 | `9d049f2f6` | the landing package and the register's round-13 note | `c14a3fbe5f4322d4` |

**What a reader may conclude, and what not.**
- **Each report is a claim about the branch and its probes as that round left them.** None is a claim about the landing commit.
- **The reports of rounds 1 to 5a concern `claude/appeals-4976`.** The landing does not merge that branch. Round 5b re-cut its work onto MB-1, and the later rounds build on that.
- **The round-11 probe had no 0131,** so its gapless and release tests were red by design there. Round 12's probe had it.
- **The round-12 probe had no MB-1 landing on its base.** The landing's base does: the window merges with MB-1's tip as the merge base there, and checks the result.
- **The round-13 report predates the push and door 5063's round 10.** It says "**Not pushed.**" and "**Doors 5063 and 5064 signed `edc2b102a`. Neither has read this note.**" The hand then pushed the branch at `9d049f2f6`, read back by `ls-remote` at 02:25 IST on 2026-10-14. Door 5063 read the note in its round 10, `evidence/doors/appeals-2026-10-13/DOOR-APPEALS-a-r10-5063.md`: "**Verdict: SAFE.**" The report stands as made.
- **The round-13 report quotes the landing message's attribution trailer.** That address is admitted only under `evidence/`, by the single `_COMMIT_TRAILER` row.
- **Not carried:** maker 4976's reports of rounds 14 to 18, which describe this package's later cuts and the cures at `c51a506d1` and `dcfb9c51b`; the texts rest on none of them. The cure is described in its own commit message and in the landing message.

**The account name, said plainly.** All fourteen reports held this machine's account name inside paths, a home-directory path or the session scratchpad's encoded path: one to three occurrences in each, nineteen in all. The founder's ruling 287 (`exchange/RULINGS_2026-10-14.md:33`) answered batch item 11: redact it mechanically at carry. On 2026-10-15 the orchestrating hand applied that one substitution to all fourteen: the account's home path and its dash-encoded spelling are replaced by `<HOME>`, and each file's first line now ends with a sentence that says so. With door 5013's and door 5051's reports under `evidence/doors/appeals-2026-10-13/`, that is sixteen carried files and 21 occurrences. The pre-substitution bytes are kept in the hand's session scratchpad, not in this repository. Counted and never printed, the name occurs 0 times in the carried files. The person-data guard's answer did not move: `[]` for thirteen of the reports before and after, and for the round-13 report the attribution address alone, as below.

**The person-data guard** (`packages.spine.pii.non_fictional_pii`) returned `[]` for thirteen of the fourteen reports. For the round-13 report it returned `['email']`, from the attribution address alone, and `[]` once that address is set aside, as the `_COMMIT_TRAILER` exemption sets it aside. The window asks the same guard of every carried file after the carry is staged, and refuses there if it finds a kind once that address is set aside.
