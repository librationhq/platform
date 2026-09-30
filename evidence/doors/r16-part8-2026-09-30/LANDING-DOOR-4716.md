*Saved by the orchestrator from door 4716 (L8, pull request 315)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 10 of 10 in that transcript.*

# DOOR 4716: landing door and composition door on pull request #315 (L8, the last landing of the product candidate)

## Basis
- **What was judged.** Head `8dcc64ef9cc7e9e6b5e2cbf90d9a6922c264ee1c` (tree `d2bdc168…`), branch `claude/land-l8-r2-2026-09-30`. Product head `b52dcd44` (tree `e89f7ef7…`), on `main` `fba1b16222028d82775f5ca0db7b975a9ee79918`.
- **Remote state.** `git ls-remote` at 15:47 IST and again at 16:10 IST: `main` is `fba1b162`, the PR branch is `8dcc64ef`, the stack ref `codex/governed-handoff-root-r3` is `5d5a58eb`, and the records branch is `c8c8e5f7`. I read it at `70a15a61`, which is an ancestor of `c8c8e5f7`.
- **What I read whole.**
  - The brief `briefs/l8-LANDING-DOOR-4716.md`.
  - Maker 4715's `REPORT-L8.md` and `REPORT-L8-r2.md`.
  - Bypass 4725's `REPORT.md`.
  - The records commit message (86 lines) and the register text L8 appends (entries 17–24 and a note).
  - `db/migrations/0127_governed_emergency_handoff.sql`, all 2,011 lines.
  - The diffs of `fa196756` (#110) and `e07a3e9b` (#157).
  - The `worker.py`, `statespec/model.py`, `store/fold.py`, `lexicon.ts`, `DESIGN.md` and `verifier/EXPORT_FORMAT.md` diffs.
  - `handoff.py`'s entry checks and `sweep()`, the beat's `organ()`, `test_living_loop.py`'s stop-law list, and `paging.sweep_pages`' stale arm.
- **What I ran.**
  - My own read-only scripts under `S/4716/scripts/`: `carry_l8.py`, `manifest_l8.py`, `copies_l8.py`, `quotes_l8.py`, `attrib_l8.py` and `refs_l8.py`.
  - `tools/archmap.py --check`, `tools/stranger.py` `check_source()` at the head, and the refusal control on a planted root under `S/4716` (since removed).
  - `evals/check_landing.py`, `git patch-id --stable` and `git blame`.
  - I ran no test suite and no container.
- **Worktree.** A detached scratch worktree from W2's object store, removed at the end with `--force` because my imports had written ignored `__pycache__/`.
- **Walls.** I opened no walled path, and every search excluded them. The harness refused none of my commands.
- **Clock.** 15:47–16:10 IST, read from `date`.

**1. The carry is exact.**
- **Count and numbering.** `fba1b162..b52dcd44` is 69 commits with 0 merges. `76ba356a..e07a3e9b` equals `stack[88:157]` (#89–#157), counted over `ac26388c..e07a3e9b`, which is 157 commits; `76ba356a` is #88.
- **Patch-ids and `-x` lines.** Patch-ids are equal 69 of 69. The last `-x` line of each names its stack sha, 69 of 69.
- **Messages.** Every carried message equals its stack message plus the `-x` line, except #148 `d88107a1`. Its only difference is the three added trailers (`Landing-Basis …`, `Claude-Session`, `Co-Authored-By: Claude Opus 5.5`) placed before the `-x` line, as disclosed; its patch-id equals `99b3b45b`'s.
- **Earlier `-x` lines.** The earlier `-x` lines #89–#93 keep are as the message states: #89 names `c13bb387` and `0f497ca9`, and #92 names `5812028b` and `64dd0d58`. `c13bb387` has #89's patch-id `5107cef915d1`, and `5812028b` has #92's, `64e2b900838a`.
- **Nothing beyond the range.** Nothing past `e07a3e9b` is carried. `8e736a1b` and `5d5a58eb` are not carried; their patch-ids `93b18b40fe94` and `ee83463bb2cd` equal those of `main`'s `d18d023a` and `e935b0d0`.
- **Landing-Basis count.** Across the 69 carried commits, `interpret-trailers` finds `founder 2026-09-29` 57 times and `founder 2026-09-30` 12 times, and never `unattended`.

**2. The invariant with no exclusion beyond the records (charge 9).**
- `git diff --quiet 5d5a58eb <b52dcd44|8dcc64ef> -- . ':(exclude)exchange' ':(exclude)evidence' ':(exclude)session/HANDOFF_LOG.md'` exits **0** at both heads.
- `git diff --quiet 5d5a58eb 8dcc64ef -- web/` exits 0; both `web` trees are `28f046fd`.
- The product-head tree equals #314's `6c56a347` tree.

**3. The manifest: 22 rows, checked row by row.**
- **Touch lists.** For all 22 files, the list of range commits touching the file equals the message's list, and the last touching commit's blob equals the head's.
- **Door-named blobs.** Every door-named identity's blob equals the landed blob, except `test_governed_handoff_races.py`. There, `e24560443b91` at `d1af7320` differs from `2cf9dbba4fc8` at the head, because of #157 `e07a3e9b`, which the message discloses.
- **Tally.** 20 identical, 1 differing and 1 generated. `archmap --check` prints "byte-equal to regeneration" and exits 0.
- **Totals.** Numstat gives +11,934 −51; 5 files are added.
- **The door-named shas.**
  - The 16 maker shas the message names are each an ancestor of a pushed `claude/gh-*` branch, matching the message's pairing.
  - The 15 named stack shas are ancestors of the pushed stack ref.
  - Of #111–#114, #116–#137 and #149–#152, 30 of 30 stack commits have a patch-equal twin on a maker branch.
  - #138–#148 and #153–#157 are ancestors of the maker branches, which were fast-forwarded.

**4. The copies.**
- **Scope.** The records commit adds 121 files: 120 under `evidence/` and the contract. It changes 123 paths in all, with the register and log appends.
- **The 120 evidence files.** I pushed every `.md/.txt/.sh/.log` under `P` at `70a15a61`, plus the scratchpad files `S/runs/oracle-5d5a58eb-20260930/*` and `S/4715/l8-web/*`, through copy-report.py's own transform (its blob `88cc30ac`, read at `70a15a61`). Every one of the 120 landed files matches a transformed source byte for byte.
  - The account name is redacted 10 times in 3 copies (`MAKER-4717.md` 1, `run.sh` 8, `vitest-summary.txt` 1).
  - Address-shaped tokens are redacted 43 times in 22 copies.
  - The co-founder's name appears 0 times.
  - These are exactly the message's figures.
- **The oracle capture.** Its shasum `6e78b193…` equals the scratchpad capture's.
- **The contract.** It is the maker's L8 paragraph, a blank line, then blob `65dfff898af1` byte for byte.
  - That blob already carried its own first-line disclosure; copy-report found nothing further to redact.
  - I reproduced the disclosure's measurements: restoring the one path and cutting at the newline before `### Additive attribution correction` gives 57,425 bytes with sha256 `b60ad90db5da4966…`, named in `DOOR-4645-contract.md`. Keeping the section gives 58,377 bytes with `b97f700bc66c5cbe…`, named in `DOOR-4645-frozen-sql.md`.

**5. Quotations.**
- **Message.** All 107 double-quoted spans of 8 characters or more are verbatim in a source.
- **Register.** 115 of 116 are verbatim. The one not found is the maker's own script output, "0120 statement 641 bytes; …: True". I reproduced its substance independently: 0127's `card_scope` statement minus its one new arm equals 0120's, `True`. My statement boundary gives 640 and 787 bytes.
- **Attribution.** I checked every door quote in the register against the report it is attributed to, not against 4725's summary. Each is in its own door's report, with one exception: 4712's charge sentence (A7).

## The composition (charge 1)
- **What I read.** The head's product composition is what this charge concerns.
  - **#141's element and the beat.** The beat's organ order is `emergency_handoff` (worker.py:1714), then `understanding`, `lifecycle`, `dispatch`, `last_inch`, `chain`, `terminal`, `ratified`, `workorder`, `stale` and `page`. That is exactly the stop-law list at test_living_loop.py:1287ff. Only #141 touches that file. The file's blob `4d208c1f` is the same at `419912b4`, `276fde73` and the head.
  - **#148's binding and the head's bytes.** The file's sha256 at the head is `2ad86c75…41c8d6`, which is the contract's digest. `check_source()` at the head passes with 14 files.
  - **The performer's organ and the fake.** `beat()` hands the organ the adapter only when `type(adapter) is GovernedHandoffFake`, and then gives the SMS dispatch organ none. `sweep()` refuses a non-idle, non-autocommit or non-READ COMMITTED connection, then a non-synthetic tenant, before any nomination. With `fake=None`, the reconcile and restore arms are skipped, and discovery, state, owed records and pages still run. The fake (`handoff_fake.py`) imports only the standard library, with sqlite3, plus `SendRefused`. Neither new module imports a network client. The one `requests.get` in the added lines is a local variable named `requests` (handoff.py:771).
  - **The paging organs.** The performer's pass 5 stale arm is `sweep_pages`' stale arm restricted to `subject_kind='emergency_handoff'`. It runs first in the beat, so the incumbent `page` organ's `stale_sealed_at IS NULL` filter finds those pages already sealed. Where it does not, the incumbent payload satisfies `eh_page_fact`, whose expected actor is `paging.sweep`.
  - **The second amendment's guards and E-27's clock reads.** The amendment's 0127 lines are M:883–887 and M:927–930: the pinned-artifact refusal, and the attempt read at `OLD.contact_index`. E-27's lines are M:773–774, 1051–1053, 1231–1232, 1273–1277 and 1345–1348: the clock re-reads, and the tenant row locked before the budget. They are disjoint.
  - **Lock order.** The added tenant-row lock, taken after the card, head and episode locks, meets the artifact writer's tenant-row lock only after the heads table lock, where SHARE and ROW EXCLUSIVE conflict. So the two are serialized on the heads table before either reaches the tenant row. I found no cycle by reading. `_start`'s `lock_timeout` of 250 ms turns contention into a counted refusal.
- **What I ran for it.** `check_source()` at the head, the planted refusal control, `archmap --check` and `check_landing`. The runs of the composed tree are:
  - the full oracle at `5d5a58eb`: GREEN, `oracle exit: 0`, `db-apply ✓ pass`, head before and after `5d5a58eb…`, product tree equal to this landing's;
  - this PR's CI at `8dcc64ef` (finding 17).
- **Result.** No carried unit's assumption breaks another's that I could find.
- **One consequence by design, not a finding.** The performer refuses a non-synthetic tenant loudly on every beat (A6).

## 0127 whole (charge 2)
- **Blob.** `rev-parse <r>:db/migrations/0127_governed_emergency_handoff.sql` is `cb848e247398` at `8dcc64ef`, `e07a3e9b`, `5d5a58eb` and `d1af7320`.
- **Blame by stack number.** `git blame` at the head gives:

  | Commits | Lines |
  |---|---|
  | #104 | 1,900 |
  | #105–#109 | 16 (1+1+1+11+2) |
  | #111–#113 | 42 (25+5+12) |
  | #121–#123 | 35 (3+15+17) |
  | #154 | 2 |
  | #156 | 16 |
  | Total | 2,011 |

  The stack commits touching it are the 14 the message names, and no Cut A or Cut C commit touches it.
- **What I found reading all 2,011 lines.**
  - **Constructs.** 0 `session_replication_role`, 0 `SECURITY DEFINER`, 0 bare `ENABLE TRIGGER`, 0 `DISABLE TRIGGER`, 0 `GRANT`, `CREATE ROLE`, `ALTER ROLE` or `SET ROLE`, and 0 `COPY … PROGRAM`, dblink or extensions. There are 37 `ENABLE ALWAYS TRIGGER` statements and one explicit `SECURITY INVOKER` (M:1363).
  - **No live activation.** An attempt needs `a.mode='fake_auto'` inside `eh_current_epoch` (M:451), and `human_relay` manualizes as `shadow_relay`. The literal notes at M:1870–1872 say "no live activation".
  - **No real recipient.** Artifact contacts must match `'^555-01[0-9]{2}$'` (M:523), and ratification refuses a non-synthetic tenant (M:496–497), as does the epoch (M:455).
  - **No person row.** The migration inserts only the fixed one-row settings, three `event_literals` rows and its `schema_migrations` row.
  - **The eleven `LOCK TABLE` statements** are 9 SHARE and 2 ROW EXCLUSIVE (M:266–278).
  - **Not read by any door in the chain:** line 1 still reads `-- PR89 corrected source draft, NOT APPLIED: …` (A3). Nothing else.

## Findings continued
**6. The two thinly reviewed commits (charge 3).**
- **#110 `fa196756`.** It is exactly what its reviewers say: one file, +26 −2. The only assertion changes are the ALWAYS anchor 67→103 and the RLS anchor 56→63, plus a dated comment and a docstring paragraph. #111 moves 103→104 and #116 adds prose only.
- **#157 `e07a3e9b`.** It is exactly what 4725 says: `test_governed_handoff_races.py` +11 −3. It changes one assertion message ("the race was not run: the locker did not commit" becomes "the locker did not commit after the waiter was observed"), the class docstring's dated sentence, and one paragraph of E27-W3's docstring. It changes no assertion, apparatus or product byte.

**7. Ruling 123 on #148 (charge 4), each condition by me.**
- **(i) The file signed by an ordinary door.** Door 4678's re-check is SAFE at `276fde73`, blocking "**None.**", and the blob is unchanged to the head.
- **(ii) A second door's written NO.** `BYPASS-4704.md` has "## The question, answered" then "NO", with blocking "**None.**".
- **(iii) One digest per changed file.** Diffed field by field against `main`, `reviewed_base` and `required_ids` are equal and the 14 names are equal. The only digest that changed is `test_living_loop.py`'s, now equal to the head file's sha256.
- **(iv) The refusal recorded first.** `P/oracle-276fde73-20260930/capture.txt` at `70a15a61` has "Refused: source differs from reviewed contract: packages/spine/tests/test_living_loop.py", "FAILED (errors=44)" and "== RESULT: RED ❌ ==". Its `completed.txt` reads `2026-09-29T20:32:12Z`, before `99b3b45b`'s commit at 04:07:33 IST on 2026-09-30 (22:37:33Z).
- **(v) Register entry 23, its revert path and its digest line.** All present.
- **Controls, reproduced by me.**
  - `check_source()` at the head: PASS, 14 files.
  - `main`'s contract over the head's 14 files on a planted root: "REFUSED source differs from reviewed contract: packages/spine/tests/test_living_loop.py".
  - The head's contract over the same root: PASS, 14 files.

**8. Ruling 147 (charge 5) is not reached.**
- **The only `web/` change** is `lexicon.ts`: three `null` entries, their comments and the header recounts. `null` renders the word raw by the file's standing rule, so no sentence is minted.
- **`DESIGN.md`** changes rows A20 and A35 of §11, the register whose own heading says "**Nothing below was decided.**".
- **The six new console routes** are all behind `require_operator`, and nothing under `web/src` calls them. No screen is added and no element is added or moved.
- **Against the ruling's text** ("Operator screens … land marked 'DRAFT, not locked'") and PR-177's reading ("the same rule governs every later operator-screen change"), there is no operator-screen change here. No design door or mark is owed.

**9. Ruling 124 (charge 6).** Over the 12,547-line product diff:
- `approved_identity`, `living_signed`, `signed_comparison`, `tenant_head`, `ACCESS EXCLUSIVE`, `IN EXCLUSIVE MODE` and `ALTER DATABASE` occur on 0 added or removed lines.
- `verify_libration_export` and `proof/verify` each occur once, on context lines only.
- "legacy" occurs on 4 added lines, all test names or comments about legacy SMS stages, not the held token.
- Within `verifier/`, `proof/`, `tools/`, `evals/`, `scripts/` and `.github/`, the only changed paths are `tools/stranger_sources.json` and `verifier/EXPORT_FORMAT.md`.
- `EXPORT_FORMAT.md`'s +21 lines, which I read, are one appended section, "Fictional emergency-handoff payload version (0127 candidate)". It describes a payload schema and says "The three existing arrays, canonical event bytes and shipped verifier contract remain unchanged". It changes no verifier code.
- `CAPABILITY_LEDGER.md` is untouched.

**10. The register: entries 17–24 and one note (charge 7). Eight entries and one note.**
- **Append-only.** `main`'s 96,958 bytes are a byte-prefix, and 36,026 bytes are appended.
- **Values against the test rules and 4725's table.** ALWAYS 67→103→104; RLS 56→63; governed foreign keys 35→50; RI triggers 348→440; access-matrix surfaces 76→84; canon table 89→92; `HUMAN_ACTOR_SITES` `(2, …)`; the stop-law element; the re-binding digest; 47→50 tests. All match.
- **Per-commit numstats** match each entry: #97 is 101/2, 981/0 and 11/0, so +1,093 −2. `f5c4a84d` is 16/1 and 16/2; `215793c8` is 42/1 and 6/2; `86a30ffa` is 180/3; `1eb8a901` is 32/4; the races module over the amendment is 261/33.
- **Revert paths.** Entries 17–21 revert "with 0127, never alone"; entry 22 reverts with or after the performer; entry 23 with or after entry 22; entry 24 after #157, #156 and #155. These follow entries 13 and 14's shape.
- **Entry 24** carries door 4711's finding 7, items 1–6 (each checked against DOOR-4711.md:127–150), and door 4712's A1–A3.
- **The note** lists E-27, #119, #117, #120, the witness modules and the other units. The E-27 note correctly names `e07a3e9b` as having no door.

**11. The contract under `exchange/` (charge 8).** The transform is exact (finding 4). `ARCHITECTURE.md:1014` and `:1022` read "the adopted governed-handoff contract 4650". The file's path is `exchange/GOVERNED_HANDOFF_CONTRACT_4650.md`, outside every walled lane. The repository's person-data guard flags 0 lines.

**12. The oracle and web evidence (charge 10).**
- **The oracle.** The copied capture equals S's by shasum. It has `• gate: db-apply … ✓ pass` (4725's A5), `== RESULT: GREEN ✅ ==` and `oracle exit: 0`. Its start and completion times are `2026-09-30T08:42:25Z` and `09:03:16Z`.
- **The web run.** I read `vitest-summary.txt`: "Test Files  11 passed (11)" and "Tests  370 passed (370)" at `6c56a347`, whose tree equals the head product's. `build-last-lines.txt` has "✓ built in 409ms". L6's message on `main` records the same 370.
- I did not re-run the web tests: the maker's copied `node_modules` is gone. `web/` differs from L6's `web/` only by `lexicon.ts`, and CI's vitest passed at `8dcc64ef`.

**13. The re-cut paragraph (new charge) is true.**
- **Records bytes.** `git diff --stat 1c9705fc 8dcc64ef` gives one file, `session/HANDOFF_LOG.md`, 1 line in and 1 line out.
- **The carry.** The 69 carried messages and trees are equal to #314's, 69 of 69.
- **"no door judged".** On #314, `libration-door` posted exit 2, "THE DOOR COULD NOT JUDGE" (diff 2,863,032 bytes over the 800,000-byte cap), at 10:05:36Z. The hand closed #314 at 10:16:54Z.
- **"it has 34".** The r16 inventory has 34 units.
- **The numbering.** "#89–#152" plus #153–#157 on the `ac26388c` count is correct.

**14. The backup refs (new charge) are true.**
- **The twenty branches.** All twenty `claude/gh-*` branches the message names are on the remote at the stated shas. The remote has 24 `claude/gh-*` refs; the other four are not claimed.
- **The two unpushed shas.** `c13bb387` (committed 2026-09-29 03:15:59 IST) and `5812028b` (03:34:19 IST) are ancestors of none of the 519 remote refs whose objects are present. Each is patch-equal to a pushed stack commit, #89 and #92.
- **The four refs I could not check** are `refs/pull/2`, `/5` and `/9` heads, and `refs/pull/315/merge`, whose objects are absent. The last is `fba1b162` merged with `8dcc64ef`, neither of which contains either sha.

**15. `check_landing` and the basis.**
- **`check_landing`** over `fba1b162..8dcc64ef` prints "✓ all five checks clean", exit 0: 70 commits and 145 paths, with the sealed set untouched. Person-data is clean over 27,886 added lines in 143 files.
- **The basis.** The last paragraph carries `Landing-Basis: founder 2026-09-30 · ruling 122 … rulings 123 124 … rulings 89 64 … · the review: landing door 4716`, contiguous with the session and attribution trailers, in L1–L7's form. Ruling 122 is on `main` since `6192c2f3`.
- **Sealed and walled paths.** L8's 145 paths do not intersect the 15-name sealed set. No path is walled.

**16. §4.7 (4) at creation.**
- GraphQL gives `createdAt 2026-09-30T10:15:40Z`, `lastEditedAt null` and `userContentEdits 0`.
- The body equals the message minus its subject and trailer paragraph, plus one trailing newline (37,379 against 37,378 bytes). That is the form of the merged #310, #312 and #313.
- The title equals the subject.

**17. CI on `8dcc64ef`, read once after completion at 16:10 IST.**
- **ai-code-gates** run `36701329276`: conclusion success. Shards 1–6, "console witnesses (vitest)", "success-condition (the oracle)" and "the deterministic checker" all pass.
- **The door**, `libration-door` (run `36701329215`), is exit 2 → COMMENT, "THE DOOR COULD NOT JUDGE", because the diff is 2,863,174 bytes, over the 800,000-byte cap. That is could-not-judge, not a refusal.
- **Rule 28's proviso holds.** The oracle is green, and checkers that built none of it signed: bypass 4725 SAFE with its NO, and this door.
- **Still owed by the hand.** The message discloses the §4.6 (3) COMMENT divergence. The merge must be `--rebase`, as a live-turn act.

## BLOCKING
**None.**

## Advisory
- **A1. Register entry 17's parenthetical "(0003, 0120 and 0127 are the only three that do)" omits 0002.** `db/migrations/0002_sealed_store.sql:125` defines `CONSTRAINT card_scope CHECK (` inside `CREATE TABLE`.
  - The parenthetical is true only if "define" means an `ADD CONSTRAINT` statement.
  - The proof is unaffected: 0120 is the last definer before 0127, and 0127 minus its arm equals 0120 (finding 5).
  - A later dated note can correct it; nothing is edited.
- **A2. "the ordinary doors 4678 and 4679" is a mislabel.** The phrase is in the message's ruling-123 (i), #148's added trailer and entry 23's condition 1. Door 4679 is the unit's bypass door (`BYPASS-4679*.md`, "I built none of this unit."). Condition (i) is met by 4678 alone.
- **A3. 0127's first line is stale.** It still reads `-- PR89 corrected source draft, NOT APPLIED: emergency-handoff/v1 fictional Cut B.`, on a migration the apply harness applies on `main`. It is a comment only, and no door in the chain named it.
- **A4. The log line's "closed before any door" is loose.** `libration-door` posted a could-not-judge COMMENT on #314 at 10:05:36Z, before the 10:16:54Z close. The message's own "which no door judged" is the exact form.
- **A5. The canon edits to ARCHITECTURE.md rest on reversible presumptions.** The edits are +57 −1 (#118, #126). They rest on presumed rulings PR-116 and PR-122 under ruling 100.
  - The hand's sentence of 2026-09-24, "`ARCHITECTURE.md` is edited by no one but him" (RULINGS_2026-09-24.md:504), was narrowed by ruling 95 to texts he ratified.
  - PR-122's own undo path names the fork: "if the founder rules that canon enumerations are his to extend".
  - I establish no breach: the edits mirror the store (the parser test holds 92 both ways) and ruling 100 delegates engineering inside the promise line. They belong in his digest.
- **A6. The performer refuses non-synthetic tenants loudly on every beat.** It runs first and has no seam gate, so every beat on a `synthetic=false` tenant (the column's default, 0001:37) carries an `emergency_handoff` error. This is by design and in `sweep`'s docstring (PR-125 R1). The same is true of the SMS dispatch organ getting no adapter whenever the governed fake rides the seam (worker.py). No tenant in today's fictional tree is affected; name it for the first real campus.
- **A7. Entry 24 quotes a charge not found in 4712's report.** The charge is "enumerate every check before and after; does any weaken, skip or acquire a bypass?". It is in maker 4706's draft, not in `BYPASS-4712.md`, which answers "The bypass question" in its own words. The message's sentence "0127 takes eleven table locks … none is ACCESS EXCLUSIVE or EXCLUSIVE" counts only the explicit `LOCK TABLE` statements. The migration's own DDL takes its ordinary implicit locks at apply, as every migration's does.

## Could not verify
- **Runtime of the composition.** I ran no database test. My composition judgment rests on reading, on the recorded full oracle at `5d5a58eb`, and on this PR's green CI.
- **The oracle capture's source sha.** The capture itself carries none; `head-before.txt` and `head-after.txt` do.
- **"RED on this one cause" at `276fde73`.** The capture shows the formatter's last traceback and "FAILED (errors=44)". That all 44 errors share that cause is not established by the capture alone; doors 4704 and 4725 read it so.
- **The web tests.** I did not re-run them, because no copied `node_modules` was at hand; I read the evidence.
- **Four remote refs** (finding 14) whose objects are absent locally.
- **Door 4712's brief** (the charge wording in A7), the founder's digest lines, and any cost figures.
- **Door 4665's second sha `a18365b0`** is not in the object store, as 4725 and the maker also found.

## Closure
- **The landing checks out.** The carry, the invariant with no exclusion, the 22-row manifest and the 121 copies are exact. The re-cut paragraph and the backup-ref sentences are true of the bytes.
- **0127.** I read it whole, and it carries nothing that no door read except a stale header comment.
- **The two thin commits** (#110 and #157) are what their reviewers say.
- **The rulings.** Ruling 123's five conditions and both controls are reproduced. Rulings 147 and 124 are not reached.
- **The register's eight entries** follow precedent and quote their doors' own words.
- **CI** is green. The CI door could not judge, which under rule 28 does not block given the green oracle and two non-builders' signatures.
- **Nothing blocks. I built none of it.** The merge is the hand's live-turn act, by `--rebase`.
- **Scratch.** My files are under `S/4716/` only, and the scratch worktree and planted root are removed.

SAFE
