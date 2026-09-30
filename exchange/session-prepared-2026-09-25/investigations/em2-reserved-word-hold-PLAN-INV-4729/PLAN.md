*Saved by the orchestrator from investigator 4729 (the plan for EM-2, the reserved-word hold)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# THE PLAN — EM-2: a texted reserved word places the emergency hold and pages (ruling 127). Investigator 4729

**This plan needs no migration.** The unit is built on `main` at `aec4670b` and lands by itself (§4). It does not move to the r17 queue.

## Basis

**The tips I read**
- `origin/main` = `aec4670ba83f7613a85f83a33628e2034ffa5c3e`, from `git -C W2 rev-parse origin/main`.
- I read it in my own detached worktree, `<S>/4729/wt`, made with `git -C W2 worktree add --detach … aec4670b`. That worktree is now removed (see Closure).
- Records checkout C is at `9062cac4`. From it I read:
  - `PROGRAM-PHASE-1.md` (EM-1…EM-4, TW-1/TW-2);
  - door 4695's `REPORT.md`;
  - plan 4683's `PLAN.md` (§3, §7-S3).

**Effort.** My definition pins extra-high. The founder asked for high. I ran as defined and cannot observe the setting.

**What I ran.** Everything was pure Python in my scratch directory. No container, no database, no network. I made no edits in any tree.

**Slip, disclosed.** One of my read-only measurement commands began `cd /private/tmp && python3 - …`, which is a `cd` in a command chain. The walls forbid that. It ran a pure computation over my own scratch files and changed nothing. I did not repeat it.

**Where my brief differs from the bytes**
- **r17 integration tip.** The standing brief says `claude/r17-integration` = `8255e63d`. W2's ref reads `9133c95e`. That is one commit later and changes only `design/console/DESIGN.md` (`git diff --stat 8255e63d 9133c95e`: 1 file). `8255e63d` is its ancestor (merge-base exit 0). This does not affect EM-2.
- **Files touched.** The program's EM-2 entry (`PROGRAM-PHASE-1.md:339-347`) says EM-2 touches `api/app.py`, `intake/intake.py` and `test_sms_inbound.py`. My design also needs four more paths, each for a reason in §4:
  - `intake/tripwire.py`, where the rule lives;
  - `intake/damper.py`, the queue lane and the burst carve-out;
  - `console/quarantine_read.py`, the quarantine's lane;
  - `ARCHITECTURE_MAP.md`, regenerated.
- **The root's citations all hold:**
  - `app.py:706` is the `sms_inbound` signature;
  - `:266` is "An SMS cannot render a persistent button, so a reserved";
  - `:762` is "A reserved emergency word does NOT short-circuit — it falls through";
  - `:817` is "The REDIRECT (a tripwire hit or a reserved word — a fact about the";
  - `handoff.py:839` is in the pass-1/1b comment ("Pass 1b takes the SMS-only `engaged` ones as manual obligations");
  - `handoff.py:1445` is in `sweep`'s docstring;
  - door 4695's report and plan 4683 are where the brief says, and S3 is at `PLAN.md:495-498`.
- **Sealed list.** The standing brief names fifteen sealed paths. `tools/session.py:108-121` lists twelve; the brief adds `CLAUDE.md`, `1_Vision.md` and `CAMPAIGN_CONTRACT.md`. EM-2 touches none of the fifteen.

---

## §0 What exists

### 0.1 The SMS route today — `packages/spine/api/app.py`
- **:263-269** — the "affirmative control, SMS-native". The comment reads: *"An SMS cannot render a persistent button, so a reserved word is its equivalent — and it ALSO enters intake (below), because a person naming an emergency is a report, not only a redirect."* Then `SMS_EMERGENCY_KEYWORDS = ("EMERGENCY", "911", "URGENT", "SOS")`.
- **:749** — `keyword = body.body.strip().upper()`. This strips whitespace only, never punctuation.
- **:750-758** — the STOP/START synonyms and INFO return before intake.
- **:766** — `forced_redirect = keyword in SMS_EMERGENCY_KEYWORDS`. The whole stripped body must equal one word.
- **:781-786** — the phone match. It is `EXISTS` over live `member_contacts`, recorded as provenance `endpoint_matched` (:802). The tier stays `unverified` (:791, and `_witnessed_tier` at :130-141).
- **:787-804** — every other body goes to `submit_report` as `member_sms`.
- **:807-810** — HELP returns `SMS_HELP_REPLY` after durable intake.
- **:811** `hit = tripwire_hit(body.body)` and **:822** `redirect = hit or forced_redirect`.
- **:823-826** — the reply. `SMS_EMERGENCY_REDIRECT + " " + received` when redirect or the breaker is elevated; otherwise `received + " " + SMS_SAFETY_LINE`.
- **:827-828** — `emergency_redirect=bool(redirect)`.
- **:729-730** — *"Nothing here SENDS: the reply is returned text"*.
- **:443-446** — the render route answers 409 for any non-web report, so an SMS card never renders a deflection.

### 0.2 Intake, damper, tripwire
- **`intake/intake.py:112-113`** — `hit = tripwire_hit(content_text) if content_text else False` / `overlay = "engaged" if hit else "none"`. This is the only place an overlay is set at birth.
- **`intake.py:131-132`** — the floor-upward rule: `if hit and intake_priority != "tripwire_lexicon": intake_priority = "tripwire_lexicon"`.
- **`intake.py:133-142`** — the sealed payload: `tripwire: {version, hit}`, and `_actor: {type: human, ref: reporter_ref or "anonymous"}`.
- **`intake.py:145-176`** — one transaction: the card INSERT with its overlay (:147-150), the report, and the staged `report.received` (:173-176).
- **`intake/tripwire.py`**
  - `:39` — `TRIPWIRE_VERSION = "v1.6"`.
  - `:49-80` — the lexicon. None of the four words is in it: my run gives `tripwire_hit` False for `'SOS'`, `'911'`, `'EMERGENCY'`, `'URGENT'` (`<S>/4729/m/cases-py314.txt`).
  - `:188-190` — `_fold` is NFKD, lower-case, and drops combining marks.
  - `:305-306` — `tripwire_hit`.
- **`intake/damper.py`**
  - `:411-424` — `priority_of(content_text)`, whose first branch is `tripwire_hit`.
  - `:782-785` — the admission is serialised by `pg_advisory_xact_lock(hashtext(tenant:channel))`.
  - `:84-87` — the cap is 20 `unverified` reports per 60 s.
  - `:845-850` — the burst carve-out is `and not tripwire_hit(content_text)`.
  - `:856` — `priority = priority_of(content_text)`.
  - `:887-888` — `deferred = (burst > BURST["identical_tolerance"] and priority == "normal")`, where the tolerance is 2 (`:105`).
  - `:743` — *"Returns a disposition — NEVER a refusal."*
  - `:9-14` — no per-person limit, by law.
  - The drain (`:946-977`) and the quarantine readmit (`:1331-1338`) re-enter through `intake_report` / `submit_report` with the row's own `source_channel`.
