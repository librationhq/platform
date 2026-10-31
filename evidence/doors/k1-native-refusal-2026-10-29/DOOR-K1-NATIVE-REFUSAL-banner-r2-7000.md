*Saved verbatim from the report of door 7000 on K1-NATIVE-REFUSAL; nothing below this line is added or removed.*

#7000 DOOR-K1-NATIVE-REFUSAL-banner-r2: the signing door's reading of K1-NATIVE-REFUSAL's second dry package against the record

PACKAGE 030566f13264020a

Worker 7000, a door of the banner vantage, round 2, fresh. I made none of K1-NATIVE-REFUSAL and judged no earlier round of it; I am none of the excluded doors and prechecks, and my folder holds no RETIRED file. The final maker's report, the claim I read, is `M-K1-NATIVE-REFUSAL-prep-r2-6599-report.md` (26,977 bytes, sha256 `c50de52873c91e713629e221fdda7ff1f5675444b41094be98f46c2c2a2c95e9`). Clock: the start file records 2026-10-28T23:49:43Z, so my mandatory stop is 01:19:43Z; every time below is UTC from the system clock.

Notation. `<H>` is the hand's checkout, `<E>` root's ceremony folder for this unit (its clone of main and its dry output), `<W>` the reviews folder and `<S>` my own scratch folder; each is named in words only. Everything I did was read-only on `<H>` and `<E>`, except the transient git locks disclosed under Slips. The ruling-241 instrument is worker 6509's `r241_6509.py` (sha256 `cf5c550abe2d8ae7c71cb66b40abeaf2eeb7c6cc1ab4e4f6592a0aa1c5cb60c3`), run as `python3 -I r241_6509.py <H> 964299d78c11338a511fc40f236834f342b7ef0b --textfile <file> --json <S>/…`. In every result line quoted below I cut only the trailing peak-RSS and seconds fields.

## 0. The package is the one root's dry wrote

