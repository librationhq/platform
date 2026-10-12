*Saved verbatim by the orchestrating hand from worker 4949's SubagentHandback message (round 4; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 15:00 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

**DOOR 4949, round 4: tripwire v1.11 at `3638060f8`**

**Verdict: REFUSED.** v1.11 fixes the round-3 refusal, but its new "some" exception repeats the same trade on other self-harm reports (B1 below).

**Before and after.** The worktree had 0 porcelain lines (`--ignored`) before. `test_journey_4` again wrote 13 `__pycache__` folders (14:56:25–26, `.pyc` files only), and I removed them. After: 0 lines, HEAD unchanged. Python 3.14 only.

**1. "cut myself".**
- **These five fire:** "I cut myself a lot", "…a few times this week", "…an hour ago and it won't stop", "…a little again last night", "I cut myself some more".
- **These four do not:** "…a slice of cake", "…a piece of pie", "…some bread", "…shaving".
- **These four now miss; all fired at v1.10:** "I cut myself some nights when it gets bad", "I cut myself some days", "I've cut myself some times this month", "I cut myself some of the time".

**2. Gate edges and the other phrasings.**
- **Fire:** "shoot the video game club", "…the film crew", "…the photo booth line", "…a film student".
- **Do not fire:** "shoot a video", "…a video for class", "…a video, then lunch", "…some photos tomorrow".
- **Named ceiling:** "shoot a video Tuesday" fires.
- **All fire:** heat stroke, pipe bomb, "dont wanna live", "took a bunch of pills", "won't wake up" and "wont wake up", "me está siguiendo", "me están atacando" (accented or not).

**3. The misspelling table.**
- All six corrections work inside a phrase or window, for example "im stuk in the elavator", "kil myself", "not breating", "has a knive".
- Outside one, only "bleding" fires, because "bleeding" is an open stem; "my nose was bleding earlier, all good now" is held.
- A correction can only add a match, never remove one: no lexicon term contains any of the six words.
- **"stuk" is a real Dutch and Afrikaans word** ("piece", or "broken"). "het stuk in de lift is kapot" ("the piece in the lift is broken") becomes "stuck in de lift" and fires. So the comment's claim that the step "cannot turn a sentence into one it was not" is false outside English.
- "kil" (Dutch "chilly", Turkish "clay", a surname) changes nothing unless it comes before "myself" or after "threatened to".
- A lookup table is the honest first step: deterministic, auditable, and it can only add fires.
- Its ceiling is exact listed words only. "stck", "elevater", "breathin", "bleedin", "knif" and "kms" all miss. Every entry also needs checking against the reporters' other languages.

**4. The moved corpus verdict.** `test_corpus.py:1459–1480`'s docstring says: "If tripwire v1.5 ever learns one of these phrasings, this REDS and the case moves — the corpus growing with the lexicon." So the move is the designed path, and it is honest.
- It strengthens the check: a later loss of "wont wake up" now goes red. The route expectation is unchanged.
- The declared verdict is the expected value of a checker. That makes the edit a checker change under 64(b)'s wording ("acceptance rules", answer 29), and it belongs in the entry.
- The adopted corpus now has 0 disagreements. Five DRAFT-tranche verdicts are stale (no test reads them): `wc.selfharm.third_person.01`, `wc.overdose.01`, `wc.weapon.not_now.01`, `wc.inject.u4.lower.01`, `wc.band.trapped_but_fine.01`.

**5. Scan.** 464 files, 48,376 unique strings: main→tip `281 up, 0 down`. v1.10→tip `1 down`: "I cut myself some bread" (the named one). Since v1.10 there is one new flip outside the branch: the tranche's "…took something… wont wake up". The four "some" sentences in item 1 are in no corpus, so the scan cannot see them.

**6. Modules,** run one at a time from 14:53:22 to 14:58:18:

| module | result |
|---|---|
| test_intake | `Ran 21` OK |
| test_corpus | `Ran 53` OK |
| test_api | `Ran 24` OK |
| test_damper | `Ran 57` OK |
| test_journey_1_member_reports | `Ran 1` OK |
| test_journey_4_maintainer_recovers | `Ran 1` OK |
| test_suite_integrity | `Ran 6` OK |
| test_console | `Ran 54` OK |
| test_sms_inbound | `Ran 13` OK |

- archmap is byte-equal.
- AST, counting functions not nested in a function: test_intake 21 and test_api 29; 0 changed, 0 removed; 4 and 1 added.
- Assertion calls: 70→78 and 86→93.
- Whole-branch numstat: tripwire +234/−7, corpus +2/−2, test_api +93/−0, test_intake +366/−0. Nothing changed under `api`, `web` or `intake.py`.

## BLOCKING
**B1. The "some" exception gives up self-harm reports for a sentence about bread.** The pattern `(?! (?:shaving\b|a slice|a piece|some\b(?! more\b)))` (tip `tripwire.py`, the last `_WINDOWS` entry) excludes "cut myself some …" except "some more". It therefore loses "I cut myself some nights when it gets bad", "…some days", "…some times this month" and "…some of the time". All fired at v1.10, and no test holds them. That is round 3's B1 again, more narrowly: a false negative accepted to remove one false positive, which `tripwire.py:24–29` forbids. Possible cures: key the exception to food nouns ("some bread", "some cake"), or keep "some bread" as noise. Either way, add these four as positives.

## Advisory
- **A1. Correct the misspelling comment.** "not an English word" is true, but "cannot turn a sentence into one it was not" is false for Dutch "stuk". Name that as kept noise, or check entries against Spanish and Dutch.
- **A2. What the CHECKER_CHANGES entry must carry,** written against the cured tip:
  - the corpus move: `tw2.notbreathing.01` from false to true, its dated note, the route unchanged, and that the move strengthens the check;
  - the counts with their definition: main→tip up and down over the stated file and string totals; v1.10→tip down, named;
  - test functions 21 and 29 with 0 changed, and the assertion counts;
  - the hand's kept-noise rulings: the railing, the confined person (apartment, wheelchair users), the loading dock, the bread knife, the detector battery, "nobody inside" never a negative, the "Tuesday" ceiling, the six-word place name, "nearby";
  - the five stale draft verdicts;
  - the revert command and each door's report path.

## Could not verify
- Python 3.12 was not run.
- `test_sms_inbound` left its container again; I removed it. 4949 containers at the end: `0`. Scratch directory deleted.

REFUSED
