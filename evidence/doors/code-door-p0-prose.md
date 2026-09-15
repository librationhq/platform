# CODE DOOR · P0 — a shreddable home for AI prose

**Model:** claude-opus-5 · **Effort:** maximum · **Date:** 2026-09-13
**Subject:** BEHAVIOUR. The banner door judged the sentences and signs SAFE; this door
drove the primitive.
**Base:** `0358020e0652b2d277a8bc298c7b99795cd57dcd` · **Worker:** `SPINE_TEST_WORKER=2073`
**Scratch:** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/2073/`
**I built none of this.** Every number below is one I produced; the instrument is named
beside each. No claim here was checked by re-running the search that produced it.

---

## 0 · THE FOURTEEN DIGESTS — MEASURED, TWICE

Algorithm derived, not assumed: `shasum -a 256 <file> | cut -c1-16` (MAKER-REPORT §6
names it; I confirmed by trying sha256/sha1/md5/b2 against `banner-p0.md` — only
truncated sha256 reproduces `95593914048a30d7`).

Measured at open and again at close, `cd build/p0 && shasum -a 256 <rel> | cut -c1-16`:

| file | expected | measured | |
|---|---|---|---|
| `banner-p0.md` | `95593914048a30d7` | `95593914048a30d7` | ✓ |
| `log-entry-p0.md` | `89e37673a288041e` | `89e37673a288041e` | ✓ |
| `land-msg-p0.txt` | `5ce18e9fe8b1079d` | `5ce18e9fe8b1079d` | ✓ |
| `free-tree-window-p0.sh` | `aca9f30afa713e77` | `aca9f30afa713e77` | ✓ |
| `MAKER-REPORT.md` | `1e4fea91cd7bdf7e` | `1e4fea91cd7bdf7e` | ✓ |
| `pkg/db/apply_harness.py` | `f2dde030a643d9bf` | `f2dde030a643d9bf` | ✓ |
| `pkg/db/migrations/0124_….sql` | `5d5cf661e7274f21` | `5d5cf661e7274f21` | ✓ |
| `pkg/packages/spine/store/envelope.py` | `f05ead298c12e1db` | `f05ead298c12e1db` | ✓ |
| `pkg/…/tests/test_access_matrix.py` | `f08f007cc6027f98` | `f08f007cc6027f98` | ✓ |
| `pkg/…/tests/test_console.py` | `cc895fa35a42d346` | `cc895fa35a42d346` | ✓ |
| `pkg/…/tests/test_migrations.py` | `d153998a3b893788` | `d153998a3b893788` | ✓ |
| `pkg/…/tests/test_understand.py` | `d56372d566e12e7f` | `d56372d566e12e7f` | ✓ |
| `pkg/…/understand/pipeline.py` | `9a73b8bf7c251ff0` | `9a73b8bf7c251ff0` | ✓ |
| `pkg/…/understand/runs.py` | `ee622295006d547f` | `ee622295006d547f` | ✓ |

**14/14 MATCH at open and at close.** Nothing in the package moved while I read it.

Also measured (`cmp`): the five `-as-doored` copies are byte-identical to the five live
files, so the bytes the banner door read are the bytes I drove.

**The package applied to a clone of `0358020` yields exactly 9 paths** —
`git status --porcelain` prints 8 `M` + 1 `??`, the `??` being
`db/migrations/0124_a_shreddable_home_for_ai_prose.sql`.

---

## PROOF A · THE SUITE — DERIVED, BOTH INTERPRETERS

Seventeen modules, run serially in
`/Users/deepankerseth/.claude/jobs/b731f75e/tmp/2073/repo` (a `git clone --no-hardlinks`
of the founder's checkout at `0358020` with the package applied). Module tests under
`unittest` only. No `evals/run_evals.py`, no `evals/statespec_shards.py`.

| interpreter | command | result |
|---|---|---|
| 3.14.3 | `SPINE_TEST_WORKER=2073 python3.14 -m unittest <17 modules>` | **`Ran 327 tests in 266.276s` · `OK`** |
| 3.12.14 | `SPINE_TEST_WORKER=2073 <venv312>/bin/python -m unittest <17 modules>` | **`Ran 327 tests in 264.728s` · `OK`** |

- **327 is derived**, not copied: it is what the runner printed on each of my two runs.
- The 3.12 venv carries the CI pins read off `.github/workflows/ai-code-gates.yml:60-62`
  verbatim (`psycopg[binary]==3.3.4 fastapi==0.141.1 uvicorn==0.52.0
  procrastinate==3.9.0 httpx==0.28.1`). The system `python3.12` has no `psycopg`
  (`ModuleNotFoundError`), so the venv is the only way this claim is true — same
  disclosure the maker made, independently re-established.
- Timings differ from the maker's (`262.137s` / `284.639s`) by machine load. The count
  and the verdict are what matter and both match.

---

## PROOF B · THE SLICE, DRIVEN — 47 checks, 0 failed

Instrument: my own witness, `tmp/2073/drive_bcd.py`, against real rows in
worker-2073's PostgreSQL built from migration zero. Not the maker's tests.

**Setup.** Person `A` on card `X`: a real `spine.reports` row, a `report_content`
envelope via `ensure_envelope`, and a real `spine.ai_prose` row written by the
**production** writer `runs.record_step` (not a hand INSERT), so the ancestry resolution
in `_prose_slice` (`runs.py:280-327`) is exercised.

| check | evidence |
|---|---|
| slice carries MORE THAN ONE class before the shred | DB-side: `['ai_prose','report_content']`, both `shredded_at IS NULL`, both `octet_length(wrapped_dek)=32` |
| the call is handed ONE envelope | `report_dek ≠ prose_dek`; I pass the `report_content` one |
| `report_content` erased | `spine.reports.content_text` `'ADA-REPORT-BYTES'` → `''` |
| **`ai_prose` erased by the SAME single call** | `spine.ai_prose.prose` `{'rationale':'ADA-PROSE-BYTES',…}` → `{}` |
| every envelope in the slice marked shredded | both rows `shredded_at IS NOT NULL` |
| every envelope's salt destroyed | both rows `octet_length(wrapped_dek)=0` |
| slice membership unchanged in size | 2 before, 2 after |

### B8 — each class through its OWN registered scrub, proven by the database

I did not infer this from the Python. I set `log_statement='all'` on my session and read
the server's own log (`docker logs spine-intake-test-pg-2073`). Between my
`MARKER_SHRED_START` and `MARKER_SHRED_END` sentinels, one `BEGIN…COMMIT` containing
exactly:

```
SELECT person_ref, card_id FROM spine.dek_registry WHERE tenant_id = $1 AND dek_id = $2 FOR UPDATE
SELECT dek_id, data_class FROM spine.dek_registry WHERE tenant_id = $1 AND person_ref = $2 AND card_id IS NOT DISTINCT FROM $3 ORDER BY data_class FOR UPDATE
UPDATE spine.ai_prose SET prose = '{}'::jsonb WHERE tenant_id = $1 AND card_id = $2 AND (person_ref = $3      OR ($4 = 'anonymous' AND person_ref IS NULL))
UPDATE spine.reports SET content_text = '' WHERE tenant_id = $1 AND card_id = $2 AND (reporter_ref = $3      OR ($4 = 'anonymous' AND reporter_ref IS NULL))
UPDATE spine.dek_registry SET wrapped_dek = $1, shredded_at = now() WHERE tenant_id = $2 AND dek_id = ANY($3::uuid[])
```

Two distinct UPDATEs, one per class, **each byte-for-byte the statement registered for
that class in `_CONTENT_OF_CLASS` (`envelope.py:60-79`)**, in `ORDER BY data_class`
order, inside ONE transaction, followed by one registry sweep over the whole slice.

### REFUSAL 1 — a class with no registered content location

I inserted a third registry row for the same `(tenant, person, card)` with
`data_class='zz_unregistered'`, **named so it sorts LAST** under the `ORDER BY
data_class` at `envelope.py:153`. That is deliberate: the two registered scrubs run
FIRST and their erasures must be undone.

- Raised `ValueError`: `data class 'zz_unregistered' has no registered content location
  — refusing to claim a shred it cannot make` (`envelope.py:158-161`).
- **NO PARTIAL ERASURE.** `spine.reports.content_text` still `'UMA-REPORT-BYTES'`;
  `spine.ai_prose.prose` still `{'rationale':'UMA-PROSE-BYTES',…}`.
- **NO SHRED REPORTED.** All three registry rows still `shredded_at IS NULL`, salts
  intact (`32, 32, 1` bytes).

The `conn.transaction()` at `envelope.py:110` is doing exactly the work the docstring
claims: two committed-looking erasures rolled back because the third class could not be
erased.

### REFUSAL 2 — a scrub that erased nothing

An `ai_prose` envelope whose table row never landed (envelope created, `spine.ai_prose`
count 0), beside a real `report_content` envelope with a real report.

- Raised `ValueError`: `shred erased no content for envelope <uuid> (class 'ai_prose') —
  refusing to report a shred that did not happen` (`envelope.py:164-172`).
- **NO PARTIAL ERASURE.** The report that COULD be scrubbed is intact
  (`'VERA-REPORT-BYTES'`) — `ai_prose` sorts first, so `report_content`'s scrub never
  ran, and the rollback covers the case where it had.
- **NO SHRED REPORTED.** Both rows `shredded_at IS NULL`.

**The harm this exists to prevent does not occur.** In both refusals the primitive
erases nothing and announces nothing.

### The two WITHHOLD answers, also driven (`drive_withhold.py`)

`_prose_slice` returns `rows[0] if len(rows) == 1 else None` (`runs.py:327`).

| ancestry | prose rows written | `_prose_commitment` sealed | raw prose in the unerasable row |
|---|---|---|---|
| no ref resolves (`"report:1"`) | 0 | False | False |
| two slices, two cards | 0 | False | False |
| two reporters on ONE card | 0 | False | False |

No `ai_prose` envelope is minted for either person in the two-slice case. A paraphrase of
two people is never stored under one person's envelope.

---

## PROOF C · THE CARD-LESS PATH — DRIVEN

`ensure_envelope(..., card_id=None)` creates a registry row with `card_id IS NULL`
(confirmed from the catalog). Shredding it:

- Raised `ValueError` — and it is **the ROWCOUNT refusal, not the unregistered-class
  one**: `shred erased no content for envelope <uuid> (class 'report_content') —
  refusing to report a shred that did not happen`.
- `shredded_at` still NULL. Nothing erased, nothing reported.

So the comment at `envelope.py:126-148` is right about the control flow: the slice query
(`IS NOT DISTINCT FROM`, `envelope.py:152`) **resolves** the card-less row, and the scrub
(`card_id = %s`, never true of NULL) **refuses** it at the rowcount.

**The comment's four sub-claims, each checked against the code:**

| sub-claim | instrument | verdict |
|---|---|---|
| both scrubs match the card with a plain `card_id = %s` | `ast.literal_eval` of `_CONTENT_OF_CLASS`; `'card_id = %s' in v` True for both, `'IS NOT DISTINCT' in v` False for both | ✓ true |
| `report_content`'s `=` is byte-identical at `0358020` | `git show 0358020:…/envelope.py`, AST-extract both dicts; `sha256(entry)[:16]` = `3000730f7b696e93` on BOTH sides | ✓ true |
| `ai_prose`'s is NEW HERE | base dict keys `['report_content']`; new dict keys `['report_content','ai_prose']` | ✓ true |
| no path reaches it today | production `ensure_envelope` callers are exactly two — `intake.py:155` passes `card_id` from an unconditional `INSERT INTO spine.cards … RETURNING`, `runs.py:533` passes `str(prose_card)` from `spine.reports.card_id` (NOT NULL); and `information_schema` says `spine.ai_prose.card_id` is `is_nullable='NO'` | ✓ true |

**Fifth claim, also checked:** *"NO DOCKET ROW EXISTS FOR IT"* and *"the deferral is
disclosed in this landing's banner, land message and handoff entry"*. `grep -i
'card-less\|cardless'` over `fix_plan.md` returns two hits, both about a card-less
*event* in an unrelated probe — no docket row for the card-less scrub. The deferral IS
present in `banner-p0.md:1` ("ONE THING IS DEFERRED RATHER THAN CURED, AND NO DOCKET ROW
CARRIES IT"), `land-msg-p0.txt:71`, and `log-entry-p0.md:43-45,63-64`. ✓ true.

It fails in the safe direction. The disclosure is accurate.

---

## PROOF D · NOTHING WIDER — DRIVEN WITH REAL ROWS

Three real (person × card) slices, each with a real report row AND a real prose row
written by `record_step`. Card `X` carries persons `A` and `B`; card `Y` carries `A`.
One `shred_envelope` for `A`'s `report_content` envelope on `X`:

| slice | report `content_text` | `ai_prose.prose` | envelopes shredded |
|---|---|---|---|
| **A on card X** (the target) | `''` | `{}` | both |
| **B on card X** | `'BO-CARDP-REPORT'` — UNTOUCHED | `{'rationale':'BO-CARDP-PROSE'}` — UNTOUCHED | neither |
| **A on card Y** | `'PIA-CARDQ-REPORT'` — UNTOUCHED | `{'rationale':'PIA-CARDQ-PROSE'}` — UNTOUCHED | neither |

Salts: `0` bytes on A×X's two envelopes; `32` bytes on all four others. The blast radius
stops at the `(tenant × person × card)` slice in both directions.

---

## PROOF E · THE UNRUN PROBES — RUN, SAFELY, TWICE

`db/apply_harness.py:107` is `CONTAINER = "spine-scratch-pg"`, a fixed name with no env
override (`grep -n 'environ|getenv|argv'` over the file returns nothing). **I never
started that container.** I could run the probes safely, two ways, and did both.

**(1) The six assertions verbatim against my OWN container.** `tmp/2073/drive_e.py`
copies the §4c SQL and assertions byte-for-byte and points them at
`spine-intake-test-pg-2073`, including the harness's `named=` empty-witness rule:

```
SELECT prose      FROM spine.ai_prose  → refused, stderr carries "permission denied"
SELECT person_ref FROM spine.ai_prose  → refused, stderr carries "permission denied"
SELECT *          FROM spine.ai_prose  → refused, stderr carries "permission denied"
has_column_privilege(spine_console_owner, spine.ai_prose, person_ref, SELECT) = false
has_column_privilege(spine_console_owner, spine.ai_prose, card_id,    SELECT) = false
has_column_privilege(spine_console_owner, spine.ai_prose, prose,      SELECT) = true   ← the discriminator
```

**ALL SIX PASS.**

**(2) The whole harness, in its real position, under my own isolation.** I copied
`db/apply_harness.py` to `tmp/2073/harness/` with `migrations` symlinked, and changed
**exactly one line** — verified by `diff`, which prints only:

```
107c107
< CONTAINER = "spine-scratch-pg"
---
> CONTAINER = "spine-scratch-pg-2073"  # CODE DOOR isolation: never the fixed name
```

The harness uses `docker exec` only (no `-p`), so there is no port to collide either.
It replayed all 124 migrations from zero with sha reconciliation
(`• applied 0124_a_shreddable_home_for_ai_prose.sql · sha reconciled 5d5cf661e727…` —
the same digest the package pins) and finished:

```
• prose store (0124): reader DENIED spine.ai_prose on three reach shapes · `person_ref` and
  `card_id` denied to the OWNER itself · `prose` held by the OWNER, so the rationale surface
  can actually be built
