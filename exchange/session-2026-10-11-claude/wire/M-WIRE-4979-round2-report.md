*Saved verbatim by the orchestrating hand from worker 4979's SubagentHandback message (M-WIRE round 2, the cures on doors 5008, 5009 and 5010; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 19:10 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 4979, round 2, resumed after the session limit. All eight items are built and the four fixes are each red first, but **the branch's `app.py` now conflicts with J1** in two places (details below).

**On resume (18:49 IST):**
- HEAD was `89066cf16`.
- Two paths were dirty: `notify/sms.py` and `tests/test_twilio_wire.py`. They held the configured-URL and repeated-name edits for item 4, which I had finished but not committed.
- I removed my leftover container `spine-intake-test-pg-4979` first.
- Before the stop I had committed items 1, 2 and 3: `e119a8e93`, `0d1f76585`, `6c26b87c4` and `89066cf16`.

**Commits since `8865b5466`:**
- `e119a8e93` B1 witnesses, red (+93/−7)
- `0d1f76585` B1 cure (+87/−13)
- `6c26b87c4` B2 body cap (+43/−4)
- `89066cf16` replay refusal (+68/−3)
- `2963f36c8` configured URL and repeated names (+79/−39)
- `f2d5021b5` sender refuses redirects (+38/−4)
- `8a9e82d95` health on three names (+48/−29)
- `18ecb89e9` stale texts (+12/−6)
- `611412197` register entry 33a (+32)

Per-file numstat, `8865b5466..HEAD`:
- ARCHITECTURE_MAP.md 3/2
- exchange/CHECKER_CHANGES.md 32/0
- api/app.py 20/5
- api/console_api.py 11/9
- notify/sms.py 158/39
- tests/test_health_seam.py 13/8
- tests/test_twilio_wire.py 244/28
- worker.py 9/4

The whole unit since `a2eed0dfb`: 9 files, +1521/−51.

**Item 1: B1, the guard bound to the route and the path byte-exact.**
- The route: `sms_inbound` gains `dependencies=[Depends(_twilio_signed)]`. Once the token is placed, this refuses 403 any request whose scope lacks `SIGNED_MARK`. The guard writes that mark only after the signature matches.
- The outer guard: any spelling that names the route (percent-decoded, case-folded, whitespace dropped, slashes collapsed, dot segments resolved) is refused 403 before the body is read, unless `raw_path == b"/webhooks/sms/inbound"`.
- Red at `e119a8e93`: `Ran 21 tests` / `FAILED (failures=7)`.
  - `%0A` and `%0a`: `200 != 403`.
  - Trailing slash: `307 != 403`.
  - Doubled slashes, a `..` segment, upper case: `404 != 403`.
  - Door 5008's drive (unsigned JSON STOP to the `%0A` path) changed consent: `([(True, 'member_sms_stop')], 1) != ([(False, 'sis.contacts')], 0)`.
- Inner witness: with the outer guard made inert and `app.py` as at `e119a8e93`, the route answered `200 != 403`. Green at `0d1f76585`.

**Item 2: B2, the body cap.** `INBOUND_MAX_BYTES` is 64 KiB, three times the largest Twilio SMS post. A declared `Content-Length` above it gets 413 before anything is read; an undeclared body is streamed into a bytearray and cut at the cap.
- Red (`sms.py` as at `0d1f76585`): `403 != 413` both ways, and the run took 11.679s.
- Green: 64 MiB is refused in under 1s.