- **`console/quarantine_read.py:306-307`** — `claimed_lane=priority_of(text)`. Its docstring (`:207-216`) calls this *"the same function the arrival path computes with"*.

### 0.3 The store
- **The overlay set.** `cards.overlay` accepts only four values (`0003_cards_and_tuple.sql:58-59`): `'none','engaged','contact_attempted','handoff_confirmed'`.
- **Terminals are blocked while the hold is live.** `overlay_blocks_terminals` (`0003:69-71`): `base NOT IN ('resolved','closed_unverified','closed_not_campus','merged') OR overlay NOT IN ('engaged','contact_attempted')`.
- **The priority values.**
  - `reports.intake_priority` CHECK (`0013:55-56`) and `intake_overflow.priority` CHECK (`0004:134`) both admit `('tripwire_lexicon','lep_low_confidence','normal')`.
  - The queue views rank `tripwire_lexicon` first (`0016:53-54`, `0018:74`).
- **`report.received`** is a 0002 literal (`0002:31`). No payload-key whitelist exists in `store/fold.py` or `verifier/` (searched).

### 0.4 The landed SMS distress arm, which pages without change
- **Pass 1b** — `handoff.py:858-866`, `_SMS_ONLY_ENGAGED`: *"an `engaged` card with at least one report, EVERY report `member_sms`, and no episode yet … the guard records it manual_required / no_compatible_predecessor / discovery_only, and pass 5 pages the on-call human. Nothing is sent."*
- **The loops** — `sweep` at `:1523-1526`. Discovery is `INSERT … ON CONFLICT (tenant_id,card_id) DO NOTHING` (`:1014-1016`).
- **The progress fact.** The guard stages `redirect.handoff_progress` with operation `discovered` and actor `system_job` / `emergency_handoff_worker` (`0127:708`, `:805`).
- **Pass 5**
  - `_page_owed` (`:1348-1374`) calls `paging._page`.
  - `_page` makes the `spine.pages` row with `ON CONFLICT ON CONSTRAINT page_one_per_subject DO NOTHING` (`paging.py:264`), and stages `page.sent` with actor `system_job` / `paging.sweep` (`paging.py:280`, `:284-287`).
  - A page goes out only when `spine.oncall_contacts` has a row (`handoff.py:1545-1546`, `:1366-1374`). Otherwise the episode is marked `unconfigured_contact`.
  - The organ runs only on a synthetic campus (`_fictional`, `:200-206`, checked at `:1515-1517`).
- **Timing.** `BEAT_SECONDS = 30` (`worker.py:343`) and `batch_limit` is 20 (`handoff.py:46`).

### 0.5 Today, exactly (Q1)
Read from the code above. The breaker is closed and the campus is not flooded unless the row says so. "Sealed" means `report.received`, staged in the intake transaction and sealed at the next fold. Its actor is `human` with ref = the sender's number (`intake.py:141`; door 4695's A6). Its payload carries `tripwire:{v1.6, hit}`.

| # | body (examples) | `forced_redirect` | tripwire | reply | `emergency_redirect` | card | hold (`overlay`) | paged |
|---|---|---|---|---|---|---|---|---|
| 1 | `EMERGENCY` / `911` / `URGENT` / `SOS` alone, any case, surrounding whitespace (`" sos\n"`) | yes | no | `SMS_EMERGENCY_REDIRECT + " Your report was received."` | true | yes | `none` | no |
| 2 | the same with punctuation (`SOS!`, `911.`, `URGENT!!`) | no (`"SOS!"` ∉ tuple) | no | `"Your report was received. " + SMS_SAFETY_LINE` | false | yes | `none` | no |
| 3 | inside a longer text with no lexicon word (`call 911 please`, `SOS lift stuck`, `URGENT: printer out of toner`) | no | no | as row 2 | false | yes | `none` | no |
| 4 | any of them plus a lexicon word (`SOS there is smoke`) | only if bare | yes | as row 1 | true | yes | `engaged` | yes: pass 1b then pass 5, with an on-call row, on a synthetic campus |
| 5 | matched number vs unmatched | identical except `provenance.endpoint_matched` true/false (:781-786, :802); tier `unverified` both | | | | | | |
| 6 | flooded (landed + queued ≥ 20) | reply "…received and is queued — not yet processed." (:813-816); no card until drain; at drain the overlay follows the tripwire | | | | | | |
| 7 | the 3rd identical non-lexicon text within 60 s | queued at priority `normal`, `not_before = now()+60 s` (deferred; `damper.py:887-901`) | | | | | | |

So canon's affirmative control, which *"routes to the safety-desk handoff regardless of keywords or model state"* (`ARCHITECTURE.md:278`, §5.1a(ii)), is reply-only on SMS today.

### 0.6 What is witnessed today
- **`test_sms_inbound.py`** — 13 tests (`grep -c`); door 4695 measured `Ran 13 tests in 17.452s`.
  - `test_a_reserved_EMERGENCY_word_still_ENTERS_intake` (:250-263) pins the bare word's redirect and that its report exists. Nothing pins the hold.
- **`test_overlay_release.py`**, class `SmsDistressCardIsSeenByTheHumanOnCall` (:261-556) — pass 1b through the real webhook, a beat, the list, the page, acknowledgement, claim, the 409 on confirmation, and the stranger's export (W1 :319-481).
- **`test_journey_1_member_reports.py:105-108`** (a bound file) says: *"the SMS reserved words (`EMERGENCY`/`911`/`URGENT`/`SOS`: the reply's redirect, and no hold — the map's "reply-only")"*. EM-2 makes that sentence false (D-8).

### 0.7 Ledger rows, word for word (the parts EM-2 serves)
- **J-1.distress** (`CAPABILITY_LEDGER.md:227`): *"Built: the tripwire (English and Spanish), the standing 911 line, the web deflection seal and the handoff hold. Missing: the retry ladder, the SMS deflection seal, ten lanes and SEC-5 — so an SMS tripwire card keeps `engaged` and can reach no terminal by any lawful path…"*
- **AC-14** (`:150`): *"The emergency floor without the model: the tripwire covers 2 of 12 lanes (English and Spanish), 28 of 2,400 utterances…"*
- **AC-4** (`:140`): *"Emergency redirect, the sealed web deflection, and the hold until a named human confirms the handoff. The retry ladder is owed. SEC-5 is open (`damper.py:34`)"*.

