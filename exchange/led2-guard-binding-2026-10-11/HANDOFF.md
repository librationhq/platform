# LED-2 — the guard's binding into the source contract: the prepared register change

*Written by maker 4861 on 2026-10-11 (03:56 IST by `date`) on branch
`claude/led2-guard-witness-4861`, built on the LED composition `73280ee0`
(sole parent main `a2eed0df`). Prepared, not applied: this branch does not edit
`tools/stranger_sources.json`.*

## What changes and why

Doors 4845 (A5), 4846 (A3, A4) and 4847 (A1) found `tools/ledger_disposition.py`,
the LED-1 guard that `packages/spine/tests/test_capability_ledger.py` imports, in
no register: its bytes could change, a gutted validator included, and
`check_source` would not see it. This branch adds it to `check_source`'s fixed
coverage list in `tools/stranger.py`. That changes the coverage set (14 files to
15) and the digest of `tools/stranger.py` itself; the LED-2 witness and the
comment cures change the checker's digest. So the register must be re-bound,
and until it is, `check_source` refuses on this branch.

## The postimage: fifteen files, each digest read at this branch's tip

`REGISTER-POSTIMAGE.json` (2706 bytes, sha256
`6802d3fdd25b3b10759e7c3b3d7abd3b5efed98acde1dcfa19e2bb863eb372b5`) is the whole
new `tools/stranger_sources.json`. `reviewed_base` and `required_ids` are
unchanged (`check_source` does not read `reviewed_base`). The current register is
2603 bytes, sha256 `288e00212f35ca264750b96dfd89b6c5f5b3607206898dd91031811a2a15e6f3`.

| file | sha256 at this branch's tip | against the current register |
|---|---|---|
| `packages/spine/tests/__init__.py` | `ad311f83b4c98a853cddc637e45f5d6829f63ad687bfeaa342a65e8578e08ee4` | same |
| `packages/spine/tests/db_util.py` | `1fdd84c38d3f3dd06b4dbe7dc2e88a8fea40dc52b571e25ff3851365b50c7673` | same |
| `packages/spine/tests/local_tsa.py` | `cbcedbba1bcb196a74acf5358ecf7bc3f34a17cdb1011fad6aaa3186db01b457` | same |
| `packages/spine/tests/stranger_capture.py` | `d1fc9c4d31d0e7c44cd83ace1a497d89f47e6f3103e3a2b94f18925191a51f14` | same |
| `packages/spine/tests/test_capability_ledger.py` | `66defa4a48d8d23fc601e9a13f521bb594e99bd91d7992b2ac23083b801d32d6` | changed (was `dc209f8b0c63df29aed07751069379547cfbcfab5c27872bcd1148f220d38f1c`) |
| `packages/spine/tests/test_journey_1_member_reports.py` | `65c7ab56d8c6ad366f6eeae3b5251f36aafa3f26684996eb72f0b0303713c51d` | same |
| `packages/spine/tests/test_journey_2_operator_accepts.py` | `d9a7c75e87c6287c6db87180834c1ffcb448ee3c184b90107fdfe4cc6c1e393f` | same |
| `packages/spine/tests/test_journey_3_recipient_guided.py` | `6a16e7bf691cbac6b291f421f005abd085a5b1a404a487c6865d25d49f2285e5` | same |
| `packages/spine/tests/test_journey_4_maintainer_recovers.py` | `0856af7b33f126748034faedc25d8a3c5ceef50caec8fb3aba4dbb4ef5ba6618` | same |
| `packages/spine/tests/test_journey_5_verifier_establishes.py` | `f81a6049022ac2bb856fdc4463b5b7fabb2b137530fbce0ec67f9f977a96057c` | same |
| `packages/spine/tests/test_living_loop.py` | `2ad86c75ef65a5f532ffae6f2048d94db50995065f0487724a2ab7e0c541c8d6` | same |
| `packages/spine/tests/test_third_party_verifier.py` | `823143676d9b60593d9012948f98d7e8912676b9a8b1fb76faf46a8c05ca8e4a` | same |
| `tools/ledger_disposition.py` | `b990539eb0d25c2663c0a5a054c054fdb30073edd678146a8120bde93a424d58` | new |
| `tools/stranger.py` | `400c897000ede2003f7282e730aa48dc83ef8c7c8c4d84e6a7a7bc6c2a688e8b` | changed (was `e5bb2bbf80e15a9193f4da662a3b4f19de5abe3da1cf65395f581f2460cebae5`) |
| `verifier/verify_libration_export.py` | `8efda8b728381e0602aee9b0dbe945efe72a585383ced30d453ef57af5d5f049` | same |

The diffs, each against the other side, with `a/` and `b/` paths for `git apply`
from the repository root:

- `REGISTER.forward.diff` (current to postimage): 1869 bytes, sha256
  `6a0a0099dbe3ec125e14c6397dfc5ad1d6d8bf392526bb648f8643e798b899fc`
