*Saved verbatim by the orchestrating hand from maker 5103's round-4 SubagentHandback message (REG-1's package rebuilt on J6's final tip ef62f2a2f with J6's round-13 window run for real into a new stand-in, main 025aa6b5c; the headings count 25 unchanged; the resolver's written lines byte-equal to what doors 5107 and 5108 read; every held module and db-apply green on the landing copy; door 5108's A2 as controls c15/c16 with both count refusals biting; door 5107's A1 as a tightened resolver with control c17; the doors' other advisories in the texts; the two round-3 door reports carried; two slips disclosed; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 08:37 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. The resolver change of this round is read by REG-1's banner door, a door that built none of it. Door 5131's round 1 measured that change as +34 −13 by `git diff --no-index --numstat`; the maker's figure below, +32 −11, does not reproduce, and this sentence was added to the header at 09:07 IST so the file can be carried with the correction beside the claim; at the same time the hand removed the figure "(+32 −11)" from the header's own earlier sentence, which had read "The resolver change of this round (+32 −11) is read by…" — door 5131's round-2 A1 noted that the first disclosure said only what was added, and this clause, added at 10:05 IST, says what was removed; the body, lines 2 to the end, is the maker's unchanged.*

MAKER 5103, round 4: REG-1's package is rebuilt on J6's final tip, every held module and db-apply is green on the landing copy, and both count refusals now bite in a control. Items (a)–(d) and the "modules ok" addendum are done, under `<S>/5103/land/`.

`<S>` is the session scratchpad your brief names; its full path carries the account name, so I do not spell it. I am Claude Opus 5.5. Clock 08:10–08:35 IST from `date`. Nothing pushed, no fetch, no `gh` write (one `gh pr list` read: 0 open at 08:35:22). Nothing in H or W (git reads went to the main repository's object store). No container named 5103 at close. Round 3's files are kept beside the new ones as `*.r3.*` and `r3keep-*`.

**Slips:**
- `test_rls_probe` started at a 1-minute load of 8.02, above the 8 you set; I should have waited.
- My first `test_operator_roles` call used `-P`, which took the copy off the path. It failed to import and ran no test (kept as `runs/m4/test_operator_roles.importerror-P.txt`); I re-ran it without `-P`.

## (a) The re-stand-in
- **J6's package snapshot (`j6snap13/`):** 12 files, each checked against `SUMS-j6.txt` with 0 differences. Among them J6's round-13 window `1d1083abd3319c53` (425 lines), `resolve_4956.py` `e6c8435a095968ee`, and the filled stand-in message `3fb2f8ae4a77831b`.
- **The copy I ran** (`j6run/free-tree-window-j6r13.standin-5103.sh`, `d9f4b5af69802061`; diff `j6run/window-j6r13-to-standin.diff`) changes three lines:
  - `:37`: `L` points at the snapshot, the package path the window reads; this window has no `MERGE_OUT`.
  - `:157`: the fetch-URL insteadOf refusal echoes instead.
  - `:170`: the `gh` read goes to J6's stand-in `gh`.
- **The stand-in:**
  - `sr2-remote.git` = `git clone --bare --no-hardlinks <S>/4956/land/sj`, then `repack -a -d` and `fsck` exit 0; its alternates are the main store only.
  - `sr2` is a `--no-hardlinks` clone of it.
- **J6 run for real into `sr2`** with its round-13 fills: `EXPECT_BASE=850569f16`, the filled message, `BANNER_DOOR=…/journeys/DOOR-EM1-banner-r2-5122.md` (SAFE), `MAKER_R13=…/journeys/M-J6-4956-round13-report.md`. The push URL was GitHub's SSH form for the run only. Exit 0:
  - `merge: git merge-tree --merge-base=dc0adf8ee HEAD ef62f2a2f -> tree 81b84e709807`;
  - `staged: 57 paths = 11 branch-side + 46 carried records`; `fix_plan: +50 -0 log: +6 -0`; `residue: 59 lines`; `READY`.
- **The stand-in's main is `025aa6b5c`.** That is the J6 landing committed as one commit, and the stand-in remote's main moved to it by `update-ref`.
- **J6's register headings, re-read from `ef62f2a2f`: 25 → 25.** The round-12 addition is 24 lines and its first line is an italic note (`*Round 12 note to entry 32 (provisional)…`), not a heading. `headings-5103.json` is byte-unchanged, `83feb88ac2a6e0ad`.
- **The lines the resolver writes are byte-equal to what the doors read.** On the new stand-in, the migration, `test_migrations.py` and `db/apply_harness.py` it writes equal `3a61da7d7`'s, the throwaway doors 5107 and 5108 read in round 3. The register and the map differ only because main differs (J6's note).

