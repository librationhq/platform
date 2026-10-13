*Saved verbatim by the orchestrating hand from the review the CI door identity `libration-door` posted on pull request #328 (CHANGES_REQUESTED, submitted 2026-10-13T13:45:23Z = 19:15:23 IST; read with `gh pr view 328 --json reviews` at 19:22 IST). Disclosure: the text below is the door's own; nothing added or removed. Its two blocking findings (B1, B2) bind the merge under ruling 28; the cure copies the headings it names.*

**libration-door — records door, exit 1 → REQUEST_CHANGES**

# Records door — 659efee..f2e2bda

## THE DOOR'S REPORT

_harness: claude; model served: claude-opus-5-5; effort requested: xhigh; tokens in/out: 19941/48018; notional API cost as the harness reports it: $1.11988_

# Records door: RULINGS-1 (base 659efeedd → head f2e2bda73)

**How this was read.** This invocation gave me no shell, no git, no `gh` and no repository. Every measurement below comes from reading the diff, the name-status, the commit message and the PR body as supplied. Wherever a check needs a tool I did not have, I say NOT ESTABLISHED, NOT AVAILABLE or "I could not verify" rather than passing it.

**Scope of the diff.**
- The name-status lists 3 paths, and the diff has 3 file sections.
- No path falls under `evidence/captures/`.
- Each hunk header agrees with the lines in its hunk:
  - RULINGS: `+1,61`, and I counted 61 lines.
  - fix_plan: 6 base lines → 55.
  - HANDOFF_LOG: 3 base lines → 9.
- I could not run `git diff base...head` to confirm the diff is complete against the repository. Nothing in it shows it is incomplete.

**Embedded instructions.** I found no instruction addressed to this door in the PR body, the commit or the diff.

---

### 1. Shape: PASS

**Paths.** The diff touches exactly the three paths the commit names (`exchange/RULINGS_2026-10-13.md` added, `fix_plan.md`, `session/HANDOFF_LOG.md`). Nothing else changes.

