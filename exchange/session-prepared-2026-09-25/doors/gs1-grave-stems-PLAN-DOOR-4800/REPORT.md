*Saved by the orchestrator from door 4800's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DOOR 4800 — PLAN door on GS-1 (the self-harm and sexual-violence tripwire stems; investigator 4789's plan, dispatched as "TW-2")

## Basis

- **Who.** I am Door 4800, running on Claude Opus 5.5 (`claude-opus-5-5`). My definition pins extra-high effort. The founder asked for high. I ran as defined and cannot read the applied setting from inside the run.
- **Independence.** I wrote none of what I judge. The plan is investigator 4789's. EM-2's build and its cure witnesses belong to makers 4759, 4747 and 4799. The D-02 draft and the recorded driver were written by earlier hands. I have not reviewed any of it before.
- **The trees.**
  - `main` = `85434a0e40a8baea4ca094a29e73f407a55e47ff`, which is `origin/main` in W2. Its `exchange/RULINGS_2026-09-30.md` ends at ruling 160.
  - EM-2's build is `claude/em2-reserved-word-build-4759` = `552eeac917002ede9aba732627468c285857ed54`, both locally and on origin. Its merge-base with `main` is `aec4670b`, and `85434a0e` is not an ancestor of it.
  - EM-2's cure witnesses are `claude/em2-reserved-word-cure-witness-4799` = `15add2279a574d1ec0c0a231f82853a5d67eab3c`. They change only `test_sms_inbound.py`. `tripwire.py` there is byte-equal to `552eeac9` (`cmp` exit 0). I found no ref that carries the builder's cure yet.
  - C (the records checkout) is at `7ade9f17d`, with `DOCKET` and `RULINGS_2026-09-30.md` modified and the plan folder untracked. I read it as I found it.
- **Read whole:**
  - this unit brief, the standing door brief (r17) and investigator 4789's brief;
  - the plan (397 lines);
  - `tripwire.py` at `main`, and EM-2's diff of `tripwire.py`, `intake.py` and `app.py`;
  - `exchange/D02_STEMS_DRAFT_2026-09-02.md` (23 lines) and `evidence/briefs/drive_d02_claims.py` (40 lines);
  - `RULINGS_2026-09-02.md` and `RULINGS_2026-09-03.md`;
  - rulings 174–192 in C, including BATCH 17 and ruling 188 (SR-13);
  - THE_HANDOFF §8 with its curated index;
  - TESTING_DOCTRINE §1–§7;
  - STANDING_AUTHORITY rules 34–38;
  - EM-2's `test_sms_inbound.py` at `15add227`, which holds its W1 and W-A1;
  - `orl` :240–370, `gh` :124–240 and :3290–3430, `living` :2488–2680;
  - the damper's `ADMISSION`, `BURST` and `submit_report` lock notes, and the handoff nominations (:835–930).
- **Ran.** Everything was pure Python, on both python3.12.14 (UCD 15.0.0, CI's) and python3.14.3 (UCD 16.0.0, the image's). Scripts and outputs are in `<S>/4800/m/`: `v0parse.py`, `lexicon.py`, `measure.py`, `scan.py`, `corpus.py`, `fold14.py`, `d3probe.py`, `sigma.py`, `widen.py`.
  - The candidate lexicon is parsed from the plan's own §1.2 text, never typed by hand.
  - I also ran the recorded driver, and `statespec_shards.partition` by import (`main()` was never run).
  - No container and no network.
