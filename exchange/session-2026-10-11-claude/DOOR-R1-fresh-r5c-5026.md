*Saved verbatim by the orchestrating hand from door 5026's third round-5 SubagentHandback message (the second fold: the cure5c window, its round-5 verdict extended to that sha; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 18:17 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5026, round 5 (§4.8b), second fold: the cure5c window

**My round-5 verdict extends to cure5c at exactly its sha.** That covers the window `a5612d0890353e67af7be9bb7ee0b06b75faa59b620b8046625bfb71cbcd21e0`, with the three unchanged texts and the rulings file at 61 lines, `475970897b525c61…`. No new round is needed. Everything in my round-5 report stands except where noted below.

How I worked: read-only; `DRY_RUN=1` only; no shims; no `cd`. I wrote only under `<S>/5026/r5c/` (filled and control message copies, dry-run outputs, an empty `TMPDIR`). Clock: 18:14:49 to 18:16:11 IST on 2026-10-13 (`date`).

## Measured
**The rulings file** (H) is 61 lines, `475970897b525c618699766b0ce2ab7d438915e6241a73af07807c2008228a6b`.
- Ruling 259 is at line 7, 272 at 39 and 275 at 49. Batches start at lines 5, 15, 25, 35 and 47; the rulings run 259–277; the dated notes are at 57, 59 and 61.
- The class-1 span the message quotes is still verbatim, once, at line 7.
- RULINGS-1's package clone carries the file at `47597089…`.

**The three texts are unchanged:** message `c3f12a49…271f`, entry `7ce9432d…6608`, banner `44c4ffd6…68ca`. All 31 quotations are still verbatim by count against the sources, now including the 61-line file.

**The cure5c window: the two-line equivalence holds.**
- 91 lines. `diff` against cure5b shows `5c5 49c49` only.
- I took cure5b, swapped `b3483eb5…` for `47597089…` and renamed the file in line 5's usage. The result is byte-identical to cure5c (`diff` exit 0).
- Line 49 carries the new pin twice, and no old pin remains. Line 5 now names `land-msg-r1-5.cure5.txt` and `bash free-tree-window-r1-5.cure5c.sh`, so my round-5 A3 is cured.
- The self-check against the third cut's window gives its named hunks; `bash -n` exits 0; `python3 -I -` is kept.

**The probe window.** `diff` against cure5c shows lines 20–21 only, the same two network stubs I judged in round 5.

**The probe clone** `clone-cure5c-probe`: stand-in commit `6efcff0d5…`, parent `659efeedd`, adding only the rulings file at `47597089…`; 11 A. `clone-cure5b-probe` is gone.

**Sentence table** `cure5c` (`875a8ef4…`): 75 rows. Seven lines cite `47597089…`; the old pins appear only in the key line, as history. My round-5 A6 is cured: the key now reads "written at about 17:46 IST, an estimate, not a clock".

## Dry runs
**The real cure5c window on the package clone at `659efeedd`** (both fills `659efeedd`). Exit 1, as it should be, at line 49:
```
hits 66; unlisted 0
REFUSE: exchange/RULINGS_2026-10-13.md is not on main as the texts say (added at 659efeedd at the pinned bytes, unchanged at HEAD)
```

**The probe** (`EXPECT_BASE=6efcff0d5 RULINGS_SHA=6efcff0d5`, my fill). Exit 0:
```
hits 66; unlisted 0
DRY RUN — nothing written. Would insert 35 banner lines + 1 blank (+36 -0) at fix_plan.md line 19, directly under the Now anchor, above: > **⟢ 2026-10-12 · THE RI HARDENER NAMES ITS CATALOGS AND PI
  first: > **⟢ 2026-10-11 · THE CODEX CLOSEOUT AND THE THREE SETTLED ANSWERS JOIN
  last:  > Q93, is planned to follow; it has not yet been gated.
  longest line 78 chars
Would append 6 lines (+6 -0) to session/HANDOFF_LOG.md after its line 1621: ## 2026-10-11 — records landing: the Codex closeout and the three settled answers join mai
DRY RUN — every refusal passed; the window was not opened
```

**Controls on the probe,** all exit 1:
- Base placeholder left → `REFUSE: placeholder left`
- Rulings placeholder left → `REFUSE: placeholder left`
- Tampered word → `REFUSE: the message differs from the pinned bytes beyond its two filled shas`
- Wrong base `659efeedd` → `REFUSE: HEAD 6efcff0d5 != 659efeedd`
- cure5b's pin `b3483eb5…` planted (piped) → `REFUSE: … (added at 6efcff0d5 at the pinned bytes, unchanged at HEAD)`
- cure5's pin `d6962e99…` planted (piped) → the same refusal

Afterwards both clones were untouched: the same HEADs (`659efeedd`, `6efcff0d5`), 11 A, 0 ignored, `fix_plan.md` and log shas `bf531433…` and `244825e2…`, and unchanged mtimes. `TMPDIR` was empty. Open pull requests: 0.

**Checker, trailers and person-data were not re-run.** The texts are byte-identical to the ones I checked in round 5: `check_landing` exit 0, three trailers, person-data only on the attribution trailer.

## BLOCKING

**None.**

## Advisory

- **A1. "Answer other items" (message line 22) is loose for ruling 272,** which answers item 35's road question. Carried from round 5, unchanged.
- **A2. The texts account for door 5026's rounds 1–3 only.** Round 4 (SAFE on cure3) and round 5 are not in them, and the banner and entry still say round 3 "signed the cure". Carried from round 5.
- **A3. The rulings file has now moved twice after being called frozen:** 57 → 59 lines at 17:44, and 59 → 61 lines at 18:12.
  - Each move needed a window re-pin. Any further change before RULINGS-1 lands, a note included, makes cure5c refuse at line 49. That fails safe, but it means another re-pin and another read.
  - The hand should run cure5c only after confirming the file RULINGS-1 lands is `47597089…` and the window's sha is `a5612d08…21e0`.
- **A4. The probe's stub sits inside a named self-check hunk.** Only the window's sha binds its bytes.

## Could not verify
- **A real run of the window, and the gate.** Neither has run.
- **RULINGS-1's landing and its sha.** It does not exist yet.
- **Door 5115's review of the rulings file's own words.** That file's content is outside my mandate. I checked only that every line R-1 cites still holds.
- **The founder's continuation command.** It exists only in the session.
- **That `cut/` equals the live files at 02:58:25.**
- **That the Codex session wrote the Q92 R2 packet.**

SAFE
