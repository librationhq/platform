*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# PR65 additive ordinary recheck — 4645

**SAFE for the stated unused pure diagnostic candidate at `9c875128be99377346803c818cdd4c4a1a7d999d`, within this source/pure-witness scope.** AD64-1 and AD64-2 are resolved. This is not a full platform, E*, SIGNAL, caller, capability, landing or admission verdict. No source grant or held action is released. Root authored the correction and new committed witnesses; I authored neither. T2 cliff-adjacent review, with no actual cliff action.

The original `52e3e4b2e1e2c3e7d5cf1ffd87927e1b02299a1a` REFUSED account remains correct for those frozen bytes. Its report SHA256 is `b6ab766ee73d9e1b5c9a5fcc38c0f692ea00a5516f4317307a9538819d03fef0`; its 15-entry manifest SHA256 is `8c1988a57e4993ca877d6ade1ca781d40a91fecba74a78d811fb2429dbdd965b`. I verified every original manifested file again: none changed. This is a separate additive account.

## Source and conservation

Read-only W2: `~/.codex/worktrees/platform-landing/Libration AI Platform`. Frozen head `9c875128be99377346803c818cdd4c4a1a7d999d`, tree `c563e33b898e069e6e25b937297bb4e74b9fbc2c`. I read the full additive diff and commit text before maker runtime receipts. The same complete r2 specification and clarification, bound in the original report/audit, govern this recheck; no new policy was inferred.

Exactly two commits follow the refused source: `a7c9fb0459c94dd180d309213f3d2ad7daab0820` adds 32 test lines; final `9c875128be99377346803c818cdd4c4a1a7d999d` adds eight product lines. No lines are removed. The test-only commit retains the exact refused product blob and already contains the final test blob. Source is now 33,828 bytes, SHA256 `1e1b96d009bede2e51541c91f0ff1f5d39ec3018487113e0d300fd348de06172`; tests are 22,751 bytes, SHA256 `185c1191938761d2e18d8092aafe4d1820ab221b4259a726086dd8609ea4dc09`. These match final Git, working bytes, and maker preserved after-files. Maker before-files match the refused product/test blobs.

Independent Git tree-entry comparison: 1,477 old and final paths, no additions/removals, exactly those two changed paths, and 1,475 unchanged blob/mode/type entries. All other tests, migrations, callers, bindings, guards, architecture map and generator are conserved. AST-located source-segment comparison confirms all original 12 test method bodies and the `refused` helper are byte-identical; only the two named methods are added. The full patch has no test-helper replacement or assertion deletion. This is source conservation, not runtime verification of the old platform paths. The unchanged map needs no new public-symbol row for these private special methods.

## Finding dispositions

**AD64-1 resolved.** `_history_binding` now checks complete supplied H before returning Known. Its new check follows the existing missing-H-generation branch, preserving `unknown-accounting-generation` for Unknown H. It does not rewrite the caller's raw history declaration, infer complete history from matching generations, authenticate the declaration, or broadly reject a useful partial diagnostic. Partial nonempty and partial empty H now return NotEvaluated with `incomplete-accounting-history`. Their B5 remains NotEvaluated as before, while complete P/C delta remains Known.

My original 18-case script was rerun unchanged against the new frozen source. Both previously failing completeness variants now match their original expectations. The complete-H positive still returns Known declared history and B5 growth zero. Unknown H, partial history, unsupported history mode, unknown root epoch and unknown history generation/basis retain their independent unknown results. Known subset/epoch/attachment contradictions continue refusing even beside unrelated unknown inputs. Unknown B5 parameters do not erase a separately Known history binding.

Four additional literal controls check details beyond the original observation projection: partial nonempty H, partial empty H, Unknown H, and explicit Unknown history. Each verifies unchanged caller input, exact preserved H binding, exact preserved raw history, the expected history reason, unevaluated B5 and Known delta. All 24 predicates across those four cases passed. In particular, the raw complete-history assertion is retained beside the evaluator's unevaluated history-binding result; a raw assertion is not silently relabeled a verified fact. Unknown H retains its supplied `unavailable` reason in binding, and Unknown history retains its supplied `unsupported_history` reason separately from the evaluator's `unknown-history` diagnostic.

**AD64-2 resolved.** Both `Diagnostic` and `_OpaqueSequence` add `__delattr__` that raises fixed `TypeError('immutable diagnostic')`. My exact original deletion script now receives TypeError for both ordinary deletion attempts, and subsequent lengths remain 15 and one respectively. The new committed witness additionally checks the fixed error text, candidate cardinality and retained identities after refusal. No class patch, low-level memory action or source modification was used. This supports the normal Python immutability boundary; it does not claim resistance to arbitrary hostile reflection or deliberate sensitive-value extraction.

The correction changes neither directional/cumulative arithmetic nor calendar policy. It introduces no approval, send, caller, token, storage, event or permission path. All unchanged source support and limitations from the original full review are inherited by identity, not described as newly re-audited whole-source behavior. No additional blocker arose in this bounded recheck.

## Fresh independent measurements

