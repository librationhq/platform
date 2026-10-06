# Instruction redesign: root review and open findings

Observed review clock: 2026-10-06 21:47:53 UTC.
Reviewer: accountable orchestrator; proposed instruction/checker maker: D.
T2 inactive preparation. This is not the final T3 machinery verdict or enactment.

## Subject and pre-change basis

Frozen structural packet: `source/instruction-redesign-2026-10-07/PARTIAL-FREEZE.txt`
under the existing session-prepared record, 2335 bytes,
SHA256 d92d50c743d023f8e08da027e169aa17ee42414418660843d9afff93853dc4ef.

The four subjects are AGENTS 9504/34b82bf3cf06b0e35c1c6e537e5c104b0491e68df5a4c64b70e078ce035995c6;
CLAUDE 11/336cc4fbf19beaada7ccf9986414fa91851a8d7a07dfb3ccbe800a69eed0ab49;
checker 6143/5733184a83fc4de90d5a4607b6fb0d18b44e6712d6f0b1f8cbfc36aaf6bebc65;
door tests 5372/8f827289b5b5a5fde5cdbe8452245a0994d9e07c8a9db11ff7462fcdcade7335.
The packet names exact immutable main-a2 preimages.

Root read complete current CAMPAIGN_CONTRACT; actual entry/start/adapter sources;
the complete frozen checker/tests/entry; full E8.12 and applicable E4/§21;
and E9.2, E9.3, E16.2, E16.5, E17.1, E17.2 and E17.3 from main
a2eed0dfb42a3416b5ef437168285d245d555c81. Relevant actual tool evidence:
f63cb8, 47381f, 2f231d, a7fa12 and 6ab73d. Source reading is not behavior evidence.

The settled R229 draft is a source-composition input, not an enacted relocation.
Existing specific holds, Q69/Q70, old private/publication boundaries, and the
consumed QG attempt remain unchanged. No direct-main change or remote freshness
is claimed.

## Open findings on the first frozen checker

| ID | Severity | Actual source and falsifiable consequence | State |
| --- | --- | --- | --- |
| R-I1 | P2 | `verify_mirror` uses `Path.read_text`, which normalizes line endings before comparing the exact adapter. A CRLF or CR file can become the permitted LF text despite a different byte sequence. An actual-file refusal test must detect this. | Open; source finding, execution not yet performed |
| R-I2 | P1 | The import predicate only checks line-leading at-signs. Official Claude import syntax also permits inline imports. An otherwise valid canonical entry containing an inline import can evade this predicate and load a second policy source or cycle. | Open; source finding, independent witness in preparation |
| R-I3 | P1 | The tracked filename predicate checks four basenames but not Markdown below `.claude/rules/`. Claude documents those as automatically loaded policy. A newly tracked rule file can leave the two permitted root files unchanged and evade the claimed repository-source boundary. | Open; source finding, independent witness in preparation |

