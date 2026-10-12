*Saved verbatim by the orchestrating hand from worker 4943's third SubagentHandback message, round 3 (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:02 IST, 2026-10-11. Disclosure: the text below is the maker's own; nothing added or removed. The hand verified before saving: `8b2f31ff1` over `76f099ea3`, tree clean, numstat as stated, `SMS_REPLY_CONTRACT` present, not pushed.*

MAKER 4943, round 3: all four cures done and committed locally as `8b2f31ff1` on `claude/j1-intake-doors-4943`, on top of `76f099ea3`. Not pushed. Every module you named passes, and every new check went red under its sabotage.

**Files** (numstat over `76f099ea3`, line count, sha256 first 16 hex):
- `packages/spine/api/app.py`: +20/−2, 1800 lines, `03317ebc998ab619`
- `packages/spine/tests/test_api.py`: +62/−3, 937 lines, `b81817999699facb`

**The contract sentence (A6).** It is in `sms_inbound`'s docstring, after "Nothing here SENDS", and in the SMS 503 OpenAPI description as "Nothing was saved. " + `SMS_REPLY_CONTRACT`:

"The outbound seam sends the reply of every answer that carries one, 2xx or 503: a 503 whose reply does not reach the wire drops the standing 911 line, so the wire gate's acceptance must check that the adapter sends it."

The OpenAPI test pins it in the 503 description and, after whitespace normalisation, in the route's docstring description. I did not edit `WIRE_GATE_CHECKLIST.md`; the checklist item is yours to record.

**Red against `76f099ea3`** (`FAILED (failures=2)`):
- OpenAPI test, line 550: `AssertionError: "The outbound seam sends the reply … sends it." not found in 'Nothing was saved.'`
- After-save SMS leg (A3), line 684: `AssertionError: 503 != 500 : {"reply":"If this is an emergency, … nothing was saved. …"}`
- The log-number checks (A1) and the error-class test (A2) pass on the old code by design; their reds come from sabotage below.

Green: `Ran 5 tests in 19.904s` / `OK`.

**Sabotages** (each applied, run, then app.py restored):
- S9a, log the number on the report outage: line 629, `'15550149' unexpectedly found in 'DEBUG:…`
- S9b, log the number on the consent outage: line 812, `'15550141' unexpectedly found in '…WARNING:packages.spine.api.app:from +15550141…`
- S10a, web catch widened to `Exception`: line 705, `503 != 500 : {"detail":"The report could not be recorded right now; …"}`
- S10b, SMS catch widened to `Exception`: line 706, `503 != 500 : {"reply":"If this is an emergency, …"}`
- The SMS after-save guard has no separate sabotage: its red is the A3 red above.

**What changed:**
- **A3 guard:** the SMS route gains `out = None` and `if out is not None: raise`, the web route's two lines.
- **A3 witness:** the SMS leg patches `_conn` so the connection's own exit raises `OperationalError` after the real commit. It expects a 500, no "nothing was saved", and the row landed.
- **A2 test:** `test_a_ROW_shaped_error_inside_the_submit_stays_a_500_on_both_doors` mocks `submit_report` to raise `psycopg.IntegrityError`.
- **A1 checks:** the report-outage test refuses `15550149` in its captured log. The consent test now captures its log and refuses `15550141` and `15550148`.

**Whole modules:**
- `test_api`: `Ran 29 tests in 40.975s` OK
- `test_sms_help`: `Ran 4 tests in 18.103s` OK
- `test_sms_inbound`: `Ran 13 tests in 17.664s` OK
- `test_deflection_channel`: `Ran 12 tests in 19.051s` OK
- `test_overlay_release`: `Ran 11 tests in 36.839s` OK
- `test_suite_integrity`: `Ran 6 tests in 38.959s` OK
- Architecture map: `byte-equal to regeneration`. No drift, because the new name is a constant.

**AST inventory on `test_api.py`:**
- Over `76f099ea3`: 112 before, 122 now; 0 changed or removed; 10 added, in the outage, consent, after-save, row-error and OpenAPI tests.
- `test_sms_help.py` is untouched this round. The only base-assertion change on the branch is still the HELP one recorded in round 2.

**Housekeeping:** working tree clean (`git status --porcelain --ignored` is 0 lines); container count for 4943 is 0. Local Python is 3.14.3; CI runs 3.12; nothing ran on 3.12.

**Revert:** `git revert 8b2f31ff1`, or `git reset --hard 76f099ea3` on the branch since nothing is pushed.

8b2f31ff19c13da8d2f8c5f29d2ddd775fc7c76f
