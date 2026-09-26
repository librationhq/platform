### ledger: the OpenSSL hedge lifted, rebased onto main with the doors' points (maker 4602; doors 4589, 4590)

A checker change under ruling 64. This commit carries 491ae2d9 (maker 4585;
door 4589 SAFE, bypass door 4590 SAFE) onto main df55890c and applies the
doors' advisories as the hand read them in its docket line of 2026-09-26
05:41 IST.

Carried from 491ae2d9 unchanged: HEDGED emptied with its mechanism kept
(_hedge, rule 14); _OPENSSL removed; rule 14's self-check plants the lifted
hedge's two shapes in memory (mock.patch.dict on the one self-check method);
IDS_PINNED advanced to the id file's 212 lines; five rows AMBER -> GREEN
(L-S1, L-S3, L-S4, I-5, R-S8.egress); the header's dated correction; the
counts GREEN 54 -> 59, AMBER 60 -> 55.

The conflict (4590 A1), the G-J4-d row: main's text is kept whole, its stop
sentence and its third witness included; "its module is HEDGED" becomes "its
three tests were not in door 4579's recorded run (they landed after its tree
`e04556f5`)"; main's doubled "(no §2 artifact) (no §2 artifact)" is written
once; door 4579's report joins its evidence. The module's comment says
test_worker_seams has gained three tests since, not two.

The doors' points:
- 4589 A3, A4; 4590 A2: the fifteen rows that carried "Witnessed at CI's
  OpenSSL 3.0.13 ..." now read "The published verifier's OpenSSL path was
  witnessed at OpenSSL 3.0.13-0ubuntu3.15 - the runner image readme's
  package; no CI process prints it - on ubuntu 24.04 by door 4579's recorded
  run, under amd64 emulation on an arm64 host (a native run needs the sealed
  workflow to print the version)"; J-3 and J-4 join it to "Its witnesses
  drive the published verifier's OpenSSL path;".
- 4589 A6: I-11 and L-S8 say "AMBER because".
- 4590 A6: ceiling (e) gains a dated clause (HEDGED is empty since door
  4579's record; the mechanism stays for the next hedge class).
- 4590 A3: the header's correction gains the reconciling clause, copied from
  the hand's docket line (the hand's reading under SR-7, reversible by the
  founder).
- 4590 A4, A5; 4589 A7: carried by the register entry text in the maker's
  report (the eight rows rule 14 alone guarded; the HEDGED-pin unit
  withdrawn), for the landing to append.

Revert: git revert <this commit>.

(cherry picked from commit 62749fcc6aa7fceaec5db73265c5c9ff05e5bc02)
(cherry picked from commit be539caf7ba44b7b0689f9cdf15a716a927deabb)

### ledger: the hedge lift's second commit on the doors' points - four text points (maker 4602)

The second commit on claude/hedge-lift-4602, on the coordinator's message
after the maker's report disclosed four text points. Text only: no row
state moves and no instrument line changes (counts unchanged: GREEN 59,
AMBER 55, RED 68).

- L-S8 (4589 A6's wording): "(the production signer is G-I-6g)" stands
  once, in the sentence that carried it first; the clause reads "AMBER
  because no door could verify a real TSA."
- J-3 and J-4 (4589 A3): "Its witnesses drive the published verifier's
  OpenSSL path; that path was witnessed at OpenSSL 3.0.13-0ubuntu3.15 - ...",
  the rest unchanged.
- The header's reconciling clause (4590 A3): "those are residues named in
  every moved row, not a hedge on the witnesses" becomes "the emulation and
  the readme's version string are named in every moved row, the Python
  build, pip's resolution and CI's per-module lines in door 4579's report
  and the header's correction - residues, not a hedge on the witnesses",
  matching the hand's corrected docket line of 2026-09-26 05:41 IST.
- The header's correction (4589 A4; door 4579's could-not-verify): "CI's
  Python 3.12.14" becomes "Python 3.12.14 (the door's own build; its
  byte-equality with CI's tool-cache copy is in door 4579's
  could-not-verify)".

Revert: git revert <this commit>.

(cherry picked from commit 97bd762288ce63c2c7adaae087b0b242c8a3330f)
(cherry picked from commit d146bf0799840165ea928bd863c08862f419b4ca)

### ledger: the hedge lift's third commit, on the re-checks' A8, A9, A10 (maker 4602)

The third commit on claude/hedge-lift-4602, on the coordinator's message
after doors 4589 and 4590 re-checked 97bd7622 (both SAFE). Text only: no row
state moves and no instrument line changes (counts unchanged: GREEN 59,
AMBER 55, RED 68).

- 4589 A8: the header's reconciling clause says the hand recorded it "at
  05:41 IST and corrected at 05:55 IST in exchange/DOCKET-2026-09-26.md";
  the docket line's words were corrected in place at 05:55 IST, and the
  docket's 05:55 IST line records the correction.