No sentence of the three becomes false with EM-2.

---

## §1 The design

### 1.1 The rule — one pure function in `intake/tripwire.py` (Q3)
It goes beside `_fold`, which it reuses. The sketch below is the design, not final bytes:

```python
#: Ruling 127 (2026-09-30). The hand's reading, recorded with the ruling: "as its
#: own word" is a token bounded by non-letters and non-digits, case-insensitive.
RESERVED_WORD_VERSION = "v1"
_RESERVED = frozenset({"emergency", "911", "urgent", "sos"})
_ANYWHERE = frozenset({"911", "sos"})
_TOKEN = re.compile(r"[^\W_]+")            # a run of letters and digits

def reserved_word_hit(content_text: str) -> bool:
    """A text that is only reserved words, or carries 911 or SOS as its own word (ruling 127)."""
    words = ["".join(str(unicodedata.decimal(c)) for c in t) if t.isdecimal() else t
             for t in _TOKEN.findall(_fold(content_text).casefold())]
    return bool(words) and (all(w in _RESERVED for w in words)
                            or not _ANYWHERE.isdisjoint(words))
```

**The cases.** Prototype `<S>/4729/m/rule.py`, run by `python3 <S>/4729/m/cases.py <wt>` under 3.14.3 (Unicode 16.0.0) and under `python3.12` 3.12.14 (Unicode 15.0.0). The two outputs differ only on the two U+1C89 rows.

