Private campaign record copy of /Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5958/REPORT.md. Source SHA256: 60cdd7f6f70ad002d2b5133523cea065d2ac95d6dc0362ff8171c8fcf7f12ac3. Body below is unchanged. This is not public publication, source adoption or runtime acceptance.

# 5958 — independent bypass and failure-path source review

Decision: accept the exact5954 component for source integration, subject to the
explicit integration conditions below. No supported P0–P2 bypass or failure-path
defect was found in this bounded static review. This is neither source adoption
nor runtime qualification. All48 cases remain UNRUN, and original5941 remains
failed/nonconforming and stopped. No retry or execution permission follows.

T2, off-cliff, STATIC. Own5958 only. Registered2026-10-23T06:47:58.194769UTC;
original mandatory07:07:58.194769UTC and hard07:12:58.194769UTC remain unchanged.
I did not build5954, alter its inputs, consult the ordinary reviewer, execute a
target, or delegate this independent judgment. No follow-on is armed.

## Exact source and read scope

The reviewed SOURCE-FREEZE.json is2,128 bytes, SHA256
`18602db09035009f7e66f784ea8cf4b35714ec2553df91314e6bd5adfce9abdc`.
All nine frozen members, all18 declared maker input identities, all15 output
index members and the exact16-file directory census matched. That establishes
identity, not behavior. The test source is63,307 bytes, SHA256
`0153f911792210df58b13a3d51077866dc571e59b6700ca2a1db09891e608a98`.
The core publication helper is6,280 bytes, SHA256
`7e626d353c69f2a8a9e965768562d737b295e3bb044ac78b64e5eeedbd70cb2c`.
The generation helper is11,734 bytes, SHA256
`3dc6b513d46b817d32cb0df9bd2b8429793998a401e378eeea8566c22915b5eb`.

I read the complete proposed test, both helpers, report, mapping, integration
notes and matrix; complete unchanged5504 core,5872 wrapper and bridge; and the
5943 design/addendum/finalization note and5945 review. Original5872 and5947 test
bodies were independently compared as nonexecuting AST data. Combined tool reads
were truncated twice; the missing matrix/helper beginning and invoke_main span
were then read separately before judgment. INPUTS.json distinguishes whole-text
reading, AST comparison, and identity-only provenance checks. No claim of reading
the full content of an identity-only input is made.

## Bypass analysis and causal witnesses

1. **Publication fidelity is corrected at the actual producer.** Unchanged core
   publish31–39 exclusively opens the partial file, writes, flushes, fsyncs that
   file, closes it, links the final name, then unlinks the partial name. It does
   not open/fsync/close a directory; supervise190 calls that function for LAUNCH.
   Wrapper publish38–45 adds directory operations and is a different producer.
   Test invoke_main119–136 and composed_triplet354–370 now use the pinned core's
   actual publish function. Publication failures in invoke_main are recorded by
   actual core.remember before actual wrapper.main evaluates its clean gate.
   The fake supervisor still supplies child output/reap/group state. This does
   not exercise or prove real supervise's cleanup/error behavior.

2. **The added file observer does not recursively substitute its own operations.**
   fixture_core_publication73–125 snapshots the currently installed Path/os hooks
   before adding its exact-LAUNCH interceptors. Unrelated paths delegate. Its
   file fsync delegates through the outer resource observer to the saved native
   fsync when outside the explicit-open seam. In modeled cases, virtual negative
   handles cannot alias the real nonnegative file descriptor. The bounded inner
   ExitStack restores the outer hooks before wrapper raw-stream finalization.
   Its after-effect file-close fault is explicitly distinct from unknown native
   close custody. There is no publication-side descriptor cleanup or second
   process custodian. Actual hook/import behavior remains unrun.

3. **Old raw identities do not silently survive a later allocation.** The resource
   helper's open50–90 records each explicit successful open with a new generation,
   exact expected path role, backend identity and separate wrapper authority.
   close111–165 records the attempt before checking authority, rejects duplicates,
   missing generations and unknown ownership before a backend close, and retires
   authority before a close can return or raise. History survives retirement.
   Current backend storage and complete historical observations are separate.
   R36 traverses actual wrapper.main/publication with deterministic modeled reuse.
   R37 omits the new directory observation and requires the specific duplicate-
   generation refusal plus failed allocation census, with no backend close of
   that generation. R38 requires the specific inherited-raw-injection rejection
   at TERMINAL, whereas its nonmutant keeps directory closes separate. These
   witnesses inspect the intended causal difference; a generic failure is not
   the sole acceptance condition.

4. **Cleanup does not launder raw uncertainty or stale ownership.** Helper173–205
   permits only a current, fixture-owned, known-open directory generation; it
   refuses a stale resource object and never sweeps old raw integers. Cleanup
   emits separate events and counters. R39 covers duplicate attempts with no
   injected uncertainty and before/after-release uncertainty, while checking
   backend close counts. R40 checks an unattributable close, a misleading .bin
   path, stale cleanup and lost declared ownership. R41 selects each raw channel
   independently at both uncertainty timings and retains before-release debt.
   R42 leaves both raw streams open with zero wrapper attempts when child or group
   custody is unknown. R43 makes failed stderr acquisition create no allocation.
   The test process may later terminate with retained raw debt; the fixture does
   not call that a successful native recovery.

