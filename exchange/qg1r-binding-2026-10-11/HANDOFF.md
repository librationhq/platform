# QG-1r — the two journey re-bindings: the prepared register change

*Written by maker 4883 on 2026-10-11 (05:06 IST by `date`) on branch
`claude/qg1r-session-guard-4883`, built on main `a2eed0df`. The digests below
were read at the branch's tree `c7fd906c8`; this directory is committed after
it and changes none of the bound files. Prepared, not applied: this branch
does not edit `tools/stranger_sources.json`.*

## What changes and why

QG-1r guards the four console data reads (queue, evidence, send-posture,
notices) with `session.require_operator`. Two bound journeys read those
routes with no session, so they were cut by the candidate (`438d4acfd`,
replayed byte for byte):

- `test_journey_1_member_reports.py`: the four GETs leave `SESSIONLESS`; the
  sessionless sweep now asserts `with_words == set()` and `with_ids == set()`;
  the journey runs `qg_refusal_matrix` (imported from `test_session.py`) on
  her real card, then signs in before the authenticated reads.
- `test_journey_3_recipient_guided.py`: each notices read is first refused
  without a session (401), then made after `_sign_in()`.

Their digests move, so `check_source` refuses until the register is re-bound.

## The postimage: fourteen files, each digest read at `c7fd906c8`

`REGISTER-POSTIMAGE.json` (2603 bytes, sha256
`74d8b039ba8383832b2bc32dc844585e633f3be7ec55876fa996f7da2e48127e`) is the
whole new `tools/stranger_sources.json`. `reviewed_base`, `required_ids` and
the file set are unchanged; only two digests change. The current register is
2603 bytes, sha256
`5ad0f49208a540157adc439c2d2c00d776074dcd4da9e7c72a93548acd16e818`. Each
postimage digest was checked against `git show HEAD:<file>` at `c7fd906c8`:
14 of 14 equal.

| file | sha256 at `c7fd906c8` | against the current register |
|---|---|---|
| `packages/spine/tests/__init__.py` | `ad311f83b4c98a853cddc637e45f5d6829f63ad687bfeaa342a65e8578e08ee4` | same |
| `packages/spine/tests/db_util.py` | `1fdd84c38d3f3dd06b4dbe7dc2e88a8fea40dc52b571e25ff3851365b50c7673` | same |
| `packages/spine/tests/local_tsa.py` | `cbcedbba1bcb196a74acf5358ecf7bc3f34a17cdb1011fad6aaa3186db01b457` | same |
| `packages/spine/tests/stranger_capture.py` | `d1fc9c4d31d0e7c44cd83ace1a497d89f47e6f3103e3a2b94f18925191a51f14` | same |
| `packages/spine/tests/test_capability_ledger.py` | `ae3e9fed63a07074aecd993f67c5ad3b84592e87a700b8fe684d1a3f5f44fe31` | same |
| `packages/spine/tests/test_journey_1_member_reports.py` | `56ab5b5eb6553316c959a7f32b77c1c8c95e1f5677fefb21c8121fa112866c10` | changed (was `65c7ab56d8c6ad366f6eeae3b5251f36aafa3f26684996eb72f0b0303713c51d`) |
| `packages/spine/tests/test_journey_2_operator_accepts.py` | `d9a7c75e87c6287c6db87180834c1ffcb448ee3c184b90107fdfe4cc6c1e393f` | same |
| `packages/spine/tests/test_journey_3_recipient_guided.py` | `82588d5132deb48fc23e0b39004250e25bf9a4e45c2052651bce0d2d9fa7edd9` | changed (was `6a16e7bf691cbac6b291f421f005abd085a5b1a404a487c6865d25d49f2285e5`) |
| `packages/spine/tests/test_journey_4_maintainer_recovers.py` | `0856af7b33f126748034faedc25d8a3c5ceef50caec8fb3aba4dbb4ef5ba6618` | same |
| `packages/spine/tests/test_journey_5_verifier_establishes.py` | `f81a6049022ac2bb856fdc4463b5b7fabb2b137530fbce0ec67f9f977a96057c` | same |
| `packages/spine/tests/test_living_loop.py` | `2ad86c75ef65a5f532ffae6f2048d94db50995065f0487724a2ab7e0c541c8d6` | same |
| `packages/spine/tests/test_third_party_verifier.py` | `823143676d9b60593d9012948f98d7e8912676b9a8b1fb76faf46a8c05ca8e4a` | same |
| `tools/stranger.py` | `e5bb2bbf80e15a9193f4da662a3b4f19de5abe3da1cf65395f581f2460cebae5` | same |
| `verifier/verify_libration_export.py` | `8efda8b728381e0602aee9b0dbe945efe72a585383ced30d453ef57af5d5f049` | same |

