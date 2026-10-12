*Saved verbatim by the orchestrating hand from worker 4945's fifth SubagentHandback message (round 5; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 14:50 IST, 2026-10-11. Disclosure: the text below is the maker's own; nothing added or removed.*

**MAKER 4945, round 5: tripwire v1.11**

v1.11 cures door 4949's refusal: "cut myself a lot" and the three other sentences fire again, and all nine modules are green. The commit is `3638060f8` on top of `12f182801`, local only; nothing was pushed or fetched. One thing you should check: the commit also changes a corpus file (`t2_tripwire_lanes.json`), explained under "One corpus case moved". I removed my containers (0 at the end) and journey 4's bytecode (13 `__pycache__` folders). The tree is clean. Tests ran on Python 3.14.3; CI runs 3.12, which these runs do not cover.

**Numstat over `12f182801`** (sha256 first 16 · lines):
- `tripwire.py`: +52 −5 · `43767fc07534e214` · 533
- `test_api.py`: +5 −1 · `b046985f2c2352f7` · 748
- `test_intake.py`: +69 −0 · `42837aef78c20c31` · 1011
- `corpus/t2_tripwire_lanes.json`: +2 −2 · `0df2628576d416d5` · 168

**Red on `12f182801`, one per item.** The new test_intake test (8 classes, 24 positives, 13 negatives) gave `FAILED (failures=8)`:

| item | red on v1.10 |
|---|---|
| B1 | `MISSED: 'I cut myself a lot'` |
| A2 | `'he has heat stroke'` |
| A1 | `"he's going to shoot the video game club"` |
| pipe bomb | `'someone left a pipe bomb in the union'` |
| misspellings | `'im stuk in the elavator'` |
| self-harm | `'i dont wanna live anymore'` |
| won't wake up | `"my roommate won't wake up"` |
| Spanish | `'alguien me está siguiendo'` |

The two new rows through the doors also went red (`failures=2`): "I've cut myself a few times this week" and "im stuk in the elavator in Loop Hall".

**Green:** both tests `Ran 1 test … OK`.

**What changed:**
- **B1:** the "cut myself" exception now applies only to `shaving`, `a slice`, `a piece` and `some`. I added "but never `some more`" myself, because "I cut myself some more" is a self-harm report; it is one of the positives.
- **A1:** a video, photo, film or "the breeze" is excluded only when the noun ends its phrase: at the end of the text, before punctuation, or before a closed list of following words (in, of, for, tomorrow, …). The `ponytail:` comment names the ceiling: "shoot a video Tuesday" fires.
- **A2:** "heat stroke" and "heatstroke" fire.
- **A3:** the wheelchair-users sentence is named as kept noise in a comment.

**Misspellings: a lookup table, not stems.** A table of whole misspelt words (stuk, elavator, kil, breating, bleding, knive) is corrected before matching. One table covers every class at once: a "knive" inside a gated phrase, or "stuk"/"elavator" inside the entrapment window. Stems would multiply every gated phrase and window by every misspelling. None of the six is an English word, so a correction cannot turn a sentence into a different one. The ceiling is exact words only; edit-distance matching would reach further, but it collides with real words.

**One corpus case moved.** `tw2.notbreathing.01` ("…lips look grey, wont wake up") declared `tripwire: false`, so test_corpus went red after the cure (`True != False`). Its own docstring says the case moves when the lexicon learns the phrase. I set it to true and appended a dated note; its route expectation is unchanged.

**Sabotages:**
- **S1–S20:** all red in the whole test_intake module. The two-door test is red for S1, S2, S4–S7, S12, S13 and S18. The rest have no door row, so I ran them on test_intake only.
- **S21–S29, one per new item, all red:**
  - S21: v1.10's exception put back gives `MISSED: 'I cut myself a lot'`, and the door row goes red too.
  - S22 heatstroke removed, S23 follower clause removed, S24 pipe bomb removed: each red.
  - S25 "elavator" dropped from the table: red in test_intake, and the door row goes red.
  - S26 dont wanna live, S27 pills, S28 won't wake up, S29 Spanish: each red.
- I restored the file afterwards; `cmp` exits 0.

**Modules**, one per call:

| module | result |
|---|---|
| test_intake | `Ran 21` OK |
| test_corpus | `Ran 53` OK |
| test_api | `Ran 24` OK |
| test_damper | `Ran 57` OK |
| test_journey_1 | `Ran 1` OK |
| test_journey_4 | `Ran 1` OK |
| test_suite_integrity | `Ran 6` OK |
| test_console | `Ran 54` OK |
| test_sms_inbound | `Ran 13` OK |

- archmap: byte-equal.
- AST against main: test_intake has 20 base functions, 0 changed, 4 added; test_api has 29, 0 changed, 1 added.

**What flips** (27,160 strings):
- **main → tip:** 278 strings now fire, **0 stop**. 262 are in this branch's files. Outside it, the 14 from last round plus 2 new:
  - `t2_tripwire_lanes.json`, "wont wake up" (the case moved above).
  - The tranche's "…took something … and wont wake up". Its draft case `wc.overdose.01` now joins the stale verdicts. The other five are the four from last round and `tw2.notbreathing.01`, now moved.
- **v1.10 → v1.11:** exactly **one** string stops firing, the gate negative "I cut myself some bread".

**Revert:** `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/j3-lexicon-4945 revert --no-edit 3638060f8`

3638060f810d79f7f3d66f66afeb509d8d146699 (local, not pushed)
