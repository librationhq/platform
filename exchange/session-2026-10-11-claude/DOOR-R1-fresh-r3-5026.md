*Saved verbatim by the orchestrating hand from door 5026's round-3 SubagentHandback message (DOOR-R1-fresh round 3 under §4.8b and ruling 272 over R-1's cure2 texts); the harness refuses sub-agent report writes; extracted by scratchpad/handback.py at 12:53 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5026, round 3 (§4.8b, ruling 272): the cure of R-1's fifth cut

**Who checked.** Door 5026, the door that refused the third cut (round 1) and the fifth cut's line 24 (round 2).

How I worked:
- Read-only: nothing edited, committed, pushed or fetched; no `gh` write. My only network reads were the window's `ls-remote` and `gh pr list` in dry run, plus one `gh pr list`.
- The window ran only with `DRY_RUN=1`. No shims.
- No `cd` in any command chain. The walled paths are named here, never opened.
- I wrote only under `<S>/5026/r3/`: the filled and tampered message copies, the dry-run output, the trailer parse and HARDENER-1's path list.
- Model served: `claude-opus-5-5`, per the harness's system text. The effort setting is not visible to me.
- Clock: start 12:40:50 IST on 2026-10-13, dry run 12:45:39 IST (`date`).

## Measured opening
- **H** is at `36d6b11c8`, the hand's own commit. `RULINGS_2026-10-13.md` is 45 lines, `1ad36a6e…`; ruling 272 is at line 39 and batch 4 opens at line 35.
- **The cure files** (lines · bytes · sha256/16), all equal to the maker's figures:
  - message `land-msg-r1-5.cure2.txt` `34 14589 242191987dbe0d0f`
  - log entry `log-entry-landing-r1-5.cure1.txt` `6 3708 02a7201ffe90ba35`
  - window `free-tree-window-r1-5.cure2.sh` `91 11367 f5b41d12dc6304a8`; full sha `f5b41d12dc6304a8f69d279faf2096831a1833219cfb29d4f69adeeb593c6292`
  - sentence table `.cure2.tsv`: 68 rows
- **The fifth cut's files are untouched:** banner `cb2ed56dc49aee77`, original message `156ec8a6…`, original entry `c431c1d4…`, original window `0986978d…`, scan `f8472b84…`, PAYLOAD-SHAS `ead0201e…`.
- **The clone.** HEAD `659efeedd75dd62cc3b7788e26a494ca2550ed14`, one parent `e397136c5`, committer date `2026-10-13T12:20:50+05:30`, subject "…HARDENER-1…".
  - Status: 11 A, `+2647`, 0 ignored.
  - `fix_plan.md` is `bf531433…` (mtime 12:30:02). The log is `244825e2…`, unchanged since 02:57:13.
- **Open pull requests:** `gh pr list` → 0.

## 1. Is my round-2 B1 cured? Yes.
**What line 24 now carries**, read whole against `RULINGS_2026-10-13.md:7` and `:39` and my round-2 report:
- **The class-1 quotation** is verbatim. `grep -cF` over the rulings file finds it once, at line 7.
- **Both conditions I named are now in it:** "after it signed the cut itself and every fact is verified" and "a refusal on a fact, a count, a file or a claim pages the founder".
- **What the quotation leaves out:** class 1's lead phrase and its tail, "the door still binds the merge until it signs". The tail limits nothing the hand claims here, and the message keeps to it ("door 5026 re-reads under §4.8b").
- **"Door 5026 had not signed R-1's cut (its round 1 ended REFUSED)"** is true: `DOOR-R1-fresh-5026.md:186`, `REFUSED`.
- **The over-reading is disclosed:** "read the class more broadly than he granted it". That matches the hand's own question in ruling 272: "door 5026 refused the third cut without ever having signed it, so class 1's loop does not reach it".
- **"Re-asked at 12:20 IST":** batch 4 is headed "asked 12:20 IST on 2026-10-13" (line 35), and ruling 272 is "R-1's road (item 35)".
- **"Chose this road: door 5026 re-checks the cure under §4.8b"** is the selected option's own label. Its description adds "a sign opens the window after #327" and "the record stays honest about the authority". Leaving those out widens nothing.

