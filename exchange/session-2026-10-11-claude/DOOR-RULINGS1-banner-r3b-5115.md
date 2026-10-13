*Saved verbatim by the orchestrating hand from door 5115's round-3 fold SubagentHandback message (its round-3 SAFE extended to RULINGS-1's round-11 bytes — banner dec084382bb6fde2…, message 6553b32caa065129…, window 347487205e882d7d… — by a measured equivalence; this file is the report that names the bytes that land, per the door's own A1); the harness refuses sub-agent report writes; extracted by scratchpad/handback.py at 18:40 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5115, round 3 fold: RULINGS-1's round-11 bytes

- **Model:** Opus 5.5 (`claude-opus-5-5`), as my harness states. The run's effort level is not visible to me.
- **Clock:** every time here was read from `date` (IST). Start 18:38:26. Checks at 18:39:12. Dry runs and controls at 18:39:20. Close 18:39:38.
- **What I wrote:** report-only. Nothing in H or the clone, no fetch, no `gh` write. The window's dry runs made their `gh pr list` read. My scratch is `<scratchpad>/5115/r3b/check_landing.out`.

**My round-3 SAFE extends to these bytes at exactly these shas:**

| file | sha256 |
|---|---|
| banner | `dec084382bb6fde2d3f20e5dc7238042478ec5ad2fb9c836ca4e33676ae66ab8` |
| message | `6553b32caa065129babdcc034ba69c8ef09ef169d439711aacb10217123e2882` |
| log entry (unchanged) | `0c9bee68bcce8ed77912adf5d84f2b884deb043caf3246d6ece5a61f3cfb6d03` |
| window | `347487205e882d7d07e6775767241c8df88f6e7f573450795ea1178373a9716f` |
| payload (unchanged) | `475970897b525c618699766b0ce2ab7d438915e6241a73af07807c2008228a6b` |

One advisory, about which report path fills the banner (A1).

## The mandate, item by item

**Equivalence to the bytes I signed in round 3.**
- The `*.round10.*` copies are exactly what I signed: banner `bc4ee9c8…`, message `954f5d0d…`, log `0c9bee68…`, window `b07b5e23…`.
- The `*.round11.*` copies equal the current files.

**Banner.** A character diff shows exactly two edits:
- **A2.** The "." after "not on ruling 275" became ";", and "Door 5115" became "door 5115".
- **A3.** One sentence was inserted: "Door 5115's round-2 advisories A1 (line 61's "03:13/03:14" wording), A4 (line 21's close paraphrase) and A5 (four local commits carry the quoted forms) are not applied, because the payload is frozen at the bytes R-1's window pins; the file's next batch carries them". Every part checks out:
  - Those are my round-2 A1, A4 and A5, correctly described.
  - My other round-2 advisories were A2, applied in round 10, and A3, moot once the basis reverted.
  - R-1's `free-tree-window-r1-5.cure5c.sh` (`a5612d0890353e67…`) pins `475970897b525c61`, by grep count 1.

**Message.** `diff` gives `5c5` and `7c7` only.
- **Line 5: my round-2 refusal is now quoted by its heading.** The quote is verbatim: `sed -n 76p DOOR-RULINGS1-banner-r2-5115.md | grep -c -F '**B1. The landing commits … he selected.**'` → 1. The cite is `:76` and the file is not on main. Line 5 also carries the same A3 sentence.
- **Line 7:** the banner digest only.
- **Trailer block:** lines 16–19 `cmp`-equal round 10's.

**Log entry and payload.**
- The log entry is byte-equal to round 10's.
- The staged payload is still `475970897b525c61…`: `cmp` against H's file → 0. HEAD is `659efeedd`, and porcelain `--ignored` is exactly `A  exchange/RULINGS_2026-10-13.md`.

**Window.**
- `diff` against round 10 changes only the banner and message pins. Each full sha occurs once.
- SUMS is unchanged, and the log pin is unchanged and present once.

**Text checks.**
- **Checker:** `PYTHONDONTWRITEBYTECODE=1 python3 -P clone/evals/check_landing.py --message …` → exit 0, with output to scratch.
- **Trailers:** `interpret-trailers --parse` → `Landing-Basis`, `Claude-Session`, `Co-Authored-By`.
- **Placeholders:** banner `__BANNER_DOOR__` once; message 0.
- **`pii`:** banner `[]`. The message gives `['email']` from the trailer's address only, and `[]` without that line.
- **His 18:22/18:24 word** is quoted in neither text: case-insensitive grep → 0 and 0.
- **The new table rows M10, M10a and B14c** rest on `D5115R2:76` and on my round-2 A1, A4 and A5. M10 is no longer the hand's save-header.

**Wrap.** With both candidate fills, the banner is 48 lines, the longest 78. No wrapped line opens with a number, list marker, heading or quote.

**Dry runs, both exit 0:**
- with the stand-in: "DRY RUN — nothing written. Would insert 48 banner lines + 1 blank (+49 -0) at fix_plan.md line 19, directly under the Now anchor, above HARDENER-1's banner; longest line 78 chars; … Would append 6 lines (+6 -0) to session/HANDOFF_LOG.md after its line 1621 … DRY RUN — every refusal passed; the window was not opened";
- with `BANNER_DOOR=…/DOOR-RULINGS1-banner-r3-5115.md`, which exists in H, is 104 lines and ends `SAFE`: the identical result.

**Controls, on stream-edited copies piped to `bash`:**
- wrong SHA → `REFUSE: HEAD 659efeedd != e397136c5`, exit 1;
- previous digest `b3483eb55ae9513c` → `REFUSE: the staged … is not the packaged file (b3483eb55ae9513c)`, exit 1;
- `DOOR-RULINGS1-banner-r2-5115.md` → `REFUSE: the banner door's report does not end SAFE: …`, exit 1.

**Afterwards:** `fix_plan.md` (`2aaa958c…`) and the log (`4107a420…`) equal HEAD, and the porcelain is unchanged.

## BLOCKING

**None.**

## Advisory
- **A1. The banner's report path should point at the report that names these bytes.**
  - My round-3 report (`DOOR-RULINGS1-banner-r3-5115.md`) signed banner `bc4ee9c8…` and message `954f5d0d…`, not the bytes that will land.
  - This fold is what signs `dec08438…` and `6553b32c…`. If the banner names only the round-3 file, a records door checking §4.7(2), "the doored files are the doored bytes", will find other shas there.
  - Two cures:
    - Save this fold as its own report and fill `BANNER_DOOR` with its path. `exchange/session-2026-10-11-claude/DOOR-RULINGS1-banner-r3b-5115.md`, for example, matches the window's regex and wraps cleanly (48 lines, no hazard). Door 5026's `DOOR-R1-fresh-r5c-5026.md` is the precedent.
    - Or append this fold to the round-3 file so that its last line is still `SAFE`.

## Could not verify
- **His words themselves.** Rulings 259–277 and his 18:22/18:24 answer exist only in the hand's records. Under §4.7(8), NOT ESTABLISHED beyond the hand's record.
- **Main after the 17:36 clone.** I did not fetch. The dry runs' `gh pr list` read 0 open PRs at 18:39:20.
- **Out of my lane:** the gate, CI, the real window, the records door and the merge.

SAFE
