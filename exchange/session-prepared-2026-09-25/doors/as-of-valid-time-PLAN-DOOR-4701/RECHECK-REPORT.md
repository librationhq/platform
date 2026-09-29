*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

*Saved by the orchestrator from door 4701's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

## Basis

- **W2** (`~/.codex/worktrees/platform-landing/Libration AI Platform`):
  - HEAD is `0425c9f981a8cb5e9e357b9ec8c92dd5ebb8d3a5`, tree `0d02499a5070649507042c486ed2c5c3cb32dbc3` (`git rev-parse HEAD^{tree}`), and `git status --short` is empty.
  - `git rev-list --count origin/main..HEAD` returns **147**.
  - `git diff --stat 1be34465 HEAD` shows one file, `test_governed_handoff_races.py`, +32/−1. Every anchor I cited in my first report sits in a file unchanged since then.
- **C** is at `e0c276f7`. It moved forward from the plan's `07e61b7f`; the rulings file is append-only.
- **Effort:** extra-high, as my definition pins; the founder asked for high. I ran as defined.
- **What I ran:** read-only commands only. No container, no database test, nothing edited, no agent spawned.
  - New scratch file: `…/scratchpad/4701/stamps.py`, which classifies the insert sites that write the mirror.
  - No `cd` in any chain, and every repo-wide search this run carried the walled-path exclusions or was scoped to named directories.
- **Two errors in my first report, corrected here:**
  - Its count "64 sites in 49 files" came from `git grep -c -i 'INTO spine\.memberships\|INTO {TABLE}'`. That pattern also matched `test_assignment.py`'s four `INTO {TABLE}` inserts, and there `TABLE = "spine.assignment_states"` (`test_assignment.py:34`). The site count was true of the command but not of the mirror.
  - Its "no product writer" grep used `\s` inside a `-E` pattern, which git grep's ERE does not treat as whitespace, so its empty output was not evidence. Re-run with `-P` (`INTO\s+spine\.memberships`, walled paths excluded), it prints only `REHEARSAL.md:173`, a markdown sample. The conclusion stands.

## What I read

- **The plan:** `S/4693/PLAN-V2.md`, whole (537 lines).
- **The ruling:** PR-139, whole (`C/exchange/PRESUMED_RULINGS.md:1517–1523`).
- **The measurement:** `probe.sql` (47 lines), `probe.out` (90 lines) and `psql-exit.txt` (`psql exit=0`).
- **Re-read in W2 at `0425c9f9`:**
  - `test_tenancy_guard.py:120–262` and `:603–713`;
  - `tenancy.py:100–123`;
  - `test_criteria_people.py:22–25` and `:531–578`;
  - `test_living_loop.py:70–130`;
  - `stranger_capture.py:1–40`;
  - `tools/archmap.py:114–118`;
  - `DECISIONS.md:84–88` and `:103–107`;
  - `test_assignment.py:30–36`;
  - `test_journey_1_member_reports.py:147` and `:280–287`;
  - `test_journey_2_operator_accepts.py:284–291`;
  - `test_migrations.py:136`;
  - `db/apply_harness.py`'s `named=` entries.

## A. B1: the session refusal's witness, W4(b)

**CURED. The sabotage bites, and the plan's reasoning is true of the bytes.**

On the witness's connection (`psycopg.connect(db_util.DSN)`, which is `postgres`, `test_living_loop.py:420`), delete `assert_session_tenant` from the new function and walk what remains:
- Guard 1 (timezone) and guard 2 (places) pass on valid input.
- `assert_active_card` asks `spine.cards WHERE tenant_id = %s AND card_id = %s` and never reads the session (`people.py:248–249`). A superuser bypasses row-level security even under FORCE, so T1's live card is found with the session unset or set to T2.
- Both statements carry `tenant_id = %(t)s` = T1 (plan §1.1 items 5–6), and neither calls `spine.current_tenant()`. Statement 1 returns living.NOW as the minimum, and statement 2 returns rows.
- `test_tenancy_guard`'s first tooth is a module-wide text check (`:581–582`), already satisfied by `resolve_people`'s call (`people.py:370`), so it cannot see the new call site.
- So `assertRaises(ValueError)` fails, which is a FAIL.

The expected substrings are real:
- "no tenant context" is at `tenancy.py:104`.
- "different campus" is formed by the adjacent literals `:118–119` ("…about a different " + "campus. …"). The incumbent witness already asserts it (`test_criteria_people.py:564`).

