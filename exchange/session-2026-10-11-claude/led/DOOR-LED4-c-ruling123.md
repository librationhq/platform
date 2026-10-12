*Saved verbatim by the orchestrating hand from worker 4911's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:08 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

# DOOR 4911: second door under ruling 123 over LED-4's re-prepared register postimage

**Subject.** Branch `claude/led3-shadow-refusal-4873`, worktree W = `/Users/deepankerseth/Work/.libration-platform-worktrees/led3-shadow-4873`, tip `9279bf3629089b90815330e01347cfee24c6604e` (W clean: `git status --porcelain --ignored | wc -l` gave `0` before and after my runs). I built none of it. My scratch is `…/scratchpad/4911/` (`tree/` is a `git archive` of the tip with the walled paths removed; `rt/`, `rtmain/` and `scripts/bind.py` are mine). I ran Python 3.14.3 with `-I -B`. The clock read `Sun Oct 11 06:07:42 IST 2026` at the last check.
**Ruling 123** (`exchange/RULINGS_2026-09-30.md:15`) asks whether the re-binding will "bind unreviewed bytes or weaken the instrument?"

## Mandate

**1. Round trips, by bytes.** I worked on a copy of the tip's `tools/stranger_sources.json`, which starts at `288e00212f35ca264750b96dfd89b6c5f5b3607206898dd91031811a2a15e6f3`.
- Forward diff: `apply --check` rc 0, then `apply` rc 0. The result is `e888bba85de2a977fe7ced0e39858b01d681dcaeda27dbf8c4b2475b3a2bdc30`, and `cmp` against `REGISTER-POSTIMAGE.json` gives rc 0.
- Inverse diff: `--check` rc 0, then `apply` rc 0. The result is `288e00212f35ca264750b96dfd89b6c5f5b3607206898dd91031811a2a15e6f3`.
- Both diffs are 1869 bytes. Their sha256 are `0bb14cd4…` and `b88ccf17…`, which match `HANDOFF.md:209,211`.
- **The brief's premise is false at the bytes.** `git cat-file blob a2eed0dfb:tools/stranger_sources.json | shasum -a 256` gives `5ad0f49208a540157adc439c2d2c00d776074dcd4da9e7c72a93548acd16e818`, not `288e0021…`. The forward diff does not apply to main's real register: `error: patch failed: tools/stranger_sources.json:13`, rc 1. It fails closed. See A1.

**2. Every digest against a blob** (`scripts/bind.py`; sha256 of both `git cat-file blob` and `git show 9279bf362:<path>`):
- `files 15 equal 15`. Every name printed `EQ`. The serializer `json.dumps(v, indent=2)+"\n"` reproduces the postimage (`True`), and the top keys are `['reviewed_base', 'required_ids', 'files']`.
- Against main `a2eed0dfb` (`5ad0f492…`):
  - `added ['tools/ledger_disposition.py'] removed []`;
  - `changed [test_capability_ledger.py ae3e9fed→66defa4a, tools/stranger.py e5bb2bbf→616ab946]`;
  - `unchanged 12`.
  - So exactly three keys differ, as the brief expected.
- Against the stack's register `288e0021…`: the same three keys. The only difference is that `test_capability_ledger` was `dc209f8b`.
- Against the previous postimage `a0b48b8a8` (`63d7cf94…`):
  - `added [] removed []`, `changed [('tools/stranger.py', 'e8e8c995', '616ab946')]`, `unchanged 14`;
  - `reviewed_base` and `required_ids` are equal.
  - Exactly one value differs.

**3. Are the newly bound bytes reviewed?**
- The bound value `616ab946…` is the tip's blob. `tools/stranger.py` has blob id `3fb64d5c…` at both `445101d7c` and `9279bf362`, and its sha256 is `616ab94653dbba71…`.
- `git diff --stat a0b48b8a8 9279bf362` touches six paths:
  - `HANDOFF.md` and the three register files;
  - `packages/spine/tests/test_stranger.py`, which is not among the 15 bound names;
  - `tools/stranger.py`.
- So `tools/stranger.py` is the only bound file whose digest moved, and no other digest moved with it.
- **Whether `616ab946…` is reviewed depends on doors 4909 and 4910, who are running now on exactly these bytes.** My answer that no unreviewed bytes are bound holds only if both of them sign over `tools/stranger.py` at `9279bf362` without a blocking finding. If either refuses, my NO does not stand for that file.
- The other 14 values are unchanged from the postimage door 4890 cleared (`DOOR-LED3-f-cure-ruling123.md:12,24`).
- The base `288e0021…` itself was cleared under ruling 123 by the LED door (`DOOR-LED-b-ruling123.md:58–59`, SAFE).

