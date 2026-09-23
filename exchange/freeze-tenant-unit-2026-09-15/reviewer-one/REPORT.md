# Independent Freeze tenant-unit review ONE — 2026-09-15

**APPROVED for this bounded four-target delta.** No material defect found. T0/off-cliff exchange evidence only: no whole-parent, door, enactment, activation or landing approval.

I authored none of the current runtime/test changes. Earlier freeze-core reviews/probes are ancestry, not authorship of this delta. I read no current peer verdict. My three new probe methods were independently designed after reading the actual sources; the remaining five executed methods are explicitly maintained tests.

## Exact subject

| Artifact | SHA-256 |
| --- | --- |
| README | `79cbe78d0910f2581cf667938320396e264243095b042b277d0c006a361a91e1` |
| Source manifest, selected62 | `44ee832286bb24b0c4c7243f926ecc4ca571da04d48001ebe85d59a50334361b` |
| Four-target candidate.patch | `054021899cd511ad6374923a5c3229485d0ec85988137847d48e40dc42521167` |
| Evidence manifest | `296f7c797db4298674ad5f2d2694f9971a6e0efebc61a8e834617dacaaa657a8` |
| console_api.py | `011e3a3cc22c3e97e11c4da39f0d424395aeecb5ab2f4c2231ec51bad5908ba1` |
| test_console_freeze.py | `c82b9766705e6d7851dc8b7fb133cfe230e18e557a44733c411f104bc2acb551` |
| test_freeze_review.py | `a8a52446ff64fc7e3bafd255da200f890d8b40942d6416f07835d0e2e79a37a2` |
| test_freeze_transactions.py | `4b56ec6fd06fb18d901c891b0cd583cd5f562e7615b5cb2305b984e6e04653e1` |

The four targets independently reconstruct exactly with zero fuzz/offset. All62 source hashes verify;59 Python files compile. The other58 sources match common61 manifest `b72e9e4e9f1c799b73aeb2c76fd93095fae0c3f7329efb028563895b0207df11`. Reversing only the advertised owner/reauthentication/handler placement edits restores the exact original `_move_switch` AST; everything outside that function is identical. Its production string literals are unchanged. Finite input paths/hashes are retained in `source-check.json` and `pg01/inputs.json`.

## Runtime judgment

At selected `console_api.py:2026–2055`, one owned READ COMMITTED unit now encloses the existing review savepoint, performer savepoint, exact episode verification, posture read and COMMIT. Reauthentication uses the held connection. The unchanged helper (`console/freeze_review.py:32–75`) takes shared global/exclusive campus advisory scopes, global/campus rows and directory locks before its current-cookie check. Only afterward can an already-frozen refusal expose the standing operator/reason. The campus scope also protects absent-row insertion; no ambient transaction is adopted or new actor privilege granted.

**8/8 PostgreSQL methods passed**, zero failures/errors;48.881s including cleanup. Three independent methods cover12 subcases:

- Both acts and both phases wait behind a real concurrent writer that makes the requested state already true. Expired-cookie cases return401 without its recorded reason; valid controls return the existing409. The independent writer contributes exactly one episode; the refused request neither adds another nor overwrites its operator/reason. Expiration uses the existing bounded verification clock after `pg_blocking_pids` establishes an actual wait.
- Campus and global ABA occur while final waits. Public reviews remain equal, commitments change, the old confirmation returns409 with no request episode, and a fresh review succeeds.
- Corrupt the transaction-local owner marker only after the real episode verifier succeeds, for both acts. Owner exit returns409, rolls back the complete switch row and episode, and the unchanged review subsequently records exactly one episode. The failed episode UUID is absent.

Five maintained methods verify exact raw-reason/actor/receipt behavior on one app backend, disabled/renamed/valid directory waits, actual deferred failures, concurrent duplicate finals, and the changed same-transaction prior-episode witness. Deferred fixture triggers produce `P0001`→409 and `23514`→500 for both acts after the route body completes. Every failure preserves the full prior switch row and episode history; removal of the trigger permits recovery. These are induced real PostgreSQL exceptions, not production schema changes. The same-transaction witness uses a directly called route with real operator/cookie and real owner; it is not presented as an HTTP test. Duplicate HTTP finals produce200/409 and exactly one actual episode per act.

All pooled methods observe one effective `spine_app` backend, NOSUPERUSER/NOBYPASSRLS, idle/empty tenant and ownership settings on return. The independent methods additionally require freeze actor/reason settings and statement_timeout to remain `('', '', '0')` before/after. No partial episode or premature success was observed.

## Structural, copy and scope limits

Ordinary module discovery finds exactly33 unique defined methods (15+15+3). Both unchanged collection/lifecycle checker methods pass with inventory restricted to those three test files. Extracted fixture seeding is AST-identical to the former post-start body; owning setups call the real start routine, and all base FreezeRoute test methods remain identical. The rewritten prior-episode method preserves the equal-transaction-time challenge without making the owner accept an ambient unit. This review executed eight selected methods, not a second33-method suite; the maker's instrumented ownership baseline and33-method run remain separately bound evidence.

No new product copy was authored by this delta. Reached tenant-owner diagnostics describe technical preconditions and are routine factual D10 wording, not initial enactment or permission to change consequential Freeze/Lift wording. Existing RaiseException handling still strips CONTEXT rather than claiming universal exception sanitization; other SQL classes and receipt RuntimeError remain errors. Neither current-cookie proof nor a tenant unit establishes complete role/zone/officer authority.

Actual runtime: Python3.12.14, historical127 fictional migrations, cached PG image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`, worker4318/loopback9819, no pull,1GiB/2CPU/256PIDs. Preflight checked absence/port/image. Three class-owned fixtures were created sequentially and removed with volumes after exact label verification (`freeze-tenant-review-one-20260915-4318`); final worker absence passed. All286 bound runtime inputs remained unchanged.

The named legacy ConsoleShell hash was verified and the optional WEB adapter can return only that file; the timed UI test was not selected. No untimed R6 UI/checker, server transaction-pooler, current-numbered migration/P0, broader API/worker, full access authority, provider, strict wire/event or platform qualification follows. No product/canon/Git/protected/parked/activation action occurred.

Evidence: `probes.py` SHA `d51679c97aabddf89c7d458cfba3394c4daf477bdf8f204acd28cbef14abb86f`; `source-check.json` SHA `c677232ab4deca59c4fb05c42065f6d2b83a1864ae509119a10a2f3cc1b6138d`; `pg01/results.json` SHA `68cf98f7e27a4e4599edb08ac3d148e98b3350f4fd4573171775d9ffee821a11`; `pg01/tests.txt` SHA `aa6b0887e806ca0f4470b461d347c881094081f36b58b541537bb03276e9d9ff`. `report-manifest.json` binds all owned evidence. Review work stops for root's adjudication and the other independent review.