`set_config('app.tenant_id','',false)` reading as NULL is the incumbent idiom (`test_criteria_people.py:566`, "`nullif(…, '')` ⇒ NULL"). The plan also restores the session in `finally` and keeps a positive control.

The plan scopes its harm claim correctly: "the only belt on a superuser or BYPASSRLS connection" (§1.1 guard 3). On a NOSUPERUSER role, the incumbent docstring (`test_criteria_people.py:538–550`) shows the card check fails closed, and the cost is then the reason given, not the answer.

## B. The SQL as it will now run

**It passes both checks as written, subject to two maker cautions the plan already states.**
- **One placeholder style, named throughout.** psycopg is pinned at 3.3.4, which refuses mixing (`_queries.py:437–440`).
- **Statement 2 is one AST constant.** It is written as adjacent string literals, and Python concatenates those at parse time into a single `Constant`.
- **Tooth two** (`:199–262`) finds `FROM spine.memberships` in each statement.
  - `spine.memberships` is in `_tenant_tables()`, because `0050:129` matches `ALTER TABLE\s+spine\.(\w+)\s+FORCE ROW LEVEL SECURITY` (`:186–190`).
  - `_SCOPING`'s `%(?:s|\([^)]*\)s)` matches `tenant_id = %(t)s` in the same constant.
  - Both statements pass.
- **The refusal messages the plan drafts** ("…later than the database clock…", "…nothing was mirrored anywhere on this campus at or before known_at; this refusal is campus-wide…", "…not one string", "no place was asked about…"):
  - none contains `FROM|JOIN|UPDATE|INTO` followed by `spine.` (`_TOUCHES`, `:212–218`);
  - none contains `spine.current_tenant()` or `current_setting('app.tenant_id'` (the private-copy test, `:707–708`).
  - Docstrings are subtracted by both tests (`:232–234`, `:701–706`).
- **The plan's two cautions** (§1.1): no f-string or `+` assembly, and no message that names `…INTO spine.…` or similar. Both are exactly what those tests key on.
- **The plan's messages are drafted with ellipses**, so the maker writes the final text. Only the build maker's green run of `test_tenancy_guard` settles it; the plan's done-condition requires that run (§8).

## C. The build-free run

**At import: nothing can raise.**
- `from packages.spine.criteria import people` imports an existing module. The file already imports names from it (`test_criteria_people.py:18–19`). No module-level name `people` exists in the test file to collide: `grep -n -w people` shows only comments and strings.
- `from packages.spine.tests import test_living_loop as living` has an exact precedent (`test_journey_1_member_reports.py:147`). `test_living_loop`'s module level is imports and constants (`:70–130`, `:196–257`). Its `stranger_capture` import is inert: "unset capture is entirely inert. No discovery hook, patch, environment reader…" (`stranger_capture.py:1–5`).
- A module object is not collected by the unittest loader, so `LivingLoop` does not run twice.

**In `setUpClass`:** `start_db`, `prepare_living_campus` (incumbent, green) and the T2 tenant insert (`ON CONFLICT DO NOTHING`). The T2 membership row moved into W1 ③ through `_write`, so none of the second unit's sabotages can error there except `member_ref`, which is H below. Nothing here names a new product symbol.

**In the tests:** each goes through `_fn()` first. W1's ①②③ are incumbent code and SQL. A presence `assertTrue` failing inside or outside `assertRaises` is a FAIL.

**Two construction gaps can still produce a first failure elsewhere, or an ERROR after the build** (A2, A3):
- **The live card for W2–W5 is not created anywhere.**
  - `setUpClass` makes none: `prepare_living_campus` creates no card (`:404–498`), and W1's card is created inside W1.
  - If a maker hands W1's card to later tests through class state, an order where W2 runs first raises `AttributeError`, an ERROR, after the build.
- **The bare name `NOW` in the witness module is `test_criteria_people`'s** `datetime(2026, 8, 4, 12, 0)` (`:25`), not living's `datetime(2026, 8, 12, 14, 0)` (`test_living_loop.py:107`).
  - Written bare, as §5 writes it, the history's first supersession at NOW+1h is earlier than the fixture's `mirrored_at`.
  - `superseded_at >= mirrored_at` (`0051:85–86`) then refuses it. That is a FAIL at ③, not at `_fn()`.
  - The witness maker's own done-condition (§8: "every test a FAIL at `_fn()`'s assertion") would catch it, but the plan should say `living.NOW`.

**The ride-back and SMS paths:** unchanged from my first report. U1-W touches only `test_criteria_people.py`, and U1-B touches `people.py` plus the map.

## D. The name and the docstring's first line

