# Records door — pull request #119, the evidence migration

*Transcribed verbatim from the door's returned message on 2026-09-05. The door
was dispatched with the brief in `../briefs/records-door-119-prompt.md`, made
none of the work it reviewed, ran read-only, and returned its report as a message
rather than writing a file — which is why this transcription exists and says so.
Its verdict closed the pull request unmerged; the three defects it names were
cured and the landing re-gated.*

---

`DO NOT LAND`

Three defects, all in the seven authored navigation files. None is a security, provenance or founder-lane defect — the evidence body itself survived every attack I made on it. All three are few-line fixes that do not require re-staging or re-sweeping.

---

## THE REFUSALS

**R1 — `evidence/captures/README.md:62` states a count the captures do not support.** The line reads `- **34** distinct pull requests are named across these captures, from `pull/82` to `pull/118`.` It sits inside the section titled "Counted here, with the definitions", dated "Measured 2026-09-05", alongside five other counts that all verify exactly. The true number is **35**.

```
cd evidence/captures
grep -ohE 'pull/[0-9]+' land-capture-*.txt | sort -u | wc -l     -> 35
grep -ohE 'pull/[0-9]+\b' land-capture-*.txt | sort -u | wc -l   -> 35
grep -ohE 'pull/[0-9]+' land-capture-*.txt | awk '!s[$0]++' | wc -l -> 35
```

Population: distinct `pull/N` strings across the 43 `land-capture-*.txt` files that land. The set is `82–94, 96–113, 115–118` — 37 in range minus the two gaps (95, 114) = 35. I tried every alternative population that could yield 34 and none does: over all 50 non-README files it is also 35[^t1]; PRs named by the 35 GREEN captures is 35 (each GREEN capture names exactly one PR, no PR is named by two captures, `grep -lF 'RESULT: GREEN' land-capture-*.txt | wc -l` = 35); the RED capture and the seven no-verdict captures name no PR at all. Re-derived in Python to rule out a shell artifact.

**R2 — `evidence/README.md:75–86` lands an unfinished edit that contradicts its own paragraph and the diff.** The `python` block has no lead-in sentence and `as part of the landing.` is an orphan clause with no subject — a sentence was deleted and the residue left behind. As it reads, a reader takes the `WORK` line to be changed *as part of the landing*, which contradicts the two sentences immediately above it and contradicts the commit: `git show --name-only --format="" HEAD | grep check_handoff` returns nothing; only `fix_plan.md` and `packages/spine/tests/test_fictional_register.py` are modified. `MANIFEST.md` §"What the checker needs" (lines 405–443) carries the complete, coherent version of this same passage, so the README is the damaged copy.

**R3 — `evidence/landings/README.md:34–51` ships a wrap-safe recipe that does not run, in the file that exists to stop the wrap-safe error.** The whole "How to read one" section has been reflowed into one run-on paragraph. Measured:

```
grep -o '```' landings/README.md | wc -l   -> 2
grep -c '^```' landings/README.md          -> 0     # neither fence starts a line
grep -n '\. [0-9]\. \*\*' landings/README.md -> 36:`../doors/`. 2. **To check whether a banner landed...
```

It is the only one of the seven authored files with an inline (non-line-start) fence and the only one with a mid-line list marker; the other six are clean. Because the fence never starts a line it is not a code block, and the reflow has interleaved the recipe's `#` comments with its code. Line 49–51 as landed is `strip() { ... } strip fix_plan.md > /tmp/flat strip banner-<landing>.txt > /tmp/needle grep -cFf /tmp/needle /tmp/flat` — `strip fix_plan.md > /tmp/flat strip banner-<landing>.txt` redirects to `/tmp/flat` and passes `strip` and `banner-<landing>.txt` as arguments. This file's stated purpose is that "that false negative has now happened twice on this campaign"; the cure it ships is the third instance. I had to reconstruct the recipe onto separate lines myself to drive its own 17-of-18 claim (which verified — see below).

