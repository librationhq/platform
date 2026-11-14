*Saved verbatim from the report of door 9071 on F-B1; nothing below this line is added or removed.*

# Finite timeout witness V2 — independent bypass proposal reading

**SOURCE CLEAR for this exact finite V2 fixture proposal; no runtime acceptance, application release or final unit SAFE.** Independent checker9071; maker9093 distinct. Requested Sol/high, served identity unknown. Whole V2 proposal, exact diff and affected original/candidate/supervisor flows read; no implementation authoring, imports, tests, resource operations, source/Git edits. V1's infinite child is preserved history and is **not** approved for adoption.

Verified proposal **305ef2a0be18ad987c3f092286d245cdcfb9538bcae144d63923ab4e35298345**, candidate **38072523f7ea1e6223f6cbca9631da83666bbc07a85de64129ec222dfd342d60**, patch **54975b6b07b8abb2ec042bf57782e7a7fc0a461360a4b355a06d075a74ba389a** and current PINS entries. Actual clone/preimage remains **092d8f2f83d84887f1374f14f6b28d83496b1b79385905ece816a0748e38f224**. AST comparison confirms34 methods before/after, none removed, exactly the targeted method changed, all four original assertions retained; other test bodies are unchanged.

## Before/after charge

Before, a new real Python process was required to print before the actual0.2-second supervisor wait expired. Actual49-pass/one-FAIL rawf0189… proves timeout/incomplete assertions passed but stdout was empty; it neither proves print occurred/lost nor establishes a unique scheduling cause. The last original unmeasured-resource assertion was not reached.

After, a **test-local** wrapper captures real Popen before patching, forwards original argv/actual exclusive stdout-stderr file objects/env/start_new_session, adding only its readiness pipe FD. The child really prints/flushed bytes into that same stdout file, then writes one R byte, closes its child FD and retains original **finite10-second sleep**. A single bounded5-second select plus exact-byte assertion precedes return of the **real process object**. Production `supervise` then performs its unchanged real **wait(0.2), TimeoutExpired, killpg(SIGKILL), wait/reap**. No fake stdout, wait, timeout, return code or cleanup result is supplied.

This explicitly changes the fixture precondition: partial output already exists when the actual supervision wait begins. It does **not** establish end-to-end interpreter-launch-to-output within0.2s, and the final record must not imply that stronger statement. It preserves the intended partial-output retention/refusal law and unchanged production deadline, rather than raising that deadline or suppressing a result. A parent delayed beyond the finite10s child lifetime can still receive normal exit and fail the timeout/SIGKILL assertions honestly; V2 does not claim scheduling immunity.

Readiness cannot substitute for actual retained stdout: the original file-content assertion remains. Nor can it substitute for timeout/cleanup: no-error, incomplete evidence, timed_out, reported-SIGKILL, one actual child and real populated `returncode == -SIGKILL` are checked **before** the stdout assertion and before fallback cleanup. The original resource status must still be `unmeasured`; no universal cleanup claim is introduced. Original four assertions plus new actual mechanism checks are substantive, not a copied success flag.

## Exceptional ownership and control interpretation

The wrapper records its real child immediately after creation. On readiness failure, production Popen assignment has not completed; the supervisor catches an actual setup assertion into `error`, with no assigned product process/actual wait. Test-finally closes both descriptors and kills only its recorded direct child if still alive, then waits with5s bound. A failed reap remains an error. Fallback occurs after the product assertions and cannot make a missing product kill/reap pass them. The child has no descendants and remains finite if external interruption bypasses finally. This is bounded test recovery, not a process-tree guarantee. The temporary shared subprocess attribute is restored by the with-block before assertions/cleanup; subsequent archmap subprocess behavior remains subject to the combined run.

Both planned one-case private controls are meaningful:

- **Remove print only, retain readiness:** require real readiness, actual timed_out/SIGKILL/reaped checks, then the retained stdout assertion fails. A setup/timeout-of-the-wrapper/unrelated failure is inconclusive. This directly challenges a vacuous readiness-to-stdout substitution.
- **Remove readiness write only, retain print:** require the bounded setup-readiness error and corresponding first no-error assertion failure; report must not claim actual product timeout or completed evidence. With the parent writer still open, child's close does not manufacture an R byte. Test-finally must finish/reap its recorded direct child; any observed cleanup claim must use its actual result/identified process evidence. This is a qualifying **setup-path intentional RED**, not product timeout PASS or runtime acceptance.

Neither control has run in this reading. Existing real ordinary positive case and complete final50 ordering on both interpreters remain required; a generic private RED is insufficient. No additional general fault framework or unchanged DB replay is called for.

## Authority and finalization

This is an instrument-witness change under64/89: final ordinary reading plus separate bypass-only NO remain.235 requires maker-written appended correction naming actual failed observation, new readiness precondition, unchanged production behavior and actual later evidence, preserving prior record/RED. Actual production `tools/stranger.py` remains **e5bb2bbf80e15a9193f4da662a3b4f19de5abe3da1cf65395f581f2460cebae5** and contract **9b5a8a113006bc829d3d311d9a0c8d60adf95ead72182569a76d303ca2348119** is unchanged; test_stranger is not among its14 bindings. **No additional123 rebind/refusal is needed for this test-only change.** The existing helper rebind still needs final123 NO on the final union.

Recheck actual preimage at release, bind the exact test plus appended record in a new source freeze, then root's already selected ordinary50 both and two private controls once on312. Test filenames/counts do not change; existing generated-map checks establish actual consistency. No row-state/witness/E*/floor/settings move follows. Earlier runtime consumer evidence carries only through unchanged consumed inputs; no blanket bootstrap/SQL/template/restore/apply/J4 DB rerun is justified. Final unit bypass signature remains held until actual evidence is read.

Signed: **checker9071**, scoped finite V2 source/bypass proposal verdict, 2026-11-12 UTC.
