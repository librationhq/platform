*Saved verbatim by the orchestrating hand from worker 4954's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:20 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

DOOR 4954 (security vantage). Subject: `claude/j2-render-token-4944` at `8d3990a42f7e…`, two commits over `a2eed0dfb`. I ran two drive scripts against my own container, `spine-intake-test-pg-4954`, using the brief's env line, plus `test_tenancy_guard`. Before and after: `git status --porcelain | wc -l` printed `0` both times, HEAD stayed `8d3990a42…`, and `find -newer` found no file in the worktree that I had written. At the end, containers matching 4954 = `0`, and the scratch directory is deleted.

1. **Entropy and comparison.** The token comes from `secrets.token_urlsafe(32)` (app.py:707). Driven: `token chars 43 decoded bytes 32 bits 256 alphabet urlsafe True`, and six tokens were all distinct. Comparison happens at app.py:495-499: `hmac.compare_digest(sha256(token), bytes(digest))`, so it is constant-time, between two 32-byte digests. I drove 27 malformed shapes, each against a live card and an unknown id; every pair gave identical bytes and L stayed `('engaged', 0, 0)`:
   - no body, `null`, NUL, token+NUL, 256 A, query-string token, header token, padded token, hex digest → 404 `{"detail":"unknown report"}`;
   - `{}`, `""`, 257 A, 1e6 A, body number or array, token as number/array/object/null/true, lone surrogate, reversed surrogates (`string_unicode`), right token plus an extra field, text/plain, form-encoded → 422 with no input echoed;
   - non-UTF-8 bytes → 400 `There was an error parsing the body` (FastAPI's parser, the same for an unknown id).
   No shape produced a 500.

2. **Reach.**
   - I checked 16 reads: the queue, the evidence read and `GET /api/reports/{id}` for 7 cards, and openapi. Result: `any token: False any digest: False`.
   - Exports of L, S and R each carry `deflection_sealed=True` and `leak={'token': False, 'digest': False}`.
   - `pg_dump`: `any token: False`. Each issued digest appears `occurrences=1 in=['COPY spine.reports']`, in hex, base64 and base64url forms.
   - Logs at DEBUG: the server never logged a token. The only hit was the `httpx` client logger, after I put the token in the URL myself; the SPA never does that (ReportPage.tsx:211-215).
   - `git grep render_token`: the column is read only at app.py:472 and written only at :708. The notice pages never touch it.

3. **Enumeration.**
   - Bare id and random token, compared with unknown: live 404, sealed 404, pre-0129 404, all `sameAsUnknown=True` (headers included). No-deflection 409, SMS 409, released 409.
   - Timing, median ms over 300 interleaved runs: unknown 9.757, live wrong 9.801, sealed wrong 9.777, live bare 9.731.
   - Main's `QueueRow` carries `overlay`, `report_id` and `source_channel` (queue.py:130-137 at `a2eed0dfb`; this branch does not change queue.py). The queue showed all six cards with `overlay=none / handoff_confirmed / engaged`, `source_channel=member_sms / member_web`. So the 409s tell nothing the queue does not already show.

4. **Replay and theft.**
   - S's token again: `200 already_sealed True`, staged delta 0.
   - L's token on L2: 404, and L2 stayed `('engaged',0,0)`.
   - R's own token after a named human released the card: 409, staged delta 0.
   - After a restart (a new process): L's token gave `200 already_sealed False`, then True; facts were `('contact_attempted',1,1)`.
   - SPA: the token lives only in React state, is sent once as a JSON body behind a `sealed` ref, and is never written to storage, history or a URL (grep empty).

5. **Tenancy.**
   - CHECK constraint: `CHECK ((octet_length(render_token_digest) = 32))`; 31 and 33 bytes were both refused with `CheckViolation`.
   - Grants: `spine_app` has `INSERT,SELECT,UPDATE` and DELETE is refused (`InsufficientPrivilege`). No console role holds a grant on the column, and no view uses it.
   - RLS: `(True, True)`, with the `tenant_isolation` policy on `*`.
   - spine_app under T1 sees `0` of T2's digests and updates `0` of its rows.
   - A campus-2 id and token on a campus-1 process → 404 `sameAsUnknown True`, under both postgres and a `spine_app` LOGIN. The discriminator, campus-2 on its own process, gave 200.
   - `test_tenancy_guard`: `Ran 11 tests … OK`.

6. **Old cards.** I cleared one card's digest to stand in for a pre-0129 card. A bare id, a random token and its own original token all gave 404, identical to an unknown id, and wrote nothing. That tells a stranger nothing.

7. **Nothing stored beyond the digest.** Before and after the whole malformed, enumeration and timing battery, the counts and md5 hashes of `reports` / `cards` / `event_staging` were `(8,7a067e…)`, `(8,782486…)`, `(13,02f76e…)` both times: `equal: True`.

## BLOCKING

**None.**

## Advisory

- **A1. Write-once holds in code only, not in the database.** `spine_app` holds table-level UPDATE, so any later code path could rewrite `render_token_digest`.
  - Cure: a trigger that refuses a change to a non-NULL digest.
- **A2. The token works for the life of the report, not for one engagement.** If a future reengage performer moves the overlay back to `engaged`, the old token would advance the card again.
  - Cure: when reengage lands, bind the token to the engagement.
- **A3. The capability proves who holds the token, not that a person saw the guidance.** A submitter can seal their own card's deflection with a script. The docstring says this plainly (app.py:459-461).
- **A4. Safety behaviour, outside my vantage; for 4953.** A web card stuck at `engaged` (a pre-0129 card, or a page that never posted) can never reach `contact_attempted`. `confirm_handoff` needs `contact_attempted` (release.py:53-55), and the handoff sweep's passes 1 and 1b find neither kind of card. The tab-closed case already existed on main; J2 removes the "anyone with the id" path that used to advance such a card.
- **A5.** The migration's own comment says two other unlanded units also claim 0129. Watch for a version collision at integration.

## Could not verify

- How a real browser handles bfcache, Back and reload: judged from source only.
- uvicorn access logs: TestClient bypasses uvicorn.
- Timing over a real network: my measurements were in-process only.
- I drove no notice page; I covered them by grep only.
- I did not run `test_api` or any gate or CI.
- The queue view filters out terminal cards (0038:145); I did not drive a terminal card.

SAFE
