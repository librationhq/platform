# SEATED SENTENCES — 2026-09-24 (ruling 90)

**What this file is.** The register of member-facing and console sentences the founder seated on 2026-09-24 in session, by selecting "seat all as drafted" for each of the four sections of `exchange/SEATING_DRAFTS_2026-09-02.md` (sha256 `50f283d046c02731…` at commit 14a78902). The sections below are that file's §1–§4, copied byte-for-byte by the hand; nothing is reworded. Where his own lane already holds a leaf's ride-back question, his stands and that row is moot (the drafts' own note). He may strike or amend any sentence at a sitting; a strike or amendment is appended below the seated text, dated, never edited into it. The D-02 tripwire stems and the per-campus place names are not here (drafts §5).

**How a build uses it.** The lexicon and the send classes are wired to these sentences by ordinary landings under ruling 89; until a landing wires a sentence it stays null in code. The slots `{place}`, `{leaf phrase}`, `{owner role}`, `{actor}` and `{class}` are filled by the card, never by a person's name. Nothing here sends; no real person reads any of it until his word under ruling 20.

---

## 1. The ride-back (F-009 (A): an opaque per-ask token link; the page asks ONE question; Yes/No seals confirmed/negative against the card the token names)

**The carrying SMS (one sentence after the safety line):**
> If this is an emergency, call 911 or campus safety now. Campus follow-up about {place}: the work you reported has been recorded as done. Open the link in this message to tell us whether it held. Reply STOP to opt out of routine texts.

**The page's lead, above the question:**
> You told us about {place}. The work has been recorded as done. One question, from where you are:

**The question, one per ride-back leaf. POLARITY: in every one, YES means the fix held (seals `confirmed`); NO means it did not (seals `negative`). A third answer, "I can't tell from here", seals nothing and leaves the window running — the maker builds it; the words are his.**

| leaf | the question |
|---|---|
| `access.entrance` | You reported a door or entrance that could not be used. Can it be used now? |
| `access.wayfinding` | You reported a sign, map, or marking that was missing or wrong. Can you find the way now? |
| `utility.lighting` | You reported lighting that was out or failing. Is the light working now? |
| `utility.hot_water` | You reported hot water that was missing. Does hot water run there now? |
| `condition.water_intrusion` | You reported water coming in where it should not. Is it dry there now? |
| `condition.surface_obstruction` | You reported something blocking a path, stair, or floor. Is the way clear now? |
| `condition.environmental` | You reported heat, cold, air, or noise that made a space hard to use. Is the space usable now? |
| `condition.pest` | You reported pests. Is the space free of them now? |
| `service.custodial` | You reported an area that needed cleaning. Is it clean now? |
| `service.waste` | You reported waste that was not collected or was overflowing. Has it been dealt with? |
| `service.grounds` | You reported a problem with the grounds outdoors. Has it been put right? |
| `service.food_operations` | You reported a problem with food service there. Is it running as it should now? |

**The answers (buttons):** Yes · No · I can't tell from here.
**After an answer:** Thank you. That is recorded against your report.

## 2. The affected sample (4c: people beyond the reporter; a sample of one is lawful)

**The carrying SMS:**
> If this is an emergency, call 911 or campus safety now. Campus follow-up about {place}: a problem there ({leaf phrase}) has been recorded as fixed. Open the link in this message to tell us whether it is, from where you are. Reply STOP to opt out of routine texts.

**The page's lead and question:**
> A problem near {place} was reported and the work has been recorded as done: {leaf phrase}. From where you are, has it been put right?
Answers: Yes · No · I don't use that place.

## 3. The reporter's return (D-14 / F-11: told the disposition; can appeal) — the same token-page pattern

| disposition | the sentence |
|---|---|
| received (queued) | We have your report about {place}. It is with the campus. This page will say what happens next. |
| routed | Your report about {place} has been given to {owner role}. |
| work recorded done | The work you reported at {place} has been recorded as done. |
| verified (the fix held) | Your report about {place} is closed. The fix held. |
| closed unverified | Your report about {place} is closed. We could not confirm the fix with anyone. If it has not been put right, tell us again. |
| not something the campus can act on | Your report is not something the campus can act on. If you think that is wrong, you can ask for it to be looked at again. |

**The appeal (a link on every closing sentence):** Ask for this to be looked at again. — then one field: Tell us in a few words why. — then: Thank you. A person will read this.

## 4. The two verification words on the console (the ledger's headline; today `lexicon.ts` maps both to null and renders them raw)

| word | the headline |
|---|---|
| `verification.class_selected` | Verification: {class} chosen by {actor}. |
| `verification.confirmed` | Verified: the fix held, attested by {actor}. |

(Where `{class}` is one of: the reporter's word · a sample of those affected · an operator's attestation — his phrasing of the three classes is owed with these.)

