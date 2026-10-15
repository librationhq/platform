# `evidence/doors/appeals-2026-10-13/`: the doors on the appeals, carried under rule 38

*Written by maker 4976 on 2026-10-14, as part of the appeals' landing package. The landing's window copies this file and the twenty-nine reports into the landing clone. Under rule 38, as door 5120 applied it to AC-10, a landing carries every report its texts quote or whose verdict they state; here that is every door report on this unit.*

**What these files are.** The twenty-seven door reports on the appeals (ruling 252) that the orchestrating hand saved at `exchange/session-2026-10-11-claude/appeals/`, the banner door's refused first read of this package (door 5123), and the banner door's report that signed the cured package. Maker 4976 built the unit on `claude/appeals-4976` (rounds 1 to 5a), then re-cut it onto MB-1's doored tip `db89321a7` as `claude/appeals-recut-4976` (round 5b on). That branch's tip, `c51a506d1`, lands:
- the appeal organ `packages/spine/appeal.py` and its routes in `api/app.py` and `api/console_api.py`;
- the contest form, an un-anchored appeal's own page and the §5.8 deflection page on MB-1's receipt door, `api/receipt_door.py`;
- migration `0132_the_appeal_count_has_an_index.sql`;
- the witness `test_appeals.py`, journey 1's ⑦ and ⑧, and the checker moves recorded in register entries 32 and 33, read together as entry 36.

An ordinary door and a bypass door read rounds 1 to 12. A ruling-123 door read every round that moved the stranger-source contract: rounds 1 and 2 (doors 5013 and 5051), and rounds 5b to 7 (door 5064, which read with ruling 123 in its charge from round 5b on). Door 5063 alone read round 13's note. Each report is a **check**, made by an agent that built none of what it judged.
- Each file is byte-equal (`cmp` exit 0) to the file of the same name that the orchestrating hand saved at `exchange/session-2026-10-11-claude/appeals/` in its session checkout, the signing banner door's at the path the window was given. The window checks each of the twenty-eight fixed files against its pinned sha256 and last line before it copies, and `cmp` after.
- Nothing in them is changed. Each file's own first line says how it was saved; two are restorations, named below.

