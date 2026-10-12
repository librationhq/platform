*Saved verbatim by the orchestrating hand from worker 4953's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:43 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

DOOR 4953: J2 render token, `claude/j2-render-token-4944` at `8d3990a42f7efb0e61f278ceac37cb0937e68320` over `a2eed0dfb`

The worktree was the same before and after my runs. HEAD is `8d3990a42…`. `git status --porcelain | wc -l` printed `0` both times. `--ignored` listed only `web/dist/`, `web/node_modules/`, `web/tsconfig.tsbuildinfo`. My scratch copies were `git archive` extractions, with `sheets`, `exchange/founder-lane`, `exchange/sealed-lane`, `*DOSSIER*`, `crucible/ANSWERS*` and `.env` excluded at extraction, so those paths never reached disk. The scratch directory is deleted.

**1. The forgery** (my drive script against the harness database, worker 4953)
- On main, with no session:
  - `queue (no session): 200 report_id from queue == receipt's: True`
  - `stranger bare-id render: 200 {"sealed":true,"already_sealed":false}  facts=('contact_attempted', [('redirect.deflection_sealed', {...'surface': 'member_web'...}), ('redirect.contact_attempted', {...})])`
- On the tip:
  - `stranger bare-id render: 404 {"detail":"unknown report"}  facts=('engaged', [])`
  - The unknown-id answer is byte-identical: `unknown id bare: 404 {"detail":"unknown report"}`.

**2. The honest path** (tip)
- The receipt now carries `render_token: <str len 43>`. That is `token_urlsafe(32)`, 256 bits.
- `other token same shape (pre-seal): 404 … facts=('engaged', [])`
- `honest token: 200 {"sealed":true,"already_sealed":false}`. Facts became `contact_attempted` plus the same two `redirect.*` literals with the same payloads that main staged.
- `same token again: 200 {"sealed":true,"already_sealed":true}`, with no new facts.
- After the seal, each of these answered `404 {"detail":"unknown report"}` and the facts stayed unchanged:
  - another token of the same shape;
  - the bare id;
  - an unknown id carrying the honest token.
- `no-live-deflection + wrong token: 409 {"detail":"no live deflection on this card — sealing it would be a false event"}`
- `wrong channel + wrong token: 409 {"detail":"This endpoint cannot confirm a web deflection for this report."}`
- In the code, both 409s (app.py:483-494) come before the token check (app.py:495-499). The comparison is `hmac.compare_digest`. The open queue's `QueueRow` already serves `overlay`, `report_id` and `source_channel`, so the 409s tell a stranger nothing new.
- A body with an extra field, or an empty token, gets 422 before any database read.

**3. Red first** (the tip's test files laid over main's code)
- `test_api`: `FAILED (failures=1, errors=8)`.
  - J2a fails on behaviour: `AssertionError: Tuples differ: (200, {'sealed': True, 'already_sealed': False}) != (404, {'detail': 'unknown report'})`.
  - The other 8 are `KeyError: 'render_token'`.
- `test_journey_1`: `KeyError: 'render_token'`.
- `test_deflection_channel`: errors=16, of which 13 are `UndefinedColumn … render_token_digest` and 3 are `KeyError`.
- Web: the new a11y test fails over main's `ReportPage`: `SyntaxError: "undefined" is not valid JSON`, because main sends no body.
- On the tip all of these are green (see item 6).
- Sabotages. Each was applied to a copy of the tip, run against the whole `test_api`, and the file restored and `cmp`-checked against the tip:
  - S1, accept any token: J2b `(200, {…False}) != (404, …)`
  - S2, skip the check once the card is sealed: J2b `(200, {…'already_sealed': True}) != (404, …)`
  - S3, 409 on a bare id: J2a and J2b `(409, …) != (404, …)`
  - S4 (mine), a missing body skips the check: J2a `(200, …) != (404, …)`. Journey 1 also goes red: `AssertionError: 200 != 404 : a bare id sealed the deflection`.

**4. The migration**
- The column is `bytea`, nullable, with `CHECK (octet_length(render_token_digest) = 32)`. A live write of a 1-byte digest was refused with `CheckViolation … reports_render_token_digest_is_sha256`.
- The file adds no GRANT. The column inherits 0116's table-level grant `SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA spine TO spine_app`. Measured on the database: `app-role privs S/I/U/D: (True, True, True, False)`.
- Row-level security on `spine.reports`: `(True, True)`, i.e. enabled and forced since 0004.
- The renumber comment is present at line 6. `test_migrations` is green.
- Renumbering at integration will touch:
  - the filename;
  - line 1;
  - the line-6 comment;
  - `VALUES ('0129'…)`;
  - the ARCHITECTURE_MAP.md row (regenerate it);
  - three comment mentions of 0129 in app.py, at lines 381, 452 and 527.

