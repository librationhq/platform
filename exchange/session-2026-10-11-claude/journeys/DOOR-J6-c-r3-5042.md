*Saved verbatim by the orchestrating hand from worker 5042's round-3 SubagentHandback message (DOOR-J6-c round 3, the ruling-147 design door over maker 4956's round-3 delta 685fe4f51..ba6d5cdf7; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 05:33 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5042, round 3: the ruling-147 design door over J6 (`claude/j6-held-card-4956` at `ba6d5cdf7`, delta `685fe4f51..ba6d5cdf7`)

Worker 5042. Report-only. I built none of this. I wrote nothing in W or any repository, and made no commit, push, git fetch or `gh` call. I started no container. No blocking finding; the verdict is SAFE, with eight advisories.

## Opening, measured

- **Clock** (`date`): started Mon Oct 12 02:20:06 IST 2026, closed 02:29:02 IST.
- **W at the start:**
  - HEAD `ba6d5cdf70a42b4f3cb00725261e79af9f2055db`.
  - Tracked porcelain `0` lines; `--ignored` shows only `!! web/node_modules/` (the maker's install).
  - 0 containers carrying 5042.
- **W at the close:**
  - The same HEAD.
  - `GIT_OPTIONAL_LOCKS=0 git status --porcelain --ignored` prints only `!! web/node_modules/`.
  - 0 containers (`grep -c 5042` → `0`, pipestatus `0 1`).
- **The delta:**
  - `git log --oneline 685fe4f51..ba6d5cdf7` lists 9 commits.
  - `--stat`: 7 files, 294 insertions, 12 deletions.
  - The product files are `escalation.py`, `triage/release.py` and `Holds.tsx`.
- **The export:**
  - `git archive` of `ba6d5cdf7` excluding the walled paths, extracted under `<scratch>/5042/export`. A count of walled names in the tar gave `0`.
  - `npm --prefix <export>/web ci`: `added 167 packages, and audited 168 packages in 5s` (exit 0). Node is v26.0.0.
  - The export and the tar are deleted (`rm` exit 0). Left under `<scratch>/5042/`: `scripts/` and seven logs.
- **What I read:**
  - The round-3 maker report and door 5078's EM-1 design report.
  - The whole round-3 diff of the three product files and `Holds.test.tsx`'s J6 cases.
  - `lexicon.ts`'s redirect block.
  - The queued member path (`ReportPage.tsx:89-93`, `:196-209`; `damper.py:943-960`).
  - `ride_back.py`'s scope, and the Ledger's actor reads.
- **Slips, disclosed:**
  1. My opening `git status --porcelain` on W ran without `GIT_OPTIONAL_LOCKS=0`, so it may have refreshed W's index stat cache. This is the class of door 5078's slip 2. HEAD and tracked porcelain were identical at the close.
  2. `npm ci` read 167 packages from the registry. The brief named it.
  3. I ran the scanners through a 5-line runner (`python3 -I -B`: put the export on `sys.path`, `chdir` into it, then `runpy` unittest). I used it instead of `-P` with `PYTHONPATH`, so `-I` held.

## 1. My round-2 A1, A3, A4 against the product

| Item | Text | Renders when | DRAFT? | True of the product within its scope? |
|---|---|---|---|---|
| sealed key | `cadence_from` (`escalation.py:378-383`) | every `handoff_unconfirmed` seal | n/a | **Yes.** The value is `greatest(claim, latest of the first three human attempts after it)`. The label now says exactly that. `git grep owner_last_acted_at` finds only W-J6-3's absence check (`test_overlay_release.py:1302`). W-J6-3 F2 asserts `cadence_from` equals the third attempt's moment, with the fourth just made. |
| S1, anchored | "The page has not confirmed the guidance. From N minutes after the report arrived, a named human may record their own attempt here." (`Holds.tsx:469-473`) | overlay `engaged`, not `sms_only`, `unrendered_web`. The time clause only if `unrendered_minutes` is finite. | yes: code marker `:452-467`; visible mark through `!releasable` | **Yes, within the console's frame.** The act opens at `created_at + N` on the database clock (`release.py:166-177`). `reports.received_at` and `cards.created_at` are both `DEFAULT now()` in intake's one transaction. That `received_at` is what the console queue shows (`queue.py:145`), and it is the instant his Ledger word "Case opened" names (`lexicon.ts:286-295`). A late render moves the card to `contact_attempted`, so S1 never stands beside a confirmed page. On the queued path the member's own arrival is earlier (A5). |
| WEB_REACH | "This person reported on the web. This panel shows no way to reach them, and nothing on this console can call, text or write to them. If your campus tries to reach them by its own means, record here what was tried and what happened." (`Holds.tsx:402-405`, appended at `:474`) | the same state as S1 | yes: `:399-401`; visible mark | **"Reported on the web"** is true: `unrendered_web` means a `member_web` report. **"This panel shows no way to reach them"** is true of the Holds panel. **"Nothing on this console can call, text or write to them"** is true: ride-back asks only `member_sms` reporters (`ride_back.py:260`), is refused while the overlay is live (`:242-248`), and its header says it does not ask a web reporter or send by email (`:50-51`). **The last clause carries W-1's ownership tension**, here inside J6's own row (A1). |
| 409, another channel (`ff9799cad`) | "… only for a card whose every report arrived by text, or a web report whose page never confirmed the guidance; this card is neither — it holds no report, holds one from another channel, or its page confirmed the guidance (…)" (`release.py:228-235`) | API, for a card that is neither texted nor an open web card. In the panel only in a race, where "its page confirmed" is true. | yes, in-code marker `:223-227` | **Yes in every branch:** report-less, another channel, or a rendered web card (pre-M5a included). W-J6-9 asserts "holds no report" and "another channel" for `operator_console` and `campus_email` cards. |
| young-card 409 | unchanged text, now with a marker (`release.py:244-245`) | API only | yes | unchanged; true, on one clock (round 2) |
| "confirmed the guidance" | left; marked in code as the design round's (`Holds.tsx:463-465`) | S1, S3, both 409s | yes | true in sense ("the page confirmed it showed the guidance"), but see A3 |

## 2. The mark's widened condition (`attemptable || renderedLate || !releasable`, `Holds.tsx:481`)

**No J6 sentence renders outside the mark.** `OVERLAY_LIVE` is `{engaged, contact_attempted}`, so `!releasable` means `engaged`. That makes every row covered:
- the two `engaged` rows (S1 with WEB_REACH, and S2);
- the late-render row (S3);
- the attempt-open web row at `contact_attempted` (`ATTEMPT_RECORDED`);
- the server refusals, which render only inside `ReleaseAct`, offered only when `attemptable`.

`attempt_open` (no render seal) and `rendered_after_attempt` (a render seal) cannot both be true. The only unmarked line is the unchanged incumbent "the deflection was rendered — …".

**Where the vitest suite asserts the mark** (count equal to 1):

| Case | State | Mark asserted? |
|---|---|---|
| J6-H1 | `engaged` + attempt open | yes |
| J6-H3 | late render | yes |
| J6-H4 | another channel | yes |
| J6-H2 | `contact_attempted` + attempt open (`ATTEMPT_RECORDED` and the act) | **no** |
| J6-H5, J6-H6, J6-H7 and the two re-pinned base cases | `engaged`, unrendered, young | **no** |

- The young state's mark rides the same `!releasable` branch that J6-H4 pins.
- The `attemptable` branch at `contact_attempted` is pinned by no case, the same as door 5078's A5 on EM-1's H-2. By reading only (no sabotage was named): rewriting the condition as `renderedLate || !releasable` leaves all 40 Holds cases green, while W-2 and the attempt act render unmarked at `contact_attempted` for texted and web cards (A2).

## 3. Voice and face

- **Face:**
  - J6 keeps EM-1's faces: sentences in `div.escmeta`, the mark in `p.exportnote` (`Holds.tsx:468`).
  - Three sites now share `.exportnote` for the mark (the Ledger, EM-1 and J6). TERM-1's `div.escmeta` mark and `.escwhat` sentences are the outlier, and aligning them is TERM-1's door's question.
  - J6 should stay as it is.
- **Voice:**
  - J6's sentences are capitalised, present tense, about "this person" or "the page", and carry no id, handle or count. That matches W-1, W-2 and TERM-1.
  - The one lowercase line in J6's ternary is the incumbent "the deflection was rendered — …", which is not J6's text.
- **Must `WEB_REACH` change when W-1 is tightened? Yes.**
  - It copies the clause being tightened, word for word.
  - In J6's row the tension is internal: S1 says "a named human may record their own attempt here", and two sentences later WEB_REACH says "If your campus tries … record here what was tried".
  - The attempt act beneath both says "Hold to record your attempt" and "Your attempt is sealed in your name".
  - The hand's W-1 shape, carried to the web row, measures clean (§4): "This person reported on the web. This panel shows no way to reach them, and nothing on this console can call, text or write to them. If you try to reach them by your campus's own means, record here what you tried and what happened. Then the handoff can be confirmed."
  - "Then the handoff can be confirmed" is true for a web card: the first recorded attempt moves `engaged→contact_attempted` (`release.py:242`), and the confirmation admits that state. On a young card, S1's time clause precedes it.

## 4. The AC-7 bars

**Method:** the scanner's own `_sentences` and `_syllables`, imported from the export. FK = 0.39·(words/sentences) + 11.8·(syllables/words) − 15.59. Words are counted as whitespace tokens, and separately as tokens containing a letter.

| Set | Sentences | FK (tokens / letter-words) | Share at ≤ 20 words |
|---|---|---|---|
| J6's row copy as rendered (S1 with N=2, WEB_REACH, S2, S3) | 7 | **5.67 / 5.80** | **7/7 = 100%** (the longest is WEB_REACH's second sentence, 20 words) |
| WEB_REACH tightened to the hand's W-1 shape | 4 | 4.42 / 4.42 | 4/4 = 100% |
| J6's two server 409s (a fictional time) | 2 | **20.74 / 20.69** | **0/2**: 36 words (FK 13.20) and 62 words (FK 27.24) |

