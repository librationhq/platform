*Saved verbatim by the orchestrating hand from worker 4978's SubagentHandback message (M-Q95 maker; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 15:34 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

## MAKER 4978: the Q95 successor control, built and committed but not run

The control has not been run. The harness's auto-mode classifier refused the run (verbatim below). Under ruling 142 I took no other route, so the run now needs the founder: a permission rule, or he runs the command himself. Everything else in the brief is done and committed locally. Nothing was pushed (the brief said local only).

- **Worktree:** `/Users/deepankerseth/Work/.libration-platform-worktrees/q95-successor-4978`
- **Branch:** `claude/q95-successor-4978`, built on `a2eed0dfb` (no fetch)
- **Commit:** `836f4f2006f8ef360dc6ba82a374b5e12a616fde`, one commit, tree clean afterwards (`git status --porcelain | wc -l` → `0`)

**Numstat:** 14 files added, +16550 −0, all under `exchange/instruction-control-successor-2026-10-11/`.

**Files brought** (bytes / first 16 hex of sha256):

| file | bytes | sha256 |
|---|---|---|
| `NEXT-BODY-INSTALLER.r1.py.proposed` | 21365 | `eba11d62048e2523` |
| `invoke_one.r7.py.proposed` | 13150 | `1f4812d82abfeddc` |
| `focused_witness.r6.py.proposed` | 30457 | `dd0ad01f54b80529` |
| `CASES.r4.json` | 84000 | `42c44fb07db8c0e1` |
| `ENDPOINT-BINDINGS.r2.json` | 180323 | `f2c857bc32619b2d` |
| `SOURCE-BINDINGS.r1.json` | 34187 | `8004cacd64599679` |
| `INDEPENDENT-INDEX.r1.json` | 44807 | `394ffd70b0d4c670` |
| `NEXT-BODY-PREPARED.remove-workflow.r1.json.proposed` | 6457 | `057600ff9003a483` |
| `NEXT-BODY-COPY.remove-workflow.companion.r1.proposed` | 56313 | `995d20b7371f699e` |
| `NEXT-BODY-COPY.remove-workflow.guard.r1.proposed` | 40328 | `f5a1b7a466f93d89` |
| `NEXT-BODY-COPY.remove-workflow.crosswalk.r1.proposed` | 2275 | `1c5423624ed17279` |
| `NEXT-BODY-COPY.remove-workflow.session.r1.proposed` | 209221 | `cbd8f8f2dd11bfd6` |
| `NEXT-BODY-NATIVE-REQUESTS.r1.json.proposed` | 12220 | `aaa6e073b5ecf8c6` |

- **Bytes unchanged:** the sha256 before (the blob at `4be994d6`) equals the sha256 after for all 13. The blob ids also agree: `blob-identical=13 differ=0`.
- **New file:** `SUCCESSOR.md`, 191 lines, sha256 `8d126a9ae3fcdf1e`.
- **T left untouched:** still `820f50b8`, `status --porcelain` still 279 lines.

**The sixty identities on this tree at `a2eed0dfb`:** 15 MATCH, 45 MISSING, 0 MISMATCH (`TALLY` lines from my script).
- **Tree-side rows (49):** 4 match, covering 2 unique paths (`1_Vision.md` and `3_Engineering.md`). 45 are missing, covering 35 unique paths: 26 under `exchange/instruction-five-body-successor-20261008/` and 9 under `exchange/store-local-enrollment-20261008/…`. Neither directory exists on main. The file system and git at `a2eed0dfb` agree on every row.
- **Package rows (11):** all match, but only by construction, because I copied those bytes in.
- **Check that the script can find matches:** run against T it gives 60 MATCH in the file system, the same as INV-A.

**The replaced operand.** The private parent and the tree (frozen `P` = "root original qualified owned0700 nonsymlink private parent…") are both replaced by the repository checkout root. That directory is mode 0755, dev 16777229, inode 107351440. `PACKAGE` is `<TREE>/exchange/instruction-control-successor-2026-10-11`. The runtime is unchanged, and its metadata matches the nomination: 102352 bytes, sha256 `9ea22c79…ca9f`. I did not execute it.

**The command** (the frozen template; `~` stands for the redacted home path):
`umask 077` / `set -C` / `PATH=/usr/bin:/bin LC_ALL=C TMPDIR='~/…/q95-successor-4978' '<PY>' -I -S -B '<PACKAGE>/NEXT-BODY-INSTALLER.r1.py.proposed' --case 'BODY_REMOVE_.github/workflows/ai-code-gates.yml' --tree '~/…/q95-successor-4978' --parent '~/…/q95-successor-4978' --parent-dev '16777229' --parent-inode '107351440' --self-sha eba11d62…2a73 > '<OUT>/…stdout.raw' 2> '<OUT>/…stderr.raw'`
- One disclosed change from the template: the two raw output files go to `<OUT>`, outside the repository. The template writes them into `P`, and `P` is now the repository.

**The verdict.** Not run. The refusal, verbatim:

> Permission for this action was denied by the Claude Code auto mode classifier. Reason: [Code from External].

It happened between 15:14:13 and 15:15:44 IST by `date`. What was refused was writing the one-shot runner script.

What the code says would happen (my reading, not observed): the installer would stop at its parent check with `ValueError: parent nomination differs`, because a 0755 checkout root is not 0700. That assumes the runtime check passes, which I did not observe. Behind that check, the first missing source would stop it again. Its first write cannot be reached on this tree.

**A finding for you.**
- **Not read-only by its code.** Your reading says the control is read-only. Its code is not: it writes a capsule of 10 directories and 15 files into `P`. It stays read-only here only because it refuses before the first write.
- **Refuses by construction.** As ruled, the swap makes it refuse by construction on this repository.
- **Ruling-64 stop not triggered.** If it ever passed, it would create only new paths under the repository root, none in the repository's own `.github/`, `evals/` or `tools/`.
- **Clash with the packet.** That outcome would collide with the packet's "no publication of raw captures".

**What remains for the other five controls:**
- Each needs its own founder word.
- Each has its own prepared file and four postimages (25 files in all) that I did not bring.
- Each would meet the same 45 missing rows and the same parent check.
- No capture step can run for any of them before an installation is accepted.

**What I did not do, and why:**
- No run (the refusal above).
- No tests and no oracle: the brief allowed none. `test_fictional_register` and the `check_record` census still need to run at any landing. I did apply `packages/spine/pii.py`'s patterns to all 14 files: no hits.
- No push.
- One slip: I used one `cd` inside a command chain, a read-only step in my scratch directory.

**Revert:** `git -C "/Users/deepankerseth/Work/Libration AI Platform" branch -D claude/q95-successor-4978`, after removing the worktree with `git worktree remove`.

Files are in `/Users/deepankerseth/Work/.libration-platform-worktrees/q95-successor-4978/exchange/instruction-control-successor-2026-10-11/`:
- SUCCESSOR.md

836f4f2006f8ef360dc6ba82a374b5e12a616fde
