# DL1 attribution replay — maker handback

## Result and role

T0 ordinary local commit custody, off activation cliff. D acted as new integration custodian under briefs/CODEX-DL1-ATTRIBUTION-REPLAY-MAKER-2026-10-04.md (4158 bytes; SHA256 b9f2a1e3e41b5e8d2b40a1da9a96b38cdb0af1a764b8db67e1d6a569aac52f6d). This is a completed reviewable custody operation, not an independent verdict. Root and a different checker must inspect the actual commit and trailers.

The single normal local commit is **216690c9d819982aadf7f20d052512c242ffe7c2**, on `codex/dl1-attribution-20261004`. Its parent is **9f281a1aa1f772477c9db5a9b3917b7c89bd40c3** and tree is **fd3765c794471b03e6badf83ee1d4a4bace596a0**. This equals the original candidate tree exactly. The original `codex/dl1-integration-20261003` still points to **c9a586b03bb91fbf0450c3c397dac97232c0aa78**. Every predecessor is unchanged. No old branch or commit was amended, reset, rebased, deleted or forced.

The new message explains the replay and missing-session/attribution repair, names the original commit, exact parent and tree, and identifies the delegated new custodian. It preserves original provenance by reference without claiming original authorship. Native `git interpret-trailers --parse` recognizes all four contiguous keys: `Landing-Basis`, `Codex-Session`, `Co-authored-by`, `Source-Commit`. Their values equal the controlling charge, including its actual pinned task and established generic public Codex attribution. The `git show -s --format=%B HEAD` output is 1268 bytes, SHA256 f37da36053de502d07482f86548c6de76873d50d3371045bd67d399005e98ea4. Identity values are not copied into this report.

## Actual operation and verification

Initial assertions established the expected old HEAD, branch and tree; clean status/index/working files; exact eleven candidate pins; and absence of the proposed branch. The native `show-ref --verify --quiet` absence check returned **1**, as expected. Every other native Git invocation returned **0**. Scoped escalation approved the actual branch/replay/commit operation; no automatic-review rejection, conflict, native error or warning occurred.

The mutation sequence was exactly:

1. `git switch -c codex/dl1-attribution-20261004 9f281a1aa1f772477c9db5a9b3917b7c89bd40c3`
2. `git cherry-pick --no-commit c9a586b03bb91fbf0450c3c397dac97232c0aa78`
3. `git write-tree`, asserting the exact accepted tree before commit; working-versus-index diff was empty.
4. `git commit --file=-`, supplying the charge-compliant literal message through stdin. The normal commit reported nine files and 1200 insertions: seven additions and two modifications.

Normal configured Git identity, hooks and signing were preserved, with no bypass or override. The commit's successful native exit is observed; this report makes no separate claim about the execution of any particular configured hook or signing mechanism.

Read-only native commands actually used before or after the mutation were `rev-parse HEAD`, `rev-parse HEAD^`, `rev-parse HEAD^{tree}`, `symbolic-ref --short HEAD`, `rev-parse refs/heads/codex/dl1-integration-20261003`, `status --porcelain=v1 --untracked-files=all`, `diff --cached --name-only`, `diff --name-only`, `show-ref --verify --quiet refs/heads/codex/dl1-attribution-20261004`, and `diff --name-only <parent> <old>`. Final checks also used `show -s --format=%B HEAD`, `interpret-trailers --parse` with that message on stdin, `rev-list <old>^` and `rev-list <new>^`, `diff --name-status <parent> <old/new>`, `show <old/new>:<exact candidate path>`, `show :<exact candidate path>`, `ls-tree -r -z <old/new/fixed-main> -- <exact44 paths>`, and `ls-files --stage -z`. Placeholder operands here denote the exact pinned commits and closed path sets named in this report; no broader tree-content search occurred.

Native Git ran with no-lazy-fetch, empty allowed-protocol list, no replace objects, optional locks disabled, and terminal prompting disabled. Inert Python orchestration used `-I -S -B`; it did not import product or execute tests. Initial, mutation and final orchestration exits were 0. The final postcheck reproduced:

- New parent and tree exactly as above; original branch unchanged.
- Byte-identical old/new nine-path name/status delta and identical predecessor `rev-list` output.
- Empty final status, cached diff and working diff.
- All eleven HEAD/index/working files byte-equal to the preserved original candidate.
- Complete NUL-delimited index metadata: 174889 bytes; SHA256 96597351540f1e90a8366b93b560152a67a2d947455dacbdfe37037f11fb55ec.
- All 44 previously frozen held-reader tree-object entries exactly equal at old, new and fixed-main commits. This compares mode/type/object/path metadata only. Its native metadata serialization is SHA256 8f97fefc43cdae833049cbf79a730279bc663560a50df08e6af1e271ef3bccbf. No held body was opened or hashed.

## Exact preserved candidate identities

The first nine rows are the replayed record delta; the last two sources were already present in the unchanged parent. All rows were checked against original HEAD, new HEAD, index and working bytes.

| Candidate-relative path | Bytes | SHA256 |
| --- | ---: | --- |
| evidence/doors/dl1-delivery-matrix-2026-10-01/DOOR-4746-delta-c3e62e5c.md | 17769 | 372fffd39239939ee950b3ae6cf4bfa55fdda24259084ec6a6b8a68981f9c2c4 |
| evidence/doors/dl1-delivery-matrix-2026-10-01/DOOR-4746-recheck.md | 15236 | c54ac2f8fc0c015930e2b33f443552b1980ab3f8313665fde212fb961cd67bea |
| evidence/doors/dl1-delivery-matrix-2026-10-01/DOOR-4746.md | 29964 | 4fc1216eeb6f5fc8a9003475c4956264a92775c2245d400cd95851ac1b97526b |
| evidence/makers/dl1-delivery-matrix-2026-10-01/INTEGRATION.md | 6188 | cc5f4b3fc6949f1ac92231c3357ba2b17cc1e2b4e7aaaf51672f5998acd0c2b5 |
| evidence/makers/dl1-delivery-matrix-2026-10-01/MAKER-4733-followup.md | 12117 | cc64517957e7348b05cb33f3d422afc8f9ebd243b4ffb086df786963ae189e4f |
| evidence/makers/dl1-delivery-matrix-2026-10-01/MAKER-4733.md | 22851 | a7c5ee3261aa2ecf380e615d431a0a8c9993ccfcacea7251dc2f8bdf646a16b1 |
| evidence/makers/dl1-delivery-matrix-2026-10-01/MAKER-4794.md | 18316 | 451113559e0a6343497deb66997effa3dda209553792e1a2d77c2288fc407073 |
| exchange/CHECKER_CHANGES.md | 188774 | c955c03e1b4e63e9f2c5bb1512b4ee6af88d38dff9af8fac8b5a2e7ef1887f9b |
| session/HANDOFF_LOG.md | 133948 | 18a068625422f01f69ab9ff3c2b71421448aa245f168e27362100fc9fece3794 |
| packages/spine/tests/delivery_receipt_model.py | 5923 | e9a046e450cc174262b6880b1d840929b84a67c4652f43c5aaa4e720e4149bff |
| packages/spine/tests/test_delivery_receipt_matrix.py | 51143 | 9894057e978d4623f34337d9b4cc93af08bc364fddd97d6d53c53a95675ecd52 |

## Retained limits and next action

No product, test or historical record bytes were edited. No `check_landing`, test, full gate, product import, resource query or start, package acquisition, network, fetch, push, PR or main operation ran. Prior runtime evidence remains at its actual source scope; identical bytes do not constitute a new gate execution or acceptance. The continuation index was not touched; this named handback is its sole new write from this assignment.

Next: different custody/trailer review and root exact-candidate qualification. Full unchanged local gates remain unrun, and normal CI/landing obligations remain. The conditional full-oracle resource proposal in investigations/CODEX-DL1-REMAINING-GATE-QUALIFICATION-2026-10-04.md (21437 bytes; SHA256 7d276d5609b1b34cb710752faaec948c92cac6603b3b9c98823a08a775971b8f) still requires its reserved-scope disposition. Q47–49 remain pending and Q50 remains an unasked draft under this charge; no additional release is inferred. Explicit stop: custody source is frozen for different review; no next firing is armed here.
