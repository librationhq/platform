# LED-3 — the shadow refusal in the source contract: the prepared register change

*Written by maker 4873 on 2026-10-11 (04:41 IST by `date`) on branch
`claude/led3-shadow-refusal-4873`, stacked on LED-2's tip `5394d7f0` (branch
`claude/led2-guard-witness-4861`). Prepared, not applied: this branch does not edit
`tools/stranger_sources.json`. LED-2's own files under
`exchange/led2-guard-binding-2026-10-11/` are untouched.*

## What changes and why

Door 4868 (A1, `exchange/session-2026-10-11-claude/led/DOOR-LED2-b-bypass.md`) found
that a directory `tools/ledger_disposition/__init__.py` wins the import over the bound
`tools/ledger_disposition.py`, and `tools/stranger/__init__.py` over the checker itself,
while `check_source` still says OK, because it hashes the bound files and nothing else.
Commit `fe04c1db7` makes `check_source` refuse `source is shadowed: <name>` and adds the
oracle witness `test_neither_the_checker_nor_a_bound_module_is_shadowed` to
`packages/spine/tests/test_stranger.py` (not a bound file). That edit changes the digest
of `tools/stranger.py`, which is bound, so LED-2's prepared postimage is stale.

**This postimage supersedes LED-2's
(`exchange/led2-guard-binding-2026-10-11/REGISTER-POSTIMAGE.json`, sha256 `6802d3fd…`)
when LED-3 lands with it.** The two differ in one value only: `tools/stranger.py`,
`400c8970…` (LED-2) against `15656906…` (here). If LED-2 lands alone, LED-2's postimage is
the one to apply; it is then this file's current register, and this postimage must be
regenerated against it with the commands below.

## The postimage: fifteen files, each digest equal to this branch's HEAD blob

`REGISTER-POSTIMAGE.json` (2706 bytes, sha256
`abda5c0613a20e795056c84825f5b5abdeff389a4db7d710424571d9b63e52b9`) is the whole new
`tools/stranger_sources.json`. `reviewed_base` and `required_ids` are unchanged. The
current register is 2603 bytes, sha256
`288e00212f35ca264750b96dfd89b6c5f5b3607206898dd91031811a2a15e6f3`. Each digest below
was compared with `git show HEAD:<file> | sha256`: 15 of 15 equal.

| file | sha256 at this branch's HEAD | against the current register | against LED-2's postimage |
|---|---|---|---|
| `packages/spine/tests/__init__.py` | `ad311f83b4c98a853cddc637e45f5d6829f63ad687bfeaa342a65e8578e08ee4` | same | same |
| `packages/spine/tests/db_util.py` | `1fdd84c38d3f3dd06b4dbe7dc2e88a8fea40dc52b571e25ff3851365b50c7673` | same | same |
| `packages/spine/tests/local_tsa.py` | `cbcedbba1bcb196a74acf5358ecf7bc3f34a17cdb1011fad6aaa3186db01b457` | same | same |
| `packages/spine/tests/stranger_capture.py` | `d1fc9c4d31d0e7c44cd83ace1a497d89f47e6f3103e3a2b94f18925191a51f14` | same | same |
| `packages/spine/tests/test_capability_ledger.py` | `66defa4a48d8d23fc601e9a13f521bb594e99bd91d7992b2ac23083b801d32d6` | changed (was `dc209f8b0c63df29aed07751069379547cfbcfab5c27872bcd1148f220d38f1c`) | same |
| `packages/spine/tests/test_journey_1_member_reports.py` | `65c7ab56d8c6ad366f6eeae3b5251f36aafa3f26684996eb72f0b0303713c51d` | same | same |
| `packages/spine/tests/test_journey_2_operator_accepts.py` | `d9a7c75e87c6287c6db87180834c1ffcb448ee3c184b90107fdfe4cc6c1e393f` | same | same |
| `packages/spine/tests/test_journey_3_recipient_guided.py` | `6a16e7bf691cbac6b291f421f005abd085a5b1a404a487c6865d25d49f2285e5` | same | same |
| `packages/spine/tests/test_journey_4_maintainer_recovers.py` | `0856af7b33f126748034faedc25d8a3c5ceef50caec8fb3aba4dbb4ef5ba6618` | same | same |
| `packages/spine/tests/test_journey_5_verifier_establishes.py` | `f81a6049022ac2bb856fdc4463b5b7fabb2b137530fbce0ec67f9f977a96057c` | same | same |
| `packages/spine/tests/test_living_loop.py` | `2ad86c75ef65a5f532ffae6f2048d94db50995065f0487724a2ab7e0c541c8d6` | same | same |
| `packages/spine/tests/test_third_party_verifier.py` | `823143676d9b60593d9012948f98d7e8912676b9a8b1fb76faf46a8c05ca8e4a` | same | same |
| `tools/ledger_disposition.py` | `b990539eb0d25c2663c0a5a054c054fdb30073edd678146a8120bde93a424d58` | new | same |
| `tools/stranger.py` | `15656906308e3c534d535de5ecd49f1a892cc7b3d9c4d9e16152f84b763cfc92` | changed (was `e5bb2bbf80e15a9193f4da662a3b4f19de5abe3da1cf65395f581f2460cebae5`) | changed (LED-2 `400c897000ede2003f7282e730aa48dc83ef8c7c8c4d84e6a7a7bc6c2a688e8b`) |
| `verifier/verify_libration_export.py` | `8efda8b728381e0602aee9b0dbe945efe72a585383ced30d453ef57af5d5f049` | same | same |