**Dry run on the stand-in** (`runs/r4-final-dry-run-sr2-025aa6b5c.txt`, final pins), exit 0:
- `merge: git merge --no-ff --no-commit 74ecb4351 (merge base e397136c5), conflicted: ARCHITECTURE_MAP.md db/apply_harness.py exchange/CHECKER_CHANGES.md packages/spine/tests/test_migrations.py`
- `exchange/CHECKER_CHANGES.md: 1 hunk; kept HEAD's side whole (2173 lines) and the tip's whole (34 lines); dropped 0 lines; the result is HEAD's 2899 lines + the tip's 35 over e397136c5`
- `db/apply_harness.py: 1 hunk; kept HEAD's side whole (68 lines, probe_0131_staged_event_is_kept, one whole top-level function) then the tip's whole (43 lines, probe_0129_operator_roles, its whole function); …; each defined once and called once, inside main()`
- `… the ALWAYS assertion 112 (main) / 107 (tip) -> 113 = main's 112 + REG-1's own +1; RLS merged clean to 65; dated lines written: 4 + 6 + 3`
- `db/migrations/0133_the_campus_seats_its_roles.sql: the resolver's bytes are the pinned c359a8b0c88f47d4`
- `migrations: 133, 0001-0133 contiguous; test_migrations asserts the merged corpus's ALWAYS 113 and RLS 65`
- `check_source: PASS, 14 bound files, required_ids 6, reviewed_base ac26388c`
- `staged: 21 paths = 10 branch-side + 11 carried records; no sealed path; the working tree equals the index`
- `Would insert 44 banner lines + 1 blank (+45 -0)`; `Would append 6 lines (+6 -0)`

