# MAKER REPORT 4434: item 1's door advisories, cured on `claude/item1-on-main-4427`

Maker: worker 4434, Claude Opus 5.5. Container `spine-intake-test-pg-4434`, port 9935
(`5501 + 4434`, `packages/spine/tests/db_util.py:24-26`). Branch
`claude/item1-on-main-4427`, worktree
`/Users/deepankerseth/Work/.libration-platform-worktrees/item1-4427`. This is one
follow-up commit on `ec9fb0118958b0cfdf64e320fbd00b1f9c9b2bff` (item 1 = F-010 (A)).
It cures the advisories that door 4428 raised (verdict SAFE, A1–A9). I made the change
and judge none of it. The same door re-checks it.

Before I started, `git status` showed one modified path: the 7-line post-push addendum to
`MAKER-REPORT-4427.md`. It is not in any commit. I left it as I found it and did not
stage it.

## 1. Per advisory: what I did, and where

Line numbers are for this commit's tree.

### A1: the landing-record sentence (no code)

**For the landing record:** the ruling names `route.resolved`, but the build also seals
the routed leaf and its run into `route.exception`, in both exception branches of
`route_card` (the elevated refusal at `packages/spine/route/apply.py:348-358` and the
unresolved route at `:406-415`, beside the Assignment branch at `:371-402`). This goes
beyond the ruling's words ("into `route.resolved`'s payload") but is faithful to its
purpose. It is what lets an excepted or elevated card that a named human then placed
attest on the machine's leaf. This commit adds the end-to-end witness for the elevated
road (A6 i).

### A2: the ratification read gets its guard, and its witness

- **The guard, placed where the door said.** The door's `verification.py:259` is now
  `packages/spine/verification.py:272`. It reads `if found is None:`, which was
  `if found is None or not found[0]:`. The fallback now runs only when there is **no
  ratification row**. A comment at `:266-270` records the old test and why it changed.
  A ratification row whose leaf is null or empty no longer falls through to the
  machine's leaf. The ratification read itself has **no** `IS NOT NULL` filter. That
  filter is the fix the door warned against (it would resurrect an older, superseded
  human leaf).
- **Its own refusal sentence, at `:310-318`** (`elif not found[0]:`). With the fix
  alone, a leafless ratification would have reached the pre-arc sentence at `:319`.
  That sentence says the card "was routed before routing sealed the leaf", which the
  door's §2(a)(iii) calls wrong for this row. The fix already refuses the row; the new
  branch changes only which words the refusal carries. The new sentence names the
  leafless ratification, says it is refused and never skipped, and says `ratify` refuses
  an issue class with no visible character (`triage/ratify.py:181-184`).
- **Docstrings kept true.** The module docstring's read-order paragraph is at
  `:123-130`, covering A2 and A5. The refusal list in `attest_verification`'s docstring
  is at `:196-199`.
- **The witness:** `test_a_LEAFLESS_ratification_is_REFUSED_never_SKIPPED`
  (`packages/spine/tests/test_verification.py:810`). It uses a machine-routed card
  (`route_card` with a run, then the real road to `work_done`). Its docstring and body
  show the exact row:

      claim.reratified {"issue_class": null, "entities": ["asset-opener-aspen-w"],
                        "urgency": "urgent", "safety_adjacent": false,
                        "ratification_reason": "…",
                        "_actor": {"type": "human", "ref": HANDLE},
                        "supersedes_seq": null}

  It drives two shapes. Shape (i) is the door's: that row over the routed leaf. Shape
  (ii) adds an older `claim.ratified` carrying `condition.security_hardware`. Both must
  be refused, and nothing may be written (`_refused` compares the tuple and the chain
  before and after). The refusal must carry "newest ratification names no issue class"
  and must not carry "routed before routing sealed". Each shape is attempted so that its
  regression would succeed: (i) with the override reason the machine's ride-back leaf
  needs, and (ii) without one, which the floor leaf does not need.
- **The brief contradicted itself on A2, and I followed the door.** The brief describes
  the witness as "a ratification row whose leaf is null must not win over a routed leaf
  **and must not block the fallback**". Its second half describes the tip before this
  commit, where `not found[0]` sent a null leaf on to the fallback. It cannot hold
  together with the fix named in the same sentence (`if found is None:`). Under that
  fix, a leafless ratification row **does** stop the fallback. The door's own §2(a)
  witness is "a leafless `claim.reratified` inserted directly on a machine-routed card
  must be refused and must write nothing". I built that fix and that witness. The first
  half of the brief's wording holds: the null leaf never wins, because it is never
  attested, and the routed leaf is not attested in its place. If the other reading was
  meant (the fallback runs past a leafless ratification), that is the behaviour before
  this commit, and the A2 hunks at `verification.py:266-272` and `:310-318` are what to
  revert.

