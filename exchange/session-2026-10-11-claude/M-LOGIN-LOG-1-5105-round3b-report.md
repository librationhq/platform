*Saved verbatim by the orchestrating hand from maker 5105's round-3b SubagentHandback message (LOGIN-LOG-1: the hand's decisions of 05:05 in the package, the two HAND-CONFIRM lines fixed to 0133 and REG-1's heading literal from 74ecb4351:727, door 5110's round-2 A1 named by heading only, the window re-pinned at e18d91abe5687a7a, fourteen pre-merge controls re-run and refusing; the held runs and the re-stand-in still held; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 08:13 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. The maker's question — whether every left advisory in the message follows the heading-only form — is answered yes in its next brief.*

# MAKER 5105 — LOGIN-LOG-1, round 3b

All five of your decisions are now in the package. Both HAND-CONFIRM lines are fixed values, the window is re-pinned at `e18d91abe5687a7a`, and every control that refuses before the merge was re-run on the new pins and refused as built. As you asked, I ran no module, no `check_pins.py`, and nothing that reaches the merge.

Clock 08:10:21 → 08:12:54 IST, 2026-10-14; load 4.0–4.8. Nothing pushed, no fetch, no `gh` call, nothing written in H or W (both porcelain 0), 0 containers named 5105, no temporary directory left.

## The two lines, before → after (`free-tree-window-login1.template.sh`)

**1. The last migration.**
- Before:
  ```
  # the numbers at the base. HAND-CONFIRM (REG-1's landing form): 0133 is the hand's reading of the migration number
  # REG-1 (39) lands at, after the appeals' 0132; REG-1's branch carries it as 0129. Confirm once REG-1's package fixes it.
  LASTMIG_WANT=0133
  ```
- After:
  ```
  # the numbers at the base: REG-1 (39) lands its migration as 0133 after the appeals' 0132 (its branch carries it as 0129);
  # confirmed by the hand at 05:05 on 2026-10-14 from maker 5103's round-3 report and doors 5107/5108's round-3 reads.
  LASTMIG_WANT=0133
  ```

**2. REG-1's heading.**
- Before:
  ```
  # HAND-CONFIRM (REG-1's landing form): REG-1's register entry heading, as its doored tip 74ecb4351 writes it; if REG-1's
  # landing adds a landing note, its heading joins this check once REG-1's package fixes it.
  ```
- After:
  ```
  # REG-1's register entry heading, as its doored tip 74ecb4351 writes it (git show 74ecb4351:exchange/CHECKER_CHANGES.md,
  # line 727). REG-1's resolver writes no register landing note (main's whole + its 35-line addition), so this heading is
  # the check; confirmed by the hand at 05:05 on 2026-10-14.
  ```
- The embedded `REG1 = "…"` literal (367 characters) is byte-equal to `git show 74ecb4351:exchange/CHECKER_CHANGES.md` line 727. That line is saved as `reg1-heading-74ecb4351.txt` (sha16 `a32f089b75666442`).
- `grep -c HAND-CONFIRM` on the template gives 0.

## Door 5110's round-2 A1: named by its heading only
- **Doors README:** a new bullet, `- **Left:** door 5110's round-2 A1, "**A1. The NOT WITNESSED block does not name file-based application logs.**"`. The heading is verbatim from `DOOR-LOGIN-b-r2-5110.md:120`; nothing stands beside it.
- **Message:** I changed this line too, so the two texts agree. Its old paraphrase and reason ("…is left as named: the branch is frozen at 3fe1f0ee3, and the clause would be a maker round") now read `- door 5110's round-2 A1, "**A1. The NOT WITNESSED block does not name file-based application logs.**" (DOOR-LOGIN-b-r2-5110.md), is left;`.
- **Not changed:** the message's other advisory lines still carry short parentheticals. You applied the heading-only rule to this one item, so I left them; say if they should all follow it.
- Door 5029's report stays carried (decision 1). No text changed for decision 4; c13 remains the window's check.

## The pins (`pin_5105.py`)

| file | sha16 |
|---|---|
| `free-tree-window-login1.sh` | `e18d91abe5687a7a` (375 lines) |
| `free-tree-window-login1.template.sh` | `1558bfe59fdd5f6b` |
| `land-msg-login1.txt` | `fe1194295cb82637` |
| `README-doors-login1.md` | `eca61593d900d9d9` |
| `banner-login1.txt` (unchanged) | `02c6ac6fb62542d8` |
| `log-entry-landing-login1.txt` (unchanged) | `2780fd18e524aa29` |
| `README-makers-login1.md` (unchanged) | `8331bfc1b4e07e0d` |
| `resolve_5105.py` (unchanged) | `eed1770894286f03` |
| `carry-fixed.txt` (unchanged) | `1b2f9d317e32dca5` |
| `SUMS-login1.txt` (26 rows) | `e6212b91fa3c2638` |

