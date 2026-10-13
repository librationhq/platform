*Saved verbatim by the orchestrating hand from door 5115's SubagentHandback message (the fresh banner door over RULINGS-1's package — REFUSED on three findings about the payload file's own words); the harness refuses sub-agent report writes; extracted by scratchpad/handback.py at 18:10 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5115 — fresh banner door on RULINGS-1 (the 2026-10-13 rulings file, alone, on main `659efeedd`)

- **Model:** Opus 5.5 (`claude-opus-5-5`), as my harness states. The run's effort level is not visible to me.
- **Clock:** every time here was read from `date` on this machine (IST). Start 17:51:26. Dry run 17:59:48. Controls 18:00:02. Tests 18:02:42 and 18:03:02. Close 18:07:39.
- **What I wrote:** report-only. Nothing in H, nothing in the clone, no fetch, no `gh` write. The window's dry run made its one `gh pr list` read. My scratch files are under `<scratchpad>/5115/` only.
- **Clone at close:** HEAD `659efeedd`. Porcelain is exactly `A  exchange/RULINGS_2026-10-13.md`, with 0 ignored files. `fix_plan.md` (`2aaa958c…`) and `session/HANDOFF_LOG.md` (`4107a420…`) equal their HEAD blobs, before and after.
- **H:** `cmp` of the staged file against H's file was still 0 at 18:07:39. H's tip had moved to `7ee5fbbe1`; the file itself is unchanged.

## The mandate, item by item

**(1) Shape.** Holds.
- Staged set: `git diff --cached --name-status` → `A exchange/RULINGS_2026-10-13.md`, nothing else; porcelain `--ignored` gives that one line.
- `cmp` against H's file → 0.
- 59 lines, 20,989 bytes, numstat `59 0`.
- sha256 `b3483eb55ae9513cf8077e3872cb59d85dd1a16c905d76d624583ed61642af36` on disk and in the index blob.
- SEALED (12 entries, read from `tools/session.py` by `ast`) ∩ staged = `[]`. No walled path is staged.
- EXPECT (window :23) equals the porcelain. SUMS (window :33) `b3483eb55ae9513c` matches.
- Package texts, all matching the brief:
  - banner: 1 line, `9b50728b7850f84d…`
  - message: 19 lines, `6098f0bf1d9ea338…`
  - log entry: 6 lines, `09421054e5e29509…`
  - window: 79 lines, full sha `15075a2cc1d64b6fb39c91f2ce6a199035c7808bcdc32340f65da323c87273f1`
  - sentence table: 43 lines = a key line, a header and 41 rows.

**(2) The payload under ruling 241.**
- **No real person.** `pii.non_fictional_pii` → `[]`; `@` count 0. There are no identifiers of the founder, and no capitalised word in the file is a personal name (76 distinct, all listed and read).
- **Quoted spans enumerated** (regex over straight double quotes, inner escaped quotes kept as content): 84 in all.
  - **78 are question and option texts** at lines 7–53, as offered, selected and not selected. All are hand-written, which lines 45 and 55 say. They are permitted under the #326 precedent: `RULINGS_2026-10-11.md` on main carries them, and door 5062 recorded door 4999's note that "the full texts land in the rulings file anyway". Their nested quotes are hand, rule or door text, never his: a DRAFT sentence (:41), rule 36 (:49), line 21's hand-words (:51) and doors 5028/5029 (:53).
  - **3** are TERM-1's product sentences (:27).
  - **1** is the file quoting its own line 45 (:57).
  - **2 are his own words, both at line 21:**
    - (a) his reply on item 42;
    - (b) a parenthetical after "his goal statement".
  - **6 single-quoted spans**, all inside option texts (DRAFT sentences, 'why not', 'no').
- **Span (a) is operative.** It is the whole of ruling 265 as his act, and ruling 276's selected option (:51) lets MB-1's basis cite 265 once this file is on main. Without it, 265 would be only the hand's paraphrase.
- **Span (b) is not operative, and its source is not established:** see B2.
- **Batch 5's heading (:47) carries no quotation.** It has 0 double or curly quotes; its one quote-like character is an apostrophe. A case-insensitive count for the continuation word's phrases over the whole file is 0. In `583c3e2f7`'s 57-line text, line 47 did carry the quote: a count-only check gave 1 hit and 2 quote marks. `diff 583c3e2f7 e30ee3934` gives exactly `47c47` and `57a58,59`. So line 59's account holds.
- **The three texts carry no quoted span of his words.** Their only quotations are rule 36's recorded text and door 5113's B1 heading.

