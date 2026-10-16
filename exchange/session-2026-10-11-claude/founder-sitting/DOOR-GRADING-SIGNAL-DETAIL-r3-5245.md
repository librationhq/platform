Saved 2026-10-17T02:45:07.513902+05:30 — reviewer 5245 round 3; bounded diagnostic source cleared, execution not cleared; original body SHA256 cee47554e602c9326bef1c310825979392f2c8d866594a915e0b29e2a3d68fb2.

Reviewer 5245 round 3: SOURCE CLEARED for the exact bounded signal-detail addition and its six inert causal checks. EXECUTION NOT CLEARED. The helper capture composition is still unbound and unqualified for these commands. Permission qualification, the OS cause of the recorded exception and product acceptance remain NOT ESTABLISHED. Root's runtime STOP remains in force.

T2, off-cliff, STATIC ONLY. W = /Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16; R = W/5242/root-r2; P = R/proposal. Root authored this successor; I authored none of its instrument or tests. This round writes only W/5245/round3/FINAL-TEXT.md. I read the whole round 3 brief, root brief, maker report, source manifest, before-source pins, tests-first checkpoint, focused patch, baseline emitter and tests, proposal emitter and tests, both actual callers, full instrument controls and command plan. The truncated command-plan output was reread in full. Prior scoped orientation and round 2 evidence review remain applicable.

Independent standard-library byte/hash comparisons confirm all manifest entries, the supplied brief/report/source/plan pins, the unchanged baseline emitter, and identical baseline/proposal helper tests. The seven inherited files besides the emitter are byte-identical to the prior proposal: six Python files and COMPOSITION-MANIFEST.json. All eight proposal Python files parse as AST. These are static checks, not project imports or execution. No helper, control, test, SQL, process/resource/version probe, network, dependency, provider/account/spend, host, commit, publication or subdelegation action occurred. Original artifacts remain unchanged.

No blocking source finding was identified within this scope. The cleared behavior is narrow:

- ownership_emit.py::close_owned still returns a debt list and retains the original pid, phase, signal and error fields. The original signal debt is appended before enrichment. Each errno, message and strerror read then runs in its own BaseException guard. A failing errno getter does not prevent message/strerror collection; a failing string conversion does not prevent strerror collection or the remaining cleanup sequence.
- errno is the actual value only when its exact type is int, or null when absent. An inappropriate type leaves null and marks detail_collection_failed. There is no invented errno or conversion from an unrelated code. message and strerror each retain at most 512 characters, with separate message_truncated and strerror_truncated flags. A failed getter, conversion or unsuitable detail type marks detail_collection_failed without deleting the debt. This bounds retained text; it is not a hard-preemption guarantee for arbitrary code inside a getter or string conversion.
- The diff does not add a process operation, probe, poll, wait, delay or signal. The TERM/0.3-second wait and KILL/0.5-second wait order remains, as do both rounds of closing stdin/stdout/stderr. A successful wait does not clear a prior debt or remove the second signal attempt. ProcessLookupError handling and existing wait/channel debt records are unchanged.
- inert_fixture.py preserves the returned debt dictionaries in its existing diagnostic and sets failed on any nonempty list. Its 65,536-byte overall JSON cap and failure fallback remain unchanged; the field limits are characters, while that final cap is bytes. Added text has no ownership authority. registration_adapter.py's launch-registration/stop failure path uses the truth of the debt list, not an exact dictionary-key set, so the additional keys do not change its refusal decision. Both callers were read in full.
- The permission predicate remains byte-identical. It still requires child exit 0, all twelve admitted events, a valid nonfailed adapter terminal, Capture.cleaned=true, both guest terminal/closure observations, absent roots, no quarantine/unknown acquisition, the one intended supervisor group-probe fault, and empty fixture helper debts in a complete bounded diagnostic. The owner reconciliation remains in finally. Adding detail cannot turn the recorded child exit 83 or nonempty signal debt into a passing selection.

