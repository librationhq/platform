*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

*Saved by the orchestrator from door 4701's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

## Basis

- **W2** (`~/.codex/worktrees/platform-landing/Libration AI Platform`) is at `1be34465a26686865a02027b66069b2bfc4de706`, the expected tip, and has not moved (`git rev-parse HEAD`). `git status --short` is empty. `git rev-list --count origin/main..HEAD` returns **145**.
- **Records checkout C** is at `82e45df5`. It has moved forward from the plan's `e8cfdca3`. I read PR-126, PR-132 and PR-135 whole at `82e45df5`, and I read INV-4681 Part 4 unit 7 (`REPORT.md:376–386`).
- **Effort.** My definition pins extra-high and the founder asked for high. I ran as defined; I can only state the setting, not observe it.
- **What I ran.** Read-only commands only. I ran no test, started no container and edited nothing anywhere.
  - Scratch files, all under `…/scratchpad/4701/`: `shards.py` (imports `evals/statespec_shards.py` read-only) and `sites.txt` (grep context).
- **Slips, disclosed.**
  - One command began with `cd /private/tmp 2>/dev/null;`. That is a `cd` in a chain, against the brief. It only preceded a read-only Python classification of insert sites, and nothing changed.
  - One broad `git grep` over `exchange/` excluded `founder-lane` and `sealed-lane` but carried no `*DOSSIER*` pathspec. The harness saved its full output to a file, which I did not read. `git ls-files -- exchange/ | grep -ic dossier` returns **0**.
  - No walled path was opened. The plan's `sheets/` runbook is cited by name only.
- **Which claims I chose to verify, and why.** I picked the claims whose falseness would change the design or the witnesses:
  - the reader predicate and guards the unit reuses;
  - the writer-supplied clocks;
  - the living-campus fixture and the snapshot the witness cross-checks;
  - the shard placement;
  - the bound files;
  - the canon that D4 and FF-1 rest on;
  - the "only lawful reader" premise;
  - the SQL as drafted;
  - every instrument the unit meets.

## The claims the design stands on

**The reader and its guards**
- **The incumbent reader's predicate is current-belief only: CONFIRMED.** `people.py:388–397` filters `superseded_at IS NULL AND valid_from <= window_end AND (valid_to IS NULL OR valid_to > window_start)`.
  - Its window is caller-supplied (`:337–339`), and so is its expansion. The only binding check is `reached` non-empty (`:372–377`).
  - So valid-time history of *current* beliefs, past or future, is already reachable by any caller holding an active card.
- **`assert_active_card` refuses missing, foreign, unreadable and terminal cards: CONFIRMED.** Read at `people.py:223–265`, including "who is affected is not a question a closed card asks" (`:263–265`).
  - Its query carries `tenant_id = %s` and does not read the session GUC. On a superuser or BYPASSRLS connection it passes for any card of the named tenant, whatever the session's tenant is.
- **`assert_session_tenant` raises on an unset, malformed or mismatched GUC: CONFIRMED** (`tenancy.py:78–123`).

**The mirror's schema**
- **0050's columns and CHECKs: CONFIRMED** (`0050:75–126`), including `as_of <= mirrored_at` (`:114–115`) and `mirrored_at … DEFAULT now()` (`:95`).
- **0051's UNIQUE is not partial: CONFIRMED** (`0051:71–74`). `superseded_at` is at `:77–78`, the CHECK `superseded_at >= mirrored_at` at `:85–86`, and the ALWAYS trigger at `:88–132`, which refuses DELETE, re-opening and any other rewrite.
- **"Both values are supplied by the writer": CONFIRMED** (`0051:34–41`). No rule ties `mirrored_at` or `superseded_at` to `now()`; only `as_of` is checked against `now()` (`:97–105`).
- **No product writer of the mirror exists, and no migration seeds it: CONFIRMED (NOT FOUND).** `git grep -i -E 'INTO\s+spine\.memberships|UPDATE\s+spine\.memberships' -- . ':!packages/spine/tests' ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'` prints nothing.

**"people.py is the only lawful reader": WRONG**
- Four other product modules read the mirror directly:
  - `notify/confession.py:158–165` reads **by member** (`member_ref = ANY`), with `superseded_at IS NULL`;
  - `notify/send.py:468–486` reads by sealed id and deliberately resolves **superseded** memberships (`:435–437`);
  - `notify/reassess.py:135`;
  - `notify/restore_reach.py:637`.