| item | measured | command → result |
|---|---|---|
| tip and main on origin | `6a6ca565e0b83b1806337881b7499a62b57e0ef0` and `964299d78c11338a511fc40f236834f342b7ef0b` | `git ls-remote origin refs/heads/claude/k1-prep-6591 refs/heads/main` in `<E>`'s clone → `6a6ca565e0b83b1806337881b7499a62b57e0ef0	refs/heads/claude/k1-prep-6591`, `964299d78c11338a511fc40f236834f342b7ef0b	refs/heads/main` |
| the clone | main, with the landing engine | `git rev-parse HEAD` → `964299d78c11338a511fc40f236834f342b7ef0b` |
| DRY-STAMP | sha256 `96c363280c6c76ca8e36df1088914b529b82a4472bf00ac4d8b4f35dcc76aec2`, as the brief gives; date 2026-10-29, base main, tip `6a6ca565e`, final maker `c50de528…` (the REC save's sha256) | `shasum -a 256` on the stamp |
| the eight texts and the package | each text's sha256 equals its stamp entry; the engine's own `package_digest` over them gives the stamp's package | a read-only import of main's `tools/landing` (bytecode off) → `texts match stamp: True`, `package: 030566f13264020a stamp: 030566f13264020a` |
| the manifest copy | file sha256 `edbf193f7665e51b0a34083fd47afae4f6de67fb13517a4110787807891e33c7`, the tip's blob; the engine's `manifest.load` then `manifest.digest` gives the stamp's field | → `manifest digest: 076209f0873dd72f6452343709dcdce3980594377d2f5614b6aaa884b2c40d77 stamp: 076209f0873dd72f6452343709dcdce3980594377d2f5614b6aaa884b2c40d77` |
| the wrapped banner | the banner's words, each of its 88 lines prefixed `> `, one empty last line; one word differs: the wrapped form writes "ten files" where `banner.txt` writes "10 files", at a line start | a word-level diff after whitespace collapse → one `replace` opcode, `['10']` → `['ten']` |

The superseded package's texts, kept beside it in `<E>`, differ from these only where the second prep commit and the new lane rows move them (a sentence-level diff of the seven text files; section 1 checks each sentence that moved).

## 1. Every sentence against its source (mandate 1)

### What changes, the merge and the numbers (land-msg.txt:17-27, the banner, the log entry)

| claim | measured | command → result |
|---|---|---|
| 9 commits over `7d9185ace`, none a merge | 9, 0 | `git rev-list --count 7d9185ace..6a6ca565e` → `9`; with `--merges` → `0` |
| 9 own commits carry a Co-Authored-By trailer naming Claude Opus 5.5 | 9 of 9; none carries a Landing-Basis trailer | per commit, `grep -c '^Co-Authored-By: Claude Opus 5.5'` → `1` for each of the nine |
| 10 files (3 added, 7 modified), +1,112 −128, each file's figures | equal, file for file | `git diff --shortstat --no-renames 7d9185ace 6a6ca565e` → `10 files changed, 1112 insertions(+), 128 deletions(-)`; `--numstat` and `--name-status` give the ten rows the message lists |
| 2 files change on both sides, 8 land at the tip's blob | `ARCHITECTURE_MAP.md` and `exchange/CHECKER_CHANGES.md` | `comm -12` of the two name lists over `7d9185ace` → those two names |
| the register's 17 lines, no line dropped; it keeps every earlier line | the base register is a byte prefix of the tip's (5,245 bytes appended: one empty line, then the 16-line entry) | read-only Python over `git show` → `base prefix of tip: True appended bytes: 5245` |
| entry 39, after 32 (HARDENER-1 #327) … 38 (LIVING-LOOP-CLOCK #346) | the engine's own `facts.register_number`, run read-only on the clone | → `register_number: 39`, and its landings list `(32, 'HARDENER-1 #327') … (38, 'LIVING-LOOP-CLOCK #346')`, the seven the texts name |
| migration 0133, sha256 `2c073d89dec9578b`, after main's last, 0132 (#339) | equal; main has no 0133; the base and main hold the same migrations | `git show 6a6ca565e:db/migrations/0133_native_refusal_reaches_triage.sql \| shasum -a 256 \| cut -c1-16` → `2c073d89dec9578b`; main's list ends `0132_the_appeal_count_has_an_index.sql`; `git diff --name-only 7d9185ace 964299d78 -- db/migrations \| wc -l` → `0` |
| ENABLE ALWAYS anchor 112, ENABLE ROW LEVEL SECURITY 64 | 112 and 64 over the 133 merged migrations, by the tree's own `strip_comments` and the test's own pattern | → `ALWAYS TRIGGER 112 RLS 64` (see Slips for my first, wrong pattern) |
| of the 14 files `tools/stranger_sources.json` binds, none touched; no sealed path; no capability-ledger row | 14 bound, 0 touched; 12 sealed paths in main's `tools/session.py`, 0 touched; ledger not among the ten | → `bound files: 14`, `touched bound: []`, `sealed 12 touched []`, `ledger touched False` |
| 1 `def test_` in the new module (1 of 1) | 1 | the module's one test is `test_a_native_refusal_is_in_the_queue_while_a_sibling_is_held` |
| the architecture map merges clean and is regenerated | the engine's dry resolved it; at the tip the map regenerates byte-equal | `python3 -I -B tools/archmap.py --check` in a `git archive 6a6ca565e` export (walls excluded) → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `exit=0` |

### The law (land-msg.txt:29-41, the Landing-Basis line, the log entry's Basis)

Each cited line was read on main at `964299d78` with `git show 964299d78:exchange/<file> | sed -n '<line>p'`, and each opens the ruling or rule it is cited for: ruling 64 (exchange/RULINGS_2026-09-24.md:78), ruling 16 (exchange/RULINGS_2026-09-12.md:300), ruling 241 (exchange/RULINGS_2026-10-11.md:29), ruling 13 (exchange/RULINGS_2026-09-12.md:262), ruling 123 (exchange/RULINGS_2026-09-30.md:15), rulings 278, 279, 286, 287 and 290 at `exchange/RULINGS_2026-10-14.md` lines 7, 9, 31, 33 and 43, and rules 36 and 38 at `exchange/STANDING_AUTHORITY.md` lines 143 and 158. Every ruling the message names elsewhere (in its subject line and in door 6436's quoted heading) is one of these. I quote none of them. The glosses are the hand's words and true of what they gloss:
- the basis statement is the hand's short account of ruling 64's chosen option, which I read on main, and it is true of that option;
- ruling 241's gloss: commit `f68d5b4b2`'s message names a ruling-241 run in two docstring phrases of `pipeline.py`;
- ruling 16's new gloss is judged under section 4.

### The doors (land-msg.txt:43-47, the banner, the log entry)

- "4 door reports carried, of the 11 door reports on this unit": the 11 are the ten written doors and prechecks (6423, 6424, 6425, 6430, 6431, 6432, 6434, 6435, 6436, 6595) and this report; the 4 carried are 6430, 6436 and 6595 (records lane) and this report (code lane).
- "1 ending REFUSED and 3 ending SAFE": 6595's last line is `REFUSED`; 6430's and 6436's are `SAFE`; the third SAFE is this report's last line. The engine's `carry.code_lane` refuses a signing report that does not end SAFE, so the count can only land true.
- "6424 and 6431, not carried, end REFUSED and are not quoted": their last lines are `REFUSED`; the other five held door reports end `SAFE`; no word of either is in any text.
- The opening lines quoted for 6430, 6436 and 6595 are each report's own first line under its save header (the engine's `carry.report` heading; containment in the message → `True` for each).
- 6595's one B heading is quoted exactly, and it holds only one (the engine's B-heading pattern over its save → `B: 1`; containment in land-msg and banner → `True`).

### The records: every named report's bytes and digest (land-msg.txt:49, the log entry, the four READMEs)

Measured on the hand's REC saves with `wc -c` and `shasum -a 256` (16 hex shown); "last" is the save's last non-empty line; every K1 save was compared with its unit's FINAL.md (a one-line save header, one empty line, then the FINAL.md bytes → header `True`, body equal `True` for all 15).

| save | bytes | sha256 (16) | last | placed |
|---|---|---|---|---|
| `M-K1-NATIVE-REFUSAL-prep-r2-6599-report.md` | 26,977 | `c50de52873c91e71` | not a verdict word | code lane, final maker |
| `M-K1-NATIVE-REFUSAL-r3-6433-report.md` | 57,517 | `e99ff29796553977` | not a verdict word | records lane |
| `M-K1-NATIVE-REFUSAL-prep-6591-report.md` | 36,259 | `41b9f791a4c4604b` | not a verdict word | records lane |
| `DOOR-K1-NATIVE-REFUSAL-precheck-r2-6430.md` | 20,424 | `060e0a79768ecec2` | SAFE | records lane |
| `DOOR-K1-NATIVE-REFUSAL-bypass-r3-6436.md` | 28,841 | `999b0b3238545d68` | SAFE | records lane |
| `DOOR-K1-NATIVE-REFUSAL-banner-6595.md` | 31,908 | `95dba68c85139f51` | REFUSED | records lane |
| `M-K1-NATIVE-REFUSAL-6415-report.md` | 35,612 | `a24d3561fff10e64` | not a verdict word | held |
| `M-K1-NATIVE-REFUSAL-r2-6429-report.md` | 48,066 | `2a2dec2f5ae29073` | not a verdict word | held |
| `DOOR-K1-NATIVE-REFUSAL-precheck-6423.md` | 20,611 | `c9f164fd80a25abc` | SAFE | held |
| `DOOR-K1-NATIVE-REFUSAL-ordinary-6424.md` | 29,263 | `53394565c043d800` | REFUSED | held |
| `DOOR-K1-NATIVE-REFUSAL-bypass-6425.md` | 30,512 | `211bdf4129b1fcb4` | SAFE | held |
| `DOOR-K1-NATIVE-REFUSAL-ordinary-r2-6431.md` | 27,925 | `4e5fbd3cd1ecfbfc` | REFUSED | held |
| `DOOR-K1-NATIVE-REFUSAL-bypass-r2-6432.md` | 23,595 | `9d103b43b6487914` | SAFE | held |
| `DOOR-K1-NATIVE-REFUSAL-precheck-r3-6434.md` | 23,048 | `03bcc5b32b2b389d` | SAFE | held |
| `DOOR-K1-NATIVE-REFUSAL-ordinary-r3-6435.md` | 36,857 | `eb85b57687caf66a` | SAFE | held |
| `INV-NATIVE-REFUSAL-CONTINUATION-5519.md` | 24,023 | `a37a630a2a0334af` | — | earlier candidate, named in a manifest comment |
| `M-NATIVE-REFUSAL-PRODUCER-5523.md` | 6,556 | `50b49a5821246830` | — | earlier candidate, named in a manifest comment |
| `DOOR-NATIVE-REFUSAL-PRODUCER-5549.md` | 24,552 | `73c12061b170d5a9` | — | earlier candidate, named in a manifest comment |

- Every lane pin and the final maker equal the saves: the five `sha256` values in `[records].lane` equal the table, and the stamp's `final_maker` is the 6599 save's digest.
- The carried bytes, reproduced with the engine's own `carry.report` and `carry.carried_bytes` at main: 6433 → `subs 2`, `carried 57676 4346f5235b7a09cf`, original `e99ff29796553977`; 6591, 6430, 6436, 6595 and 6599 → `subs 0`, carried at their saved bytes and digests. These equal every README row (bytes, digest, round, verdict cell), and the message's "1 carried record … (2 substitutions in all …)".
- "This commit carries 4 files" (the signing report, the final maker's, two READMEs), "5 reports, 3 door and 2 maker or investigator, of the unit's other 14", "1 pull request", "9 … not carried": all equal my counts (section 5). The five lane reports total 175,108 carried bytes, under the 400,000-byte threshold.
- The three earlier-candidate saves each contain their unit's `REPORT.md` whole (`contains REPORT.md whole: True` ×3).

### The held reports, each with its reason (no words of any held report are quoted)

Measured on each held report's carried bytes: the ruling-241 screen in file mode (NEW count, and only the names of the corpus files a hit sits in), the tree's person-data guard with the trailer address removed as `carry.guard` removes it, and a count of home locations written with a leading tilde.

| held report | the hand's reason, by class | measured | true as worded |
|---|---|---|---|
| 6415 | a screen run shared with a rulings file | NEW 1, in `exchange/PRESUMED_RULINGS.md`; guard pass; tilde 0 | yes |
| 6429 | a screen run shared with a rulings file | NEW 1, in `exchange/PRESUMED_RULINGS.md`; guard pass; tilde 0 | yes |
| 6423 | a screen run shared with a rulings file | NEW 1, in a founder rulings file (`FOUNDER-RULINGS-A26-A27-SPEED.md`); guard pass; tilde 0 | yes |
| 6424 | the guard reads a string as a telephone number | NEW 0; guard `['phone']`; tilde 0 | yes |
| 6425 | a screen run shared with a rulings file | NEW 1, in `exchange/RULINGS_2026-09-15.md`; guard pass; tilde 0 | yes |
| 6431 | a screen run shared with a rulings file | NEW 1, in `exchange/PRESUMED_RULINGS.md` and `exchange/RULINGS_2026-09-30.md`; guard pass; tilde 0 | yes |
| 6432 | screen matches, a tilde home location, a guard string | NEW 2; guard `['phone']`; tilde 1 | yes |
| 6434 | a screen run shared with a rulings file | NEW 1, in a founder rulings file (`FOUNDER-RULINGS-A23-A25-CAPACITY.md`); guard pass; tilde 0 | yes |
| 6435 | working-folder locations written with a leading tilde | NEW 0; guard pass; tilde 4 (two under the working folder, two with the folder elided) | yes |

The lane's six reports (five lane rows and the final maker) measure NEW 0 and guard pass, with no tilde location and no home path left after carry, so the manifest comment that the lane names exactly the clean reports holds. Result lines: 6433 `FAILING HITS: 16 | by class: {'PRIOR': 16} | T1 0 T2 16 | messages 0`; 6591 `FAILING HITS: 12 | by class: {'PRIOR': 12} | T1 0 T2 12 | messages 0`; 6430 `FAILING HITS: 4 | by class: {'PRIOR': 4} | T1 0 T2 4 | messages 0`; 6436 `FAILING HITS: 8 | by class: {'PRIOR': 8} | T1 0 T2 8 | messages 0`; 6595 `FAILING HITS: 18 | by class: {'PRIOR': 18} | T1 0 T2 18 | messages 0`; 6599 `FAILING HITS: 8 | by class: {'PRIOR': 8} | T1 0 T2 8 | messages 0`.

### The advisories the manifest decides (land-msg.txt:51-81)

- 30 rows, counted from the manifest's `[[decisions]]` tables: 6 quote their door's heading (6430's one row with two headings, 6436's five rows) and 24 name ids only. The 24 belong to the seven held doors (6423: 2, 6424: 4, 6425: 3, 6431: 5, 6432: 6, 6434: 1, 6435: 3). Each of the seven quoted headings is in the message exactly (containment → `[True, True]` for 6430 and `[True, True, True, True, True]` for 6436).
- Every advisory id of the nine earlier doors is decided, and no row decides an id its door does not hold (a scan of each FINAL.md for advisory bullets: 6423 A1-A2, 6424 A1-A4, 6425 A1-A7, 6430 A1-A2, 6431 A1-A5, 6432 A1-A6, 6434 A1-A5, 6435 A1-A3, 6436 A1-A5).
- The facts the dispositions rest on, re-measured where they could move: both prep commits change only the manifest and the register (`git diff --stat e8747f4fd 6a6ca565e` → `2 files changed, 313 insertions(+)`), so "this prep changes no code" and "no test" hold; the triage tests `test_triage.py` and `test_triage_exits.py` are not among the ten files; the entry's collision bullet says the key is moved, not copied; its Revert bullet keeps the squash-commit form and the present tense door 6431 accepted; its refusal bullet keeps the maker's recorded durations; maker 6433's report records runs of both acceptance modules (`grep -c -E "Ran 1 test|Ran 10 tests"` → `17`). The two dispositions that 6595's B1 found false are judged under section 4.

### What it is, what it does not do, what does not change (the `[substance]` fields, land-msg.txt:3-15 and :83)

- The provider's new reader looks only at a `stop_reason` in the stream's deltas and maps `refusal` to `Abstained(cause="refusal")`; model text still goes through `json.loads` (the provider diff's added lines).
- Migration 0133 re-states the view with one more OR arm on `refused`: a staged `understand.abstained` whose cause is `refusal`, whose actor type is `ai_run`, whose actor ref equals its own `ai_run_id` (not null), on a step u1 to u8. It keeps `OWNER TO spine_console_owner` and the report-presence `WHERE EXISTS`, and the migration never names the table of runs (`grep -c -i ai_runs` → `0`), which is what "the view trusts the step's own self-consistent record" says.
- The witness binds its fake on `127.0.0.1`, drives `provider.make_anthropic_call`, opens a second connection, and sets `card_landing_seconds` to 60 and `first_progress_seconds` to 25 against the fake's 45-second hold.
- The added lines of `packages/spine/understand/` hold no observer and no new `understand.*` literal (a scan → `0` and none).
- The lint diff adds one key under a comment and removes nothing. The apply harness gains `probe_0133_native_refusal_reaches_triage()`, defined once and called once (`grep -c` → `2`, the definition and line 2615's call). The two test files' numstat rows are `13 0` and `341 0`, so no existing assertion is removed or edited.
- At this depth every `[substance]` sentence is true of the tip's code. Its behaviour under load is the doors' and the gate's (A7).

## 2. The ruling-241 screen of the texts that enter main (mandate 2)

Every run exited 0 and printed `corpus: rulings blobs 18 founder files 11 normalized chars 1366929 distinct windows 1293038`. Result lines, verbatim but for the two cut fields:

| text | result line | NEW |
|---|---|---|
| land-msg.txt | `FAILING HITS: 15 \| by class: {'PRIOR': 15} \| T1 0 T2 15 \| messages 0` | 0 |
| banner.txt | `FAILING HITS: 5 \| by class: {'PRIOR': 5} \| T1 0 T2 5 \| messages 0` | 0 |
| banner-wrapped.txt | `FAILING HITS: 3 \| by class: {'PRIOR': 3} \| T1 0 T2 3 \| messages 0` | 0 |
| log-entry.txt | `FAILING HITS: 6 \| by class: {'PRIOR': 6} \| T1 0 T2 6 \| messages 0` | 0 |
| README-doors.md | `FAILING HITS: 6 \| by class: {'PRIOR': 6} \| T1 0 T2 6 \| messages 0` | 0 |
| README-makers.md | `FAILING HITS: 5 \| by class: {'PRIOR': 5} \| T1 0 T2 5 \| messages 0` | 0 |
| README-records-1-doors.md | `FAILING HITS: 4 \| by class: {'PRIOR': 4} \| T1 0 T2 4 \| messages 0` | 0 |
| README-records-1-makers.md | `FAILING HITS: 4 \| by class: {'PRIOR': 4} \| T1 0 T2 4 \| messages 0` | 0 |
| the manifest copy (lands at the tip's blob) | `FAILING HITS: 7 \| by class: {'PRIOR': 7} \| T1 0 T2 7 \| messages 0` | 0 |
| the register's appended lines (lands with the merge) | `FAILING HITS: 1 \| by class: {'PRIOR': 1} \| T1 0 T2 1 \| messages 0` | 0 |

- Counts per class: PRIOR only, 56 rows in all; no NEW, SEALED, BASE, ATTRIBUTION or BRANCH-MESSAGE row.
- R241-CITE: no text needed the citation class to reach NEW 0. The instrument's pattern (`r241_6509.py:110`) accepts only a whole span that is a ruling number with a parenthesised `.md` path and line, so prose cannot pass as a citation.
- Private references: a scan of the eight texts and the manifest for a home path, a tilde path, the reviews, worktrees or ceremony folders, a temporary or scratch path, or the account's name finds 0 lines in each. The only address is the trailer's `noreply` one, in land-msg.txt.
- The engine's guard shapes (the tree's person-data guard with the trailer removed, receipt-shaped runs, digest-claim lines, the account name, how many home redactions) → `guard pass | receipt-shaped 0 | digest-claim line False | account name False | redactions 0` for all nine files.

## 3. The typed manifest fields (mandate 3)

- `[unit].title`: true of the code (section 1) and of the entry's own Why bullet.
- `[basis].statement`: the hand's summary of ruling 64's selected option, true of it; it screens PRIOR only.
- `[[basis.cites]]` what: 64's and 241's glosses are true as worded; 16's new gloss is true (section 4).
- `[[decisions]]` dispositions: true of the record (section 1), the two re-worded rows included (section 4).
- `not_carried` why: all nine true as worded (section 1).
- `[substance]`: `what_it_is`, `what_it_does_not_do` and `what_does_not_change` are true of the tip's code; `checker_moves` is true of the lint, the probe and the appended entry; `merge_note` is true over main `964299d78`; `revert` is true, its reason being the entry's own recorded L6 refusal.

## 4. Door 6595's findings, each judged at its root (mandate 4)

Read: 6595's FINAL.md, which is the REC save `DOOR-K1-NATIVE-REFUSAL-banner-6595.md` under its header (body equal `True`), and root's decisions entry 2026-10-28T23:14Z, with its 22:33Z and 23:49Z neighbours.

- **6595's B1, cured at its root.** The cure commit re-words both dispositions. Door 6431's A5 row (manifest :206) and door 6436's A4 row (manifest :290) now name the heading's number and date and the one sentence under the heading. My sweep of the whole manifest found three sentences that speak of the entry's appended form as a whole: `grep -n -i -E "entry|draft|as its doors read|as the doors read|appended|byte for byte|unchanged"` → :13, :51, :109, :111, :114, :158, :170, :188, :194, :206, :224, :230, :254, :290. The three are :111, :206 and :290. Each names all three differences, and the measurement finds those three and no other: the appended entry against maker 6433's `REGISTER-ENTRY-DRAFT.md` (5,110 bytes) → `differing (1-based): [1, 3]`. Line 1 differs at the number and the date only. Line 3 differs in its second sentence only; its first and third sentences are unchanged (the cure's own diff shows one changed line in the register). The other lines are about one part of the entry (its collision note, squash form, durations) or about the draft before the prep, and are true. In the texts, the only sentences about the appended form are the `checker_moves` bullet (land-msg.txt:15, the banner, the log entry, README-doors.md) and the two rows (land-msg.txt:66, :80). They carry the same words.
- **6595's A1, cured.** The gloss now names makers 6429 and 6433. Each ran `evals/check_landing.py` at the head of its own branch: 6429's report records the run at `6e4e99602`, the head of `claude/k1-native-refusal-6429` (`git branch -a --contains 6e4e99602` → that branch), and 6433's records it at `e8747f4fd` (`grep -c check_landing` → 6 and 6). The other two makers' reports record no run (6415 → 0, 6591 → 0), and the gloss no longer reads as every maker. The quotation marks are the field rule's device, since a digit run may stand only inside a quotation. The quoted words are verbatim in 6595's carried report, so the quotation has a source (A6).
- **6595's A3, cured.** Line 3 now says the number 39 and the date were filled in when the entry was written into the branch, and that the number stays provisional until the landing note numbers it. The heading carries 39 in the engine's provisional form and the date 2026-10-29, the IST date of `443460a06`, the commit that wrote the entry (`git log --date=iso-local` → `2026-10-29 03:29:22 +0530`). The sentence is true as filled, and no placeholder is left in the entry (`grep -c -E "\bNN\b|YYYY"` on the appended lines → `0`). Its "by the hand" is A2.
- **Root's advisories.**
  - 6595's A2, the Doors bullet, still holds no supported falsehood (A1).
  - 6595's A4, units 5213 and 5215, still makes no clause or count false (A4, section 5).
  - 6595's A5, the records part's file count, is true as qualified (A3).
  - 6595's A6, the depth of the substance reading: I re-read at the same depth (A7).
- **6595's refusal is carried and presented truthfully.** The texts list it among the carried reports of records part 1, marked REFUSED, with its one B heading quoted exactly. The door count includes it ("1 ending REFUSED"). The log entry's refusal sentence is true of it (one carried refusal with a B heading, quoted). No text calls it set aside, overruled or withdrawn. Its cure is the commit `6a6ca565e` the texts name as the tip. This report, the signing door's, carried in the code lane, is the check that judges the cure. No generated sentence says in so many words that the refusal was cured (A5).

## 5. The population, measured (mandate 5)

- Method: every folder of `<W>` whose markdown names K1 or the native refusal (`grep -l -i -E "K1-NATIVE-REFUSAL|K1 NATIVE|native[- ]refusal|NATIVE_REFUSAL"`, then `grep -l -E "\bK1\b"`), read by each brief's first line and each folder's files, with RETIRED files noted.
- **On this unit, by subject (16 reports):**
  - makers 6415, 6429 and 6433;
  - prep makers 6591 and 6599;
  - prechecks 6423, 6430 and 6434;
  - doors 6424, 6425, 6431, 6432, 6435 and 6436;
  - banner door 6595;
  - this report.

  The first 15 are saved in REC, each byte-equal to its FINAL.md under the header. Each is carried, held and named, or the final maker. Root's measure of 15 saves equals mine, and this report makes 16 once root saves it.
- **No report:** unit 6590, the first K1 prep registration. Its RETIRED file says it was registered and never started; its folder holds no report.
- **Later units:** the units numbered above 6599 whose markdown mentions K1 (6616 to 6983), and the two newer units 7001 and 7600, are each about another subject; none is about this unit.
- **CI reviews:** none. `gh pr list --repo librationhq/platform --state all --search "head:claude/k1"` → `[]`, and the same by `K1-NATIVE-REFUSAL in:title` → `[]`.
- **The texts' counts equal mine:**
  - "the 11 door reports on this unit": over the door and precheck reports on the unit, this signing report included (10 written + 1);
  - "4 door reports carried": 6430, 6436, 6595 and this report;
  - "the unit's other 14": over all 16 reports on the unit, less this report and the final maker's; 5 in the lane and 9 held.
- **The earlier candidate (5519, 5523, 5549):** each holds a REPORT.md, saved whole in REC under the earlier candidate's name the manifest comment gives, outside the glob `*-K1-NATIVE-REFUSAL-*`. The comment's clause is true as worded. No typed field and no generated count includes them, as root's ruling of 22:18Z says.
- **Units 5213 and 5215** (an earlier AC5 native-provider-refusal candidate): they hold report files (5213 `REPORT.md` in three rounds; 5215 per-round `REPORT.md`, `REPORT.json` and `FINAL-TEXT.md`). REC holds no save of any of them: no REC file name carries either number, and no REC file contains the opening 400 bytes of any of their report files (`REPORT.md`, `REPORT.json`, `FINAL-TEXT.md`). The manifest names neither. Root's ruling makes them not this unit's, and no text claims the three named units are the only earlier ones, so no clause and no count is false (A4).
- **Cross-unit investigators** whose reports cover K1 among many units: planner 6347, and 6508, 6509 and 6512 on the twenty READY units. 6508 is saved under the engine's name. None is a report on this unit in the sense the counts use, and 6512's own inventory counts K1's reports without itself. No count in the texts is over them (A4).
- **Verdict:** no report on this unit is unsaved, and none is unnamed.

## 6. My own sweep of counts and universals (mandate 6)

Measured over the whole population, this report and every later save included.
- **Held as worded, in the texts:**
  - the commit, file, line and trailer counts of section 1;
  - "8 branch-side files", "2 files are resolved by one rule each", "2 row(s) the unit added kept" (the engine's assertion; the map's numstat is `4 2`);
  - "17 lines … no line dropped", "keeps every earlier line as written: the unit only appends";
  - "every one on main at this landing's base", "of the 14 files … it touches none", "1 `def test_` … (1 of the module's 1)";
  - "no sealed path, no stranger-source binding and no capability-ledger row", "no existing test assertion is removed or edited";
  - "one key", "one live probe … called once", "the unit's one entry", "the one sentence under the heading that names them";
  - "every budget that could resolve that sibling set beyond the reads" (as the witness sets them);
  - "4 door reports carried, of the 11", "1 ending REFUSED and 3 ending SAFE" (the third SAFE is this report's last line, which the engine requires);
  - "the unit's other 14", "5 reports, 3 door and 2 maker or investigator", "9 … not carried", "4 files", "1 pull request", "1 carried record … 2 substitutions in all";
  - "6 rows … 24 rows", "each door's report being held" (all 24 rows are held doors');
  - "Each carried file is the hand's saved bytes", "each named in the landing message with the hand's reason";
  - "every ruling it cites with its line", "every refusal it carries that holds a `**B<n>.` heading" (one carried refusal, its one heading quoted).
- **Held as worded, in the manifest's typed fields and comments:**
  - "Every save opens with the line …" (all 15 K1 saves, header `True`);
  - the lane "names the reports whose text the … screen finds clean …" (the lane is exactly the clean set, section 1);
  - "each with its own reason" (nine reasons, each true);
  - the dispositions' "both modules", "every budget", "no code", "no test", "unchanged but for …" (section 4);
  - `what_it_does_not_do`'s "no observation seam", "no legacy path", "no final pipeline event";
  - the merge note's "two files change on both sides";
  - "Not this unit's: the reports of workers 5519, 5523 and 5549 …".
- **Held, as of the landing by construction:** every count of door reports on this unit is over the reports written before the code pull request. The CI door's review of that pull request is necessarily written after these texts (A8).
- **Held only under a reading the text gives in the same clause:** "part 1, 5 files (3 door, 2 maker or investigator: …)", whose parenthesis says the five are the reports (A3).
- **Failed as worded:** none found.

## 7. The prep commits (mandate 7)

- `git diff --stat 443460a06 6a6ca565e` → `exchange/CHECKER_CHANGES.md | 2 +-`, `tools/landing/manifests/k1-native-refusal.toml | 16 +++++++++-------`, `2 files changed, 10 insertions(+), 8 deletions(-)`: the cure commit changes only the manifest and the entry. Its parent is `443460a06` and nothing is amended (`git log` → `6a6ca565e… 443460a06…`).
- `git diff --stat e8747f4fd 6a6ca565e` → `2 files changed, 313 insertions(+)`: over the doored head, the two prep commits add the manifest (296 lines) and the register's 17 lines.
- The register's 17 added lines are one empty line, then the entry; the hunk starts after the merge base's last line. The register at `e8747f4fd` equals the base's (`register at e8747f4fd == base: True`), and the base's register is a byte prefix of the tip's (`True`), so the register is append-only over `7d9185ace`.
- The entry against `REGISTER-ENTRY-DRAFT.md` of worker 6433, line by line → `entry lines 17 draft lines 17`, `differing (1-based): [1, 3]`. That is root's measure, and rule R1f as extended twice (decisions entries 22:33Z and 23:14Z).
- `archmap --check` at the tip → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `exit=0` (section 1).
- **The entry's every sentence, judged against the unit's code:**
  - the key's place, shape and comment are in `test_migrations.py`: `"0133": ["CREATE OR REPLACE VIEW"],` after `"0131": [],`, with two comment mentions of 0133 (`grep` → 3 added lines naming 0133);
  - the view's new arm reads as the Why bullet says (section 1);
  - the probe has one trusted case and five untrusted cases (actor type, actor ref, missing run id, a step outside u1 to u8, another cause), a reportless card, and column, grant and reader-role checks; it is called once, beside the 0113 block;
  - the collision list's places exist: the file name, header line 1, the INSERT's `VALUES ('0133'`, the key and its two comment mentions, and the probe's name, docstring, five messages (four failure messages and the result line, each naming 0133) and one call;
  - the fixture card ids containing the digits 0133 are ids;
  - the recorded runs, durations and sabotage results are the maker's own records, which the round-3 doors read;
  - line 3 is true as filled (section 4; its "by the hand" is A2); the Doors bullet is A1.

## 8. This report's own screen (mandate 8)

The result line for these bytes, the guard result and the private-reference scan are recorded in COMPLETION.json. The instrument and command are those of section 2, with this file as `--textfile`; run on these exact bytes before they were frozen, it printed `FAILING HITS: 12 | by class: {'PRIOR': 12} | T1 0 T2 12 | messages 0` (NEW 0). This report names no home path and no path into the reviews folder, root's ceremony folder or the temporary directory. It quotes no ruling text and no words of a held report.

## Slips, disclosed

- **Git's transient locks.** At about 23:50Z I ran `git status --short` once in `<H>` and once in `<E>`'s clone, and at 00:07:59Z `git status --short --ignored` in that clone. In `<E>` this changed the clone's `.git` directory's modification time; no file in it changed, and its `index` keeps its earlier time. In `<H>`, the worktree's git directory shows a time of 23:52:43Z, and I cannot tell whether that was my command or another writer's; its `index` is unchanged since 2026-10-25. Nothing else in `<H>` or `<E>` is newer than my start file (a `find -newer`, walled paths pruned).
- **The first export lacked three walls.** My first `git archive` of the tip into `<S>` excluded only `sheets`, the founder lane and the sealed lane; it lacked the `crucible/ANSWERS*`, `*DOSSIER*` and `.env*` exclusions. In it I listed only the top-level names and read only `tools/archmap.py` (a `grep` for its check flag). I then removed the whole export without opening anything else, and re-exported with every wall excluded by pathspec. Every later step used the second export.
- **A wrong anchor pattern, caught.** My first anchor count used the bare words `ENABLE ALWAYS` and printed 113. The test's own pattern (`ENABLE\s+ALWAYS\s+TRIGGER`, case-insensitive) gives 112, the figure the texts state, and that is the figure I report.
- **A first guard run without the trailer step.** It printed `['email']` for four reports, because I had not removed the trailer address as `carry.guard` does. Re-run the engine's way, those four pass.
- **A `cd` in a command chain, and pipes.** Several read-only commands began with a `cd` into a checkout, followed by `&&`. Each only read, or wrote in `<S>`. Several outputs were piped through `head`, `cut` or `sed`, which hides an exit status; where an exit status mattered (the export, every screen, archmap) I printed it directly.
- **Harmless shell errors.** An `echo` of a line of equals signs that zsh rejected, and two `grep` patterns over the complexity limit, re-done in Python. None changed a result.

## BLOCKING

**None.**

## Advisory

- **A1. The register entry's Doors bullet (byte-equal to the doored draft under R1f) states, as a rule, that two fresh doors read the landing head and that their verdicts travel with the landing; for this landing the round-3 ordinary door 6435 is held, and no text states its verdict.**
  - Both round-3 doors (6435 ordinary, 6436 bypass under ruling 64(b)) read `e8747f4fd`. The tip adds only the manifest and the entry over it, and this door reads those.
  - 6436's verdict travels: it is carried and quoted. 6435's is named only as not carried; its last line is `SAFE`.
  - It is framed as a rule ("as a rule"), and R1f forbids editing the entry, so I hold it to be no supported falsehood.
  - A later register entry or the hand's own record could state 6435's verdict.
- **A2. Line 3 says the number and the date "were filled in by the hand when it wrote the entry into the branch".**
  - The typing was done by prep makers under root's rule R1f: maker 6591 filled the heading, and maker 6599 filled line 3's 39.
  - This is true in the campaign's sense that the hand carries the entry and assigns its number and date. A stricter reading would name the makers.
  - The date is the IST date of the commit that wrote the entry, as the sentence says.
- **A3. "part 1, 5 files (3 door, 2 maker or investigator: …)" counts the part's reports; that pull request also adds its two `README-records-1-*.md` files, while "This commit carries 4 files" in the same paragraph counts the code lane's two READMEs.**
  - The parenthesis says what the five are, so the clause is true as qualified.
  - The form is the engine's, already on main: `git log -1 --format=%B` of `964299d78` (#346) and of `e8f0f0e6b` (#345) holds `part 1, 3 files (1 door, 2 maker or investigator` and `part 1, 19 files (9 door, 10 maker or investigator`. Root has sent it to the engine follow-up, and I agree it belongs there.
- **A4. Two kinds of report touch K1 without being this unit's, and no text names them.**
  - Units 5213 and 5215 (an earlier AC5 native-provider-refusal candidate) hold report files that are saved in REC under no name I could find.
  - Cross-unit investigators 6347, 6508, 6509 and 6512 cover K1 among many units; 6508 is saved under the engine's name.
  - Under root's ruling neither kind is this unit's report, and no clause or count claims otherwise.
  - Whether 5213's and 5215's reports should be saved for a complete record is root's call.
- **A5. No generated text says in words that 6595's refusal was cured.**
  - The record holds the cure in three places: the tip commit `6a6ca565e`, the re-worded dispositions and `checker_moves` bullet, and this signing report in the code lane.
  - The texts present the refusal as carried and REFUSED, never as set aside, which is truthful.
  - The manifest has no `[[decisions]]` rows for 6595's advisories. The message's heading says only which advisories the manifest decides, so nothing is false.
  - An engine row type for a carried banner refusal and its cure would let the landing message say it.
- **A6. Two quoted strings may puzzle a reader, though each is exact.**
  - 6595's own heading, as the texts quote it, opens "6595 DOOR-ENGINE-banner". Root's decisions entry of 23:49Z records that 6595's brief gave it an engine heading.
  - The ruling-16 gloss puts "makers 6429 and 6433" in quotation marks, the field rule's device; the words stand in 6595's carried report.
- **A7. The behavioural claims rest on the makers' recorded runs and on doors 6435 and 6436.**
  - I read the code at diff level: the provider reader, the view arm, the probe and the witness's budgets.
  - The behavioural claims are early delivery under a held sibling and the sabotage reds. I ran no test: the mandate names none, and the gate's oracle judges the merged tree.
- **A8. Counts are as of the code landing.**
  - The CI door's review of the code pull request will be a door report on this unit, written after these texts by construction.
  - Every engine landing shares this.
- **A9. Two lesser forms, neither in this commit's text.**
  - The first prep commit's message (`443460a06`) still says the entry differs from its draft only in its heading. It is a branch message, and the landing's one squash commit carries the generated message instead. Maker 6599 disclosed it.
  - The records lane's 6433 report keeps two `<HOME>`-rooted worktree locations, the one form ruling 287 sets for carry.
- **A10. The final maker's witness 1 labels a character count as bytes.**
  - Its result lines give `added bytes 5225` and `entry bytes 5224` for the register's addition.
  - Measured, the addition is 5,245 bytes and 5,225 characters (`len` of the bytes and of the decoded text), since the entry holds multibyte characters.
  - The carried report is a claim, kept as written, and no generated text repeats the figure. A later maker's script could count bytes.

## Could not verify

- I did not run the engine's `check` or `dry`, because `dry` writes in root's ceremony folder. I reproduced instead the package digest, the manifest digest, the register number, the carried bytes and README rows, the anchors, the numstat and the screens, each by a read-only measurement above.
- The pipeline's concurrency behaviour (the early seal and triage while a sibling is held) I read at the diff level and did not run.
- Whether the guard's two `phone` returns, on 6424 and 6432, are false matches. I did not open the matched strings.
- That root's `run` will carry this report's saved bytes unchanged. The texts' placeholders (`__SIGNING_NAME__` and the rest) take this report's name, round 2 and heading only at `run`, so my heading's words enter main without a package digest over them. I screened them as part of this report.
- Whether the 23:52:43Z change in the hand checkout's worktree git directory was mine (Slips).

SAFE