**(3) Rule 36 over this landing.** My plain answer: naming 265, 275 and 276 as content satisfies the rule's last sentence. That the basis rests on none of them is true only in form, for 275. This is not a block. Reasons:
- **The rulings it cites are all prior.** This landing cites rulings 13 (`RULINGS_2026-09-12.md:262`), 36 (`STANDING_AUTHORITY.md:143`) and 241 (`RULINGS_2026-10-11.md:29`), all present at `659efeedd`.
- **Naming what a record carries is not citing it.** The rule's heading uses "citing" for reliance as authority. Main already has this pattern: `a7faaeeea`, the 2026-09-23 rulings landing, declared in its basis that it "records rulings 53 to 62 of 2026-09-23 and rests on none of them".
- **But the basis's first leg is ruling 275's act.** "His word given in session at 17:31–17:32" is the same act line 49 records as 275. Its only artifact is this landing's own payload, and a records door verifying the `founder` basis under §4.7(8) will read it there. Read strictly, rule 36's first sentence does not let that leg stand on its own.
- **Why that is not a block:**
  - All three texts disclose it openly.
  - The leg is the basis that ruling 275's selected option (1) itself names (line 49). Contesting it collides with his ruling, so it is a fork for him, not a door's fix (START_HERE law 3).
  - It is A1, not a block.

**(4) Every count and claim, against its source.** Every row of the sentence table holds except where B1–B3 below say otherwise.
- **Counts** (measured by script):
  - 19 rulings, `**NNN — `, 259–277, at lines 7, 9, 11, 13, 17, 19, 21, 23, 27, 29, 31, 33, 37, 39, 41, 43, 49, 51, 53;
  - 5 batches at :5, :15, :25, :35, :47, holding 4, 4, 4, 4 and 3;
  - 19 rulings carry `Question:` and 18 carry `Selected`; the exception is 265 at :21;
  - `*Dated` paragraphs at exactly :57 and :59.
- **Line references:** 45, 47, 49 and 51 are what the texts say.
- **Local commits:** `e30ee3934` (17:45:11) holds the 59-line text `b3483eb5…`, and `583c3e2f7` (17:35:11) the 57-line `d6962e99…`. H has no upstream, and all four commits that touch the file are absent from the 17:36 clone of origin (`cat-file -e` exit 128).
- **Quotations:** door 5113's B1 heading is verbatim at its :122. The rule-36 quotation is a substring of `STANDING_AUTHORITY.md:143–146` with the line wraps joined.
- **Other claims:**
  - door 5113's report is not on main;
  - R-1's cure5 texts and MB-1's texts cite the file, and neither has landed;
  - "no code, no migration, no sealed source, no ledger row" holds;
  - no "what follows" sentence claims a run that has not happened.

**(5) Commit = PR shape.**
- `PYTHONDONTWRITEBYTECODE=1 python3 -P clone/evals/check_landing.py --message land-msg-rulings1.txt` → exit 0. Its output went to scratch and is not printed.
- `git interpret-trailers --parse` → `Landing-Basis`, `Claude-Session`, `Co-Authored-By`. The last blank line is line 16 of 19, so the three are contiguous.
- Placeholders: banner `__BANNER_DOOR__` ×1; message 0; log 0.
- `pii.py`: banner `[]`, log `[]`. The message gives `['email']`, and without its `Co-Authored-By` line it gives `[]`. Its second `@` is the literal in line 13's `no "@" in it`.

**(6) The window.** Read whole; it is sound.
- **Design checks:**
  - `SHA=659efeedd`.
  - The fill must match the DOOR-path regex, exist in H and end `SAFE` (:19–21).
  - The anchor `## Now (top unchecked item = next pass's work)` occurs once in `659efeedd:fix_plan.md`, at :17, and HARDENER-1's banner is at :19.
  - Insertion only is asserted, the log entry is append-only and six lines, and read-back of the residue is 3.
  - My replication of its wrap gives 32 lines, the longest 78, with no line opening a list, heading or quote.
