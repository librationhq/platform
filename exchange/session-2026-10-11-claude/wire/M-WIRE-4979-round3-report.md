*Saved verbatim by the orchestrating hand from worker 4979's round-3 SubagentHandback message (M-WIRE round 3 on doors 5053, 5054 and 5055; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 00:44 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 4979, round 3: all eleven items are committed and every module passed, but two things need your call: **the replay table is numbered 0129, not the next number after the siblings**, and **`app.py` now conflicts with J1 in three places**.

**State on resume (00:40 IST):**
- HEAD was `77a4255d1`, the tree was clean, and none of my containers was up.
- Items 1–8 were already committed: `344339864` through `77a4255d1`.
- My full module run at `77a4255d1` had finished at 21:30, before the limit: all 19 OK.
- Items 9, 10 and 11 (the round-3 note) existed only as a draft in my scratch directory. Nothing was lost.
- I finished the note and committed it as `c942de956`. Tip `c942de956`, the tree is clean, containers 0. No push, no fetch, no provider call.

**Commits, oldest first:**
- `344339864` (+40) item 1 witness: a second process must refuse the sid
- `f9b458706` (+218/−40) item 1 cure: migration 0129 and the durable claim
- `409156ce1` (+24/−13) item 2: reads counted
- `21fa5b648` (+15) item 3: unset URL with no signature
- `967cc1d0a` (+16/−11) item 4: 301, 302 and 303
- `acc0c7504` (+65/−40) item 5: three-state health
- `3ef541e7b` (+68) item 6: two copies in flight, and a changed query
- `9244b0838` (+5) item 7: the unsigned query named in code
- `77a4255d1` (+16/−12) item 8: stale texts
- `c942de956` (+25) items 9–11: register entry 33b

Round 3 overall (`611412197..HEAD`) is 16 files, +509/−116; the largest are `test_twilio_wire` (+192/−26), `app.py` (+61/−4), the new migration (+65) and `sms.py` (+48/−35).

**Item 1, the durable replay memory.**
- `0129_an_inbound_message_is_taken_once.sql` adds `spine.sms_inbound_seen` (tenant, MessageSid, first seen). It has a tenant foreign key, RLS enabled and forced with `tenant_isolation`, INSERT-only via 0007's shared `forbid_release_mutation` (no definer), one `ENABLE ALWAYS` statement, and no grant.
- `app._claim_inbound` inserts the sid in a transaction held open while the route runs, and commits only on a 2xx. A second copy waits on the uncommitted row. The in-memory set is gone.
- **Why 0129 and not the next after the siblings:** `test_migrations`' gapless-numbering law (L3) refuses any gap on this branch, so 0131 would turn it red. The header names the collisions: many siblings claim 0129, and the mind's branch also claims 0130. You assign the landed number at integration.
- Red: the second process gave `Lists differ: ['200'] != ['409']`.
- Four pins moved, each red at its old value first:
  - migration anchors: `107 != 106` (ALWAYS triggers) and 64 → 65 (RLS)
  - access matrix: `86 != 85`
  - internal RI triggers: `460 != 456`
  - insert-only set: `Lists differ: ['spine.sms_inbound_seen'] != []`
- If the database cannot take the claim, the route runs unclaimed. The window where the database comes back mid-request is marked `ponytail:`.

**Item 2:** receive() is counted. Every path spelling must be refused with 0 reads; a declared 64 MiB with 0; a streamed one with exactly 2.
- Raw-path check made inert: `FAILED (failures=7)`, "1 != 0 : a spelling was read".
- Declared length ignored: `1 != 0`.

**Item 3:** token placed, URL unset, no signature gives 403 and the route never runs. Door 5055's S4 sabotage: `200 != 403`.

**Item 4:** with only 302 refused (5055's S5b), 301 and 303 each give `'twilio refused: HTTP 404, error 20404' != 'twilio refused: HTTP <code>, error None'`.

**Item 5:** I took the new-value option. `sms_wire` now reads:
- `unconfigured`: the token unset, so the webhook is open;
- `guarded`: the token placed and any of the sid, from-number or webhook URL missing;
- `twilio`: all four names placed.

The witness drives eight legs. **The pinned key set does not move;** the field's allowed values gain `guarded`.
- Red against the two-value line: `FAILED (failures=5)`.
- Door 5055's S6b and S6c sabotages now go red as well.

**Item 6:**
- Claim taken only after the route answers (5055's S7): "2 != 1 : both copies reached the route".
- Query string folded into the key (5055's S3b): `(200, 200) != (200, 409)`.

**Item 7:** the comment is at the signature check and repeated in 33b.

**Item 8:**
- `test_send_worker`'s docstring, `dispatch.py` and `app.py`'s "the outbound seam carries it at the wire gate" are corrected.
- `worker.py:1782`'s seam reason becomes "adapter (the SMS seam — none given to this worker)". Its pin in `test_governed_handoff` (C-W28) moved with it, red at the old value first.
- Journey 4's boot line is untouched; 33b names it.

**Items 9–11, entry 33b** (it points back to 33 and 33a, which are unedited). It carries:
- the three SAFE verdicts quoted with paths and line numbers;
- every moved assertion before and after;
- every red run;
- the worker fork cited to `exchange/session-2026-10-11-claude/STATE-2026-10-11.md` §"20:36 IST" (line 622);
- the J1 resolution in full;
- the doors still owed.

**Things to know:**
- **Health assertion count drops 91 → 88.** In `test_health_seam`, four calls became one call inside an eight-leg loop. Checks at run time go from four to eight; the counting definition cannot see the loop, and 33b says so.
- **J1 merge:** against `c4f105b96`, `app.py` now has 3 conflict blocks: the route decorator, the "Nothing here SENDS" sentence, and the stale-adapter passage. The map and the register also conflict. Resolve by keeping J1's 400 and 503 responses beside `dependencies=[Depends(_twilio_signed)]`, and keeping both sides' docstring sentences plus J1's "THE DATABASE DOWN IS A 503" paragraph. Regenerate the map rather than hand-merging. Register order: 32, 33, 33a, 33b.
- **Not run:** the live apply harness (`db/apply_harness.py`). It drives the shared `spine-scratch-pg` container, not mine. The migration applied cleanly in every test's database setup.

**Runs at `77a4255d1`, each module once, `SPINE_TEST_WORKER=4979`, all OK:**
- twilio_wire 31, health_seam 32, sms_inbound 13, api 23
- send_worker 20, cascade_wire 11, delivery_receipt_matrix 16
- fictional_register 13, pii 18, suite_integrity 6
- sms_help 4, tenancy_guard 11, journey_3 1, journey_4 1
- migrations 10, schema_immutability 5
- Outside your list, because each carries a pin I moved: access_matrix 6, tenant_coherence 6, governed_handoff 91.

At `c942de956`: `archmap --check` is byte-equal, and the person-data scan over all 1919 added lines since `a2eed0dfb` finds 0 hits.

**Revert, newest first:**
- Round 3 alone: `git -C <repo> revert --no-edit c942de956 77a4255d1 9244b0838 3ef541e7b acc0c7504 967cc1d0a 21fa5b648 409156ce1 f9b458706 344339864`
- The whole unit continues: `611412197 18ecb89e9 8a9e82d95 f2d5021b5 2963f36c8 89066cf16 6c26b87c4 0d1f76585 e119a8e93 8865b5466 f96ea15d1 97013d074 7f1259982`

c942de95630c3e43f8322e88a2999527f179c87a