The six controls invoke the actual close_owned function. Their module imports the adjacent emitter after explicitly putting the test directory first on sys.path; the emitter has no top-level process operation. Every helper invocation is inside a patch of target.os.killpg. The Process and Pipe objects are inert; waits and closes append observations. Every test checks the full ordered trace: TERM, wait 0.3, all three closes, KILL, wait 0.5, all three closes, and final cached returncode 0. No real signal or process operation belongs to those test paths.

The baseline prediction is grounded in the first failing assertion, rather than an import/setup error or a later KeyError:

| Control | First charged baseline failure | New-source obligation |
|---|---|---|
| test_fixture_errno_survives_reap_and_every_cleanup_attempt | assertIn('errno', debt) | Preserve chosen fictional errno 77, original fields, actual short text and false flags despite successful reap |
| test_missing_errno_remains_null_without_invention | assertIn('errno', debt) | Explicit null errno and strerror; preserve message without invented details |
| test_failed_detail_collection_preserves_debt_and_later_attempts | assertIn('detail_collection_failed', debt) | Keep BrokenDetails debt, record failing errno getter and __str__, retain independently readable strerror and complete cleanup trace |
| test_message_and_strerror_are_bounded_with_explicit_flags | assertIn('message', debt) | Retain both exact 512-character prefixes with both truncation flags true |
| test_both_signal_failures_keep_their_distinct_details | assertIn('errno', debts[0]) | Retain separate TERM/KILL debts with distinct fictional errno values 71 and 72 |
| test_successful_cleanup_keeps_the_existing_empty_debt_result | None; expected PASS | Preserve the successful empty-debt result and full cleanup trace |

Static tracing supports six methods, five FAILs, zero ERRORs and one PASS against the old helper, followed by six PASSes against the new helper. Both remain UNRUN. Each of the first five baseline paths reaches an explicit missing-field assertion before indexing the absent field; the helper itself does not stringify BrokenDetails in the old source. The sixth is a positive unchanged-behavior control. This is a meaningful causal comparison of discarded diagnostic information, not proof that a live PermissionError is cured. The checkpoint names these exact six methods, the exact old emitter hash and the identical test hash. Its content matches both saved copies; this review verifies that recorded checkpoint relationship, not an independently witnessed wall-clock creation sequence.

The command plan accurately leaves helper_capture unselected, lists no product runs, and marks the helper checks UNRUN. Its one live permission control is a candidate for a later separate selection; it is not armed by source clearance. Before either helper command may run, root still needs a concrete reviewed binding that identifies:

1. The qualified existing bounded capture composition, exact source hashes, applicable prior qualification and any changed command-routing behavior. An ordinary quiet/load or registered-fixture branch cannot be assumed to capture arbitrary helper commands without review.
2. Each exact baseline/final argv already listed in the plan, cwd, interpreter/environment handling, and the correct adjacent old/new emitter plus identical helper-test pins. Their -I/-B and removal of PYTHONOPTIMIZE do not by themselves establish the remaining environment/capture contract.
3. Separate exclusive raw stdout/stderr, terminal metadata and owner/journal output paths; wall/output bounds; direct-child ownership, waiting, channel closure and cleanup/failure preservation. No helper result output paths or capture invocation are bound by the present plan.
4. Fresh pinned quiet evidence and a separate immediately preceding load measurement at or below 8 for the selected invocation, as required by the plan. Static review does not supply current host facts.
5. An admission predicate distinguishing the expected baseline child refusal from capture failure: baseline six methods/five charged missing-field failures/zero errors/one pass, ordinarily child exit 1; final six methods/zero failures/zero errors, child exit 0. Actual raw failure text must establish the charged assertions. Timeout, truncation, unexpected failure/error/count, denied execution or residual owner debt must stop the sequence without retry.

Root's exact written selection follows that independent capture review. Baseline/final observations must then be examined before considering one fresh, separately selected named permission diagnostic under the unchanged predicate. No automatic permission run, retry or cleanup redesign follows from this report. If new exception details remain inconclusive, the OS cause stays UNKNOWN. The historical second-guest SIGTERM PermissionError and overlapping cleanup facts retain the limits stated in round 2; the new source does not show that overlap caused the error, and nothing establishes that older Q failures had the same cause.