The diffs, each against the other side, with `a/` and `b/` paths for
`git apply` from the repository root:

- `REGISTER.forward.diff` (current to postimage): 1480 bytes, sha256
  `63207c668e107c015663a18a868e95c9c24da08e7e59a62c17d31b430f42c8de`
- `REGISTER.inverse.diff` (postimage to current): 1480 bytes, sha256
  `5b640939738c8600efe9c22fd85c99a73d5cfb6ab87c8b41e079e6a34bfbfd44`

**This postimage is true only while those fourteen files hold these bytes.**
Any later change to one of them before the register is applied (FD1c and
EM-2 both edit journey 1) means regenerating it with the script below.

## The commands that produced them

Run with the branch's root as the argument; the serializer is checked first
and reproduces the current register byte for byte (the same serializer
`exchange/led2-guard-binding-2026-10-11/HANDOFF.md` on
`claude/led2-guard-witness-4861` documents).

```python
import difflib, hashlib, json, pathlib, sys
W = pathlib.Path(sys.argv[1])
OUT = W / "exchange/qg1r-binding-2026-10-11"
raw = (W / "tools/stranger_sources.json").read_bytes()
cur = json.loads(raw)
ser = lambda v: (json.dumps(v, indent=2) + "\n").encode("utf-8")
assert ser(cur) == raw
new = {"reviewed_base": cur["reviewed_base"], "required_ids": cur["required_ids"],
       "files": {n: hashlib.sha256((W / n).read_bytes()).hexdigest() for n in cur["files"]}}
post = ser(new)
(OUT / "REGISTER-POSTIMAGE.json").write_bytes(post)
A, B = raw.decode().splitlines(keepends=True), post.decode().splitlines(keepends=True)
(OUT / "REGISTER.forward.diff").write_text("".join(difflib.unified_diff(
    A, B, "a/tools/stranger_sources.json", "b/tools/stranger_sources.json")))
(OUT / "REGISTER.inverse.diff").write_text("".join(difflib.unified_diff(
    B, A, "a/tools/stranger_sources.json", "b/tools/stranger_sources.json")))
```

The sizes and digests above are `wc -c` and `shasum -a 256` of the written
files.

## The red the application cures, recorded on this branch

From the branch's root at `c7fd906c8` (Python 3.14.3), the frozen caller
`python3 -B -c "from tools import stranger; c = stranger.check_source(); print('check_source OK; files bound:', len(c['files']))"`
exits 1; its last line, verbatim:

```
packages.spine.tests.stranger_capture.Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py
```

`python3 -m unittest packages.spine.tests.test_stranger`
(`PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4883`): `Ran 34 tests in
1.426s` / `FAILED (errors=44)`. All 44 errors end in that same line (counted:
44 of 44). No test was weakened to hide it.

## The cure, shown in a scratch copy and nowhere else

In an export of `c7fd906c8` (`git archive`, walled paths excluded),
`git apply --check` and `git apply` of `REGISTER.forward.diff` exited 0, and
the result is byte-identical to `REGISTER-POSTIMAGE.json` (`cmp` exit 0).
Then, from that copy's root:

- the frozen caller exited 0 and printed `check_source OK; files bound: 14`;
- `python3 -m unittest packages.spine.tests.test_stranger`: `Ran 34 tests in
  4.682s` / `OK` (the imported modules were checked to be the copy's own);
- `git apply` of `REGISTER.inverse.diff` gave back sha256
  `5ad0f49208a540157adc439c2d2c00d776074dcd4da9e7c72a93548acd16e818`, the
  current register (`cmp` against it exit 0).

## Who applies it, and when

Applying the register is not this maker's act. It is the hand's, under
ruling 194 (`exchange/RULINGS_2026-09-30.md:444–446`: a permission rule,
the founder's act, lets the hand edit `tools/stranger_sources.json` in a live
turn), with ruling 123's five conditions unchanged
(`exchange/RULINGS_2026-09-30.md:15`): the refusal recorded first; an
ordinary door signs the bytes; a second door, charged only with "does this
bind unreviewed bytes or weaken the instrument?", answers NO in writing; one
digest per changed file; a register entry and a joint revert. Whether the
founder's permission rule exists today is not established by this maker.
On application, from the landing checkout's root:

```bash
git apply exchange/qg1r-binding-2026-10-11/REGISTER.forward.diff
cmp tools/stranger_sources.json exchange/qg1r-binding-2026-10-11/REGISTER-POSTIMAGE.json
python3 -B -c "from tools import stranger; c = stranger.check_source(); print('check_source OK; files bound:', len(c['files']))"
```

The revert of the register alone is `git apply` of `REGISTER.inverse.diff`;
it reverts jointly with the two journey edits.

## For the second door

Journey 1 now imports `qg_refusal_matrix` from
`packages/spine/tests/test_session.py`, which is not among the fourteen bound
files: a change there changes what the bound journey checks, and
`check_source` would not see it. Main's journey 1 already imports
`_resolved` and `_is_gated` from `test_console_route_guard.py`, also unbound,
so the shape has a precedent; whether either is acceptable is the door's
question, not this maker's. Binding them would widen `check_source`'s
coverage list in `tools/stranger.py` (an instrument change); it is not done
here.

## Not done here

- `tools/stranger_sources.json` is not edited; the brief forbids it.
- No `exchange/CHECKER_CHANGES.md` entry is written; the register entry
  (ruling 64(c)) belongs to the hand that lands it.
- No door has read this; the maker does not judge its own work.

## Correction, 2026-10-11 05:37 IST (by `date`), maker 4883: the re-cut

*Appended; the text above is unchanged.* Disclosure door 4895 refused the 44
Codex evidence files the four replays carried
(`exchange/session-2026-10-11-claude/qg/DOOR-QG1r-disclosure.md`, B1 and B2:
30 carry the account's home path or private invocation metadata, and 15 of
those are pinned by clean records, so they cannot be redacted). Its advisory
A1 was taken: this directory alone, with the four replays re-cut to carry only
their code. The branch is now `claude/qg1r-code-4883` (base main `a2eed0df`);
`claude/qg1r-session-guard-4883` is the superseded cut.

**Where the text above says `c7fd906c8`** (the tree-of-record note near the
top, the postimage heading, the HEAD-blob check, the table header, the red
section and the scratch-copy section), read this branch's binding commit
`35245baf1`. The old and new commits map as follows, the new `packages/` and
`web/` trees being identical to the old (`git diff --quiet b6b0eef4f
35245baf1 -- packages/ web/` exit 0):

| superseded | re-cut | what |
|---|---|---|
| `ea89861cb` | `1624cb220` | replay of `438d4acfd`, code only |
| `1d01b02a3` | `3953e142c` | replay of `9af00f684`, code only |
| `ccd8faf91` | `4a547bfbc` | replay of `e41e0ff92`, code only |
| `8e168924f` | `cb5f3e7b7` | replay of `a77776208`, code only |
| `89a38f241` | `739af6067` | route-guard test from `b2dc6b289` |
| `0b8d8f162` | `ba7fef1a2` | the integrity cure |
| `c7fd906c8` | `d0b0c59c0` | test_api signs in |
| `b6b0eef4f` | `8e0f57031` | test_sms_help signs in |
| `d87ac506f` | `35245baf1` | this directory |

**Re-measured at `35245baf1`.** The fourteen postimage digests equal their
blobs (`git show HEAD:<file>`): 14 of 14. The frozen caller exits 1 with the
same `Refused: source differs from reviewed contract:
packages/spine/tests/test_journey_1_member_reports.py`; `test_stranger`:
`Ran 34 tests in 1.516s` / `FAILED (errors=44)`, all 44 that line. In an
export of `35245baf1` (walled paths excluded) with `REGISTER.forward.diff`
applied (`cmp` against the postimage exit 0): the frozen caller printed
`check_source OK; files bound: 14`; `test_stranger`: `Ran 34 tests in
5.672s` / `OK`; the inverse diff gave back
`5ad0f49208a540157adc439c2d2c00d776074dcd4da9e7c72a93548acd16e818`.
The postimage, both diffs and their digests are unchanged.

**One citation above does not resolve on main** (door 4895, A6): the
serializer note names `exchange/led2-guard-binding-2026-10-11/HANDOFF.md` on
`claude/led2-guard-witness-4861`, which is not on main; the serializer itself
is printed above in full, so nothing here depends on that file.

**Order note, 2026-10-11 05:46 IST (by `date`), on delta door 4903's A1.** The
re-cut commits the test_sms_help cure `8e0f57031` before this directory
`35245baf1`, the reverse of the superseded order (`c7fd906c8` → `d87ac506f` →
`b6b0eef4f`), so `8e0f57031`'s message ("Red before (d87ac506f)") maps to a
descendant, and the note at the top ("read at … this directory is committed
after it") names this directory's own commit; the red still holds because the
code is the same: `git diff --quiet d87ac506f d0b0c59c0 -- packages/ web/`
exit 0.
