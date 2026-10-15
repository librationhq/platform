*Saved verbatim by the orchestrating hand from door 5147's SubagentHandback message (the package door on the landing engine's generated texts for J6 and STAGING-1 at 3e564e0f3: REFUSED; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 18:15 IST, 2026-10-15. Disclosure: the text below is the agent's own; nothing added or removed. The hand's classification: a refusal on the engine's generated texts and manifests, the first by this door; the cure is maker 5143's round 3 with door 5146's findings, read by this door's round 2.*

DOOR 5147: the package door on the landing engine's generated texts for J6 and STAGING-1

I built none of the engine, J6 or STAGING-1. This report is report-only, and I hand it back as text.

## STATE
- **Clock (IST, `date`):** opened 17:44:29 and closed 18:12:56 on 2026-10-15.
- **Load before each heavy step:** 4.44 at 17:48, 4.03 at 17:50 (J6 dry), 3.71 at 17:51 (STAGING-1 dry), 2.98 before the part builds. No `land-capture*.txt` outside a repository's `evidence/captures/` changed in the 5–15 minutes before either dry (`find … -mmin`). No `land.sh` or `run_evals` process was running.
- **Shas read:**
  - Engine: `origin/claude/landing-engine-5143` at `3e564e0f347b8e59220407156645f5d6c105840b`. I cloned it myself under `<S>/5147/engine` and `rev-parse` agrees.
  - Real main in that clone: `35ce008d87b58d68e6a5d44430c3bb081102fbbe` (#334).
  - J6 stand-in: `e25b4a1365a902567c33993454c9fc6ea25326e1`. STAGING-1 stand-in: `391225148caa70e8eb72783b3aef299c464bde7c`.
  - H moved under me from `04195f389` to `4fa17511e` to `81b79ec96`, all the hand's saves. Porcelain was 0 at the close.
- **What I wrote, all under `<S>/5147/`, deleted at the close** (`ls` afterwards: "No such file or directory"):
  - the engine clone, plus a detached worktree of it at real main;
  - `cp -R` copies of both stand-ins and their `stand.git`, each copy's `insteadOf` repointed at my own `stand.git` copy;
  - the dry outputs `out/` and `dry.txt`;
  - scratch clones holding the rebuilt records parts;
  - helper scripts in `bin/`.
  - `git merge-tree --write-tree` wrote objects into my stand-in copies only.
- **What I ran besides the engine's `dry`:**
  - `evals/check_landing.py --message`, which the brief names;
  - the stand-in tree's `packages/spine/pii.py`, imported to classify lines;
  - the engine's `facts.register_number`, imported read-only against real main and the two stand-ins.
- **Nothing written** in H, in the maker's worktree or in any package. No fetch into H, no `gh` write, no push.
- **Slip, disclosed:** one helper (`reports.py`) printed four STAGING-1 maker reports' unredacted last lines to my own tool output, and those lines hold the home-directory path. Nothing of it is in this report or in any file.

## The mandate, item by item

**1. Every generated sentence against the bytes.** All of these hold, except the false sentences in B1 and B2.
- **J6** (git on my stand-in copy):
  - `rev-list --count`: all 82, merges 0, predecessor 28, own 54.
  - Trailers: 54 of 54 carry Co-Authored-By naming Claude Opus 5.5.
  - `diff --numstat --no-renames dc0adf8ee ef62f2a2f`: 11 files, all M, +2472 −36. The per-file list and its order equal the message.
  - `merge-tree --write-tree --merge-base=dc0adf8ee`: conflicted set ARCHITECTURE_MAP.md, CHECKER_CHANGES.md, PROVISIONAL_SETTINGS.md and handoff.py. Both-sided but clean: console_api.py and escalation.py. Five files at the tip's blob, as named.
  - 578 and 16 appended lines. One map row added: `web_unrendered`.
  - The handoff pin is `e09b151f7f7db6e0`, equal to the J6 window's `PIN_HANDOFF` (free-tree-window-j6.sh:57).
  - Last migration on main is 0132, last touched by `8d9a76ba6`.
  - ALWAYS/RLS asserted on main: 112/64 (test_migrations.py:1956 and :1962).
  - `stranger_sources.json` binds 14 files and J6 touches none.
  - PS rows on main run 1 to 105, contiguous.
- **STAGING-1:**
  - 28 commits, 0 merges, trailers 18 Opus 5.5 and 10 Fable 5.1 (no commit carries both).
  - 14 files (2 A, 12 M), +948 −22. The numstat list in the message matches git exactly (script: `True`).
  - `merge-tree`: 3 conflicts, 1 clean both-sided file (`db/apply_harness.py`), 10 at the tip. Map rows added: 2.
  - 0131's sha256 begins `c429cad1bbebb4e9`. Main's last migration is 0130. ALWAYS 110 on main and 112 at the tip, RLS 64.
  - These equal what landed in #334 at `35ce008d8`: 28 commits, 18/10, entry 34, ALWAYS 112, the same digest.
- **Register number:**
  - On the J6 stand-in the engine's reader gives 37, after 32 HARDENER-1 #327, 33 `d7e6c0bd2`, 34 `86aa496fb`, 35 `d28928c9f` and 36 `850569f16`. On the STAGING-1 stand-in it gives 34.
  - On real main `35ce008d8` it gives **35** next (32 HARDENER-1 #327, 33 AC-10 #332, 34 STAGING-1 #334).
  - J6 would therefore read 38 only if MB-1, the appeals and EM-1 each land before it as one first-parent commit and nothing else moves the register in between (A2).
- **Door lines:** a script checked 36 of 36 J6 lines and 16 of 16 STAGING-1 lines against each file's line-3 heading (redacted), its last line and its `**B<n>.**` lines. Mismatches: 0.
  - Every B line sits inside its file's `## BLOCKING` section: 5129 r1 at :169, :176, :183 and :185; 5129 r2 at :121; 5133 r3 at :77 and :84; 5042 r4 at :116; 5042 r5 at :117.
- **Advisory headings:** 33 (J6) and 41 (STAGING-1). Each is verbatim, appears once in its file, and sits in an advisory section. The CI door's R6–R8 sit under its own "Further records grounds (all ADVISORY)" heading.
- **Cites:** every file:line cite in both messages opens as cited on the stand-in's main. The one exception is the disclosed hand-checkout cite STATE-2026-10-11.md:1332; main's copy is 427 lines (`wc -l`), as the message says.
- **Basis and trailers:**
  - `RULINGS_2026-10-13.md` sha256 is `475970897b525c61` on both stand-ins and on real main.
  - `check_landing.py --message`: exit 0 for both.
  - `git interpret-trailers --parse` reads three trailers in each message's last paragraph.
- **Dates:**
  - 2026-10-15 is the stamp's date and the clock's.
  - `2026-10-11` and `2026-10-13` in the basis match their rulings files.
  - The evidence-directory dates are typed names (A13).
- **Redaction:** my independent count is J6 16 files and 17 substitutions, STAGING-1 12 files and 37 substitutions. No account name survives redaction in any carried text, and none appears in any generated text.

**2. The substance.** Not identical to §4's units with only the maker's listed edits. See B3.
- The listed edits are present and verbatim-checked:
  - J6's "(17 of the module's 33 tests)" is dropped;
  - J6's escalation.py quote stands at :122;
  - STAGING-1's `42501` is in backticks and in 0131;
  - the "Each refusal is ERRCODE 23514 … own name" quote stands in 0131's header at :72–73, before `BEGIN;` at :149;
  - "Both sort after 0127's …" is verbatim in the unit's register entry.
- Unlisted S and M units are dropped (B3).
- Inside the substance itself no number, date or descriptor is smuggled. The numbers left are code constants, verified at the tip: `UNRENDERED_MINUTES = 2` at release.py:149, `HANDOFF_MINUTES_PER_CONTACT = 2` and `HANDOFF_ATTEMPTS_PER_RUNG = 3` at escalation.py:125–126.
- The typed channels outside the substance check do carry false claims (B2, A7).

**3. Omissions against the hand's texts.**
- **Rightly dropped (relayed figures or narrative):**
  - J6: run times and test counts; the stand-in shas `e7cbf35a3` and `651ea4037`; the reflog stamps; "door 5120 applied rule 38"; the round-7 cut history; the window and resolver references.
  - J6's four line cites into door prose about ruling 123 are replaced by the measured "of the 14 files … it touches none", which is better.
  - STAGING-1: the probe-lineage shas; the sabotage narrative; "82 refusals in a run".
- **Rightly regenerated:**
  - the dates now come from the clock;
  - the stale "main at 89416c7b7 holds PS-1 to PS-103" is now measured on the base;
  - the register number is generated.
- **Derivable, but the engine does not generate it (A14):**
  - the witness inventories (J6-H1 to H13, W-J6-1 to 17);
  - the note that the register's earlier PS-104 lines stand as written;
  - the module's test count.
- **Substance lost:** B3.
- The maker's token "fact diff" (26 of 554, 8 of 337) cannot see these losses, because it matches tokens, not units.

**4. The banner.**
- Head shapes: `**⟢ 2026-10-15 · … (J6, UNDER RULING 246).**` and `(STAGING-1).**`.
- All six sections are present.
- Wrapped lengths: 89 lines for J6 and 70 for STAGING-1, longest 78 in both.
- Every line opens with `> `. No line opens with a digit, list marker, heading, `>`, a quote mark or a pipe. No `@`. Each ends with a blank line.
- **The fill is not once.** My re-wrap of banner.txt with the windows' own call (`textwrap.fill(width=78, initial_indent="> ", …, break_long_words=False, break_on_hyphens=False)`, free-tree-window-j6.sh:407) differs from banner-wrapped.txt in both units:
  - J6 first differs at line 39, where the engine glued a token inside a quotation (no word changed). At banner-wrapped.txt:65 the engine wrote "round five" where banner.txt says "round 5".
  - In STAGING-1, banner-wrapped.txt:29 reads "Ruling two hundred sixty-two commits …" where the hand's substance says "Ruling 262 commits …".
  - See A5.

**5. The READMEs.**
- Tables are generated. "What it read" is each file's own heading: all J6 files have a save header on line 1, a blank line 2 and the heading on line 3.
- Every digest column equals the sha256 of my own reconstruction of the carried bytes (0 differences over all four parts). Original shas equal the manifests' pins.
- The redaction header and its pinned original are present for each redacted row.
- **The signing row names an earlier cut** in final2: "DOOR 5133, round 4: … (maker 4956's round-19 cut)", and STAGING-1's names "maker 5100's round 10" (A1).
- **No re-cut disclosure is read from line 1** (A8).
- Cells are cut at 200 and 120 characters with no mark (A9).

**6. Re-run of `dry`.**
- Exit 0 on fresh copies of both stand-ins.
- `cmp`: 11 of 11 outputs per unit are byte-identical to `<S>/5143/*/final2/`, including `DRY-STAMP.json` and `dry/land-msg.txt`.
- PACKAGE `c77b8a63ec254065` (J6) and `7c11031f0bd8b4ba` (STAGING-1) equal the stamps.
- The clones' porcelain is 0 after each run.

**7. Rule 36 and ruling 241.**
- Every cite opens as cited on the stand-in's main.
- Rulings 278–290 stand only in the stand-in's simulated `RULINGS_2026-10-14.md`. That file is absent on real main (`cat-file -e` returns 128), so the engine refuses there, which is fail-closed.
- The founder's words appear only as the operative clause of each basis: "Yes, once it is older than the provisional clock" (RULINGS_2026-10-11.md:49) and "The record's reading stands; STAGING-1 lands" (RULINGS_2026-10-13.md:13).
- The glosses are the hand's paraphrases, not quoted. Nothing of his goes beyond the operative clause.

**8. J6's lanes under the cap.**
- **Code PR:** 267,634 bytes by the engine's door-rule measure, reproduced by my dry. This is not the brief's 267,551, which is the round-1 figure. It is under 400,000.
- **Records parts:** I rebuilt each part's files and README in a scratch clone and measured `git diff HEAD -- . ':(exclude)evidence/captures/'`, which is tools/door.py:367–369's rule.
  - J6 part 1 (25 files): 383,654 bytes, or 387,328 with my reconstruction of the part's log entry.
  - J6 part 2 (29 files): 356,801, or 360,512 with the entry.
  - The maker estimated 391,492 and 364,674, using an 8,000-byte reserve.
  - STAGING-1's parts: 388,850 and 80,621.
  - `-M` changes nothing.
- All four are under 400,000; J6's part 1 has 12,672 bytes to spare.

## BLOCKING

**B1. A false template sentence: "The landing message carries every ruling it cites with its line" (log-entry.txt:6 in both units).**
- Both messages name rulings 279, 286, 287 and 290 with no line beside them (my script over land-msg.txt). No `RULINGS_2026-10-14` cite appears anywhere in either message (`grep -c` gives 0).
- The hand's own entries carried the same sentence. It was true of the hand's message and became false when the engine added its own rulings without lines.
- Cure: give the engine's rulings their lines in the law list (they are headed at RULINGS_2026-10-14.md:9, :31, :33 and :43 on the stand-in), or drop "with its line".

**B2. STAGING-1's message (land-msg.txt:57 and :74) carries false claims typed into the manifest, which the engine passes through unchecked.**
- **(i) The not-carried reason for DOOR-STAGING1-records-5142.md** says it was "written after this package's dry run" and that it "lands with the records of that landing".
  - The file's line 1 dates its save to 16:34 IST on 2026-10-15. This package's dry ran at 17:41 (final2's mtimes; the stamp `7c11031f0bd8b4ba`). So the sentence is true only of the hand's retired round-10 package, the stale-cut species that door 5133's round 3 refused.
  - "Lands with the records of that landing" is a carry claim that neither lane of this landing makes, about a landing that has not happened.
- **(ii) The CI door's R7 disposition** says "R7 is answered by the records lane, which carries every report the texts quote". The texts quote door 5075's round-7 report from main (`evidence/doors/ac10-2026-10-13/DOOR-AC10-b-r7-5075.md`) and door 5140's report from the code lane. The records lane carries neither.
- What actually landed in #334 said instead that R7 "is left" (landed message line 60).

**B3. Unlisted substance is dropped (§4, INV-LANDING-ENGINE-5141.md:606–672; the maker's listed edits are at M-LANDING-ENGINE-5143-report.md:98–107). Among it is each unit's disclosure of its checker moves.**
- **J6:**
  - Unit #38 (S, :621): "the console holds witness re-pins two base assertions on the engaged overlay sentence, which ruling 246 makes false, each kept struck beside its replacement". This is the checker move J6's own register entry is headed by.
  - Unit #19 (M, :611), banner #11 (:629) and entry #5 (:633): that J6, landing second, keeps the appeals' pass 1d beside its own pass 1c. Only "4 hunk(s) by the pinned resolution, its output at sha256 …" remains. The pin's own `why` holds the semantics, but the texts never print it.
  - Units #101 and #102 (S, :622–623): the revert's contents, and that "EM-1's own commit and the appeals' pass 1d stay".
- **STAGING-1:**
  - Entry #4 (:668) and README #10 (:672): the seven owner-run cleanups in six test modules, re-shaped with every assertion identical.
  - #34 (:657): test_schema_immutability.py's new class with its owner and replica-mode leg.
  - #20's clause (:649): the apply harness reconciles 0131's digest at apply time.
  - #77 (:658): the revert's contents.
- Searches over all five generated texts find "cleanup", "re-shaped", "apply harness", "struck", "keeps both" and "lands second" 0 times each. "Re-pin" appears once, and only in a maker report's heading.
- The messages cite rulings 64 and 89 as law, yet no generated text says what instrument moved.
- Most of this is curable in the manifests: the sentences pass the substance check. The appeals' "whichever lands second keeps both" cannot be quoted, because it is not in J6's files.

## Advisory
- **A1. The manifests name as signing door a report on the hand's package, so final2's signing rows name an earlier cut (item 5), and J6's PACKAGE can never reach `run`.**
  - J6's signing door is `DOOR-J6-banner-r4-5133.md` ("maker 4956's round-19 cut"). STAGING-1's is 5140's ("maker 5100's round 10…").
  - Neither file contains its PACKAGE (`grep -c` gives 0). The run guard (`__main__.py:121`) therefore refuses both, and nothing false can land.
  - For J6, any other signing door leaves r4-5133 matched by the glob (57 J6 files) but uncarried, and `checks.inputs` refuses. Adding r4-5133 to the lane changes the manifest digest and the package, and `run` refuses again.
  - Cure for the real dry on real main: r4-5133 into the lane, and no signing door at dry.
- **A2. Register number.**
  - Entry 37 is the stand-in's reading. Its `d28928c9f` is one probe commit carrying MB-1's and the appeals' entries, so the stand-in is not a faithful model of landing order.
  - On real main the next number is 35. J6's number depends on what lands first (ruling 282).
- **A3.** The code PR figure is 267,634 bytes, not the brief's 267,551.
- **A4.** All four records parts are under 400,000 bytes by the door's rule. The `records` command's log entry is my reconstruction (1,335 and 1,372 bytes); the engine reserves 8,000.
- **A5. The wrap spells numbers that are ids.**
  - STAGING-1's wrapped banner rewrites the hand's substance "Ruling 262" as "Ruling two hundred sixty-two" (banner-wrapped.txt:29). J6's says "round five" (:65).
  - Spelling a ruling number contradicts `wrap_banner`'s own rule ("a count is spelled; an id is glued"), and the spelled cite escapes the engine's own `RULING_REF` and `rulings_on` readers.
  - Cure: glue any number that follows ruling(s), round, door, entry or PS-.
- **A6.** banner-wrapped.txt is not in the PACKAGE digest. If the run's signing path differs in length from the dry's, the wrap reflows, and the spell or glue rule may touch different tokens, so the door never reads the banner that lands.
- **A7.** `not_carried.why`, the decisions' dispositions and the cites' glosses are typed text that no substance check reads. Typed shas, rounds and carry claims pass through them (for example "(b170850df)" and "pull request 334"). This is the channel B2 came through.
- **A8. Item 5: no re-cut disclosure is read from line 1.**
  - Three J6 files say on line 1 that "This header was re-cut": DOOR-J6-banner-5129.md, DOOR-J6-banner-r2-5129.md and DOOR-J6-banner-r2-5133.md.
  - The generated READMEs read nothing from line 1. They are not false: "byte for byte" refers to the hand's saved bytes.
- **A9.** README heading cells are cut at 200 characters and last-line cells at 120, with no mark. For example, the code-lane makers row ends "…the real run and the cont".
- **A10.** "Advisories, taken or left" lists only the manifest's decisions. It omits, for example, door 5133's round-2 and round-4 advisories, and it drops the hand's note that it "does not summarize" the rest.
- **A11. Fork for the founder (the maker's concern 1):**
  - The Landing-Basis signers (5040 and 5041 round 10; 5101 and 5102 round 5) sit in records-lane part 1, so they are not retrievable at the code commit.
  - Rule 38 (STANDING_AUTHORITY.md:158) forbids resting on what is not retrievable at that commit. Ruling 279's selected option says "Ruling 3 and rule 38 both kept".
  - Not decided here.
- **A12.** "Each split under the 400,000-byte threshold (ruling 290; …)" can read as if ruling 290 set the 400,000. The ruling says split under the cap the CI door can read whole; the value is the hand's design input.
- **A13.** The evidence-directory dates (j6-2026-10-14, staging-1-2026-10-13) are typed names, not clock dates. They are consistent with what STAGING-1 landed as.
- **A14.** Derivable facts the engine could generate but does not: witness additions, and the stale PS-104 lines left standing in the register.
- **A15.** Cosmetic: J6's banner.txt has a double space at "WHAT DOES NOT CHANGE.  It moves". The wrap collapses it.

## Could not verify
- I did not establish the merged tree's bytes outside the engine's own dry; that is the code door's scope.
- The `records` command's texts are not produced by `dry`, so I could not judge them; part sizes use my reconstruction of each part's log entry.
- I have no independent byte count of the code PR. My only cross-check is an order-of-magnitude one: 227,578 bytes of merge-tree diff plus 25,342 bytes of carried reports plus the texts.
- I did not re-derive each "taken in maker round N" disposition. I checked 5042's carried strings at r8:85, r9:83 and r10:53, and the shas `b170850df` and `35b4a07cf` on the branch. The rest come from texts that door 5133's round 4 signed.
- J6's real-main register number depends on landings that have not happened.
- Whether `RULINGS_2026-10-14.md` lands as the stand-ins simulate it is not established.

REFUSED
