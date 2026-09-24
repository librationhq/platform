# DOOR 4428 — item 1 (F-010 (A)) on post-P0 `main`

Checker: worker 4428, Claude Opus 5.5. I built none of this, and this is a report only. I wrote
nothing in the worktree or under `libration-campaign/`: `git status --porcelain --ignored
--untracked-files=all` gave the same 81 lines before and after my runs, because I ran the tests
with `PYTHONDONTWRITEBYTECODE=1`. I opened no walled path. Under ruling 89, only a BEHAVIOUR or
SECURITY finding blocks this landing.

## 0. The tip pinned

    $ git rev-parse HEAD                → ec9fb0118958b0cfdf64e320fbd00b1f9c9b2bff
    $ git rev-parse --abbrev-ref HEAD   → claude/item1-on-main-4427
    $ git rev-parse origin/main         → 555d21e45d93a373c92f6ebf99b384982c6759fc
    $ git log --oneline -3              → ec9fb011 route: item 1 (F-010 A) … / 555d21e4 shred: … / 50e5fd61 doctrine: …

- The branch is one commit over `origin/main` and touches 8 paths: the 7 code files and the maker report.
- The working tree has one modified path. It is the maker report's 7-line post-push addendum, which is not in the commit.
- All seven code files are byte-identical to `build/item1/pkg-on-p0/` (`cmp` gave SAME for each of the 7). Their sha256/16 digests:
  - `37fda8fee22207f1` apply
  - `a3a2302da83f292a` walk
  - `b91e1026fdef3056` verification
  - `cd2045df7ef0b831` pipeline
  - `4a81fad2dcc8931d` test_route
  - `8b6a230310fe7071` test_verification
  - `b90bde51f1a3bd11` test_walk_front

## 1. Behaviour against F-010 (A) and the account

The ruling I hold the change to is `FORKS.md:525-536`: *"(A) — routing seals the leaf. `route_card`
seals the leaf it routed on into `route.resolved`'s payload; attestation reads it when no
ratification exists and records the class as machine-selected; a ratification always wins … neither
a backfill from `ai_runs` nor a human door is built now …; the routing seal also carries the run's
reference so a backfill is provable; attestation's refusal on a leafless card names the gap and the
remedy as his."*

**1.1 The routing seal carries the real U2 run id, not a placeholder.** I traced the id from where it is made to where it is sealed:

1. `runs.py:670-682` runs `INSERT INTO spine.ai_runs … RETURNING run_id`.
2. `runs.py:714` returns it: `return str(run_id), output`.
3. `pipeline.py:1912` and `:1920` pass it on: `run_id, out = record_step(` then `return run_id, out`.
4. `pipeline.py:1655` and `:1823` store it: `runs[step], claims[step] = _seal(`. These are the only two assignments to `claims[step]` in `_run_pass`, so `runs` and `claims` always have the same keys.
5. Both returns carry it: `"runs": runs` at `pipeline.py:1664` and `:1879`. `run_pipeline` passes the result through unchanged (`:1421`).
6. `walk.py:137` hands it on as `issue_class_run=result["runs"]["u2"]`.
7. It is sealed in all three branches: `apply.py:350-351`, `:373-374` and `:408-409`.

The witness `test_walk_front.py:252` looks the sealed id up in `spine.ai_runs` by (card, run_id). It
requires step `u2` and exactly one u2 run, and it passed in my run.

The row that id points at does carry the leaf. The leaf is not a prose field (`runs.py:87-92`). On
the machine path it is always in the ratified release, because an invented leaf abstains
(`runs.py:474-487`).

The new subscript adds no failure mode. `walk.py:102` already subscripts `claims["u2"]`, and the
keys match.

**1.2 `override` seals neither field.** The payload at `apply.py:464-469` has only `owner_ref`,
`override_reason`, `overrides` and `_actor`. Witness TB, part (4) (`test_route.py:746`), asserts
both keys are absent, and it passed.

**1.3 The fallback runs only when there is no ratification.** This holds for every row that
production code can write:

- The ratification read (`verification.py:246-251`) is unchanged.
- `:258` sets `leaf_source="ratified"`.
- `:259` tests `if found is None or not found[0]`.
- If that is true, `:271-279` reads `literal = ANY(ROUTING_LITERALS)` with `payload->>'issue_class' IS NOT NULL`, newest first, and sets `leaf_source="machine"`.
- `ROUTING_LITERALS` is derived, not retyped (`:174-175`), from REFINEMENT (`model.py:760-761`). It resolves to `('route.resolved','route.exception')`.