- Placing the function in people.py is still right, because the active-card guard lives there. But no privacy argument may rest on "the only reader".

**The canon D4 and FF-1 rest on**
- **§5.5's guard text: CONFIRMED** (`ARCHITECTURE.md:484–489`). **§6.6: CONFIRMED** (`:1799–1808`). **Retention "superseded rows age out": CONFIRMED** (`:1816–1817`).
- **AC-9: CONFIRMED** (`GROUNDWORK.md:295–297`). **The floor: CONFIRMED** (`MERGED_FLOORS_PROPOSAL.md:61`). **Rows G-A9-a/b/c are RED: CONFIRMED** (`CAPABILITY_LEDGER.md:178–180`).
- **D-002 "no exotic extension dependency": CONFIRMED at `DECISIONS.md:106`, but narrower than FF-1 presents it.**
  - The phrase qualifies *system time* ("System-time is our own append-only pattern (boring, no exotic extension dependency)").
  - D-002's own valid-time choice is PG18 `WITHOUT OVERLAPS` (`:83–85`), which canon's spike ran "(btree_gist)" (`RESEARCH.md:849`).
- **0092 creates pgcrypto: CONFIRMED** (`0092:34–38`). The runbook verify line is quoted at `infra/README.md:71–73`.

**The as-recorded read (the system-time precedent): CONFIRMED**
- It is `console/ledger.py::read_ledger_as_recorded:290`, "Stored timestamp selection, never a reconstruction of knowledge at T" (`:261`).
- Its `not_established` list names "graph or membership history" (`:336–339`).
- It exists in W2 only: `git cat-file -e origin/main:packages/spine/tests/test_ledger_as_recorded.py` → "exists on disk, but not in 'origin/main'". It was added in `66325fbb`.
- `events.recorded_at` is also only `DEFAULT now()` (`0002:121`), with no trigger. `git grep recorded_at -- db/migrations` finds no enforcing trigger.

**The witness fixture**
- **The living-campus fixture: CONFIRMED.** `prepare_living_campus` is at `test_living_loop.py:404`, `NOW = 2026-08-12 14:00Z` (`:107`), and the four residents at `space-loop-hall` are written at `:453–460` (valid from NOW−30d, mirrored at NOW).
  - Wren's declared dependency is also written, at `:487–491`.
  - The connection is `psycopg.connect(db_util.DSN)` (`:420`), i.e. `postgres`, a superuser.
  - `_understanding`, `_beat` and `_report` are at `:513`, `:558` and `:702`.
  - A beat with no wire has an empty `errors` dict in an incumbent run: `worker.beat(... understanding=mind, now=NOW)` followed by `assertEqual(out["errors"], {})` near `:1904–1905`. Absent seams report `unconfigured`, not errors (`worker.py:1685–1687`).
- **The journey-1 reuse idiom: CONFIRMED** (`test_journey_1_member_reports.py:229–231`). Its beat assertion shape is at `:476–477`.
- **The snapshot's `reason_refs` are membership ids: WRONG as an unqualified premise.**
  - Declared reasons carry `membership_ref=str(dep)` (`people.py:583`), and the traces seal `[r.membership_ref for r in p.reasons]` (`:1064–1066`).
  - Wren's trace will therefore hold a `dep_id` beside her membership id.

**Placement and bound files**
- **Shard placement: CONFIRMED.** `python3 …/4701/shards.py` prints `modules: 153 sizes: [26, 26, 26, 25, 25, 25]`, `test_criteria_people 4` and `test_memberships 6`.
  - `test_criteria_people` is not in `HEAVY = ('test_pipeline', 'test_workorder', 'test_console', 'test_damper', 'test_confession')`.
  - `partition` sorts only HEAVY by file size (`statespec_shards.py:276–281`), so appending a class moves nothing.
- **The 14 bound files: CONFIRMED.** Parsing `tools/stranger_sources.json` gives 14 paths. None is `people.py`, `test_criteria_people.py` or `ARCHITECTURE_MAP.md`. Sealed list (`tools/session.py` `SEALED`, AST-parsed): none of the U1 paths is sealed.

