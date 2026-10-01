*Saved by the orchestrator from door 4821's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DOOR 4821: the PLAN door on LA-1 (a member's language on the record)

## Basis
- **Who I am.** I am DOOR 4821, an independent plan door, running Claude Opus 5.5 as my definition pins it (extra-high effort; the founder asked for high, and I note it). Investigator 4811 wrote the plan and its brief was the hand's. I built none of it, I wrote none of it, and I will build none of it. My only writing was in my own scratch directory `<S>/4821/`, including a throwaway prototype of the plan's schema and hash inside my own scratch worktree. That worktree was restored clean and then removed. The prototype never left `<S>/4821/`.
- **Tips.**
  - r17 is `d3c31be4c45adb9e415cb00cef0437f7988480dd`. `origin/main` is `e1273607aef850f73a6adba3d08d67d7eda3bcd3`.
  - The product trees are equal: `git diff --stat d3c31be4 e1273607 -- . ':!exchange' ':!evidence' ':!session' ':!sheets'` printed nothing.
  - I judged in a detached worktree at r17 that I made from W2.
  - C is at `41d84ca7b`. `wc -l` on the plan gives 522 lines, not the 520 the brief says. That is immaterial.
- **What I read.**
  - Read whole: the unit brief, the standing door brief, the plan, its investigator brief, `exchange/TESTING_DOCTRINE.md`, THE_HANDOFF §2 and §8, and the 2.4 operational refusals.
  - STANDING_AUTHORITY: rules 20 and 27–38.
  - CHECKER_CHANGES: entries 18–20, as precedent.
  - Rulings, read in C: 69, 72, 84, 90 (`RULINGS_2026-09-24.md`); 116 (`-09-25`); 138, 141, 144, 147, 175, 181–188 (`-09-30`).
  - Canon: `ARCHITECTURE.md:76-84`, §5.6 (515-530 and 570-590), `FORKS.md:48-80`, `DECISIONS.md:2161`, and GROUNDWORK AC-7 and AC-14.
  - Product: `notify/templates.py` whole; `compose.py` 100-379 and 800-870; `send.py` 1-260, 520-1079 and 1280-1310; `console/notice_read.py` 160-449; `token.py` 455-489; `0103` 125-339; `0089` 70-163; `0070` 95-144; `0128` 90-182; and the test passages the plan cites.
  - Not read whole: THE_HANDOFF §3 and §4.7.
- **What I ran.** Everything ran on worker 4821 only, one module at a time, against a prototype of the plan's §1.1, §1.2 and §1.5 written as `0129` in my scratch tree, plus a prototype of the §1.4 hash. Results are under the charges below.
- **Clock.** 07:39:47 to 08:08:23 IST, 2026-10-01 (machine clock, `date`).

## 1. The attribute's home
- **The pinned sets, against the bytes.**
  - `test_memberships.py:312-321` pins the memberships column list. The plan's 315-325 falls inside it.
  - `0070:103-118` is `a_contact_changes_by_supersession`; it enumerates eight columns.
  - `test_schema_immutability.py:463-467` pins the kept-forever class to `["spine.delivery_projections", "spine.member_contacts"]`. Membership of that class is derived by function name (`_KEPT_FOREVER_FNS`, :131-132), so a table carrying its own function stays outside it.
  - 0128's precedent is at `0128:28-29`.
  - Measured on the prototype: `test_memberships` ran 13, OK (21.2 s); `test_schema_immutability` ran 5, OK (26.5 s). The kept-forever class, `INSERT_ONLY_TABLES` and the ALWAYS census set-equality are all untouched.
- **The plan's open item, settled.** `test_rls_probe` probes the new table: ran 5, OK (24.1 s). This answers the plan's §9 item 4.
- **The vocabulary, measured.**
  - Admitted: `es`, `zh-Hant`, `en-Latn`, `fil`.
  - Refused: `es-MX`, `Spanish`, `EN`, `''` and `zh-hant` (each by `member_languages_language_check`).
  - F-1 names `es-MX`'s cost, but only in system terms. It does not name the case-sensitivity (see A9).