**Item 3: replay.** Nothing in the tree keys an inbound message. Reports have no idempotence column and the consent rows have none either.
- The guard remembers the `MessageSid`s the route took. It claims a sid before the route runs and releases it if the route did not take the message (J1's 503). A repeat gets 409; a signed request with no sid gets 400.
- **This is not durable, unlike what you asked for:** the memory is per process and lost on restart, marked `ponytail:`. A durable table needs a migration number, and 0129 is claimed by STORE.
- Red (`6c26b87c4`): `200 != 409`. A sabotage that never releases a claimed sid gives `[200, 409] != [200, 200]`.

**Item 4: the configured URL.** The guard signs over `TWILIO_WEBHOOK_URL`, the new fourth env name, never the request's own Host. With it unset, every request is refused. Repeated field names are refused, and the cap from item 2 applies before the body is read.
- Red: the previous guard, given only the new name, gives `Ran 26 tests` / `FAILED (failures=9)` (`200 != 403` for a request signed over its own URL, and for the repeated-name and unset-URL cases).

**Item 5: the sender.** The opener's redirect handler raises on a 3xx.
- Red: `'twilio refused: HTTP 404, error 20404' != 'twilio refused: HTTP 302, error None'`.
- A probe of the previous sender confirmed door 5009's A3: the redirect target received a GET carrying the Basic credential.

**Item 6: health.** `sms_wire: twilio` now requires all three of SID, token and from-number.
- Red: `'twilio' != 'unconfigured'`.
- The inbound guard keeps its own predicate, `inbound_guarded()`, which turns on from the token alone. The comment beside the env names carries the sheet's wording: while the token is unset the webhook is open.
- I did not touch `sheets/`, which is walled. The sheet line needs placing by the hand.
- Leftover gap: with the three set and the URL unset, health reads `twilio` while every inbound request is refused.

**Item 7: stale texts.**
- `app.py`'s "no provider adapter yet" and `worker.py`'s comment are corrected.
- **The boot line is not changed:** I kept journey 4's pinned boot line byte for byte (it is still true of the worker) and added a second line naming the adapter as present and not constructed. No bound file moves.
- This is wording only, with no witness of its own beyond journey 4's run.

**Item 8: entry 33.** I did not edit entry 33, because the register forbids editing an entry. I appended entry 33a instead (heading: "## 33a · 2026-10-11 — correction to entry 33, and the wire unit's round 2 after three doors …"). It carries:
- the three verdicts quoted with their paths and line numbers;
- the reworded count;
- every changed and added `test_health_seam` assertion, verbatim: 87 → 91, one removed, five added;
- 5010's A1, A3 and A7, with the worker staying unwired;
- the `FORWARDED_ALLOW_IPS` correction.

**Runs at `18ecb89e9`, each module once, `SPINE_TEST_WORKER=4979`, all OK:**
- twilio_wire 27, health_seam 32, sms_inbound 13, api 23
- send_worker 20, cascade_wire 11, delivery_receipt_matrix 16
- fictional_register 13, pii 18, suite_integrity 6
- Outside your list: sms_help 4, tenancy_guard 11, journey_3 1, journey_4 1. Each reads what I touched.

At `611412197`: `archmap --check` is byte-equal. The person-data scan over all 1521 added lines finds 0 hits. The tree is clean and containers are 0.

**Things to know:**
- **J1 conflict:** `git merge-tree` against `89e6a236d` now conflicts in `app.py` (the route decorator and the `sms_inbound` docstring), in addition to the map and the register. Resolve by keeping J1's 400 and 503 responses beside my `dependencies=` line.
- **Commit trailers changed form:** the harness gave a new attribution, so commits since `2963f36c8` carry `Claude-Session: https://claude.ai/code/session_0156dvruAeechNVNWiviCYqm` (THE_HANDOFF §4.9's shape) instead of `libration-phase-1-784211`.
- No push, no fetch, no provider call.

**Revert:**
- Round 2 alone: `git -C <repo> revert --no-edit 611412197 18ecb89e9 8a9e82d95 f2d5021b5 2963f36c8 89066cf16 6c26b87c4 0d1f76585 e119a8e93`
- The whole unit: the same list, then `8865b5466 f96ea15d1 97013d074 7f1259982`.

6114121975a707ad427abc1d8a48016ebee51c70
