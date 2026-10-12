## M-ACT0-2 prose round (worker 4870, continued): door 4894's A5 and A2 are corrected in prose only, and AST equality shows no behaviour moved

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

**Report file:** not written; this harness refuses sub-agent report files. Please save this text verbatim.

**Clock:** IST, read from `date`. Start 05:38:36, end 05:40:59.
**Built on:** `cbf3fcd89a30d218792445c83afe0a18bfe8a4ec`, on branch `claude/act0-product-4870`, in W = `/Users/deepankerseth/Work/.libration-platform-worktrees/act0-product-4870`.
**New tip:** `8e4aaed7c0b681c8d2fca84568752e8b6ed36c1c`. **Pushed:** nothing.

I read door 4894's report (`DOOR-ACT0-c-cure-ordinary.md`) whole. Before writing, I re-checked its cited lines against the bytes:
- ride_back.py:477: `attestation_refusal` calls `askable(..., at="approve")`.
- worker.py:1528–1530: the terminal's own `terminal_select` ask.
- handoff.py:1413–1414: `_isolated` counts a `_CONTENTION` sqlstate as `out["contention"] += 1` and takes the next row.

### Commit
`8e4aaed7c0b681c8d2fca84568752e8b6ed36c1c` — subject `ACT-0: the header names every route and the comment says who gets the 503`. It ends with the trailer paragraph (`Claude-Session: libration-phase-1-784211`, then `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`).

Numstat:
- `6 3 packages/spine/enclosure.py`
- `5 3 packages/spine/worker.py`

What changed, comments and docstrings only:
1. **The enclosure.py header** now lists `attestation_refusal` among `ride_back._fictional`'s routes through `askable`.
2. **The `CAPABILITIES` comment** now says `terminal_select` is `ride_back.closable`'s plain read *and* the terminal's own ask before it (`worker._terminal`, which names a refusal). It moved from a trailing comment to two lines above the entry.
3. **The worker's `ponytail:` comment** now says a handoff writer gives up at its 250 ms `lock_timeout` (55P03). An operator's act through the console gets the replayable 503; the performer instead counts `contention` and takes its next row (`handoff._isolated`).

### sha256 at the tip
| File | Lines | Bytes | sha256 (16) |
|---|---|---|---|
| packages/spine/enclosure.py | 108 | 5613 | a078cc6983547828 |
| packages/spine/worker.py | 2516 | 145653 | 7287a0501ac2bb42 |

### AST equality
The checker is my own script, `scratchpad/4870/ast_eq.py`. It removes the docstrings of the module, classes and functions, then compares `ast.dump(include_attributes=False)`; comments never reach the AST. Against `git show cbf3fcd89:` of each file:
- `AST-equal outside docstrings/comments: …/base-cbf3fcd89/enclosure.py vs …/packages/spine/enclosure.py` (exit 0)
- `AST-equal outside docstrings/comments: …/base-cbf3fcd89/worker.py vs …/packages/spine/worker.py` (exit 0)

Self-test of the checker: a9294a148's `worker.py` against my earlier σE2 sabotage copy printed `AST DIFFERS outside docstrings/comments: …` (exit 1). So it does detect a code change.

### Result lines (each run once, `SPINE_TEST_WORKER=4870`, `PYTHONDONTWRITEBYTECODE=1`, Python 3.14.3, redirected with `echo "exit=$?"`)
- `tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (exit 0). No regeneration was needed, so there is no second commit.
- test_activation_enclosure: `Ran 8 tests in 40.120s` / `OK` (eight `... ok`).
- test_terminal_organ: `Ran 30 tests in 24.954s` / `OK`.

### State
- **Container:** I used only `spine-intake-test-pg-4870`. It is removed: `docker ps -a --filter name=spine-intake-test-pg-4870` prints nothing.
- **W:** clean. `git status --porcelain --ignored` printed nothing.
- **Walls:** I opened no walled path.

**Revert (this round only):**
```
git -C "/Users/deepankerseth/Work/.libration-platform-worktrees/act0-product-4870" revert --no-edit 8e4aaed7c
```