One gap: `:259` also enters the fallback when a ratification row exists but its leaf is falsy. That
shape is unreachable from production code; see §2(a).

**1.4 A ratification wins in both orders.** The machine read runs only if the human read came back
empty. No timestamp comparison exists anywhere in this code. Witness RW (`test_verification.py:630`)
drives both orders with a human leaf that maps to the floor and a machine leaf that maps to
ride-back. If the precedence were inverted, the test would raise, because a weakening needs an
override reason. It passed.

**1.5 A card with neither leaf is still refused, and the refusal names the gap.** The sentence at
`verification.py:280-296` contains no row values. It names both absences, `ai_runs`, the backfill,
and "THE REMEDY IS THE FOUNDER'S". Witness PA (`:693`) and the tightened test (`:465`) both passed.

The sentence says the card "was routed before routing sealed the leaf". That is true in production:

- The only statespec edges into `active` are `routing_success` and `manual_route` (`model.py:256-269`).
- `manual_route` starts from `routing_exception`, which only `route_card` seals.
- So after this change, every production card at ('active','work_done') carries a routing seal with the key.

**1.6 `leaf_source` is truthful at this tip.** There are exactly two production callers of `route_card`:

- `walk.py:133` routes on U2's leaf and passes the run.
- `worker.py:904` (`_route_ratified`) routes on the human's leaf and passes no run.

`_route_ratified` selects only cards that carry a ratification (`worker.py:875-883`). Nothing deletes
rows from `spine.event_staging` (no `DELETE FROM spine.event_staging` exists outside tests). So such
a card always answers on the ratification read, and only machine-routed cards reach the fallback.
Note that the code infers `"machine"` rather than reading it from the seal (A5).

**1.7 Each path, against the ruling**

| path | what is sealed | what attestation does | vs ruling |
|---|---|---|---|
| walk → `routing_success` | `route.resolved` {U2 leaf, u2 run} | falls back, `machine` (MR `:577`) | exact |
| walk → unresolved → human override | `route.exception` {leaf, run}, then a leafless `route.resolved` | the fallback selects on the key and finds the exception's leaf (EO `:729`) | goes beyond the ruling's words (*"into `route.resolved`'s payload"*) but serves its purpose. Without it, every excepted-then-overridden machine card stays stuck, which is the shape F-010 was opened over. A1 |
| walk → **elevated refusal** → override | `route.exception` {reason, leaf, run, implicated_scope…} | same as above | same as above. No end-to-end witness (A6); no leak (§3) |
| ratify → `_route_ratified` | `route.*` {ratified leaf, run null} | the ratification read answers, `ratified` | exact |
| **pre-arc** card | no key | refused; the refusal names the gap and the remedy | exact |
| leafless ratification (direct INSERT only) | — | falls back to the machine leaf | differs from *"when no ratification exists"*; unreachable, §2(a) |

## 2. The two open points in the account's §9

**(a) The ratification read has no `IS NOT NULL` filter.**

The query is at `verification.py:246-250`:

    SELECT payload->>'issue_class' FROM spine.event_staging
    WHERE tenant_id = %s AND card_id = %s AND literal = ANY(('claim.ratified','claim.reratified'))
    ORDER BY created_at DESC, staging_seq DESC LIMIT 1

It is followed by `:259  if found is None or not found[0]:  → fallback`.

- A leafless ratification cannot win. `not found[0]` sends a NULL or `""` leaf to the fallback, so no null leaf is ever attested.
- It does not block the fallback either. The fallback runs.

These are the row shapes where it matters:

- (i) The newest row is `claim.reratified {"issue_class": null,…}`, and the card has `route.resolved {"issue_class":"access.entrance",…}`. The card attests on the machine leaf with `leaf_source: machine`. Before item 1, this card was refused.
- (ii) As (i), plus an older `claim.ratified {"issue_class":"condition.security_hardware"}`. The human's older leaf is bypassed and the machine's is used. That contradicts "a ratification always wins".
- (iii) A leafless ratification and no routed leaf. The card is refused, but the sentence wrongly says it "was routed before routing sealed the leaf".

**Production code cannot produce any of these rows:**