**Checks on the new bytes:**
- `bash -n` on the window: 0.
- Banner head check: True.
- Both stand-in messages re-filled.
- `check_landing.py --message`, run from stand-in 2's checker (not W): exit 0, `founder 2026-10-13 · rulings 259 (class 6) and 270 (exchange/RULINGS_2…`.
- `interpret-trailers --parse`: `Landing-Basis Claude-Session Co-Authored-By`.
- `quotes_5105.py`: `failures []`.
- Person-data guard (main's `pii.py`): message raw `['email']` (the trailer), net `[]`; banner, entry and both READMEs `[]`.

**Copies re-derived from the new pins** by `controls/rebuild_5105.py`; each differs from the pinned window in exactly 1 line:
- `harness/free-tree-window-login1.realrun.sh` (`24597ba4344cc383`): the insteadOf refusal echoes;
- `harness/window-s1-mig0132.sh` (`bdfea92782eff236`): `LASTMIG_WANT` only;
- `controls/window-c5-last-line.sh` (`7b1a4246fa5e71da`): one row's pinned last line;
- `controls/window-c12-basis.sh` (`0ef3ffb5a724d714`): `PIN_MSG` re-pinned to the "unattended" message.

The control messages were re-filled too. `harness/window-s2-skip-pins.sh` was not re-derived: it records the earlier stand-in 2 run and is superseded by the held full dry run.

## The controls re-run on `e18d91ab` (one per call; each exit 1)

| control | result |
|---|---|
| c2a, the pinned window on stand-in 1 (no REG-1) | `REFUSE: main's last migration is 0132, not REG-1's 0133, so this is not LOGIN-LOG-1's turn` |
| c2b, stand-in 1 with only the migration number changed | `REFUSE: main holds REG-1's register entry heading 0 times, not once, so this is not LOGIN-LOG-1's turn` |
| c1, wrong sha | `REFUSE: HEAD 0a0b9b73d != a79741b9c` |
| c3, main already holds the unit's lines | `REFUSE: main already holds 2 of LOGIN-LOG-1's 2 register lines` |
| c4, tampered carried file | `REFUSE: exchange/session-2026-10-11-claude/DOOR-LOGIN-b-r2-5110.md in the hand's checkout is not the pinned bytes` |
| c5, wrong pinned last line | `REFUSE: exchange/session-2026-10-11-claude/INV-LOGIN-LOG-1-5093.md does not end with its pinned last line` |
| c6, mirror push URL, real run | `REFUSE: a push URL of origin is not the GitHub remote: https://github.com/someone-else/platform.git` (porcelain 0) |
| c7, pushInsteadOf, real run | `REFUSE: a push URL of origin is not the GitHub remote: <J>/controls/elsewhere.git` (porcelain 0) |
| c8, the pinned window behind insteadOf, real run | `REFUSE: git rewrites origin to <J>/s5b-remote.git (a url.<base>.insteadOf), which is not the GitHub remote` (porcelain 0) |
| c9, message one word off | `REFUSE: the message differs from the pinned bytes beyond its two fills` |
| c11, main moved `.gitignore` | `REFUSE: main moved a sealed path since e397136c595aa51ca14dbf7da33827b55ab3850f, so the unit's seal must be re-derived first: .gitignore` |
| c12, "unattended" basis | `REFUSE: the message's basis does not open with the founder's dated word of ruling 274: unattended · rulings 259 (class 6) and 270 …` |
| c13, real run, python3 without bcrypt (the `-P` form) | `REFUSE: this python3 does not import bcrypt 5.0.0, so the gate's oracle would fail on import; install bcrypt==5.0.0 in it (ruling 270's pin) and record that before the gate` (porcelain 0) |
| c14, a 43-character banner basename | `REFUSE: the banner door's basename is 43 characters; the banner's wrap admits at most 38` |

The guard's own command also admits a correct install. `PYTHONPATH=<scratch site> python3 -P -c '…'` exits 0, and without that path it exits 1. So once you `pip install bcrypt==5.0.0` into the gate's `python3`, the guard passes.

## Still held (waits for "modules ok" and for maker 5103's round 4)
1. Stand-in 2 rebuilt from REG-1's pinned window, run for real on J6's final tip `ef62f2a2f` and J6's round-13 window, once you send REG-1's package state.
2. The pinned window's full dry run on that stand-in, which reaches `check_pins.py`.
3. A real run into a throwaway clone.
4. The module runs: the witness, `test_session`, `test_session_oidc`, `test_health_seam`, `test_section22_seal`, `check_pins.py`, `check_source`, `test_suite_integrity`, and `test_fictional_register` on the landing tree.
5. c10, a conflict marker left after the resolver.
6. The message's run paragraph filled from those figures, then a re-pin and every control re-run once more.

Files are under `<S>/5105/land/`.