- **The name is free and names what it filters on.** `git grep -i 'believed_at\|MembershipBelief\|WhatWasTrueAtT'` over the tree, walls excluded, prints nothing.
- **The first line is right in content:** "belief is `mirrored_at`/`superseded_at`, never the column `as_of`".
- **One mechanical catch.** The map prints the first *physical* line: `_first` returns the first non-empty line of `splitlines()` (`tools/archmap.py:117–118`).
  - The plan's sentence is about 150 characters, and `people.py`'s longest line today is 84 (`awk` max-length).
  - Wrapped in the file's style, the map would print a fragment that ends before "never the column `as_of`".
  - No line-length gate exists (`git grep` for `max-line-length`/`E501` finds only `# noqa` comments). Either keep it on one physical line or shorten it so the clause survives (A4).

## E. FF-12: writer stamps or database-stamped belief

**The fork is real (PR-139 (3)), and the three options are real.** Every claim below was checked against the bytes.

- **"Of 60 insert sites that write the mirror, 59 stamp `mirrored_at`": CONFIRMED.**
  - `python3 …/4701/stamps.py`, which uses `git grep -P 'INTO\s+(spine\.memberships|\{table\})'` minus `test_assignment.py`, prints `sites 60 stamping 59 files 48 files_stamping 47`. The one non-stamping site is `test_rls_probe.py:130`.
- **"4 supersession sites": CONFIRMED.**
  - `git grep -n -i -P 'UPDATE\s+(spine\.memberships|\{TABLE\})' -- packages/spine/tests` prints `test_confession.py:2875`, `test_living_candidate.py:215`, `test_memberships.py:382` and `test_reassess_identity.py:90`.
  - The only other matches are `test_memberships.py:374`, a rewrite the trigger refuses, and `test_rls_probe`'s generic updates.
- **"4 bound files": CONFIRMED.** Of the 47 stamping files, the bound ones are journey 1, journey 2, `test_living_loop.py` and `test_third_party_verifier.py`.
- **"The refusal rule touches 49 files": WRONG.** 47 files stamp their own `mirrored_at`, and 48 write the mirror at all. The 49 is my first report's grep count, which included `test_assignment.py` (a different table). The plan corrected the site count but relayed my file count (A5).
- **(b)'s cost is true to the bytes.** Replacing 0051's function is L6's `CREATE OR REPLACE FUNCTION`, which needs an `ALLOWED_WEAKENINGS` entry (`test_migrations.py:136`) and a `named=` re-witness in `db/apply_harness.py`.

**(c) — a database-stamped column beside the writer's — is sound as the first recommendation.** It is canon's own word ("append-only rows, `recorded_at`…", `ARCHITECTURE.md:1801–1802`), and it keeps the source's claim. Its stated costs are right but incomplete:
- **An instrument moves.** A new trigger is an ALWAYS trigger in this repo's idiom and moves test_migrations' 104 anchor. Folding it into 0051's function instead is the same L6 ceremony (b) names.
- **The trigger must overwrite or refuse writer-supplied values for the new columns.** 0051's rewrite check compares a fixed column list (`0051:111–117`), so without that, a writer could set them before supersession.
- **What it costs the read this unit builds — more than "W1 would be rewritten":**
  - The predicate, refusal (b)'s minimum and the row type move to the new pair.
  - No witness, and none of G-A9-b's 1,000 histories, can be written at chosen belief times any more. Each history is written in real time, one transaction per step, with every K read back by `RETURNING`. "The clock moved" becomes a witness failure mode.
  - §1.3's interface for G-A9-b changes.
- **One benefit the plan does not name, which strengthens (c):** only under (c) can the read be asked "what did the system believe when it sealed this assessment" at the snapshot's own database-stamped `created_at` (`0006:143`).
  - Under (a), fixture and adapter `mirrored_at` values sit on the writer's clock, so W1 must ask at the domain `NOW` rather than at the seal's time.

The plan's (c) cost of "one follow-on unit, no fixture or bound file changes" holds. `test_rls_probe` fills only NOT NULL columns that have no default (`:121–131`), so defaulted new columns do not touch it.

**Completeness.** A pair-free side log of `membership_id` and database times is a variant of (c), not a fourth option. None of (a)–(c) establishes commit-time visibility or authenticated time; the plan says so for the first.

## F. FF-11, as the measurement corrects it

**The measured facts are cited truthfully, error by error, against `probe.sql` line numbers:**