- 4589 A10: the header's correction uses door 4579's words for the
  interpreter: "Python 3.12.14 (in door 4579's words "CI's own interpreter
  build": the actions/python-versions 3.12.14 tarball setup-python
  installs; its byte-equality with CI's tool-cache copy is in door 4579's
  could-not-verify)", in place of "the door's own build".
- 4589 A9, 4590 re-check A8: the ledger's header states no count of the
  rows rule 14 alone guarded, so nothing here changes; the register entry
  text in the maker's report now names nine rows, G-J4-d among them.

Revert: git revert <this commit>.

(cherry picked from commit 0f9182a5b9a9e8d7282f667a0d9314c9c0f568be)
(cherry picked from commit 410055cfed442876e08e877c7a953349bb8298d1)

### ledger: the OpenSSL hedge lifted on door 4579's record; HEDGED emptied; the ids pin advanced

The OpenSSL hedge lifts under rulings 64 and 89 (green CI; the ordinary door 4589 SAFE and the bypass door 4590 SAFE on 0f9182a5 (and on 491ae2d9 and 97bd7622 before it); the landed commits are the re-carry of those bytes onto main ce2ecb52 as be539caf, d146bf07 and 410055cf, whose instrument file is byte-identical to 0f9182a5's and whose ledger diff against main equals the doored diff apart from the regenerated counts block — verified by the hand from git before the cut; the register entry appended to exchange/CHECKER_CHANGES.md). The hedge: doors 4506 and 4510 could not verify the published verifier's OpenSSL path on CI's OpenSSL 3.0.x, so the ledger's header hedged every row whose witnesses sit in the instrument's HEDGED set (the living loop's loop-ends test, test_third_party_verifier, test_proof_verify, test_tsa_charter, test_worker_seams) 'until a door records one'. Door 4579 recorded one on 2026-09-26: ubuntu:24.04 (what ubuntu-latest resolves to, image 20260920.314.1), OpenSSL 3.0.13-0ubuntu3.15 (the runner readme's own string), Python 3.12.14, each hedged module green alone and the five together ('Ran 58 tests in 285.381s'), the verifier's CLI by hand GREEN — under amd64 emulation on an arm64 host (its A2), a residue named in every moved row; a native run needs the sealed workflow to print the version (the founder's act, the digest's item 3a). Maker 4585's commit, carried onto main by maker 4602 with the doors' points (two commits): HEDGED emptied with the mechanism kept; IDS_PINNED advanced; five rows moved AMBER → GREEN where the hedge was the only reason (L-S1, L-S3, L-S4, I-5, R-S8.egress; GREEN 54 → 59, AMBER 60 → 55, RED 68 unchanged), eleven hedged rows kept AMBER for their own reasons, L-S5 and G-J4-d text-only; the hedge sentence replaced by the record's; the header corrected by a dated line; the counts block regenerated by the module. door 4589's re-check found A3, A4 and A6 cured and its A8–A10 cured by the third commit; bypass door 4590 answered NO again on the rebased tip — 'the rule-14 class is now nine rows, not eight: G-J4-d has joined it' — and confirmed the third commit's instrument file byte-identical; both doors' reports carry three sections: the unit at 491ae2d9, the re-check at 97bd7622, the confirmation at 0f9182a5. Cost in the register.

The doored bytes are the landed bytes, measured at the cut (git rev-parse <commit>:<path>, the blob id of each file the unit's commits touch, at the last picked commit touching it, the generated map excepted): identical for 2 of 2 compared files between the picked commits and this landing's head; 0 generated file(s) not compared — regenerated at the landing head and checked byte-equal by tools/archmap.py --check.
- `exchange/CAPABILITY_LEDGER.md` — blob `19e6a5c0321e` at the maker commit `410055cf` (the last of the picked commits touching it), `19e6a5c0321e` at the landing head (identical)
- `packages/spine/tests/test_capability_ledger.py` — blob `09e3baac47f0` at the maker commit `be539caf` (the last of the picked commits touching it), `09e3baac47f0` at the landing head (identical)

The landing checker over this cut (evals/check_landing.py --base origin/main --head HEAD): check_landing: ✓ all five checks clean — exit 0 over ce2ecb52..775608d0, the commit as first made; it ran again, exit 0, over the amended commit that carries this sentence, before the push, which was gated on that exit status. The regenerated map at this base reads: 137 files** (`*.py` directly under the directory; 131 match `test*.py`, the glob `evals/statespec_shards.py` sweeps into the `spine-statespec` shards (a maker commit body that names other counts names them at the maker's own base).



🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01PuS3uYbJxNCrCLeJoAQQBE
