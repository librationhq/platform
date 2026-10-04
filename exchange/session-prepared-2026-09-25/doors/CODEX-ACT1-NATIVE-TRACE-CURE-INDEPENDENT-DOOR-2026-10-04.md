# ACT1 native traceback cure: independent source door

## Verdict

**SOURCE / TEST-INSTRUMENT CORRECTION QUALIFIED. No blocking finding in the frozen two-file cure.** Removing `owned_phase` from these two required traceback tuples corrects an unsupported generator-wrapper expectation. Native failure, cleanup, rollback and recovery predicates remain intact. This is no retrospective R1 pass and arms no execution.

D / first_fire_cost_door is different from witness/cure maker act1_sender_origin_witness_door. I do not reaccept my earlier native-support work. This is T2 fictional source review, off the activation cliff, under `briefs/CODEX-ACT1-NATIVE-TRACE-CURE-MAKER-2026-10-04.md`, 5566 bytes / SHA256 `c08daf2e823391c271bd59b652815a8a730146351e3e78e2261bbab06f7bb4e4`.

## Exact frozen scope

I independently checked isolated HEAD `919e677b27ca0c95d69471ab45b84005a8a14ae4`, parent `187885b2b39e8f36dc02fedd70a24b021d55a842`, and empty working status. Read-only commit comparison shows exactly the two declared modified paths under `exchange/session-prepared-2026-09-25/witnesses/act1-sender-native-failures-2026-10-04/`. Their working bytes equal their committed blobs:

| File | Bytes | SHA256 |
|---|---:|---|
| test_notification_activation_native_failures.py | 34522 | cd292f323f80d098baf8aa4adf9ad310d417267141074dd005062c67e56751d5 |
| HANDOFF.md | 21049 | f5be713c1c997f293c6c549684487aa4db84aa568d61d2121bddaba4f931ae1d |

The handback preserves its complete 14903-byte prefix / `0ae6a25323b1db9a15a23d4b76b06a81690dcd95b4fee5946b17399ede25f9ec`. The new append is 6146 bytes / `de7cc03db7da95c41472936d22b8a3c01b520454e6e92d6702b28683413845a0`.

Reversing the two tuple edits and removing the two comments reproduces every original witness byte: 34241 / `3802f9dd8b7c38c549443ff9516b0bfd86d292be22a238b8c8a55c7e2d7f5360`. There is no product, helper, support, driver, selector, constant or other assertion edit. Normal local commit is retained; this checker made no Git mutation or push and does not infer hook execution merely from a clean commit.

## Causal source check

The selected Python3.14.3 `contextlib.py` is 27801 bytes / `c1e0d67b2007de11ae93cd36cf6faf38d9ab32656a832d592a49325eec579f96`. I read the complete `_GeneratorContextManager.__exit__`, lines145–200. It throws the incoming exception into the generator. In its BaseException branch, a different exception is raised; when the generator raises the same exception object, lines193–196 restore the incoming traceback and return False. Frames introduced by `gen.throw` therefore need not survive propagation of the original with-body exception.

The admitted product sources match their retained identities:

- `source/act1-sender-2026-10-04/packages/spine/notify/entry.py`: 17380 / `896a86ccb5d84c06b85958da55c2dd2cdc491a56c3b5a53742fd6535e4319cf1`;
- adjacent `send.py`: 96444 / `d81b284c0f8a61aa9dc83da6975bf710c8c8a444f6274bd72ae4f4d7c2182c1f`.

I read complete `owned_phase`101–127, `authority_for_notice`190–196, `_drive_queued`870–950 and `resume_send`990–1040. `owned_phase` passes the original exception to transaction exit, separately attaches cleanup failure and otherwise rethrows it. Its `_domain`34–41 translates only P0001 with exact ACT1 refusal primary/detail; native57014/40P01 do not meet that condition.

Cancellation arises at the protected delivery SELECT in `_drive_queued`892–894, in the caller's with body. Sender-victim deadlock arises during initial authority resolution at `resume_send`1000, also in the caller's with body. For both, requiring the generator's `owned_phase` frame contradicts the controlling traceback-restoration semantics. The replacement retains actual public sender/authority/query frames and their exact source identity checks. It does not assert that `owned_phase` must be absent on every possible error path.

