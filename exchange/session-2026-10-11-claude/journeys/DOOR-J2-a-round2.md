*Saved verbatim by the orchestrating hand from worker 4953's SubagentHandback message (round 2; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 14:43 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 4953, round 2 re-check: J2 tip `b39d25eb17913f19bf29e09b40ca1a68533c6e30` (one commit over `8d3990a42`)

The worktree was unchanged by my runs: HEAD `b39d25eb1…`, `git status --porcelain` printed 0 lines before and after, and `--ignored` listed only `web/dist/`, `web/node_modules/`, `web/tsconfig.tsbuildinfo`. Containers for 4953 at the end: `0`. My scratch directory is deleted.

**1. The trigger, driven against the tip's code with the harness database**
- **The render flow as `spine_app`** (`_conn` patched to `SET ROLE spine_app`; roles used: `['spine_app']`):
  - bare id: `404 {"detail":"unknown report"}`
  - honest token: `200 {"sealed":true,"already_sealed":false}`
  - same token again: `200 {…"already_sealed":true}`
  - end state: overlay `contact_attempted`, two `redirect.*` facts.
- **The catalog row:** `('reports_render_token_digest_written_once', 'A', 'CREATE TRIGGER … BEFORE UPDATE ON spine.reports FOR EACH ROW EXECUTE FUNCTION spine.forbid_render_token_digest_change()')`.
- **Direct writes as `spine_app`:**
  - first write (NULL to digest): `ALLOWED`
  - change: `REFUSED sqlstate=23514 constraint=reports_render_token_digest_written_once`
  - clear: `REFUSED sqlstate=23514 constraint=reports_render_token_digest_written_once`
  - same value: `ALLOWED`; an update of another column: `ALLOWED`
  - `DISABLE TRIGGER`: `REFUSED 42501 must be owner of table reports`
  - `SET session_replication_role = replica`: `REFUSED 42501`
- **As the superuser, who is also the table owner (`postgres`) in the harness:**
  - change and clear: both `REFUSED 23514`, same constraint
  - under `session_replication_role = replica`, change and clear: both `REFUSED 23514`. ENABLE ALWAYS holds.
  - the digest was left unchanged: `True`
  - `DISABLE TRIGGER`: `ALLOWED`. That is the ceiling every trigger in the house shares; `spine_app` cannot do it.
- **House style:** the trigger matches 0106's `forbid_notice_content_change_after_approval`: a plain `CREATE FUNCTION` with no `OR REPLACE`, BEFORE UPDATE, then `ENABLE ALWAYS`. It raises 23514 with a named constraint, which is 0126's form.
- **Sabotage:** with the trigger removed from 0129 and the function kept, the new witness fails 3 times: two `CheckViolation not raised` (change and clear) and `None != '\\x…'` (the app role had cleared the digest).

**2. The one further base pin** (computed with the repo's own `strip_comments` over `db/migrations`)
- main `a2eed0dfb`: 128 migrations, stripped ALWAYS `106`
- `8d3990a42`: 129 migrations, `106` (0129 contributes 0)
- `b39d25eb1`: 129 migrations, `107` (0129 contributes 1)

**3. `test_schema_immutability`:** `Ran 5 tests in 17.524s` / `OK`. `_census_the_migrations_declare()` returns 102 pairs, including `('spine.reports', 'reports_render_token_digest_written_once')`. The live side carries the trigger with `tgenabled='A'`, and the set equality is green.

**4. Modules on the tip, one per shell call**
- `test_governed_handoff` (background, run first, exit 0): `Ran 91 tests in 611.983s` / `OK`
- `test_governed_handoff_races` (background, exit 0): `Ran 57 tests in 391.222s` / `OK`
- `test_migrations`: `Ran 10 … 0.402s` / `OK`
- `test_tenancy_guard`: `Ran 11 … 18.094s` / `OK`
- `test_api`: `Ran 26 … 38.818s` / `OK`
- `test_deflection_channel`: `Ran 13 … 17.700s` / `OK`
- `test_journey_1_member_reports`: `Ran 1 … 46.433s` / `OK`; its sha256 is `361c512a582780acfb86ecea42a23d97ef97a3aab2f8a5d795122eaba3adeb95`
- `test_suite_integrity`: `Ran 6 … 36.060s` / `OK`
- `test_stranger`: `FAILED (errors=44)`; `uniq -c` prints `44 Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`
- `tools/stranger_sources.json`: blob `df37ab70…` on main and on the tip, so unchanged
- archmap: `byte-equal to regeneration`

## 64(b)
Method as in round 1: the `ast.unparse` multiset of assertion calls inside `def test*`, helpers counted apart. Counts are `8d3990a42` → `b39d25eb1`.
- **`test_migrations`:** 34 → 34. One assertion changed:
  - before: `self.assertEqual(sum((len(re.findall('ENABLE\\s+ALWAYS\\s+TRIGGER', s, re.IGNORECASE)) for s in stripped)), 106, "the ENABLE ALWAYS TRIGGER anchor moved. …")`
  - after: the same statement with `107`.
  - It is still an exact equality and matches my measurement above. The re-measure is recorded in all three places: the `_WEAKENING` note ("the stripped ALWAYS anchor is 107 … 106 is history"), the docstring ("129 migrations carry 107 comment-stripped ALWAYS occurrences and 64 ENABLE RLS"), and the in-test comment.
- **`test_deflection_channel`:** 26 → 32, with 6 added and 0 removed.
- **Every other module:** the multiset is identical.
- **From main to this tip, 4 base assertions changed in total:** one in races and two in journey 1 (round 2's call-argument edits), plus this pin.
- **The eleven repeat-contract assertions:** none was removed or changed.
- **Verdict:** no check is weakened, narrowed or bypassed.

## BLOCKING
**None.**

## Advisory
- **A1. The guard function does not pin its `search_path`.** It follows 0106's form. 0126's newer form adds `SECURITY INVOKER SET search_path = pg_catalog, spine`. The body calls only `format()`, which resolves in `pg_catalog`, so I found no reachable hijack.
- **A2. Round 1's integration debt still stands.** It is the 0129 renumber, the journey 1 stranger re-bind, and FD-1's bundle sha. The renumber now also touches the stripped-ALWAYS pin, but only if the units ahead of this one add ALWAYS triggers.

## Could not verify
- A deployed `spine_app` LOGIN connection. I reached the role by `SET ROLE` from the superuser.
- An owner that is not a superuser: in the harness the owner is `postgres`, a superuser.
- CI's Python 3.12: I ran the local interpreter.

SAFE