### A3: the `class_selected` pointer (no code)

**For the landing record:** `verification.class_selected` does not copy
`issue_class_run`, which stays sealed once, in the routing seal. The optional `leaf_seq`
pointer (the chain `seq` of the seal that answered) was **not** added. Nothing was
documented in `verifier/EXPORT_FORMAT.md` either. `leaf_source` is what records the class
as machine-selected. Whether to add `leaf_seq`, and the headline's wording for the
machine case, is left to the founder.

### A4: attestation does not read `ai_runs`, now witnessed

I strengthened the pre-arc witness in place (lines added; the docstring's closing line
was re-closed). `test_a_PRE_ARC_routing_seal_carries_NO_leaf_and_is_still_REFUSED`
(`test_verification.py:712`) now seals the card's own U2 run through the real writer,
`understand/runs.py::record_step`, with the release from
`understand/taxonomy.py::load_release` (`:744-750`). The run names
`condition.security_hardware`, a leaf the map verifies at the **floor**. The witness
asserts the run row exists in `spine.ai_runs` with that leaf (`:751-755`). It still
requires the same refusal. An act that read `ai_runs` would attest this card outright,
with no override owed. The docstring addition is at `:725-729`.

### A5: `"machine"` is derived from the seal

I picked the reading that keeps every existing test's story true: **a run present in
the seal means machine; a routed leaf whose seal names no run is refused.** The fallback
now selects `payload->>'issue_class_run'` beside the leaf
(`verification.py:285-286`). The guard at `:300-308` refuses when the answering seal's
run is null or empty. `leaf_source = "machine"` (`:309`) is reached only past that
guard. The comment at `:293-299` explains why. The one production caller that passes no
run, `worker.py::_route_ratified`, routes only cards that carry a ratification
(`worker.py:875-883`), and that ratification answers the first read. So no existing
story changes:

- MR, EO and the new A6 witnesses carry runs and read `machine`.
- RW and the other ratified cards read `ratified`.
- PA and the no-leaf test are still refused by the pre-arc sentence.

The witness is `test_a_ROUTED_leaf_whose_seal_names_NO_RUN_is_REFUSED_not_MACHINE`
(`test_verification.py:872`). It routes an unratified card with the real `route_card`
and no run, which is the legacy shape `_route_ratified` produces. It asserts the seal is
`("access.entrance", None)`, walks the card to `work_done`, and requires the refusal
with the override reason given (so the old inference would have attested it). Nothing
may be written. MR (`:596`) is the other half: a run present is `machine`.

### A6: three edge witnesses

- **(i) Elevated refusal, then override, then attest, end to end:**
  `test_an_ELEVATED_refusal_then_OVERRIDE_attests_on_the_REFUSED_leaf` (`:899`).
  1. An elevated report goes on a `triaged` card.
  2. The real `route_card` produces the elevated `route.exception`. The witness asserts
     `implicated_scope_basis == "presumed_from_resolved_chain"`, the leaf, the run, and
     a non-empty scope.
  3. The real `override` places the card, and the real road takes it to `work_done`.
  4. The attestation must reach `verified_resolved` with leaf `access.entrance`,
     `leaf_source` `machine`, and `override.old` `reporter_ride_back`.
  5. No seat in the presumed scope may appear in either `verification.*` seal.
- **(ii) Newest first among several routing seals:**
  `test_a_RE_ROUTED_card_attests_on_its_NEWEST_routed_leaf` (`:953`).
  1. The card is routed on `access.entrance`, which maps to `reporter_ride_back`.
  2. It is rewound by hand to `triaged`. `reopen_verdict_error` has no performer at this
     tip: `worker.py:818-821` says so. A grep of `packages/`, `scripts/` and `tools/`
     outside tests finds the name only in `statespec/model.py` (the action and its
     `REFINEMENT` row) and in that `worker.py` comment.
  3. It is routed again on `access.vertical_transport`, which maps to `affected_sample`.
  4. The seal must carry the newer leaf, and `override.old` must be `affected_sample`.
- **(iii) A JSON-null `issue_class` is absent:**
  `test_a_JSON_NULL_leaf_in_a_routing_seal_is_ABSENT_not_a_leaf` (`:990`).
  1. After the real routing and walk, a newer `route.resolved` is staged directly. It is
     the live payload with `"issue_class": null`.
  2. The witness first asserts that the two spellings disagree on exactly that row:
     `payload ? 'issue_class'` is true and `payload->>'issue_class' IS NULL` is true.
  3. It then requires the attestation to read the older, real leaf.

### A7: stale docs

- `packages/spine/api/console_api.py:3129-3138`: the leaf is read as the newest
  ratification's, or only when there is none, the newest routing seal's. The
  `class_selected` field list now includes `leaf_source`.