## 2. The template store
- **The `DEFAULT 'en'` on the INSERT-only store, measured.**
  - The migration applied.
  - Re-driven in a rolled-back transaction: `ADD COLUMN … DEFAULT on INSERT-only store (re-driven): OK, rows/en = (21, 21)`.
  - The trigger is `BEFORE DELETE OR UPDATE OR TRUNCATE … FOR EACH STATEMENT`, `tgenabled='A'`, and it still refuses an UPDATE: "INSERT-only at rest …".
  - So §9 item 3 holds: the DEFAULT does not fire the statement trigger.
- **The widened UNIQUE under the kept name, measured.**
  - The catalog shows `one_template_per_reachable_shape UNIQUE (release_id, urgency_key, harm_correction, language)`.
  - A duplicate English shape is refused by `UniqueViolation`, and the message names the constraint.
  - `test_notice_templates` over the prototype: ran 47, OK (148.2 s). That covers `test_TWO_templates_for_ONE_shape_are_refused` and `OnlyReader`.
  - The PK `(release_id, template_id)` (0103:255) forces every variant to carry its own `template_id`, so the `<shape>.<tag>` convention is needed, not merely recommended.
- **L6, measured.** With no allowance, `test_no_silent_weakening_after_migration_zero` fails: `['DROP CONSTRAINT'] != []`.
  - The 0103 precedent (`test_migrations.py:1252-1283`) rests on `test_notice_templates` without a `named=` citation, so the plan's new harness probe goes beyond precedent.
  - `test_every_CITED_probe_name_is_a_LIVE_probe_name` (:1496-1540) will hold the cited name to the probe.
- **OnlyReader.** It scans for the text `spine.notice_templates`, `t.body` and `SELECT body` (:1778-1796). The plan's new reads outside `templates.py` touch only `a.artifact->'variants'` and `spine.member_languages`, so it holds.

## 3. The reader
- **W2's claim, measured.**
  - `release_in_force` returns `la1-de`.
  - The unpredicated `select_and_fill` query returned the `de` row for 7 of 7 shapes. The plan is `Seq Scan … Filter`, which reads heap order.
  - With `enable_seqscan=off`, the planner chose `notice_templates_pkey`, **not** the widened unique, and returned `ordinary.critical`, the English row.
  - So W2's red depends on the planner choosing a sequential scan, and the plan's "the new unique index (de < en)" reasoning is wrong (A3).
- **W3's claim, measured.** With today's reader, a newer ratified release holding only `de` rows wins: `notice-templates/la1-de-only`.
- **`notice_variants` and D-8.** The brief asks whether a broken release refusing every approval is the right failure for a person. My judgment: not as the only guard. Because the store is global (0103:140-148), one broken ratified row would block every campus's approval of that shape, in every language, until a new release lands. A worse path is not designed at all:
  - `render` substitutes only the markers present in the body and ignores unused fill keys (`templates.py:455-471`).
  - So a variant whose body omits `{instruction}` (or `{place}`) renders cleanly and silently drops the operator's typed line for its readers.
  - A1 gives the cure.
- **The unsigned console branch.** `_words` catches `ValueError` (`notice_read.py:348-359`), so a variant refusal shows as a refusal rather than blanking the card.
- **`language_mark` on a synthetic tenant only.** This uses ride-back's existing enclosure (`ride_back.py:177-182`). The living campus is synthetic (`0001:61-65`; `db_util.TENANT`), so W1 can meet the mark.

## 4. The artifact and the hash
- **No collision by reading.** `commit_fields` (`token.py:459-489`) writes a 2-byte field count and an 8-byte length prefix per part. That encoding is injective over tuples of any length, so a 13-field and a 15-field form cannot collide.
- **Measured with my prototype against HEAD's function, loaded through `ast`:**
  - A key-less artifact hashes exactly as HEAD's does: `True`.
  - An artifact with the keys hashes differently: `True`.
  - Empty variants with a `None` mark also hash differently from the key-less form (15 fields against 13). So every artifact approved after LA-1 has a new hash value. No test or reader pins one: grep found no golden value, and nothing in `verifier/`, `proof/` or `store/` reads the artifact.
  - A non-ASCII variant survives the jsonb round trip with a stable hash: `True`.
  - Stripping both keys changes the hash, so there is no downgrade to a valid 13-field seal: `True`.
  - `variants` without `language_mark` raises `KeyError`, which fails closed.