- **Dry run, verbatim, with the stand-in (17:59:48):** "DRY RUN — nothing written. Would insert 32 banner lines + 1 blank (+33 -0) at fix_plan.md line 19, directly under the Now anchor, above HARDENER-1's banner; longest line 78 chars; … Would append 6 lines (+6 -0) to session/HANDOFF_LOG.md after its line 1621 … DRY RUN — every refusal passed; the window was not opened" — exit 0.
- **My controls**, each a stream-edited copy piped to `bash`:
  - wrong SHA → `REFUSE: HEAD 659efeedd != e397136c5`, exit 1;
  - previous digest → `REFUSE: the staged exchange/RULINGS_2026-10-13.md is not the packaged file (d6962e99429e8485)`, exit 1;
  - `DOOR-MB1-banner-5113.md` → `REFUSE: the banner door's report does not end SAFE: …`, exit 1.
- **Afterwards:** the blobs equal HEAD and the porcelain is unchanged.

**(7) Second witnesses**, run once each in the clone, `SPINE_TEST_WORKER=5115`, Python 3.14.3, no bytecode written:
- `test_fictional_register`: 13 tests OK. Its subject is `git ls-files`, which lists the staged file.
- `test_stranger`: 34 tests OK.

## BLOCKING

**B1. The payload's dated correction (line 57) states a false history: the line it corrects was never written at 03:14 and was never true.** Line 57 says the "untracked record" line "was true when written at 03:14 IST and false from 03:14:58 IST, when the hand committed the file … (`35ffbfaad`)". Git shows otherwise:
- `git -C H show 35ffbfaad:exchange/RULINGS_2026-10-13.md` is already tracked at 03:14:58 (blob `b3675683…`). It has 33 lines, batches 1–3 only, and 0 occurrences of "untracked".
- The line first appears at `36d6b11c8` (12:28:45) as line 45, closing batch 4, which was asked at 12:20 IST. Its first 33 lines `cmp`-equal the 03:14 text.

So line 45 was written at about 12:2x IST, into a file already tracked for nine hours: it was false when written. The 03:13/03:14 times belong to door 5113's A6 account of MB-1's labelled copies, not to this file. A correction that miscorrects the record it lands with is §8 E-4's class.

