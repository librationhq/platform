*Saved verbatim by Codex at 2026-10-16 13:07:39 IST; worker5173 private preparation round2.*

PREPARED — round 2, private and entirely UNRUN.

Brief SHA256: `bd0a231981c088dc4f9284ceb02c4cde968fe87f2282b87067c4b166b629331d`

Aliases: `WORK` is the registered private directory; `NEW=WORK/round2`.

The reviewer’s **DEFECT FOUND** verdict stands. V1 applied sensitive-marker suppression only to `result`; identifier-shaped session markers and UUIDs could escape through `subtype`, `stop_reason` or `error_code`. The corrected candidate applies one common compiled marker boundary to the reason and all selected status strings. Sensitive statuses are omitted.

Only `NEW` received writes. All nine original inventoried artifacts and the original manifest still match their frozen identities.

Prepared under `NEW`:

- Corrected candidate and exact BASE snapshots.
- Full baseline patch: `candidate.diff`.
- Focused correction patch: `correction-v1.diff`.
- `original-baseline-red`: exact baseline production plus updated tests.
- `vulnerable-v1-red`: exact V1 production plus updated tests.
- Updated inventory and register proposal, including disclosure limits, preserved review verdict, coupled history-preserving reversal, and owed reviews/base/heading/ceremony.

Static measurements:

- Production AST outside the existing nonzero diagnostic branch remains identical to BASE.
- All **58 BASE methods** and **11 V1 additions** remain unchanged by AST.
- Two added behavioral methods cover both sensitive marker shapes across all three status fields: **six subcases**, inspecting report, transcript, stdout and stderr.
- Both marker shapes pass V1’s identifier check and match the corrected shared suppression expression.
- Both red controls have the intended exact production snapshot and updated tests.

Labelled SHA256 identities:

- Corrected production: `0120e417cc3dd177fc9c18d2a3740d122700f1ae97b3bfe8185dac1545d0e542`
- Corrected tests: `bbd4990963df08e541ccec9e3b39329031b1db604088abd9cf74265c500e455b`
- Full baseline patch: `c515f31377ff0272bbc8382f620eca1d796d1834ca475722832bab2e371ec19b`
- Correction patch: `bab4620c60dc87f4689abebd1d06c87df12d9b9df7395bb57ec7650b1b0f7892`
- Register proposal: `67a0b0172bd5f9467d2e8075dc729d65edb3f5e0cf891997f716f8a2daf9f0b3`
- New manifest: `d0b577cc11dd4a9743b6a465cdfcd916941bf5c77eda130bad40ea8916d4dc46`

After a separately granted runtime interval with fresh host requirements:

```sh
NEW="$WORK/round2"
PYTHONDONTWRITEBYTECODE=1 python3 "$NEW/original-baseline-red/packages/spine/tests/test_door_verdict.py" NonzeroHarnessDiagnosticsAreBoundedData.test_ordered_json_keeps_the_reason_after_long_usage_and_stays_exit_two -v
PYTHONDONTWRITEBYTECODE=1 python3 "$NEW/vulnerable-v1-red/packages/spine/tests/test_door_verdict.py" NonzeroHarnessDiagnosticsAreBoundedData.test_status_session_markers_after_usage_never_reach_public_outputs NonzeroHarnessDiagnosticsAreBoundedData.test_status_uuids_after_usage_never_reach_public_outputs -v
PYTHONDONTWRITEBYTECODE=1 python3 "$NEW/candidate/packages/spine/tests/test_door_verdict.py" NonzeroHarnessDiagnosticsAreBoundedData -v
PYTHONDONTWRITEBYTECODE=1 python3 "$NEW/candidate/packages/spine/tests/test_door_verdict.py" -v
```

All runtime remains absolutely held. No imports, tests, fake executable, door CLI, provider/network/settings/gate/window operation, commit or publication occurred. Red/green evidence and fresh independent ordinary/privacy and bypass reviews remain OWED. Suppression remains heuristic for arbitrary unlabelled sensitive prose; no broader publication allowance is assumed.

PREPARED
