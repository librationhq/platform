# Source-only observations, no behavioral RED

The first finalization invocation exited1 at finalize_static.py line117 with `AssertionError: SELECT INTO scan`. Its exact matching fragment was:

    SELECT value FROM jsonb_array_elements(capture->'proofs') LOOP
      INSERT INTO

This is a real incompatibility with the unchanged incumbent `_SELECT_INTO = re.compile(r"\bSELECT\b[^;]*\bINTO\s+[a-z_\"]", re.IGNORECASE)` even though the intended SQL operation is a loop followed by INSERT, not table creation. No gate or SQL runtime ran. `04-proof-capture.scanner-refused.sql.txt` reconstructs the exact prior fragment file by reversing only the retained two-line correction; it is labeled history and is not an assembly input. `scanner-correction.patch` records the correction: assign the finite JSON proof array first, then FOREACH its values. No scanner exemption or weakening.

The next finalization invocation exited0. Four product Python candidates and the separately proposed two-method witness append passed AST and compile-without-execution. Old top-level functions/classes in console, statespec and fold were AST-equal; the producer is a new file, so it has no incumbent functions to conserve. The current125,683-byte/58-method test module remains an exact prefix when the optional proposed append is considered in memory. No compiled code, project import, unittest, SQL parser, PostgreSQL, Docker, SQLite, network or resource command was run.

The source census independently reproduces the old126-file67 ALWAYS/56 ENABLE RLS anchors, then measures103/63 with the assembled draft. Full raw/literal/distinct counts are in STATIC-CENSUS.json. These are text counts only. Live catalogue and governed-FK/internal-RI counts remain unmeasured. No census assertion/docstring or tenant-coherence file is changed by this package.

Two immutable Git path lookups used incorrect guessed filenames and failed before corrected targeted reads: `0047_tenant_integrity_always.sql` and `0002_spine.sql`. Exact names were resolved by immutable tree listing/search. The relevant actual0047 and0067 sources were then read. Those lookup errors are neither behavioral failures nor missing-source evidence.

This account transcribes the tool results; it does not pretend the terminal streams were separately redirected as raw logs. The final reproducible stdlib-only assembly/check procedure is finalize_static.py. Re-running it changes scratch artifacts only and is not a suite or runtime check.
