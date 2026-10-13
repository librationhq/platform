*Saved verbatim by the orchestrating hand from maker 5092's round-15b SubagentHandback message (R-1 cure6b: the window's origin check hardened to the anchored fetch-and-push block the other windows carry; the self-check's EXPECT recomputed and stable; the three cure6 texts unchanged; the dry run on clone6 green; nine controls; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 03:47 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. Door 5026's round 6 reads the cut next.*

# R-1 cure6b: origin check hardened, dry run on GitHub main clean, all nine controls refuse

**Maker 5092, round 15b. Clock read from `date` (IST): 03:44:12 to 03:45:40, 2026-10-14.**

The new window `free-tree-window-r1-5.cure6b.sh` replaces line 20's unanchored origin check with the anchored fetch-and-push block that STAGING-1's and AC-10's windows carry. Its dry run on clone6 exits 0, and all nine controls refuse with exit 1.

- **The self-check's EXPECT moved:** every hunk after line 20 shifts by 10 lines. It is recomputed and stable when written back in.
- **The three texts are unchanged and need no re-pin.** No cure6 text names a window sha: a grep for every window sha (`a5612d08`, `3cac749b`, `f5b41d12`, `347004ed`) gives 0. The texts only say "the window's sha" generically.
- **cure6's own files are untouched:** window `3cac749b…`, banner `a90c7d8e…`, entry `4f2cfe3e…`, message `cd2c70d4…`.
- **Nothing pushed or fetched,** there were no `gh` writes, nothing was written in H, no module was run, and no `cd` was used in a chain.

## The window diff (cure6 → cure6b)
`diff` gives `5c5 20c20,30 57c67`:
- **Line 5:** the usage line names `free-tree-window-r1-5.cure6b.sh`.
- **Line 20 (removed):** `git remote get-url origin | grep -Eq 'github\.com[:/]librationhq/platform(\.git)?$' || { echo "REFUSE: origin is not the GitHub remote"; exit 1; }`
- **Lines 20–30 (added):**
```
# the origin, anchored for the fetch and the push side alike (round 15b, as STAGING-1's and AC-10's windows hold it: door 5121's A1, door 5074's B1): read whole first, never piped into grep -q
ORIGIN_RE='^(https://github\.com/|git@github\.com:)librationhq/platform(\.git)?$'
ORIGIN_CFG="$(git config --get-all remote.origin.url || true)"   # the configured URL(s), never insteadOf-expanded
[ "$(grep -c . <<< "$ORIGIN_CFG" || true)" = 1 ] && [[ "$ORIGIN_CFG" =~ $ORIGIN_RE ]] || { echo "REFUSE: origin's configured URL is not exactly one GitHub remote: …"; exit 1; }
FETCH_URL="$(git ls-remote --get-url origin)"   # insteadOf-expanded: what ls-remote reads and the gate fetches
if [[ "$FETCH_URL" =~ $ORIGIN_RE ]]; then :; elif [ -n "$DRY_RUN" ]; then echo "  origin: …, rewritten by url.insteadOf to $FETCH_URL for this read (a stand-in, admitted under DRY_RUN only; a real run REFUSES it)"; else echo "REFUSE: origin's fetch URL is not the GitHub remote (an insteadOf rewrite): $FETCH_URL"; exit 1; fi
PUSH_CFG="$(git config --get-all remote.origin.pushurl || true)"   # land.sh pushes to origin and checks no URL itself
while IFS= read -r u; do [ -z "$u" ] || [[ "$u" =~ $ORIGIN_RE ]] || { echo "REFUSE: a configured push URL of origin is not the GitHub remote: $u"; exit 1; }; done <<< "$PUSH_CFG"
[ -z "$(git config --get-regexp '^url\..*\.pushinsteadof$' || true)" ] || { echo "REFUSE: a pushInsteadOf rule would send the gate's push elsewhere"; exit 1; }
PUSH_URLS="$(git remote get-url --push --all origin)"
[ "$PUSH_URLS" = "$FETCH_URL" ] || { echo "REFUSE: origin's push URL(s) …are not its fetch URL $FETCH_URL"; exit 1; }
```
  Dry and real runs refuse the same way, with one exception: under `DRY_RUN` an `insteadOf`-rewritten fetch URL is printed and admitted. Nothing is piped into `grep -q`.
- **Line 67 (was 57):** the EXPECT value, below.

The full diff is in `CUT-DIFF-cure6b-vs-cure6.txt`, which also records the three unchanged text shas.

## The EXPECT result (door 5026's A13)
The self-check is recomputed against the third cut's window, `r1-3/free-tree-window-r1-3-clone.sh` (`993198901f…`, which the window's own pin checks).

- Before: `2,3c2,6 6c9 8,14c11,21 16,22c23,26 24,32c28,38 34,48c40,64 50,51c66,67 54c70,82 56,73c84 75,80c86,91 `
- Now: `2,3c2,6 6c9 8,14c11,31 16,22c33,36 24,32c38,48 34,48c50,74 50,51c76,77 54c80,92 56,73c94 75,80c96,101 `

The hunk structure is the same; only the right-hand line numbers moved. Re-diffing with the new value written in gives the same string. `bash -n` exits 0.