The already-public original R1 RESULT is unchanged: 715504 bytes / `2e9bc59a663b5cce81e61c0db30ef9b1077b1b1b209fd89265ca3e1222432398`. Its overall disposition remains `semantic_failure_stop`: control passed, cancellation failed because the actual frame sequence lacked `owned_phase`, and guard-loss/deadlock were unrun. The retained cancellation record binds QueryCanceled57014, user-request primary, delivery tuple-lock context and actual sender/query/cursor frames without cleanup attachment. This is native propagation evidence; it does not establish the preservation/recovery assertions that the old test never reached. I authenticated and parsed that exact RESULT and inspected the decisive failure/phase records, without issuing a new runtime-custody verdict.

## Seven call contracts and retained invariants

All `_native_error` calls remain; its whole function is byte-identical. It still requires exact exception type, SQLSTATE, each required frame's actual source, native diagnostic recording and rejection of unauthorized cleanup attachments.

| New witness line / phase | Required frame names | Disposition |
|---|---|---|
|344 writer_deadlock_original|target, execute|unchanged40P01|
|353 writer_victim_25P02|target, execute|unchanged25P02|
|448 cancel_original_57014|resume_send, _drive_queued, execute|only owned_phase removed; exact QueryCanceled57014 and user-request primary remain|
|490 guard_original_rollback_failure|resume_send, _drive_queued, send, acknowledge_entry, rollback, wait|unchanged OperationalError/None; only guard_cleanup_error allowed|
|497 separate_guard_cleanup_error|cleanup_guard, rollback, wait|unchanged OperationalError/None; no cleanup allowance|
|535 writer_victim_final|target, execute|unchanged40P01|
|544 sender_initial_authority_deadlock|resume_send, authority_for_notice, require_notice_authority, execute|only owned_phase removed; exact DeadlockDetected40P01 remains|

I compared every argument and keyword at all seven sites. Besides the two frame-tuple edits, type expressions, SQLSTATEs, phase names and keyword contracts are identical. Four selectors and16 direct class method definitions remain. Exactly two method source spans change; the other14 are byte-identical. The complete file reversal also establishes preservation outside those spans.

The post-error assertions remain unchanged, including:

- cancellation's genuine ACTIVE query/wait/capability and one cancel request; queued snapshot equality, data/guard IDLE, no calls/cleanup attachment, STOP rollback and explicit replacement using both stable delivery IDs;
- sender-victim initial-authority path with no `_send_head`/`_drive_queued`, service rollback, unused guard IDLE, writer STOP commit, queued equality/no calls, and explicit replacement withholding both IDs;
- both native deadlock edges, exactly one actual40P01 victim, writer INERROR/25P02/rollback and unchanged truthful `deadlock_evidence_limit` / `sender_propagation` fields;
- guard loss's exact prepared-row/admission preservation, failed entry, original and distinct cleanup exceptions, and other-row-only recovery with no repeat.

A writer-victim result still leaves sender propagation unproved. This correction neither selects a victim nor turns four selectors into evidence that both victim branches ran.

## Checks, boundaries and stop

Actual inert checks passed: committed/working byte equality, exact two-path diff, complete handback prefix, full witness reversal, seven call contracts,16 direct definitions/14 unchanged function spans, AST/in-memory compile and `git diff --check`. Compiled subject code was not executed. Two checker bookkeeping attempts initially counted the nested writer `target` along with direct class definitions; restricting that count to the actual class body established the stated16. Those inert assertion failures changed no files or runtime evidence and were not guard refusals.

I read the independent native-support door10143 / `182cba66938442418806f7cf6a1e70821d466a8178a7919b345bb4dc8118d17a` as retained authority, not a new acceptance of my support. The five-file support remains frozen at187885 and still pins the old witness. Its actual input/manifest successor and installed equality require separate authorization and different review before any new dispatch. No silent repin, new destination, execution or resource observation occurred here.

The corrected witness has not been run. Prior control evidence remains at its original source scope; cancellation's full rollback/recovery, guard-loss and actual deadlock branch outcomes remain owed. No R1 metadata was relabeled, and no whole sender/platform/floor/gate/CI/main/landing status is promoted.

Q48's rejected runtime-custody inventory/handback remains stopped; this source report does not reproduce that inventory or private runtime coordinates. Q47 and all other exact held/private/transcript/provider/paid/person/activation/sealed/resource boundaries survive. Only this explicitly assigned ordinary door was written. Root owns integration/index and any later qualified firing.

**STOP — finite source/instrument cure qualified; runtime and support rebinding remain unarmed.**