| Plan's claim | `probe.out` | `probe.sql` |
|---|---|---|
| PostgreSQL 18.6 | `:4` | |
| btree_gist 1.2–1.8 and pgcrypto 1.3–1.4, `superuser t`, `trusted t` | `:10–18` | |
| 42704 without the extension | `:22` | `:8` |
| table created with the extension | `:26–27` | |
| three 42601 syntax errors | `:30`, `:34`, `:38` | `:14`, `:15`, `:16` |
| the echo slip truncates only the heading | `:42–43` | `:17` |
| 23P01 on a live overlap, DETAIL printing member and place | `:49–54` | `:26` |
| 23505 answers an identical row first | `:55–60` | `:28` |
| a different source, a correction and adjacent terms admitted; 5 rows, 4 live | `:62`, `:64–65`, `:67–68`, `:71` | |
| 0 SECURITY DEFINER functions | `:77` | |
| a NOSUPERUSER owner with CREATEDB created it in its own database | `:83–87` | `:42–45` |

**"What remains his" is stated exactly.** It is a second extension as a deployment prerequisite, with a verify line beside pgcrypto's in his runbook (`infra/README.md:71–73`). RDS is named as not measured.

**Two sentences claim a little more than the output shows** (A6):
- **"(c) `WITHOUT OVERLAPS` — measured not viable".** Measured: it cannot be partial, cannot take an expression, and cannot appear in `CREATE UNIQUE INDEX`. A stored generated range column that is NULL when superseded was not probed. It would need the same extension and a new column under the carve-out's column pin, so the founder's question is unchanged.
- **"The planned constraint behaves as designed" (`:49–71`).**
  - The probe ran on a replica table `m` in schema `public`, without 0051's trigger, RLS or foreign key.
  - Its supersession and correction ran as two autocommit statements (`probe.sql:32–33`). Supersede-then-insert *in one transaction* — the writer contract, and W1 ③'s tam step — was not measured.
  - My understanding is that it works, because the exclusion check does not treat a tuple the same transaction has already updated as a conflict. The second unit's own run settles it.

**One precision to add.** The deploy migrates as "the schema owner" (`infra/migrate.sh:28`), and whether that role owns the database is open (Q8, `:31–35`). The exact claim is that btree_gist needs the same privilege 0092's pgcrypto already needs, since both are measured trusted.

## G. What ledger row G-A9-a may claim after the first unit

**The plan's §2 states it exactly, and I confirm it:**
- **(i) System time:** a W2-only stored-`recorded_at` selection that disclaims being "a reconstruction of knowledge at T". The first unit leaves it unchanged.
- **(ii) Memberships:** a library read over *writer-asserted* belief stamps. Rows only, inside an active card, no route; witnessed by W1–W5, with W1 not an E\* test.
- **(iii) The graph:** nothing. It has no valid-time axis (`0031:57–64`).

No row is promoted. G-A9-a stays RED on `main` with its floor UNMEASURED, and `test_capability_ledger.py:652–655` refuses RED-with-mechanism unless the row says "in flight". After the second unit, G-A9-c would hold a 23P01 leg over one table, not the floor's four domains.

## H. The one sabotage named as un-FAIL-able: dropping `member_ref` from the key

**Naming it is enough. The reason given is wrong.**

"Cannot be made a FAIL without changing a bound file" is not true:
- The witness class could catch `psycopg.Error` around `living.prepare_living_campus(cls)` in `setUpClass`, keep it, and `self.fail(...)` in `setUp`.
- Python's unittest reports a `failureException` raised in `setUp` as a failure, not an error.

It need not be done, though. The doctrine's signal test (§1, S2) is already met elsewhere: journey 1 (`:280–287`) and journey 2 (`:284–291`), both in E\* by §8.9, insert every resident at HALL with the same relation, source and open window. Their own `setUpClass` goes red under this sabotage, and so does every multi-resident fixture in the suite. The sentence should read "not made a FAIL here: E\* journeys 1 and 2 refuse it in their own setUpClass" (A7).

## I. What version 2 does that my first report did not foresee

- **Refusal-edge sabotages still redden W1 as ERRORs.**
  - "Refusal (b) `<` → `<=` → q1" makes q1 raise `ValueError` in the body of W1, which is an ERROR, not a FAIL.
  - A "future-check" sabotage would do the same.
  - The plan converts unexpected errors to FAILs for history writes (`_write`) but not for the queries. The query helper should turn an unexpected `ValueError`/`TypeError` into `self.fail(...)` too (A1).
- **D12, "stamps as stored now".** An answer "as believed at K" carries `superseded_at` values later than K, which the system did not hold at K.
  - The docstring states it (§1.1), so it is not wrong.
  - Recommend recording in the docstring that post-K stamps are present, or choosing the second option: show a `superseded_at` later than K as NULL. Either way the in-test reference must model the same choice (A8).