[Official Claude import and rule behavior](https://code.claude.com/docs/en/memory)
was checked against these exact uncertainties. Import expansion can occur within
prose outside code spans/fences; rule Markdown is another documented input surface.
This does not claim a live candidate session loaded either fault.

D must preserve the original frozen subjects while N authors the independent
witness. No changed checker may silently replace the subject of an original-fault
run. A/root will review witness apparatus and actual results; N cannot accept its
own witness. All three dispositions must be preserved in the final loop record.

## Additional exact review obligations

- The bounded ordinary-maker path must be a stated prospective exception where
  it changes E8.12 or §21. A prose assignment is not a computed capability envelope.
- Model-role changes reach maximum-effort language in E16.2/E17.1 as well as
  §21/contract. Pre-change machinery review and any required attestation/pin
  obligations remain; ordinary Sol/High preparation cannot be called an
  independently observed maximum-effort machinery verdict.
- The two nonmaker landing signoffs are already the current user mandate.
  No new preference selection is needed merely to restate it consistently.
- Session status/resume defaults must not silently fetch, call remote services
  or append state. The confined proposed correction uses explicit opt-ins;
  an opt-in is not an authorization and does not release Q70.
- Migration must cover actual folded checks, fixtures, adapters, hook provenance,
  R229 source/loader/manifests, materialized bodies and sealed pin coordination.
  A passing string helper alone cannot establish that complete chain.
- Existing private witness/installer sources are not admitted by a pointer.
  Missing enactment evidence remains named, not reconstructed or waived.

## Current conclusion

The shared-entry direction is supported. The first structural checker is not
acceptable with R-I1–R-I3 open. The complete migration, qualified behavior,
formal pre-change review, cold harness loading, full gates/CI, founder enactment,
main landing and reproduction are not complete. This record will receive
additive dispositions; it is not a claim that those stages passed.


## Continued source review — 2026-10-06 22:05:03 UTC reference

R-I4 (P2, OPEN): the frozen AGENTS statement “A title, prompt, branch, or model grants nothing” includes an explicit founder prompt. That conflicts with the founder-derived basis required immediately above and with the actual Q67/Q68 releases. The correction must distinguish an agent-written brief from the founder's explicit instruction; it must not make a brief enlarge authority. Original partial subjects remain frozen until the discrimination witness. The absolute “No truncation” also needs to mean no claiming incomplete evidence as complete, rather than denying the existence of a retained full capture when a display is partial.

R-I5 (P2, OPEN wording qualification): the proposed E8.12 exception names ordinary test effects and separately excludes runtime/resource grants. The final composition must distinguish test authoring from delegation of execution already covered by an applicable explicit grant. A new actor cannot inherit a specifically actor-bound permission; an already covered routine step must not acquire a new preference gate merely because it is delegated. No runtime-envelope exception is inferred.

The independent witness author's repaired profile includes two positive code-example cases that impose an unselected permissive import policy. The proposed smallest structural rule may reject all at-signs in the canonical entry, leaving the exact import only in CLAUDE. Those positives must follow the actual selected predicate. They do not affect the frozen original-fault profile. Tracked rules-directory symlinks and parent-directory indirection also need appropriate namespace refusal without following targets.

A independently read the complete frozen witness, subjects, handback and manifest. A reports limited source readiness for the original four-method/six-subcontext profile, pending exact runtime/command/custody qualification. This is no execution result, no apparatus self-acceptance and no formal pre-change machinery verdict. The native command proposal remains under preparation.


## Original structural witness — observed 2026-10-06 22:26:40 UTC

The once-only original programme completed at tool result 6c95bd with process exit 1. Root inspected the full six assertion traces and actual verifier/gate observations (f9bee9). A independently authenticated the named streams, result and ordered cases (ecc1a9/30774c). Source/runtime postjoins passed a6c2e7. This establishes the original R-I1/R-I2/R-I3 defects, not their cure.

The intact control and each unchanged prerequisite passed. The CRLF and CR adapter, inline cycle and redirect, and two tracked Claude-rules cases each returned an empty verifier-failure list and were accepted by the actual gate consumer. Each independent subcase therefore failed at the intended missing-refusal assertion. No error, skip or escaped exception occurred. All 42 retained original Git process objects returned zero and retired; the seven owned test repositories were removed. Six observed defects across three fault families are the claim; the count itself is not proof of policy or loading.

Private evidence identities: stdout.bin 26932 / 8a38f7f321527974119d0517e22a1d7dcdbde85516d9cd4b1a6c723c5e279677; stderr.bin 9556 / 3073c959314fad6d24cd43b9e4918f0527f58573615c7621fbc72be1894f0f4c; RESULT.json 31640 / 45d12d3fe1ea88b85c50cc52029bc0d12b7e8d0f32427b723f0e87503c8e8b06. stdout JSON and RESULT are equal. Raw buffers and concrete invocation coordinates remain private. The original witness remains 14768 / 360ddb77ed7206bdae1d8c66016d69c29404f2a63f26d71cdef773f9d14778b9; reviewed bootstrap r3 is 10637 / ee15b1d061750a1228544f7e6dc37e82ee90469f45480055e02e3c60da087de3. The prepared actual command is 845 / 60128064f702e18cac4426c7a210759fb78ef0c869d6cd4bc03895351bf3734b.

Correction and limits: root's separate postflight assumed all temporary contents were gone and failed that extra assertion (7fd1c0). Metadata-only inspection found one owner-private native cache entry; its contents remain unread, unhashed and undeleted. The witness required an initially empty temporary directory and removal of its owned test repositories; both hold. No all-native-temporary-clean claim is made. This was a postflight assertion error, not a sandbox/approval denial and not one of the meaningful six witness failures. No programme reran. The helper receipts do not retain every verifier child process's raw streams; exact native timing and hostile-host guarantees are unclaimed.

D is released to repair the four partial subjects, preserving the original snapshots. N retains separate witness authorship; A and root review the actual successor. R-I1/R-I2/R-I3 remain open until their independently observed cures. No policy judgment, native harness load, model setting, whole migration, formal machinery verdict, sealed enactment or main landing has been accepted.

## Repaired structural result and migration review — 2026-10-06 22:56:19 UTC

Root operated the independently qualified repaired programme once (91207c; original session44838 retired5d4e1c exit0). Source and command are bound in CODEX-INSTRUCTION-REPAIRED-CONTROLS-INDEPENDENT-DOOR-2026-10-07.md. Root25bd1e read the complete stderr and ordered method/context record; its large observation display truncated, so7119e3 separately closed every actual observation and stable post-source/runtime joins. Eleven methods/thirty contexts passed:26 intended refusals and35 legitimate/baseline observations across61 observations. Every refusal came from the actual verifier and gate with its source-defined reason; no error, skip, escape or setup failure earned credit.193 distinct original Git objects retired0,71 helper receipts had empty streams/rc0, and all31 owned fixtures were removed. Complete stdout JSON equals RESULT; private files were regular0600/single-link. Repaired TMP metadata was empty; original native TMP residue remains unread/unhashed/undeleted.

A's different-author actual-result verdict is10547/f196b4dcc03f01188b788b96c7c29028520e9b8fc888dcd78aa6d208bb5a2960. Root accepts this bounded structural evidence, not full migration or native harness operation. Raw captures/literal operands remain private. RESULT83184/7c0c3083f145e129726a48e7c78d2aac8980105495d3ae2c71e3cb37b284a168; stdout62852/4bc620f2b384e8845bf673ea5d6b762d1a8614bdca4bc8d1d12a6e9f27a2d1a4; stderr2042/42e45d3d219f607645a4b4977926e02e6b1c05e396f56ac346bba5a8a0c4f760. Exact native timing remains null; helper capture is not every-native-call capture.

Final-r2 proposal manifest31717/43b83d11dcb6d9fc5438ce351d2e195a9ad571cf1c8bd0bc6cd3b6592ab999ea binds33 targets. Root read the full manifest, handback, session-r2 patch, fixed-source/reading/entry guards, and exact changed governance clauses. A/N independently reconstructed all base/postimage/inverse joins. Review found a stale eight-law-case crosswalk reference, incompatible seal-fixture manifest regex and lost early-refusal re-seal guidance. D owns one r3 cure. The existing eight-case plan44912/9b7351598becd5e19bd346ba7b31c8915e7a6fbbf1f9a738de245d1cecd0bc9a supplies prepared cases, not runtime proof; its source-location coordinates must not be copied into the portable representation. No case promises may be omitted. Four structural subjects stay frozen and their proof will not be repeated for unrelated consumer cures.

Root's whole-document character-diff helper proved inefficient and was interrupted via its original handle93757 (7f5c0a exit130); it made no writes or test claim. The required final clauses/functions were read directly instead. This was an operator diagnostic stop, not a sandbox/approval denial or a product failure.

Q71 R2 asks only for a bounded fresh Astra/highest-supported-effort formal-review exception, because current pre-change controls require maximum reasoning while the proposed worker matrix says Sol/High. It remains unanswered; no formal reviewer dispatched. Old unasked Q71 wording remains, with its additive Max-versus-Ultra correction. Entire pre-change machinery review, loader/recorded-reading/restoration evidence, native loading, actual reserved enactment, full gates/CI, main and clone reproduction remain owed. Nothing in this ordinary report seats a sealed source or expands a hold.