- The only `operator_ratify` commit is at `ratify.py:335`.
- Before it, `ratify.py:181-184` refuses an issue_class with no visible character. `reasons.py:94-102` returns False for None, `""`, whitespace and invisible-only strings.
- The console route also requires `min_length=1` (`console_api.py:971`).
- No SQL or script writes `claim.*` into staging. I grepped `db/`, `scripts/`, `tools/` and non-test `packages/`.
- Only a direct INSERT (a test, or a compromised writer) can make such a row.

**Classification: moot at this tip. Advisory hardening, not blocking.**

**Recommendation:** change `verification.py:259` to `if found is None:`, so the fallback runs only
when no ratification row exists. The existing `:280` raise then refuses a ratification that has no
visible leaf, closing that case safely, as the code did before item 1. That makes "a ratification
always wins" hold inside `verification.py` itself. It also keeps this read consistent with
`worker.py::_ratified_claims` (newest wins).

Adding `IS NOT NULL` to the ratification read instead would skip the newest ratification. It would
then seal an older human's leaf, one that the newest act had superseded. Whichever fix is taken, add
one witness: a leafless `claim.reratified` inserted directly on a machine-routed card must be refused
and must write nothing.

**(b) Should `verification.class_selected` point at the routing seal?**

*What it carries today* (`verification.py:311-329`):

- `class` (always `operator_attestation`), `leaf`, `leaf_source`, `reason_code`, `evidence`, `actor`, and `_actor` (human).
- On a weakening, also `override{old,new,actor,reason,evidence}`.
- It carries no pointer to the seal that supplied the leaf, and no run id.
- `verification.confirmed` (`:357-360`) carries only class, leaf and reason_code. It has no `leaf_source`.

*The headline.* At this tip, "Verification: {class} chosen by {actor}." is a draft
(`exchange/SEATING_DRAFTS_2026-09-02.md:61`), and `web/src/console/lexicon.ts:273` maps the word to
`null`. If it is seated, it is true of what it names: the class is the floor, and the attesting
human selected it. It says nothing about the leaf.

*What an export reader would conclude.* They see a human actor and `leaf_source: "machine"`, so they
learn that the issue class was the machine's. But this event cannot tell them which seal or which
run supplied it. To find out, they would have to re-apply the code's rule: take the newest `route.*`
on the card before this event that carries `issue_class`, skipping the override's leafless seal.
Then they would have to resolve `issue_class_run` in `ai_runs`, which the bundle does not contain.

`verifier/EXPORT_FORMAT.md` explains payloads only for the `claim.*` supersession (`:193-258`). It
documents neither `leaf_source` nor this rule.

On the console, the ledger renders payload keys and never values (`console/ledger.py:57-62`). So an
operator sees the headline and the bare key `leaf_source`, and cannot see the machine case at all.

*Recommendation: not blocking.* The ruling's "records the class as machine-selected" is met by
`leaf_source`.

- Do not copy `issue_class_run` into this event. That would be a second copy of a value that is already sealed once.
- If the founder wants the record to prove itself, add a `leaf_seq`: the chain `seq` of the seal that answered (ratification or routing), and null while that seal is unfolded. `supersedes_seq` is the precedent (`ratify.py:334`; `EXPORT_FORMAT.md:212-230`). Then document `leaf_source` and `leaf_seq` in `EXPORT_FORMAT.md`.
- The headline's machine case needs the founder's own words, because the console shows keys, not values.

## 3. Security and tenancy

**The new read is fenced.**

- The fallback SELECT is the only new SQL statement in the diff; a grep of the added lines finds one `cur.execute(`.
- It runs on the same cursor and in the same transaction as `assert_session_tenant(cur, tenant_id)` (`verification.py:208`), under the card's `FOR UPDATE` lock (`:210-212`).
- It filters explicitly on `tenant_id = %s AND card_id = %s`, and it is parameterized.
- The change adds no INSERT, UPDATE or DELETE, and no new route, grant or connection.

**RLS is unchanged by item 1.** The console's `_conn()` runs as `postgres` (rolsuper/rolbypassrls,
per `console_api.py:317-333`), and that was already true for every console act. The tree's
equivalent fence applies to the new read exactly as it does to the ratification read beside it:
`assert_session_tenant` plus an explicit tenant predicate.

**The new sealed fields carry no person-data.**

