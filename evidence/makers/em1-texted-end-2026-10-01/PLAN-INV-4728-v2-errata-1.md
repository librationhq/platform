*Saved by the orchestrator from investigator 4728 (EM-1 v2's Errata 1)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 3 of 3 in that transcript.*

# ERRATA 1 to the EM-1 PLAN v2 — Investigator 4728

*This is a standalone correction that a maker reads beside PLAN v2. Where the two differ, this errata governs; everything else in v2 stands. It answers door 4741's re-check (REFUSED on B1, with advisories A1–A5) and the hand's decisions in PR-189 (3).*

**What this errata settles**
- **EM-1 now lands only after PII-1.** Today's person-data guard cannot see a texter's number in the form the platform stores and shows it. I measured that, and I measured that PII-1's planned cure makes the guard see it. The route adds no pattern of its own.
- **Journey 1's correction is given as the exact bytes** the maker writes and the re-binding door judges. I checked that the change touches only the docstring and leaves the assert count at 96.
- **The draft marks carry no ⚑.**
- **The founder's items 1 and 2 are rewritten**, S-2's cost is completed, and the landing order is EM-2, then PII-1, then EM-1.

## Basis
- **Who I am.** Investigator 4728 (Claude Opus 5.5). My definition pins extra-high effort; the founder asked for high; I ran as defined. I am report-only and spawned no agents.
- **What I read:**
  - door 4741's `V2-RECHECK-REPORT.md` whole, and its `pii_probe.py`;
  - PR-187 (10) and PR-189 (3) in C's `PRESUMED_RULINGS.md` (:1905-1912, :1923-1930);
  - PII-1's plan whole (C `…/investigations/pii1-phone-guard-E164-PLAN-INV-4748/PLAN.md`, its §1 pattern and §4 paths).
- **Where I read and ran.** At `d3c31be4c45adb9e415cb00cef0437f7988480dd`, in my detached worktree `<S>/4728/wt3` (removed). I used no container: nothing here needed one.
- **What I ran:**
  - **`e1_pii.py`** (no database; its probes are assembled at run time and it prints no value). It runs today's guard, then PII-1's planned cure patched in memory: PII-1 §1's appended alternative `\+\d{8,15}(?!\d)` and the anchored `ALLOWED_PHONE`.
  - **A check on journey 1's corrected block:** longest line, whether the syntax tree is equal once docstrings are neutralized, the assert count, and whether every struck span is verbatim.

## E1 — The person-data belt: B1 (replaces v2 change #6 and the matching text in §1.2, §2, §3 W-15, §5 I4, §8 and §9)

**What was measured** (`<S>/4728/e1_pii.py`):

| Reason carrying… | Today's guard (`non_fictional_pii`) | With PII-1's cure (in memory) |
|---|---|---|
| a dashed real-shaped number (v2's I4 probe) | `['phone']` | `['phone']` |
| **`+1` then ten digits written together** (how the SMS intake stores a From number) | **`[]`** | `['phone']` |
| fiction `+1`+555-01xx, short form | `[]` | `[]` |
| fiction `+1`+NPA+555-01xx, written together | `[]` | `[]` |
| R1 and R2 (no digits) | `[]` | `[]` |

This matches door 4741's `pii_probe.py`. The blind form is how the texter's number appears in the Ledger and in the card's export, so an operator copying it would type exactly that.

**The rule** (the hand's decision; PR-187 (10); PR-189 (3))
- **EM-1 lands only on a `main` that carries PII-1.**
- **The route's belt stays exactly v2 §1.2's single call to `non_fictional_pii`.** No second pattern is added in the route: one guard, cured once, in `pii.py`, by PII-1.
- **The builder may build on `d3c31be4`.** But §8's green evidence for W-I1 is taken only after rebasing onto the base that carries PII-1.

**Replace v2 §2's bullet** "Never seals a real-looking number or address typed into a reason (W-15)" **with:**
> **Refuses a reason in which the person-data guard (`pii.non_fictional_pii`) finds non-fictional person-data**, with W-15 (it names the kinds, never the value). The guard's reach is the guard's own. **CEILING, stated plainly: on any base without PII-1, the guard does not see `+1` followed by ten digits written together** — the form the SMS intake stores a texter's number in, and the form the Ledger and the card's export show (measured: `[]`). A reason typed in that form would pass the belt and be sealed into the append-only chain and its export for good. That is why EM-1 lands only after PII-1, whose cure sees that form (measured in memory: `['phone']`).

**Replace v2 change #6's wording** with: "The reason passes `pii.non_fictional_pii` at the route. It is refused with a 422 that names the kind, never the value. The guard sees `+1`-then-ten-digits only once PII-1 has landed; EM-1 lands after it."

**W-15, reworded** after `PersonDataInNotice` (notify/templates.py:197-201). This states what is refused, plus a normative rule:
> "the attempt's reason was refused: it holds non-fictional person-data ({kinds}); this is a fictional-only system (@example.edu / 555-01xx only), and a person's contact details must never be sealed into the record"

**W-I1, leg I4, gains a second probe (I4b).**
- **I4** (kept): a reason holding a dashed real-shaped number, assembled at run time as `"".join(("212", "-", "555", "-", "4242"))`.
- **I4b** (new): a reason holding `"".join(("+1", "212", "555", "4242"))`, also assembled at run time. **No literal of either shape is written in source** (the `test_console_instruction.py:75-90` `_asm` precedent).
- Each asserts a 422, that the response text does not contain the assembled value, and that nothing was staged for card (a).
- **At `d3c31be4`, before the build:** both answer 404 → ASSERTION `404 != 422` (by v2's measured route-absent 404). The "echoes nothing" check passes vacuously.
- **After the build, on a base without PII-1:** I4 is green and **I4b is red by the ceiling.** The belt passes the reason, the act answers 200 and seals it. This is expected, recorded and disclosed. It is not a build defect.
- **After the build, on the base carrying PII-1:** both are green. That base is the only one on which §8's done-evidence counts.
- **σ5** (drop the route's person-data belt): I4 and I4b are both red.
- **PII-1's own alternative** is PII-1's to witness. Deleting it on the PII-1 base also reddens I4b.

**Add to v2 §9:** the ceiling above, verbatim, and "no build of EM-1 is landed on a base that lacks PII-1".

## E2 — Journey 1's correction as exact bytes: A1 (replaces the journey-1 bullet of v2 §1.8, and the words of §8 commit E)

**Before.** The ten lines that start `  * **J-1.distress, the missing half**` and end `    \`surface: member_web\` deflection.`. At `d3c31be4` these are :92-101, with sha256 of the block and its final newline `5fedc11a18e7a7124de5f28187e6da1eb34643f84c26b38de164aeff6ce775fb`. **If that block differs on the `main` of EM-1's day, the maker stops and reports; the door judges the new before-text.**

```
  * **J-1.distress, the missing half**: the SMS deflection seal, the retry
    ladder, the ten lanes and SEC-5. ③'s card keeps `engaged`: only the web
    surface's render moves an overlay past it and the handoff moves only from
    `contact_attempted`, so under 0003's `overlay_blocks_terminals` an SMS
    tripwire card reaches no terminal by any lawful path — the journeys
    map's "SMS: dead end" (`evidence/maps/journeys-2026-09-24.md`), named
    here, not asserted. Not a lawful path, and not driven here: the render
    route is session-less and keyed by `report_id` alone, which the open
    queue serves, so anyone could advance an SMS card by it and seal a false
    `surface: member_web` deflection.
```

**After.** Exactly these 21 lines. The only variable is `YYYY-MM-DD`, which is the commit's date read from `date`.

```
  * **J-1.distress, the missing half**: ~~the SMS deflection seal,~~ the retry
    ladder, the ten lanes and SEC-5. ③'s card keeps `engaged`: ~~only the web
    surface's render moves an overlay past it~~ the web surface's render, or a
    named human's recorded attempt on a texted card, moves an overlay past it,
    and the handoff moves only from `contact_attempted`, ~~so under 0003's
    `overlay_blocks_terminals` an SMS tripwire card reaches no terminal by any
    lawful path — the journeys map's "SMS: dead end"
    (`evidence/maps/journeys-2026-09-24.md`), named here, not asserted~~ so an
    SMS tripwire card reaches a terminal only through that attempt and then
    the handoff; the journeys map's "SMS: dead end"
    (`evidence/maps/journeys-2026-09-24.md`) was true when it was written.
    ~~Not a lawful path, and not driven here: the render route is session-less
    and keyed by `report_id` alone, which the open queue serves, so anyone
    could advance an SMS card by it and seal a false `surface: member_web`
    deflection.~~ (Corrected YYYY-MM-DD, words only, by EM-1: the founder's
    ruling 126 chose a named human's own recorded attempt
    (`POST /api/console/cards/{card_id}/contact-attempted`) over an SMS
    deflection seal, so that seal is no longer a missing half; this journey
    does not walk the attempt, and ③'s card keeps `engaged` here; since PR-79
    (2026-09-29) the render route refuses every report that is not from the
    web, so nobody can advance an SMS card by it. Re-bound under ruling 123.)
```

**Every clause v2 §0.7 lists as false is covered:**
1. "the SMS deflection seal" as a missing half: struck; ruling 126 chose against it.
2. "only the web surface's render moves an overlay past it": struck and replaced.
3. "an SMS tripwire card reaches no terminal by any lawful path": struck and replaced.
4. "anyone could advance an SMS card" by the render route: struck, and dated to PR-79. Door 4741 verified PR-79 as commit `83476e3d`, 2026-09-29.
5. The map's "SMS: dead end": dated as true when it was written.

**What stays unstruck, because it is still true:**
- "③'s card keeps `engaged`" (the journey never attempts);
- "the handoff moves only from `contact_attempted`";
- "the retry ladder, the ten lanes and SEC-5".

**Checked in `wt3`:**
- the longest line is 78 characters;
- the syntax tree with docstrings neutralized is equal before and after: `True`;
- the `assert*` calls go from 96 to 96;
- each of the four struck spans is verbatim in the original: `True` ×4.

The rest of commit E is as v2 §8, unchanged:
- the `check_source` refusal is recorded first, verbatim;
- exactly one digest (journey 1's) moves in `tools/stranger_sources.json`;
- `check_source` then prints PASS, "14 files, required_ids 6";
- journey 1 and `test_stranger` are `OK`;
- the revert is `git revert` of E alone;
- an ordinary door signs the file at E, and a second door is charged only with ruling 123's question.

## E3 — Draft marks without ⚑: A2 (replaces v2 §1.7's "Each new sentence carries `⚑ DRAFT — not seated`" and §3's matching words)
- Each new sentence W-1 to W-8 in `Holds.tsx` carries the comment `DRAFT — not seated (SR-5; ruling 126)`. **It carries no ⚑.** So when he seats a sentence, the landing that removes its mark deletes no ⚑ line.
- The dated lines written beneath the ⚑ header (:85-97, :79-83) and beneath `OverlayRow`'s doc (:351-356) also carry no ⚑.
- They say that the attempt act's sentences are not on the walled sheet: each is marked "DRAFT — not seated" in its own comment and goes to his weekly batch.
- All 24 existing ⚑ lines stay byte-identical, as v2 already requires.
- No witness asserts on ⚑.

## E4 — The founder's items 1 and 2, rewritten: A3 and A4 (replace items 1 and 2 of v2's "WHAT GOES TO THE FOUNDER"; items 3 and 4 stand)

**1. When a person texts a danger word, should the platform start the same automatic safety-desk contact it starts for a web reporter?**
- **Why it is his.** Today, and only on the fictional campus, a web reporter's emergency starts an automatic, time-limited contact of a **simulated** safety desk once the website confirms it showed the person the 911 message. The "desk" is a local fake receipt store standing in for a real one. The system refuses to run this path on any campus not marked fictional. **No real desk is contacted anywhere.** A texter's emergency gets only a page to the human on call and ruling 126's human steps.
- **What it decides.** Whether a phone carrier's delivery receipt for the 911 reply may stand in, for a texter, for the website's "shown to the person", once a real text-message provider and a real desk exist.
- **The evidence.** A delivery receipt is the carrier's claim that the text reached the phone network, sometimes the handset. It never shows that the person read it. It arrives only once a real SMS provider is connected.
- **First recommendation:** yes, as the destination. Build it only after:
  - the SMS provider's adapter can take delivery receipts (activating it is his act);
  - the limit on how many automatic handoffs can start (EM-4);
  - a pilot has measured how reliable receipts are.
  Keep the human path beside it.
- **Second recommendation:** no. Texters stay on the human path permanently, protected by the page and the reserved-word hold.
- **Built meanwhile:** EM-1, and the provider adapter to its seam (ruling 138). Nothing of the automatic path.

**2. How may a named staff member lawfully reach the person who texted?**
- **Why it is his.** The console deliberately hides reporters' contact details, but a texter's phone number still shows in two places, both open only to a signed-in operator:
  - **the card's Ledger**, in its current read and its "as recorded" read (routes at console_api.py:905 and :943; shown by Ledger.tsx:198), as the actor of the report's first event;
  - **the card's export** (the downloadable proof file, console_api.py:1506), in the same field.

  Both are a known gap already set down to be closed (door 4695's A6, recorded for ledger row G-A16-c). The console cannot call or text anyone.
- **What "this panel" means.** In the operator's new sentence (W-1), "this panel shows no number" means the card's **holds panel**, the emergency-hold row where the new "record an attempt" control sits. That panel shows no number for anyone.
- **What it decides.** Whether, and under what record, a staff member may see a texter's number in order to call back. The ruling's own example was "a call-back".
- **The options:**
  - (i) never through the platform: staff use the campus's own means and record what they tried;
  - (ii) a named staff member may reveal the number for a live texted emergency only, with a reason, and the reveal itself is sealed in the record;
  - (iii) a masked call-back placed through the SMS provider (a real service, his activation).
- **First recommendation:** (ii), as its own unit after his word, with the Ledger and export gap closed in the same stroke so that the reveal is the only way to the number.
- **Second recommendation:** (i), permanently.
- **Built meanwhile:** EM-1's recorded attempt, which assumes (i). Nothing relies on the Ledger or export gap.

## E5 — S-2's cost: A5 (adds to v2 §6 S-2)
Before its migration is written, S-2's own plan must **first measure the number of test fixtures** that stage, or seal, a row whose `card_id` names no card row in that campus. Examples are a made-up card id, or a card inserted in another campus. The composite key would refuse each one, so each must move to a real card or become an expected refusal. **That count is not measured here.** v2's pin estimates (governed foreign keys 53 → 54, internal RI 456 → 460) stand as estimates.

## E6 — Order and file owners (replaces v2 §8's "Shared files" table)

| File | Owner | Order |
|---|---|---|
| `test_journey_1_member_reports.py`, `tools/stranger_sources.json` | EM-2 first (its own ruling-123 correction of the reserved-words bullet). PII-1 touches neither. **Then EM-1's commit E**, re-cut on the `main` of its day: it checks E2's before-block digest, and moves the digest EM-2 left. | **EM-2 → PII-1 → EM-1** |
| `pii.py`, `test_fictional_register.py`, `test_pii.py`, PII-1's new test module, `test_lifecycle.py`, `test_send_worker.py` | PII-1 only. EM-1 imports `non_fictional_pii` unchanged; its behaviour widens, its interface does not. | PII-1 before EM-1 |
| `ARCHITECTURE_MAP.md` | PII-1 regenerates it (its new module), then EM-1 regenerates it after rebasing. | — |
| `test_overlay_release.py`, `Holds.test.tsx` | EM-1's U-W | — |
| `release.py`, `console_api.py`, `holds.py`, `Holds.tsx`, `fold.py`, `handoff.py`, `EXPORT_FORMAT.md` | EM-1's U-B | EM-3 after EM-1 (`handoff.py`) |
| `test_human_act_actor.py` | EM-1's U-B, commit C | — |

**Also:** EM-1's §8 done-evidence runs on the base that carries EM-2 and PII-1, after rebasing. Re-derive the shard partition there, because PII-1 adds a module; v2's shard numbers were taken at `d3c31be4`.

---

**Could not verify in this pass**
- **PII-1's cure is measured only in memory,** on its planned §1 pattern. The landed `pii.py` must be re-run by EM-1's maker on the day.
- **EM-2's final bytes of journey 1**, and so whether E2's before-block still matches on the `main` of EM-1's day. The maker checks the digest.
- **Vitest and the web build**, as in v2.
- **The production database role**, as in v2.

**Closure**
- `<S>/4728/wt3` removed (`worktree remove --force`, exit 0; 0 entries under `scratchpad/4728`; status was clean).
- No container was used (count 0).
- Written, only under `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4728/`: `e1_pii.py`, and `j1_after.txt` (E2's after-text).

**Clock** (`date`): started Wed Sep 30 22:41:05 IST 2026; worktree removed Wed Sep 30 22:44:35 IST 2026.