- **The hand-built dicts stay valid.** `test_send_worker` ran 20, OK (31.0 s). `test_notify_compose` ran 21, OK (53.5 s). Both ran on the hash prototype plus the migration.

## 5. The mint and the drive
- **The 0089 guard.** `0089:81-158` is the newest body of `delivery_moves_are_lawful`; grep finds no later redefinition. Its `mutable` list is at :84-87.
- **Measured on the prototype:**
  - UPDATE of `composed_language` and of `language_marked`: both refused with "who was messaged … all history, not fields".
  - `queued → sending`: admitted.
  - Half a composition: refused by `a_composition_is_whole`.
  - Marked `fr`: refused by `only_english_is_marked`.
  - `es-MX`: refused.
  - A suppression row with NULLs: admitted.
- **The rest, by reading.**
  - `_words_for`'s five cases are sound. Case 4 conflates two kinds of reader in the record (A7).
  - `send.py:701` and `:713` are the only production minters of delivery rows.
  - The drive's refusal before the loop has the same shape as the hash-mismatch refusal (`send.py:894-899`), and only a corrupted row can reach it. It is acceptable.
  - WREN's bytes come out as `f"{rendered}\n{base}/n/{page_token}"`, which is `send.py:1008` today, provided W1's English rows are `RATIFIED_BODIES_V2` byte for byte (`test_notice_templates.py:210`).

## 6. What the machine may not do
- **Never translates.** No module under `understand/` is in §4's paths. `templates.py:137` imports from the sealed `prompts.py`, and editing `templates.py` touches nothing in it. I did not open `prompts.py`.
- **Never sends an unratified sentence.**
  - `render_body` refuses a non-ratified row (`templates.py:540-546`).
  - `BUILD_AUTHORED` variants are skipped.
  - The DRAFT mark is confined to synthetic tenants, which keeps it "never reachable by a real person" (ruling 69; ruling 138).
- **Never shows a member's language per person.** This holds only above small audiences (A6).
- **The chain.** `_move`'s seal payload (`send.py:248-251`) is unchanged. `git grep state_changed -- verifier packages/spine/proof packages/spine/store/fold.py` exits 1.
- **F-6.** Option (1) is the right default, because it can later move to (2) and (2) can never move back. The plan states (2)'s cost in its own words. It does not state the permanence of (1) itself (A8).

## 7. What a person sees
The full account is in the section below.

## 8. Witnesses, seconds, the partition, instruments, forks and makers
- **The partition.** `partition(discover()+[name], 6)` over 153 modules puts `test_your_language_or_marked_english` in shard 4 and moves 0 modules. The alternatives move 77 and 13. This matches the plan.
- **The instrument moves, measured at r17 plus the prototype:**

| Instrument | Measured | Agrees with the plan? |
|---|---|---|
| ALWAYS anchor | `108 != 106` | yes |
| RLS anchor | 65, by the test's own rule | yes |
| Access matrix | `86 != 85` | yes |
| RI triggers | `460 != 456` | yes |
| Governed foreign keys | stays **53** (`test_the_TENANCY_LAW_is_NOT_VACUOUS` passed; one failure in the module) | yes; **the brief's "53 → 54" is wrong** |
| Kept-forever, INSERT-only, ALWAYS-census set | unchanged | yes |

- **The register.** Entries 18–20 are the precedent that anchor moves owe a register entry.
- **Bound files.** `tools/stranger_sources.json` binds test and tool files only. None of them is in §4's path list, so no re-binding is owed.
- **The six "brief was wrong" items.** All six are true of the bytes:
  - `test_fictional_register.py:1-7` is the pii-lint.
  - The only production contact writers are `app.py:949` and `:962`.
  - `MERGED_FLOORS_PROPOSAL.md:66` and C `PROGRAM-PHASE-1.md:976,988` say what the plan quotes.
  - Ruling 90 is at `RULINGS_2026-09-24.md:1038`.
  - The two D-5s are at C `PLAN.md:335` and `SMS1-PLAN.md:448`.
  - `app.py:1295` and `:1307` say what the plan quotes.
  - The language grep over `db/migrations` returns only 0045:28 and 0107:58 and :146.
