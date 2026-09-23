# Import dependency correction for the six journeys

T0/off-cliff preparation, 2026-09-19. Run01 is preserved: it applied 133 SQL
files but stopped before tests because the selected canonical anchor lacked
`checkpoint_tenant`. Its independently audited failure and cleanup are in
`OUTCOME-REVIEW.md`.

`SELECTION-v2.json` binds preparation `9f39f4e699ed3e5a5b8950715d1cf49b578f2e0e791197281752b08eedd3a610`,
whose sole product-source substitution is the existing actual card-proof-recovery
anchor `481637092e4cfed7d25403f6c82fd875b86f0ba8856b1cb1f8b1de53f8c45738`.
Root fully read that module. Its initialization defines functions/constants;
checkpoint calls remain excluded. The six tests, fixture, SQL, runtime, port and
other 57 module selections are unchanged. `../journey-tests/DEPENDENCY-CORRECTION.md`
records the symbol audit and four unresolved imports in the unselected `_dispatch`
function; no full-worker compatibility claim follows.

`run_db-v2.py` changes only three module constants from the reviewed predecessor:
new exclusive `run02` output, new selection filename and its digest. Every function
and inherited resource/import/cleanup rule is unchanged. No execution is claimed.

- Launcher: `30ea1fd503738f9c700e48c683e6a1480498959a42c7c9f8d61e11c9c38baf7a`
- Selection: `05465cf2eb8641397013cad95c48f504ec72ede9fa0c54e8e7135e2044f5314f`

After independent successor readiness, use the same isolated interpreter/flags
and preflight-result pin as the original report, selecting this launcher and its
new runner digest. One fresh owned container at 127.0.0.1:9848 must bind atomically.
Any failure stays recorded under run02. No source assertion, clock, test expectation,
gate or product authority was relaxed to repair the import selection.