- `console_api.py:3151-3155`: "`unknown` or an unratified leaf" is replaced by the
  refusals the store now makes: `unknown`, or a leaf it cannot attribute (a newest
  ratification naming none; or, with no ratification, no routed leaf, or a routed leaf
  whose seal names no run).
- `test_verification.py:28-36`: item 4 of the module docstring now describes the read
  order. The old words are kept struck through, in the file's own style.
- The test at `:483` is renamed from
  `test_UNKNOWN_cannot_inherit_a_class_and_neither_can_an_UNRATIFIED_card` to
  `test_UNKNOWN_cannot_inherit_a_class_and_neither_can_a_card_with_NO_LEAF`. Its body is
  unchanged.
- **One more, not in the door's list:** the H4 witness's comment at
  `test_verification.py:557-560` quoted the retired refusal "no ratified issue class". It
  now gives the current sentence, with the old words struck through.

### A8: attribution

The comment at `verification.py:353-362` was `:314-318`. It now reads "F-010 (A),
selected by the founder; the reasoning is the recommendation's" and cites the record
(`FORKS.md`, F-010: its Recommendation, then its Ruling), per `3_Engineering.md:515`. The
imputed "The founder's weight was never on…" is removed. The comment's meaning of
`"machine"` now matches A5: no ratification is on the chain, and the routing seal names
the run.

### A9 (not in this brief)

The Landing-Basis record lives on a work branch, not on `main`. That is a matter for the
landing, not a code change. I did nothing about it.

## 2. Files changed

These come from `git diff --numstat` against `ec9fb011`, `wc -l`, and `shasum -a 256`
(first 16 hex digits):

| path | + | − | lines | sha256/16 |
|---|---|---|---|---|
| `packages/spine/verification.py` | 54 | 13 | 403 | `3576271d439403a0` |
| `packages/spine/api/console_api.py` | 14 | 10 | 3182 | `35ccec6f13f3b7f1` |
| `packages/spine/tests/test_verification.py` | 260 | 6 | 1028 | `9e1e7388cb4c6ebc` |
| **total (code)** | **328** | **29** | | |

- This report is the fourth path in the commit. It cannot carry its own digest.
- Untouched: `route/apply.py` (sha256/16 still `37fda8fee22207f1`), `walk.py`,
  `understand/pipeline.py`, `test_route.py` and `test_walk_front.py`.
- None of the four paths is in `SEALED` (`tools/session.py:108-121`), and none is under
  `db/`.
- Test count in `test_verification`: 14 → 19. There are five new tests; PA was
  strengthened in place, and one test was renamed. The six lines removed from the test
  file are:
  - two lines of docstring item 4;
  - the old test name;
  - two lines of the H4 comment;
  - PA's docstring closing line, re-closed below the new paragraph.

## 3. Commands, with their verbatim result lines

The interpreter was `python3 -V` → `Python 3.14.3`, with psycopg `3.3.4`. Every test ran
from the worktree root, one module per process, as
`PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4434 python3 -m unittest -v
packages.spine.tests.<module>`. Logs are in my scratchpad and are not committed.

    $ docker ps -a --filter name=spine-intake-test-pg-4434        (before)
    CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES

**First pass, on the final bytes:**

    test_route         Ran 29 tests in 46.993s    OK   (rc=0)
    test_walk_front    Ran 5 tests in 16.747s     OK   (rc=0)
    test_verification  Ran 19 tests in 17.561s    OK   (rc=0)

**Mutation checks (my own addition, not requested).** Each run applied one mutation, ran
one witness with `-k`, and restored the file from a backup. After each restore, the
file's sha256 was compared with the one taken before the mutation. Each run is
`python3 <scratchpad>/mutate.py <name>`, which runs
`python3 -m unittest -v packages.spine.tests.test_verification -k <pattern>` under the
same environment. The driver lives in my scratchpad and is not committed.

| mutation | witness | verbatim result | why it went red |
|---|---|---|---|
| M1: `if found is None or not found[0]:` restored | `-k LEAFLESS` | `Ran 1 test in 15.679s` / `FAILED (failures=2)` | (i) `ValueError not raised`; (ii) WEAKENING sentence, not the leafless one |
| M2: `IS NOT NULL` added to the ratification read | `-k LEAFLESS` | `Ran 1 test in 15.717s` / `FAILED (failures=2)` | both shapes `ValueError not raised` |
| M3: the A5 guard disabled (`machine` inferred) | `-k NO_RUN` | `Ran 1 test in 16.386s` / `FAILED (failures=1)` | `ValueError not raised` |
| M4: a third source reading `ai_runs`' u2 leaf | `-k PRE_ARC` | `Ran 1 test in 16.140s` / `FAILED (failures=1)` | `ValueError not raised` |
| M5: fallback ordered `ASC` | `-k RE_ROUTED` | `Ran 1 test in 15.864s` / `FAILED (failures=1)` | `('access.entrance', 'reporter_ride_back') != ('access.vertical_transport', 'affected_sample')` |
| M6: `payload ? 'issue_class'` for `->> IS NOT NULL` | `-k JSON_NULL` | `Ran 1 test in 16.172s` / `FAILED (errors=1)` | the pre-arc refusal raised |
| M7: the elevated branch seals no leaf/run (`apply.py`) | `-k ELEVATED` | `Ran 1 test in 16.046s` / `FAILED (errors=1)` | `KeyError: 'issue_class'` at the seal check |
| M8: fallback reads `route.resolved` only | `-k ELEVATED` | `Ran 1 test in 16.508s` / `FAILED (errors=1)` | the pre-arc refusal raised at attestation |