The diffs, each against the other side, with `a/` and `b/` paths for `git apply` from the
repository root:

- `REGISTER.forward.diff` (current `288e0021…` to postimage): 1869 bytes, sha256
  `951a3b09b1013c5a2800c7f996e262965fb757189694e6a2afe703ff14467343`
- `REGISTER.inverse.diff` (postimage to current): 1869 bytes, sha256
  `9624075e7c462dcb12b85db92451037b94cc741ade47f699640732f502a6326a`

**This postimage is true only while those fifteen files hold these bytes.** Any later
change to a bound file before the register is applied means regenerating it.

## The commands that produced them

LED-2's documented serializer (`exchange/led2-guard-binding-2026-10-11/HANDOFF.md`, "The
commands that produced them"), run from this branch's root at `fe04c1db7`. It first
asserts that `(json.dumps(v, indent=2) + "\n")` reproduces the current register byte for
byte; it did.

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
pathlib.Path("exchange/led3-shadow-refusal-2026-10-11/REGISTER-POSTIMAGE.json").write_bytes(ser(new))
```

The diffs are `difflib.unified_diff` of the current register and the postimage, each way,
with `fromfile="a/tools/stranger_sources.json"` and `tofile="b/tools/stranger_sources.json"`.
Sizes and digests are `wc -c` and `shasum -a 256` of the written files.

## The red the application cures, measured on this branch

In a copy of `fe04c1db7` (walled paths excluded; Python 3.14.3), register not applied:

- `python3 -B -c "from tools import stranger; stranger.check_source()"`: exit 1, last line
  `packages.spine.tests.stranger_capture.Refused: source contract coverage changed`
- `python3 -m unittest packages.spine.tests.test_stranger`: `Ran 35 tests` /
  `FAILED (failures=4, errors=44)`. The 44 errors are LED-2's same 44 (the same 8 methods,
  each ending `Refused: source contract coverage changed`). The 4 failures are the 4 plant
  sub-tests of the new witness, each reading `source contract coverage changed` where it
  expects `source is shadowed: …`. One cause; no test was weakened to hide it.

## The cure, shown in a scratch copy and nowhere else

In a copy of `fe04c1db7` (walled paths excluded), `git apply --check` and `git apply` of
`REGISTER.forward.diff` exited 0, and the result is byte-identical to
`REGISTER-POSTIMAGE.json` (`cmp` exit 0). Then:

- `python3 -B -c "from tools import stranger; c = stranger.check_source(); print('check_source OK; files bound:', len(c['files']))"`
  exited 0 and printed `check_source OK; files bound: 15`;
- `test_stranger` `Ran 35 tests` / `OK`; `test_stranger_ceremony` `Ran 14 tests` / `OK`;
  `test_stranger_namespace` `Ran 14 tests` / `OK`; `test_suite_integrity` `Ran 6 tests` /
  `OK`; `test_capability_ledger` `Ran 4 tests` / `OK`;
- `git apply` of `REGISTER.inverse.diff` gave back sha256
  `288e00212f35ca264750b96dfd89b6c5f5b3607206898dd91031811a2a15e6f3`, the current register.

## Who applies it, and when

Applying the register is not this maker's act. It is the hand's, under ruling 194
(`exchange/RULINGS_2026-09-30.md:444–446`) with ruling 123's conditions unchanged
(`exchange/RULINGS_2026-09-30.md:15`; as ruling 194's reading lists them: the refusal
recorded first, an ordinary door signs the bytes, a second door's written NO, one digest
per file, a register entry and a joint revert). Ruling 194's record says the permission
rule it needs is the founder's act; whether that rule exists today is not established
here. On application, from the landing checkout's root:

```bash
git apply exchange/led3-shadow-refusal-2026-10-11/REGISTER.forward.diff
cmp tools/stranger_sources.json exchange/led3-shadow-refusal-2026-10-11/REGISTER-POSTIMAGE.json
python3 -B -c "from tools import stranger; c = stranger.check_source(); print('check_source OK; files bound:', len(c['files']))"
```

The revert of the register alone is `git apply` of `REGISTER.inverse.diff`.

## Not done here

- `tools/stranger_sources.json` is not edited; the brief forbids it.
- No `exchange/CHECKER_CHANGES.md` entry is written; the landing's register entry belongs
  to the hand that lands it.
- No door has read this; the maker does not judge its own work.

## Cure of 2026-10-11 (05:05 IST by `date`): door 4886's B1. This section supersedes the digests above

*Added by maker 4873 after door 4886 (ruling 123,
`exchange/session-2026-10-11-claude/led/DOOR-LED3-c-ruling123.md`) answered YES on one
weakening (B1): the origin clause made `check_source(clone_root)` always refuse as
shadowed, which masked the oracle's only witness of the digest refusal. Commit
`8f5acd95a` limits the origin clause to this process's own import root and makes the drift
witness assert its refusal by message (and a clone's directory plant by message). The text
above is left as written; where it disagrees with this section, this section is current.*

`tools/stranger.py` moved again, so the three register files in this directory were
regenerated in place by the same commands, against the same current register `288e0021…`:

- `REGISTER-POSTIMAGE.json`: 2706 bytes, sha256
  `63d7cf9453812e3be03c494c29a9dd7aa138a6281623c451d3bfe9dc723f3399` (was `abda5c06…`)
- `REGISTER.forward.diff`: 1869 bytes, sha256
  `ca082cb16bf172ff893e12052ed10bc138058e9b205cf5ecc130e46ab49d3700` (was `951a3b09…`)
- `REGISTER.inverse.diff`: 1869 bytes, sha256
  `5608e173ae32f0fec01b19615a4f23ea627d097c645b5a8e5e62e8140b2258a6` (was `9624075e…`)

The postimage differs from the table above in one value: `tools/stranger.py` is now
`e8e8c995ede142ce298e6e03a0ad32828b68e92306fc18a02d5205d9b7e9218b` (was `15656906…`;
against the current register it is still "changed", and against LED-2's postimage it
still differs). The other 14 digests are unchanged. All 15 equal `git show HEAD:<file>`
at `8f5acd95a`: 15 of 15.

Measured in a copy of `8f5acd95a` (walled paths excluded; Python 3.14.3):

- **Register not applied:** `check_source` refuses `source contract coverage changed`;
  `test_stranger` `Ran 35 tests` / `FAILED (failures=4, errors=44)`, the same single cause
  as above.
- **Register applied:** `git apply --check`, `git apply` and `cmp` exit 0. The frozen caller
  prints `check_source OK; files bound: 15`. `test_stranger` `Ran 35 tests` / `OK`,
  `test_stranger_ceremony` `Ran 14 tests` / `OK`, `test_stranger_namespace` `Ran 14 tests` /
  `OK`, `test_suite_integrity` `Ran 6 tests` / `OK`, `test_capability_ledger` `Ran 4 tests` /
  `OK`. The inverse diff gives back `288e00212f35ca264750b96dfd89b6c5f5b3607206898dd91031811a2a15e6f3`.

The application commands and the revert above are unchanged; they read the regenerated
files. Who applies it is unchanged: the hand, under ruling 194 with ruling 123's conditions.

## LED-4 of 2026-10-11 (05:56 IST by `date`): three instrument witnesses and `samefile`. This section supersedes the digests above

*Added by maker 4896 on this branch, stacked on `a0b48b8a8`, after the LED-3 doors named
three instrument-quality items: door 4885's A1 and door 4889's A3 (no witness for the
selection, coverage or re-check clauses), door 4889's A2 (the drift witness proves the
digest compare fired, not that it compared against the register), and door 4889's A1 (on
a case-folding filesystem a case-variant spelling of the import root fell into the clone
branch). The door reports sit under `exchange/session-2026-10-11-claude/led/`
(`DOOR-LED3-b-bypass.md`, `DOOR-LED3-d-cure-ordinary.md`, `DOOR-LED3-e-cure-bypass.md`),
untracked at this tip, as door 4888's A4 notes. The text above is left as written; where
it disagrees with this section, this section is current.*

- Commit `931db784a` adds two tests to `packages/spine/tests/test_stranger.py` (not bound;
  no pin moves): a clone register with another selection, with coverage dropped or added,
  or with the guard's digest tampered (bytes intact), each refused by its own message; and
  a drift written during a stand-in replay, refused by the child's re-check and by the
  parent's `validate_child`.
- Commit `445101d7c` changes `tools/stranger.py`: the origin clause runs when
  `root.samefile(ROOT)`, and compares `Path(spec.origin).samefile(root / name)`, so any
  spelling of the import root is the import root. It adds the witness
  `test_another_spelling_of_the_import_root_is_the_import_root`.

`tools/stranger.py` moved, so the three register files in this directory were regenerated
in place by the same commands, against the same current register `288e0021…`. The recipe
first reproduced the previous three files byte for byte from the previous postimage.

- `REGISTER-POSTIMAGE.json`: 2706 bytes, sha256
  `e888bba85de2a977fe7ced0e39858b01d681dcaeda27dbf8c4b2475b3a2bdc30` (was `63d7cf94…`)
- `REGISTER.forward.diff`: 1869 bytes, sha256
  `0bb14cd49ac64c1f6f0f484a09d555057d1e1cbda208665f85780dcf8c38c54e` (was `ca082cb1…`)
- `REGISTER.inverse.diff`: 1869 bytes, sha256
  `b88ccf17e11510732613fdf22ebb6b909d61fc244c636f37ee6cc95e0bd62c3a` (was `5608e173…`)

The postimage differs from the previous one in one value: `tools/stranger.py` is now
`616ab94653dbba7175fef2d2416f21f99a8f5f65de505bf2af93cf2f90a402d9` (was `e8e8c995…`;
against the current register it is still "changed"). The other 14 digests are unchanged.
All 15 equal `git show HEAD:<file>` at `445101d7c`: 15 of 15.

Measured in a copy of `445101d7c` (walled paths excluded; Python 3.14.3; macOS APFS):

- **Register not applied:** the frozen caller refuses `source contract coverage changed`;
  `test_stranger` `Ran 38 tests` / `FAILED (failures=9, errors=46)`. Every failure and
  error reads `source contract coverage changed`: one cause, as above.
- **Register applied:** `git apply --check`, `git apply` and `cmp` exit 0. The frozen caller
  prints `check_source OK; files bound: 15`. `test_stranger` `Ran 38 tests` / `OK`,
  `test_stranger_ceremony` `Ran 14 tests` / `OK`, `test_stranger_namespace` `Ran 14 tests` /
  `OK`, `test_suite_integrity` `Ran 6 tests` / `OK`, `test_capability_ledger` `Ran 4 tests` /
  `OK`. The inverse diff gives back `288e00212f35ca264750b96dfd89b6c5f5b3607206898dd91031811a2a15e6f3`.

The application commands and the revert above are unchanged; they read the regenerated
files. Who applies it is unchanged: the hand, under ruling 194 with ruling 123's conditions.
