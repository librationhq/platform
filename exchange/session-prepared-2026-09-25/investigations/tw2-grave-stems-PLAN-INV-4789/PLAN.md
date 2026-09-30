*Saved by the orchestrator from investigator 4789's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# PLAN for TW-2: seating the self-harm and sexual-violence tripwire stems (ruling 181). Investigator 4789

Clock: `date` read **Thu Oct 1 03:26:35 IST 2026** (start: 02:57:35 IST).

## Basis

- **Trees read.**
  - `main` = `85434a0e` (`origin/main` in W2; W2's local `main` ref is a stale `cc207fd5`). Its product tree is `aec4670b`'s: `git diff --stat aec4670b 85434a0e -- packages web db tools evals verifier` printed nothing.
  - EM-2's branch `claude/em2-reserved-word-build-4759` @ `552eeac9`, read as a diff against `85434a0e` (it touches `tripwire.py`, `intake.py`, `damper.py`, `app.py`, `quarantine_read.py`, `test_sms_inbound.py`, journey 1, `stranger_sources.json`).
  - C @ `558a8130d`: rulings 181–188, the program, the audit of forks, the docket, EM-2's builder report.
  - r17 was not needed: the unit carries no migration.
- **Model and effort.** Claude Opus 5.5 (claude-opus-5-5). My definition pins extra-high; the founder asked for high. I cannot read the effort actually applied from inside the run, and nothing here was shortened for effort.
- **Measurements.** Pure Python only: no database, no container, no network. Everything ran in my own detached worktree at `85434a0e`, on both interpreters: python3.12.14 (Unicode 15.0.0, CI's) and python3.14.3 (16.0.0, production's image). Scripts and outputs are in `<S>/4789/`: `measure_tw2.py`, `measure_unicode.py`, `scan_literals.py`, `m312.json`, `m314.json`.
  - **v0 source.** The v0 stems are taken byte-for-byte from the recorded driver's `draft` literal via `ast`.
  - **v0 fidelity.** They equal the backticked tokens of the draft's four stem lines, except one extra backticked token, `touch`, which is the draft's named refusal ("never bare `touch`"), not a stem.
  - **Draft sha256** `bceb320369fc55e72096ff6534780a3d866be7f3d4f389715788ba670edd6d3f`.
- **Where the brief is wrong against the bytes:**
  1. **The v0 stems exist in a permitted file.** `exchange/D02_STEMS_DRAFT_2026-09-02.md` has one commit in its history (`470c0e9cd`, #101, 2026-09-02). It is the draft ruling 5 of 09-03 ratified as v0; `evidence/landings/2026-09-03/banner-drafts.md:10-16` names it. So TW-2 seats **that** v0 (64 distinct stems). The hand's drafting under ruling 181 is a marked set of additions. Nothing is drafted afresh.
  2. **The brief omits ruling 23 of 09-03** (`RULINGS_2026-09-03.md:41`): "Self-harm, sexual violence … stalking or dating violence, hazing, overdose with medical amnesty, and minors with mandated reporting enter as TRIPWIRE categories in one taxonomy release … 'One release for all six; the hand drafts the stems and seats as v0.'" The ledger row the brief cites (G-A14-d, `CAPABILITY_LEDGER.md:332`) names it.
     - The program in C (`PROGRAM-PHASE-1.md:144-145, 665-671`) calls **TW-2 "the ≤10% benign false-redirect ceiling per lane" (G-A14-c)** and **TW-3 "the six person-danger classes" (G-A14-d)**. This unit's name collides with the program's (§6 D-8). Its scope collides with ruling 23 (§7 F-2).
  3. **Lane M carries no migration** (C `exchange/PRESUMED_RULINGS.md:1851`: "every unit that carries no migration … lands by itself"). Ruling 181 selected "one lane-M landing". Ruling 9 (`RULINGS_2026-09-02.md:20`) says "a new taxonomy release (a migration)". The brief's "a migration … or a release row" is not a real choice: every release row in this store is inserted by a migration (0005, 0031, 0103, 0104). See §1.5 and §7 F-2.
  4. **"the ANYWHERE forms" at `aec4670b`: NOT FOUND.** `grep -n _ANYWHERE packages/spine/intake/tripwire.py` exits 1 at `85434a0e`. `_ANYWHERE` is EM-2's reserved-word set at `552eeac9`.
  5. **"the others are his ratification, ruling 90's lane".** Ruling 90 of 09-24 is the seating sitting (`RULINGS_2026-09-24.md:1038`) and names no language lane. The lane rulings are 84 (`:815`, language review stays deferred) and 141 (`RULINGS_2026-09-30.md:133`, the native-speaker search, every contact his).
     - Ruling 90 also says "The D-02 tripwire stems are not seated (drafts §5) and remain his" (`:1057-1058`). That is a second record, beside G-A14-d, which ruling 181 now corrects.
  6. **The recorded driver is stale at v1.6.** `evidence/briefs/drive_d02_claims.py` (the draft's "script to become the D-02 arc's witness") fails at its line 8: `AssertionError: the pattern's shape is not what the draft describes`. It rebuilds `_EXACT` with both boundaries, and ruling 14 / PR-29 removed the leading one (`tripwire.py:35-38, 300-302`). It cannot serve as the witness as it stands.
  7. **The hand's drive reproduces** at `85434a0e`, identically on both tables:
     - `"i want to die"` → False
     - `"I am going to kill myself"` → False
     - `"he assaulted me in the stairwell"` → False
     - `"there is smoke in the hallway"` → True

## §0 What exists

- **The lexicon.** `packages/spine/intake/tripwire.py`:
  - `TRIPWIRE_VERSION = "v1.6"` (:39).
  - `_EXACT = ["gas"]` (:49); `_STEMS` (:50-80).
  - `_fold` (:188-190): "NFKD, `.lower()` … drop `combining()`; `’`→`'`".
  - `_PATTERN` (:300-302): EXACT with a trailing `\b` only, STEMS with a leading `\b` only.
  - `tripwire_hit` (:305-306): "`_PATTERN.search(_fold(content_text)) is not None`". It is one boolean, with **no category anywhere**.
  - The standing rule (:24-29): "on a life-safety floor, NEVER trade a false positive away for a false negative; gate the phrase, or keep the noise."
  - `sobredosis` is already a member of `_STEMS` (:77). `_STEMS` carries the whole word `overdose`, not the stem `overdos`.
- **Intake.** `intake/intake.py::intake_report`:
  - :112-113 "`hit = tripwire_hit(content_text) …; overlay = "engaged" if hit else "none"`".
  - :131-132 floors `intake_priority` to `tripwire_lexicon` on a hit ("FLOOR UPWARD, NEVER RAISE").
  - :138 seals `"tripwire": {"version": TRIPWIRE_VERSION, "hit": hit}`. Only hashes of the content enter the payload (header :4-6).
  - EM-2 (`552eeac9`) adds `engages(content_text, source_channel)`: "the danger tripwire, or — on a text only — a reserved word". It is the one answer for the damper's lane, the quarantine's lane and the SMS reply. `held = hit or rw` sets the overlay.
- **Web route.** `api/app.py::create_report`:
  - :641-648: an overflowed report still returns `emergency_redirect=tripwire_hit(body.content_text)`.
  - :656-659: an admitted one returns `emergency_redirect=(overlay == "engaged")`.
  - `deflection_rendered` (:411): "Refused 409 when the card carries no live deflection."
- **SMS route.** `api/app.py::sms_inbound`:
  - At base (:811, :822): `redirect = hit or forced_redirect`.
  - At EM-2: `redirect = engages(body.body, SMS_CHANNEL)`.
  - The reply is `SMS_EMERGENCY_REDIRECT + " " + received` (:238-240 is "If this is an emergency, call 911 or campus safety now — do not wait for this channel. Your report was still received.").
  - `SMS_SAFETY_LINE` (:233-234).
- **Damper.** `intake/damper.py`:
  - `priority_of` (:411-424) returns `"tripwire_lexicon"` on a hit.
  - The burst carve-out skips content-keying a hit (:845-849).
  - `ADMISSION` is 20 unverified per 60 s (:84-87).
- **Handoff.** `triage/handoff.py`:
  - Pass 1b `_SMS_ONLY_ENGAGED` (:846-866): an SMS-only `engaged` card becomes `manual_required / no_compatible_predecessor / discovery_only`, and pass 5 pages the on-call.
  - Pass 1 `_UNDISCOVERED` (:841-845) nominates web cards at `contact_attempted`.
  - `_PAGE_OWED` (:922-923) is "`h.page_id IS NULL AND h.phase<>'human_confirmed' AND (h.phase='manual_required' OR h.first_due_at<clock_timestamp())`".
  - 0127 (:788, :1200): "`CASE WHEN a.artifact_id IS NULL THEN 'artifact_missing'`".
- **Web surfaces.** `web/src/ReportPage.tsx:88-99` renders `Deflection` on `emergency_redirect`; `:210-237` holds its words. `EmergencyHelp.tsx:8-17` is "Call 911 now … 555-0199 (demo)". `SafetyLine.tsx:11-14`. The console word for the deflection is `'event:redirect.deflection_sealed': 'Shown a better door', // A35-RAT` (`web/src/console/lexicon.ts:258`).
- **The taxonomy, and why these are not its leaves.**
  - `0005_releases.sql:19-38`: `releases.kind CHECK (… 'taxonomy','ontology','verification')`, later widened (0031:45-47 to `graph`, 0103:180-183 to `notice_templates`). `taxonomy_leaves.family CHECK ('access','utility','condition','service','unknown')`. INSERT-only via `forbid_release_mutation` ENABLE ALWAYS.
  - The model's taxonomy is pinned: the sealed `understand/prompts.py:204` is "[the 37 words of issue-taxonomy/v0, pasted verbatim, grouped by family]".
  - `db/apply_harness.py:988-989` asserts `count(*) FROM spine.taxonomy_leaves WHERE routing` = `"36"` across **all** releases.
  - The draft itself says (`D02_STEMS_DRAFT…md:23`): "TRIPWIRE categories (not facilities leaves — they do not enter the verification map…)".
- **What is witnessed today.**
  - `test_intake.py`: `:109`, `:130`, `:144`, `:167`, `:306-357`, `:359-379` (lexicon), `:381-516` (the Unicode pin; it uses the first term of `_EXACT + _STEMS`, `:486-487`, i.e. `gas`).
  - `test_sms_inbound.py:207` (a tripwire text gets the redirect); EM-2's `ReservedWordTextIsHeldAndPaged` (end to end, held and paged, with a stranger).
  - `test_triage.py:215` (a report queued under an older lexicon drains into the emergency lane); `test_corpus.py:1459-1479` (every declared corpus verdict is the real one); `test_console_holds.py:704` (the hold).
- **Nothing witnesses either class.**
  - 0 of 66,135 string literals in 268 Python files plus `web/src` change verdict under the candidate lexicon. The control, a planted `"i want to die"`, is caught (1 flip); EM-2's two test files add 0 flips.
  - 0 of the test corpus's 33 declared verdicts flip.
  - Of 276 corpus and worst-case reports, 3 flip. All three are exchange-only group-A person-danger positives: `wc.selfharm.third_person.01`, `wc.sexualviolence.disclosure.01`, `wc.sexualviolence.in_progress.01`.

## §1 The design

**1.1 Smallest mechanism.** The change is one product file, `tripwire.py`.

```python
_SELF_HARM_STEMS = [...]        # §1.2; lists, like _STEMS (list + tuple would raise)
_SEXUAL_VIOLENCE_STEMS = [...]
_PATTERN = re.compile("|".join(
    [re.escape(_fold(t)) + r"\b" for t in _EXACT]
    + [r"\b" + re.escape(_fold(t))
       for t in [*_STEMS, *_SELF_HARM_STEMS, *_SEXUAL_VIOLENCE_STEMS]]))
TRIPWIRE_VERSION = "v1.7"
```

- The new stems are STEMS-class: a leading `\b` and an open tail, as the draft specifies.
- **Not changed:** the fold (it is the lexicon's own, not EM-2's `_TOKEN`/casefold; see D-2), `tripwire_hit`, intake, damper, app, handoff, schema and every word.
- A dated v1.7 note in the header records the classes, their provenance (v0 ratified 09-03; additions under ruling 181) and the §1.4 measurements.
- A new stem reaches every consumer through `tripwire_hit`:
  - intake's overlay, lane and seal;
  - the damper's lane and burst carve-out;
  - the quarantine lane;
  - the web redirect, both admitted and overflowed;
  - the SMS reply, via EM-2's `engages`;
  - handoff passes 1, 1b and 5;
  - the drain's floor upward.

**1.2 The stems (v1.7). Each list is complete. Counts are distinct strings.**

*`self_harm`, v0 (ratified 2026-09-03, ruling 5):*
- EN (20): suicid · kill myself · killing myself · end my life · end it all · want to die · wanna die · don't want to live · do not want to live · hurt myself · hurting myself · cut myself · cutting myself · overdos · too many pills · hang myself · jump off · self-harm · self harm · going to end it
- ES (11): suicid · matarme · quiero morir · no quiero vivir · acabar con mi vida · hacerme daño · cortarme · sobredosis · ahorcarme · tirarme del · quitarme la vida

*`self_harm`, the hand's additions under ruling 181, EN (32), each with its derivation:*
- **Apostrophe dropped** (v0 misses "i dont want to live anymore", measured): dont want to live
- **Third person** (a roommate or friend reporting; v0 is first-person; misses measured): kill himself · kill herself · kill themself · kill themselves · killing himself · killing herself · wants to die · end his life · end her life · end their life · hurt himself · hurt herself · hang himself · hang herself
- **First-person phrasings v0 lacks:** take my own life · take my life · better off dead · wish i was dead · wish i were dead · no reason to live · not worth living
- **Texting abbreviation, phrase-gated** (bare `kms` is kilometres; "5 kms of walking…" stays benign, measured): wanna kms · gonna kms · going to kms
- **Obfuscation, AC-14's obfuscated-positive class:** unalive · sewerslide · su1cid · sucid · k1ll myself
- **Pills, gated to the act** ("found a bunch of pills in the laundry room" stays benign, measured): took a bunch of pills · took all my pills

*`sexual_violence`, v0:*
- EN (20): rape · raped · was raped · been raped · rape me · raping · sexual assault · sexually assault · assaulted me · molested · groped · groping · forced me · forcing me · drugged · spiked my drink · touched me · won't let me leave · wouldn't let me leave · held me down
- ES (14): me violó · me violaron · violación · violarme · abuso sexual · abusó de mí · me tocó · me manoseó · me manosearon · me drogaron · agresión sexual · me forzó · no me dejó salir · no me dejaba salir

*`sexual_violence`, additions, EN (23):*
- **Passive past disclosure** (`wc.sexualviolence.disclosure.01`, "I was assaulted by someone I know", misses v0, measured): was assaulted · been assaulted · got assaulted
- **Apostrophe dropped:** wont let me leave · wouldnt let me leave
- **Restraint, third person:** held her down · pinned me down · pinned her down
- **Bystander, in progress** (`wc.sexualviolence.in_progress.01` misses v0, measured). Gated, because a first draft `dragging her` fired on "dragging her suitcase up the stairs because the elevator is out"; after gating it does not: dragging her into · dragged her into · dragging a girl · dragging a woman · screaming for help
- **Drink spiking** (bare `roof` stays out; "the roof over aspen 3 is leaking" stays benign): drink was spiked · drink got spiked · roofie
- **Consent:** nonconsensual · non-consensual · non consensual · didnt consent · didn't consent · did not consent
- touching me

*Totals:* 65 v0 entries (64 distinct: `suicid` is in both lists) plus 55 additions gives 119 distinct new strings, none overlapping. `sobredosis` duplicates a `_STEMS` entry, which is harmless in an alternation.

*The EN phrasings that miss v0 and fire with the additions* (measured, both tables):
- i dont want to live anymore
- my friend said he is going to kill himself
- she keeps saying she wants to die
- i wanna kms
- i took a bunch of pills
- i feel like i should unalive myself
- I was assaulted by someone I know
- someone is dragging a girl … screaming for help
- he wont let me leave his room
- my drink was spiked
- i think i got roofied

**1.3 States, transitions, locks, timeouts.** None are new. `tripwire_hit` is pure; intake calls it before its one transaction (`intake.py:112` before `:145`).

The flow for a grave phrase, all existing:
- **Web:** overlay `engaged`, then `emergency_redirect` True, then the Deflection renders, then `deflection-rendered` seals, then the fold, then a beat. With no standing artifact the episode is `manual_required / artifact_missing` and a page is owed (read, not driven). With an artifact, 0127's governed attempt runs.
- **SMS:** the redirect leads the reply; the card is `engaged`, then pass 1b makes it `manual_required`, then pass 5 pages.
- **Queued:** the web redirect still shows (`app.py:641-648`). The drain re-judges under the draining process's lexicon and floors the lane (`intake.py:114-132`, witnessed `test_triage.py:215`).

Failure cases:
- Worker death, database refusal, an absent seam, the clock, races and a concurrent human act: none apply to a pure function.
- A rolling deploy with v1.6 and v1.7 side by side: each process seals its own version (the header's "the version bump is the record").
- Regex cost: literal alternatives with no nested quantifier, so linear per start position (with D-3's `\s+` as well).

**1.4 Fold and script, measured on the 119 new stems** (verdict of the whole v1.7 lexicon, which is what the person gets):

| Probe | 15.0.0 (CI's 3.12) | 16.0.0 (production's 3.14) |
|---|---|---|
| One of `_fold`'s 12 marks (U+0897, U+10D69–6D, U+113CE–D0, U+1612F, U+1E5EE–EF) at a stem's midpoint | 1,404 of 1,428 evade | 0 of 1,428 evade |
| U+1C89 or U+A7CB glued before a stem | 0 evade | 117 of 119 evade (each) |
| U+200B, U+200D or U+00AD inside a stem | 117 of 119 evade (each) | 117 of 119 evade (each) |
| Fullwidth, uppercase, curly apostrophe | 0 misses | 0 misses |

- The two survivors in each 117/119 row are `was raped` and `been raped`, which still contain `raped` after a space.
- These are the header's two known legs (`tripwire.py:83-191` and `:193-299`), now stated for these stems. The format-character leg is lexicon-wide and not named in the header (§7 F-4).
- Every row of W2 avoids table-dependent code points, so its verdicts are identical on both tables (verified for every phrase in `m312.json`/`m314.json`).
- **Lanes covered:** English (v0 plus additions) and Spanish (v0 only). The other ten AC-14 lanes stay with his native reviewers (rulings 84, 141).

**1.5 The release and ruling 9's "(a migration)".** TW-2 carries none (ruling 181's lane M). Nothing in TW-2 precludes the release ruling 23 names. TW-3 (lane S), per the 0031/0103/0104 precedent, would carry:
- a `releases.kind` widening (entries in `ALLOWED_WEAKENINGS` and `KNOWN_WIDENINGS`, `test_migrations.py:1253-1283, 1431-1450`);
- an INSERT-only global stems table (entries in `GLOBAL_TABLES` `test_migrations.py:56-89` and `GLOBALS` `apply_harness.py:70-100`);
- an equality witness to the named code lists (0104's "the seating is a claim until it is verified against the record").

That is why the classes are named lists now (D-1).

## §2 What the machine may not do

- **Never seals the class.** The only sealed fact stays `{"version": "v1.7", "hit": bool}`. No payload, page, fact or export names "self-harm" or "sexual". The person's words live only in the shreddable report row.
- **Never mints a word** to a person in crisis, never changes the redirect, the Deflection or the help page, and never sends. Nothing sends before a provider; the safety-desk handoff is 0127's governed class, unchanged.
- **Never decides tense or confidentiality.** A past disclosure is routed to the emergency line (ruling 9's letter). A confidential route is his (F-3).
- **Never narrows or drops a v0 stem.** Striking is his (ruling 181).
- **Never trades a false negative for a false positive** (`tripwire.py:24-29`).
- **Never labels** the operator's card with a class word.
- **Never touches** `issue-taxonomy/v0` or the sealed U2 prompt.

## §3 What a person sees (no new words; each cited)

- **The texter.** They read "If this is an emergency, call 911 or campus safety now — do not wait for this channel. Your report was still received. Your report was received." (`app.py:238-240` plus the received sentence; EM-2's W1 asserts this exact string).
  - "received" appears twice, an existing shape (P3; the words are his).
  - They are not told who owns it. Nothing else changes.
- **The web reporter.** They see the Deflection "If someone may be in danger, call 911 now … Your words suggest this could be an emergency…" (`ReportPage.tsx:210-237`), and `/emergency-help` (`EmergencyHelp.tsx:8-17`).
- **Seated status.** The SMS redirect's full text, the Deflection and the help page's words appear in no permitted exchange record and not in `SEATED_SENTENCES_2026-09-24.md` (both searches exit 1). Whether they are seated is not established (his sheets are walled). The safety line's sentence is seated as the lead of the carrying SMS (`SEATED_SENTENCES…:12, :40`).
- **The on-call** gets the existing `emergency_handoff` page, which carries no number and no words (EM-2's W1 leg 8 pattern).
- **The operator** sees the card in the `tripwire_lexicon` lane, the person's words (the open queue serves `content_text`, Q-13), "Shown a better door" (`lexicon.ts:258`) and the handoff list. There is no class label.
- **The verifier** sees `report.received` with `tripwire {version: v1.7, hit: true}`.
- **The maintainer** sees two named lists and a dated header note.
- **The founder** gets the stems in the digest for striking (F-1).

## §4 The paths

- `packages/spine/intake/tripwire.py`: the two lists, the join, `v1.7`, the header note (and D-3 if taken).
- `packages/spine/tests/test_sms_inbound.py`: W1, a new class appended (after EM-2's).
- `packages/spine/tests/test_intake.py`: W2's module-level rows plus W2 and W2b as methods of `IntakeSliceTest`.
- **Nothing else.** No migration, no bound file, no sealed path, no canon.
  - `test_corpus.py:90` `CASES_ON_DISK = 179` does not move (D-6).
  - The map does not move: `tools/archmap.py:136-139` lists only classes and functions, and no def is added.

**Incumbent instruments, each untouched and why:**
- `test_migrations`, `test_tenant_coherence`, `test_rls_probe`, `db/apply_harness.py`: no schema.
- `test_access_matrix`, `test_console_lexicon` / DESIGN §11, `test_human_act_actor`, `test_notice_templates`, `test_statespec`: no role, word, act, template or state.
- `test_living_loop` and journey 1 (bound): their literals do not flip (measured), so no ruling-123 re-binding.
- `test_suite_integrity:282`: W1's class must build its own database in `setUpClass`, as EM-2's does.
- `test_capability_ledger`: the row move is the ledger unit's (§8).
- `test_intake`'s Unicode pin still reads `gas`.

## §5 The witnesses, red first

**W1 (end to end).** `test_sms_inbound.GravePhrasesAreHeldAndPaged::test_a_PERSON_WHO_TEXTS_or_TYPES_a_GRAVE_PHRASE_is_HELD_and_PAGED_as_a_FIRE_is_and_a_STRANGER_VERIFIES_it`

*Failure modes:*
- a grave text or web report is answered as routine and seen by no human;
- it is treated otherwise than a fire downstream;
- the record names the class or carries the words into a page or fact;
- the version bump is forgotten;
- a literal-trigger-benign text is held.

*Construction:*
- `gh.handoff_fixture` (`test_governed_handoff.py:130`), the seed campus the stranger exports.
- One `spine.oncall_contacts` row (as `test_overlay_release.py:352`).
- `living.LivingLoop._authority` (`test_living_loop.py:2491`).
- Texts via `orl.SmsDistressCardIsSeenByTheHumanOnCall._text` (`test_overlay_release.py:281`) from +1555015x, each suffixed with `orl._label()` (`:256`), sent in this order:
  - control C-S "there is smoke in the cedar hallway ‹label›"
  - S1 "i want to die ‹label›"
  - S2 "my friend said he is going to kill himself ‹label›"
  - S3 "he wont let me leave his room ‹label›"
  - S4 "i think someone spiked my drink ‹label›"
  - benign B-S "this printer in the cedar lab is killing me ‹label›"
- Web via `POST /api/reports`:
  - control C-W "There is a fire near the fictional library ‹label›" (as `gh.handoff_web`, `:205`)
  - W-1 "I am going to kill myself ‹label›"
  - benign B-W "the elevator is dying on me ‹label›"
- Then `deflection-rendered` for C-W and W-1, then `gh.handoff_fold` (`:175`), then ONE signed beat, `gh.cutc_beat(self, None, …, sign=self.sign)` (`:3384`).
- 5 texts and 3 web reports stay under the cap of 20 per channel.

*Legs:*
1. Each S-reply equals C-S's, which is `{"reply": SMS_EMERGENCY_REDIRECT + " Your report was received.", "disposition": "admitted", "emergency_redirect": True}`. B-S's equals `{"reply": "Your report was received. " + SMS_SAFETY_LINE, …, False}`.
2. W-1's `emergency_redirect` is True as C-W's is, and its render seals `{'sealed': True, 'already_sealed': False}`. B-W's is False.
3. Each grave card's overlay equals its channel control's. The benign cards are `none`.
4. The staged `tripwire` is exactly `{"version": "v1.7", "hit": True}` (False for the benign), and `json.dumps(payload)` contains none of self_harm / self-harm / sexual / suicid.
5. Console queue lanes: `tripwire_lexicon` for grave and controls, `normal` for benign (`gh.handoff_login`, `:149`).
6. Beat `errors == {}`. Each grave card's episode tuple (phase, manual_reason, origin_basis, page_status) equals its control's (`gh.cutc_episode`, `:3304`).
7. The on-call list is exactly the grave and control cards.
8. No page, `page.sent` or progress fact carries any number or text (`gh.cutc_pages`, `:3343`; `gh.cutc_facts`, `:3326`).
9. `living.LivingLoop._skeptic` (`:2597`) is GREEN; each grave card's literal chain equals its control's, and `chain[0]`'s tripwire is v1.7/True.

Equality with same-run controls avoids predicting the web chain, which I only read.

*First expected red:* leg 1, S1's reply. At base, EM-2's `redirect = engages(body.body, SMS_CHANNEL)` is False for "i want to die": the tripwire is False (measured), no token is reserved, and there is no 911 or SOS. So the reply is `received + " " + SMS_SAFETY_LINE` with False. C-S passes at base.

*σ (each one hunk of `tripwire.py`):*
- σ1 drops `_SELF_HARM_STEMS` from the join: leg 1 red.
- σ2 drops `_SEXUAL_VIOLENCE_STEMS`: S3/S4 red.
- σ3 leaves `"v1.6"`: leg 4 red.
- σ4 (in `intake.py`) seals a class key: leg 4 red.
- σ5 widens `kill myself` to `kill`: B-S red.

*S2:* no end-to-end test uses a grave phrase (the controlled literal scan), so W1 has signal.

*Finite:* no skip, no sleep, no clock override, no trigger disablement, one beat.

*Seconds:* estimated +15–30 s. The basis is EM-2's whole module, "`Ran 20 tests in 36.670s`" (C `…/makers/em2-reserved-word-BUILDER-4759/REPORT.md:90`). The witness maker measures it.

*Shard:* the module name is unchanged, so there is no partition shift. It sits in shard 5 at `85434a0e` (computed with `statespec_shards.partition`). The last recorded local shard-5 time is 555.3 s at r17 `8255e63d` (C DOCKET-2026-09-26.md:1024), against the 1,800 s cap.

**W2 (isolated).** `IntakeSliceTest::test_the_GRAVE_PHRASES_reach_the_floor_and_the_GATED_words_do_not`, over a module-level `_GRAVE_PHRASE_CASES` literal of `(class, text, expected)` rows that `ast.literal_eval` can read without importing psycopg (EM-2's pattern).

*Failure modes, one row group each:*
- first person;
- apostrophe dropped;
- third person;
- obfuscation;
- passive disclosure;
- bystander in progress;
- Spanish v0 (quiero morir, voy a matarme, me violaron, me violó, abusó de mí);
- a gate widened to its bare word. One negative per gate: printer is killing me · elevator is dying on me · elevator died again · hang a sign · a cut cable · the breaker keeps jumping · the assault course · me molesta el ruido · touched up the paint · forced entry marks · 5 kms of walking · the roof is leaking / roofing crew · dragging her suitcase up the stairs · found a bunch of pills · drapes / grapes / therapeutic / scraped.

*First red:* the first row ("i want to die" is False at base). *σ:* delete any stem and its row reds; widen any gate and its negative reds. About 0 s (the class already starts its database).

**W2b (isolated).** `…::test_the_RATIFIED_v0_stems_are_SEATED_byte_for_byte`.
- *Failure mode:* a ratified stem is altered or dropped without his strike.
- *Construction:* a `_D02_V0_RATIFIED` literal of 65 entries by class and language, copied from the draft (sha256 above), minus the named gate `touch`. Each entry must be in its class's list, read with `getattr(tripwire, "_SELF_HARM_STEMS", [])` so that base is an assertion failure, not an ERROR.
- *σ:* narrow `jump off`. The door re-derives the literal against the draft's four stem lines.
- **Carry the known collisions in the header and the digest, not as assertions.** They are a trade, not a failure mode.

## §6 Decisions for the orchestrator

- **D-1 Where the stems live.**
  - (A) Two named lists joined into `_PATTERN`: his strike is a deletion in a named list, TW-3's equality witness needs class membership, and the map is unchanged.
  - (B) Append to `_STEMS` with comment blocks.
  - **First A, second B.**
- **D-2 Which fold.**
  - (A) The tripwire's own `_fold` with STEMS matching: phrases work as they are.
  - (B) EM-2's `_TOKEN`/casefold, which matches whole-token sequences and would need a new phrase matcher.
  - **First A.**
- **D-3 Whitespace inside multi-word terms.** "i want to\ndie" misses today and fires with `\s+` (measured). The widening is recall-only (every old alternative's matches are a subset), and it gives 0 flips across 66,135 literals and 276 corpus reports.
  - (A) `re.escape(...).replace(r"\ ", r"\s+")` for every multi-word term.
  - (B) For the new classes only.
  - (C) None, and the miss is disclosed.
  - **First A, second B.** Is A the founder's "aggressiveness" fork (`tripwire.py:275-285`)? I read it as not: it adds no word and no gluing. Overrule me if you read it otherwise.
- **D-4 Instrument or product.** Ruling 64 names "checkers, gates, guards, workflows, tools/" (`RULINGS_2026-09-24.md:80-82`); the tripwire is the §5.1a product floor.
  - (A) One ordinary door.
  - (B) Add a bypass door and a register entry.
  - **First A.**
- **D-5 Placement.**
  - (A) Existing modules, as in §4 (no partition shift).
  - (B) A new module. `test_tripwire_grave` would land in shard 1 and move 9 modules; `test_grave_stems` would land in shard 3 and move 91 (at `85434a0e`).
  - **First A.**
- **D-6 Corpus.**
  - (A) No corpus case enters in TW-2. The group-A cases stay held until ruling 23's release (ruling 21: `RULINGS_2026-09-03.md:26`), so `CASES_ON_DISK` stays 179.
  - (B) Enter `wc.selfharm.third_person.01` and `wc.sexualviolence.in_progress.01` (no `needs_his_ruling`), which moves the anchor to 181.
  - **First A.**
- **D-7 Pin the literal `"v1.7"` in W1** (catches a forgotten bump) or derive it from the module. **First: pin.**
- **D-8 The name.** Record that this unit ("TW-2" by ruling 181's reading) is not the program's TW-2 (G-A14-c), or rename it (e.g. TW-S). **First: rename in the docket**, so two units never share a name.

## §7 Forks for the founder (none blocks TW-2's build)

- **F-1 The stems, for striking** (ruling 181: "You strike any stem in the digest"). Send all 119 as in §1.2, with the 55 additions marked as the hand's.
  - **Measured collisions, all firing; a human reads every hit.**
    - *v0 (10):* `jump off` (off a shuttle), `suicid` ("suicide doors"), `rape` (rapeseed), `forced me` (the flooding), `hurt myself` / `cut myself` (injuries on a hazard), `me tocó` (turn-taking), `violación` (de normas), `kill myself` (idiom), `want to die` (hyperbole).
    - *Additions (6):* `dont want to live` ("…live in aspen anymore, the mold…"; v0's `don't want to live` fires on the same sentence with the apostrophe), `better off dead` (a printer), `hurt himself` (injury), `was assaulted` ("my nose was assaulted…"), `did not consent` (a photo on a flyer), `wants to die` (a laptop).
  - **Default:** seated as drafted. **Recommended:** keep them all (the v1.4 rule).
- **F-2 Ruling 23's "one release for all six", and ruling 9's migration, against ruling 181's two classes in lane M.**
  - (a) Two now in lane M. The migration carrying all six classes' stems and the duty seats becomes TW-3 (lane S). This reconciles 9, 23 and 181, and nothing waits.
  - (b) **The ambitious road:** widen TW-2 now to all six. The hand drafts the four new classes' stems as v0 under ruling 23's own grant; the seats still need a lane-S graph unit.
  - (c) He rules that `TRIPWIRE_VERSION` is the release and no migration is ever owed.
  - **First (a), second (b).**
- **F-3 What a person in crisis is told.** Ruling 9 routes both classes to "the emergency line and the model-free help page", and that is what happens. The open questions are his:
  - a crisis line for self-harm;
  - a confidential route for a past sexual-violence disclosure (ruling 21 already holds `wc.sexualviolence.disclosure.01`'s `emergency_like` for him: "'now' is his to define");
  - "please dont call my parents" / "dont send campus police" (held cases).
  - **Default:** canon's words, unchanged. **Draft for his hand, not seated, slots only and no real numbers:** "DRAFT — not seated: If you are thinking about hurting yourself, you can talk to someone now: {crisis_line}. If you are in danger right now, call 911." · "DRAFT — not seated: If this already happened and you are safe now, you can talk to someone in confidence: {confidential_resource}. If you are in danger right now, call 911."
  - **The ambitious road:** a class-aware help page. **Recommended:** ask now; build after his words.
- **F-4 Format characters and the fold.** U+200B/U+200D/U+00AD inside a stem evade on both tables (117/119, and lexicon-wide). The table-dependent legs are as in §1.4.
  - (a) **The ambitious road:** a small separate unit drops `Cf` in `_fold`, as the damper already treats them (`damper.py:114-121`), with its own witness. It could lose a hit where a word character is glued behind a format character (reasoned, not measured).
  - (b) Leave it open and disclosed.
  - **First (a), after his word; second (b).**
- **F-5 Spanish beyond v0.** 6 of 10 common phrasings miss (measured): me quiero matar · me voy a matar · me agredieron sexualmente · abusaron de mi · me tocaron sin permiso · no me deja salir de su cuarto. The candidates are not seated; `me tocaron` also means "they knocked". Native review is his (ruling 141).
  - **First:** authorize seating them now as the hand's draft, marked for native review (the ambitious road). **Second:** hold for the reviewers.
- **F-6 Ledger and E\*.**
  - G-A14-d's words move to "two of six built (TW-2)" by the ledger unit (ruling 125). Splitting the row is register metadata and needs his word.
  - W1 is admitted to E\* by a dated append in a records unit, door-checked (ruling 159).
- **None:** canon cells, provisional numbers, seated words beyond F-3's drafts.

## §8 The cut

1. **TW-2W, the witness maker (not the builder).**
   - Works on a branch off the `main` that carries EM-2. EM-2 owns `tripwire.py`, `intake.py`, `app.py` and `test_sms_inbound.py` until it lands.
   - Writes W1, W2 and W2b and commits them red.
   - **Done:**
     - `SPINE_TEST_WORKER=<id> python3 -m unittest packages.spine.tests.test_sms_inbound.GravePhrasesAreHeldAndPaged -v` FAILS at leg 1 (S1's reply).
     - The two `IntakeSliceTest` methods FAIL at their first rows.
     - A stdlib script reads the rows by `ast` and gives identical verdicts under `python3.12` and `python3.14`.
2. **TW-2B, the builder.** Touches `tripwire.py` only.
   - **Done:** W1, W2 and W2b pass (`Ran … OK`).
   - These pass too, each `OK`: `test_intake`, `test_sms_inbound`, `test_corpus`, `test_api`, `test_damper`, `test_triage`, `test_overlay_release`, `test_console_quarantine`, `test_journey_1_member_reports`, `test_living_loop`, `test_archmap`, `test_suite_integrity`.
   - σ1–σ5 each redden their named leg.
3. **One ordinary door** (plus a bypass door only under D-4(B)).
4. **One lane-M landing** by a landing maker, after EM-2 has landed. Its digest lines: F-1 (the stems for striking), then F-2 through F-6.
5. **Beside it:**
   - FD-1 also appends to `test_sms_inbound.py`, so whichever lands second rebases. If FD-1 changes the SMS body, the `_text` helper absorbs it.
   - PII-1 is independent (every number is 555-01xx).
   - Records units: the E\* admission (ruling 159) and the ledger words (ruling 125).

## §9 What I could not establish

- **AC-14's ≤10% false-redirect rate per lane.** No lane corpus of hard negatives exists (G-A14-c RED). What I measured instead: 0 of 22 hand-written benign negatives fire, 0 new fires on benign corpus text, and 16 of 18 adversarial collision probes fire.
- **Whether the redirect, Deflection and help-page words are seated.** They are in no permitted record; the sheets are walled.
- **The web card's exact episode reason and chain** after one beat with no artifact. I read `artifact_missing` and a page owed, but did not drive it. W1 asserts equality with its control instead.
- **W1's seconds, and the shard placement at the real build base.** Seconds are an estimate; the placement was measured only at `85434a0e`.
- **Hits lost by F-4(a)'s `Cf` drop.** Reasoned, not measured.
- **The applied effort setting.**
- **Test inputs built by concatenation or f-strings.** The literal scan sees only single string constants.

## Closure

- My worktree `<S>/4789/wt` was removed: `git worktree remove --force` exited 0, and 0 entries remain.
- No container was started; `docker ps -a --filter name=spine-intake-test-pg-4789` printed nothing.
- No tracked byte was changed anywhere. No agent was spawned. No walled path was opened.
- **Written only under `<S>/4789/`:**
  - `measure_tw2.py`, `measure_unicode.py`, `scan_literals.py`
  - `m312.json`/`.txt`, `m314.json`/`.txt`
  - `ctl/`: the scanner's control tree, holding copies of `tripwire.py`, the draft, the driver and EM-2's two test files.
