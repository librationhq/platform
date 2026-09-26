### fix: the head check says which field missed, in both verifiers; test_walk_join stops its container (door 4549 A4, A8)

1. The pinned-head check (D-141) in verifier/verify_libration_export.py
   and packages/spine/proof/verify.py compares the bundle's last event's
   seq and row_hash with the pin. Its one sentence for every miss read,
   on a rewritten head, "the chain head is seq 44, not the pinned head
   seq 44 — a trailing card may have been deleted after export" (door
   4549's capture; maker 4548's open concern 1). It now says which field
   missed, in the same words in both verifiers:
   - seq below the pin: "short of the pinned head seq P — the events
     after seq S are missing (a dropped tail)";
   - seq above the pin: "past the pinned head seq P — the bundle runs
     beyond the pinned head";
   - seq equal, row_hash different: "the pinned seq, but its row_hash is
     not the pinned row_hash — the chain at seq P is not the pinned chain
     (a rewritten head)";
   - seq not an integer: "not the pinned head seq P (not an integer)";
     ordered comparison is never attempted on it, so a bundle whose
     every seq is a string stays one RED line as before.
   What is refused is unchanged (refused iff seq != pin or row_hash !=
   pin's), and so are the [truncation] class and failed_layer.
   Red first: the new test_third_party_verifier witness
   test_a_MISSED_head_is_SAID_as_what_was_COMPARED_in_both_verifiers
   failed 4 of 4 subtests on the base verifiers and passes on these; with
   the integer guard removed it fails on the string-seq case alone (the
   CLI's TypeError).
2. test_walk_join's tearDownClass calls db_util.stop_db(), as the other
   modules' do. Measured alone with SPINE_TEST_WORKER=4595: before, 1
   container left (spine-intake-test-pg-4595, Up 18 seconds); after, 0.

(cherry picked from commit b9c6381a2bf04e3bf4c46e67990fe56b18e37d44)

### fix: door 4607's A2, A3, A5 — the same-seq words say what the row_hash measures; the in-tree pin guard; test_third_party_verifier stops its container

Second commit on the head-words unit (b9c6381a), for three of door
4607's advisories (SAFE on b9c6381a, no blocking finding):

- A2: a head at the pinned seq with another row_hash is said, in both
  verifiers, as "the chain head is seq P, the pinned seq, but its
  row_hash is not the pinned row_hash — the head, or an earlier event
  with the chain re-derived after it, was rewritten". The door probed an
  earlier event rewritten with the chain re-derived: b9c6381a called it
  "(a rewritten head)". "(a dropped tail)" is unchanged.
- A3: the in-tree verifier handed a pin whose seq is not an integer
  (outside its contract; no caller passes one) raised TypeError where
  main refused it as truncation. One guard (the pin's type beside the
  bundle's) restores the truncation refusal, said as "not the pinned
  head seq '3' (not an integer)"; one assertion in the witness holds it.
- A5: test_third_party_verifier's tearDownClass calls db_util.stop_db().
  Measured alone with SPINE_TEST_WORKER=4595: before, 1 container left
  (spine-intake-test-pg-4595, Up 28 seconds); after, 0.

Red first: the witness on b9c6381a's verifiers failed the rewritten-head
subtest on its words and errored on the in-tree pin (TypeError); green on
these.

(cherry picked from commit b66c96e7ddf11fd00faf23a9b84f0250f041642a)

### fix: the head check says which field missed, in both verifiers; test_walk_join stops its container

Two small owed units land under ruling 89 (green CI; one non-builder review: door 4607, SAFE on b9c6381a — its A2, A3 and A5 are met by the maker's second commit b66c96e7, confirmed by the door (the 72-case grid the same in both verifiers; the non-integer pin refused in the in-tree verifier as on main; the container count 0); its A9 (the published verifier's function, called directly with a non-integer pin the command line cannot produce, still raises where main refused) and A4 (other verdicts print the raw seq) are recorded as owed). (1) packages/spine/tests/test_walk_join.py (+1): tearDownClass stops the container start_db opened, which door 4549 found left behind; the maker measured one container named for its worker before, none after. (2) The head check's refusal words in the published verifier (verifier/verify_libration_export.py, +20/−6 then +3/−2) and the in-tree one (packages/spine/proof/verify.py, +19/−6 then +6/−5): door 4549's capture read 'the chain head is seq 44, not the pinned head seq 44 — a trailing card may have been deleted after export' for a rewritten head — a seq unequal to itself, a deletion blamed. The words now name the field that missed: a dropped tail (the last seq short of the pin) or a row hash at the pinned seq that is not the pinned one (the head, or an earlier event with the chain re-derived after it, was rewritten — door 4607 A2), the same words in both verifiers; the in-tree verifier keeps refusing a non-int pin seq as main did (door 4607 A3); test_third_party_verifier's own container is stopped too (door 4607 A5); what is refused is unchanged — the maker: 'both verifiers refuse exactly as before'. The witness (packages/spine/tests/test_third_party_verifier.py, +73/−1 then +17/−6) asserts both verifiers' words per case, red first on the base's bytes ('FAILED (failures=4)'), green on the tip; test_third_party_verifier, test_proof_verify and journey 5 in one process 'Ran 37 tests' OK. Cost in the register.

The doored bytes are the landed bytes, measured at the cut (git rev-parse <commit>:<path>, the blob id of each file the unit's commits touch, at the last picked commit touching it, the generated map excepted): identical for 4 of 4 compared files between the picked commits and this landing's head; 0 generated file(s) not compared — regenerated at the landing head and checked byte-equal by tools/archmap.py --check.
- `packages/spine/proof/verify.py` — blob `dec1e5a87231` at the maker commit `b66c96e7` (the last of the picked commits touching it), `dec1e5a87231` at the landing head (identical)
- `packages/spine/tests/test_third_party_verifier.py` — blob `75a50aa1528c` at the maker commit `b66c96e7` (the last of the picked commits touching it), `75a50aa1528c` at the landing head (identical)
- `packages/spine/tests/test_walk_join.py` — blob `d78de4a58f46` at the maker commit `b9c6381a` (the last of the picked commits touching it), `d78de4a58f46` at the landing head (identical)
- `verifier/verify_libration_export.py` — blob `0691b96c4560` at the maker commit `b66c96e7` (the last of the picked commits touching it), `0691b96c4560` at the landing head (identical)

The landing checker over this cut (evals/check_landing.py --base origin/main --head HEAD): check_landing: ✓ all five checks clean — exit 0 over b88d604a..9b79dac7, the commit as first made; it ran again, exit 0, over the amended commit that carries this sentence, before the push, which was gated on that exit status.



🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01PuS3uYbJxNCrCLeJoAQQBE