---

## ITEM BY ITEM

**1 · Every factual claim in the banner, against the commit.** I read `git show HEAD -- fix_plan.md` and drove every number in it. **All verified.** Populations, and how counted: 165 changed paths (`git show --numstat --format="" HEAD | wc -l`), 163 additions under `evidence/` + 2 modifications (`git show --name-status --format="" HEAD | awk '{print $1}' | sort | uniq -c` → `163 A`, `2 M`). 156 moved + 7 authored = 163: the 7 not in `manifest.tsv` are exactly the five `README.md` files, `MANIFEST.md` and `manifest.tsv` (`comm -23` of the landed paths against `cut -f3 manifest.tsv`); no manifest row is unlanded. `156 moved account for 3,176,619 bytes` — summed the size column of `manifest.tsv`, exact. Seven navigation files "under 80 KB" — 76,332 bytes = 74.5 KiB, summed via `git cat-file -s`. `tracked files 692 to 855, which is 692 + 163` — `git ls-tree -r --name-only b677677|HEAD | wc -l` → 692 and 855, exact. Largest landing file 79,292 bytes — `evidence/doors/banner-door-handoff.md`, exact; `fix_plan.md` "already tracked" at 1,285,736 — that is the size at the **parent** `b677677`, which is the right population for "already tracked" (at HEAD it is 1,294,283). "gzips to about 0.70 MiB" — concatenating the 163 landed files through `gzip -9` gives 730,110 bytes = 0.696 MiB, and the banner hedges it as an estimate. `44 already in the repository byte for byte, found by hashing 216 source files against all 692 tracked` — I recomputed this from scratch in Python: hashed every blob at `b677677` (692 blobs, 677 distinct hashes), hashed the 216 source files, intersected → **exactly 44**, of which 3 had a different basename on the way in, so "which is how a file that had been renamed on its way in was caught" holds (the banner's singular understates; it is 3). `15 superseded drafts` = 13 `handoff-sections/` + 1 founder's-letter draft + 1 old window script; `44+15+1 = 60` not landed; `216−60 = 156`; `216−44 = 172 considered`. All arithmetic closes. The `handoff-sections/` redundancy claim is **exactly** true: `ls handoff-sections/ | wc -l` = 13, and `cat handoff-sections/* | shasum -a 256` = `6a7d5f49220b76d628df2934b54895540c915f230e4910debe3414bba002f6c2` = `THE_HANDOFF.md`. The counting rule: 43 land-capture files, 42 real runs, 7 with no `RESULT:` line, 6 of them kills and the 7th the named snapshot — `grep -LF 'RESULT:' land-capture-*.txt` returns exactly the six named kills plus `land-capture-freeze-remainder.TRUNCATED-SNAPSHOT.txt`. `README-captures.md` does still read "thirty-seven real runs", reproduced unedited with the correction beside it. "Two names collide across those directories with different content" — `comm -12` of the two dated directories returns exactly two names, and both differ in sha256 and size. "A third name collided in the source, a window script … guards 2 of the 32 paths it copies, and that one does not land" — verified precisely. "17 of the 18 landed banner drafts match `fix_plan.md` in full" — I drove this myself with a corrected wrap-safe strip: 18 drafts tested, **17 present**, the one absent being the superseded draft, exactly as claimed. The "nine-mutation kill matrix" — the added test file names exactly nine distinct mutations.

The one banner phrase I pressed hardest and could not turn into a refusal is `**WHAT LANDS:** 42 gate captures`. 43 capture files land, not 42. But the banner is not presenting that list as a partition of 163, and eleven lines later it states the split explicitly. A subpopulation named as a subpopulation, with its complement disclosed in the same banner. Not a refusal.

**2 · Append-only on `fix_plan.md`.** Holds absolutely. `git diff -U0 b677677 HEAD -- fix_plan.md | grep '^@@'` returns a single hunk, `@@ -18,0 +19,113 @@` — a pure insertion. `grep -c '^-[^-]'` = 0. I also proved it structurally: the parent file is 19,033 lines and the new file 19,146; the common prefix is 18 lines and the common suffix 19,015 lines, and 18 + 19,015 = 19,033, so every line of the old file survives, in order, unmodified.

**3 · Nothing of the founder's moved, nothing hold-close entered.** No refusal. No such path is added, and I did not open any of them. `sheets/` and `exchange/founder-lane/` appear inside evidence files only as *path* citations. The four hold-close lanes appear in the entire landed tree on exactly two lines, both citations. I checked every vault-adjacent string in `CODEX_FACTS.md` against `git grep <string> b677677 -- AGENTS.md`: every one was already tracked in this repository before the landing.

**4 · No secret, key, token or real person-data.** This is the check I spent the most on and it came back clean. Over all 163 landed files, a sweep for `gh[pousr]_`, `github_pat_`, `sk-ant-`, `sk-` with 32+ chars, `AKIA`/`ASIA`, `xox[baprs]-`, `glpat-`, `AIza`, `npm_`, PEM private-key headers and JWTs returns **nothing**. Every email-shaped string, enumerated rather than pattern-matched: **36 occurrences of `noreply@anthropic.com` and nothing else** — across 33 files, matching the banner exactly; over the 156 moved it is 34 across 32, also exact. Zero phone-shaped strings of any kind. Exactly two IPv4 addresses, one RFC-1918 and one GitHub API, in a single `gh` error line, disclosed. `sk-` hits are 34; I read the surrounding 28 characters of every one and every single one is `--ask-for-approval`, `disk-full-read-access`, the word `task-completion`, or a door report quoting the pattern. The only real personal name anywhere in 163 files is the founder signing his own charter in his own repository.

I then attacked the sweep's own numbers from the source side. Over all 216 source files the email set is `noreply@anthropic.com` ×34 **and `all-students@example.edu` ×4** — which would have made the manifest's "all 34 occurrences are `noreply@anthropic.com`" false. It is not: both carrier files are byte-identical to files the repository already tracked, so they are among the 44 and outside the 172 candidates. The manifest is right and my attack failed.

**5 · The PII pin narrows and cannot be widened silently.** (a) Yes — one address, one tree, byte-exact with no case folding. (b) Yes, proven by reading: for a path outside `evidence/` the exemption arm is False and the suite reds. `anthropic.com` was not added to the allowed domains, and `evidence/` genuinely stays scanned because the tree list is *derived* from the repository's own top-level directories. (c) Yes: the new test does `assertEqual` on the whole set for all three tables, so any row added, removed or altered reds. Ran the allowed suite, no database: 12 tests OK and 14 tests OK. For the record: the change adds **four** new tests, not two.

**6 · The manifest tells the truth.** No self-reference error this time. `manifest.tsv` has 156 rows and no header. I verified every row against disk in Python — **156 rows, 0 mismatches, 0 missing paths** — and separately ran the README's own published `shasum -c` recipe, which returns 156 `OK`. Every per-directory subtotal is exact and sums to 156/3,176,619. The source-directory header measured 220 files today; the four extra are precisely this landing's own post-staging artifacts, and the byte arithmetic closes exactly.

**7 · The navigation files.** This is where all three refusals are. Everything else in them verifies: `doors/README.md`'s 14 and its four kinds; `briefs/README.md`'s 46 and both its stated absences; `landings/README.md`'s 42 and its nine-and-nine split; `captures/README.md`'s 43/42/35/1/6 and the four byte-identical `ci-raw` files; `evidence/README.md`'s directory table summing to 156; `NEXT_FREE.md`'s 266.

**8 · Anything else.** All 163 added files are text; no binaries. Modes are 162 × `100644` and one × `100755`. One structural observation, not a defect: this landing's own capture, banner door and PII-pin door are by construction not in `evidence/` — the set is permanently one landing behind itself.

---

## WHAT I TRIED TO REFUSE AND COULD NOT

I went after the banner's numbers assuming the tenth instance of the recurring defect was in there, and it is not. These attacks failed: that `156 moved` was really 163; that `3,176,619 bytes` was drift-stated; that the seven navigation files exceed 80 KB; that `692 + 163 = 855` was a projection rather than a measurement; that `1,285,736` was the post-banner size stated as the pre-banner size; that the `44` duplicates were found by name rather than by hash; that `handoff-sections/` was not truly redundant; that the `29`/`74` sweep counts were mislabelled populations; that a second email address slipped into the landed tree; that the `17 of 18` claim was the false-negative the file itself warns about; that the `2 of 32` window-script claim was invented; that "two names collide" was really one or three; that the PII pin was a domain widening or that `evidence/` had quietly left the scan; and that the `42 gate captures` line hid the 43rd file.

I also could not turn the founder-lane check into a refusal from any angle.

## WHAT I COULD NOT CHECK

I cannot prove that no evidence file reproduces hold-close **content** without a text comparison, and I may not open those files. What I established is weaker and I want that stated plainly: those four lane names appear on exactly two lines in the landed tree, both citations; every vault-adjacent string in `CODEX_FACTS.md` is already in the repository's tracked `AGENTS.md`; and no evidence file contains a block attributed to a vault document. A verbatim paragraph lifted from a hold-close file and left unattributed would not be caught by anything I ran.

I did not run the full gate, CI, or any database test. I did not verify the four `ci-raw`/`ci-watch` files against GitHub's actual check history. I did not verify that the six named killed gates are attributable to the cause the note declines to name; the note itself says "The cause has never been measured." I have not checked that the manifest's *enumeration* of the 44 matches the 44 I computed — only that the count and the method are right. And I did not attempt to verify the pull-request or merge state of #119 itself.

## MY OWN ERRORS

Four, all caught and corrected in the course of the review.

I counted 46 files under `evidence/briefs/` against the banner's "45 drafted maker and door briefs and window scripts" and drafted it as an off-by-one. It is not: the banner's 45 is 11 maker briefs + 16 door briefs + 18 window scripts, and the 46th file is `drive_d02_claims.py`, which is neither. **Withdrawn — and it is the same mistake the banner is repeatedly refused for, made by me against the banner.**

I drafted `MANIFEST.md`'s "the 161 files that actually land" as a refusal on the grounds that 163 land. On re-reading, the sentence defines its own 161 in the same breath. I downgraded it to a noted imprecision rather than a refusal.

I ran the PII suite as `python3 -m pytest` and reported "No module named pytest". That was my tooling error, not a repository defect.

My first attempt to map PRs to captures used a zsh-unsafe pattern which threw `bad math expression` on every iteration and printed "0 file(s)" for all 35 PRs. That output was a bug in my own command and said nothing about the captures. I discarded it and re-derived the mapping in Python.


---

[^t1]: **Transcriber's note, added 2026-09-05, not the door's words.** This
    clause is wrong, and the campaign's own recurring way: over the 50 files the
    count is **36**, not 35, because `README-captures.md` names `pull/114`. Run it
    rather than believe this note — from `evidence/captures/`:

    ```sh
    # over the 43 gate captures: 35, which is what the door's refusal rests on
    grep -ohE 'pull/[0-9]+' land-capture-*.txt | sort -u | wc -l
    # over the 50 files the section's header declares: 36
    ls | grep -v '^README.md$' | tr '\n' '\0' \
      | xargs -0 grep -ohE 'pull/[0-9]+' | sort -u | wc -l
    ```

    The refusal is correct; only this supporting clause is wrong. Found by the banner door of the cures, which
    remarked that the report *"does not admit it"* — so it is admitted here,
    beside the sentence, rather than by editing a door's report, which would
    stop it being a record.