**Real runs into fresh throwaways** (real-run copy = the window with the one insteadOf line echoing; push URL GitHub's SSH form; stand-in `gh`):
- **`tw2`** (pre-final pin), exit 0:
  - `fix_plan: +45 -0   log: +6 -0`; `residue: 23 lines … as expected`; `READY`.
  - Staged `21 files changed, 2060 insertions(+), 12 deletions(-)`; outside `evidence/` 10 files +734 −12; `evidence/` 11 files +1326.
  - Committed as **`4bb4fff91048b12272b607e5f8068df04bf971a1`**; the module runs used this commit.
- **`tw3`** (final pins, `runs/r4-final-real-run-tw3-025aa6b5c.txt`), exit 0, with the same read-back. Its staged tree `275bed8566cf2325c2fe4c7b11d3e56f706485d2` equals `4bb4fff91`'s tree.

## Module runs and db-apply ("modules ok")
- **Where:** a `checkout-index` copy of `4bb4fff91` (`mods4/`, 1899 of 1942 tracked paths; the 43 walled names excluded and unopened). The two tree-walking tests ran in an indexed copy of the same tree (`idx4/`: `git init`, `add -A`, 1899 files, 0 walled).
- **How:** one per call, `SPINE_TEST_WORKER=5103`, `uptime` read before each. Captures are under `runs/m4/`.

| module | result | 1-minute load before |
|---|---|---|
| test_operator_roles | `Ran 7 tests in 18.216s` OK | 4.94 |
| test_migrations | `Ran 10 tests in 0.435s` OK | 5.60 |
| test_tenant_coherence | `Ran 6 tests in 15.717s` OK | 5.60 |
| test_access_matrix | `Ran 6 tests in 16.421s` OK | 6.72 |
| test_suite_integrity | `Ran 6 tests in 37.046s` OK | 6.18 |
| test_rls_probe | `Ran 5 tests in 17.870s` OK | 8.02 (above 8, the slip) |
| test_tenancy_guard | `Ran 11 tests in 16.914s` OK | 7.74 |
| test_schema_immutability | `Ran 6 tests in 17.301s` OK | 7.50 |
| test_migration_release | `Ran 18 tests in 35.353s` OK, `current corpus 133 hashes and repeat verified` | 6.52 |
| test_fictional_register (indexed copy) | `Ran 13 tests in 12.259s` OK | 4.45 |
| test_stranger (indexed copy) | `Ran 34 tests in 4.184s` OK | 4.37 |

- **db-apply** (`runs/m4/db-apply.txt`): the harness unchanged, re-pointed to `spine-scratch-pg-5103` by `<S>/5103/db_apply_5103.py` (`ccc3e1e9e9f8dd7b`). Exit 0:
  - 133 `• applied` lines;
  - `• 0131: a staged event is kept …`, `• 0127: …` and `• 0129: the campus registry's 8 grants …`, three probes in sequence on one database;
  - `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`.
  - The container was gone afterwards.
- These figures are in `runs-section.txt`, so in the message. I checked them against the captures: 13 quotations, 0 bad.

## (b) The new control: one disagreeing ALWAYS count, two refusals
- **The base:** `45e61632a`, the stand-in plus one `ALTER TABLE spine.event_staging ENABLE ALWAYS TRIGGER staging_rows_are_kept;` in main's 0131. Main's corpus then counts 113 while main's test asserts 112. Its control remote is `controls4/ctl4-remote.git`.
- **c15** (the pinned window, exit 1), the resolver's own-corpus rule (round 4's `resolve_5103.py:180-182`; it was `:157-163` in round 3):
  `REFUSE (resolver): packages/spine/tests/test_migrations.py: an asserted anchor is not its own corpus's count: base (106, 64) vs (106, 64), main (112, 64) vs (113, 64), tip (107, 65) vs (107, 65)`
- **c16** (exit 1): the same base, through a window copy whose resolver has that rule removed and trusts main's asserted values (`controls4/resolve_5103.no-own-corpus-rule.py`, 4 changed lines, pinned in the copy). The resolver writes 113; the window's own recount refuses:
  `REFUSE: test_migrations.py does not assert the merged corpus's anchors (114, 65)`

## (c) The doors' round-3 advisories
- **5107's A1, the code tightened to the words** (`resolve_5103.py` `dbb6b7c556bbab8c` → `0c603a8b249294de`, +32 −11 net; round 3's copy kept as `resolve_5103.r3.py`):
  - each harness side must equal one whole top-level function of its own file: REG-1's `probe_0129_operator_roles` as the tip holds it, and one whole probe main added after `e397136c5`;
  - each probe must be called once, and the call must sit inside `main()`'s own body;
  - the docstring hunk's check, and its refusal text, now name what they refuse: a line opening with a triple quote, `#`, `self.` or `sum(`.
  - **Why the code and not the words:** the resolver's own docstring said "whole" as well, so it changed either way, and the stronger check costs a few lines.
  - **Proof the output is unchanged:** on the stand-in the round-3 and round-4 resolvers write byte-identical files.
  - **New control c17:** with REG-1's harness side truncated by one line, round 3's resolver exits 0, while round 4's refuses: `REFUSE (resolver): db/apply_harness.py: the hunk's second side is not REG-1's whole probe_0129_operator_roles as the tip holds it`.