**My round-2 report as quoted.**
- The B1 heading is verbatim at `DOOR-R1-fresh-r2-5026.md:129` (bold dropped, as for every heading).
- "every payload fact, every state sentence, the window and the pins hold" is verbatim at line 137.
- That report (`4c1d68c2…`) is not on main, and the text says so.

**Quotations and diffs.**
- All 31 quoted fragments in the cured message are verbatim in their sources. The 32nd is a command shape.
- Against the fifth cut, `diff` shows only `22c22` and `24c24`. A word-level diff shows only the changes the maker lists.

**Door 4844's dropped-qualifier class: line 24 now holds none.** The one relay of a founder ruling is a verbatim quotation carrying both of class 1's conditions. Ruling 272 is relayed by its own label.

## 2. My round-2 advisories as applied
- **A1, cured.** Message line 22 now reads "259 to 270, a file not on main", and line 24 reads "(line 1239, not on main)".
- **A3, cured.** The entry's only change (word-level diff) is "the founder's ruling 237 names" → "ruling 237 calls for".
- **A5, cured.** Window line 60 reads `python3 -I - …`, and the dry run ran through it.
- **A4.** The window's sha measures `f5b41d12dc6304a8f69d279faf2096831a1833219cfb29d4f69adeeb593c6292`. Against the fifth-cut window, `diff` shows lines 5, 24, 32, 35–36, 52, 60 and 72 only: the usage line, the entry path, the two pins and `-I`. The self-check against the third cut's window gives exactly the hunks it names; every edit kept its line count.
- **A2, not applied.** See Advisory A2.

## 3. The window, in dry run at the new base
`EXPECT_BASE=659efeedd LANDMSG=<S>/5026/r3/land-msg-cure2-filled-659efeedd.txt DRY_RUN=1 bash free-tree-window-r1-5.cure2.sh`. I made the filled copy with `sed`; it differs from the cure only on line 24. Exit 0:
```
hits 66; unlisted 0
DRY RUN — nothing written. Would insert 30 banner lines + 1 blank (+31 -0) at fix_plan.md line 19, directly under the Now anchor, above: > **⟢ 2026-10-12 · THE RI HARDENER NAMES ITS CATALOGS AND PI
  first: > **⟢ 2026-10-11 · THE CODEX CLOSEOUT AND THE THREE SETTLED ANSWERS JOIN
  last:  > follow; it has not yet been gated.
  longest line 78 chars
Would append 6 lines (+6 -0) to session/HANDOFF_LOG.md after its line 1621: ## 2026-10-11 — records landing: the Codex closeout and the three settled answers join mai
DRY RUN — every refusal passed; the window was not opened
```

**Controls,** all exit 1:
- C2, `EXPECT_BASE=e397136c5` → `REFUSE: HEAD 659efeedd != e397136c5`
- C3, the unfilled cured message → `REFUSE: placeholder left`
- C5, my own tampered copy, which changes "more broadly than he granted it" to "as he granted it" → `REFUSE: the message differs from the pinned bytes beyond its base sha`
- C7, the window fed to `bash` on stdin → `hits 66; unlisted 0`, then `REFUSE: this window differs from the third cut's beyond the named hunks (or is not run as a file)`

Afterwards nothing had changed: still 11 A, 0 ignored; `fix_plan.md` and the log at the same shas and mtimes; `.git/index` mtime 12:30:10; HEAD `659efeedd`. The only writes the window can make are those two files, at its line 81, after every check (read whole in round 2; the cure changed no write).

**R-2 still present on the new main.**
- `git diff --name-only e397136c5 659efeedd` lists 12 paths. None of them is among R-1's eleven or R-2's six, and the log is not among them; `fix_plan.md` is.
- R-2's six files are at their `r2-5` shas at `659efeedd`, 6 of 6.
- The dry run passed every presence check, and R-1's banner goes in above HARDENER-1's.
- Nothing in the texts went stale except the base sha. No text names #327, and the in-flight list is dated to the freeze.

