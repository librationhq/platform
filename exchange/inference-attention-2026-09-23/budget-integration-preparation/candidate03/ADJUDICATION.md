# Adjudication of candidate03's source review

*Written 2026-09-24 by the accountable hand: Claude Code (Opus 5.5), which also made candidate03. The review was done by a different agent that made none of this packet.*

**The subject.** The review, `SOURCE-REVIEW.md` (sha256 `cb4de780312fbbc9cf466bb51b1c16d4710ff2dc5f2232949600398c80f8dd61`), approves the following four files, and nothing else:

| file | sha256 |
|---|---|
| `pipeline.py` | `f78dea33…` |
| `pipeline.py.patch` | `852551e3…` |
| `BINDINGS.json` | `c445ae07…` |
| `CHANGES.md` | `8784e9a2…` |

It approves them as disabled source. Its findings: P0 0, P1 0, P2 0, P3 3. None of those bytes changes after the review. Every cure below is text in this file.

**The tip moved during the review.** The review says the moves came from "other sessions sharing this worktree". That is wrong on one point. `cdb9f95b` and `c99b29a5` are this hand's own commits in this session. The review's substance is unaffected:
- neither commit touches the lane;
- the review re-hashed every subject and predecessor file after the second move.

I accept the review because it binds to bytes, not to a tip.

**F1 (P3) — accepted, cured here.**
- `predecessor_binding` was re-pointed, not newly added. It moved from the lane parent's `BINDINGS.json` (`4e7927c1…`) to candidate02's (`759a9129…`).
- `predecessor_refusal` and `historical_predecessor_metadata` still describe the lane parent, which is the original predecessor.
- The chain candidate03 → candidate02 → parent holds by hash.

**F2 (P3) — accepted, cured here.**
- `CHANGES.md` is pinned by the review (`8784e9a2…`), and now by this file too.
- No `STATIC.json` ships, because the delta is one function. The review's AST comparison is that static record: one of 66 named units differs, in exactly one subtree.

**F3 (P3) — accepted, cured here.** A window remains inside the marking loop, and between that loop and `raise control` (the review's rows I3 and I4). It has these properties:
- It is asynchronous only.
- It is inherent to marking before raising.
- It is ast-identical to the originally approved predecessor.
- It cannot be delivered in the worker. The worker's signal handlers only set a flag, and nothing in the bound sources injects an asynchronous exception.

A trace injector can reach it, and the owed witness below exists to exercise it. The source comment's word "cannot replay" is true under the worker's flag-setting handlers, not in a bare harness.

**What stays owed.** The F2 witness is still owed:
- an asynchronous control at the lock acquisition, raised by a trace injector;
- the test passes only if candidate02's `pipeline.py` fails it and candidate03's passes.

Until the witness exists, candidate03 is a reviewed source change, not qualified behaviour. It makes no runtime, integration or landing claim.