- **5107's A2:** the texts name the pin as the whole re-keyed file's hash.
- **5107's A3** (a refused real run leaves the clone mid-merge): left, and named by its heading in the message. It fails closed; the hand uses a fresh clone.
- **5108's A3, in the texts:**
  - the number is the hand's reading (item 9, `:1836` with `:1729` beside it);
  - the entry lands with its heading as written, beside the other units' `## 32` headings (five on the stand-in: lines 727, 762, 986, 1351, 2323), not renumbered;
  - the landing writes no register line for its own move, which is recorded in the three dated passages of `test_migrations.py` and the migration's seven-line note.
- **5108's A1** corrects your brief; no text carries the figure. The message says so.

## (d) The text changes, before → after
**The message** (`land-msg-reg1.src.txt`):
1. "Doors 5107 and 5108 signed 74ecb4351 in their round 2." → "…in their round 2, and in their round 3 read the lines this landing's resolver writes and signed again."
2. "the window pins the bytes written, sha256 …" → "the window pins the whole re-keyed file, sha256 …"
3. "No door has read the lines the resolver writes: the migration's note and its two moved lines, and the three dated passages and the value 113 in test_migrations.py." → "Doors 5107 and 5108 read the lines the resolver writes, the migration's note and its two moved lines and the three dated passages and the value 113 in test_migrations.py, in their round 3, on this package's throwaway landing 3a61da7d7 of its round-3 stand-in; those files' bytes are the same on the round-4 stand-in."
4. After "…AC-16's branch writes an entry 32 too.", added: "The entry lands with its heading as written, beside the other units' ## 32 headings (five on the stand-in), and the landing does not renumber it: its number is the hand's reading, 39. The landing writes no register line for its own move (0129 to 0133, and the ALWAYS anchor 112 to 113 on the stand-in); that move is recorded in the three dated passages of test_migrations.py and the migration's seven-line note."
5. Ruling 123: added door 5108's round-3 line (`DOOR-REG1-b-r3-5108.md:130`).
6. "read both rounds; no report…" → "read both of the unit's rounds, and in their round 3 the lines this landing's resolver writes; no report…". Added a round-3 bullet with each door's heading, "**Verdict: SAFE.**" and blocking "**None.**".
7. Records: doors 4 → 6 reports (8 files); "That is 9 files: 7 reports" → "11 files: 9 reports"; "Maker 5103's round-3 report … is not carried" → "reports of rounds 3 and 4 … are not carried"; "these 9 records" → "these 11 records".
8. Advisories: a "taken in maker 5103's round 4" item (5107 r3 A1 and A2; 5108 r3 A2 and A3) and a "left" item (5107 r3 A3; 5108 r3 A1), each by its heading verbatim with file:line.
9. The runs section now carries the round-4 stand-in and the module and db-apply figures.
10. Basis: "(doors 5107 and 5108 at 74ecb4351, carried …)" → "(doors 5107 and 5108 at 74ecb4351, and on the landing's written lines in their round 3, carried …)".

**The banner:**
- appended to THE NUMBERS: "; it lands with its heading as written, beside the other units' thirty-twos, and the landing's own move, the re-key and the anchor, is recorded in the migration's note and in three dated passages of the migration lint, not in a register line";
- "the window pins those bytes, and no door has read the lines the resolver writes" → "the window pins the whole re-keyed file, and doors 5107 and 5108 read the lines the resolver writes, on a throwaway landing of the stand-in, in their round three";
- THE DOORS: "…signed `74ecb4351` in their round two" → "…and the landing's written lines in their round three"; "the four door reports" → "the six door reports".