5. **Finalization failures retain the actual provisional-record boundary.** R44
   now covers START, TERMINAL and FINALIZATION times directory fsync/close: six
   real wrapper conditions. It checks the target-specific event and return125.
   START prevents supervisor entry. TERMINAL may already have emitted exit0;
   FINALIZATION can already contain exit0 and accepted terminal data before its
   directory operation fails. R44 reads those original bytes and separately
   requires capture_finalization_error with the intended reason; it never repairs
   the records. This matches actual wrapper464–481. Removing the invented LAUNCH
   directory case corrects5945 condition4 and5947's prospective fixture; it does
   not remove an actual directory operation from5504 or establish durability.

6. **The new publisher faults cannot pass by unrelated generic failure alone.**
   R46 requires exactly the seven ordered actual core operations, their returned
   statuses, no observed LAUNCH directory, the checked core SHA/same-buffer fact,
   published-versus-partial names, and actual wrapper success. R47 independently
   injects each of the seven file operations and checks the particular primary
   error, single injection and timing, wrapper refusal, finalization125, raw
   generation counts and expected names. Open leaves neither name; intermediate
   and link failures leave only partial; unlink failure leaves both. R48 first
   requires the exact-core positive, then reinstates the previous wrong wrapper
   publisher. The mutant must still return0 with an accepted terminal and be
   rejected specifically by the LAUNCH-directory fidelity assertion. This is
   stronger than counting any exception as a successful mutant rejection.

7. **Existing joins and original obligations remain visible.** Independent AST
   comparison found all35 original names, with only the inheritedR14 strengthening
   among original test bodies;34 are unchanged. Relative to5947, only R44's test
   body and shared invoke_main/composed_triplet change, with R46–R48 added. The
   resource helper is byte-identical to5947. Shared-helper changes can change the
   behavior of unchanged test bodies, so this is preservation of source obligations,
   not evidence of passing them. R33 uses actual wrapper and bridge across all
   stages and compares the producer bytes before and after the consumer join.
   R34/R35 mutate only their named negative record keys and require the exact
   missing-key stop before a later stage. R24/R25's constructed packets remain
   consumer fixtures, not claims that the real publisher made those packets.

## Static observations and remaining limits

Nonexecuting AST parsing accepted all three proposed Python sources. The exact
sorted48 test names equal the proposed matrix. I independently regenerated the
four-file unified diff as text; it exactly equals PROPOSED.patch. No patch was
applied. Source expansion gives39 invoke_main calls, one additional standalone
observer trace and five composed main calls:44 prospective main calls and40
resource-envelope traces. These are not runtime measurements.

The stdout result retains its original six keys. The prospective complete
resource/publication traces are separately serialized to captured stderr at
 test_js_route716. Successful output still requires the runner's test results;
trace presence alone cannot supply a pass. Diagnostic byte size, timing, actual
loader behavior, actual native reuse and fit within the existing30-second child,
35-second wrapper and transfer/evidence limits are unqualified. The native-mode
R45 reports only whether reuse happened at the declared Python seam; it does not
force reuse or infer it from the deterministic model. Path.open internals and
native syscalls remain outside the resource observer, and file close may perform
an internal flush beyond the explicitly observed Python calls.

The fixture's same-buffer core loader18–35 avoids an additional digest/reopen
seam inside this new helper. It does not fix or qualify wrapper398–400's separate
core digest followed by import. Loading the complete core also imports its
standard dependencies and defines its process-related class/functions; only
publish and remember are called by these fixtures. This is newly proposed future
runtime behavior, not an execution already authorized or demonstrated here.

Integration conditions: bind both helpers and all dependent source/matrix hashes
in the complete successor; retain the honest core-directory-sync limitation;
reconcile changed paths and source identities; keep the original35 plus13 new
obligations and the separate19/20 JavaScript programs; adapt closed outer-module
checks only through reviewed integration; retain full actual evidence and resource
limits. Root source adoption, independent complete-candidate review and an exact
fresh execution grant remain owed. This component does not resolve the distinct
actual outer-module submission mismatch or renew the consumed5864 lifetime.

5950/5951 expired reviews remain partial. The5935/5936 service refusals,5941 STOP,
existing no-retry boundary and later-program holds remain unchanged. No target
import, bytecode compilation, eval, test, native/process/network/DB probe, claim,
adoption, cleanup of live resources, public act, deployment or spending occurred.

REPORT.md and FINAL.md are identical. Exact input/output identities and the
completion time are in this unit's JSON records. STOP after this source-review
handback; no unscheduled follow-on.
