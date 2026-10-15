# `evidence/makers/appeals-2026-10-13/`: maker 4976's record of the appeals, carried under rule 38

*Written by maker 4976 on 2026-10-14, as part of the appeals' landing package. The landing's window copies this file and the fourteen reports into the landing clone.*

**What these files are.** The reports of maker 4976, who built the appeals, for every round from 1 to 13, 5a and 5b among them:
- the first cut, on `claude/appeals-4976` (rounds 1 to 5a);
- the re-cut onto MB-1's doored tip `db89321a7`, as `claude/appeals-recut-4976` (round 5b on);
- round 13's landing package, with the register's round-13 note at `9d049f2f6`.

**A maker's report is a claim, not a check.** It says what the agent that did the work says it did and measured. The checks are under `evidence/doors/appeals-2026-10-13/`.
- Each file is byte-equal (`cmp` exit 0) to the file of the same name that the orchestrating hand saved at `exchange/session-2026-10-11-claude/appeals/` in its session checkout. The window checks each of the fourteen against its pinned sha256 and last line before it copies, and `cmp` after.
- Nothing in them is changed. Each file's own first line says how it was saved.

| file here | who wrote it | round | its tip | what it concerns | sha256 (16 hex) |
|---|---|---|---|---|---|
| `M-APPEALS-report.md` | maker 4976 | 1 | `758fafd42` | the minimal appeals path (ruling 252), first cut | `2027a8acb86da337` |
| `M-APPEALS-4976-round2-report.md` | maker 4976 | 2 | `8a8d15817` | the four blocking cures on doors 5011, 5012 and 5013 | `3727bed052d8bf83` |
| `M-APPEALS-4976-round3-report.md` | maker 4976 | 3 | `d099d4a21` | door 5050's B1 and the second doors' advisories | `2b248decfeacc11e` |
| `M-APPEALS-4976-round4-report.md` | maker 4976 | 4 | `127cf5edf` | doors 5063's and 5064's first reads, of round 3, refused: B1 and B2 | `336481b6aa9a572a` |
| `M-APPEALS-4976-round5a-report.md` | maker 4976 | 5a | `f18b868ee` | `127cf5edf..f18b868ee`, read by doors 5063 and 5064 in their round 3 | `71eebfafb9278eb8` |
| `M-APPEALS-4976-round5b-report.md` | maker 4976 | 5b | `3a45ca946` | the re-cut onto MB-1's `db89321a7` | `683521504cd6f3f4` |
| `M-APPEALS-4976-round6-report.md` | maker 4976 | 6 | `39f4e7ac6` | the advisories of doors 5063 and 5064 on round 5b; journey 1 re-bound again | `ceb3a4379f61438e` |
| `M-APPEALS-4976-round7-report.md` | maker 4976 | 7 | `82fb510fa` | rulings 263 and 261 built: the why-not sentences and the contest form | `46546e46b132cc42` |
| `M-APPEALS-4976-round8-report.md` | maker 4976 | 8 | `f96b80351` | doors 5063's and 5064's round-6 refusals, of round 7, cured: the deflection page | `e17dde229d0596f1` |
| `M-APPEALS-4976-round9-report.md` | maker 4976 | 9 | `3ccfd87c5` | doors 5063's and 5064's round-7 A1s, of round 8: the seal's database fault, the closed card | `c5ba4943c520324a` |
| `M-APPEALS-4976-round10-report.md` | maker 4976 | 10 | `1f069b85a` | doors 5063's and 5064's round-8 A1s, of round 9: the seal's fault logged, the sent-not-seen sentence | `0723eee1b82f34e1` |
| `M-APPEALS-4976-round11-report.md` | maker 4976 | 11 | `051965c62` | the migration re-keyed 0129 to 0132 | `04272474a79008e4` |
| `M-APPEALS-4976-round12-report.md` | maker 4976 | 12 | `edc2b102a` | the merged proof on STAGING-1's probe `d28928c9f` | `9e266ca96abcd47d` |
| `M-APPEALS-4976-round13-report.md` | maker 4976 | 13 | `9d049f2f6` | the landing package and the register's round-13 note | `5af3231f58d8484e` |

**What a reader may conclude, and what not.**
- **Each report is a claim about the branch and its probes as that round left them.** None is a claim about the landing commit.
- **The reports of rounds 1 to 5a concern `claude/appeals-4976`.** The landing does not merge that branch. Round 5b re-cut its work onto MB-1, and the later rounds build on that.
- **The round-11 probe had no 0131,** so its gapless and release tests were red by design there. Round 12's probe had it.
- **The round-12 probe had no MB-1 landing on its base.** The landing's base does: the window merges with MB-1's tip as the merge base there, and checks the result.
- **The round-13 report predates the push and door 5063's round 10.** It says "**Not pushed.**" and "**Doors 5063 and 5064 signed `edc2b102a`. Neither has read this note.**" The hand then pushed the branch at `9d049f2f6`, read back by `ls-remote` at 02:25 IST on 2026-10-14. Door 5063 read the note in its round 10, `evidence/doors/appeals-2026-10-13/DOOR-APPEALS-a-r10-5063.md`: "**Verdict: SAFE.**" The report stands as made.
- **The round-13 report quotes the landing message's attribution trailer.** That address is admitted only under `evidence/`, by the single `_COMMIT_TRAILER` row.
- **Not carried:** maker 4976's reports of rounds 14 to 16, which describe this package's later cuts and the cure at `c51a506d1`; the texts rest on none of them. The cure is described in its own commit message and in the landing message.

**The account name, said plainly.** All fourteen reports carry this machine's account name inside paths, a home-directory path or the session scratchpad's encoded path: one to three occurrences in each, nineteen in all. The person-data guard returns `[]` for it, and the class already exists on main: 287 files under `evidence/` at `89416c7b7` carry it. The hand carries it here as that existing class, unredacted, counted and never printed; whether it stays is the founder's, batch item 11.

**The person-data guard** (`packages.spine.pii.non_fictional_pii`) returned `[]` for thirteen of the fourteen reports. For the round-13 report it returned `['email']`, from the attribution address alone, and `[]` once that address is set aside, as the `_COMMIT_TRAILER` exemption sets it aside. The window asks the same guard of every carried file after the carry is staged, and refuses there if it finds a kind once that address is set aside.