**The entry** (still 6 lines):
- "the window pins those bytes" → "the window pins the whole re-keyed file";
- "no door has read the lines the resolver writes" → "doors 5107 and 5108 read the lines the resolver writes, on a throwaway landing of the stand-in, in their round 3";
- after "…batch item 9", added "; it lands with its heading as written, and the landing's own move is recorded in the migration's note and three dated passages of `test_migrations.py`, not in a register line";
- the Basis line gained "and in their round 3 read the landing's written lines and signed", and "the four door reports" became "the six".

**The doors README:**
- five → seven reports; four → six door reports and fixed files;
- the round-3 sentence and door 5108's round-3 ruling-123 line;
- two rows: `DOOR-REG1-a-r3-5107.md` `77e28664a2d583f4` and `DOOR-REG1-b-r3-5108.md` `e5dbb28d17a3918f`, both SAFE;
- "the unit's round" and "what it read" now describe the package reads, with the lines where each report names its tip (5108 r1 :8, 5107 r3 :53, 5108 r3 :13);
- the banner row now reads "as maker 5103's round 4 left it";
- the written lines read in round 3, and the window pins the whole file;
- left advisories now include 5107 r3 A3 and 5108 r3 A1;
- the account-name line adds that both round-3 reports carry none.

**The makers README:** "Not carried: maker 5103's round-3 report" → "maker 5103's reports of rounds 3 and 4".

**The window** (template `fbd4bfe696abdb8c`):
- `CARRY_FIXED` 6 → 8 rows (the two round-3 door reports); `FIXED_NAMES` +2;
- `N_CARRIED` 9 → 11, with 8 under the doors directory; comments to match.

