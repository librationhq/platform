# Q46 original once-only execution stop

2026-10-04. T2 fictional mechanical runner receipt, no native acceptance. Founder R246 FIRST authorized this exact Q46 operation; release 8611 bytes / cf5bcd24038684cb44121e6f740cb4dbe818442ed70b4192b6f82a634a6d727e. This report preserves only the tool result already observed. No transcript/session extraction.

## Exact invocation and terminal tool receipt

login=false; require_escalated requested upfront; yield_time_ms=1000. The tool accepted execution. No new guard refusal occurred.

```text
/usr/bin/env -i PATH=/usr/bin:/bin LC_ALL=C /opt/homebrew/Cellar/python@3.14/3.14.3_1/Frameworks/Python.framework/Versions/3.14/bin/python3.14 -I -S -B /Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/source/act1-store-contrasts-2026-10-04/operate.py --dispatch ACT1-STORE-CONTRASTS-R1-20261004
```

Returned exec_command chunk_id: 0d73c8. exit_code: 2. wall_time_seconds: 0.24740225. No session_id was returned. stdout is the following single JSON line plus its terminating newline; stderr was empty (the tool's output contains this stdout and no separate stderr stream).

```text
{"overall": "apparatus_error", "unrun": ["test_m1_clean", "test_m1_altered", "test_m2_clean", "test_m2_altered", "test_m3_clean", "test_m3_altered", "test_m4_clean", "test_m4_altered", "test_m6_clean", "test_m6_altered", "test_m7_clean", "test_m7_altered", "test_g3_clean", "test_g3_common_fault", "test_g3_comparator"], "original_exception": {"module": "builtins", "type": "ValueError", "message": "identity mismatch: /Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/source/act1-store-contrasts-2026-10-04/MANIFEST.json", "frames": [{"file": "/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/source/act1-store-contrasts-2026-10-04/operate.py", "function": "run", "line": 646}, {"file": "/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/source/act1-store-contrasts-2026-10-04/operate.py", "function": "checked", "line": 269}], "traceback": "Traceback (most recent call last):\n  File \"/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/source/act1-store-contrasts-2026-10-04/operate.py\", line 646, in run\n    packet=json.loads(checked(P/INPUTS[\"contrast_manifest\"][0],INPUTS[\"contrast_manifest\"][1:]))\n                      ~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/source/act1-store-contrasts-2026-10-04/operate.py\", line 269, in checked\n    raise ValueError(\"identity mismatch: \" + str(path))\nValueError: identity mismatch: /Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/source/act1-store-contrasts-2026-10-04/MANIFEST.json\n"}}
```

## Preflight versus actual controller outcome

The preflight independently verified the exact R246 reply; source/cleanup door identities; all 33 regular packet files / 869306 bytes against frozen commit 2d346c977; all 47 named INPUTS; direct CALLER_PIN list equality; prepared-file pins; original cached acquisition receipt/intent and four native/seven wheel identities. Exact private/public destinations were absent and lsof listener 55442 returned 1 with empty streams. The checker initially used a wrong acquisition intent filename, stopped before dispatch, then read and verified the controller's exact acquisition-intent.json path. No controller had executed at that point.

The actual once-only controller then reported ValueError identity mismatch at run:646 → checked:269 for MANIFEST.json. This is the original apparatus outcome, despite the preflight's actual byte-pin agreement. No diagnosis, correction or successful case is inferred by this runner.

Post-stop, both /private/tmp/libration-act1-store-contrasts-20261004-r1 and P/evidence/act1-store-contrasts-2026-10-04/attempt-r1 remained absent. In the frozen controller, this error occurs before ATTEMPT.mkdir and run_case. No case/container/DB/retirement/publication phase was reached. No RESULT file exists and no result-file pin is invented. All 15 literal selectors are UNRUN; discrimination, M3 equivalence and native contrast acceptance remain unproved. The native-resource slot is released.

Frozen source identities remain unchanged:

| File under source/act1-store-contrasts-2026-10-04 | Bytes | SHA256 |
|---|---:|---|
| operate.py | 67286 | 12ad8be36530b13378234953e487ce46f674971e2c4e25fc016e0cb1096d3489 |
| case_caller.py | 61279 | b15a2714a5d34cf73620b7026858f40b40796b8c7272461198f818fa4ecc17ac |
| MANIFEST.json | 32588 | ae7aec039904604b761b73b7fb0e5a1df8f9f0a8daa578b492aafa8754286553 |

P is the continuation exchange/session-prepared-2026-09-25 directory. Exactly one controller command ran; no retry, alternate, source mutation, acquisition, SQL, manual cleanup, provider/paid/person/real-account/existing-database action occurred. Sole new write is this authorized ordinary receipt. Root/different checker owns diagnosis and result adjudication; root owns backup. No GREEN promotion or broader grant follows.

## Stream-field clarification

The exec tool exposes combined output, without a separate stderr field. No stderr text was observed; the earlier empty-stderr statement means that observation, rather than a separately measured stream. The stdout block is already correctly encoded and unchanged. No correction to command, original exception, exit, UNRUN list or custody facts is required.