- `REGISTER.inverse.diff` (postimage to current): 1869 bytes, sha256
  `447718b9fb7a4f09aa6b2c410bc4c13de9aa2a843ce8ffc039bc8597661b1392`

**This postimage is true only while those fifteen files hold these bytes.** Any
later change to the checker, the guard or `tools/stranger.py` before the register
is applied means regenerating it with the command below.

## The commands that produced them

From the branch's root, with the edit to `tools/stranger.py` in place. The
serializer is checked first: it reproduces the current register byte for byte.

```python
import hashlib, json, pathlib
W = pathlib.Path(".")
raw = (W / "tools/stranger_sources.json").read_bytes()
cur = json.loads(raw)
ser = lambda v: (json.dumps(v, indent=2) + "\n").encode("utf-8")
assert ser(cur) == raw
names = sorted(set(cur["files"]) | {"tools/ledger_disposition.py"})
new = {"reviewed_base": cur["reviewed_base"], "required_ids": cur["required_ids"],
       "files": {n: hashlib.sha256((W / n).read_bytes()).hexdigest() for n in names}}
pathlib.Path("exchange/led2-guard-binding-2026-10-11/REGISTER-POSTIMAGE.json").write_bytes(ser(new))
```

The two diffs are `difflib.unified_diff` of the current register and the postimage,
each way, with `fromfile="a/tools/stranger_sources.json"` and
`tofile="b/tools/stranger_sources.json"`. The sizes and digests above are
`wc -c` and `shasum -a 256` of the written files.

## The red the application cures, recorded on this branch

The frozen caller, run once from the branch's root (Python 3.14.3):

```bash
python3 -B -c "from tools import stranger; stranger.check_source()"
```

Exit 1. Its last line, verbatim:

```
packages.spine.tests.stranger_capture.Refused: source contract coverage changed
```

`python3 -m unittest packages.spine.tests.test_stranger -v` on this branch:
`Ran 34 tests` / `FAILED (errors=44)`. The 44 errors fall in 8 of the 34 test
methods (4 whole methods and 40 sub-tests of 4 others), and every one ends in that
same `Refused: source contract coverage changed` line:
`test_source_contract_matches_actual_capture_bindings`,
`test_source_drift_and_loader_error_refuse_before_execution`,
`test_completed_synthetic_child_manifest_is_revalidated_then_corruption_refused`,
`test_explained_control_verdicts_revalidate_after_integrity_passes`,
`test_additional_verdict_cannot_hide_conflict_or_borrow_a_diagnostic_head` (2),
`test_ambiguous_malformed_and_wrong_status_verdicts_refuse_both_boundaries` (18),
`test_rehashed_lifecycle_and_summary_contradictions_are_refused` (16),
`test_rehashed_original_capture_must_belong_to_the_active_story` (4).
No test was weakened to hide it.

## The cure, shown in a scratch copy and nowhere else

In a copy of this branch's tree (walled paths excluded), `git apply --check` and
`git apply` of `REGISTER.forward.diff` exited 0, and the result is byte-identical
to `REGISTER-POSTIMAGE.json` (`cmp` exit 0). Then:

- the positive caller
  `python3 -B -c "from tools import stranger; c = stranger.check_source(); print('check_source OK; files bound:', len(c['files']))"`
  exited 0 and printed `check_source OK; files bound: 15`;
- `python3 -m unittest packages.spine.tests.test_stranger`: `Ran 34 tests` / `OK`;
- `git apply` of `REGISTER.inverse.diff` gave back sha256
  `288e00212f35ca264750b96dfd89b6c5f5b3607206898dd91031811a2a15e6f3`, the current register.

## Who applies it, and when

Applying the register is not this maker's act. It is the hand's, under ruling 194
once the founder's permission rule exists: `exchange/HANDOFF-2026-10-01-usage-limit-stop.md`
records that rule as "his act, not yet made", one `Edit`/`Write` allow rule scoped
to `tools/stranger_sources.json`, and says that until it exists each re-binding is
his keystrokes or waits. On application, from the landing checkout's root:

```bash
git apply exchange/led2-guard-binding-2026-10-11/REGISTER.forward.diff
cmp tools/stranger_sources.json exchange/led2-guard-binding-2026-10-11/REGISTER-POSTIMAGE.json
python3 -B -c "from tools import stranger; c = stranger.check_source(); print('check_source OK; files bound:', len(c['files']))"
```

The revert of the register alone is `git apply` of `REGISTER.inverse.diff`.

## Not done here

- `tools/stranger_sources.json` is not edited; the brief forbids it.
- No `exchange/CHECKER_CHANGES.md` entry is written. The landing's register entry
  (ruling 64(c), `exchange/RULINGS_2026-09-24.md`: naming the landing, its basis,
  the three doors by report path, and the revert path) belongs to the hand that
  lands it.
- No door has read this; the maker does not judge its own work.