- **The `None`-safe sort key** `tuple((v is None, v) for v in t)` is sound. Equal elements are compared with `==`, so `None < None` is never evaluated, and each field position holds a single type.
- **W5(b)'s "bites by message identity" is correct.** With the timezone check deleted, a naive `known_at` first meets Python's comparison against the database clock, whose `TypeError` text does not contain "known_at".
- **The T2 row now moves from `setUpClass` into ③ through `_write`.** This turns the second unit's "drop tenant_id" sabotage into a FAIL — an improvement.

## BLOCKING

**None.**

## Advisory

- **A1. Wrap W1's queries in a helper that converts unexpected refusals into FAILs.**
  - Have `_ask` convert an unexpected `ValueError`/`TypeError` into `self.fail(...)`, naming the query.
  - Otherwise the sabotages at refusal (b)'s edge and at the future check redden W1 as ERRORs. `_write` already does this for history writes.
- **A2. Create T1's live card in `setUpClass`** (the `ResolvePeople` idiom, `test_criteria_people.py:50–51`, base `'triaged'`).
  - W2–W5 use it. W1 keeps its reported card.
  - No witness may depend on another test's state or on method order.
- **A3. Write `living.NOW`, `living.T1`, `living.HALL` etc. explicitly** in §5 and in the interface's fixture list.
  - The witness module's own `NOW` is 2026-08-04 12:00Z (`test_criteria_people.py:25`); living's is 2026-08-12 14:00Z (`test_living_loop.py:107`).
- **A4. Make the map carry the whole clause.** Either put the first docstring line on one physical line or shorten it so "never the column `as_of`" survives. The map prints the first physical line only (`tools/archmap.py:117–118`).
- **A5. FF-12(b): correct "49 files" to 47** (48 files write the mirror; `python3 …/4701/stamps.py`).
  - The 49 was my first report's count, which included `test_assignment.py` (`TABLE = "spine.assignment_states"`, `:34`). Correct it before the founder's digest.
- **A6. FF-11 and §1.2: say exactly what the probe measured.**
  - `WITHOUT OVERLAPS` was measured not viable as a partial constraint, over an expression and in a unique index. A generated-column variant is unmeasured and would need the same extension plus a column change the carve-out pins.
  - "Behaves as designed" was measured on a replica table without 0051's trigger, with the supersession and the correction in separate statements. Supersede-then-insert in one transaction — the writer contract, and W1 ③ — is unmeasured, and the second unit's run settles it.
- **A7. Replace the `member_ref` sentence (H).** Write "not made a FAIL here: E\* journeys 1 and 2 refuse this sabotage in their own setUpClass (`test_journey_1_member_reports.py:280–287`; `test_journey_2_operator_accepts.py:284–291`)", not "cannot be made a FAIL without changing a bound file".
- **A8. D12: the answer carries post-K stamps.**
  - Keep the first option with its docstring sentence, or choose the second (NULL a `superseded_at` later than K).
  - The in-test reference must model whichever is chosen.
- **A9. FF-12(c): complete its costs before the founder reads it.**
  - A new ALWAYS trigger moves the 104 anchor, or folding it into 0051's function is L6's ceremony.
  - The trigger must overwrite writer-supplied values in the new columns.
  - No witness or G-A9-b history can be written at chosen belief times any more; K is read back by `RETURNING`.
  - Add its benefit too: only under (c) can the read be asked at a sealed snapshot's own `created_at`.

## Could not verify

- **All from reading, none run:**
  - every first red and every sabotage outcome;
  - the beat drafting once with `errors == {}` on this campus;
  - one snapshot per card;
  - q1 equalling the snapshot's membership refs after the intersection;
  - whether the maker's final message texts pass `test_tenancy_guard`.
- **Not measured, by me or by the probe:**
  - an exclusion check waiting on a concurrent transaction;
  - supersede-then-insert in one transaction under the constraint;
  - a generated-column `WITHOUT OVERLAPS` variant;
  - whether NULL is admitted in a `WITHOUT OVERLAPS` UNIQUE column;
  - which btree_gist version `CREATE EXTENSION` installed;
  - RDS support, and whether the deploy's migration role has CREATE on the database;
  - runtimes and the second unit's apply cost.
- **A reading, not a run:** the absence of live same-key overlaps across the 60 fixture sites.
- **Not checked:** in-flight units other than the local branches my first report diffed.

SAFE