**The SQL as drafted will not run: WRONG**
- §1.1's statement mixes `%s` with `%(known)s` and `%(valid)s`.
- psycopg is pinned at `==3.3.4` (`packages/spine/pyproject.toml:10`), and 3.3.4 raises `ProgrammingError("positional and named placeholders cannot be mixed")` (`psycopg/_queries.py:437–440`).

**test_migrations anchors and the migration's tokens**
- **Anchors 104 ALWAYS and 63 ENABLE RLS; gapless numbering; L3; counting tripwire: CONFIRMED** (`test_migrations.py:1478–1491`, `:1545–1563`, `:1700–1725`).
- **`_WEAKENING` does not match `CREATE EXTENSION` or `ADD CONSTRAINT … EXCLUDE`: CONFIRMED** (`:1321–1379`).
- **U2's statements pass the deploy runner's rules: CONFIRMED by reading** `infra/migrate.py:148–163`.

**The two pieces of incumbent evidence the plan cites**
- **The confession correction test: CONFIRMED** (`test_confession.py:2847–2892`). It supersedes at `NOW+2h` but mirrors the correction with `mirrored_at = NOW` (`:2877`, `:2891–2892`).
  - So under the planned read, both the retracted belief and its correction are "known" for any K in [NOW, NOW+2h). That is an incumbent writer producing exactly the D4 limit.
- **"a DIFFERENT source … must still land": CONFIRMED** (`test_memberships.py:360–363`; `test_reassess_identity.py:207–209`).

**PostgreSQL mechanism: NOT ESTABLISHED by measurement**
- **`WITHOUT OVERLAPS` cannot carry WHERE and needs btree_gist for `uuid`/`text` equality.** This is consistent with my understanding of PG18 and with canon's spike (`RESEARCH.md:849`), but I did not measure it.
- **UNIQUE fires before EXCLUDE for an identical row (index-list order).** Consistent with my understanding; not measured.
- **btree_gist is present in the image and is `trusted`.** I understand it is a trusted contrib module since PG13 and ships with pgcrypto's contrib set; not measured.

## The design, attacked

