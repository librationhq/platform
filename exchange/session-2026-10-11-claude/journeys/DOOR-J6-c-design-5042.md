*Saved verbatim by the orchestrating hand from worker 5042's SubagentHandback message (DOOR-J6-c, the ruling-147 design door over J6; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 19:51 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5042: the ruling-147 design door over J6 (`claude/j6-held-card-4956`, unit `df4ffa791..685fe4f51`)

Worker 5042. Report-only. I built none of this. I ran no module, wrote nothing in W or in any repository, and made no fetch, push or gate. Everything below comes from reading the bytes.

## Opening, measured

- **Clock** (`date`): started Sun Oct 11 19:34:34 IST 2026, closed 19:47:29 IST.
- **W's state:**
  - HEAD `685fe4f511c837b094027984d91cdd570e670a27` at the start and at the close.
  - `git status --porcelain` printed nothing at the start; `| wc -l` gave `0` at the close.
  - The branch is `claude/j6-held-card-4956`.
- **The unit:** `git log --oneline df4ffa791..685fe4f51` lists 15 commits. `git diff --stat` shows 11 files, 1520 insertions and 34 deletions.
- **What I read:**
  - THE_HANDOFF §2, §3 (by heading), §8 and §8.8.
  - 1_Vision §II and §IV.
  - Rulings 72, 126, 147, 189, 213, 215, 236 and 246, plus the 09-30 preface (line 5) that names rulings 69, 70 and SR-5 as the basis for console words.
  - Both maker reports and both door reports (4992 and 4993), read as claims.
  - The diffs of `holds.py`, `release.py`, `handoff.py`, `escalation.py`, `console_api.py`, `Holds.tsx`, `CHECKER_CHANGES.md` and `PROVISIONAL_SETTINGS.md`.
  - The code around them: `paging.py`, `app.py`'s render, report and report-read routes, `Holds.tsx`'s `TaskRow`, `Ledger.tsx`'s header, `lexicon.ts`'s header, 0003's `escalation_tasks`, and W-J6-3's body.
- **Walls:** every search excluded the walled paths. No walled line was printed.
- **Where the brief differs from the bytes** (corrected before I relied on any of it):
  1. The files are `packages/spine/escalation.py` and `packages/spine/triage/release.py`. There is no `triage/escalation.py` and no `notify/release.py`.
  2. The two DRAFT sentences the brief places in `holds.py` live in `web/src/console/Holds.tsx`. `holds.py` serves only booleans and an integer.
  3. Ruling 213 (`RULINGS_2026-09-30.md:500`) gates console reads behind a session. Published names are ruling 215 alone (`:506`).
  4. Ruling 189 (`:428`) is "2 min per contact, 3 attempts before next rung". "Per episode" is the maker's recorded reading in entry 32's addendum, not the ruling's words.
  5. Ruling 147 (`:174-178`) requires the visible mark "DRAFT, not locked" and a design door. "Promise no run" is not in its bytes. The basis for console wording is 70, 69 and SR-5 (`RULINGS_2026-09-30.md:5`).

## The sentence table (every sentence J6 adds or changes that a human can read)