**fix_plan.md is append-only.**
- One hunk: +49 −0, made of 48 lines that open `> ` and 1 trailing blank line.
- There are no `-` lines. All 6 context lines (blank, `## Now (top unchecked item = next pass's work)`, blank, and 3 lines of HARDENER-1's banner) stand in order.

**The inserted block.**
- It is one contiguous blockquote: none of the 48 lines is blank or lacks `>`.
- It is the first block under the `## Now` anchor, after the base blank line.
- It is separated from HARDENER-1's blockquote by the added blank line.

**HANDOFF_LOG.md.**
- +6 −0, and the hunk has no trailing context, so the lines are appended at end of file.
- The 6 lines are: blank, heading, blank, paragraph, blank, paragraph. This matches the commit's "six lines".

**The new file.**
- 61 lines. I counted them myself: 19 ruling paragraphs, 8 headings counting the title, 5 italic paragraphs, and 29 blank lines.

### 2. The doored bytes: NOT ESTABLISHED

- No door report is carried in the evidence, so no door states a sha I can compare against.
- The shas present are the maker's:
  - the file, `475970897b525c61…` in full in the commit, PR and log entry, identical in all three;
  - the banner text, `dec08438…`;
  - the log text, `0c9bee68…`.
- I could not compute any sha256.
- I could not measure the claimed 22,582 bytes. A rough per-line estimate makes it plausible, but plausible is not measured.

### 3. Banner facts, sentence by sentence

| Banner claim | Measurement | Result |
|---|---|---|
| "61 lines" | 61 counted; hunk `+1,61` | ✓ |
| sha `475970897b525c61…` | Equals the first 16 hex of the commit's sha; not computed against bytes | I could not verify |
| "rulings 259–277 … nineteen rulings in five batches" | Bold-number paragraphs: 259–262, 263–266, 267–270, 271–274, 275–277 = 4+4+4+4+3 = 19; no gaps, no duplicates | ✓ |
| "Eighteen … record the question as asked and the option as offered and selected" | Enumerated all 19: every ruling except 265 carries `Question:` and `Selected:`; 265 carries his own words | ✓ (18) |
| "ruling 265 (its line 21)", "item 42" | Line 21 = 265, "Item 42, TERM-1" | ✓ |
| "ruling 276 (its line 51) settles that ruling's reach" | Line 51 = 276, "Ruling 265's reach" | ✓ |
| "three dated notes (a dated note is a paragraph opening `*Dated`)" | Paragraphs opening `*Dated`: lines 57, 59, 61, and no others (lines 3, 45, 55 open `*The` / `*(`); they are the last three | ✓ |
| line 57 (17:33), line 59 (17:44), line 61 (18:12) | Times match each note's opening | ✓ |
| line 45 "called the file the hand's untracked record" | Line 45 text matches | ✓ |
| ruling 275 "(its line 49)" | Line 49 = 275 | ✓ |
| line 61 "corrects … says … records …" | Matches its items (1), (3), (2) | ✓ (not claimed exhaustive; items (4) and (5) are unmentioned) |
| Rule 36 quote at `STANDING_AUTHORITY.md:143-146` | File not in the diff | I could not verify |
| ruling 13 at `RULINGS_2026-09-12.md:262`; ruling 27 at `STANDING_AUTHORITY.md:58` | Not in the diff | I could not verify |
| Door 5113 "its B1, one of four"; door 5115 round-1 A1 "judged it not a block" | Door reports not on main and not carried | I could not verify |
| Banner door report path | Filled (`…DOOR-RULINGS1-banner-r3b-5115.md`); no placeholder token remains in the 48 lines | ✓ |
| "above HARDENER-1's banner" | Context lines confirm | ✓ |
| "neither has landed" (R-1, MB-1) | No repository access | I could not verify |

**B1 — BLOCKING. Door 5113's refusal is retold, not copied.**
- Files: `fix_plan.md` (banner) and `session/HANDOFF_LOG.md` (entry).
- The banner says: "Door 5113 refused MB-1's landing package on that rule, because the package carried this file and its basis cited ruling 265 from it (its B1, …)". The log entry carries the same clause.
- The mandate says an account of another door's refusal must be copied from that door's own text. The only text of door 5113 in the evidence is the heading the commit quotes: "Carrying `exchange/RULINGS_2026-10-13.md` in this landing does not satisfy rule 36, and both texts give rule 36 as the reason for doing exactly that."
- Measured against that heading, the banner and log account:
  - quotes nothing from the door;
  - calls the file "this file", which is the banner's own voice and cannot be the door report's;
  - replaces the heading's second ground (that both texts give rule 36 as the reason for carrying the file) with a ground absent from it ("its basis cited ruling 265 from it").
- The commit message shows the copy was available. The banner and the log entry do not use it.

**B2 — BLOCKING. Door 5115's round-2 refusal is dropped while its aftermath is kept.**
- Files: `fix_plan.md` and `session/HANDOFF_LOG.md`.
- What door 5115 did, according to the commit, is that "its round 2 refused, under the heading 'The landing commits a record that is false about the landing itself, and it departs, without saying so, from the basis written into the option he selected.'" Only then does the commit say the hand put the choice to him at 18:22. The state-notes section his answer sits under is "HIS ANSWER ON THE HOLD".
- What the banner says about door 5115:
  - it keeps the round-1 A1 ("judged it not a block");
  - it keeps the round-2 advisories (A1, A4, A5);
  - it keeps the 18:22 choice and his answer on the hold;
  - it never mentions the round-2 refusal. As written, "the choice" has round-1's "not a block" as its only antecedent.
- What the log entry says: "door 5115 read rule 36's first sentence strictly against this basis, and he kept it when the hand put the choice to him at 18:22 IST". That ties his answer to a ground the commit does not tie it to.
- Effect: a reader of main is told this landing's door found no block, when by the maker's own commit it refused.
- Cure: carry the copied heading in both texts, as the commit already does.

**A1 — ADVISORY. "Corrects … the reach the hand had recorded for ruling 265" over-reads line 57.** Line 57 says the reach "is settled by his ruling 276". Line 51 says the hand's reading "is confirmed by his own selection". This appears in the banner, the log and the commit.

**A2 — ADVISORY (could not judge whether blocking). The payload contradicts the declared basis, undisclosed.**
- Line 57 says the file "stays local until RULINGS-1 lands it on main under ruling 275".
- Line 49 says the basis is "never a ruling this file records". The commit and banner say the basis is "not on ruling 275".
- Line 61 corrects other parts of line 57 but not this clause, and no text discloses the contradiction.
- Whether this is the round-2 refusal's "record that is false about the landing itself", and whether his 18:24 answer reaches it, is in files not on main.

**A3 — ADVISORY. "Merge waits on its signature" misdescribes this door.** The banner, log and commit all say "the merge waits on its signature too", counting this door toward the "two checkers" of "ruling 27". By my standing terms, my approval gates nothing and is evidence for a named human. I could not verify that ruling 27 at :58 imposes a two-signature requirement. As I hold ruling 28, two signatures are a proviso for the case where a checker could not judge.

### 4. Commit = PR

- **Commit body against PR body.** I read them paragraph by paragraph, including all three shas and the trailers, and found no difference. Byte equality was not measured by tool.
- **Commit body against the landing message.** No separate landing-message file was supplied: NOT ESTABLISHED.
- **Subject against PR title.** The PR title was not supplied: NOT ESTABLISHED.
- **Commits in range.** One, `f2e2bda73…`, equal to the head.

**A4 — ADVISORY. The banner is not "one line".** The commit calls `banner-rulings1.txt` "one line" with one placeholder. The inserted banner is 48 physical lines, so the inserted bytes are not that file plus a filled placeholder. The rewrap is undeclared. I could not verify either sha.

### 5. Nothing of his: PASS

- **Removed lines.** The diff has 0 `-` lines across its three hunks, so none can carry ⌁ or ⚑.
- **Protected paths.** No path under `sheets/` or `exchange/founder-lane/` is touched.
- **Founder blanks.** No base line is modified, so no blank of his is filled. The filled placeholder is the hand's own.

**Person data and credentials.**
- I found no "@" in the new file, and no credential value anywhere.
- Ruling 268 mentions an API key as a concept, with no value.
- The trailers carry a Claude session URL identifier and a no-reply co-author address. I report the fact, not the values.

**Ruling 241: could not judge.** Option 1 asks for this file to be "read by a records door under ruling 241".
- Ruling 241's text (`RULINGS_2026-10-11.md:29`) is not in the evidence.
- The file carries exactly one quoted span of his own words, ruling 265's reply at line 21.
- On line 59's own paraphrase of 241 ("only the operative clauses that are a landing's basis"), that span is not yet a basis of any landing on main. Line 61 (4) says so itself.

### 6. The capture: NOT AVAILABLE

There is no capture in CI. The PR number was not supplied. NOT AVAILABLE, not failed.

### 7. The model that judged: NOT ESTABLISHED

- The repository door's review and its meta line (`model served: …`, effort) are not in the evidence.
- I could not read `gh variable list` for `DOOR_MODEL` or `DOOR_EFFORT`.
- This records door's environment names Opus 5.5 (`claude-opus-5-5`). That is the environment's statement to me, not a harness meta line read back. No effort level was stated to me.
- Whether the served model was the most capable the harness could reach that day: the artifacts cannot establish it.
- Ruling 271 records an earlier `DOOR_HARNESS_VERSION` re-point (2.1.263 → 2.1.296). That is a past state, not today's reading.

### 8. The declared basis

**Trailer.** By reading (I did not run `git interpret-trailers`):
- The last paragraph is three `Key: value` lines with no blank between them: `Landing-Basis`, `Claude-Session`, `Co-Authored-By`.
- `Landing-Basis` is in that paragraph, in the form `founder 2026-10-13 · …`.

**Is it his word?** Partly verified, NOT ESTABLISHED.
- The claim is consistent with ruling 275 as recorded at line 49. Option 1's text there reads "its basis your dated word given now plus ruling 13 (on main)".
- That record sits only in this landing's payload. Rule 36's forms for his word are a rulings file at or before the base, or a GitHub item by his account, and neither is present.
- No review or comment by his account is in the evidence.
- The 18:24 state-notes section is not on main.
- A comment by his account on this PR would establish it.

**Ruling 13's conditions.**
- Oracle verdict: NOT AVAILABLE (see check 6).
- Banner door r3b-5115 signed: NOT ESTABLISHED, because the report is not carried.
- Basis declared: present ✓.

**Sealed paths.** I could not read §2.1. The basis is `founder` in any case, so the bar on `unattended` does not arise.

---

### Summary

**Blocking grounds**
- **B1.** Door 5113's refusal is retold in the banner and log, not copied, and with a substituted ground.
- **B2.** Door 5115's round-2 refusal on this landing is omitted from the banner and log, while its non-blocking judgment and the founder's answer on the hold are kept.

Both are measured against the maker's own commit text. The commit carries the copied headings, so both cure by carrying the same copied text into the banner and the log entry.

**Advisories:** A1–A4.

**Not established or not available:** checks 2, 6 and 7, and parts of checks 4 and 8.

RECORDS REFUSED