**The predicate, edge by edge.** The design is coherent: both clocks are half-open.
- The belief interval is `[mirrored_at, superseded_at)`; the validity interval is `[valid_from, valid_to)`.
- The rows that sit exactly on each edge:
  - `mirrored_at = K` is included. q1 (the residents at K=NOW) and q5 (tam's correction at K=NOW+1h) sit on it.
  - `superseded_at = K` is excluded. q5 (tam's original) sits on it.
  - A supersession and a correction stamped at the same K give no gap and no double: exactly one tam at q5.
  - `valid_from = T` is included and `valid_to = T` is excluded. q4 (loop-term's two adjacent terms at NOW−20d) sits on both.
  - A row born superseded with `superseded_at = mirrored_at` is never known (unwitnessed; a G-A9-b candidate shape).
  - `known_at = min(mirrored_at)` is admitted. q1 sits exactly on refusal (b)'s edge, so a σ of `<` to `<=` in that refusal reddens q1.
- The convention matches `resolve_people`'s validity edge (`people.py:394–395`) and the ledger read's inclusive stored cutoff (`ledger.py:320`).

**The two refusals.**
- **(a) `known_at` later than `statement_timestamp()`.** It refuses nothing lawful. An app-clock "now" slightly ahead of the database clock is refused *loudly*, which is honest.
  - It does not make an answer stable. For a fixed K, a later backdated insert or backdated supersession changes the answer. That is D4, named by the plan.
- **(b) `known_at` before the tenant's `min(mirrored_at)`.** This is tenant-wide.
  - An entity whose class was not yet mirrored at K, an entity never mirrored (a hallway), or a case-skewed ref all return `()`. That empty tuple reads as "nobody", which is the silent-zero shape `people.py` cured three times for the incumbent (`:117–126`, `:127–134`, `coverage_gap` `:102–107`).
  - The plan's §2 sentence "never returns empty for a time before any mirroring" is literally true only tenant-wide.
  - With rows only (D3 first) and no consumer that acts on emptiness, this is advisory (A7). It is not wrong, but the docstring must say what empty means.
  - Refusal (b) also refuses a question whose honest answer is "nothing was recorded". That is conservative, not harmful.

**D4: writer-asserted belief clocks.**
- **What the read answers.** It answers truthfully "which rows' stored belief stamps say they were believed at K". That is the as-recorded truth in its literal sense. It does not answer "what the system knew at K" in the sense of §6.6's "always answerable, mechanically" and D-002's "a system that cannot quietly rewrite its own past" (`DECISIONS.md` Prime Directive trace).
  - A later write with a past `mirrored_at` or a backdated `superseded_at` changes a past answer. The incumbent `test_confession` writer already produces two simultaneously known beliefs.
- **So it claims more than it can know only if it is presented as AC-9's answer.** With the limits in its docstring, in the as-recorded read's own words ("stored timestamp selection, never a reconstruction of knowledge at T"), and no row promoted, building it is an engineering choice with precedent.
- **Whether writer-asserted belief stamps can ever satisfy AC-9, or whether belief time must be database-stamped, is a canon reading and is the founder's.** It gates promotion of G-A9-a's valid-time half and the basis of G-A9-b's reference model, not U1's build.
  - Database-stamping would be a large engineering unit. Every fixture stamps a fixed past `mirrored_at` (all 64 insert sites I classified use `NOW`-relative literals). Forcing `now()` would also violate `superseded_at >= mirrored_at` wherever fixtures stamp past supersessions.
  - The plan's D4-second, "refuse future stamps", closes only the future-stamp half; backdating stays open.

**The privacy wall.**
- **Unchanged:** who can read. It is application code with an active card of the session's tenant, the same guard as `resolve_people`, and there is no route, view, projection or export.
- **New:** what that code can read.
  - (i) Retracted (superseded) beliefs, **by place**. `send.py` reads superseded rows only by sealed id; `resolve_people` never returns them.
  - (ii) The belief timeline (`mirrored_at`/`superseded_at`) and exact `valid_from`/`valid_to`, returned with the person↔place pair.
- **What a past time axis adds.** It adds retracted beliefs only. Valid-time history of *current* beliefs was already reachable through `resolve_people`'s caller-chosen window.
- **Is this inside §5.5's guard?** Yes, in its letter: "only through the criteria engine's typed joins", active card required, and 0051's reading (`0051:24–30`, `:158–167`) is application code with no projection.
  - It is not a widening of who may authorize what, not a collision with a ruling, and not a change to what a person is told.
  - It is a capability §2 does not name, and the founder should be told it in the unit's record (A9). FF-2 (terminal cards) and FF-3 (the export) remain the real widenings, and both are correctly his.

**Failures the plan did not list.**
- A bare `str` passed as `entities` becomes a set of characters, which returns an empty result that reads as "nobody".
- A case-skewed entity ref returns empty. The incumbent's `possible_ref_case_mismatch` cure is not carried over.
- The drafted SQL raises `ProgrammingError` on every call.
- A naive `known_at` is refused by Python's own aware/naive comparison even with the timezone guard deleted, so W5's σ survives on that subcase.
- The session-tenant guard is unwitnessed (B1).

**U2, the constraint.**
- Partial on `superseded_at IS NULL`, `source` in the key, a half-open range: all right for the reasons the plan cites, CONFIRMED against the confession correction and the different-source landings.
- Would an incumbent row violate it? My definition: `git grep -c -i 'INTO spine\.memberships\|INTO {TABLE}' -- packages/spine/tests` gives **64 sites in 49 files**. The plan's 58/46 uses a different pattern.
- I read the helpers whose `valid_from` varies per call and the two same-member re-mirrors:
  - `test_criteria_people._member` mints a distinct ref per call;
  - `test_memberships._mirror` mints one per call unless `member` is passed; 2201 is a repeat and a new source, 3301 is superseded and then a new entity;
  - `test_living_candidate._member` uses one ref per `start`;
  - `test_confession:2875–2892` supersedes first;
  - `test_reassess_identity:207–209` supersedes first or uses a different source.
- Every other classified site uses a fixed `valid_from`, where a same-key repeat would already be 23505 today. I found no live same-key overlap. That is a reading, not a run, so it is **not established**.
- `test_tenancy_guard:347,435` use `ON CONFLICT DO NOTHING`, which also arbitrates exclusion constraints. There are identical rows there, so nothing new happens.

**New capabilities and §2.** U1's retracted-beliefs-by-place read is missing from §2 (A9). U2's write refusal is in §3. U2's 23P01 DETAIL prints the person↔place key, as 23505 already does (§1.2 names it).

**Overlap with in-flight units.**
- U1's paths are `criteria/people.py`, `tests/test_criteria_people.py` and `ARCHITECTURE_MAP.md`.
- The brief's ride-back list and SMS list share **none** of them except the map.
- Measured on the local branches:
  - `git diff --stat 1be34465 claude/gh-sms-distress-4691` touches `test_governed_handoff.py`, `test_governed_handoff_races.py`, `test_overlay_release.py` and `triage/handoff.py`. That branch is based at `276fde73`; both test modules exist at `1be34465`, so it adds no new module and moves no shard.
  - `claude/gh-witness-words-4694` touches `test_governed_handoff_races.py` only.
  - `claude/gh-ride-back-witness-4696` is still at `1be34465`.
- The ride-back adds a product module and a migration, so both units regenerate the map. Whichever integrates second regenerates it.

**What row G-A9-a may then claim** ("An as-of query layer over `spine.events` (system time) and over the graph and memberships (valid time)"). After U1 is integrated into W2 (none of it on `main`):
- *System time over `spine.events`:* a stored-`recorded_at` selection of one card's sealed events exists, W2-only. By its own words it is "never a reconstruction of knowledge at T". U1 does not change it.
- *Valid time over memberships:* a library read exists that answers validity × stored belief stamps.
  - It returns rows only, runs inside an active card, has no route, and its belief clocks are writer-asserted.
  - It is witnessed by W1–W5, and W1 is not an E\* test.
- *The graph:* nothing. The graph has no valid-time axis: `graph_releases` has no timestamp (`0031:57–64`), `releases.ratified_at` is a date, and the per-card pin in `impact_snapshots` is system time.
- **So the row's words are not met.** One of the three parts is built, partially, with a disclosed basis; one part pre-exists and disclaims itself; one is absent.
- On `main` the row stays RED, and its floor stays `UNMEASURED`. Any move, even to AMBER or "not on main", goes through the founder's process under PR-126 (1).
- `test_capability_ledger` rule 11 (`:652–655`) also refuses a RED row that names a mechanism unless the capability says "in flight".
- AC-9 stays unmet: card state at T, the graph at T, G-A9-b, the 23P01 leg over the floor's four domains, and authenticated time are all outstanding. Journey 5's bullet (`:39–42`) stays true of the card question, and correcting it is the founder's (a bound file).
- After U2, G-A9-c would hold a 23P01 leg over **one** table, not the floor's "4 proof-bearing domains".

## The witnesses

**The first red must be a FAIL, never an ERROR, including at import.**
- Nothing at module or class-body level may name `people.memberships_as_of` or `people.MembershipAsOf`. A class-body reference would raise `AttributeError` at import and ERROR all 30-odd `ResolvePeople` tests.
- Import `people` as a module, as the plan says.
- Route every call through one helper that asserts the function's presence before calling:
  - `fn = getattr(people, "memberships_as_of", None)`, then `self.assertTrue(callable(fn), "no as-of read: people.memberships_as_of does not exist")`, then call `fn(cur, …)`.
  - Fetch the function *before* entering any `assertRaises(ValueError|TypeError)` block, so the AssertionError is a FAIL. (An AssertionError inside such a block also propagates as a FAIL, but outside is clearer.)
- The in-test reference compares plain tuples of the returned fields, never dataclass instances.
- With this, W1's first red is the presence assertion after ①②③ pass. ③ is pure incumbent SQL (the trigger admits the UPDATE and the inserts; the CHECKs hold).
- W2–W5 each go red at the same assertion.
- PR-133's A1 is the campaign's precedent that an ERROR-red is a defect.

**W1's σ, each checked against the history.**

| σ | query it reddens | why |
|---|---|---|
| `superseded_at IS NULL` | q1 | tam's original is dropped |
| drop `mirrored_at <= known` | q1 | loop-late appears |
| `superseded_at >= known` | q5 | tam's original appears |
| `mirrored_at < known` | q1 and q5 | |
| `valid_to >= valid` | q4 | loop-term's first term appears |
| `valid_from < valid` | q4 | loop-term's second term is dropped |
| drop the entity predicate | q2 | wren@annex appears |
| drop the tenant predicate | q1 | only if the T2 row is known at NOW and valid at NOW; the plan does not fix its clocks (A5); the superuser connection means RLS does not mask it |

- Non-vacuity holds: the five reference answers are pairwise distinct.
- **The snapshot cross-check fails for a reason the plan does not name.** Wren's `dep_id` sits in her trace (A3).

**W2, W3 and W4.**
- W2's and W3's σ bite.
- W4's σ (drop `assert_active_card`) bites on the unknown-uuid, non-uuid and terminal subcases.
- **No witness varies the session GUC, so a σ deleting `assert_session_tenant` from the new function reddens nothing** (B1).

**W5.** Only a naive `valid_at` with an aware `known_at` bites. A naive `known_at` stays refused under σ (A4).

**U2's ⑤.**
- Its first red is a genuine FAIL: `ExclusionViolation` not raised. psycopg defines the class, and nothing refuses a new `valid_from`.
- The σs "drop WHERE", `'[]'`, "drop relation", "drop entity_ref" and "drop tenant_id" redden as ERRORs raised in ③ or in `setUpClass` (A6).
- The σ "drop source" is caught only by the incumbents in shards 6 and 3, as the plan says.

**Waits.** Every wait is real and bounded: `db_util.start_db` has a 600 s run timeout, 60 × 1 s of readiness polling, then 2 s (`db_util.py:60–73`). There is no skip, sleep or trigger disablement.

**Is W1 end-to-end?** Not for the as-of feature by the doctrine §2's letter. The feature has no public entry, by design; ①② are an end-to-end prologue, and W1 is an integration witness (A10).

## The instruments

**The plan's listed instruments: all verdicts CONFIRMED by reading.**
- `test_migrations`: U1 does not move it. For U2, see the anchors above.
- `test_archmap`: U1 moves the people.py block by two lines; the "127 migrations" line moves only with U2.
- `test_suite_integrity`: the rule is at `:282–350`, AST keyed on `start_db`.
- `test_memberships`: unchanged.
- `test_tenant_coherence`: unmoved.
- `test_rls_probe`: drops `c`/`f` only (`:172–175`). B's rows are rolled back before A's insert, so the exclusion constraint is not tripped (reading).
- `test_access_matrix`: `relkind IN ('r','v','m','p')` (`:165`).
- Lexicon, human-act, notice-templates and the living loop: unmoved.

**Instruments the plan did not name:**
- **`test_tenancy_guard`.**
  - Tooth one is a module-level string check (`:581–582`). people.py already satisfies it, so it cannot witness the new call site.
  - Tooth two requires every string constant that touches `spine.memberships` to carry `tenant_id = %s` or `tenant_id = %(t)s` in the same constant (`:199–262`). A maker who assembles the SQL by f-string or `+` trips it.
  - Unmoved if the SQL is literal.
- **`test_migration_release::test_current_corpus_bootstrap_and_unchanged_repeat`** (`:266–281`), and journey 4's `migrate.capture` leg (`test_journey_4_maintainer_recovers.py:494`, a bound file).
  - U2 meets both. Both apply the corpus as `postgres` and derive hashes and versions from the directory.
  - Unmoved by reading.
- **`test_capability_ledger`** (bound; `required_ids` in `stranger_sources.json`): unmoved, because the ledger is not edited.

## The forks

- **FF-1 (btree_gist) is REAL, but on a narrower ground than the plan states.**
  - It is his because it adds a Gate-A deployment prerequisite and a verify line to his runbook (`infra/README.md:71–73` quotes it).
  - It does not collide with D-002 on its face. The "no exotic extension" clause is about system time (`DECISIONS.md:106`), and D-002's own valid-time choice was spiked with btree_gist (`RESEARCH.md:849`).
  - The options are complete:
    - (c) `WITHOUT OVERLAPS` also needs a new column, and `test_memberships.py:291` pins the column set;
    - (b) is an imitation 23P01.
  - Missing evidence: my understanding is that btree_gist is a *trusted* extension like pgcrypto. If so, the act is the same class as 0092's. To settle it:
    - on the test image, run `SELECT version()` and `SELECT trusted FROM pg_available_extension_versions WHERE name='btree_gist'`;
    - try `UNIQUE (a text, r WITHOUT OVERLAPS)` without the extension, expecting "no default operator class for access method gist";
    - try `UNIQUE (…) WHERE …` and `CREATE UNIQUE INDEX … WITHOUT OVERLAPS`, expecting syntax errors;
    - for RDS, read the supported-extension list.
  - It is right that U1 can be built, doored and integrated without him. U2 can be built and doored and held out of W2. The orchestrator's cut ("built only after he rules") follows §8, and §8's "after FF-1" contradicts FF-1's own "buildable without him" (A14). Either is lawful; record which.
- **FF-2 (terminal cards) is REAL** (§5.5 "ACTIVE card context"), and its options are complete. **FF-3 (the export or the stranger) is REAL** and is his.
- **D4 is engineering for the build and the founder's at promotion.** Put it to him before G-A9-b is planned, because G-A9-b's reference model encodes the same basis.
- **Retracted beliefs by place** are not a fork by the brief's three tests, but they belong in his digest (A9).

## BLOCKING

**B1. The new read's tenant-session refusal is written and unwitnessed.** The plan makes `assert_session_tenant(cur, tenant_id)` the third guard (§1.1 guard 3). §2 promises "It never reads outside an active card of the session's tenant". No witness varies the session, and no σ names this call.
- **Why every planned witness stays green when the call is deleted.** Every planned query runs on the `postgres` superuser connection (`test_living_loop.py:420`) with the GUC set to T1 and `tenant_id=T1`.
  - `assert_active_card` reads `spine.cards` with its own `tenant_id = %s` and never the GUC (`people.py:248–249`).
  - A superuser bypasses RLS.
  - Tooth one of `test_tenancy_guard` is satisfied module-wide by `resolve_people`'s call (`:581–582`).
- **What the unwitnessed state allows.** The function would answer about the named campus to a session with no authority over it, the harm `tenancy.py:114–123` names. This is a security refusal (the doctrine's §5 carve-out class).
- **The cure is one W4 subcase in the incumbent idiom** (`test_criteria_people.py:531–578`):
  - with the GUC unset, and again with the GUC set to T2, call with `tenant_id=T1` on the live card and expect `ValueError`;
  - restore the GUC and show the same call answers (the positive control);
  - σ: delete the `assert_session_tenant` call from the new function.
  - On the superuser connection nothing else refuses, so the σ bites.
- This is the same class for which door 4687 refused the SMS plan (PR-128: a load-bearing clause with no witness).

## Advisory

- **A1. Write every witness so that the build-free run FAILs.** As in "The witnesses":
  - one presence-asserting helper for all calls;
  - no new symbol at module or class-body level;
  - references compare tuples;
  - W1's first red is that assertion after ①②③.
- **A2. The SQL as drafted cannot run.** psycopg 3.3.4 refuses mixed `%s`/`%(name)s` (`_queries.py:437–440`).
  - Use one style, and keep each statement one literal constant carrying `tenant_id = %(t)s` for `test_tenancy_guard` tooth two.
  - G-A9-b compares against the *predicate*, not the placeholder spelling.
- **A3. The snapshot cross-check must exclude declared reasons.**
  - `reason_refs` holds `dep_id`s (`people.py:583`, `:1065`), and wren's declaration (`test_living_loop.py:487–491`) puts one in her trace.
  - Compare q1's ids with `reason_refs` minus the card's `dep_id`s, or with `reason_refs ∩ spine.memberships.membership_id`. Otherwise the build maker cannot go green without editing the witness.
- **A4. W5 must include a naive `valid_at` with an aware `known_at`.** A naive `known_at` is refused by Python's aware/naive comparison against the database clock even with the timezone guard deleted, so that subcase witnesses nothing.
- **A5. Fix the T2 row's clocks.** Mirror it at or before NOW and make it valid at NOW, for example the living fixture's shape. Otherwise the σ "drop the tenant predicate → q1" may not bite.
- **A6. Make U2's σs FAIL rather than ERROR.** Route ③'s history writes (and the T2 insert) through a helper that turns a `psycopg.Error` into `self.fail(...)` naming its sqlstate. Otherwise the σs drop-WHERE, `'[]'` and drop-key-column go red as ERRORs.
- **A7. Say what an empty answer means.** Refusal (b) is tenant-wide.
  - Under D3-first, the docstring must say an empty tuple means "no belief about these places was recorded as of K, never that nobody was there".
  - Refusal (b)'s message should say it is tenant-wide.
  - Refuse a bare `str` for `entities`.
  - Name the uncarried case-skew miss.
- **A8. Strike "the only lawful reader" from the unit's record.**
  - `confession.py:158–165` (by member), `send.py:468–486` (including superseded rows), `reassess.py:135` and `restore_reach.py:637` also read the mirror.
  - The placement stands on the active-card guard, not on uniqueness.
- **A9. Add to §2 and to the docstring the capability U1 adds.**
  - Application code under any active card of the tenant can read retracted (superseded) beliefs by place, with their belief and validity bounds.
  - It is inside §5.5's letter. Tell the founder in the unit's record.
- **A10. Record in D6 that W1 cannot be an E\* test by the doctrine §2's letter.** The as-of feature has no public entry, by §5.5. Call it an integration witness with an end-to-end prologue, so no one admits it on the plan's label.
- **A11. Name the instruments the plan omitted,** each unmoved by reading:
  - `test_tenancy_guard` (both teeth);
  - for U2, `test_migration_release` and journey 4's capture leg;
  - `test_capability_ledger`.
- **A12. Correct FF-1's evidence before it reaches the founder.**
  - D-002's clause is about system time; its valid-time choice was spiked with btree_gist (`RESEARCH.md:849`).
  - btree_gist is, to my understanding, trusted like pgcrypto.
  - Give him the measurement that settles it (listed under "The forks").
- **A13. The name `memberships_as_of` invites the wrong reading.** It sits beside the column `as_of` (the source's currency stamp, `0051:143–150`) and 0050's `memberships_as_of_*` constraints, while the function filters on `mirrored_at`.
  - Choose a name such as `memberships_believed_at`, or make the docstring's first line, which the map prints, say "belief = `mirrored_at`/`superseded_at`, not `as_of`".
- **A14. Reconcile §8 and FF-1 on when U2 may be built.** §8 says after FF-1; FF-1 says it can be built and doored before. Record the orchestrator's choice.
- **A15. Sort both sides of W1's list comparison the same way.**
  - The ORDER BY sorts text by the database collation; the in-test reference sorts by code point.
  - The fixture's refs agree, but a maker adding refs that differ in case or punctuation can get a false red.
  - Sort both sides in Python, or say so in the witness.

## On the orchestrator's provisional answers

- **D1 (append to `test_criteria_people`, shard 4):** agree. It is confirmed at shard 4, and no module moves.
- **D2 (graph out):** agree. The graph has no valid-time axis to read.
- **D3 (rows only):** agree, conditioned on A7's docstring sentence, message scoping and `str` guard.
- **D4 (disclose):** agree for the build; it is engineering.
  - I would decide otherwise on timing. Whether writer-asserted belief stamps can answer AC-9 is the founder's.
  - Put it in his digest now and before G-A9-b is planned, not only at promotion. The harness's reference model inherits the same basis.
- **D5, D7, D8, D9:** agree.
- **D6:** agree that admission is the hand's dated act. Record now that W1 is not an E\* candidate by §2's letter (A10).
- **The cut:** agree that U1 may be built now beside the ride-back, by a witness maker and a build maker, **after** B1's subcase is added to the plan and advisories A1–A5 are carried into their briefs.
  - U2 is planned and built after his ruling on FF-1.

## Could not verify

- All PostgreSQL behaviour I marked "my understanding":
  - `WITHOUT OVERLAPS` cannot be partial and needs btree_gist;
  - UNIQUE fires before EXCLUDE for an identical row;
  - btree_gist is present in the image and trusted;
  - it adds no SECURITY DEFINER function;
  - a concurrent exclusion check waits for the other transaction;
  - RDS supports it.
  The measurements that would settle these are named under "The forks" and in the claims section.
- I ran no test. These outcomes are read, not run:
  - that the first beat on this campus with no wire drafts once with empty `errors` (incumbent precedent near `test_living_loop.py:1904–1905` only);
  - that q1's ids equal the snapshot's membership refs once `dep_id`s are removed;
  - every σ outcome above.
- The no-overlap claim over the 64 insert sites is a targeted reading, not a run.
- Runtime and cost, and U2's apply cost per `start_db`.
- Whether any in-flight unit other than the two branches I diffed touches `people.py` or `test_criteria_people.py`.
- The content of the floor's "8 temporal shapes × 4 proof-bearing domains".
- The doctrine rule "a witness must FAIL, not ERROR" was taken from the brief and PR-133's A1. I did not find it stated in `exchange/TESTING_DOCTRINE.md`.

REFUSED
