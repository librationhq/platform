# Independent receipt regression adaptation review

2026-09-19. `/root/runtime_preflight_review`, T0/off-cliff source review.
I authored neither these thirty adapted methods nor the publisher query cure.
I did author the reused `ratification-tests/fixture_v3.sql`; this is explicitly
not an independent review of that fixture. Only this report was written. No
target import, SQL, test, Docker, installation or product change occurred.

**No material adaptation or setup conflict found.** The exact source packet is
suitable for separate launcher readiness review and one bounded execution.
The assertions have not run here, and no receipt or publisher pass is claimed.

| Exact reviewed input | SHA256 |
| --- | --- |
| `PREPARATION.json` | `74100d74409d093eb4242a615af7e4a478ca4736f5aa52a82d07119adcfc308d` |
| `test_fold_receipts.py` | `18bc8a382154d4213265f8330d66961e5e2b6b40f72daf03aafe97753ec7d458` |
| `adaptation.patch` | `f12187c134957e5b20de9eb8567f0fecc20e7056c80fb6153832aa1ddd093e38` |
| `ASSERTION-PRESERVATION.json` | `8a338b89defb7070e1e060e55cd10ce6bc5c6c6cc9bd34e00acf1edb336d78bb` |
| `README.md` | `1cc3679fdac793175986367446a7be91faa8f2c0d231212f6e4279774d32cd10` |
| Selected publisher | `21c59e7467230273aaad0cd31fd1c734b3ac0312fa1ea733b622b924a235675e` |

I read the complete adapted test, patch, preparation, README and actual receipt
reader; the publisher and retained-source guards were also read in the preceding
bounded source review. Isolated stdlib AST/hash checks independently established
thirty original method identities, twenty-six identical method ASTs, and exactly
four executor-context changes. Normalizing only those four context expressions
restores the original method ASTs. All 116 original assertion calls remain
identical. All preparation bindings and the 137 ordered SQL records matched.
The seven real product modules plus test require no AST extraction, fake package
or unrelated worker/API/provider imports; the three package initializers are
actual empty files.

The caller adaptation preserves explicit session-tenant semantics. Ordinary
connections authenticate directly as `spine_app` and check current/session role,
superuser and BYPASSRLS flags. Owner-only setup, maintenance deletion, substitution
attempts and fault-trigger creation stay visibly administrator actions; no app
DELETE or DDL grant is introduced. The original owner-to-app role switch inside
the strongest source-replacement transaction remains disclosed. The tests prove
no production authentication or case-access authority.

No retained-source prerequisite was silently bypassed: these receipt fixtures
stage non-ratification literals. They do not need a positively covered tenant
or a ratification source-fence admission merely to stage those literals. The
new-identity capture guard's current-tenant and READ COMMITTED requirements are
satisfied by their explicit session GUC/autocommit connections. The privileged
empty-session fold case updates existing nonclaim identities rather than creating
new staging identities; it does not accidentally assert a privileged claim
capture exception. Existing exact-origin and completion triggers remain active.
The extra console schema targets snapshots, notices and holds, not a new actor
classification for the explicit machine-actored correction event here.

The small pool preserves each real submitted callable/result/exception and one
job per supplied connection. SQL/connect/idle limits remain explicit. Pending
work is canceled with a finite `cancel_safe` timeout, then every tracked thread
is joined within one eighteen-second budget; cancellation errors or survivors
fail cleanup. Threads are daemonized, but successful cleanup still requires
each to be dead. A failed join therefore remains a failed test requiring the
outer process deadline, never evidence of clean shutdown. The existing cursor
pause executes the real INSERT first and has its own bounded release wait; it
does not fabricate SQL effects. The actual libpq minimum is checked before use.

The original generic `Lock` observation is weaker than a named blocking-edge
proof; that limitation is stated and the separate publisher contention suite
remains necessary. Actual cancellation, cleanup, role/schema compatibility and
all thirty outcomes still require execution. This source result does not extend
to other writers, full heartbeat, throughput, receipt access policy, exported
proof/TSA, retention recovery/discharge, landing or platform acceptance.