The restore line printed after every run was `restored verification.py 3576271d439403a0`,
or for M7, `restored apply.py 37fda8fee22207f1`.

**Final pass, in the brief's order, after the mutations, on the same bytes (digests as in
§2):**

    test_route         Ran 29 tests in 47.226s    OK   (rc=0)
    test_walk_front    Ran 5 tests in 17.137s     OK   (rc=0)
    test_verification  Ran 19 tests in 17.574s    OK   (rc=0)
    $ docker ps -a --filter name=spine-intake-test-pg-4434
    CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES
    test_living_loop   Ran 18 tests in 25.855s    OK   (rc=0)
    $ docker ps -a --filter name=spine-intake-test-pg-4434
    CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES

- In the three final item logs, 0 test lines have a status other than `ok`.
- The `test_living_loop` log has 18 `ok` markers and no skips. `ResourceWarning` appears
  on 4 of its lines; these are not failures.
- `test_route` and `test_walk_front` are unchanged files. They ran because the brief
  names them.

**The container.** After every run it was already gone: each module's own teardown
removed it, as the header-only `docker ps` output shows. I did not need
`docker rm -f -v` and did not run it. I touched no other container.

**The worktree.** After the runs, `git status --porcelain --ignored
--untracked-files=all` showed:

- 80 ignored (`!!`) lines;
- 4 modified paths: the three code files and the 4427 report's addendum;
- 1 untracked path: this report.

The door's count was 81, which is these 80 plus its one modified path. The runs wrote no
bytecode.

## 4. What I did NOT do, and why

- **No behaviour change outside A2 and A5.** A2's guard now refuses a leafless
  ratification instead of reading past it. A5's guard refuses a routed leaf whose seal
  names no run, instead of labelling it `machine`. Everything else is tests, comments,
  and docstrings.
- **I did not touch** `understand/pipeline.py` (no advisory needs it), `route/apply.py`,
  `walk.py`, `test_route.py` or `test_walk_front.py`.
- **I did not add `leaf_seq`** (A3, optional) and did not edit
  `verifier/EXPORT_FORMAT.md`.
- **I fixed only the attribution A8 names.** Other founder-attributed phrases in the
  touched files, such as "his ruling 22" in `test_verification.py`, were not named by the
  door. I did not assess them.
- **I weakened, skipped and deleted no test.** One test was renamed and PA was
  strengthened; both are listed in §2.
- **I ran no module beyond the four,** and no Python 3.12 leg. CI pins 3.12, so this is
  not a CI green. I did not run the oracle, `scripts/land.sh`, `crucible/boot.sh`,
  `test_fictional_register.py`, `evals/run_evals.py` or `evals/statespec_shards.py`.
- **I added no migration, edited no sealed file, opened no walled path,** and wrote
  nothing under `…/libration-campaign/`.
- **I did not stage or commit `MAKER-REPORT-4427.md`'s on-disk addendum.**
- **I opened no PR and did not merge.** I did not push to `main`, force-push or rebase.
  This is one commit on `claude/item1-on-main-4427`.
- **I made no judgment of the change.** Maker is not checker; door 4428 re-checks.
- **The trailer's record:** as MAKER-REPORT-4427 §8 and the door's A9 say,
  `exchange/RULINGS_2026-09-24.md` is not on `origin/main`. I carry the trailer verbatim
  as the brief gave it.

## 5. Revert

The single commit sits directly on `ec9fb0118958b0cfdf64e320fbd00b1f9c9b2bff`:

    git revert --no-edit <this commit>        # or, code only:
    git checkout ec9fb0118958b0cfdf64e320fbd00b1f9c9b2bff -- packages/spine/verification.py packages/spine/api/console_api.py packages/spine/tests/test_verification.py

## 6. The branch sha pushed

A commit cannot contain its own sha, so this committed copy cannot name it. Read it with
`git rev-parse origin/claude/item1-on-main-4427`. Its parent is `ec9fb011`. The pushed
sha is in the hand-back message, and in an on-disk addendum below that is not committed.