## 4. Ruling 241 and the two quotations: the hand's reading holds
- **The class-1 span is permitted.** Three reasons:
  - Ruling 272, his later and specific word, directs that the fix carry "class 1's two conditions".
  - It is operative: it explains how this landing's hold is cleared.
  - It has the form main already publishes for rulings: option texts as offered, in `RULINGS_2026-10-11.md`, landed by #326.
- **The ruling-272 words** are the option's own label, not in quotation marks, and they are the operative approval of the road.
- **Span-list phrases.** Door 4960's span-list classes hit only the trailer (line 32), as in every earlier cut. Neither new quotation is on that list.

## 5. Checker, trailers, person-data
- **Landing checker.** `python3 -I <clone>/evals/check_landing.py --message land-msg-r1-5.cure2.txt` → exit 0, and the filled copy → exit 0. I did not reprint the value. The checker and `pii.py` are unmodified at HEAD and unchanged by #327.
- **Trailers.** `git interpret-trailers --parse` exit 0, exactly three: Landing-Basis, Claude-Session, Co-Authored-By. The blank line and trailer block are byte-identical to r1-3's.
- **Person-data.** Main's `pii.py`, run over the banner, the cured message, the cured entry and the 11 staged files (14 files): 1 line, message line 34 `['email']`, the attribution trailer.
- **Payload scan.** `scan-r1-5.sh` over the staged clone → `hits 66; unlisted 0`, exit 0.
- **The scan's classes over the texts:** message lines 22, 32 and 33 only, as before.

## BLOCKING

**None.**

## Advisory

- **A1. The cure brought facts dated after the freeze into the message only. The three texts now tell this landing's review history differently.** No fact is false: the banner and entry hold against the freeze they name, and each new message sentence holds against the file it names.
  - **The message's own claim.** It still says "Every state sentence in these texts is read from one freeze … 02:58:25 …; R-2's landing is read from main itself". It now also carries door 5026's round 2 (about 07:33), the 12:20 re-ask and ruling 272. Each names its own file and clock, but the freeze cannot hold them; its line 1239 has round 2 as the plan.
  - **The banner and entry are true only as of the freeze they name.** The banner says door 5026 "refused once" and that the re-cut was "under class 1". The entry says "refused them once" and names two local reports. Both are true at 02:58:25. At landing, door 5026 will have refused twice, ruling 272 will have set the road, and a third report stays local.
  - **Why I do not block.** Round 1's B1 claimed live state of other work (R-2's landing), and the freeze that claim named showed the opposite. Here the later sentences are this landing's own review history, which ruling 272 told the cure to carry, each with its own source. Ruling 272 also scoped the fix to "the one sentence".
  - **A cure, if the hand prefers.** One clause naming these exceptions in the message's freeze sentence, and optionally a clause in the banner and entry. That needs a re-pin and a re-read. A records door applying §4.7(3) may raise it.
- **A2. Two loose ends from round 2.**
  - "This cut answers the door's B1; of its advisories, A2 to A5 and A8…" now follows round 2's mention, so which round it means is unclear. It accounts for round 1's advisories only.
  - Round 2's advisories are not accounted for: A1, A3 and A5 applied; A2 not applied, and why. §4.8b asks that lesser findings not applied be said, with the reason.
  - The stated reason for skipping A2 ("would put a selected option text into the public message") is not forced. The competing reading can be named by class without quoting any option text.
- **A3. The self-check compares hunk headers only.** The hand should check the window's sha `f5b41d12…6292` immediately before the run.
- **A4. The freeze is 02:58:25; the landing comes about ten hours later.** The entry is dated, so it is not false, but a resuming hand will read it as hours stale.

## Could not verify
- **A real run of the window, and the gate.** Neither has run; I ran only the dry run.
- **The founder's continuation command.** It exists only in the session.
- **His rulings 271–274 beyond the hand's record of them.** The file says it is "the hand's untracked record".
- **That `cut/` equals the live files at 02:58:25.** Only the copies exist.
- **That the Codex session wrote the Q92 R2 packet.** Carried from earlier rounds.

SAFE
