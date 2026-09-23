# Source-fence dependency failure review

T0/off-cliff; finite evidence read only, no execution or environment repair.

The preserved first run failed before unittest discovery. `dbtest01/child-terminal.txt` records `ModuleNotFoundError: No module named 'psycopg'` while importing the suite at line 17. No `child-results.json` or `tests.txt` exists. This is neither 18 failed candidate tests nor candidate correctness evidence; no test body ran.

| Evidence | SHA-256 |
| --- | --- |
| `dbtest01/results.json` | `6c8278004f8487f9e0f46f57ac37a883d343de87bacd3e3b0a413bb52d9456bb` |
| `dbtest01/child-terminal.txt` | `c8847049c000df7f1043fcb045f1789a4350e56d92e0b40d1a15d4a0b425403d` |

The parent binds the previously reviewed runner/manifest, records all 129 exact ordered SQL inputs applied, unsuccessful child exit 1, 15.209781000041403 seconds, complete empty drift, child reaped, owned worker absent and scratch removed. I independently compared the applied list with the frozen manifest. Cleanup here is the instrument record; I did not inspect Docker or repeat execution. Root reports terminal session44950 consumed exit1.

The prior readiness review remains historical. Its source/lifecycle checks did not establish that the cached interpreter still resolved installed dependencies. Root reports that the virtual environment configuration disappeared while the interpreter hash and cached package directory survived; I have not independently executed a prefix/import probe. Pinning the executable alone is insufficient to bind its effective import environment.

Before a successor run, review the exact dependency closure and a bounded preflight performed before container creation. The cure should disable site/.pth startup, select the existing finite cache explicitly, bind actual package/native-library bytes and imported origins, and refuse unrelated package fallback. Package versions or RECORD text alone do not prove those bytes. `dont_write_bytecode` prevents writes, not cached-bytecode reads; any selected loader must address or accurately disclose that distinction. Preserve this failure and original runner/manifest; no install, cache repair or candidate/test/schema change is justified by this import failure.

Successor execution readiness remains pending its exact proposed source and bindings.

## Subsequent cache diagnosis — no successor prepared

Root's subsequent finite cache inspection supersedes the earlier proposed path-only cure: the psycopg directory contains empty nested directories, its dist-info lacks Python sources/METADATA/RECORD, and surviving binary objects/libraries are insufficient. Root also reports no repository `.venv` and no psycopg in the bundled Codex Python; named temporary-cache discovery found only the damaged cache. This is root-provided inspection evidence, not an independent package inventory by this reviewer.

**Disposition: the runtime prerequisite is unavailable.** No runner02 was made, no retry occurred, and no installation/download or cache reconstruction is authorized by this review. The preserved SQL application and cleanup evidence remains valid; candidate runtime qualification remains absent. This does not mark the broader buildout blocked or prevent independent source/configuration preparation.

A future explicitly owned runtime must provide an intact interpreter and complete compatible psycopg dependency closure. Before creating a database, a bounded, recorded no-DB preflight must verify executable/version, selected package and native-library bytes, actual import origins and binary implementation; exclude ambient site/.pth/user-package fallback and unbound cached bytecode; and produce durable failure evidence with owned child cleanup. The final SQL/test/source bindings must then be rechecked and the exact runtime instrument independently reviewed. None of these requirements constitutes a claim that restoration or preflight has happened.

The pre-correction audit is preserved verbatim above (SHA-256 before this append: `d709a9b5d96f1cd642b00ac073ab735397a0b9491de98d33abdec40a3774cfdf`).