| # | Exact text · where | Reader | DRAFT? | Handle or id? | Fact established at that moment? | Register |
|---|---|---|---|---|---|---|
| S1 | "The page has not confirmed the guidance; after ${minutes} minutes a named human may record their own attempt here." · `Holds.tsx:454-455` (engaged, not texted, `unrendered_web`) | console operator | yes: code mark `:445-452`; visible mark `:462` (`!releasable`) | none | **Yes.** "Has not confirmed" means no `member_web` contact or seal is staged (`release.py:168-176`, read at `holds.py:343,366`). `minutes` is the served `UNRENDERED_MINUTES` (`holds.py:291`), not a literal. "After N minutes" is true counted from card creation, but the sentence does not say from when (A3). | fits an operator |
| S2 | "No attempt can be recorded here for this channel." · `Holds.tsx:459` (engaged, not texted, not `unrendered_web`) | operator | yes: code mark `:456-458`; visible mark | none | **True** for a card from another channel (the act refuses it; W-J6-9). **"Channel" is the wrong word** for a report-less card. **The reason is false** for a pre-M5a web card (seal staged, still `engaged`): web is the channel J6 opens, and the real cause is that its page confirmed (A2). | fits |
| S3 | "The page confirmed the guidance after the attempt was recorded." · `Holds.tsx:439` (`contact_attempted`, `rendered_after_attempt`) | operator | yes: code mark `:437-438`; visible mark (`renderedLate`) | none | **Yes.** `holds.py:344-354`: a `human_recorded` attempt, then a later `deflection_sealed{surface: member_web}` (by `staging_seq`, on the card's row lock). It does not claim a person viewed the guidance, which `app.py:422-423` disclaims. | fits ("confirmed the guidance" is an idiom for the design round, A3) |
| S4 | W-2, hoisted as `ATTEMPT_RECORDED`: "A named human recorded an attempt to reach this person. A named human confirms the person reached the emergency channel — or records another attempt." · `Holds.tsx:396-398`, now also at `:441` for an attempt-open web card | operator | yes: `:394-395`; visible mark (`attemptable`) | none | **Yes.** Only two writers set `contact_attempted` (`app.py:502`, `release.py:242`), and `attempt_open` requires that no render seal or contact is staged, so the move was the human act. The SMS branch text is byte-identical to the base. | fits |
| S5 | "DRAFT, not locked" · `Holds.tsx:462-468`, now on `attemptable \|\| renderedLate \|\| !releasable` | operator | it is the mark | none | Shown on every row that carries S1–S4. Absent only on the unchanged incumbent "the deflection was rendered — …" row, which is correct. | ruling 147's phrase verbatim |
| S6 | 409: "the page has not confirmed the guidance on this web report and may still do so; a named human may record their own attempt here from {YYYY-MM-DD HH24:MI:SS} UTC, {N} minutes after the card was created" · `release.py:234-239` | operator, through the API only (the panel offers the act only when `attempt_open`, which is already past the clock) | **no code marker**; named in entry 32's addendum as owed to this door | none | **Yes, one clock.** The time is `created_at + make_interval(mins => N)` in UTC (`release.py:166-167`). The gate is the same expression `<= clock_timestamp()` (`:168`), with the same parameter `n: UNRENDERED_MINUTES` (`:177`). The f-string's N is the same constant (`:239`). Pass 1c reads the same column, constant and DB clock (`handoff.py:908,1582`). The check runs after the live-hold check (`:226-231`), so a dead hold is never promised a time (W-J6-4). "May still do so" carries the condition. | fits |
| S7 | 409, reworded: "… only for a card whose every report arrived by text, or a web report whose page never confirmed the guidance, and this card holds no report, or its page confirmed the guidance — a rendered web report's contact attempt is the member surface's rendered deflection, not a recorded one" · `release.py:220-225` | operator, through the API (in the panel only in a race where it is true) | **no code marker** | none | True for a report-less card and for a rendered web card, pre-M5a included (W-J6-6 asserts "rendered deflection"). **False for an other-channel card**, which holds a report and has no page. This is door 4992's A3, still open after round 2 (A4). | fits |
| S8 | Sealed `report.stale_escalated` payload `{episode_id, owner_last_acted_at, minutes_per_contact, attempts_per_rung}` plus the kind `handoff_unconfirmed` · `escalation.py:373-381` | the sealed record and a stranger's export; the Ledger renders neither keys nor values (`Ledger.tsx:33-38`) | n/a | episode id only (machine voice) | **`owner_last_acted_at` is mislabelled.** Its value is `greatest(newest claim, latest of the FIRST THREE human_recorded attempts after it, by ANY human)` (`:330-360`). In W-J6-3's own F2 and F5 (`test_overlay_release.py:1281-1283`, `1310-1313`) the seal is written seconds after the owner's 4th or 5th attempt and carries the 3rd attempt's time. Under door 4993's drive (f) it gives the owner another seat's act (A1). | machine key |
| S9 | Incumbent `TaskRow` (unchanged): "escalation · the clock noticed silence", then the raw kind `handoff_unconfirmed`, the task id and its age · `Holds.tsx:646-651` | operator | incumbent, unmarked (J6 did not change it) | task id and kind, raw (incumbent practice; `lexicon.ts` has no task-kind axis) | J6 sends a new kind here. After the rung is spent, the task opens one beat after a human's attempt, so "silence" means "no confirmation", not "nobody acted" (A1). | operator |
| S10 | The page: **no human-readable text exists.** `_page` writes a row plus a `page.sent` seal with ids, `channel = 'seam'`; nothing is sent (`paging.py:1-6, 37-43, 249-294`). Pass 5 is window-blind (`handoff.py:1402-1410`). The `handoff_unconfirmed` task is paged after hours only (`paging.py:201-225`), which is exactly what `escalation.py`'s comment says. | — | — | — | J6 adds no page text. W-J6-1 asserts `page_status: 'recorded_seam'`, which is honest. | — |

**Members:** J6 changes no member file. The diff's only web files are `Holds.tsx` and its test. No member read depends on the overlay after intake:
- `app.py:650-659` reads the overlay only in the report-creation response, when the card is seconds old.
- `report_read` (`app.py:552-564`) depends on triage.
- `web/src/` outside `console/` contains no `overlay` or `contact_attempted`.

So a human's recorded attempt cannot take back guidance the member was shown, and no seat handle or internal id reaches a member (ruling 215 is clean). The attempt route still returns `by: operator.handle` to the operator who acted; that is EM-1's code, unchanged.

## The promise reading

**What the code keeps.** I followed the path from start to finish:

1. A web danger report sets the card to `engaged`. Its page never calls `deflection-rendered`.
2. Once the card is `UNRENDERED_MINUTES` (2) old by `cards.created_at` on the database clock, pass 1c (`handoff.py:908-919`, run at `:1582`) nominates it. It needs no staged contact, no member-web seal and no episode.
3. `_discover` records `manual_required` / `no_compatible_predecessor` / `discovery_only`.
4. Pass 5 writes a page row for the on-call contact where one is configured, at any hour. Otherwise it marks `unconfigured_contact` and invents no page.
5. Past the same clock, any named human may record their own attempt (`release.py:211-245`, behind `require_operator`). That moves `engaged→contact_attempted` by a human act, and the incumbent confirmation closes the hold.
6. Once a human claims the episode, the new floor-4 arm (`escalation.py:321-381`) opens one `handoff_unconfirmed` task when two minutes pass from the newest claim, or from the latest of the first three human attempts after it. Any human's attempt resets the clock and counts. A task that has been answered stands until a new attempt or a re-claim follows it.

That is ruling 246's reading as the hand wrote it (`RULINGS_2026-10-11.md:51`). The machine never asserts the contact. Two things the maker's reports state correctly and do not overstate:
- The 2 minutes is a **minimum age**, not a guaranteed latency. Pass 1c runs on the next beat (`worker.py:344`, `BEAT_SECONDS = 30`).
- "Paged" means a recorded row (the page lane's honesty ceiling), never a physical send.

**Two readings, not defects:**
- The act opens on age alone, not on the page having been written. That favours the person, and W-J6-10 holds the "attempt before any beat" case as a named ceiling.
- An unclaimed J6 episode has no new clock. It relies on pass 5's page and that page's existing stale arm, the same as EM-1's texted cards.

**The pre-M5a ceiling.** A card in that shape (seal staged, still `engaged`) gets no episode, no page, no clock and no recorded attempt:
- pass 1c skips it since `1dc1f35f`;
- pass 1 takes only `contact_attempted`;
- pass 1b takes only SMS cards;
- the act refuses it with S7;
- the confirmation needs `contact_attempted`.

So yes: a member on such a card is left without a path to a human inside the system until their page re-confirms. Three things bound this:
1. **It is not a never-rendered card.** The seal is the surface's confirmation that the guidance rendered, so it is outside ruling 246's subject.
2. **It cannot exist on any real campus.** The only writers that stage the seal advance the overlay in the same transaction (`app.py:457-515`), and no product path writes `overlay='engaged'` after intake (`git grep "SET overlay"` lists only `app.py:502`, `release.py:73` and `release.py:242`). Only a database sealed by a pre-M5a server can hold one.
3. **It matches the base.** J6 round 2 puts that shape back to EM-1's behaviour; it narrows nothing relative to `main`.

**Where the ceiling is named:**
- In the code: the pass 1c comment (`handoff.py:901-904`), the `web_unrendered` docstring (`release.py:156-160`), and W-J6-6, whose message is "a sealed card was paged as never rendered".
- In the maker's round-2 report, plainly.
- **Not as a consequence in the register or in PS-104** (A2).

**Does J6 narrow a covenant promise?** No. Compared with the base, it adds a route to a human for cards that had none. The covenant's "tells everyone in harm's way exactly what to do" is not touched, because no member surface changes. "Proves, afterward, that it was handled" is weakened only by S8's mislabelled key (A1). Every attempt is still sealed separately with its own `by` and time, so the full record contradicts the label rather than hiding the truth.

## The boundary reading (ruling 236)

**None** of J6's sentences or paths touches privacy, consent, the senses vow, a real person, a provider account, activation or deployment in a way the hand must route.
- No member surface changes.
- No provider is involved: the page channel is `seam`.
- PS-104 binds the fictional campus only (ruling 209), and a real campus sets its own value at seating.
- A shape scan of the added lines found no email shape. The one ten-digit token is part of a SHA in `PROVISIONAL_SETTINGS.md`.
- No sealed-set path is in the numstat, and no canon text is edited.

**One condition is already decided and must be kept, not routed.** J6 widens a free-text sealed act (the attempt's reason) to web cards, and its person-data guard is the one EM-1 inherits from PII-1. That guard is missing at J6's base (W-I1's `409 != 422 : I4b`, measured on the base by doors 4992 and 4993). J6 therefore lands only on a base that carries PII-1: `main` `a2eed0dfb` has `f05c1bc6b`. This is EM-1's own recorded ceiling ("EM-1 lands only after PII-1", `console_api.py:1166-1175`).

Ruling 189's per-episode reading and the pre-M5a exclusion are both reversible by a revert, and neither touches a ruling-236 boundary. Both are within the hand's authority to adopt (A5).

## PS-104's dated correction

**True to the code.**
- `Holds.tsx` holds no minutes literal. A grep finds only `${minutes}` at `:454`, the prop plumbing and comments.
- `holds.py:291` serves `unrendered_minutes: int = UNRENDERED_MINUTES` by default. `read_holds` does not override it.
- The readers are `release.py` (`web_unrendered` at `:177` and the 409 at `:239`), `handoff.py:1582` and `holds.py:291`. `console_api.py:1179` mentions the constant in a docstring only.
- Commit `cc9616ce` is the commit that did it.

Two neighbours of the correction are stale (A2):
- PS-104's own scope phrase.
- The constant's comment at `release.py:143-144`.

## BLOCKING

**None.**

## Advisory

- **A1. The sealed key `owner_last_acted_at` claims something the clock did not measure, and the incumbent task kicker reads "silence" just after a human acted.** (S8, S9)
  - The value is `greatest(newest claim, latest of the first three human attempts after it, by any named human)` (`escalation.py:330-360, 378`).
  - It is not the owner's last act in W-J6-3's own F2 and F5. The seal is written one beat after the owner's 4th or 5th attempt and carries the 3rd attempt's time.
  - It is not the owner's act at all under door 4993's drive (f), where a second seat's attempt reset the clock.
  - The same file's waiting-card arm names its key `card_created_at` so that "the label must not claim a finer clock than the one that ran" (`escalation.py:205-220`).
  - Seals are append-only, so every seal written before a cure stays mislabelled. Today that is fictional data only, so a rename (e.g. `cadence_from`) before landing costs nothing.
  - Why advisory and not blocking: the precedent. Door M2 classed the same species, "`waiting_since` mislabeling a birth age", as non-blocking (`evals/records/door-m2-the-clock-2026-08-27.md:12`). Each attempt also stays sealed with its own `by` and time.
  - The `TaskRow` kicker "the clock noticed silence" (`Holds.tsx:646`, incumbent) means "no confirmation" for this kind. It is the design round's to word.
- **A2. The pre-M5a ceiling is named in the code but not as a consequence in the records, and the row's sentence gives the wrong reason for it.**
  - PS-104's "Exact value and scope" still reads "with no contact the member surface staged". Since `1dc1f35f` the predicate also requires no `redirect.deflection_sealed{surface: member_web}`, and the dated correction covers only the readers.
  - Entry 32's addendum lists W-J6-6's assertions but never says that such a card gets no page, no clock and no attempt, and stays `engaged` until its page re-confirms. The maker's round-2 report does say it.
  - On such a card the row reads S2, "No attempt can be recorded here for this channel." The reason is false: the channel is web. It is unreachable on any real campus.
  - `release.py:143-144` still says the constant is read "as words, by `web/src/console/Holds.tsx`" and does not name `console/holds.py`.
- **A3. Wording for the design round (all marked DRAFT, none false where reachable):**
  - S1 says "after N minutes" without the anchor. An operator at minute 1.5 may wait two more minutes, and an operator at minute 5 sees the future tense beside an act already offered. S6 already renders the opening time; the row could say "N minutes after the report arrived" or show that time.
  - The web row has no counterpart to the texted row's W-1 ("nothing on this console can call or text them … by its own means"). An operator offered "Hold to record your attempt" on a web card is not told how anyone could reach the person.
  - "Confirmed the guidance" (S1, S3, S6) means "confirmed it showed the guidance". `app.py:422-423` disclaims proof of viewing, and the sentences claim none. The idiom is the design round's to settle.
- **A4. Door 4992's A3 is still open on S7, the reworded 409.** "This card holds no report, or its page confirmed the guidance" is false for a card from another channel.
  - It is reachable only through the API. The panel never offers the act there, and `git grep source_channel=` finds only `member_web` and `member_sms` producers in product.
  - Round 2's `f21bc703` fixed the row sentence, not this 409.
  - Neither 409 (S6, S7) carries an in-code DRAFT marker (door 4992's A4). Entry 32's addendum names both as owed to this door.
- **A5. Two readings the hand should own on the record, not leave as the maker's:**
  - Ruling 189 read per episode across every named human's attempts. Entry 32's addendum says "recorded, no code change" in the maker's voice.
  - The pre-M5a exclusion ("the hand's decision on doors 4992 A1 and 4993 A4", in the code comments).
  - Both are inside the hand's authority under ruling 236. They belong in the hand's batch, with ruling 246's reading beside them.

## Could not verify

- **The web suite.** vitest has not been run by anyone: J6-H1 to H5, the two re-pins and the fixture changes are unmeasured (the maker's hedge, carried verbatim in entry 32: "all unmeasured until a web run or the gate reads them"). Every TSX reading above is from the text alone. Whether S1–S5 render under the branches I traced is not established by measurement.
- **Nothing was run by me.** The brief allows reading only. The 409 strings, the holds-read fields over HTTP and the task path are read from code and from the maker's and doors' measured runs, not driven. The served default `unrendered_minutes` reaching the browser rests on W-J6-1's assertion as the maker reports it green.
- **Round 2's runs have no second witness here.** Doors 4992 and 4993 judged round 1 (`4d211a9fa`). The round-2 reds and greens in the commit messages and the maker's report are the maker's claims. The ordinary and 64(b) doors on round 2 are in parallel with me and I have not seen them.
- **The ruled sheets** (`sheets/`, including any newer notice or panel wording) are walled. I cannot tell whether a seated sentence elsewhere already covers these rows.
- **Python version:** no CI evidence; not mine to gather.

SAFE