Adoption still owes affected shared-helper qualification: fresh clean, timeout, term_repeat, malformed, partial and permission controls; review of both fixture and adapter consumers; the unrun pure protocol matrix; and gated product setup 1, the exact five causal baseline failures and final 25. Historical preflight_repeat evidence transfers only after an explicit unchanged reachability/dependency/launch/predicate comparison. No historical qualification silently transfers to changed consumers. Successful inert helper checks alone would establish their diagnostic obligations, not custody, host policy, live permission behavior or product acceptance.

Verified SHA256 identities:

| Artifact | SHA256 |
|---|---|
| W/5245/BRIEF-round3.md | bb2dbe0d5fad23f4c6311717ed7dce90e1c11507ec35b8420b13374812c4483a |
| W/5245/round2/FINAL-TEXT.md | bb72fdb1bba0c8e1df38e67942fe39936ef57d31d64d8d4a32b5e6510751b40a |
| R/ROOT-BRIEF.md | bea37fa1a10dbaf0861eff040d76d5c50a5a18523452931a73566c55ac789995 |
| R/FINAL-TEXT.md | 221b3b17777e3cb63b5e573773e07f938e7ce6d6acab30644b3bcfc2db750b8e |
| R/SOURCE-MANIFEST.json | d16e00350ab53b2c83077f2537da008c440d0cbec451e821341114f8cebadbf8 |
| R/BEFORE-SOURCE-PINS.json | 41461722ec9c3a5c74ec0962c7ea15f0075b0c345f8f63d1488643cfad16f7e5 |
| R/TESTS-FIRST.json | 03cd0bd10b3dac30d443176744f7242120c610b5c0c42d1742758ea190a069b2 |
| R/SIGNAL-DETAIL.patch | e0f183d717104ac9ed933512da6f782d110bdf7d19cfe62ad4dd2a06336d39e3 |
| R/baseline/ownership_emit.py | 775398fc2d497c4078ae63955236e15b8075d3c2de49e8f330ccb4192f15e9f7 |
| R/baseline/helper_controls.py and P/helper_controls.py, identical | 001930ab1fda7e695d692c5f946a1fd793739a3764536e7e53bf747bb825b8fa |
| P/ownership_emit.py | 97dbae4980e21aa9aef3bc24d50b95ba1851b5cae07df59066affb769d9c276c |
| P/COMMAND-PLAN.json | a9f5765608bfbb2d0d52f2fbe33759ec836fa503bcfab808b2f75558507b6c78 |
| P/ownership_protocol.py, unchanged | adb0fb11799982ee8f75d566b40746b8a61e73a2debeeb7c7d63a160f5c41a3f |
| P/registration_adapter.py, unchanged | 4881a4cb7fcd260122151e4e3edd7f85671400e5118cb58f9d5af3145f3bcf8c |
| P/supervise.py, unchanged | 6d2e86043ff0405537ec4c819e47c33f3e4799805c6bb7f05cd2ce55165a3db9 |
| P/inert_guest.py, unchanged | ba163f764859fbb69b7b94231068e5d9304a1bfa7e4a29f2e7d1923daf9b571c |
| P/inert_fixture.py, unchanged | 726ac29059b8b9f9cc994131a316ceae2d1c2fb68220b1bd6560ee77e59c6081 |
| P/instrument_controls.py, unchanged | 67d2d7e6998bd9d7f240fa6e60726a0022ff9d0f5b376dfcaf359217fe36e7a0 |
| P/COMPOSITION-MANIFEST.json, unchanged | 639be8ab716b998e35b9a64929502eafc83c3b2fe767d20fb35481d095709cc2 |

Explicit stop: independent static source/test/plan recheck complete. The next step is the missing concrete helper-capture binding and its independent review. No execution selection, permission qualification, retry, cleanup operation or product acceptance is granted.