- On the machine path, `issue_class` is a leaf of the ratified release (`runs.py:474-487`).
- On the ratified path, it is the operator's typed string, which is already sealed in `claim.ratified` on the same chain. That is a duplicate, not a new exposure.
- `issue_class_run` is a uuid string.
- The ledger renders keys only.
- The vendor work-order packet reads only explicit keys (`reached`, `unknown_entities`, `graph_release`; `workorder/store.py:95-110`). Neither new key reaches a vendor, whether the card is elevated or not.
- The 409 refusal sentence is static.

**Fixtures are fictional.** Every fixture string in the added tests already exists on `main`:

- the handle at `test_verification.py:87`;
- the `@example.edu` reporter address at `:218` and `:654`;
- the dispatch handle at `:229`;
- the asset and seat references.

The fixed UUID literal at `test_route.py:761` cannot match `pii.PHONE` (`pii.py:55-67`: a bare run
must start with [2-9] and must not sit next to hex digits).

**No sealed file and no migration.** None of the 8 paths is in `SEALED` (`tools/session.py:108-121`),
and no path is under `db/`.

**P0 is intact** (#177, `555d21e4`, "shred: a model's paraphrase gets a home a shred can reach", 16
files per `git show --stat`).

- Only `understand/pipeline.py` is touched by both.
- P0's two hunks there are docstring-only (`@@ -914`, `@@ -1098`; `+13 −5`). Item 1's hunks start at 1541.
- All 13 lines P0 added are present at HEAD, and no line P0 removed comes back.
- `record_step`'s contract is unchanged (`runs.py:714`).
- Item 1 touches neither `runs.py` nor `envelope.py`, so `ai_prose`, which is keyed on the same run id, is untouched.

## 4. Tests (Python 3.14.3, psycopg 3.3.4, from the worktree root, run in this order)

    $ PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4428 python3 -m unittest -v packages.spine.tests.test_route
    Ran 29 tests in 45.891s
    OK                                            (rc=0; 29 × ok)
    $ … packages.spine.tests.test_walk_front
    Ran 5 tests in 18.294s
    OK                                            (rc=0)
    $ … packages.spine.tests.test_verification
    Ran 14 tests in 18.444s
    OK                                            (rc=0)
    $ docker ps -a --filter name=spine-intake-test-pg-4428
    CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES
      (header only — its own tearDownClass removed it; `docker rm -f -v` not needed, not run)
    $ … packages.spine.tests.test_living_loop      ← the closure module the maker did not run
    Ran 18 tests in 28.205s
    OK                                            (rc=0; 18 ok markers, 0 skipped; two ResourceWarnings, not failures)
    $ docker ps -a --filter name=spine-intake-test-pg-4428   → header only

I touched no other container.

**The closure check exercises the new seam.** The living loop's crown test walks a card from
`received` to `active` through the real worker in one beat (`test_living_loop.py:643-650`). That goes
through `walk.py:137`. It then requires `route.resolved` in the folded chain with `quarantined == 0`
(`:716-727`). So the new payload keys fold cleanly.

**Nothing was weakened.** Test counts from main to HEAD: 28→29, 10→14, 4→5. The only removed test
lines are the old import, the old failure message and the old substring pin. No skip, xfail or
vacuous assert was added.

**Each new witness can fail for the behaviour it names:**

- MR: needs the fallback, and `machine`.
- EO: needs the fallback to select on the key.
- RW: needs the human read to run first.
- PA: needs the refusal text.
- TB: all three branches and `override`.
- AI: resolves the run to the u2 row.

`_walk_to_work_done` also asserts that the card has no `claim.*` rows, so the machine witnesses
cannot pass by accident.

**The tightened test does tighten.** The old pin, "no ratified issue class", cannot survive the new
sentence. The new pins require both absences, the remedy named as the founder's, and "backfill".
That test's card has no routing seal, so it pins the message, not the fallback; MR and EO cover the
fallback.

There are construction gaps, all advisory; see A4 and A6.

## 5. Which maker claims held, and which did not

**Held (MAKER-REPORT-4427):**

- The tip.
- `eb18e29` and `origin/main` are identical on the six non-P0 paths (`git diff --stat` prints nothing).
- Since `92c19335`, only `555d21e4` touches the seven paths.
- B (`0812964c…`) is not in the repo.
- All seven numstats, line counts and digests.
- `pipeline.py` is `40 16` in 8 hunks against `92c19335`.
- P0's change there is 2 docstring hunks, `+13 −5`.
- The test counts, with all tests OK (I reproduced 29/5/14).
- The container was gone after `test_verification`.
- No sealed file and no migration.
- The trailer's `exchange/RULINGS_2026-09-24.md` is not on `origin/main`. It is on `origin/claude/checkpoint-continuation-20260923`, e.g. `3fb1418e`.