- **The ledger row.** It cites by date only, its id is unused on `main`, and its shape matches the SC-P1 rows.
- **The forks.** All six offer options with first and second recommendations, and each names its ambitious road. Several options carry no cost (A9).
- **Can makers build asking nothing?** Yes, with A2, A3, A4 and A12 applied.

## What a person sees
- **A reader with a ratified variant.** None exists until the founder ratifies one. SMS: the variant body, then the link. Email: the subject is the variant body. The opt-out lines stay English.
  - If that variant omits `{instruction}`, the reader silently loses the operator's typed line (A1).
- **A reader with no variant, on a fictional campus.** The English body, then "This message is in English. We do not have it in your language yet." (DRAFT), then the link.
  - Someone who reads no English cannot read the mark either.
  - "yet" promises a translation (A9).
- **The same reader on a real campus, before the founder seats the mark.** The English body, unmarked. The record is indistinguishable from an English reader's (A7).
- **An unknown or English reader.** Today's bytes.
- **The operator.** One well per variant plus a mark well, each labelled by a raw key. Counts are by class, and at small audiences they identify people (A6). The mark well does not say its sentence is unseated (A12).
- **The verifier.** Nothing new.
- **The maintainer.** A belief table nobody can ever delete (A8).

## BLOCKING
**None.**

## Advisory
- **A1. D-8 is the wrong failure for a person as the sole guard, and one failure path is missing.**
  - The missing path: a variant whose declared slots are a subset of its English sibling's renders without error and drops the operator's line or the place (`templates.py:455-471`).
  - Cure (a): `notice_variants` holds each variant's slot set EQUAL to its English sibling's.
  - Cure (b): a standing witness over every ratified release seeded in the corpus. Every non-English row has an English sibling of the same shape with equal slots, and each renders with a representative fill and passes `non_fictional_pii`. A broken variant then cannot land.
  - Cure (c): with (b) in place, keep D-8's refusal as a backstop. Without (b), prefer skipping the variant over blocking every approval of that shape on every campus. Its readers then get English, marked where the mark exists, and the operator's well shows the refusal.
  - State D-8's cost in people: who goes unwarned, and for how long.
- **A2. Restate the two-stage red per witness.**
  - W1's stage-1 red is an `AssertionError` on its own first assertion. Measured: `to_regclass(missing) -> None`, so there is no `UndefinedTable` to meet.
  - W1's stage-2 red is the GET's `words` object having no `variants` key. `extra="forbid"` refuses unknown input fields and plays no part in it.
- **A3. W2 depends on the planner choosing a sequential scan.**
  - Forced onto an index, the planner uses the PK, which returns English first.
  - Cure: choose W2's ids so that heap, PK and unique-index orders all give `de` first (for example `de.`-prefixed ids, inserted first), or assert W2 under both `enable_seqscan` settings.
  - Replace "index order" in the W1 note with "W1's insertion order".
- **A4. Give every instrument move as a delta, measured at LA-1's real base.** The deltas are +1 surface, +4 RI, +1 RLS, +2 ALWAYS, governed +0 and kept-forever +0. The absolute numbers from `e1273607` will have moved by then. The brief's "53 → 54" should be read as 53, unmoved.
- **A5. Correct, in the same landing, every sentence the widening makes false.**
  - `templates.py:353-355`: "one row per shape is a UNIQUE in 0103, so there is nothing to order by and nothing to choose".
  - The new migration should state that the base's determinism now rests on the reader's `language = 'en'` predicate, witnessed by W2. It should also say that `test_TWO_templates_for_ONE_shape_are_refused` now witnesses a per-language law.
  - `artifact_hash`'s docstring should describe the conditional fields.
- **A6. The console's composition counts identify people at small audiences.**
  - Apply the artifact's own restraint: suppress at or below `K_THRESHOLD` (`compose.py:263`), or put the question to the founder under F-6.
  - Count only rows that left for the wire. A row withheld at the drive keeps its frozen composition.
  - Say that NULL rows are excluded.
- **A7. On a real campus, D-6 records a non-English reader with no variant exactly as an English reader.**
  - Such a reader is recorded as `('en', false)` and counted as `english`.
  - So §3's "the operator can see …" holds only on a fictional campus.
  - Cure: name the residual, or record a distinct class.
  - Condition the drafted canon cell (`ARCHITECTURE.md:80-83`, "marked as English") on the seating of the mark and on F-3.