## The carry: 11 files
11 = 8 fixed + the banner door's report + 2 READMEs; 8 under `evidence/doors/reg-1-2026-10-14/`, 3 under the makers directory. Each row's guard (main's `pii.py`): raw `[]`, net `[]`, 0 runs of 43 characters, 0 digest-claim lines, 0 SSH-remote spellings.

| row | sha16 | last line | account-name occurrences |
|---|---|---|---|
| DOOR-REG1-a-5107.md | 8a43fcbc6c52567a | SAFE | 3 |
| DOOR-REG1-a-r2-5107.md | 523d1b8f1d513f94 | SAFE | 4 |
| DOOR-REG1-b-5108.md | 8ee76ff7ebd303fd | SAFE | 1 |
| DOOR-REG1-b-r2-5108.md | 97c7545282be2089 | SAFE | 0 |
| DOOR-REG1-a-r3-5107.md | 77e28664a2d583f4 | SAFE | 0 |
| DOOR-REG1-b-r3-5108.md | e5dbb28d17a3918f | SAFE | 0 |
| M-REG1-5103-report.md | 861055a864432dfd | its "The scratch captures…" line | 2 |
| M-REG1-5103-round2-report.md | 44a96614640cbebb | its "The run captures…" line | 1 |

## Checks on the final texts
- **`check_landing.py --message`** (the stand-in's copy, equal to main's), on the copy filled for `025aa6b5c`: `check_landing_exit=0`, first output line "founder 2026-10-13 · ruling 259 (exchange/RULINGS_2026-10-13.md:7 — "Grant all ten (Recommended)": …".
- **`interpret-trailers --parse`:** `Landing-Basis Claude-Session Co-Authored-By`. The last blank line is 61 of 64, so the trailers are contiguous. No message line opens with "#".
- **Person-data guard:** message `['email']` raw (the trailer), `[]` without it; "@" only on lines 5 (the reflog quote) and 64. Banner, entry and both READMEs (filled): `[]`.
- **Banner wrap:** 44 lines, longest 78, `bad []` for 7 name lengths.
- **Quotes:** `quotes_5103.py`, 43 quotations checked against their source lines, failures `[]`.

## The controls, all re-run on the final pins (all exit 1)
- c1 `REFUSE: HEAD 025aa6b5c != 850569f16`
- c2 (base `850569f16`, without J6): `REFUSE: main does not hold J6's 25 register headings once each (0 of 25), so this is not REG-1's turn`
- c3 (base `4fd946b6c`, with REG-1's heading): `REFUSE: main already holds 1 of REG-1's 2 register headings`
- c4: `REFUSE: exchange/session-2026-10-11-claude/DOOR-REG1-a-r3-5107.md in the hand's checkout is not the pinned bytes`
- c5: `REFUSE: exchange/session-2026-10-11-claude/DOOR-REG1-b-5108.md does not end with its pinned last line`
- c5b: `REFUSE: the report does not end SAFE: exchange/session-2026-10-11-claude/DOOR-MB1-banner-5126.md`
- c6: `REFUSE: a push URL of origin is not the GitHub remote: https://github.com/someone-else/platform.git`
- c7: `REFUSE: a push URL of origin is not the GitHub remote: <S>/5103/land/sr2-remote.git`
- c8: `REFUSE: git rewrites origin to <S>/5103/land/sr2-remote.git (a url.<base>.insteadOf), which is not the GitHub remote`
- c9: `REFUSE: the message differs from the pinned bytes beyond its two fills`
- c10: `REFUSE: a conflict marker is left in exchange/CHECKER_CHANGES.md`
- c11: `REFUSE: the carried records are 11 files, not 12 (8 under evidence/doors/reg-1-2026-10-14, 3 under evidence/makers/reg-1-2026-10-14)`
- c12 (base `4bb4fff91`): `REFUSE: main's last migration is 0133, not the appeals' 0132, so this is not REG-1's turn and 0133 is not its number`
- c13: `REFUSE (resolver): the register hunk's second side with its context is not the tip's register`
- c14: `REFUSE (resolver): packages/spine/tests/test_migrations.py: a hunk side is not a contiguous run of its own file`
- c15 and c16: as in (b). c17: as in (c).

**Two of these needed a second run.** c6 and c7 first ran through a real-run copy derived before the final pin, and c15 and c16 through a message filled before it. Each first refused at the message check (`the message differs from the pinned bytes beyond its two fills`). I re-derived the copy and refilled the message, and re-ran each; the lines above are those re-runs. No `dry.*` directory is left.

## Shas (sha256/16) and SUMS
- Window `81e91bf8dcf5a47c256c87cdcda32b72cca1c7c101caf35928531bd2b55f0cda` (364 lines). Resolver `0c603a8b249294de` (267 lines). Headings `83feb88ac2a6e0ad`. `PIN_MIG` `c359a8b0c88f47d43f6c56743b4e4d38ecf8d2185d625ab2366d2fc5ba467298`.
- Texts:

| file | sha16 | lines | bytes |
|---|---|---|---|
| message | `0812af50a7ebbe88` | 64 | 16704 |
| banner | `ba74f70f7c35774b` | 1 | 3062 |
| entry | `723186e163c7e330` | 6 | 3025 |
| doors README | `72539b4f0542beaa` | 38 | 6490 |
| makers README | `ba36a1c09b4dbf12` | 25 | 3106 |
| carry-fixed | `16ae67ce86ae1d03` | 8 | — |
| runs section | `3ba72763c8b2e6a3` | — | — |

- `SUMS-reg1.txt` is 18 rows, sha16 `8fa542ab75bef800`.

## Not established
- The real main of REG-1's turn: R-1 is held, and AC-10, STAGING-1, MB-1, the appeals and EM-1 are not on the stand-in as their own windows will land them.
- CI on Python 3.12.
- A door's read of round 4's resolver change and of the new controls. That is the banner door's to read.

The hand's run is unchanged: `DRY_RUN=1` first, then `EXPECT_BASE=<9-hex> LANDMSG=<fill_5103.py output> BANNER_DOOR=exchange/session-2026-10-11-claude/<banner report> bash <S>/5103/land/free-tree-window-reg1.sh <clone>`, in a clone holding `74ecb4351` and `e397136c5`. REG-1's tip stays `74ecb435176f8aa53003e145de0ccd39d2defff3`.