**5. The SPA**
- `ReportPage.tsx` sends `{render_token}` as JSON on its one call, and skips the call when the token is null.
- `npm --prefix web test`: `Test Files  11 passed (11)`, `Tests  372 passed (372)`.
- `npm --prefix web run build`: `✓ built in 118ms`.
- For the hand: FD-1 pins the built bundle by sha, so it must be re-bound at integration.

**6. Modules whole on the tip** (one per shell call)
- `test_api`: `Ran 26 tests in 37.525s` / `OK`
- `test_deflection_channel`: `Ran 12 … 17.399s` / `OK`
- `test_journey_1_member_reports`: `Ran 1 … 20.769s` / `OK`
- `test_migrations`: `Ran 10 … 0.438s` / `OK`
- `test_damper`: `Ran 57 … 22.619s` / `OK`
- `test_tenancy_guard`: `Ran 11 … 17.899s` / `OK`
- `test_overlay_release`: `Ran 11 … 36.232s` / `OK`
- `test_suite_integrity`: `Ran 6 … 36.702s` / `OK`
- `test_governed_handoff` (background, exit 0): `Ran 91 tests in 619.879s` / `OK`
- `test_governed_handoff_races` (background, exit 0): `Ran 57 tests in 397.686s` / `OK`
- `archmap --check`: `byte-equal to regeneration`
- `test_stranger`: `FAILED (errors=44)`. The `uniq -c` printed `44 Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`.
- `tools/stranger_sources.json` has blob `df37ab70…` on both main and the tip, so it is byte-identical.

## 64(b)
Method: the `ast.unparse` multiset of `assert*`/`fail*` calls inside `def test*`, with helpers counted apart. Counts below are main → tip.
- `test_api`: test bodies 86→108, helpers 0→2. That is +24 added, 0 removed.
- `test_deflection_channel`: 26/17 unchanged.
- `test_governed_handoff`: 719/79 unchanged.
- `test_governed_handoff_races`: 317/17. One assertion changed:
  - before: `self.assertTrue(self.api.deflection_rendered(UUID(report)).sealed)`
  - after: `self.assertTrue(self.api.deflection_rendered(UUID(report), self.api.DeflectionRenderIn(render_token=r.json()['render_token'])).sealed)`
- `test_journey_1`: 91→92. Two changed and one added:
  - before: `self.assertEqual(self.client.post(rendered.format(smoke['report_id'])).json(), {'sealed': True, 'already_sealed': False})` (and the same with `True`)
  - after: the same statements with `, json=held` added; the expected values are identical.
  - added: `self.assertEqual(self.client.post(rendered.format(smoke['report_id'])).status_code, 404, 'a bare id sealed the deflection')`

So the maker's claim holds: three base assertions changed, each only in its call arguments, plus one added. The eleven repeat-contract assertions from the hand's flip patch (7 in `test_api`, 4 in `test_deflection_channel`) count main 11 / tip 11, each present exactly once in both, and `git diff` touches none of their lines.

The surrounding call edits only make the tests pass the receipt's token:
- Non-hit fragments still post with no body and still expect 409.
- The foreign-tenant fixture is `member_sms`, so its 404 still discriminates tenant isolation from a token refusal.

No check is weakened, narrowed, skipped or bypassed.

**8. Prose.** No member-facing sentence changed: the `ReportPage` diff touches only the type, a prop and the fetch. The three API refusal texts are unchanged and appear verbatim above. The only personal data in added lines is `example.edu` addresses (one literal, plus the `f"member-{who}@example.edu"` template) and the string `'fictional-render-token'`. Docker containers for 4953 at the end: `0`.

## BLOCKING
**None.**

## Advisory
- **A1. Integration debt for the hand.**
  - The renumber touches the list in item 4.
  - Journey 1's stranger contract needs re-binding (the 44 refusals).
  - FD-1's bundle sha needs re-binding.
- **A2. Deploy boundary.**
  - A page still running the old bundle posts no body and gets 404, so its card stays at `engaged`.
  - Cards from before 0129 can never re-confirm. This is disclosed at app.py:526-529.
- **A3. React warning.** The new a11y test prints a React "not wrapped in act(...)" warning; there are 3 such warnings in the whole suite.
- **A4. Most reds are by shape, not behaviour.** Red-first failures are mostly `KeyError`. The behavioural bites are J2a, the S4 drive through journey 1, and the web test.

## Could not verify
- CI's Python 3.12: I ran the local `python3` and did not check its version.
- Production with `spine_app` as a LOGIN role, end to end: I measured only its privileges and the forced row-level security.
- Whether a second report can join an existing card. Not traced; on either reading, a seal is a true render to whoever holds that card's token.
- The integration renumber itself.

SAFE