- **A8. F-6 option (1)'s own permanence is not stated.**
  - Under (1), `composed_language` is frozen by 0089 on a row that is never deleted (0070), and `member_languages` refuses DELETE and TRUNCATE.
  - No shred path exists (`compose.py:220-234`), while canon puts person-content on a class clock (`ARCHITECTURE.md:585-586`).
  - State this cost under F-6 and in §3's maintainer line, and name the weakening entry a future shred path will owe.
- **A9. Complete the costs in SR-13's shape before Batch F goes to the founder.**
  - F-2 (1): a reader who reads no English cannot read the mark. The draft's "yet" promises a pathway, which is the plan's own objection to F-3 (2).
  - F-4 (2) and F-4 (3): no cost is stated.
  - F-5 (1): the most action-critical sentence reaches a variant reader in English, inside a message in their own language.
  - F-5 (2): no cost is stated.
  - F-1 (1): state the cost in people (the member becomes "unknown"), and name the case-sensitivity (`zh-hant` and `ES` are refused, measured).
  - F-3: quote F-002(a)'s own words, "English otherwise — honestly marked".
- **A10. The "buildable now" first options are presumed rulings under rule 33.** Building option (1) of F-1, F-2, F-3, F-5 and F-6 before the founder's word should be logged in `PRESUMED_RULINGS.md` and named in the digest (SR-13 (2)). F-6 (1) cannot be reversed toward retaining less (A8).
- **A11. "SR-5's 'renders raw'" is mis-cited.** SR-5 is ruling 69's weekly turnaround. The rule that lets a word render raw is DESIGN A20/R8 and A35 (`design/console/DESIGN.md:914`), under which unmapped words are §11 flags. Name the four new raw keys, and the raw language tags, as §11 flags for the design door and the weekly batch.
- **A12. Two witness-construction details.**
  - The cite on W1's fixture rows must match `^A[0-9]+-RAT YYYY-MM-DD$` (0103:271-272). Name one that no real sitting holds.
  - The mark well should carry ruling 69's words mark, "DRAFT — not seated", beside the screen's design mark "DRAFT, not locked".

## Could not verify
- The new module's runtime and shard 4's wall time against the 1,800-second cap. No witness exists yet, and the plan did not measure them either.
- The plan's §8 queue claims about IF-2, LK-2, SB-1, AR-1, OV-1 and MB-1. I did not read those plans.
- The apply-harness `named=` probe. I reasoned about it but did not prototype it and did not run the db-apply row.
- The stage-2 reds of W1 and W5–W7. W2 and W3 are measured at the SQL level only.
- `a_language_belief_moves`. The body I prototyped is mine, written from the plan's prose.
- CaseRoom's design. That is the design door's charge.
- vitest and the web build. I made no web change.
- THE_HANDOFF §3 and §4.7, which I did not read whole.
- Any vault-held retention law that bears on A8. The vault was not opened.

## Closure
- **Container.** `spine-intake-test-pg-4821` was created and removed by `db_util` (`docker rm -f -v`) on every run. A final `docker ps -a --filter name=spine-intake-test-pg-4821` printed nothing. Four dangling volumes on the host were created 2026-09-12 to 09-15; they are not mine and I left them.
- **Processes.** None of mine is running.
- **Scratch worktree.** Restored to an empty status at `d3c31be4`, then removed with `git worktree remove` (exit 0; a worktree list count of 0).
- **What remains in `<S>/4821/`.**
  - Scripts: `probe_*.py` and `run_in_wt.py`.
  - Outputs: `probe_*.out` and `proto_*.out`.
  - Prototypes: `prototype-0129.sql` and `prototype-hash.diff`.
- **Slip, disclosed.** One read-only `python3 -B -m unittest packages.spine.tests.test_migrations` ran with the session's primary worktree as its working directory: 10 tests, 0.39 s, no container. That tree's `git status --short` was empty afterwards. I discarded the result and re-ran in my worktree.
- **Pipe, disclosed.** One probe's output was piped through `tail`. It was a probe, not a gate.
- **Refusals.** The harness refused nothing. I opened no walled path and did not open `prompts.py`.

SAFE
