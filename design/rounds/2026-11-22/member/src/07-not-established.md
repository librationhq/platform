
---

# 7. NOT ESTABLISHED

What this brief could not establish. A designer or a judge who relies on one of these says so.

1. **The words of rulings 147, 259 and 346.** They are cited by code and by issues, and their text is not in the work tree (`PRODUCT_RULINGS.md` does not carry them; the `exchange/RULINGS_*.md` files are in history only, and no git command was run). What this brief says of them is what the tree's citations say: 147 gives a derived screen the page mark until he locks it; 259's class 3 puts drafted member sentences under the mark for his weekly lock; 346 deferred this round, and his choice of 22 November lifts that.
2. **Ruling 215's own words.** The tree holds them back and gives the maker's paraphrase.
3. **Whether any present, unmarked sentence was ever seated.** The standing line of the web pages, "Received. Your report is on the record.", the notice page's and the opt-out's sentences: no seating was found in the tree, so they are treated as unseated. His marking on issue #444 says they are his by kind.
4. **The sentence of 21 November 2026** ({{r:S-445-LOST}}) was read from this session's saved copy of the issue's comments, not from the repository and not from GitHub. The branch that carries it was not read.
5. **The code door and her record.** `member_code.py` and `member_record.py` do not exist. What the door's pages serve, how long a sign-in lasts, and what her record's entries hold are taken from ruling 325's table, the registered settings and the architecture's one paragraph.
6. **Whether the framed decisions are decided.** Issues #627 (answers to a contested handling), #630 (the receipt door's throttle) and #631 (the standing question's screen) were read as drafts framed for the founder. No record of a decision on any of them was found. This round draws #631's recommendation because its commission names it.
7. **Anything a browser measures.** Contrast as rendered, target sizes, focus visibility and reflow of the present pages and of any variant. The present pages were read as source only.
8. **The weekly sheet** `exchange/SHEET-DRAFTS.md`, which the receipt door's code cites for its drafts, is not in the tree.
9. **What "what is known" holds** on a notice's page beyond the signed words (ruling 216's unit is not built).
10. **The exact bytes of the third answer** of the question to people beyond the reporter: the sheet gives one line, `Answers: Yes · No · I don't use that place.`, and no code splits it.
11. **Whether the first quotation of the founder in this brief's opening** ("I care about the person reporting a problem, the person in harm's way and the human who must act.") stands in a file: it is taken from this round's commission.
12. **Whether the tree stood still.** While this brief was written, other work changed files in the tree (one test file, compiled Python files, and the root `package-lock.json`). None was this session's: its only commands with the tree as working folder were `node` and `python3`, reading. Every quotation and every sentence was checked against the tree again at the last build, at 07:01 on 22 November 2026 by this machine's clock; a later change to a cited file may move a line number.

## How this brief was made, and its files

`BRIEF.md` is built; it is not edited by hand. Its sources are the eight files of `src/`. `check/extract_words.py` read every sentence of part 1.6 out of the repository and checked each against its source (`check/words.json`). `check/build_brief.py` wrote those sentences into the brief, checked every quotation against its file and lines, and wrote the list of states (`check/states.json`). `check/floor-check.cjs` is the tool of part 3; `check/fixture-pass` and `check/fixture-fail` are its test pages. Nothing in the repository was changed, and no git command was run.

To rebuild after a change to the tree or to `src/`:

`python3 check/extract_words.py [home] <saved issue comments> check/words.json`
`python3 check/build_brief.py [home] src check/words.json BRIEF.md check/states.json`