| file here | door | its round | the unit's round | what it read | last line | sha256 (16 hex) |
|---|---|---|---|---|---|---|
| `DOOR-APPEALS-a-ordinary.md` | 5011, ordinary | first read | 1 | `claude/appeals-4976` at `758fafd42` | REFUSED | `a6a13cb96d86da08` |
| `DOOR-APPEALS-b-64b.md` | 5012, ruling 64(b) | first read | 1 | the same | REFUSED | `5828745ae8e08724` |
| `DOOR-APPEALS-c-ruling123.md` | 5013, ruling 123 | first read | 1 | the re-binding in `758fafd42` | SAFE | `8758ff873b520767` |
| `DOOR-APPEALS-a-r2-5049.md` | 5049, ordinary | first read | 2 | `758fafd42..8a8d15817` | SAFE | `596533a8a1c5f844` |
| `DOOR-APPEALS-b-r2-5050.md` | 5050, ruling 64(b) | first read | 1 and 2 | `a2eed0dfb..8a8d15817` | REFUSED | `56afdb928aa04af3` |
| `DOOR-APPEALS-c-r2-ruling123-5051.md` | 5051, ruling 123 | first read | 2 | the re-binding in `8a8d15817` | SAFE | `f076aec2877d8e12` |
| `DOOR-APPEALS-a-over-round3-5063-RESTORED.md` | 5063, ordinary | 1 (restored by the hand) | 3 | `8a8d15817..d099d4a21` | REFUSED | `039231a9ceeeb91a` |
| `DOOR-APPEALS-b-r3-refused-5064.md` | 5064, ruling 64(b) | 1 (restored by the hand) | 3 | `8a8d15817..d099d4a21` | REFUSED | `ddb64d62b688a8b3` |
| `DOOR-APPEALS-a-r2-5063.md` | 5063, ordinary | 2 | 4 | `d099d4a21..127cf5edf` | SAFE | `75f75c06821fd2ab` |
| `DOOR-APPEALS-b-r2-5064.md` | 5064, ruling 64(b) | 2 | 4 | the same | SAFE | `d8b50bdb15a52eb7` |
| `DOOR-APPEALS-a-r3-5063.md` | 5063, ordinary | 3 | 5a | `127cf5edf..f18b868ee` | SAFE | `1ae809bb633856b1` |
| `DOOR-APPEALS-b-r3-5064.md` | 5064, ruling 64(b) | 3 | 5a | the same | SAFE | `b064568d13061f77` |
| `DOOR-APPEALS-a-r4-5063.md` | 5063, ordinary | 4 | 5b, the re-cut onto MB-1 | `db89321a7..3a45ca946` | SAFE | `676ede6f35487613` |
| `DOOR-APPEALS-b-r4-5064.md` | 5064, rulings 64(b) and 123 | 4 | 5b | the same | SAFE | `00d12bfeedf15739` |
| `DOOR-APPEALS-a-r5-5063.md` | 5063, ordinary | 5 | 6 | `3a45ca946..39f4e7ac6` | SAFE | `9668aa07db67fed7` |
| `DOOR-APPEALS-b-r5-5064.md` | 5064, rulings 64(b) and 123 | 5 | 6 | the same | SAFE | `da3c2660d8d4b04b` |
| `DOOR-APPEALS-a-r6-5063.md` | 5063, ordinary | 6 | 7 | `39f4e7ac6..82fb510fa` | REFUSED | `e01b36496cb14eb9` |
| `DOOR-APPEALS-b-r6-5064.md` | 5064, rulings 64(b) and 123 | 6 | 7 | the same | REFUSED | `9a682235f190596f` |
| `DOOR-APPEALS-a-r7-5063.md` | 5063, ordinary | 7 | 8 | `82fb510fa..f96b80351` | SAFE | `5d2b94e40cc5555e` |
| `DOOR-APPEALS-b-r7-5064.md` | 5064, rulings 64(b) and 123 | 7 | 8 | the same | SAFE | `12d9f2d9c920a4d2` |
| `DOOR-APPEALS-a-r8-5063.md` | 5063, ordinary | 8 | 9 | `f96b80351..3ccfd87c5` | SAFE | `0d7be2305684c218` |
| `DOOR-APPEALS-b-r8-5064.md` | 5064, rulings 64(b) and 123 | 8 | 9 | the same | SAFE | `9aa9832bccab4246` |
| `DOOR-APPEALS-a-r9-read-5063.md` | 5063, ordinary | 9, the read before the run word | 10 to 12 | `3ccfd87c5..edc2b102a` and the merged probe `d28928c9f` | No verdict yet. I am waiting for the run word. | `fa616cc3f75f7ac2` |
| `DOOR-APPEALS-b-r9-read-5064.md` | 5064, rulings 64(b) and 123 | 9, the read before the run word | 10 to 12 | the same | Awaiting the hand's word `run`. | `ad65786e9dcafa86` |
| `DOOR-APPEALS-a-r9-5063.md` | 5063, ordinary | 9 | 10 to 12 | the same, with its module runs | SAFE | `50c292d3f0631482` |
| `DOOR-APPEALS-b-r9-5064.md` | 5064, rulings 64(b) and 123 | 9 | 10 to 12 | the same, with its module runs | SAFE | `dc84b6057a4f9e12` |
| `DOOR-APPEALS-a-r10-5063.md` | 5063, ordinary | 10 | 13 (the register's round-13 note) | `edc2b102a..9d049f2f6` | SAFE | `79508dc8d6f0bd9f` |
| `DOOR-APPEALS-banner-5123.md` | 5123, the banner door | first read | the landing package, as maker 4976's round 14 left it | the texts, the window and the carry, before the window | REFUSED | `61c623d6b30b6728` |
| `DOOR-APPEALS-banner-r4-5123.md` | the banner door | after the cure | the landing package as it lands: the window's pinned texts at the branch's tip | this landing's banner, message, entry and package | SAFE | `48ae8c36bceeac8e` |

**The refusals, as history.** Eight of these reports end REFUSED:
- door 5011 on round 1, on four blocking findings;
- door 5012 on round 1, whose B1 is "This door's judgment was not delivered.";
- door 5050 on rounds 1 and 2;
- doors 5063 and 5064 on round 3, each on two blocking findings;
- doors 5063 and 5064 on round 7, each on one;
- door 5123, the banner door, on the landing package as round 14 left it, on two blocking findings.

Each was answered in a later round. The landing message quotes every refusal from its own file here.

**The two restorations.** `DOOR-APPEALS-a-over-round3-5063-RESTORED.md` and `DOOR-APPEALS-b-r3-refused-5064.md` are doors 5063's and 5064's first reads, of the unit's round 3. Each was first saved under the name that the same door's later round 3, over round 5a, also took, and that later save overwrote it. The hand restored each from the door's own transcript, and each file's first line says so. `DOOR-APPEALS-a-r3-5063.md` and `DOOR-APPEALS-b-r3-5064.md` are those later reads, both SAFE.

**Two reads carry no verdict.** `DOOR-APPEALS-a-r9-read-5063.md` and `DOOR-APPEALS-b-r9-read-5064.md` are the doors' round-9 reads, made before the hand's run word. Each ends saying it waits for that word. Their verdicts are the round-9 files.

**Door 5064 signed the re-bindings under ruling 123.** In its round-9 words: "**RULING 123: NO.** The bound files the unit moves are journeys 1 and 5 alone, each at the bytes door 5063 signed (`754072608…`, `01591afc…`)." Both round-9 reports, and door 5063's round 10, record their blocking findings as "**None.**"

**What a reader may conclude, and what not.**
- **These are checks on the maker's branches, on a merge probe and on the package, not on the landing commit.** Door 5063's round 10 read `9d049f2f6`'s one added note, the register's round-13 note. The tip, `c51a506d1`, adds after it the cure of the one red the first gate met (`test_notice_templates`; an alias in `packages/spine/api/app.py`). The round-9 reports read `edc2b102a` and the probe `d28928c9f`: main `659efeedd` with AC-10 and STAGING-1 merged (`86aa496fb`), then the appeals at `051965c62`. MB-1, R-1 and the rulings file were not on that probe's base. The banner doors read the package's texts and window.
- **What the landing carries.** MB-1 lands before this as its own commit, so the landing merges the tip with MB-1's tip `db89321a7` as the merge base and carries the 27 files the appeals changed after it. Six of MB-1's files that the appeals changed further take the appeals' side without a conflict: `app.py`, `receipt_door.py`, `test_disposition_preflight.py`, journey 1, `test_member_door.py` and `ReportPage.tsx`. `ARCHITECTURE_MAP.md` (then regenerated) and `tools/stranger_sources.json` conflict and are resolved by one rule. `exchange/CHECKER_CHANGES.md` conflicts when main's register holds lines after MB-1's, and merges clean when it holds none; either way it must equal main's register whole, then the appeals' addition. Two more files changed on both sides merge clean, `test_damper.py` and `test_human_act_actor.py`. Every other branch-side file lands with the tip's git blob. Round 9 judged the same rule on the probe, whose merge base was `a2eed0dfb`.
- **The capability ledger.** Door 5063's round 9 measured `test_capability_ledger` red on the probe, on MB-1's row alone (its A2). The window refuses unless MB-1's rows are on the landing's base and the module is green on its merged tree.
- **Door 5063's round-10 advisories** are left as named, and the landing message says how. A1: that those six files take the appeals' side without a conflict is, on the real main, "a guarded prediction, not yet a measurement" until MB-1 lands. A2: "Six files take the appeals' side, not five." A3: "A conflicted tree's id depends on how the tip is spelled."
- **Each door lists what it could not verify, and that stands as written.**
- A door's verdict covers what it read. It is never a verdict on the landing commit. The gate and CI judge that.

**The account name, said plainly.** Two of these reports, door 5013's and door 5051's, carry this machine's account name once each, inside a path. The person-data guard returns `[]` for it, and the class already exists on main: 287 files under `evidence/` at `89416c7b7` carry it. The hand carries it here as that existing class, unredacted, counted and never printed; whether it stays is the founder's, batch item 11.

**The person-data guard** (`packages.spine.pii.non_fictional_pii`) returned `[]` for each of the twenty-eight fixed door files before they were copied, with or without the `_COMMIT_TRAILER` exemption. The window asks the same guard of every carried file, the signing banner door's included, after the carry is staged. If it finds a kind once that exemption's single address is set aside, the window refuses there; the clone then holds the merge and the carry, as it does after any refusal past the merge, and is discarded.
