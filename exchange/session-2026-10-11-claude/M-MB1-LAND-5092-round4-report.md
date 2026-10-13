*Saved verbatim by the orchestrating hand from maker 5092's round-8 SubagentHandback message (M-MB1-LAND round 4: MB-1's texts re-made for the new order — part one, the base pending; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 18:08 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# MAKER 5092, round 8: MB-1's re-made texts (part one)

MB-1's texts are re-made to cure door 5113's refusal, and the round-8 window passed a dry run on a scratch probe with seven controls refusing.

**Paths.** Everything is under `<S>/mb1-land/`, where `<S>` = `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad`.

**Unchanged:**
- Round 5's files: banner `077799a6db730fa6`, message `526981a1758c1b26`, window `5baa3a1a200cc68d`.
- `clone2`: HEAD `659efeedd`, 41 paths staged, `fix_plan.md` = HEAD.
- H: porcelain 0.

**Not done:** nothing pushed, committed (outside the scratch probe) or gated. The only `gh` call was one `gh pr list` read per window run. No walled path was opened.

**Clock (`date`):** 18:00:47 → 18:07:20 IST, 2026-10-13. I re-read door 5113's report whole (190 lines).

## New files (lines · bytes · sha256/16)
| file | lines | bytes | sha256/16 |
|---|---|---|---|
| `banner-mb1.round8.txt` | 1 | 4591 | `0d8e2e401e64f6ef` |
| `land-msg-mb1.round8.txt` | 25 | 11352 | `889807f666db0487` |
| `free-tree-window-mb1.round8.sh` | 160 | 13780 | `248a9c780a012b51` |
| `round8/evidence/doors/mb-1-2026-10-12/README.md` (A6 draft) | 33 | 5687 | `0e3580fa515e4921` |
| `round8/evidence/makers/mb-1-2026-10-12/README.md` (A6 draft) | 32 | 4552 | `a4754dc17163ebfe` |

The window's full sha: **`248a9c780a012b51e85395b13eb128128797af8267a385a80c751dbea1ac79b6`**. `bash -n` → exit 0.

**Placeholders, exactly the named ones:**
- the banner has `__RULINGS_SHA__` once;
- the message has `__BASE_SHA__` once and `__RULINGS_SHA__` twice: in line 7 and in the basis.

## The 40 paths, measured on a scratch probe
- **How the probe was built:**
  - `git clone --no-hardlinks` of `clone2` into `<S>/mb1-land/probe`, which is HEAD `659efeedd`. Its origin is `clone2`'s local path, so it cannot push anywhere real.
  - Two stand-in commits, as you suggested, made only in the probe by an identity "probe 5092", fictional address:
    - `7a987855a` adds the 59-line rulings file (`b3483eb5…`), RULINGS-1's banner (with a stand-in door path) and its log entry;
    - `b38a0017a` is empty, made with `commit-tree` and `update-ref` so the index was untouched.
- **What I staged on it:**
  - `mb1.diff` with the two shared paths excluded (exit 0, 28 paths);
  - the map regenerated, `--check` byte-equal, `cmp`-equal to `clone2`'s;
  - the register built as main's 760 lines, then the branch's 203, then the round-4 block, `cmp`-equal to `clone2`'s;
  - `clone2`'s ledger and seven records;
  - round 8's two READMEs.
- **Result:** porcelain **40** (30 `A`, 10 `M`), 0 unstaged, 0 ignored. `git diff --cached --shortstat`: `40 files changed, 7123 insertions(+), 148 deletions(-)`.
  - Under `evidence/`: 28 files, +5460 −0.
  - The 9 new evidence files: +1470. The READMEs grew by 2 lines each.