- **The row copy passes both bars.** Two single sentences score above 8 on their own: S1's time sentence (9.09) and S3 (8.37). The bar is on the set.
- **The two 409s fail both bars.**
- **Not a defect on this screen in the floor's sense:**
  - The scanner sees only JSX text nodes. In `Holds.tsx` it sees 7 sentences, none of them J6's (`_visible_texts` measured at the tip).
  - The scanner's header reads AC-7's plain-language legs as scoped to outbound templates.
  - The young-card 409 cannot reach the panel, and the other-channel 409 reaches it only in a race.
  - The 62-word refusal is still unreadable at 2 AM, so it is worth splitting (A4).
- CDC is not mechanical; I did not measure it.

## 5. "Confirmed the guidance": founder or hand?

**The hand's to settle, derived from his ratified word, then his to lock weekly. It is not a question for him before landing.**
- He has a ratified word for the very event J6 describes. `redirect.deflection_sealed` reads **"Shown a better door"** (`lexicon.ts:264-266`, `A35-RAT 2026-08-14`). The comment beside it says "NEVER-CLAIM-MORE … the overlay was SHOWN. Nothing proves the person read it".
- So the Ledger headline and J6's S3 name one sealed event two ways on one console.
- Ruling 147 makes derived operator screens the hand's, marked DRAFT and locked by him weekly. Ruling 70 (`RULINGS_2026-09-30.md:5`) puts console copy with the hand under the classifier's doors. Only a new lexicon word would need him.

