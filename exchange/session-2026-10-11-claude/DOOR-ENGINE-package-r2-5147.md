*Saved verbatim by the orchestrating hand from door 5147's round-2 SubagentHandback message (the package door on the landing engine's regenerated J6 and STAGING-1 texts, branch claude/landing-engine-5143 at 05815c47a: REFUSED; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 20:24 IST, 2026-10-15. Disclosure: the text below is the agent's own; nothing added or removed. The hand's classification: a refusal on substance (three blocking findings — B1 a false re-cut mark on eight save headers, B2 a miscount, B3 the git-remote substitution beyond ruling 287's selected text, raised as a fork) with seven advisories.*

DOOR 5147, round 2: the package door on maker 5143's round-3 cure (engine `05815c47a`), against the regenerated texts

I built none of the engine, J6 or STAGING-1. This report is report-only, and I hand it back as text.

## STATE
- **Clock (IST, `date`):** opened 19:40:56 and closed 20:22:22 on 2026-10-15.
- **Shas read:**
  - Engine: `05815c47a78d37f600bccc6fcc829970a1514e98`. I cloned it myself under `<S>/5147/r2/engine`.
  - Real main in that clone: `35ce008d8`. The hand's state now records main at `f3ed1644b`; I did not read that.
  - Stand-ins: STAGING-1 `391225148caa70e8eb72783b3aef299c464bde7c`, J6 `f27d91c3abc2a3daf46034d2590a6a3deb2a62d8`.
  - The maker's outputs are `<S>/5143/stg/r3final2/` and `<S>/5143/j6r3/final2/`. Their `r3c`/`r3final` and `out`/`final` siblings are byte-identical to them, file by file.
  - H moved from `1417bc2db` to `e3bbb1de8` (the hand's saves). Porcelain was 0 at the close.
- **What I wrote, all under `<S>/5147/r2/`, deleted at the close** (`ls` afterwards: "No such file or directory"):
  - the engine clone and a detached real-main worktree;
  - `cp -R` copies of both stand-ins and their `stand.git`, each copy's `insteadOf` repointed at my own copy;
  - the dry outputs;
  - the rebuilt records parts;
  - a shared clone used to compare the old and new stand-in trees;
  - helper scripts.
- **What I ran besides the engine's `dry`:**
  - `evals/check_landing.py --message`;
  - the tree's `pii.py`, imported;
  - read-only calls to the engine's `facts.register_number` and `write.wrap_banner`.
- **Load and gate:** both dry runs ran at 19:43–19:44, at loads 4.98 and 3.52, with no capture growing and no `land.sh` running. The parts were measured at 20:21, after RULINGS-2's gate had exited at 20:19 and its capture had stopped at 72,397 bytes.
- **Slips, disclosed:**
  - At 19:54 I started the parts script in the same command that read the load, which was 15.21. RULINGS-2's gate had started at about 19:50. The script did one `git clone --shared` and stopped on a parse error, so nothing was measured. I then waited for the gate. While it ran I did only file reads and `check_landing`.
  - My background waiter's `pgrep -f` pattern looked as if it matched its own command line. I tried to stop it by its own PID; the auto-mode classifier refused that as "Interfere With Workloads". I took no other route, and the waiter exited by itself when the gate ended. That refusal is the founder's to know about (ruling 142).

## The mandate, item by item

**1. B1, the law list: cured.**
- Each message's law list carries every ruling it names with a `file:line`. A script found the named-without-a-line set empty in both messages:
  - J6 names 13, 64, 72, 89, 123, 126, 147, 189, 209, 235, 241, 246, 259, 265, 267, 276, 278, 279, 286, 287 and 290;
  - STAGING-1 names 13, 64, 89, 123, 235, 237, 259, 262, 265, 276, 278, 279, 286, 287 and 290.
- Every listed line heads its ruling on the stand-in. For the engine's own rulings that is RULINGS_2026-10-14.md:7, :9, :31, :33 and :43, and RULINGS_2026-09-12.md:262.
- The entry's sentence "The landing message carries every ruling it cites with its line" is now true.

**2. B2, typed carry claims: cured.**
- Both `not_carried` lists are empty.
- Records door 5142's report and the round-10/11 reports are in the records lanes. The globs match 57 J6 files and 30 STAGING-1 files, and every one is carried.
- No disposition or reason makes a carry claim. R7 is gone.
- "Taken by the hand for the next records landing" is true: `FOUNDER-BATCH-2026-10-11.md` is on main.
- The git-remote redaction is disclosed, but see B3.

**3. B3, the substance: cured, and each new sentence is true at the tip.**
- J6's checker move: Holds.test.tsx loses two base `.toContain` lines, each kept struck (`~~`) beside its replacement, marked "re-pinned 2026-10-11 (J6, ruling 246)".
- J6's merge note, against j6.handoff.json:
  - hunks 1 and 4 keep every line of both sides;
  - hunk 1's pass-1c query and hunk 4's `_UNRENDERED_ENGAGED` loop come before pass 1d's;
  - docstring hunks 2 and 3 keep every word of both sides.
- STAGING-1's checker moves:
  - 7 removed `event_staging` lines across 6 modules, with no assert line removed;
  - `_KEPT_STAGED_FNS = ("a_staged_event_is_kept",)` with a replica-mode leg;
  - `probe_0131_staged_event_is_kept` at apply_harness.py:297;
  - `"0131": []` in test_migrations.py.
- Both quotations are verbatim in 0131: "(computed by the apply harness at apply time)" at :179 and "so its DELETE dies by privilege, 42501, first" at :64.
- Search counts across the five texts: J6 has "struck", "keeps both", "lands second" and "re-pins" present; STAGING-1 has "cleanups", "re-shaped" and "apply harness" present.
- The maker's re-wordings each keep the substance:
  - "The act it widens" still names `record_contact_attempt` in the sentence before it.
  - The DRAFT-mark cites :174 and :27 head rulings 147 and 267.
  - "The basis's ruling" is ruling 262.
  - 42501 now sits inside the header's verbatim quotation.

**4. The advisories.**
- **A1 taken:** no signing door at dry, and r4-5133 and 5140 are in the lanes.
- **A5 taken for ids after an id word.** My probe of 480 alignments with id lists found 0 spelled. My own re-wrap with the windows' `textwrap.fill` differs only where the windows' fill would open a line with a count. The words the engine changed are counts only: J6 13 → thirteen; STAGING-1 6 → six and 27 → twenty-seven. One gap remains (A2).
- **A6 taken:** banner-wrapped.txt is in the stamp's texts and in the PACKAGE (`__main__.py:88`).
- **A8 taken, but the column is wrong in 8 cells** (B1).
- **A9 taken:** cells cut at 200 and 120 characters end in " …", with a note.
- **A10 taken:** "the rest stand in the carried reports".
- **A12 taken:** "the hand's 400,000-byte threshold under ruling 290".
- **A13 taken:** `evidence_dir` is generated (j6-2026-10-15, staging-1-2026-10-15), and a typed one is refused (checks.py:259).
- **A14 taken:** "the unit only appends" holds (+578/−0, +16/−0, +162/−0). The witness inventory holds except one count (B2).
- **A15 taken:** no double spaces.

**5. Counts and facts against the bytes.**
- The numstats, merge sets, ALWAYS/RLS, the migration digest, the bound files and the PS rows all hold, re-measured on the copies:
  - J6: 82/54, 11 files +2,472 −36, 112/64, 0132 last, PS-1 to PS-105;
  - STAGING-1: 28 commits, 18/10, 14 files +948 −22, 110→112, `c429cad1bbebb4e9`.
- **Door lines and advisory headings:** a script checked J6's 36 door lines and 33 advisory headings, and STAGING-1's 17 door lines and 39 advisory headings. Mismatches: 0.
- **Register numbers:**
  - The J6 stand-in reads 38, after 35 MB-1 `ec5304067`, 36 APPEALS `c043d6774` and 37 `755669fc8`.
  - The STAGING-1 stand-in reads 34.
  - Real main at `35ce008d8` reads 35 next.
- **Redaction:** J6 17 records with 18 home-path substitutions and 1 remote; STAGING-1 12 records with 37 substitutions and 1 remote.
- **Dates:** 2026-10-15, the stamp's and the clock's.
- **Trailers:** `check_landing` exits 0 on both messages, and `interpret-trailers` reads three trailers in each.
- **New stand-in:** its tree equals the old one's except the register's two heading lines (`git diff --stat e25b4a136 f27d91c3a`: 1 file, 2+/2−).

**6. My own `dry`.**
- Exit 0 on fresh copies of both stand-ins.
- `cmp`: 11 of 11 files per unit are identical to the maker's.
- PACKAGE `a9363a2e7e5bfe97` (STAGING-1) and `9809db11cb280713` (J6).
- The clones' porcelain is 0.

**7. The four records parts, by tools/door.py's rule, measured after the log entry.**
- I rebuilt each part with the carried bytes. All README digests equal my reconstruction.
- J6: 391,676 and 374,494 bytes. STAGING-1: 374,251 and 157,935.
- My entries were 640–715 bytes. The exact template entries are about 804 and 951 bytes for J6, which puts J6's part 1 near 391,802.
- All four parts are under 400,000.

**8. Rule 36, ruling 241, and the fact diffs.**
- **Rule 36:** every cite opens as cited.
- **Ruling 241:** his words appear only as the basis's operative clauses. The one caveat is A5.
- **Fact diffs:** each absence is rightly dropped.
  - STAGING-1 (4 of 337): the AC-10 probe-lineage shas `659efeedd` and `77b93485c`, twice each.
  - J6 (26 of 554):
    - the window and resolver artifacts (`resolve_4956.py`, `free-tree-window-j6.sh:198-209` twice);
    - line cites into door prose, replaced by measured facts or by the "rest stand in" note;
    - round-7 cut history (`claude/j6-recut2-4956` and `fcbbc7b9f`, three times each);
    - the stale `89416c7b7`, three times;
    - stand-in and run shas (`e7cbf35a3`, `850569f16`, `651ea4037`);
    - reflog stamps;
    - relayed run figures (389, 376, 1111, 1109);
    - the narrative "door 5120".

## BLOCKING

**B1. The new README column "its line 1 says" calls 8 save headers re-cut that were never re-cut.**
- The engine's test is `"recut": "re-cut" in lines[0].lower()` (carry.py, `report()`), so any mention of a re-cut on line 1 marks the file. Only five line-1 headers actually say "This header was re-cut at …":
  - DOOR-J6-banner-5129.md, DOOR-J6-banner-r2-5129.md and DOOR-J6-banner-r2-5133.md;
  - DOOR-STAGING1-banner-5121.md and DOOR-STAGING1-banner-r3-5121.md.
- The generated READMEs carry 13 such cells, 8 of them false:
  - **J6 records-1 doors:** DOOR-J6-a-r4-5040.md and DOOR-J6-b-r4-5041.md, whose line 1 says "over J6's re-cut `claude/j6-recut-4956`".
  - **J6 records-2 doors:** DOOR-J6-c-r4-5042.md, same wording.
  - **J6 records-2 makers:**
    - M-J6-4956-round4-report.md ("the re-cut of J6's 24 commits");
    - round7 ("J6 re-cut onto EM-1's unmarked tip");
    - round17 ("door 5129's two re-cut save headers re-pinned", which is about other files);
    - round19 ("re-pinned on the hand's re-cut header", also about other files).
  - **STAGING-1 records-1 doors:** DOOR-STAGING1-records-5135.md ("reads the re-cut package").
- Cure: read the header's own disclosure sentence, not the substring.

**B2. A wrong count: "13 in `web/src/console/Holds.test.tsx` (13 of the module's 43)" (J6 message, banner).**
- The engine's rule (facts.py `witnesses`: `^\s*(?:it|test)\(\s*['"`]`) skips `it.each` tables.
- The module holds 43 `it(` calls plus two `it.each` tables, at Holds.test.tsx:386 (`it.each(ACTS)(…`) and :508 (`it.each(refusalLegs(…))(`). So it defines 45, and runs more.
- The 13 added and the Python counts (33, 6, 6, by `def test_`) hold.
- Cure: count `.each` tables, or name the unit counted.

**B3. The git-remote substitution goes beyond ruling 287's selected text, and every README cites ruling 287 for it.**
- Ruling 287 (RULINGS_2026-10-14.md:33) took the option ending: "Record bytes change only by that one substitution, disclosed."
- The engine now also rewrites a git remote URL's user-at-host form as `<git-remote>` (carry.py `GIT_REMOTE`, commented "the hand's decision on ruling 287"). It does so once each in M-J6-4956-round11-report.md and M-STAGING-1-5100-round10-report.md, which are now carried.
- The record shows this as the hand's decision (STATE-2026-10-11.md, 18:15 entry: "the git-remote URL form redacted at carry so those reports land"), not as the founder's word. None of ruling 259's ten classes covers it.
- Each README's last paragraph says: "the account's home path replaced by `<HOME>` and a git remote URL's user-at-host form by `<git-remote>` where a header line says so (ruling 287)". That cites his ruling for exactly what its text excludes. The per-file headers and the message attribute it correctly, with no ruling named.
- **This is a fork for the founder (law 3).** The options:
  - (1) His word admitting the second substitution, which the READMEs then cite.
  - (2) Within ruling 287 as written: the two reports stay uncarried, named with a reason the field rule admits. That is round 1's shape, and no text rests on them.
- My first recommendation is (2) now; my second is (1).

## Advisory
- **A1. The code lane's composition is the same kind of fork (ruling 279).**
  - Ruling 279's option says the code PR carries "the signing door's and the final maker's reports only". The engine now also carries the ruling-13 signers.
  - The record shows this as the hand's 18:09 decision. My round-1 A11 put it to the founder; the round-3 report calls it "settled by the hand's B1 decision".
  - I do not block on it, because 279's same option promises "rule 38 … kept", and the README gives rule 38 as the authority for the composition. The alternative that keeps 279's letter is to make the signing door the basis's checker.
- **A2. The wrap still spells an id that follows a non-id word.** Across 160 alignments each:
  - "so 0132 (…" became "one hundred thirty-two" 16 times;
  - "last, 0130" became "one hundred thirty" 3 times;
  - "as 32 (HARDENER-1 …" became "thirty-two" 15 times.
  - Neither banner here triggers it. Cure: treat a zero-led or register-list number as an id.
- **A3. The new J6 stand-in's split commit is mislabelled.** `ec5304067` ("MB-1's register entries alone") carries the probe's 48 files, the appeals' re-keyed 0132 among them. So the texts read "0132 (MB-1 `ec5304067`) stays main's last": faithful to the stand-in, false of the units. A real landing is not affected.
- **A4. STAGING-1's #29 is absent** (INV:656, the maker-round sabotage narrative), as are banner #7 and entry #4's "82 refusals". They are rightly dropped as relayed claims. But staging-1.toml's header comment and the round-3 report say "every S and M unit".
- **A5. Ruling 13's engine gloss** (texts.py `ENGINE_GLOSS`) is his selected option's sentence (RULINGS_2026-09-12.md:264–266) reworded without quotation marks. Ruling 241 admits the basis's operative clause; quote it, or cite it by reference.
- **A6. Cosmetic:**
  - J6's message reads "In the hand's words: In packages/…".
  - The makers README says the final maker's report is brought "so the commit holds every report its basis rests on". That is true of the two READMEs together, not of the makers README alone.
- **A7. Code PR sizes by the door's rule** (engine measure, reproduced): J6 277,421 bytes and STAGING-1 157,800, both under 400,000.

## Could not verify
- I could not judge the records-lane texts, because `records` needs the code lane on main. My part sizes use my own reconstruction of each part's entry.
- I did not establish the merged tree's bytes outside the engine's dry; that is the code door's scope.
- Whether the founder has ruled on the 287 and 279 departures beyond the state file I read is not established.
- Real main's next register number after `f3ed1644b` is not read.

REFUSED