- **The 40 digests** are round 5's 41 minus the rulings file, except the two READMEs: `95a4db348553f9e4` → `0e3580fa515e4921` and `21bf176fe245c4c0` → `a4754dc17163ebfe`.
- **A correction to my own earlier counts (door 5113's A1).** My A/M splits were wrong. The correct splits are 30/9 (round 3), 30/10 (round 4) and 31/10 (round 5). The 40-path package is 30/10.

## The banner, line 1 (`diff`: `1c1`), two edits
1. **A3 and A4.**
   - old: "matrix row M and 3.1.1 (door 5087's A1) owed to the next ledger round."
   - new: "matrix row M and 3.1.1 (door 5087's round-1 A1) are not in this landing, so from this landing until their cure in the next ledger round `main` carries a false row M (`design/ACCESSIBILITY_MATRIX.md:29` names `GET /api/reports/{report_id}`, which this landing removes); in that door's own words, "They must ride this landing, or main carries a false matrix row.""
2. **B1 and B2.**
   - old: "This landing also carries `exchange/RULINGS_2026-10-13.md`, the hand's record of the founder's rulings 259–274 of 2026-10-13, given in session through the question tool and quoted as offered and selected; rule 36 is why it lands here, with the first unit that cites it."
   - new: "The founder's rulings of 2026-10-13 are not carried here: `exchange/RULINGS_2026-10-13.md` landed first, alone, in RULINGS-1 under his ruling 275, at `__RULINGS_SHA__`. It records rulings 259–277, given in session through the question tool, each as the question was asked and the option offered and selected, except ruling 265, his answer on item 42 in his own words, whose reach his ruling 276 settles."

## The message (`diff`: `5c5 7c7 15c15 17c17 19c19 21c21 23c23`)
- **Line 5, base fill:** "applied to main at 659efeedd as one change." → "applied to main at __BASE_SHA__ as one change."
- **Line 5, B3:** "(+203 −0, entries 32a–32e and two notes)" → "(+203 −0, entries 32a–32e and three notes: the one before 32a, the correction and the round-2 note)"
- **Line 5, A1 and A7 and the 40 paths:**
  - old: "This landing also moves the capability ledger's rows (exchange/CAPABILITY_LEDGER.md, +5 −5), carries exchange/RULINGS_2026-10-13.md (added, +45 −0, sha256/16 1ad36a6e443eacf2) and adds 9 files of evidence: 41 paths staged, +7164 −148 (git diff --cached --shortstat)."
  - new: "This landing also moves the capability ledger's rows (exchange/CAPABILITY_LEDGER.md, +5 −5) and adds 9 more files of evidence, so the commit adds 28 files under evidence/ (+5460 −0): 40 paths, 30 added and 10 modified, +7123 −148 (git diff --cached --shortstat, measured on a scratch probe of 659efeedd with a stand-in for RULINGS-1's commit, which changes none of these 40 paths; re-measured when staged on this base)."
- **Line 7:** the old closing sentence ("The rulings file is carried too: … rule 36 is why it lands with the first unit that cites it.") is replaced by three sentences:
  - **A6:** "Each labelled copy's first line calls its original "local, untracked"; that was true when the copies were made at 03:13:30 IST and is stale from 03:14:58 IST, when the hand committed the originals on its local session branch (35ffbfaad, not pushed), and each README says so in a dated note while the copies' first lines stand as made."
  - **B1:** "The founder's rulings of 2026-10-13 are not carried here: exchange/RULINGS_2026-10-13.md (sha256 b3483eb55ae9513cf8077e3872cb59d85dd1a16c905d76d624583ed61642af36) landed first, alone, in RULINGS-1 under his ruling 275 (its line 49), at __RULINGS_SHA__, so it is on main before this landing cites ruling 265 from it, as rule 36 (exchange/STANDING_AUTHORITY.md:143) requires."
  - **B4:** "The Codex pick 474625022, as the branch's register records (its correction note, door 5088's A3): its body says "Nothing had ever run on these bytes before this branch.", where that sentence's source, investigator 5073, said "in any record I found"; and its last line, (cherry picked from commit ed1a78abb92bc3299539648a7369d1f5227869e2), was written by maker 5080, not by git."
    - Both quotes were checked at source: the pick's body lines 26 and 33, and the original of INV-5073.
- **Line 15, A8:**
  - old: "The refusal was recorded first by maker 5080 at 07:23:07 and reproduced by door 5088 at 11:50:05; the pass at 07:23:31 and 11:50:15."
  - new: "Maker 5080's report gives the refusal first at 07:23:07 and the pass at 07:23:31, its own claim, which door 5088 lists under could-not-verify; door 5088 reproduced both itself, at 11:50:05 and 11:50:15."
- **Line 17, two edits:**
  - "…the evidence-cell addition in the ledger, and exchange/RULINGS_2026-10-13.md, for the banner door and the records door to read." → "…the evidence-cell addition in the ledger, and the READMEs' dated notes."
  - **A3 and A4:**
    - old: "A1 (matrix row M and 3.1.1) owed to the next ledger round, and A6 (…) applied in this landing's ledger change;"
    - new: "door 5087's round-1 A1 (matrix row M and 3.1.1) is not in this landing, so from this landing until its cure in the next ledger round main carries a false row M (design/ACCESSIBILITY_MATRIX.md:29 names GET /api/reports/{report_id}, which this landing removes), in that door's own words "They must ride this landing, or main carries a false matrix row."; and A6 (door 5087's round-2 report in J-1.interrupted's evidence cell) is applied in this landing's ledger change;"
- **Line 19, A2:** "Its revert: this one commit, never part of it." → adds "The commit carries no rulings file, so reverting it removes none of the rulings later landings cite."
- **Line 21:**
  - old: "Run on this tree before the gate, by maker 5092 in this clone after staging: …"
  - new: "Run before the gate, by maker 5092, on this package as staged on 659efeedd with the rulings file (41 paths), to be re-run when it is staged on this base: …"
  - The figures that follow are round 5's, unchanged.
- **Line 23, the basis, whole:** `Landing-Basis: founder 2026-09-30 · ruling 144 (exchange/RULINGS_2026-09-30.md:154) · landed unattended under his delegation of 2026-10-13 — ruling 265 (exchange/RULINGS_2026-10-13.md:21, on main since RULINGS-1 at __RULINGS_SHA__; its reach his ruling 276 at :51) — on ruling 13's three conditions (exchange/RULINGS_2026-09-12.md:262): the oracle's verdict in the gate's capture, two checkers that built none of it signed (doors 5087 and 5088 at db89321a7, carried under evidence/doors/mb-1-2026-10-12/), and the basis declared here`. The two trailers are unchanged and contiguous.

**The READMEs (A6).** Each round-8 draft is round 5's README, byte for byte as its head (`cmp`), plus a blank line and one dated note:
> *Dated note, 2026-10-13 (door 5113's A6), written by maker 5092: … calls its original "local, untracked". That was true when the copies were made, at 03:13:30 IST, and is stale from 03:14:58 IST, when the hand committed the originals on its local session branch (`35ffbfaad`, not pushed). The copies' first lines stand as made.*

The originals' add-commit was checked: `35ffbfaad` at 03:14:58 for all three.

## Checks on the texts
- `check_landing.py --message` on a **filled copy** (base `b38a0017a`, rulings `7a987855a`): exit 0, value not printed. On the unfilled template it is also exit 0, for the record.
- `git interpret-trailers --parse` gives exactly `Landing-Basis Claude-Session Co-Authored-By`.
- Person-data:
  - the banner `[]`;
  - the message without its `Co-Authored-By` line `[]`; the whole message `['email']`, from the trailer only;
  - both README drafts `[]`.

## The window (round 8)
- **Inputs:** `EXPECT_BASE` and `RULINGS_SHA`, each must be 9 hex; `LANDMSG`, a filled copy; an optional clone argument, defaulting to `<S>/mb1-land/clone3`.
- **HEAD:** `git rev-parse --short=9 HEAD` must equal `EXPECT_BASE`.
- **The rulings guard:**
  - `RULINGS_SHA` is a commit and an ancestor of HEAD;
  - the file is at the pinned bytes `b3483eb5…af36` both at HEAD and at `RULINGS_SHA`;
  - the file is absent at `RULINGS_SHA^`.
- **The package:** EXPECT is the 40 lines and SUMS the 40 digests; the register must be additions-only; `gh pr list --repo librationhq/platform` must show none open.
- **The banner:** the template is pinned (`0d8e2e40…`) and must hold exactly one `__RULINGS_SHA__`, which the window fills itself.
- **The message:**
  - no placeholder may be left;
  - "applied to main at $EXPECT_BASE as one change." must appear exactly once;
  - after that base fill is mapped back, `RULINGS_SHA` must appear exactly twice. Mapping back first is what makes it correct when the base *is* RULINGS-1's commit;
  - with both fills mapped back, its sha must equal the pinned template (`889807f6…`).
- **The anchor** is RULINGS-1's phrase `THE RULINGS OF 2026-10-13 JOIN MAIN`. The banner goes in insertion-only, under `DRY_RUN`, and the read-back expects a residue of 41.

**Dry run, verbatim** (probe, `EXPECT_BASE=b38a0017a RULINGS_SHA=7a987855a`, 18:05:56):
```
DRY RUN — nothing written. Would insert 63 banner lines + 1 blank (+64 -0) at fix_plan.md line 19, directly under the Now anchor, above RULINGS-1's banner; longest line 78 chars; the rulings sha 7a987855a
  first: > **⟢ 2026-10-12 · THE RECEIPT'S DOOR OPENS ONE REPORT'S STATUS AND NOTHING
  last:  > measured, and not a weakening relative to `main`.
DRY RUN — every refusal passed; the window was not opened
window dry-run on the probe exit 0
```

**The case where the base is RULINGS-1's own commit.** I moved the probe's HEAD to `7a987855a`, ran with base = rulings = `7a987855a`, and got the same DRY RUN output with exit 0. I then restored HEAD to `b38a0017a`; porcelain is back to 40.

**Controls** (all on the probe, all exit 1):

| # | control | output |
|---|---|---|
| 1 | `EXPECT_BASE=7a987855a` | `REFUSE: HEAD b38a0017a != 7a987855a` |
| 2 | `RULINGS_SHA=b38a0017a` | `REFUSE: exchange/RULINGS_2026-10-13.md already exists at b38a0017a^, so b38a0017a did not add it` |
| 3 | `RULINGS_SHA=659efeedd` | `REFUSE: exchange/RULINGS_2026-10-13.md at 659efeedd is not the pinned bytes` |
| 4 | the unfilled template as `LANDMSG` | `REFUSE: placeholder left` |
| 5 | round 5's makers-README digest (stream-edited copy) | `REFUSE: the staged evidence/makers/mb-1-2026-10-12/README.md is not the packaged file (21bf176fe245c4c0)` |
| 6 | one of the two rulings fills left | `REFUSE: placeholder left` |
| 7 | a filled message with one word changed | `REFUSE: the message differs from the pinned bytes beyond its two fills` |

My first attempt at control 6 used a `sed` without `g`, which filled both occurrences because they sit on different lines, so it passed. I redid it with a single replacement; the result above is the redone run.

## What waits on the base (RULINGS-1's merge)
1. **A fresh clone** (`clone3`) at the merged main, and the 40 paths staged there with round 8's READMEs. Re-measure EXPECT, SUMS, A/M, `--shortstat` and the evidence totals. The probe predicts these hold, because RULINGS-1 changes none of the 40 paths.
2. **The register's integration block** still says "re-made on `659efeedd`". At staging it should name the new base, which moves the register's digest in SUMS.
3. **The anchor phrase** stays RULINGS-1's only if no other banner, R-1's for example, lands between RULINGS-1 and MB-1.
4. **Line 21's runs** are to be re-run on the staged base: the four modules, journeys 1 and 5, `check_source`, archmap and the person-data rule.
5. **The fills:** `__BASE_SHA__` and `__RULINGS_SHA__` in a copy of the message, and the window's real run.

## Not done, and why
- **No staging on a real base, no SUMS pin for it, no window run beyond `DRY_RUN`:** those wait on RULINGS-1's merge.
- **The probe's two commits are scratch-only.** Their origin is `clone2`'s path; never push them. The probe is kept at `<S>/mb1-land/probe` for the staging round; delete it once that is done.
- **`clone2` was not touched:** the brief.