**First recommendation:** derive both sentences from his word.
- S3 becomes "The page showed a better door after the attempt was recorded."
- S1 becomes "The page has not confirmed it showed a better door."
- **Never "not shown":** every queued web report is shown the guidance with no seal (`ReportPage.tsx:89-93`), so the negative must keep "has not confirmed".

**Second recommendation:** keep "confirmed the guidance" and put both phrasings side by side in his weekly batch, with screenshots.

## 6. Runs (from the export)

- **`npm --prefix <export>/web test`, whole** (exit 0): `Test Files  11 passed (11)` / `Tests  380 passed (380)` / `Duration  33.93s`. This equals the maker's 380. J6-H1 to J6-H7 each passed.
- **`… test -- src/console/Holds.test.tsx`** (exit 0): `Test Files  1 passed (1)` / `Tests  40 passed (40)` / `Duration  13.87s`.
- **The four static scanners, once each, `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5042`, all exit 0:**

| Scanner | Result |
|---|---|
| `test_console_panel_sentences` | `Ran 16 tests in 0.173s` / `OK` |
| `test_console_lexicon` | `Ran 17 tests in 0.605s` / `OK` |
| `test_readability_floor` | `Ran 4 tests in 0.039s` / `OK` |
| `test_console_design` | `Ran 20 tests in 0.175s` / `OK` |

- **0 containers at the close; export deleted.**

**Ruling 236:** no new boundary in round 3. The one routing note is A7.

## BLOCKING

**None.**

## Advisory