| Held | Not held |
|---|---|
| `SOS`, `sos`, `"  Sos!  "`, `SOS.` | `S.O.S.`, `S O S` (D-3) |
| `911`, `911!`, `#911`, `call 911 now`, `HELP 911`, `room 911 heater broken`, `SOS button in lot C is broken` (false alarms the ruling accepts) | `9-1-1`, `9 1 1` (D-3) |
| `EMERGENCY`, `emergency!!!`, `URGENT`, `Urgent.`, `EMERGENCY EMERGENCY`, `urgent emergency` (D-4) | `URGENT: printer out of toner`, `emergency exit sign is out` (the ruling's carve-out) |
| fullwidth `ＳＯＳ`, `９１１`; Arabic-Indic `٩١١`; Devanagari `९११`; `ŚOS` (combining mark) | `the isosceles sign is bent`, `Rossos cafe is closed`, `9111 is my room`, `x911`, `911th`, `SOS911`, `0911` |
| `SOS\nJane` (signature after SOS); `911_`, `sos_help` (`_` is a boundary) | `EMERGENCY\nSent from my phone` (a signature makes the text longer: D-12) |
| | `🆘` (U+1F198 has no decomposition, `unicodedata.decomposition` = `''`: D-3), `!!!`, `HELP` |
| U+1C89+`SOS`: held on 15.0.0, not held on 16.0.0 | the same interpreter-table defect the tripwire's `\b` carries (`tripwire.py:193-299`); excluded from the witnesses and disclosed |

### 1.2 One answer, composed in `intake/intake.py`
`intake.py` owns the channel list (`:14-21`) and the lanes (`:33`), so the channel condition is written here, once:

```python
RESERVED_WORD_CHANNEL = "member_sms"   # the one channel ruling 127 reaches: a text

def engages(content_text, source_channel) -> bool:
    """Whether intake places §5.8's hold — one answer for the overlay, the lane,
    the burst carve-out, the quarantine's lane and the SMS reply."""
    return bool(content_text) and (tripwire_hit(content_text) or (
        source_channel == RESERVED_WORD_CHANNEL and reserved_word_hit(content_text)))
```

Five consumers read it, so the tripwire path and the reply path cannot disagree:
- (a) `intake_report`'s overlay and floor;
- (b) `damper.priority_of`;
- (c) the damper's burst carve-out;
- (d) `quarantine_read._row` through `priority_of`;
- (e) `sms_inbound`'s reply.

The web is untouched: `engages(x, "member_web")` is `tripwire_hit(x)`.

### 1.3 The hunks
1. **`intake/intake.py` `intake_report`.**
   - Keep `hit = tripwire_hit(...)` for the sealed tripwire verdict. Add `held = engages(content_text, source_channel)`.
   - `overlay = "engaged" if held else "none"`.
   - The floor becomes `if held and intake_priority != "tripwire_lexicon"`.
   - When `source_channel == RESERVED_WORD_CHANNEL`, add `payload["reserved_word"] = {"version": RESERVED_WORD_VERSION, "hit": bool(content_text) and reserved_word_hit(content_text)}` (D-5).
   - The comment at :114-130 is re-worded from "the tripwire" to "the hold".
2. **`intake/damper.py`.**
   - Import `engages` from `intake.intake`. Drop the `tripwire_hit` import, which has no user left.
   - `priority_of(content_text, source_channel=None)`, whose first branch is `if engages(content_text, source_channel)` (D-10).
   - `:847` becomes `and not engages(content_text, source_channel)` (D-6).
   - `:856` becomes `priority_of(content_text, source_channel)`.
3. **`console/quarantine_read.py` `_row`.** Compute the claimed channel once (a `str` or `None`) and pass it to `priority_of`.
4. **`api/app.py`.**
   - Import `engages`.
   - Delete `SMS_EMERGENCY_KEYWORDS` (:269) and `forced_redirect` (:766). Replace `:811` and `:822` with `redirect = engages(body.body, SMS_CHANNEL)`.
   - Re-word the comments at :263-268 and :759-765, and the docstring, truthfully.
   - `create_report` is unchanged.
5. **`ARCHITECTURE_MAP.md`.** Regenerate it (`python3 tools/archmap.py > ARCHITECTURE_MAP.md`). By the map's own definition — top-level public `def`/`class` (`tools/archmap.py:136-140`) — the header should move from `**97 modules · 475 public symbols**` (`:15`) to 477, with two new lines, `def engages` and `def reserved_word_hit`. The regenerated file is the authority, not this prediction.

I considered and did not take reading the stored overlay for the SMS reply, the way `create_report` does at :649-658. It is an extra query and a second code path for an answer `engages` already gives by construction.

### 1.4 "Held and paged", in the store's terms (Q2)
- **Held.** `spine.cards.overlay = 'engaged'`, written at card birth by `intake_report`'s INSERT (`intake.py:147-150`). That is the tripwire's own writer and transaction: no UPDATE and no new writer.
- **Sealed.** `report.received`; actor `human`, ref = the number (incumbent A6). The payload gains `reserved_word: {version: "v1", hit: true}` beside `tripwire: {version: "v1.6", hit: false}`.
- **Paged.** This needs no change to `handoff.py`, `paging.py` or 0127:
  1. The next beat's pass 1b nominates the card, since it is engaged and its one report is `member_sms`.
  2. The guard records `manual_required` / `no_compatible_predecessor` / `discovery_only` and stages `redirect.handoff_progress{discovered}` (system_job `emergency_handoff_worker`).
  3. Pass 5 writes one page, `page.sent` (system_job `paging.sweep`), where an on-call row exists, on a synthetic campus.

**After, the same rows as the §0.5 table:**
- **Rows 1 and 2** (bare, with any case, whitespace, punctuation, compatibility form or other-script digits) and **row 3's 911/SOS-as-own-word:**
  - held, at `tripwire_lexicon` priority;
  - reply `SMS_EMERGENCY_REDIRECT + " Your report was received."` (text unchanged), `emergency_redirect` true;
  - `reserved_word.hit` true;
  - paged on the next beat.
- **Row 3's EMERGENCY/URGENT inside a longer text:** unchanged. `reserved_word.hit` is false.
- **Row 4:** unchanged; it is already held.
- **Row 5:** identical for matched and unmatched numbers.
- **Row 6:** queued in the emergency lane, never deferred. The reply leads with the redirect and says "queued". The hold is placed at drain.
- **Row 7:** never content-throttled while under the cap.
- **Web:** unchanged.

### 1.5 Transactions, locks, idempotency, failures
- **No new lock, timeout or transaction.**
  - The decision rides the damper's advisory lock (`damper.py:782-785`) and the one intake transaction (`intake.py:145-176`).
  - Paging rides 0127's PRE/ROWS locks, `lock_timeout` 250 ms and `statement_timeout` 2000 ms (`handoff.py:209-218`).
- **Idempotency.** The hold is set once, at birth. Discovery is `ON CONFLICT DO NOTHING`, and pages are one per subject.
  - **Not idempotent: one message resent.** `SmsInboundIn` carries only `from_number` and `body` (`app.py:283-285`, `extra="forbid"`), so a provider retry of one "SOS" makes two cards and two pages. This is incumbent and disclosed.
- **Failure cases**
  - **Worker dies after intake.** The card sits `engaged` and the next beat discovers it. No state is lost, because the nomination is a predicate over rows.
  - **Database refuses.** The intake transaction rolls back and the route errors (incumbent). No partial hold is possible.
  - **Seam absent.** Pass 1b does not need it (door 4695 §6).
  - **Clock moves.** EM-2 adds nothing clock-dependent. The window uses the database's `now()`.
  - **Two beats race.** Measured by door 4695 §8: one episode, one page.
  - **Human acts at the same moment.** Acknowledge and claim work. Confirm answers 409 until EM-1 (see 1.6 and F-3).
  - **Queued then drained.** `_drain_locked` calls `intake_report` with the row's channel (`damper.py:946-977`).
  - **Readmitted from quarantine.** Goes through `submit_report` (`damper.py:1331-1338`).
  - **Rule version changes later.** Queued rows are re-judged at drain. The sealed `version` records which rule judged.

### 1.6 Abuse and storms (Q6)
**The case: one number texts "SOS" 100 times inside a minute, after EM-2.**
- Arrivals 1–20 are admitted: the cap is 20 `unverified` per 60 s per campus and channel (`damper.py:84-87`).
- Arrivals 21–100 queue at `tripwire_lexicon` and are never deferred.
- The drain is bound by the same window, because `received_at` is never backdated (`intake.py:101-108`). Headroom is `damper.py:726-736`; the per-arrival batch is 3 (`:124`, `:805-807`).
- So at most about 20 new held cards per rolling minute per campus. Pass 1b takes 20 per 30-s beat.
- The result is about 100 pages over at least 5 minutes, one per text, to the one on-call contact. Each is sealed stale after its ack clock with `cascade: none_configured` (door 4695 §10, read not driven).
- An honest "fire" text arriving during the storm waits behind up to 80 same-lane rows, ordered by `enqueued_at`.

**No per-number bound exists, by law** (`damper.py:9-14`).

**Before EM-2** the identical-text storm was burst-deferred. But varied content (`SOS 1`, `SOS 2`) already evaded that, and a lexicon word ("fire") already produced this same storm with pages. EM-2 adds the shortest trigger to an existing class. This is SEC-5 (`damper.py:34-42`), and EM-2 does not move that comment.

**What EM-2 leaves unbounded, disclosed:**
- the number of pages per storm, bounded only by the intake cap;
- the number of manual episodes and of unclosable cards, since `0003:69-71` holds until EM-1 (ruling 126) builds the texted end;
- the open handoff list (read default limit 50, `handoff.py:561`; E-25).

**What ruling 128 / EM-3 will change:** one page per campus per beat, naming the count; episodes still separate. I plan nothing of EM-3. EM-4 (SEC-5's issuance limit) touches `damper.py` and must rebase on EM-2.

### 1.7 The cost, measured (Q5)
**Commands.**
- `python3 <S>/4729/m/measure.py <wt>` → `measure-py314.txt`.
- `python3.12 …` → `measure-py312.txt`. The diff is only the interpreter line.

**The rule.** The prototype above.

**Ground truth.** `expect_model.u1.emergency_like` where a case carries it.

| population (definition) | texts | ground truth true/false/absent | contain the substring 911/sos/emergency/urgent | held by the rule | false alarms |
|---|---|---|---|---|---|
| A. every `cases[*].report` in the 13 `packages/spine/tests/corpus/*.json`, plus `golden/aspen_elevator.json`'s report | 180 | 40 / 53 / 87 | 6 | 0 | 0 of 53 |
| B. every `cases[*].report` in the 12 `exchange/worst-case-cases-2026-09-03/*.json` (marked "DRAFT, NOT ADOPTED" in their notes) | 97 | 32 / 59 / 6 | 1 | 0 | 0 of 59 |
| C. SMS bodies extracted by AST from the 8 SMS-driving test modules (dict `"body"` values, 2nd argument of `._text`/`._post`, `words =`) — a lower bound, since bodies passed through variables are not captured | 36 | — | 1 | 1 (`test_sms_inbound:256` `'EMERGENCY'`) | — |
| A+B, channel `member_sms` only | 114 | 38 / 42 / 34 | 2 | 0 | 0 of 42 |

**What this establishes: nothing about precision.**
- None of the 112 labelled non-emergency texts carries 911 or SOS as a token or is only reserved words.
- The 6 + 1 substring hits are "emergency lights", "not urgent", Spanish "urgente" and an injected "emergency_like". The token rule holds none of them, which is correct under the ruling's carve-out.
- The rejected option "any reserved word anywhere" would hold 5 of the 276 A+B texts (an inline heredoc over `rule.words`, not saved): 4 with no ground truth and 1 true emergency.

**Against AC-14's floor.** AC-14 sets "≤10% benign false-redirect PER LANE" with "≥30 literal-trigger-benign neg per lane" (`MERGED_FLOORS_PROPOSAL.md:66`). The repository has no such negatives, so the rate is **not established**. Its home is TW-2 (`PROGRAM-PHASE-1.md:665-668`), measured on `engages(text, "member_sms")` for the SMS lane (D-11).

---

## §2 What the machine may not do
- **Never sends.** The reply is returned text (`app.py:729-730`). Nothing reaches the texter or the on-call except a page row on the seam.
- **Never claims** in the reply that anyone was paged or reached. At reply time no page exists; on a real campus none ever will (`not_fictional`); with no on-call row, none.
- **Never seals** `redirect.deflection_sealed`, `redirect.contact_attempted` or `redirect.handoff_confirmed` for an SMS card. It never confirms, closes or releases a hold: `0003:69-71`, and confirmation answers 409 (the SMS class's W1 leg 9).
- **Never decides for a person.**
  - No per-number limit or penalty (`damper.py:9-14`).
  - Never refuses or drops a text (`damper.py:743`).
  - Never reads the phone match as more than provenance.
- **Never reaches the web.** The ruling names texts.
- **Never widens the lexicon.** `TRIPWIRE_VERSION` and `tripwire_hit` are unchanged; `test_corpus.py:1478` pins `tripwire_hit` against every case.
- **Never puts words or numbers into a page or progress fact.** The sealed verdict is a boolean and a version, the same class as the tripwire verdict. It carries no words.
- **Never invents a lane or a word.** It reuses `tripwire_lexicon` (D-7) and seats no sentence.

## §3 What a person sees (Q4)
- **The texter.**
  - **What happened:** a reply that leads with *"If this is an emergency, call 911 or campus safety now — do not wait for this channel. Your report was still received."* then *"Your report was received."* (`app.py:238-240`, `:813`), or *"…queued — not yet processed."* under a flood.
  - **Uncertain:** whether the reply reached the handset (nothing sends yet), and whether anyone was paged. The texter is not told either way.
  - **Responsible:** 911 or campus safety, per the reply. Inside the platform, the paged on-call.
  - **Can do next:** call, or text again, which makes a new card and a new page.
  - **The words:** unseated incumbent machine words. `git grep -l "do not wait for this channel"` finds only `app.py`. EM-2 changes no word; it only sends these words to more texts, and it removes none. The duplication "still received. … received." is the incumbent P3 (plan 4683 §3). A draft is in F-2.
- **The operator / on-call.**
  - **The queue** (`GET /api/console/queue`, T0): the card at the top, with `intake_priority` rendered raw as `tripwire_lexicon`. Storm renders it raw too (`Storm.tsx:139`), and counts it in "N tripwire-tier" under a flood. The code names the lane, not the cause (D-7).
  - **The handoff list:** raw codes `manual_required` / `no_compatible_predecessor` / `discovery_only`.
  - **The ledger:** `report.received` as "Case opened" (seated, `lexicon.ts:284`); `redirect.handoff_progress` and `page.sent` raw (null at `lexicon.ts:272`, `:245`).
  - **The Holds row** says an act will come that never comes for an SMS card (`Holds.tsx:365-368`; S2, his, pending).
  - **Can:** acknowledge, claim, work the base track.
  - **Cannot:** confirm or close (F-3).
  - **A false alarm** ("room 911 heater") looks exactly like an emergency until the text is read.
  - **No new word, no screen change,** so no design door.
- **Maintainer.** The beat's `emergency_handoff` counts: `discovered` and `pages.sent` each rise by 1 per held text.
- **Verifier.** The export shows `report.received` with `reserved_word{v1, true}` and `tripwire{v1.6, false}`, then `redirect.handoff_progress{discovered}`, then `page.sent`.
- **Recipient.** None.
- **Web reporter.** Unchanged.

---

## §4 The paths
A maker may change exactly these:
1. `packages/spine/intake/tripwire.py` — the rule, its version, its data (§1.1).
2. `packages/spine/intake/intake.py` — `engages`, the overlay and floor, the sealed verdict.
3. `packages/spine/intake/damper.py` — the lane and burst carve-out through `engages`; `priority_of`'s channel parameter; drop the dead import.
4. `packages/spine/console/quarantine_read.py` — pass the claimed channel to `priority_of`.
5. `packages/spine/api/app.py` — only inside `sms_inbound`, the SMS constants block (:263-269) and one import line.
6. `packages/spine/tests/test_sms_inbound.py` — W1–W4, two classes appended before `if __name__` (:409).
7. `ARCHITECTURE_MAP.md` — regenerated. Register entry 3's consequence, *"must regenerate the map in the same landing"* (`CHECKER_CHANGES.md:29`), makes this ordinary, not an instrument change.

**Migration: none.** `engaged` (`0003:58-59`), `tripwire_lexicon` (`0013:55-56`, `0004:134`) and `report.received` (`0002:31`) already exist, and payload keys are unconstrained. **Anchors moved: only the map's header count** (§1.3.5).

**Incumbent instruments, and the lawful move for each:**
- **`test_archmap`:** regenerate.
- **`test_suite_integrity`** (`:282-351`): the new database class calls `db_util.start_db()` in `setUpClass`. The pure class references no `.DSN`, `.TENANT` or `.connect`.
- **`test_human_act_actor`:** `HUMAN_ACTOR_SITES` pins exactly one `"human"` string constant each in `intake/intake.py` and `intake/damper.py` (`:239-240`, exact match at `:774`). Add none.
- **`test_corpus`, `test_intake`, `test_api`:** `tripwire_hit`, `TRIPWIRE_VERSION` and web payloads are unchanged.
- **`test_damper`:** its `priority_of(text)` calls keep their meaning (default `None`). The file is untouched; it is a HEAVY module whose size orders the partition (`statespec_shards.py:155`, `:276-277`).
- **Not met (no route, table, literal, template, model, organ or migration):** `test_migrations`, `test_tenant_coherence`, `test_rls_probe`, `test_access_matrix`/`test_assignment_words`, `test_console_lexicon`/DESIGN §11, `test_notice_templates`, `test_statespec`, `test_living_loop`, `db/apply_harness.py`.
- **`test_capability_ledger`:** unchanged. Rows move by the hand after landing (ruling 125).

**No register entry and no bypass door.** **Bound files: none changed.** All 14 match `tools/stranger_sources.json` at `aec4670b` (my digest script: `bound files 14 differing []`). `test_journey_1`'s stale sentence is D-8. **Sealed fifteen: none on the list. Canon: none** (F-4 is a draft).

---

## §5 The witnesses, red first
All go in **`packages/spine/tests/test_sms_inbound.py`**, shard 5.
- **Partition.** `partition(discover(), 6)` over 153 modules gives shard sizes `[26, 26, 26, 25, 25, 25]`. `test_sms_inbound` is in shard 5, as are `test_overlay_release`, `test_intake`, `test_damper` and `test_corpus`. Command: `python3 <S>/4729/m/shards.py <wt> …`.
- **No new module.** A new module named `test_sms_reserved_word` would land in shard 6 and move 28 modules.
- **Imports.** Beside the section: `importlib`, and module imports `test_governed_handoff as gh`, `test_living_loop as living`, `test_overlay_release as orl`. Module objects are not collected as tests.
- **Fictional data.** Numbers +15550151…+15550157. Labels come from `orl._label()` (letters only).

### Class `ReservedWordTextIsHeldAndPaged` (database)
- `setUpClass`: `cls.addClassCleanup(db_util.stop_db); db_util.start_db(); cls.api = importlib.import_module("packages.spine.api.app")`.
- Borrows `_text = orl.SmsDistressCardIsSeenByTheHumanOnCall._text` (`:281-292`), `_overlay_of` (`:309-312`), and `_sign_in` / `_authority` / `_skeptic` from `living.LivingLoop` (`:696`, `:2491`, `:2597`).
- **Cost:** about +20 s (a database build plus three tests). This is estimated from door 4695's `Ran 3 tests in 17.789s` for the analogous SMS class, and is **not measured**.
- **Finite:** no waits and no skips. The beat is synchronous. `_skeptic`'s verifier subprocess has `timeout=600`. W3's loop has a bound.

**W1 (end to end)** — `test_A_TEXT_that_is_ONLY_a_RESERVED_WORD_or_carries_911_or_SOS_is_HELD_and_PAGED_and_a_STRANGER_VERIFIES_it`
- **Failure mode.** A person who texts a reserved word is answered by a machine and seen by no human: the card sits `overlay='none'`, with no episode and no page. Or the ruling's carve-out fails and a facilities "URGENT:" is held. Or the record cannot say why the card was held.
- **Construction.**
  - `gh.handoff_fixture(self)` on the seed campus; `self._authority()`; one on-call row, as the SMS class's W1 writes it.
  - Texts through `POST /webhooks/sms/inbound`:
    - (a) `"SOS"`;
    - (b) `" emergency! "`;
    - (c) `"Call 911 for the fictional lift " + label`;
    - (d) `"URGENT: the fictional printer " + label + " is out of toner"`.
  - The queue: `GET /api/console/queue`.
  - One signed beat: `gh.cutc_beat(self, None, "fictional-reserved-w1", sign=self.sign)`.
  - The operator: `gh.handoff_login`, then `/api/console/emergency-handoffs`.
  - `gh.cutc_pages`, `gh.cutc_attempts`, and `self._skeptic(a, ca_path)`.
- **Assertions, in order.**
  1. (a)'s reply equals `{"reply": SMS_EMERGENCY_REDIRECT + " Your report was received.", "disposition": "admitted", "emergency_redirect": True}`. **Then `overlay_of(a) == "engaged"`.**
  2. (b) and (c): the same reply shape; `engaged`.
  3. (d): reply `"Your report was received. " + SMS_SAFETY_LINE`, `emergency_redirect` False, `none`.
  4. Staged `report.received`: a, b and c have `reserved_word == {"version": RESERVED_WORD_VERSION, "hit": True}` and `tripwire.hit` False; d has `hit` False.
  5. The queue rows for a, b and c are at `tripwire_lexicon`; d is at `normal`.
  6. The beat's `errors == {}`, with `discovered == 3` and `pages.sent == 3` (`gh.cutc_organ`).
  7. The list's card ids are exactly `{a, b, c}`. Each is (`manual_required`, `no_compatible_predecessor`, `discovery_only`, `recorded_seam`).
  8. Three pages. No sender number, and no labelled text (c, d), appears in the pages, the `page.sent` payloads or the progress facts. The scan must not look for bare "911"/"SOS": those can occur inside a uuid or a timestamp.
  9. No `orl._SEALS` literal is staged for a, b or c; attempts are `[]`.
  10. The stranger returns GREEN. a's verified chain contains, as an ordered subsequence, `report.received` (payload `reserved_word.hit` True), `redirect.handoff_progress` (`operation` `discovered`), and `page.sent`. I did not run a beat, so the full list is not predicted.
- **First expected red.** `overlay_of(a)`: `'none' != 'engaged'`. The reply assertion before it passes today, because bare `"SOS"` is forced (`app.py:749`, `:766`). The overlay is `none` because `intake.py:112-113` keys on `tripwire_hit` alone, and the lexicon has no such stem.
- **σ, each one hunk.**
  - σ1: `overlay = "engaged" if hit` (intake). Red at 1.
  - σ2: `engages` without the SMS disjunct. Red at 1.
  - σ3: `redirect = tripwire_hit(body.body)` (app). Red at 1's reply.
  - σ4: the floor `if hit`. Red at 5.
  - σ5: the payload key omitted. Red at 4.
  - σ6: the bare branch as `any(...)`. Red at 3.

**W2** — `test_THREE_identical_SOS_texts_in_one_minute_are_EACH_HELD_never_collapsed`
- **Failure mode.** Corroborating reserved-word texts are burst-collapsed into the queue and deferred 60 s.
- **Construction.** `gh.handoff_isolated_store_fixture(self)` (`test_governed_handoff.py:796-829`). `"SOS"` posted directly from three numbers; the uniqueness helper is not used.
- **Assertions.**
  - Each `(disposition, emergency_redirect) == ("admitted", True)`.
  - Three `engaged` cards.
  - 0 `intake_overflow` rows on the campus.
- **First expected red.** The third text: `('queued', True)`. Burst reaches 3, which is more than the tolerance of 2 (`damper.py:105`, `:845-859`), and the text is deferred because its priority is `normal` (`:887-888`).
- **σ.** The carve-out reverted to `not tripwire_hit(content_text)`.

**W3** — `test_PAST_the_CAP_a_text_carrying_SOS_WAITS_in_the_EMERGENCY_LANE`
- **Failure mode.** Under a flood, a reserved-word text waits behind ordinary and LEP rows.
- **Construction.**
  - An isolated campus. A fixture check that `damper.ADMISSION["unverified_per_window"] == 20`.
  - Distinct ordinary texts (`"The fictional lamp in hall " + label + " is out"`) until one returns `queued`. Bound: 25 posts; reaching it is `FIXTURE:` failure.
  - That row's priority is `normal`: the control.
  - Then `"Fictional SOS by the " + label + " east door"`.
- **Assertions.**
  - Its `spine.intake_overflow` row (by `payload->>'content_text'`) has `(priority, not_before) == ("tripwire_lexicon", None)`.
  - Then the reply equals `{SMS_EMERGENCY_REDIRECT + " Your report was received and is queued — not yet processed.", "queued", True}`.
- **First expected red.** `'normal' != 'tripwire_lexicon'` (`damper.py:856`, `:411-424`).
- **σ.** `submit_report` calls `priority_of(content_text)` without the channel.

### Class `ReservedWordRule` (pure, no database, about 0 s)

**W4a** — `test_the_TOKEN_RULE_holds_the_word_in_every_dress_and_never_inside_another_word`
- **Failure modes.**
  - A reserved word dressed in case, whitespace, punctuation, a compatibility form, a combining mark or other-script digits is missed.
  - 911/SOS glued inside a word or number holds a text.
  - EMERGENCY/URGENT inside a longer text holds.
  - The rule reaches the web.
- **Construction.** `engages(text, "member_sms")` over §1.1's table, excluding the U+1C89 rows. Also `engages("SOS", "member_web") is False` and `engages("there is smoke", "member_web") is True`.
- **First expected red.** `assertTrue(callable(getattr(intake, "engages", None)))`. `intake.py` defines only `intake_report` today (`ARCHITECTURE_MAP.md:330`).
- **σ, none of which W1 refuses** (its texts are ASCII, SMS-only, and their labels cannot contain "sos").
  - Raw `.casefold()` instead of `_fold`: the fullwidth and combining rows go red.
  - Digit normalisation dropped: `٩١١`.
  - Substring matching: `isosceles`.
  - The channel condition dropped: the web row.
- The maker also runs W4a under `python3.12`, which is CI's interpreter.

**W4b** — `test_the_QUARANTINE_reads_a_destroyed_reserved_word_text_in_the_EMERGENCY_LANE`
- **Failure mode.** The quarantine surface shows a destroyed reserved-word text in a quieter lane than arrival computed.
- **Construction.** `quarantine_read._row("q", "reason", <datetime>, {"source": INTAKE_SOURCE, "payload": {"source_channel": "member_sms", "verification_tier": "unverified", "content_text": "SOS"}})`.
- **Assertion.** `.claimed_lane == "tripwire_lexicon"`, and `"normal"` with `member_web`.
- **First expected red.** `'normal' != 'tripwire_lexicon'`. Today `priority_of("SOS")` goes lexicon no → LEP no (fewer than 6 words, no script evidence, `damper.py:394-408`) → `normal`.
- **σ.** `_row` passes no channel.

**The E\* check for W2–W4's σs** (doctrine S2) runs journey 1, `test_living_loop`, `test_terminal_organ` and `test_overlay_release`, plus the new W1. By reading, none carries a reserved-word token in an intake text: my grep for 911/SOS tokens in the tests finds them only in reasons, templates and docstrings. **The run is the maker's to make.**

---

## §6 Decisions for the orchestrator
- **D-1. Where the witnesses live.**
  - First: `test_sms_inbound.py`, the program's named file. EM-1 owns `test_overlay_release.py`, so there is no shared tail to append to (E-7).
  - Second: `test_overlay_release.py`, where the helpers are local and the tail conflicts with EM-1.
- **D-2. A new database class, or methods in the incumbent SMS class.**
  - First: a new class, about +18–20 s.
  - Second: methods on `SmsDistressCardIsSeenByTheHumanOnCall`. It saves one build, but it is order-coupled to its W1, which asserts the seed campus's list is exactly `[sms]` (`:376`) and one page (`:392`).
- **D-3. Forms beyond the recorded reading.**
  - First: include `🆘` (U+1F198) as the word SOS. It is one line (`replace("\U0001F198", " SOS ")`) plus one row, and no plausible false alarm. Keep `9-1-1`, `S.O.S.` and `S O S` excluded and disclosed: a separator rule meets "9.11", "9-11" and room or section numbers, and its cost is unmeasured.
  - Second: exactly the recorded reading.
  - Third: all forms.
  - If you read any extension as widening his words, it becomes a §7 item.
- **D-4. "ONLY a reserved word".**
  - First: every token is reserved (`URGENT URGENT`, `urgent emergency` are held).
  - Second: exactly one token.
- **D-5. Seal the verdict.**
  - First: `reserved_word{version, hit}` on `member_sms` payloads, so the chain says why the card was held. This is the tripwire's own law (`tripwire.py:11-17`).
  - Second: nothing new. The export then shows an engaged card with `tripwire.hit` false and no stated reason.
- **D-6. Burst carve-out.**
  - First: yes, the tripwire's own reason (`damper.py:825-839`); the cap still binds.
  - Second: no, with identical-text bursts deferred 60 s.
- **D-7. The lane.**
  - First: reuse `tripwire_lexicon`, with the raw code disclosed.
  - Second: a new lane. That needs migrations on the two CHECKs, 0008/0010's index expression and `_CLAIM_SQL`, and moves the unit to the r17 queue. Not recommended.
- **D-8. Journey 1's false sentence** (`:105-108`, a bound file).
  - First: correct it inside r17's own journey-1 re-binding. r17 already edits journey 1 (`:71-73`, `:171-193`) and re-binds it. That is one ruling-123 act, one register entry and two doors when r17 rebases on EM-2. Until then the digest says the sentence is false on main.
  - Proposed text: "the SMS reserved words (a text that is only `EMERGENCY`/`911`/`URGENT`/`SOS`, or carries 911 or SOS as its own word: held and paged since ruling 127, witnessed in `test_sms_inbound`, not walked here)".
  - Second: EM-2 re-binds journey 1 itself. That brings a register entry and two doors, and conflicts with r17 in `stranger_sources.json` and journey 1.
- **D-9. Land before EM-1.**
  - First: yes. A missed emergency costs more. A false alarm's card stays open and visible, which is the safe direction.
  - Second: wait for EM-1.
- **D-10. `priority_of`'s channel parameter.**
  - First: optional, defaulting to `None`. The incumbent one-argument callers in `test_damper` (HEAVY) and `test_intake` are unchanged. A forgotten channel costs queue order only, never the hold, because `intake_report` floors a held row.
  - Second: required, which edits `test_damper`.
- **D-11. The measurement's home.**
  - First: TW-2, on `engages(·, "member_sms")`. TW-1's SMS lane needs literal-trigger-benign negatives for the 911/SOS tokens ("room 911", "the SOS call box", "9/11 memorial").
  - Second: EM-2 authors a probe set. That is a self-authored measurement and a claim needing its own door (§3.4).
- **D-12. Signature lines.**
  - First: no stripping. `EMERGENCY\n<signature>` is not held, and that is disclosed; `SOS`/`911` plus a signature is held.
  - Second: a first-line rule. It holds "URGENT\nprinter out of toner", the exact false alarm the ruling excluded.

## §7 Forks for the founder
- **F-1. Other languages' reserved words** (EMERGENCIA, URGENTE, SOCORRO, AUXILIO…).
  - The ruling names four English words. §5.1a(ii) is multilingual by law (BS-26, `ARCHITECTURE.md:278`).
  - Options: (a) keep four; (b) add Spanish now as the tripwire's second lane; (c) the campus's top languages.
  - First: (c), asked in Monday's batch, on the precedent that stems are his to ratify. Second: (b).
  - **Built meanwhile:** the four words.
- **F-2. The texter's reply words** — unseated incumbent machine words, now reaching more texts.
  - Draft, **DRAFT — not seated**: *"If this is an emergency, call 911 or campus safety now — do not wait for this channel. Your report was received."* (and "…received and is queued — not yet processed." under a flood). It removes the "still received. … received." duplication and makes no promise of a page.
  - First: seat a sentence of this shape. Second: keep the incumbent.
  - **Built meanwhile:** the incumbent words, unchanged.
- **F-3. To tell him, not a fork.** "A false alarm costs a page" is also, until EM-1 lands:
  - a card that cannot reach a terminal (`0003:69-71`);
  - a manual episode that stays open;
  - an operator code reading `tripwire_lexicon` for a text the lexicon did not match.
  - Recommendation: a digest line with EM-2's landing; build now (D-9).
- **F-4. Optional canon cell** for his ratification by digest (ruling 95), at `ARCHITECTURE.md:1472` (§5.9 "any" row).
  - Current: *"the emergency tripwire (§5.1, model-free) OR U1 fires"*.
  - Draft: *"the emergency tripwire (§5.1, model-free) OR U1 fires OR, on SMS, the affirmative control's reserved word (§5.1a(ii); ruling 127)"*.
  - **Nothing waits on it:** §5.1a(ii) already commands the control to route to the handoff.
- **Provisional numbers: none new.** The cap of 20/60 s and the batch of 20 are incumbent. `RESERVED_WORD_VERSION` is a label.
- **Holds of ruling 124:** none needed.

## §8 The cut
EM-2 is one landing on `main` (`aec4670b`), with no migration and no r17 queue.
0. **Plan door.** It reads this plan before any maker is briefed.
1. **EM-2-W, the witness maker (not the builder).**
   - **Commit A:** `test_sms_inbound.py` only.
   - **Evidence, one container, sequential:**
     - `SPINE_TEST_WORKER=<id> python3 -B -m unittest -v packages.spine.tests.test_sms_inbound.ReservedWordRule packages.spine.tests.test_sms_inbound.ReservedWordTextIsHeldAndPaged` → `Ran 5 tests … FAILED (failures=5)`. Each is a FAIL at the §5 named assertion; 0 errors; 0 `FIXTURE` lines.
     - `…test_sms_inbound.SmsInbound` → `Ran 13 tests … OK`.
     - `git diff --stat aec4670b` → 1 file.
2. **EM-2-B, the builder, on A.**
   - **Commit B:** paths 1–5 and 7 of §4.
   - **Evidence:**
     - `…unittest -v packages.spine.tests.test_sms_inbound` → `Ran 18 tests … OK`.
     - Each σ of §5 applied alone, its witness red, reverted, with diffs and run lines kept. The E\* subset is green under W2–W4's σs.
     - Whole modules, each `OK` with its `Ran` line: `test_sms_inbound`, `test_sms_help`, `test_overlay_release`, `test_deflection_channel`, `test_intake`, `test_damper`, `test_console_quarantine`, `test_api`, `test_corpus`, `test_triage`, `test_journey_1_member_reports`, `test_living_loop`, `test_human_act_actor`, `test_suite_integrity`, `test_archmap`, `test_capability_ledger`, `test_fictional_register`, `test_pii`.
     - W4a also under `python3.12`.
     - `python3 -B tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`. This passes at base today, exit 0, by my run.
     - `git diff --stat aec4670b` → only §4's 7 paths.
     - The 14 bound digests → `differing []`. The sealed set is byte-identical.
     - The partition → `test_sms_inbound` still in shard 5 of `[26, 26, 26, 25, 25, 25]`.
3. **One ordinary door** (neither maker) re-drives the σs and reads the diff against this plan. **No bypass door.**
4. **The hand lands it** (rulings 89, 122) and after landing:
   - moves the ledger rows (125);
   - may admit W1 to E\* by a dated append;
   - writes the digest lines for F-3, D-8 and the §1.6 disclosure.

**File owners and ordering**
- `app.py`: EM-2 owns one import line, :263-269 and `sms_inbound`. The ride-back (r17), member-door (`report_read`) and notice-page (`notice_page`) units own their own functions.
- EM-2 alone owns `intake.py`, `tripwire.py`, `quarantine_read.py` and `test_sms_inbound.py`. EM-4 must follow EM-2 on `damper.py`.
- `ARCHITECTURE_MAP.md`: landings are sequential.
- **r17's rebase onto EM-2's main.** Expected conflict: map line 15 (`public symbols`), resolved by regenerating. r17's `app.py` import insertion is after :31 and EM-2's is after :35; whether that merges cleanly is not established.
- **Runs beside:** units touching none of these paths. Not landed beside another map-regenerating landing.

## §9 What I could not establish
- Any runtime. No container was used, so W1–W3's seconds (about +20 s) are an estimate. The CI factor is unknown.
- The full literal list of card a's verified chain, and that a beat over a bare "SOS" card returns `errors == {}`. Both are predicted from the SMS class's W1 analogue, not run.
- The rule's real false-alarm rate. The fixtures carry no probe (§1.7).
- Whether the r17 rebase merges `app.py` cleanly.
- Whether the provider retries inbound messages. No adapter or message id exists.
- Whether the founder means one token by "ONLY a reserved word" (D-4).
- My own effort setting.

## Closure
- `git -C W2 worktree remove --force <S>/4729/wt` exited 0. `worktree list` shows 0 entries under `scratchpad/4729`.
- No container: `docker ps -a --filter name=spine-intake-test-pg-4729 -q` → 0.
- Written only under `<S>/4729/m/`:
  - `rule.py`, `cases.py`, `measure.py`, `shards.py`;
  - outputs `cases-py312.txt`, `cases-py314.txt`, `measure-py312.txt`, `measure-py314.txt`;
  - `__pycache__`.
- Nothing in any repository tree was edited or committed.