db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL
```

Its own anti-witness line independently reports **"across ALL 76 relations in every
non-system schema"**, which is proof G's surface count arriving from a second direction.

**The maker's disclosure that the probes were WRITTEN BUT NOT RUN was honest, and they
are now run. They pass.** No other agent's container was touched; `spine-scratch-pg` was
never started; my copy's container is reaped.

---

## PROOF F · THE COMMITMENT

| claim | instrument | result |
|---|---|---|
| salt is 256 CSPRNG bits | `envelope.py:32` is `secrets.token_bytes(32)` — the stdlib CSPRNG, not `random`; live `len(salt)` = **32 bytes = 256 bits** | ✓ |
| commitment is the salted house primitive | `output->'_prose_commitment'->>'alg'` = `sha256-salted-v1` | ✓ |
| it recomputes from the envelope's salt | `sha256(salt ‖ json.dumps(prose, sort_keys=True))` == the sealed `hex` | ✓ |
| it is NOT the bare digest of the prose | `sha256(json.dumps(prose))` ≠ the sealed `hex` | ✓ |
| no raw prose reaches the unerasable row | `'FEN-PROSE-SECRET' not in json.dumps(output)`; keys are `confidence, emergency_like, _prose_withheld, campus_relevant, _prose_commitment, person_implicating` | ✓ |
| the salt is DESTROYED with the content | after the shred `octet_length(wrapped_dek)` = **0** | ✓ |
| the commitment SURVIVES (proof intact) | `output->'_prose_commitment'` unchanged after the shred | ✓ |

**Confirmation-oracle sweep over everything that survives the erasure.** I enumerated the
surviving artefacts and asked of each whether it lets anyone confirm a guess about the
erased prose:

| survivor | can it confirm a prose guess? |
|---|---|
| `ai_runs.output->'_prose_commitment'.hex` = `sha256(salt‖prose)` | **No.** Needs the salt; the salt is 256 uniform CSPRNG bits and is zeroed. |
| `dek_registry.salt_commitment` = `sha256(salt)`, 32 bytes, **not cleared by the shred** | **No.** It commits to the salt, not to the content; recovering the salt from it is a 256-bit preimage. Verified live: the surviving bytes equal `sha256(salt)` exactly. |
| `ai_runs.output->'_prose_withheld'` = `['category_hint','rationale']` | **No.** Field NAMES, no content. |
| the `spine.ai_prose` row itself: `run_id, tenant_id, card_id, person_ref` survive, `prose` → `{}` | **No** content. Identity survival is the pre-existing house rule — `spine.reports.reporter_ref` survives its own scrub at `0358020` too. Named in FOR THE FOUNDER as a consistency note. |

**No confirmation oracle over erased prose exists. Proof F passes.** One inherited
oracle over the erased *report* — `prompt_hash` — is named in FOR THE FOUNDER below; it
is byte-identical at base and is not this landing's.

---

## PROOF G · THE IMMUTABLE CLASS

**Text counts, derived by me** over `strip_comments(migration)` with the file's own
regexes, run at both `0358020` (via `git show`) and with `0124` present:

| anchor | at `0358020` (123 files) | with `0124` (124 files) | claim |
|---|---|---|---|
| `ENABLE\s+ALWAYS\s+TRIGGER` | **62** | **62** | 62, **unmoved** ✓ |
| `ENABLE\s+ROW\s+LEVEL\s+SECURITY` | **55** | **56** | 55 → 56 ✓ |

**Live counts** on a database built from migration zero (`pg_class` / `pg_trigger`,
worker 2073):

| measurement | result | claim |
|---|---|---|
| `count(*) FILTER (relrowsecurity), count(*)` over `spine` `relkind='r'` | **(52, 66)** | 52 of 66 ✓ |
| same, `FILTER (relforcerowsecurity)` | **52** | 52 FORCE ✓ |
| non-internal `tgenabled='A'` triggers in `spine` | **57** | 57, **unmoved** ✓ |
| surfaces (`relkind IN ('r','v','m','p')`, non-system schemas) | **76**, `spine.ai_prose` present | 75 → 76 ✓ |

**The new table is genuinely OUTSIDE `0007` R4 — measured behaviourally, not read:**

- `spine.ai_prose` carries **zero** non-internal triggers (`pg_trigger` query returned `[]`).
- It is absent from the 35-table ALWAYS-trigger list I enumerated from the catalog
  (`ai_runs` is on it).
- **Driven:** `UPDATE spine.ai_prose …` → **ALLOWED**; `DELETE FROM spine.ai_prose …` →
  **ALLOWED**. Control on the same connection: `UPDATE spine.ai_runs …` and `DELETE FROM
  spine.ai_runs …` → both **REFUSED** — *"INSERT-only at rest (the immutable-at-rest
  class …)"*. The class boundary is real and `ai_prose` is on the erasable side of it.
- And it is RLS-enabled AND RLS-forced (`relrowsecurity, relforcerowsecurity` = `(True,
  True)`), so "outside the immutable class" did not mean "outside tenant isolation".

**Were the two constants RE-DERIVED, or edited to silence a tripwire?** From the diff and
my own measurements:

- `test_migrations.py`: `55` → `56` at the assertion; the docstring above it is edited in
  the same hunk to carry the new reading AND its live reconciliation (`52 of 66 … and 52
  FORCE`), and the `_WEAKENING` note's **already-stale** `53` is corrected to `56` with
  the staleness disclosed rather than quietly fixed. The **ALWAYS** assertion beside it
  is left at `62` and untouched.
- `test_access_matrix.py`: `75` → `76`, where `self.surfaces` is computed live from
  `pg_class`; the constant is a pin over a derivation, not a stored number.
- **The discriminating evidence:** each delta is exactly `+1` and exactly accounted for
  by the one new table, while the two anchors the migration does NOT touch (`62` text,
  `57` live) did **not** move, and `relforcerowsecurity` still equals `relrowsecurity`.
  A number edited to silence a tripwire would not have to reconcile against three
  independent readings that all stayed put. Both constants are re-derived.

---

## PROOF H · MIGRATION HYGIENE

| claim | instrument | result |
|---|---|---|
| `0124` is not reversible and says so | `0124:64-72` — *"FORWARD-ONLY, SAID PLAINLY … **It is NOT reversible.**"*, with the honest undo named as a later forward migration dropping the table and the class entry together | ✓ |
| the repository genuinely has no down-migrations | `ls db/migrations \| grep -ci 'down\|revert\|rollback'` = **0** over **124** files | ✓ |
| gapless with `0124` added | `[int(p.name.split('_')[0]) for p in sorted(glob)] == list(range(1,125))` → **True**, 124 files | ✓ |
| per-file sha ledger holds | every file contains `INSERT INTO spine.schema_migrations` and its own quoted version — **0 exceptions** over 124; `0124:210-211` self-records | ✓ |
| the ledger reconciles live | the harness printed `• applied 0124_… · sha reconciled 5d5cf661e727…`, matching the package digest | ✓ |
| **all four appliers replay from zero** | see below | ✓ |

The four appliers and the glob each uses:

1. `db/apply_harness.py:65` — `sorted(glob("*.sql"))` — **driven end to end this session,
   124 migrations from zero, `db-apply: GREEN`**
2. `infra/migrate.sh:67` — `[0-9][0-9][0-9][0-9]_*.sql` — matches `0124_…` ✓
3. `packages/spine/tests/db_util.py:29` — `sorted(glob("[0-9]*.sql"))` — **driven from
   zero on every `start_db()` this session**, including both 327-test suites
4. `evals/tranche/run62.sh:53` — `"$REPO"/db/migrations/*.sql` — matches ✓

All four globs match `0124_a_shreddable_home_for_ai_prose.sql` (checked with
`fnmatch`), and the 4-digit zero-padded name sorts last under all four. Two of the four
were actually replayed from zero here; the other two differ only in their glob, which I
checked directly.

---

## PROOF I · THE CONSOLE — ALL FOUR ARMS DRIVEN · 18 checks, 0 failed

**First, the arms are unchanged — proven by extraction, not by eye.** I pulled the
`CROSS JOIN LATERAL ( … ) w` block out of both `0030_the_shred_follows_the_ancestry.sql`
and `0124` with the same regex and compared:

```
0030 arms found: True | 0124 arms found: True
BYTE-FOR-BYTE IDENTICAL: True
```

**Then each arm driven live** (`tmp/2073/drive_i.py`):

| case | `evidence_withheld` | `claim` |
|---|---|---|
| **CONTROL** — clean run, ancestry resolves | `False` | carries `_prose`, and `_prose->>'rationale'` = the model's own words; `prompt_hash` rendered |
| **arm 0** — THIS card crypto-shredded | `True` | `NULL`; `prompt_hash` `NULL` too; the store underneath holds `{}`; **the row STAYS and is counted** |
| **arm 1** — `source_refs` not an array | `True` | `NULL` |
| **arm 2** — empty ancestry | `True` | `NULL` |
| **arm 3a** — ref unparseable (`report:not-a-uuid`) | `True` | — |
| **arm 3b** — ref unresolvable (unknown uuid) | `True` | — |
| **arm 3c** — ancestor `shield_level='elevated'` | `True` | — |
| **arm 3d** — ancestor on ANOTHER card, that card shredded | `False` before the shred → **`True`** after | the cross-card arm `0029` missed, still closed |

And the surface actually works for the role it exists for: as `spine_console_reader`
(which the §4c probes prove cannot touch `spine.ai_prose` directly),
`SELECT claim->'_prose'->>'rationale' FROM console.card_evidence` returns the rationale
through the DEFINER view. **The interim cure's stated cost is repaid, and `claim`, its
`_prose` and `prompt_hash` withhold together** — on the shred all three go at once, so
the two answers cannot disagree.

---

## PROOF J · THE WINDOW — DRIVEN ON THROWAWAY CLONES

Clone 1 (`git clone --no-hardlinks` of the founder's checkout, `main` at `0358020`,
0 dirty), `SHA=0358020 LIBRATION_REPO=<clone> LIBRATION_DRYRUN=1 bash
free-tree-window-p0.sh`:

```
-- 1 · preconditions PASSED; branch will be: shred-a-model-s-paraphrase-gets-a-home-a-shred-can-reach
-- 2a · copied 9 package file(s) into the tree
  fix_plan:  +93 -1   (removed must be 1 — the unticked docket line)
  handoff:   +71 -0   (removed must be 0)
  banner on top: yes
  docket ticked: 1 (expect 1)
  markers left:  0 (expect 0)
  residue:       11 (expect 11 — 9 package paths, fix_plan.md, session/HANDOFF_LOG.md)
```

**9 copied ✓ · residue 11 ✓.**

| further claim | instrument | result |
|---|---|---|
| the tree it produces ≡ `pkg/` | `cmp` over all 9 derived paths | **identical: 9 · differing: 0** ✓ |
| `Ran 51 tests OK` in that tree | `SPINE_TEST_WORKER=2073 python3.14 -m unittest …test_understand …test_migrations` **in the window-produced tree** | **`Ran 51 tests in 15.615s` · `OK`** ✓ |
| not re-runnable | second invocation | `REFUSE: the tree is not clean:` ✓ |

**Validate-then-write, falsified deliberately.** I did not falsify an early precondition
(which proves little). Clone 2, `main`, **0 dirty**, with a committed
`db/migrations/0125_zz_placeholder.sql` so that the **LAST** precondition in section 1
(`:135-136`, after the world checks, the four text checks, the branch derivation, the
`fix_plan.md` shape check, the handoff check and **all nine digest checks**) is the one
that fails:

```
-- DRY RUN: skipping the open-pull-request check
REFUSE: the last migration in the tree is 0125, so 0124 is not the next free number
TREE AFTER REFUSAL: 0 dirty (must be 0 — nothing was written)
```

**It refused at the deepest precondition with the tree 0 dirty.** The header's claim —
*"The first byte this script writes is the package copy in section 2"* — is structurally
true, and the nine digests it pins are the fourteen-digest table's nine `pkg/` rows,
which I measured independently at the top of this report.

---

## PROOF K · `envelope.py` +91/−20

Derived with git's own diff algorithm, not by counting lines:

```
git diff --no-index --numstat <0358020 envelope.py> <package envelope.py>
→ 91   20   .../spine/store/envelope.py
```

**+91/−20 ✓.** And while I had the instrument out, all eight numstats in the maker's
table, each re-derived the same way: `test_understand.py` **+226/−3** · `runs.py`
**+162/−19** · `envelope.py` **+91/−20** · `test_migrations.py` **+52/−6** ·
`apply_harness.py` **+31/−0** · `test_access_matrix.py` **+14/−2** · `pipeline.py`
**+13/−5** · `test_console.py` **+12/−0**. **8/8 match.** `0124` is **213** lines
(`wc -l`), as claimed. The six new tests in `test_understand.py` are six
(`git diff -U0 | grep -c '^+    def test_'` = 6) and all six ran inside the 327.

---

## FINDINGS

### 1 · `dek_envelope_unique` refuses a post-shred envelope — NEW REACHABILITY, fails closed · **LOW**, founder's to rule

The banner door handed this to me as its LIMIT 5, and I carry its hedge **verbatim**:

> *"`0007:166-167`'s `dek_envelope_unique` has no partial `WHERE shredded_at IS NULL`
> while `ensure_envelope` filters on it, so a second envelope for an already-shredded
> slice+class may be refused by the constraint. Pre-existing on `report_content`, now
> also reachable via `ai_prose`. **I have read the constraint and both code paths; I
> have not observed the behaviour.** Consistent with a failure, not proof of one."*

**I observed it.** `0007:166-167` is
`UNIQUE NULLS NOT DISTINCT (tenant_id, person_ref, data_class, card_id)` with no partial
predicate, while `ensure_envelope` looks up with `… AND shredded_at IS NULL`
(`envelope.py:27`). Driven (`tmp/2073/drive_postshred.py`), after a shred of person `Z`'s
slice on card `C`:

```
report_content: RAISED UniqueViolation :: duplicate key value violates unique constraint "dek_envelope_unique"
ai_prose:       RAISED UniqueViolation :: duplicate key value violates unique constraint "dek_envelope_unique"
a SECOND U-step on the shredded card: record_step RAISED UniqueViolation
```

**It is new reachability, and that is this landing's to own.** At `0358020`
`ensure_envelope` had exactly ONE production caller — `intake.py:155` — and
`intake_report` mints a FRESH card unconditionally before it, so the collision could
never be reached from the live path. `runs.py:533` is the first caller that reuses an
**existing** card (the ancestor report's). The narrowest reaching sequence I could
construct: U-step writes prose → member exercises erasure → a later U-step on the same
card with the same ancestry (the crash-recovery re-run `worker.py:522-534` describes, or
a shred landing mid-pass between two of the eight steps).

**Why it is not a refusal.** It fails CLOSED and LOUDLY. `record_step`'s
`conn.transaction()` rolls the whole run back, the worker's per-card isolation lands the
card in `triage_review`, nothing unerasable is written, no shred is falsely reported, and
no content leaks. The failure mode is an unavailable pipeline, never an unerasable
paraphrase — the opposite direction from the P0 this landing cures. And today nothing
runs.

**Cure, exactly:** either make the constraint partial (`… WHERE shredded_at IS NULL`, in
a forward migration) or have `ensure_envelope` reuse the shredded row rather than insert
beside it. Both are behaviour changes touching a destructive primitive's neighbourhood,
so **neither belongs in this landing** — see FOR THE FOUNDER.

### 2 · `prompt_hash` stays a bare digest, and the new comment's reason for it is stale · **INFORMATIONAL**, pre-existing

`runs.py:543` states, as the justification for salting the prose commitment:

> *"`prompt_hash` above is a bare sha256 and says so: **it has no envelope to reach**.
> This one does."*

In the branch that comment sits in, an envelope demonstrably **does** exist by then:
`ensure_envelope` is called at `runs.py:533`, the comment itself sits at `runs.py:543`,
and `prompt_hash(prompt)` is evaluated at `runs.py:567` — same function, same
transaction, `salt` still in scope. The justification is stale in exactly the branch it
is written in.

The **exposure**, by contrast, is not this landing's and I checked rather than assumed:
`prompt_hash`'s source is byte-identical at `0358020` (AST-extracted, `sha256(segment)`
= `819dc8d822b4cf40` on both sides). The module's own test says *"A prompt can carry a
member's words; the hash cannot"* — the hash does not carry them, but a bare digest **of**
them, in a row that forbids repair, survives the shred and lets a holder of a candidate
report text confirm a guess. That is the very argument `runs.py:543-551` makes for the
prose. It confirms a guess about the erased **report**, not the erased **prose**, so
**proof F is not violated and this is not a refusal** — but the reasoning is now
asymmetric and the founder should see it.

### 3 · `shred_envelope` is idempotent and the second call reports a shred · **INFORMATIONAL**

The slice query (`envelope.py:149-154`) carries no `shredded_at IS NULL` filter, so a
re-shred re-resolves the already-shredded slice; the scrubs still MATCH their rows
(rowcount > 0, values already empty), so the call succeeds and re-stamps `shredded_at`.
Driven: `EDGE1 re-shred: SUCCEEDED`. No harm — nothing is unerased and nothing leaks —
but a second call reports a shred it did not need to make. Noting, not asking for a cure.

### 4 · Identity survives the shred in `spine.ai_prose` · **INFORMATIONAL**

After the shred the `ai_prose` row keeps `run_id, tenant_id, card_id, person_ref`; only
`prose` becomes `'{}'`. This mirrors `spine.reports`, which keeps `reporter_ref` after
its own scrub at `0358020`. Consistent with the house rule (erasure erases CONTENT), and
named only because the new table is the first place a reader might expect otherwise.

### 5 · `"verifiable forever"` is a pre-existing over-claim, carried forward · **INFORMATIONAL**

`envelope.py:86` says the sealed chain keeps its salted commitments *"verifiable
forever"*. After the salt dies the commitment is precisely **not** re-computable — which
is the design (E10.3's "content gone, proof intact" is about the chain's integrity, not
about re-checking the digest). The phrase is at `0358020` (`envelope.py:73` at base) and
is unchanged here. Named so it is not read as a new claim this landing made.

---

## FOR THE FOUNDER

Three things are yours, and only one of them is new.

**1 · The card-less scrub, already before you.** The maker's own comment says moving
`_CONTENT_OF_CLASS`'s two statements from `card_id = %s` to `IS NOT DISTINCT FROM` is a
behaviour change to a destructive primitive and is yours to rule. I drove it and confirm
the shape of the question: a card-less slice **resolves and then refuses at the
rowcount** — it erases nothing and raises. Nothing reaches it today (both production
registry writers pass a real card; `spine.ai_prose.card_id` is `NOT NULL`). It fails in
the safe direction, the deferral carries no docket row, and it is disclosed in the
banner, the land message and the handoff entry. **Nothing here needs to change before
this lands.**

**2 · `dek_envelope_unique` — NEW, and the one thing this landing makes reachable that
was not reachable before.** (The banner door raised it in round 1 as your item 3; this
is the observation it could not make.) `ensure_envelope` filters `shredded_at IS NULL`; the
constraint does not. Before today `ensure_envelope` had one caller and it always minted a
fresh card, so the two could not collide. `runs.py` is the first caller that reuses an
existing card, and I observed the collision: `UniqueViolation` on both classes, and a
second U-step on a shredded card fails outright. **It fails closed** — the run rolls
back, nothing unerasable is written, no shred is falsely reported, and nothing runs
today — so it is not a reason to hold this landing. But the cure (a partial constraint,
or reusing the shredded row) is itself a change in the neighbourhood of a destructive
primitive, which is why I am not asking the maker to slip it into this package. It wants
its own forward migration and its own door.

**3 · The asymmetry between `prompt_hash` and the prose commitment.** This landing salts
the prose commitment for a stated reason: a bare digest of member-derived text, in a row
that forbids repair, outlives the erasure as a confirmation oracle. That exact argument
also describes `prompt_hash`, which is bare, which is in the same row, and which survives
the shred. It is **pre-existing and byte-identical at `0358020`** — this landing neither
causes nor widens it — and it confirms a guess about the erased *report*, not the erased
*prose*, so the proof this door was asked for holds. What has changed is only the
comment's reason for leaving it alone (`runs.py:543`: *"it has no envelope to reach"*),
which is no longer true in the branch it is written in, where an envelope was created
ten lines above it and is still in scope where `prompt_hash` is computed. If you want the
house to hold one rule rather than two, that is a separate landing; if you want the
comment corrected to the reason that survives, it is a one-line edit and I did not make
it, because I am a checker.

Nothing above is a reason to refuse. The thing this package exists to do — make one act
of erasure reach the model's retelling of the words it erases — **it does, and I watched
it do it.**

---

## ACCOUNTING

| | at start | at end |
|---|---|---|
| founder's checkout branch | `main` | `main` |
| founder's checkout HEAD | `0358020e0652b2d277a8bc298c7b99795cd57dcd` | `0358020e0652b2d277a8bc298c7b99795cd57dcd` |
| founder's checkout dirty set | **0** files | **0** files |
| the fourteen digests | 14/14 match | 14/14 match |

- **The founder's checkout was read and never written.** Every execution ran in
  `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/2073/` — a `git clone --no-hardlinks`
  for the drives and the suites, two further throwaway clones for the window.
- **`SPINE_TEST_WORKER=2073` and nothing else**, on every invocation that touches a
  database. Container `spine-intake-test-pg-2073`, port `7574`.
- **No other agent's container was touched.** Workers `2077`, `1019`, `732` were running
  throughout and are running now, untouched. **`spine-scratch-pg` was never started** —
  my harness copy differed from the package file by exactly one line, the container name,
  and ran as `spine-scratch-pg-2073`.
- **Disclosed, because an accounting that only reports what it expected is worth less:**
  a worker-0 container `spine-intake-test-pg` (the legacy hand-run identity, no suffix)
  appeared at `2026-09-12T23:09:53Z`, inside my session window. **It is not mine.** Every
  one of my database invocations carried `SPINE_TEST_WORKER=2073`, and the only
  subprocess any of my 17 modules spawns (`test_pipeline.py:1208`) imports the pipeline
  module and never touches a database. I did not create it and I did not touch it.
- **My containers are reaped:** `docker rm -f -v spine-intake-test-pg-2073` at close; the
  harness reaps `spine-scratch-pg-2073` itself (`--rm` plus its own `finally`). `docker
  ps -a` at close lists four containers, none of them mine.
- **Suites run serially, never in parallel.** Two full suite runs, one 51-test run, one
  harness run, five hand-written drivers — one at a time.
- **No whole-oracle run.** No `evals/run_evals.py`, no `evals/statespec_shards.py`, no
  `crucible/boot.sh`. Module tests under `unittest` only.
- **No model calls. Nothing pushed to `origin`. No file in any repository was edited by
  this door**; the only bytes I wrote outside scratch are this report.
- **Sealed paths honoured:** `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`,
  anything named `DOSSIER`, `crucible/ANSWERS*`, any `.env`, `~/Work/Libration Docs` —
  none opened. No person-data span and no token is printed above; the only content
  strings quoted are synthetic fixtures I wrote myself (`ADA-REPORT-BYTES` and its
  siblings).
- **Scratch removed** at close: `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/2073/`.

### What I could NOT verify, and what would settle it

- **The maker's four sabotages** were not re-driven as sabotages. I judged that my own
  independent drives cover the same ground more directly and from the other side: my
  REFUSAL 1 exercises the missing-`ai_prose`-entry sabotage's mechanism, B4/B5 exercise
  the narrowed-sweep sabotage's ground, F5 exercises the bare-digest sabotage, and
  `drive_withhold.py` exercises the dropped-ambiguous-slice-guard sabotage. What is NOT
  settled is that restoring the tree after each sabotage left it byte-identical — the
  maker reports that and the banner door checked the arithmetic; I did not re-run it.
  A `git diff --stat` against a pre-sabotage copy in a fresh clone would settle it.
- **Production reachability of finding 1** is bounded by reading, not by driving: I
  showed the collision is real and that `runs.py` is the first caller able to reach it,
  but I did not drive a full worker beat to produce the sequence end to end. Running
  `worker.py`'s beat against a card shredded mid-pass would settle it. It does not change
  the severity: the failure is closed and loud either way.

---

CODE DOOR: SAFE TO LAND
