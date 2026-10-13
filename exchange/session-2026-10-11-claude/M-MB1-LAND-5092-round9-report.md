*Saved verbatim by the orchestrating hand from maker 5092's round-21 SubagentHandback message (MB-1 LAND round 9: the hand's no-summary rule applied — five finding counts struck by removal beside doors' names, the two inside door 5113's quoted verdict kept as the door's words; three pins moved, window 38841ff6…; the dry run on the stand-in; four pin-off controls; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 04:26 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. Door 5126's round 4 reads next; its report is the window's input.*

# MB-1 LAND round 9 (maker 5092, round 21): five finding counts struck, ready for door 5126's round 4

The hand's rule of `STATE-2026-10-11.md:1830` is now applied to MB-1's texts. The five counts are struck by removal only, the window is re-pinned, and every check passed. The dry run on the stand-in exits 0 and all four pin-off controls refuse.

Round 8's files are kept as `*.r8.*` in `<S>/mb1-land/round9/`. Clock read from `date` (IST): 04:24:52 to 04:25:48, 2026-10-14.

**Not done:** nothing pushed, no fetch, no `gh` writes (one `gh pr list` read: 0 open), nothing in H, no `cd` in any chain, no shell variable named `path`.

## The search (all five texts)
I searched for `on <N> finding|sentence|item|count|blocking` and `<N> (blocking) findings` beside a door's name.
- **7 hits.** Five are the phrases you listed.
- **Two are inside door 5113's own quoted verdict** ("REFUSED, on four blocking findings: rule 36, …"), one in the banner and one in the message. They are the door's words, copied, so they stay.
- **Counts of refusals by round stay.**

## Each removal, before → after (`build_r9.py`, each asserted to occur once)
1. **Message.** `Door 5113's four findings, as this landing answers them` → `Door 5113's findings, as this landing answers them`
2. **Entry.** `refused this landing's earlier package on four findings, the first under rule 36` → `refused this landing's earlier package, the first finding under rule 36`. This is your first form; it keeps "under rule 36", the door's own ground.
3. **Doors README.** `Door 5088 refused round 1 on two findings` → `Door 5088 refused round 1`
4. **Doors README.** `Door 5113 refused the earlier landing package on four findings` → `Door 5113 refused the earlier landing package`
5. **Doors README.** `Door 5126 refused this package's round-5 texts on two sentences` → `Door 5126 refused this package's round-5 texts`

The banner and the makers README are unchanged (`cmp` 0 against `*.r8.*`).

## The window diff (round 8 → round 9, `WINDOW-DIFF-r9-vs-r8.txt`)
`41,43c41,43`, the three re-pins only:

| pin | before | after |
|---|---|---|
| `PIN_LOGENTRY` | `db5ad9e1…` | `c5aba717adc23c8007ae6f5bb6097a467761376342365ee23569ba1c1da78351` |
| `PIN_MSG` | `1280632c…` | `f47a29f59bb1592817bf4df3eca7dc4251d2f880b82506f3445bf395e83d9afe` |
| `PIN_README_DOORS` | `6fe84711…` | `1c392820ffffafc203de7cebb097f9071baaa57295c9f605acd7c59f35987fea` |

The window's sha256 is now `38841ff63f9683740ec55ea3ca18c678db8dc134c4f5208840864028934ed9aa` (348 lines). `bash -n` exits 0.

## Runs
**Dry run on the stand-in** (04:25:12, load 3.68).
- Command: `DRY_RUN=1 SKIP_LEDGER=1 EXPECT_BASE=bea2abefc LANDMSG=<filled/land-msg-mb1.r9.stand-bea2abefc.txt> BANNER_DOOR=…/floors/DOOR-AC10-banner-r2-5120.md`. Real `gh`, 0 open PRs.
- Result: window exit 0.
  - The stand-in banner report is admitted under `DRY_RUN` only, as printed.
  - `staged: 43 paths = 30 branch-side + the ledger + 12 carried (33 added, 10 modified)`.
  - The banner is 86 lines plus 1 blank, longest 78.
  - `fix_plan: +87 -0   log: +6 -0`.
  - `residue: 45 lines (the 43 staged + fix_plan + log), as expected`.
  - The log entry's sha256, `c5aba717adc23c80…`, equals its new pin.
- The stand-in's porcelain was 0 afterwards.

**The pin-off controls** (on the stand-in, `DRY_RUN`; each exit 1):

| # | control | refusal |
|---|---|---|
| P1 | message one word off ("findings" → "finding") | `REFUSE: the message differs from the pinned bytes beyond its two fills` |
| P2 | `PIN_MSG` one hex off | `REFUSE: the message differs from the pinned bytes beyond its two fills` |
| P3 | `PIN_LOGENTRY` one hex off | `REFUSE: the log entry is not the pinned bytes` |
| P4 | `PIN_README_DOORS` one hex off | `REFUSE: the doors README is not the pinned bytes` |

The control copies were deleted afterwards; the stand-in's porcelain was 0.

**Message checks.**
- `check_landing.py --message`: exit 0.
- `interpret-trailers --parse`: exit 0. It parses three trailers (Landing-Basis, Claude-Session, Co-Authored-By), and the last blank line is 32 of 35.

**Guard over the changed texts.**
- Message: raw `['email']`, from the trailer only; net `[]`.
- Entry: raw `[]`, net `[]`; 6 lines, 0 at-signs.
- Doors README: raw `[]`, net `[]`.

**Wrap.** For banner basenames of 5 to 42 characters: 86 lines, longest 78, no bad line opening. The banner itself did not change.

## Shas (`SUMS-mb1.txt`, 21 entries)
| file | lines | sha256 (16) |
|---|---|---|
| `land-msg-mb1.txt` | 35 | `f47a29f59bb15928` |
| `log-entry-landing-mb1.txt` | 6 | `c5aba717adc23c80` |
| `README-doors-mb1.md` | 30 | `1c392820ffffafc2` |
| `free-tree-window-mb1.sh` | 348 | `38841ff63f968374` |
| `banner-mb1.txt` (unchanged) | 1 | `174cc31d4842e907` |
| `README-makers-mb1.md` (unchanged) | 23 | `4c66908cd4581de3` |

The sentence table's key gains a ROUND 9 note.

**Revert:** copy each `*.r8.*` back over its live name.

**Branch pushed:** none.