## The dry run (03:44:43, load 4.73; real `gh` showed 0 open PRs)
Command: `DRY_RUN=1 EXPECT_BASE=89416c7b7 RULINGS_SHA=89416c7b7 LANDMSG=<…/dryrun-cure6/land-msg-r1-5.cure6.filled-89416c7b7.txt> bash free-tree-window-r1-5.cure6b.sh <S>/r1-5/clone6`, run as the file. Result: window exit 0. No origin line printed, because clone6's fetch and push URLs are GitHub's with no rewrite.
```
hits 66; unlisted 0
DRY RUN — nothing written. Would insert 51 banner lines + 1 blank (+52 -0) at fix_plan.md line 19, directly under the Now anchor, above: > **⟢ 2026-10-13 · THE RULINGS OF 2026-10-13 JOIN MAIN (RULI
  first: > **⟢ 2026-10-11 · THE CODEX CLOSEOUT AND THE THREE SETTLED ANSWERS JOIN
  last:  > follow; it has not yet been gated.
  longest line 78 chars
Would append 6 lines (+6 -0) to session/HANDOFF_LOG.md after its line 1627: ## 2026-10-11 — records landing: the Codex closeout and the three settled answers join mai
DRY RUN — every refusal passed; the window was not opened
```
Afterwards clone6 still had porcelain 11 (the eleven staged), with `fix_plan.md` and the log untouched.

## The nine controls (`dryrun-cure6b/refusal-controls.txt`; each exit 1)
| control | refusal |
|---|---|
| P1, `__BASE_SHA__` filled and `__RULINGS_SHA__` left | `REFUSE: placeholder left` |
| P2, one word moved | `REFUSE: the message differs from the pinned bytes beyond its two filled shas` |
| P3, `EXPECT_BASE=659efeedd` | `REFUSE: HEAD 89416c7b7 != 659efeedd` |
| P4, the 57-line text's pin `d6962e99…` planted in the rulings line (now line 59), piped | `REFUSE: exchange/RULINGS_2026-10-13.md is not on main as the texts say (added at 89416c7b7 at the pinned bytes, unchanged at HEAD)` |
| P5, the 59-line text's pin `b3483eb5…` planted there, piped | the same refusal |
| P6, a copy of the window with one line added, run as a file | `REFUSE: this window differs from the third cut's beyond the named hunks (or is not run as a file)` |
| O1, a `pushurl` mirror (a local path) | `REFUSE: a configured push URL of origin is not the GitHub remote: <S>/r1-5/dryrun-cure6b/ctl/mirror.git` |
| O2, `url.<local path>.pushInsteadOf` set to the GitHub URL | `REFUSE: a pushInsteadOf rule would send the gate's push elsewhere` |
| O3, a local-path origin (the throwaway's own clone origin) | `REFUSE: origin's configured URL is not exactly one GitHub remote: <S>/r1-5/clone6` |

O1–O3 ran on throwaway `--shared` clones of clone6 under `dryrun-cure6b/ctl/`, which were deleted afterwards ("ctl deleted"). clone6 was never changed: porcelain 11, `fix_plan.md`/log diff 0, origin `https://github.com/librationhq/platform.git`, no `pushurl`, 0 `url.*` rules.

## The shas
| file | lines | sha256 |
|---|---|---|
| `free-tree-window-r1-5.cure6b.sh` | 101 | `5f1f4b28f353ea12ecaafcc5741300c872ceccf96fff04382e2a9fd70566b5ed` |
| `CUT-DIFF-cure6b-vs-cure6.txt` | 46 | `3eb3c98eaf8bc2820acbf619a6ecd0fc28b0904bffb4792f4a709c1a4407915d` |
| `banner-r1-5.cure6.txt` (unchanged) | 1 | `a90c7d8e9b3b2c6e4c944c5aa57fc8bd7ea3b0041df76aad7eee7bbdb1f13230` |
| `log-entry-landing-r1-5.cure6.txt` (unchanged) | 6 | `4f2cfe3e4457ae68ce6ea655fa97d7cc5544bc3fb2eb5caa95f9a1abab82bbb8` |
| `land-msg-r1-5.cure6.txt` (unchanged) | 34 | `cd2c70d45b1b5d04ccee4b9419abd7cc2576047768bcc3be710a380d9f726643` |
| `free-tree-window-r1-5.cure6.sh` (kept) | 91 | `3cac749b98d82d41f4492e14bdcb0a877a1917806e5f31f16f55563a8c87adac` |

**Run command for the hand:** `EXPECT_BASE=<main> RULINGS_SHA=89416c7b7 LANDMSG=<cure6 message filled> bash <S>/r1-5/free-tree-window-r1-5.cure6b.sh <clone>`. Run it as the file, and only after door 5026's round 6 signs.

**Revert:** `rm <S>/r1-5/free-tree-window-r1-5.cure6b.sh <S>/r1-5/CUT-DIFF-cure6b-vs-cure6.txt <S>/r1-5/cure6work/origin_block.txt <S>/r1-5/cure6work/controls_cure6b.sh; rm -rf <S>/r1-5/dryrun-cure6b`.

**Branch pushed:** none.