**4. Does the binding weaken the instrument?** Compared with main:
- `reviewed_base` is equal (`ac26388c…`).
- `required_ids` are equal in order (6).
- Coverage is 12 names unchanged, 2 re-pinned and 1 added (the guard `tools/ledger_disposition.py`, `b990539e…`). Nothing is dropped and nothing is broadened. The guard stays bound.
- On the applied scratch copy, the frozen caller from `POSITIVE-CHECK-SOURCE-CALLER.md:8`, run with the tree first on `sys.path` (and `stranger.ROOT` equal to the tree: `True`), printed `check_source OK; files bound: 15`, rc 0. I ran this beyond the named checks; I disclose it here.
- I did not review the checker's own logic; that is door 4910's lane.

**5. The HANDOFF section** (`HANDOFF.md:180–230`):
- It is append-only: numstat `52 0`.
- It names the one moved digest, `tools/stranger.py`, as `616ab946…` (full, `:214`), was `e8e8c995…` (`:214`; full at `:161`).
- It names the reason as door 4889 A1 (`:186–187`, `:197–200`).
- For commands it says "the same commands" (`:202–204`, pointing to `:72–86`), with application at `:126–129` and revert at `:131`, both "unchanged" (`:229–230`).
- Counts are defined: "15 of 15" at `:216`, and `Ran 38 tests` / `failures=9, errors=46` with "Every failure and error reads…" at `:221–222`.
- **"Prepare, never apply" is kept by LED-2 through LED-4.** `git diff --stat` on the register is empty against `a0b48b8a8`, `5394d7f0e` and `73280ee01`.
- **The brief's predicate does not hold.** `git diff --stat a2eed0dfb 9279bf362 -- tools/stranger_sources.json` prints `1 file changed, 1 insertion(+), 1 deletion(-)`: `test_capability_ledger` `ae3e9fed…`→`dc209f8b…`. That line comes from `73280ee01`, the Q93-released installation, whose commit message lists `M 2603 288e0021… tools/stranger_sources.json [wt]`. It was reviewed under ruling 123 (`DOOR-LED-b-ruling123.md:58–59`). It is not LED-4's edit. See A1.

**6. The ruling-123 answer: NO.**
- **No unreviewed bytes, conditional on doors 4909 and 4910.** The postimage binds exactly the tip's bytes (15 of 15 digests equal `9279bf362`'s blobs, item 2). It moves exactly one value against the postimage door 4890 cleared (`tools/stranger.py` `e8e8c995…`→`616ab946…`), and that file is the one bound file the LED-4 delta touched (item 3). This part holds only if doors 4909 and 4910 sign over those bytes.
- **No weakening.** Against main's real register (`5ad0f492…`), `reviewed_base` and the six `required_ids` are unchanged, no name is dropped, the guard is added and stays bound (item 4), and both round trips are byte-exact (item 1).

## BLOCKING
**None.**

## Advisory
- **A1. "The current register `288e0021…`" is the stack's register, not main's.** The ambiguity has already produced a false brief.
  - `HANDOFF.md:31–33` and `:203` call it current, and the brief calls it "Main's register".
  - Main `a2eed0dfb` holds `5ad0f492…`; `288e0021…` was installed at `73280ee01`.
  - The forward diff refuses on main's register (rc 1), so a hand that applies it on a checkout without `73280ee01` is stopped, not misled.
  - **Cure:** append a dated line to `HANDOFF.md` (no rewrite) saying three things:
    - `288e0021…` is the register at `73280ee01` (the Q93 installation, cleared at `DOOR-LED-b-ruling123.md:58–59`);
    - main `a2eed0dfb`'s register is `5ad0f49208a540157adc439c2d2c00d776074dcd4da9e7c72a93548acd16e818`;
    - the forward diff applies only on top of `73280ee01`'s register.
  - Correct future briefs to say the same.
- **A2. The brief names a door file that does not exist.**
  - It names `…/led/DOOR-LED3-f-delta-123.md`; the door-4890 report is `…/led/DOOR-LED3-f-cure-ruling123.md`.
  - **Cure:** cite the real path in the register entry.
- **A3. `HANDOFF.md:216` attests "15 of 15" at `445101d7c`, not at the tip.**
  - It holds at `9279bf362` too, because the tip changes no bound file (I measured 15 of 15).
  - **Cure:** if the hand's register entry cites a commit, cite the tip.
- **A4. Ruling 194's permission rule is still not established.**
  - `HANDOFF.md:121–122` says so. Applying the register remains the hand's act under ruling 123's other conditions: the refusal recorded first, a register entry and a revert.
  - I did not verify those conditions; they are not my lane.

## Could not verify
- Whether `tools/stranger.py` at `616ab946…` is reviewed. That rests on doors 4909 and 4910, and my NO is conditional on them.
- The logic of `check_source`'s selection, coverage and re-check clauses (door 4910's lane), and the witnesses (door 4909's lane).
- I did not run the full oracle, CI, Linux, Python 3.12 or the other test modules.
- `HANDOFF.md:203–204`'s claim that the recipe reproduced the previous three files first. I did not re-run it.
- Anything remote. I fetched nothing.
- **Disclosed slip.** My final `find W -name __pycache__` did not exclude the walled directories. It printed only a count (`0`) and no line from any path. I opened no walled path.

SAFE