The account's §9.1 premise also held: the invariant lives only in `ratify.py`.

**Did not hold exactly.** All are trivial and change nothing:

- §4.6 gives a hunk header of `@@ -511,6 +572,202`. Both `git diff` and `diff -u` print `@@ -512,6 +573,202`.
- §6 cites `stop_db` at `test_verification.py:141`. It is at `:142`; `:141` closes the connection.
- §4.3's `-92,8` and `-124,7` headers match `diff -u`, but `git diff` prints `-92,7` and `-124,6`. The totals are the same.

**Not established by the maker:**

- Closure beyond the three modules. `test_living_loop` is now green on this tree (my run). The account's 80-module closure has still not been re-run on this tree.
- I did not re-drive the account's twelve mutants. My reading agrees that each named witness catches its mutant. M12 is caught by PA through the refusal text. PA cannot catch a build that reads `ai_runs` (A4).

## BLOCKING (behaviour or security)

none

## Advisory

- **A1. The ruling names `route.resolved`, but the build also seals the leaf and run into `route.exception`.** This covers both exception branches (`apply.py:348-358`, `:406-415`), and attestation reads either literal. It is faithful to the ruling's purpose. Say so in the landing record so the record and the code match. This is also what lets elevated and excepted cards that a human then placed attest on the machine's leaf.
- **A2. §9(a): moot.** Recommended fix: `if found is None:` at `verification.py:259`, plus the witness described in §2(a).
- **A3. §9(b): not blocking.** Do not copy the run id. Optionally add a `leaf_seq` pointer and document it in `EXPORT_FORMAT.md`. The headline's machine case is the founder's wording.
- **A4. PA cannot show that attestation does not read `ai_runs`.** Its card has no `ai_runs` row (`test_verification.py:693`). Today that negative rests only on reading the code: `verification.py` has six SQL statements, and none names `ai_runs`. Recommendation: seed a u2 run whose leaf has a map row, and still require refusal.
- **A5. `leaf_source="machine"` is inferred from "no ratification".** The code never reads it from the seal. It is true today only because the one caller that passes no run routes ratified cards. If another such caller appears, derive the value from the seal (a run is present means machine) or refuse.
- **A6. Three edges have no witness:**
  - elevated refusal → override → attest, end to end;
  - newest-first ordering among several routing seals (a card re-routed after `reopen_verdict_error`, `model.py:341-350`);
  - a JSON-null `issue_class` (`->>` vs `?`). No production writer makes one.
- **A7. Stale docs:**
  - `console_api.py:3129-3131` and `:3150` still say the ratified leaf is read, list "an unratified leaf" as a refusal, and give a `class_selected` field list without `leaf_source`.
  - `test_verification.py:28-31` (the module docstring) and the test name at `:465` ("neither_can_an_UNRATIFIED_card") now misdescribe the behaviour.
- **A8. Attribution.** The comment at `verification.py:314-318` credits the founder with reasoning ("The founder's weight was never on…") that comes from the recommendation he selected (`FORKS.md:515-518`). Per `3_Engineering.md:515`, cite the record instead.
- **A9. Where the trailer's record lives.** The Landing-Basis record resolves on a work branch, not on `main`. The maker disclosed this. Land it with, or before, item 1 if a main-resolvable citation is required.

## What I could not verify

- A Python 3.12 run, which is CI's pinned interpreter. I did not run one.
- The account's 80-module closure, the gate or oracle, `test_fictional_register.py` and `test_human_act_actor.py`. I did not run them: some are walled and the rest are outside the four modules I was given.
- The account's M1–M12 mutation table. I did not re-drive it; my conclusions come from reading only.
- Whether the headline is seated in the founder's sheet. `sheets/` is walled, and at this tip the headline is only a draft.
- The live database's role posture. I took it from the code comment and did not measure it.
- The text of ruling 89 or of the 2026-09-24 selection. I did not open them.
- How many pre-arc cards exist in production. That count is unmeasured (`FORKS.md:486-490`, `:521-523`).

SAFE