All product runs used fresh Python 3.14 processes with `-B`, a 60-second direct-child communication bound and own-child-only timeout handling. No timeout occurred. Raw outputs, argv, exit, wall time and direct-child closure are retained in the new artifact directory.

| Run | Result | Child and wall time |
|---|---|---|
| Exact new module via normal unittest runner | 14 methods, 0.316s unittest time, zero failures/errors, exit 0 | PID58418; 0.4000975000089966s |
| Original independent literal script, unchanged | 18 cases, 18 expected predicates matched; exit 0 | PID58419; 0.06036216698703356s |
| Original ordinary-deletion script, unchanged | Two deletion refusals; both results remain usable by length; exit 0 | PID58420; 0.039760292012942955s |
| New preserved-binding/unknown-history script | Four cases, six explicit predicates each, all pass; exit 0 | PID58421; 0.04254095899523236s |

These are distinct counts, not 38 unittest methods or an exhaustive specification proof. The observation scripts' exit codes alone were not treated as success: I read their actual result records and checked the predicates. Fresh unittest stderr was read in full; its stdout and all three probe stderr files are empty. The unchanged independent scripts still use my original literal primitive fixtures, not maker fixture/seed factories. Their new outputs are stored separately; the old failing outputs remain untouched. The original 12 named mutants were not rerun.

All four product children were positively reaped via completed `communicate`, returncode and poll by `2026-09-28T13:58:53.033493+00:00`. The bounded Git metadata children also completed. No DB/Docker/image/container/service/port/provider/network/install/replay or held exercise was acquired or run. No global process inspection occurred. These are own direct-child closure observations, not a universal descendant census. Source/ref state remained unchanged and clean; only this new scratch report/artifact directory was written.

## Original maker correction evidence

After the independent source pass and fresh checks, I read every correction receipt/log/account under `audience-diagnostic-cure-r1/`, including the full red and green tracebacks/output, both runtime records, result account, commit progress/text and static logs. The 17 original files are bound by exact size/digest in my audit receipt. The four preserved before/after Python files were verified in full against their Git/working counterparts, rather than treated as independent modified source.

The selective historical red names the two new methods on unchanged product SHA256 `96f1ceb0b3757d2b1ea8eeb86710677669be2cbaf4b9f36a99ff3af66bcc6465` and final test SHA256 `185c1191938761d2e18d8092aafe4d1820ab221b4259a726086dd8609ea4dc09`. The raw output shows two methods/0.005s, four actual assertion failures, no errors: the two partial-H cases produce Known instead of NotEvaluated, and both deletion cases fail to raise TypeError. Recorded exit is 1, wall 0.08675341701018624s, child PID58237 reaped, no timeout. This is an actual selective red, not an import failure or a controller's expected flag alone.

Recorded red finished `2026-09-28T13:54:49.057462+00:00`; the test commit receipt is `13:56:13.184156+00:00`. Recorded normal-run green starts `13:56:13.185724+00:00`, finishes `13:56:13.589236+00:00`, and the product commit receipt follows at `13:56:13.722251+00:00`. Green raw stderr shows 14 methods/0.312s, zero failures/errors and OK; runtime exit 0, wall 0.40353566699195653s, PID58272 reaped. Before/after source binding and commit objects support the claimed red-before-product-correction sequence. These are historical maker measurements, not my own process observations or an independent wall-clock attestation of every edit.

The maker's original logs record unchanged-map regeneration equality, all five checks clean for the exact two-commit/two-path range, and empty diff-check output with exit 0. I audited them but did not rerun the generator, all-five or any old/full suite. No retrospective process probe was made. Earlier 12-mutant evidence and its limitations remain the original review's evidence; this recheck neither repeats nor upgrades them.

## Limits, receipts and stop

The result is an unused diagnostic over caller-declared fictional primitives. Source truth/currentness, real producer completeness, authenticated calendar/quality, production authorization/purpose/retention/access logging, operational B2 denominator/mixed/zero-base policy, future acceptance, durable evidence and contact eligibility remain outside this contract. Full B2 remains unevaluated. No current `reassess_notice` cure, G-A14-a completion, E* SIGNAL qualification, full-oracle result, integration signature, capability/register/ledger promotion or ceremony completion follows. The source/token/PR63/founder/external/real-use/admission holds remain. Prior R10 runtime evidence is not borrowed as PR65 qualification. All historical failures/refusals remain preserved.

Complete companions are adjacent in `audience-diagnostic-cure-RECHECK-4645-artifacts/`: `audit.py`/`audit.json` bind the exact source range, preserved method bodies, original refusal manifest and all 17 maker files; `run.py`/`runtime.json` bind the four fresh children; `module`, `original-18`, `original-deletion` and `bindings` each retain separate stdout/stderr; `binding-probes.py` contains the four additional literal controls. The final manifest binds this report and every own companion without self-inclusion. Original scripts remain at their original refusal paths and are bound by its verified manifest.

No own runtime resource remains. This bounded ordinary recheck is complete; stop for parent disposition. Approval here is solely the stated unused diagnostic candidate, not a source grant or permission to proceed with any held action.