Cure (the hand's choice): re-word line 57 before landing, as line 47 was, or append a further dated note. Then re-derive every count and pin that moves: the "two dated notes" count in all three texts, the sha in the window's SUMS, the three text pins, and the message's digests.

**B2. Line 21 carries a second span of his words, which no landing's basis rests on, and its source is not established.** After "his goal statement", line 21 quotes a sentence of his in parentheses. I do not reproduce it here, for the same reason.
- **Ruling 241**, as the file's own line 59 restates it, requires every span of his words other than an operative basis clause to be withheld and cited by reference.
- **Line 59 names only "Ruling 265's quoted reply" as the span that stays.** This one is part of the hand's reading. Line 51 says 265's reach is now "confirmed by his own selection here, not by the hand's reading", so the operative clauses are his reply and 276's selection.
- **The source is not found:**
  - `git grep -F` at `659efeedd` (walls excluded) finds the exact sentence nowhere, and no file I may read in H carries it.
  - The nearest public texts are ruling 99 at `RULINGS_2026-09-24.md:1477` (it lacks one word and runs on) and `CONTINUE-LIBRATION-2026-09-29.md:18/:20`. Neither is verbatim.
- **Either reading needs a cure.** Either it is an unpublished span that 241 withholds, or it is a non-verbatim quotation of a published one (§8, "quotation marks around canon I had compressed").
- **Cure (the hand's choice):** cite the goal statement by reference with a dated note, as line 47 was. Or establish its source and the landing whose basis rests on it, and send that to a door.

**B3. The payload's header (line 3) is false for ruling 265, and no dated note corrects it.** Line 3 says "Each ruling records the question as asked and the option text as offered and selected". Line 21 says 265 was answered "in his own words, not with an option". Door 5113's B2 named exactly this: "The file's own header (line 3) makes the same over-general claim, and its line 21 contradicts it." The 17:33 correction addresses its A6 and 265's reach, but not line 3. This landing's banner and message state the exception correctly, but the record that lands does not. Cure: one clause in the same dated note as B1 or B2.

## Advisory
- **A1. Rule 36: the first leg of the basis rests on ruling 275 in substance, and this collides with his own selection.**
  - The basis disclaims citing 275 "as a ruling", but its founder leg is 275's act. Its only artifact is this payload, which is where §4.7(8) sends the records door to verify it.
  - This is not refused here, because ruling 275's selected option (1) at line 49 names this basis itself. Contesting it is his fork.
  - If the hand wants the authority to rest wholly on prior artifacts, `a7faaeeea` shows the shape: PR-2 (`PRESUMED_RULINGS.md:61`, on main) plus prior rulings, "rests on none of them". Otherwise, bring the question to him in the next batch.
- **A2. In the banner, "the basis below" points at nothing once the banner is in `fix_plan.md`.**
  - What sits below it there is HARDENER-1's banner.
  - Suggest "this landing's commit basis".
- **A3. The account of door 5113's refusal names one ground.**
  - "Refused MB-1's landing package on that rule … (its B1)" is true, but that door had four blocking findings (B1–B4), and its B2 bears on this file (B3 above).
  - Suggest "its B1, one of four" (§3.5, a ground dropped).
- **A4. Line 59's "a delegation that landings cite" is present tense.**
  - No landing on main cites 265. MB-1's unlanded package does, and ruling 276 permits it.
  - Suggest "that MB-1's basis is to cite (ruling 276)", if the line is re-cut for B1 or B2.
- **A5. Timing tension in the payload.**
  - Line 3 says "Recorded at 02:07 IST", while batch 3's heading (:25) says it was answered "at about 02:10 IST".
  - It is hedged with "about", but it is E-11's class. It can share the cure's dated note.
- **A6. Door 5113's "The one counter-precedent is #326" is not exact.**
  - `d4a9d8dae`, the 2026-09-24 rulings landing, cited ruling 89 from the file it carried ("carried in this landing"; the file is absent at its parent, and ruling 89 is at that file's :989).
  - This landing does not relay the claim. Noted so that no later text does.
- **A7. Maker 5092's round-1 report quotes a fragment of the continuation word.**
  - The place is H `exchange/session-2026-10-11-claude/M-RULINGS1-LAND-5092-report.md:88`.
  - It is not in this landing. If that report rides a later records landing, ruling 241 applies to it.

## Could not verify
- **Rulings 259–277, including 275's word at 17:31–17:32, as his word.** They exist only in the hand's record. I read no GitHub artifact. Under §4.7(8), NOT ESTABLISHED beyond the hand's record.
- **The source and exact wording of the "goal statement" sentence at line 21** (B2). I may read no vault path.
- **Main after 17:36.** I did not fetch. The clone was made at about 17:36, and the dry run's `gh pr list` read 0 open PRs at 17:59:48. That `e30ee3934`/`583c3e2f7` are not on origin is established only as of that clone.
- **Option texts "reproduced as offered".** The question tool's returned answers are in no artifact I can read.
- **Out of my lane:** the gate, CI, the real window and the merge.

## Disclosures
- **One pipe hid an exit status.** One `git grep … | cut` printed `exit=0`, which was `cut`'s status (§3.19 class). I re-ran it without the pipe. Nothing changed.
- **Some of his words reached my context only.** A `grep 'goal'` over H's STATE notes printed lines 1269, 1280, 1403 and 1453, which quote his words, and maker 5092's report showed a fragment. None is reproduced here.
- **Scratch files.** My copies of earlier file versions, including `583c3e2f7`'s old heading, were deleted from `<scratchpad>/5115/` at 18:07. What remains is `check_landing.out`, the two test outputs and `banner-wrapped.txt`.
- **One harmless error.** zsh rejected one `echo =====` and nothing else ran differently.

REFUSED