- **A1. `WEB_REACH`'s last clause must follow W-1's tightening, and the tightened clause should be pinned.**
  - In J6's own row, S1 ("their own attempt") and WEB_REACH ("your campus tries … what was tried") disagree on whose attempt is recorded. The act beneath says "your attempt".
  - The hand's W-1 shape fits the web row and measures FK 4.42, 100% ≤ 20 words (§3, §4).
  - J6-H6 pins only WEB_REACH's first two sentences, so nothing would catch the clause drifting back after the re-cut. Pin the tightened third sentence there.
  - Edge: J6-H7's fallback, a read with no minutes, drops S1's time clause but keeps WEB_REACH's "record here". On a young card no act is offered yet. The server always serves the minutes (`holds.py:291`), so it is unreachable on one deploy.
- **A2. No case asserts the mark at `contact_attempted` with an attempt open.**
  - J6-H2 checks both acts and `ATTEMPT_RECORDED`, but not the mark. The young unrendered state (J6-H5 to H7) is not counted either, though J6-H4 pins its branch.
  - By reading: `renderedLate || !releasable` keeps all 40 cases green while the attempt row renders unmarked. That is ruling 147's failure mode.
  - Add the count-equals-1 assertion to J6-H2. EM-1's H-2 is door 5078's A5.
- **A3. "Confirmed the guidance" names the event his ratified "Shown a better door" already names.**
  - Settle it as the hand's derived DRAFT. First and second recommendations are in §5.
  - The negative must never read "not shown", because of the queued path.
- **A4. The two 409s are 36 and 62 words (FK 13.2 and 27.2).**
  - Not a floor breach: operator-only server copy the scanner cannot see. The young-card 409 is unreachable in the panel, and the other-channel 409 reaches it only in a race.
  - Split the 62-word refusal into two or three sentences before the weekly lock.
- **A5. S1's anchor "after the report arrived" is true by the console's `received_at`, but the code's own word for arrival points earlier on the queued path.**
  - Every queued web distress report becomes a J6 card, because the queued response has no report id to seal (`ReportPage.tsx:89-93`).
  - The damper names the enqueue moment `arrived_at`, "the moment WE first received it" (`damper.py:955-960`), sealed into provenance. The act opens N minutes after the drain.
  - The console never shows that earlier time, so no operator sees a contradiction today.
  - "After this case opened" (his ratified Ledger word) or "after the report was received" would leave no second reading.
- **A6. One mark face across the panel.**
  - J6 rightly keeps `.escmeta` and `p.exportnote`. TERM-1 is the one to align (door 5078's A4); that is TERM-1's door's question, not J6's.
- **A7. A routing note for the hand: carry web reporters into the founder's reach question.**
  - WEB_REACH extends W-1's "by its own means" to web reporters.
  - The Ledger renders `report.received`'s actor ref raw (`ledger.py:180`; `Ledger.tsx:28-32`). A web `reporter_ref` may be address-shaped: its cap is 320 characters, an email address's maximum.
  - So "this panel shows no way to reach them" is true of this panel only, and a rewording must keep "this panel" (door 5078's A2 shape).
  - How staff may lawfully reach a reporter is errata E4 item 2, a privacy boundary already with the founder for texters. When it goes to him, name web reporters in the same question, since J6 carries the same instruction under ruling 246.
- **A8. Carried from round 2's A1, second half:** the incumbent `TaskRow` kicker "escalation · the clock noticed silence" (`Holds.tsx:646`, unchanged) means "no confirmation" for a `handoff_unconfirmed` task opened after a spent rung. That wording is the design round's.

## Could not verify

- **Nothing was rendered in a browser.** Placement, reflow and contrast of the longer engaged row (S1 plus WEB_REACH, five sentences) are unmeasured. Ruling 147's weekly lock reads screenshots, and none of J6's states is carried.
- **No sabotage was run.** A2's "all 40 green" is from reading the 40 cases. The brief named no sabotage, so it is not established by a run.
- **The ratified sheets** are walled. "Shown a better door" is read from `lexicon.ts`, which the handoff names as readable; I cannot see whether a newer sheet supersedes it.
- **No product drive:** the holds read over HTTP and the 409s were not exercised by me. The `cadence_from` red and green are the maker's.
- **Whether the Ledger's reader shields or masks a web reporter's ref** before rendering: I read `ledger.py` returning `actor_ref` and `Ledger.tsx`'s note, and did not drive it.
- **Doors 5040 and 5041** on round 3, and the EM-1 re-cut's carriage of the W-1 tightening, are not seen.

SAFE