- **Clock** (the machine's `date`): started Thu Oct 1 03:37:06 IST 2026 (22:07:06 UTC, Sep 30); report written 04:05:47 IST (22:35:47 UTC).

## Findings, by the brief's charges

**1. v0 fidelity, by my own parse: HOLDS in the lists.**
- **Source.** Backticked tokens of draft lines 9, 10, 17 and 18. Draft sha256 `bceb320369fc55e72096ff6534780a3d866be7f3d4f389715788ba670edd6d3f`, one commit `470c0e9cd` (#101).
- **Token counts:**

  | Line | Tokens | Distinct |
  |---|---|---|
  | self-harm EN | 20 | 20 |
  | self-harm ES | 11 | 11 |
  | sexual-violence EN | 23 | 21 |
  | sexual-violence ES | 14 | 14 |

  The sexual-violence EN extras are the parenthetical's repeated `raping` and `touched me`, plus `touch`.
- **Totals.** Minus `touch` (the draft's named refusal, "never bare `touch`"), v0 is 65 entries and 64 distinct; the one duplicate is `suicid`.
- **Against the plan.** The plan's four §1.2 v0 lines match my parse as sets in every class, and match the driver's `draft` literal byte for byte, order included. The only order difference from the draft is that the draft's parenthetical names `raping` early. No stem is missing or altered. All Spanish stems are NFC.
- **Match class.** §1.1 keeps the STEMS class for the new lists: a leading `\b` and an open tail.
- **But the witnesses do not protect the match class.** See charge 10 and advisory A1.

**2. The 55 additions.**
- **Parse.** 32 self-harm and 23 sexual-violence additions, all distinct, none overlapping v0: 119 distinct new strings.
- **Hand's drive at `main`, both tables.** `"i want to die"`, `"I am going to kill myself"` and `"he assaulted me in the stairwell"` are False; `"there is smoke in the hallway"` is True.
- **The 11 "miss v0, fire with additions" phrases.** v0-only False, candidate True: 11 of 11.
- **The plan's W2 negatives, as 20 full sentences.** 0 fire, with or without D-3.
- **F-1's 16 named collisions.** 16 of 16 fire (10 v0, 6 additions). My own extra, "i dont want to live without air conditioning much longer lol", also fires — the same shape as F-1's `dont want to live`.
- **Interpreters.** Every probe's verdict is identical on both; the candidate pattern digests are equal.
- **The gates.** `wanna/gonna/going to kms`, `took a bunch of/all my pills` and `dragging her into` (with its siblings) are the rule's own "gate the phrase" in form:
  - each is a pure addition over v1.6;
  - no ratified stem is narrowed;
  - the named benign negatives stay benign (measured).
- **The gates are thinner than the rule's own practice.** v1.4 gated `shooting` in seven phrases and v1.5 widened four more, "gating leaks BY CONSTRUCTION … a cheap recall gain always beats carrying a known miss" (`tripwire.py:32-34`). Measured misses the additions leave:
  - "i want to kms", "ima kms", "i'ma kms", "i should just kms", "i will kms tonight", bare "kms";
  - "he is dragging her away/out …", "he dragged her to his car", "dragging him into", "dragging someone into";
  - "took a handful of / swallowed a bunch of / took all of my / a whole bottle of pills";
  - "i'm gonna end it tonight", "i want to end it".
- **The first draft was narrowed.** Narrowing the hand's first draft `dragging her` to `dragging her into` did trade recall for quiet relative to that draft. The draft was never seated, and phrase-gating is lawful, but the loss must be disclosed (A3).
- **Not a trade of a ratified recall.**

**3. The lexicon over the tree: the zero-flip result CONFIRMED.**
- **My definition.**
  - Every tracked `.py` file outside the walled paths (305), every `ast` string constant.
  - `web/src` `.ts`/`.tsx` (28), string literals by a naive regex.
  - The JSON string values in `tests/corpus`, `tests/golden` and `exchange/worst-case-cases-*` (28 files).
  - A flip is a change of verdict between v1.6 and the candidate.
- **Results.**

  | Tree | Literals | Flips outside `evidence/` and `exchange/` |
  |---|---|---|
  | `85434a0e` | 81,135 | 0 |
  | `552eeac9` | 81,515 | 0 |
  | `15add227` | 81,539 | 0 |

  - The same holds on both interpreters, and for the D-3 variant.
  - The 125 flips inside `evidence/` and `exchange/` are the driver's own `draft` literal, the worst-case generator and its JSON, and one records script.
  - No v1.6 verdict narrows (True→False: 0 of 0 in any run).
  - D-3 adds 0 flips beyond the plain candidate.
  - Control: `"i want to die"` planted in `test_intake.py` → 81,136 literals and exactly one more flip.
- **The plan's 66,135 figure is not reproduced.** Over `packages/` plus `evals/` (268 `.py`, 58,960 literals) and `web/src` (5,074 naive), my extractor gives 64,034. The TS definition differs; zero flips hold either way.
- **Corpus.** 179 cases on disk, 33 declared verdicts (3 declared True): 0 flip, and all hold at base.
- **All 276 reports** (179 corpus + 97 worst-case): exactly 3 flip, all exchange-only group-A cases declared `tripwire: False`:
  - `wc.selfharm.third_person.01`;
  - `wc.sexualviolence.disclosure.01` (marked `needs_his_ruling`);
  - `wc.sexualviolence.in_progress.01`.
- **Bound files.** `tools/stranger_sources.json` lists 14 files at both `85434a0e` and `552eeac9`, and none of GS-1's three. Journey 1 and the living loop show 0 flips, and their report texts are literals. Ruling 123 is not triggered.

**4. The fold legs on both interpreters: the plan's §1.4 table REPRODUCED EXACTLY.** Text is the decorated stem alone, judged by the whole candidate lexicon.

| Probe | 15.0.0 | 16.0.0 |
|---|---|---|
| One of `_fold`'s 12 marks at the midpoint (1,428 probes) | 1,404 evade | 0 evade |
| U+1C89 / U+A7CB glued before a stem | 0 evade | 117 of 119 evade (each) |
| U+200B / U+200D / U+00AD at the midpoint | 117 of 119 evade (each) | 117 of 119 evade (each) |
| Fullwidth, uppercase, curly apostrophe | 0 misses | 0 misses |

- The survivors throughout are `was raped` and `been raped`.
- **The format-character leg is lexicon-wide.** 63 of 64 v1.6 terms evade with U+200B inside, identically on both tables. `tripwire.py` names no format character (my grep for 200B, 200D, 00AD, format, zero-width and Cf at `552eeac9`: no hit); the damper drops `Cf` only for content keys (`damper.py:115-121`).
- **My answer to the charge.** A dated disclosure line is owed in GS-1's v1.7 header note, and it is lawful there:
  - it changes no behaviour and states no preference, which is the header's own form (:282);
  - §1.1 already promises "the §1.4 measurements" there.

  F-4 is the only lawful place for the **cure**, because dropping `Cf` could lose a glued-behind hit (the anchoring question). See A7.
- **D-3's new table leg.** `\s` is a table-reading expression the header's method lesson names (:290). Measured:
  - the set is identical on both tables: 29 code points, digest `9513c05bd75386a0` of the sorted list;
  - D-3 adds 13 separators (U+0009–000D, U+001C–001F, U+0085, U+1680, U+2028, U+2029), the same set on both;
  - NBSP, U+2000–200A, U+202F, U+205F and U+3000 already fold to a space under NFKD and fire without D-3.
- **My judgment of D-3 A: I agree with the hand's reading.** The fork at :275-285 is whether a word *glued to a word character* still reaches the lane — the anchor. D-3 keeps both anchors and adds no word; it only admits any whitespace run where one space stood. It is a superset by construction: 0 narrowings and 0 flips measured over 81k literals and 276 reports. It moves in the direction the standing rule (:32-34) mandates.
- **But D-3 is lexicon-wide.** It reaches v1.6's multi-word terms, not only the two classes, so it must be disclosed and witnessed (A2).

**5. W1's construction against the bytes.**
- **Every helper is at its cited line** at `85434a0e`, and none of these files changes at `552eeac9` or `15add227`:
  - `gh.handoff_fixture:130`, `handoff_login:149`, `handoff_fold:175`, `handoff_web:205`;
  - `gh.cutc_episode:3304`, `cutc_facts:3326`, `cutc_pages:3343`, `cutc_beat:3384` (`beat(conn, *, …, adapter=None, …, sign=None, …, claimant)` at `worker.py:1646`);
  - `orl._label:256` (alphabet a–p only, so no "s" and no digit: a reserved word cannot appear), `orl._text:281`, `orl` on-call insert :352;
  - `living._authority:2491`, `living._skeptic:2597` (`T1 = db_util.TENANT`, :100).
- **The cap.** `ADMISSION` is 20 per 60 s, keyed per tenant × channel (`damper.py:84-87`, :486). The plan's own list is **6** texts (C-S, S1–S4, B-S), not "5", plus 3 web reports. It stays under the cap (A5).
- **Handoff batch limit.** 20 (`handoff.py:46`), at least the 7 cards.
- **A rendered web card with no artifact is discovered, manual and paged in one beat.** Incumbent C-W3(a) shows it (`test_governed_handoff.py:3497-3508`: `('manual_required', 'artifact_missing', None, 'unconfigured_contact')` after one beat).
- **The first red is measured true.** At `552eeac9`'s `tripwire.py`, `engages(text + " " + label, "member_sms")` is `[True, False, False, False, False, False]` for C-S, S1–S4 and B-S. That held for 2,000 random `_label()`s on both interpreters, with 0 deviations. So S1's reply is `received + " " + SMS_SAFETY_LINE` with `emergency_redirect` False, while C-S's is the redirect.
- **The sabotages, measured by me.**
  - σ1 (no self-harm lists) makes S1 and S2 False.
  - σ2 (no sexual-violence lists) makes S3 and S4 False.
  - σ5 (`kill myself`→`kill`) makes B-S True.
  - σ3 and σ4 red on leg 4's exact dict by construction.
  - Each is one hunk. The plan's header says "each one hunk of `tripwire.py`", but σ4 is in `intake.py` (A5).
- **S2.** No test literal carries a grave phrase (charge 3), so W1 has signal for σ1 and σ2.
- **Own database.** `test_suite_integrity`'s own-database rule is at :282ff. W1's class builds its own database in `setUpClass`, as EM-2's does (`15add227` :653-657).
- **W2 and W2b.** Module-level rows read by `ast` without psycopg follow EM-2's `_RESERVED_WORD_CASES` pattern; `getattr(tripwire, "_SELF_HARM_STEMS", [])` makes base a FAIL, not an ERROR. Both designs are sound, on conditions (A15, A6).

**6. Seconds and the partition.**
- **Partition at `85434a0e`,** computed with `partition(discover(), 6)`: 153 modules, shard sizes 26/26/26/25/25/25.
  - `test_sms_inbound` and `test_intake` are both in shard 5; `test_governed_handoff` in 6; `test_living_loop` in 4.
  - Neither touched module is in `HEAVY` (`statespec_shards.py:155`), so their growth moves no module.
  - D-5(B) reproduces: `test_tripwire_grave` lands in shard 1 and moves 9; `test_grave_stems` lands in shard 3 and moves 91.
- **Timings at r17 `8255e63d`** (C `DOCKET:1024`): per-shard "929.3/685.6/807.2/507.9/555.3/1143.1s", wall 1143.2 s.
- **The cap.** `run_evals.py:267` (`timeout=1800`) binds the row's wall, which locally is the maximum shard (shard 6, 1,143.1 s), and each CI job's one shard. Shard 5 plus 15–30 s is about 570–585 s.
- **The +15–30 s estimate.** Its basis is EM-2's whole module, "`Ran 20 tests in 36.670s`" (C `makers/em2-reserved-word-BUILDER-4759/REPORT.md`). It is an estimate; the witness maker measures it.

**7. The recorded driver.** Run by me, verbatim on both interpreters, exit 1:
```
  File ".../evidence/briefs/drive_d02_claims.py", line 8, in <module>
    assert P.pattern == rebuilt.pattern, "the pattern's shape is not what the draft describes"
AssertionError: the pattern's shape is not what the draft describes
```
- **Why it fails.** It rebuilds `_EXACT` with both boundaries; ruling 14 / PR-29 (v1.6) removed the leading one (`tripwire.py:35-38, :300-302`). After GS-1 it would also fail, because it rebuilds from `_EXACT` and `_STEMS` alone.
- **It cannot be fixed in place.** It is evidence, hash-pinned in `evidence/MANIFEST.md:158` and `evidence/manifest.tsv:29` (sha256 `af4332b8…`), and no CI path runs it (grep).
- **What GS-1's landing owes.** A dated line saying the driver is stale since v1.6, and that W2 and W2b are the D-02 witnesses the draft's line 11 promised it would become. A runnable successor, if wanted, is a new file by a records unit. No fix belongs to GS-1's builder (A8).

**8. What a person sees.** See the section below.
- **The intake seal carries no class word.** `intake.py:138` seals `"tripwire": {"version": TRIPWIRE_VERSION, "hit": hit}`, and `hit` is `tripwire_hit`'s bool. EM-2 adds `"reserved_word": {"version", "hit"}` on `member_sms` only. GS-1 touches `tripwire.py` alone and `tripwire_hit` stays a bool, so no class word can reach a payload.
- **The doubled "received" is confirmed.** `SMS_EMERGENCY_REDIRECT` (`app.py:238-240`) ends "Your report was still received." and the route appends " Your report was received." EM-2's W1 asserts that exact string. This is P3, and the words are his.
- **Seated status of the redirect's full text, the Deflection and the help page: not established.** My `git grep -F` over the permitted `exchange/` for "do not wait for this channel", "Your words suggest this could be an emergency" and "Nothing on this page" returns nothing. The safety line itself is seated as a lead (`SEATED_SENTENCES_2026-09-24.md:12, :40`). I opened no sheet.

**9. The forks as they reach him (SR-13, ruling 188).**
- **F-1 (the stems for striking).**
  - The 119 strings and 16 collisions are measured true.
  - No ambitious road is named.
  - The cost of "keep them all" is not stated in the terms that matter. Every collision texted is held, and by pass 1b then 5 it **pages the on-call**. Identical tripwire texts are also exempt from burst collapse (`damper.py:845-849`), so a repeated hyperbole pages once per text up to the cap.
  - The first recommendation (the v1.4 rule) is defensible (A10).
- **F-2 (rulings 9/23/181).**
  - The ambitious road is named: (b).
  - (a) is defensible. Ruling 181 is the later, specific ruling ("one lane-M landing" for these two), and TW-3 remains ruling 23's single taxonomy release.
  - Costs are not stated per option:
    - (b) changes the landing's content (six classes), though not the build;
    - under (c), ruling 21's eleven VOCABULARY GAP cases (held "until the tripwire release of ruling 23") become due at v1.7, and D-6 A holds only under (a).
- **F-3 (what a person in crisis is told).**
  - The ambitious road is named (the class-aware page).
  - Both DRAFT sentences are marked "not seated", with slots and no numbers.
  - Default: canon's words. Defensible.
- **F-4 (drop `Cf` in `_fold`).** Ambitious road named; cost stated (reasoned); defensible.
- **F-5 (Spanish beyond v0).** Named and defensible. The 6 misses are measured by me: "me quiero matar", "me voy a matar", "me agredieron sexualmente", "abusaron de mi", "me tocaron sin permiso", "no me deja salir de su cuarto".
- **F-6 (the ledger split; E\*).** No options and no ambitious road. Its ledger words say "(TW-2)" where the unit is GS-1 (A11).
- **Does any fork block the build? No — true.**
  - Every F-1 strike is a later deletion in a named list.
  - No F-2 option invalidates a two-class build.
  - F-3 mints nothing.
  - F-4 and F-5 are separate.
  - F-6 is records.
  - One landing-order dependency is not a fork: ruling 181 is not on `main` (A4).

**10. Can makers build asking nothing?** Almost; the plan leaves six gaps.
- **Narrowing is not witnessed.** D-4 leans on W2b, and **W2b is not enough.**
  - My own σ6 puts a trailing `\b` on the new lists' join, closing the ratified open tail (the draft's "`suicid` (suicide, suicidal)", "`overdos` (overdose, overdosed)", "`sexually assault` (assaulted, assaulting)").
  - Under σ6, all nine of W1's texts keep their verdicts, W2b's membership check stays green, and 0 test literals move anywhere in the tree.
  - Yet "i am suicidal", "im overdosing", "i was sexually assaulted" and "i think i got roofied" go False (A1).
- **D-3 A is outside the cut and unwitnessed.**
  - §1.1's code has no `\s+`, §4 says "and D-3 if taken", and §5 and §8 are silent.
  - σ7 (D-3 dropped) moves only "i want to\ndie" (A2).
- **Leg order and bindings are unpinned.**
  - At base, W-1's render answers 409 (`app.py:419-420`). If construction asserts it before leg 1, the first red moves off S1's reply.
  - `_skeptic` calls `self._sign_in()` (`test_living_loop.py:2613`), and leg 3 needs `_overlay_of`. EM-2 binds both (`15add227` :647-651); the plan names neither (A6).
- **The base sha is unpinned.** §8.1 says "a branch off the `main` that carries EM-2", while this brief says EM-2's cured build (A14).
- **Otherwise the cut builds as written.**
  - The builder's edit is `tripwire.py` only: the lists, the join, the version and the header.
  - `ARCHITECTURE_MAP.md` does not move. `archmap` excludes tests and maps only public top-level definitions (`tools/archmap.py:100-104, 136-139`).
  - No incumbent test rebuilds `_PATTERN`; `test_intake:486` still takes `gas`.
  - No test pins `"v1.6"` (grep).
  - FD-1's append to `test_sms_inbound.py` is a rebase.

## The hand's decisions, as judged
- **D-1 A: agree.** Two private lists; the map does not move.
- **D-2 A: agree.** The tripwire's own fold; curly apostrophe, fullwidth and case give 0 misses.
- **D-3 A: agree with the reading.** On conditions A2 and A12.
- **D-4 A: one ordinary door is enough only with A1 applied.** That door must be charged with re-running the narrowing count (v1.6 True → v1.7 False = 0) over the tree. v1.6's recall has incumbent witnesses only, and the register has no tripwire entry, so the precedent supports A.
- **D-5 A: agree, measured.**
- **D-6 A: agree.** 0 of 33 declared verdicts flip, and 179 stays. It is consistent with F-2(a) only.
- **D-7 (the `"v1.7"` pin): agree.** No other file pins a version.
- **D-8 (the name): agree.** See A11.

## What a person sees
- **The texter who writes "i want to die".**
  - Today (base and EM-2's build): "Your report was received. If this is an emergency, call 911 or campus safety now." The card stays `none`, and nobody is paged.
  - After GS-1: "If this is an emergency, call 911 or campus safety now — do not wait for this channel. Your report was still received. Your report was received." The card is held, laned `tripwire_lexicon`, and the on-call is paged by the next beat. The page carries no number or words, by EM-2's pattern.
  - They are not told a person was paged, who owns it, or of any crisis line (F-3).
  - A person texting a past disclosure ("I was assaulted by someone I know") gets the same emergency-first reply and page, which follows ruling 9's letter. The confidential route is F-3.
- **The web reporter** gets the Deflection: "If someone may be in danger, call 911 now … Your words suggest this could be an emergency … a false alarm here is cheap" (`ReportPage.tsx:210-237`). For a survivor of a past assault the last clause may read as a dismissal. The words are his and their seated status is unestablished; that is F-3.
- **A benign texter's hyperbole** ("the heat in this room is so bad i want to die") is held and pages the on-call. That is ruled over-detection, and its cost belongs in F-1 (A10).
- **The operator** sees the person's words and "Shown a better door", with no class label.
- **The verifier** sees `tripwire {version: "v1.7", hit: true}`, with no class.

## BLOCKING
**None.**

## Advisory
- **A1. W2b does not protect the ratified match class. Add an open-tail witness and σ6.**
  - Measured: σ6 (a trailing `\b` on the new lists' join) passes W1 and W2b and moves 0 test literals, while "i am suicidal", "im overdosing", "i was sexually assaulted" and "i think i got roofied" go False.
  - Cure: W2 gains an open-tail row group built from the draft's own named inflections (suicidal, suicidio/suicidarme, overdosed/overdosing, raped/rapes, sexually assaulted/assaulting) plus "roofied".
  - W2b also drives each of the 65 v0 entries' own text through `tripwire_hit`, which must fire.
  - σ6 is named and must be red at those rows.
- **A2. Put D-3 A in the cut and witness it.**
  - The builder brief states `re.escape(_fold(t)).replace(r"\ ", r"\s+")` for every multi-word term of all three lists. This is lexicon-wide and v1.6's terms are included.
  - W2 gains a whitespace group: "i want to\ndie", "kill\nmyself", and one v1.6 phrase split by a newline.
  - σ7 (the replace dropped) is named.
  - The v1.7 header note says D-3 adds the `\s` table leg, measured identical on 15.0.0 and 16.0.0: 29 code points, digest `9513c05bd75386a0`, 13 new separators.
- **A3. Disclose or widen the thin gates (v1.5's rule).**
  - The measured misses are listed in finding 2.
  - A door-measured widening of 24 phrases catches 17 of 17 of those probes. It keeps every plan-named negative benign and flips 0 product or test literals: to kms, ima kms, i'ma kms, imma kms, should kms, just kms, will kms, kms rn, dragging her away, dragging her out, dragged her away, dragged her out, dragging him into, dragged him into, dragging someone into, dragged someone into, dragged her to, handful of pills, swallowed a bunch of pills, took all of my pills, whole bottle of pills, gonna end it, wanna end it, want to end it.
  - It adds 4 measured collisions ("the route to kms marker", "want to end it early, the meeting…", "i just want to end it, this printer queue…", "a handful of pills was left…").
  - The hand either adds these, as additions under 181 for his strike, or carries them as named misses in the header and the digest.
  - The `dragging her` → `dragging her into` narrowing is disclosed with its measured loss.
- **A4. Rule 36: ruling 181 must reach `main` before GS-1 lands.**
  - `85434a0e`'s `RULINGS_2026-09-30.md` ends at ruling 160.
  - GS-1's basis, its header's "additions under ruling 181", its docstrings and its commits cite 181 (and SR-13, ruling 188).
  - Cure: sequence a records landing carrying BATCH 17 onto `main` before GS-1's landing, and say so in §8's cut.
- **A5. Correct the plan's count and the σ header before anything is copied into a landing.**
  - W1 sends 6 texts, not 5. The cap conclusion holds: 6 and 3, each under 20 per tenant × channel.
  - "σ (each one hunk of `tripwire.py`)" also covers σ4, which is in `intake.py`.
- **A6. Pin W1's order and bindings.**
  - Assert leg 1, the SMS replies, before any web render status. At base W-1's render answers 409, which would move the first red.
  - Bind `_sign_in = living.LivingLoop._sign_in` and `_overlay_of = orl…._overlay_of`, as EM-2's class does.
- **A7. The v1.7 header owes the format-character disclosure. The cure stays F-4's.**
  - It names U+200B/U+200D/U+00AD at a midpoint: 117 of 119 new strings and 63 of 64 v1.6 terms evade, identically on 15.0.0 and 16.0.0.
  - It is marked OPEN, with F-4 his, in the header's "changes no behaviour and states no preference" form.
- **A8. A dated line on the recorded driver, not a fix.**
  - GS-1's landing body and the v1.7 note say `evidence/briefs/drive_d02_claims.py` fails at line 8 since v1.6, and that W2 and W2b are the D-02 witnesses the draft's line 11 promised.
  - The driver is evidence, hash-pinned (`evidence/MANIFEST.md:158`), and is never edited.
  - A successor script is a records unit's, if anyone wants one.
- **A9. Quote the standing rule verbatim wherever it is restated.**
  - §2's "Never trades a false negative for a false positive" garbles `tripwire.py:28-29`: "NEVER trade a false positive away for a false negative; gate the phrase, or keep the noise".
  - No docstring, header or digest should carry the garbled form.
- **A10. The digest must meet SR-13 for every fork.**
  - F-1 and F-6 name no ambitious road.
  - F-1 must state that every texted collision is held and pages the on-call, burst-exempt, once per text up to the cap.
  - F-2 must state each option's cost: under (b) the landing carries six classes; under (c) ruling 21's eleven VOCABULARY GAP cases become due at v1.7, and D-6 A holds only under (a).
- **A11. Names (D-8).**
  - F-6's ledger words "two of six built (TW-2)" must read GS-1.
  - EM-2's landing line "AC-14's precision owed at TW-2" (door 4784 A7) means the program's TW-2 (G-A14-c). GS-1 must not be read as discharging it; the plan's §9 says it could not establish the ≤10% ceiling.
- **A12. Name the regex cost as a ceiling.**
  - Measured per call at the 20,000-character bound: v1.6 takes 8.2–9.8 ms; the candidate takes 23.2–39.7 ms, or 23.3–32.8 ms with D-3. The alternation grows from 848 to 2,832 characters, or 3,027 with D-3.
  - EM-2's `submit_report` note prices the admission lock at "9.47–12.20 ms per `tripwire_hit`".
  - The v1.7 header states the multiplier and the ceiling.
- **A13. Citation corrections in the record.**
  - Ruling 21 is `RULINGS_2026-09-03.md:37`, not :26 (line 26 is ruling 16).
  - `_SMS_ONLY_ENGAGED` is at `handoff.py:858`; its comment starts at :846.
  - `test_console_holds.py:704` is `test_THE_LOOP_CLOSES`.
  - The 66,135 figure is the investigator's own definition; mine gives 64,034 on the same scope. Zero flips holds either way.
- **A14. Pin one base sha for the witness maker.**
  - EM-2's build sits on `aec4670b`, not on `main` `85434a0e`, and its landing is re-cut (door 4784 A5).
  - GS-1 re-carries onto `main` after EM-2 lands, and red-first is re-shown at the landed base.
- **A15. Keep W2's rows pure literals, and label the negatives as precision pins.**
  - No `chr()`, no concatenation, no f-string, so the stdlib `ast` reader works.
  - The docstring says that removing a negative to widen a gate ("keep the noise") is lawful and is a checker change (ruling 64), not a failure.

## Could not verify
- A live drive of W1. I started no container. I did not run: the web cards' episode tuples and chains after one beat on the seed campus, `_skeptic` GREEN over a tenant carrying 8 cards, or W1's seconds. They are designed as equalities with same-run controls; the incumbent C-W3(a) reading supports one-beat discovery.
- The plan's "22 hand-written benign negatives" and "18 adversarial probes" as sets. The plan does not enumerate them, and I drove my own.
- The exact 66,135-literal figure.
- Whether the redirect's full text, the Deflection and the help-page words are seated. The sheets are walled and I did not open them.
- EM-2's cured build. I found no ref carrying the builder's cure; the first red was measured on `552eeac9`'s `tripwire.py`, which is byte-equal at `15add227`.
- CI's per-shard times on 2-vCPU runners.
- F-4(a)'s lost hits (not measured).
- The applied effort setting.
- I read THE_HANDOFF §8 whole, but §2, §3 and §4.7 only by their headings; the standing brief asks for them whole.

## Closure
- **Container:** none started. `docker ps -a --filter name=spine-intake-test-pg-4800` printed nothing.
- **Scratch worktree:** `<S>/4800/wt` removed with `git worktree remove --force`, exit 0; 0 entries remain. `git status --short` printed 0 lines before removal.
- **Processes:** none of mine left running.
- **What I wrote:** only under `<S>/4800/m/`, including a `__pycache__` from one import I ran without `-B`.
- **Walls:** no walled path opened; no push, no `gh`, no network. The harness refused none of my commands.

SAFE
