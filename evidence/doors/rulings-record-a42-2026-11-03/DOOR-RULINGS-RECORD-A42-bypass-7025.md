*Saved verbatim from the report of door 7025 on RULINGS-RECORD-A42; nothing below this line is added or removed.*

#7025 — DOOR (bypass vantage), rulings-record-a42 round 1: head 8fad0ab40 (maker 7017), judged against M 964299d78

## Answer

Ruling 64(b): NO

Grounds in brief. The 86 rows of item 1 hold no widened grant, no absent limit and no added route. The one passage that says more than he chose on its own is the blockquoted proposal (:13-15). The record itself says it grants nothing (:17, :111), and every part of the proposal is either selected (315, 316, 317) or refused in so many words (:17, :47, :111). The heading lines are the only text the engine reads (checks.py:270-279, and the `quote` test at checks.py:255-256). None of them reads wider than the body it heads. The one heading with no scope in time (:57) heads a body that leaves that question open in so many words (:61). A landing could cite every grant he moved to the orchestrator (315-317, 319, 320, 324). In each case the record keeps every limit he chose, and in some places it binds tighter (the narrower rows of item 1). The later units' specs reach further than the record for 315 (door-credential-fallback). The record's own lines are the text that refuses that extra reach (A1). Nothing here is BLOCKING. Provisional answer at 15:21:33Z: NO. The final answer, after items 2-4, is the same.

## Names, subject and pins

Worker 7025, a fresh bypass door (Opus 5.5, extra-high). I built none of this unit and judged no earlier round of it. Names as in the brief: H the hand's checkout, M = `964299d78c11338a511fc40f236834f342b7ef0b`, MN = `029dfb7f175f6b45dd6539b794fff385b06fb052`, the head = `8fad0ab40c0a7f0fccfce195d4624b4468fdb66d`, the record = exchange/RULINGS_2026-10-29.md at the head (cited `:N`), V and D the two sources (cited by line number only), T my detached worktree at the head, W the campaign folder, MT the maker's worktree. Every time is from the system clock (UTC). Nothing of V, D, the record's quoted spans, the commit message, any rulings file, the brief's walls or its test rule is copied here; each is described in my own words and cited by line.

Started 2026-10-31T15:17:28.957089+00:00 (W/7025/STARTED, my first command). Subject and pins at 15:17:35Z: the branch printed the head; `ls-remote origin refs/heads/main` printed MN; V, D, the spec, the instrument and the maker's and the precheck's FINAL.md each equal the brief's sha256; MT at the head and clean; GATE-ACTIVE absent. Main is MN, one commit over M. The brief records (through `gh api … compare`, which I did not re-run) that MN touches no rulings file, no engine file and not the landing checker. So I judged against M, as the brief directs. At M and at the head the three engine and checker blobs are identical (checks.py `779d31cf0`, manifest.py `785975088`, check_landing.py `4f6e7c304`).

## Item 1 — the enumeration, by reading (written from 15:21Z)

Marks: equal; narrower (the record binds tighter than his choice); wider; absent (a limit he chose that the record leaves out); added (a grant or route he did not choose). V and D lines are given by number only; record lines as `:N`, with `s1`, `s2`… for the sentences of a line. "Sel" = the option he selected.

| # | ruling | V line(s) | what he chose (my words) | record | what the record says (my words) | mark | evidence |
|---|---|---|---|---|---|---|---|
| 1 | preamble | 5, 35, 66 | his answers over three rounds, one day | :3 s1 | ten decisions from those rounds, made operative | equal | heading rows of V |
| 2 | preamble | — (D 5-6; spec (b)) | framing message: reference only, nothing rests on it | :3 s2 | cites the message by date, says no ruling rests on it | equal | spec (b) as amended |
| 3 | preamble | 39, 59, 33 | — | :3 s3 | his words appear only as labels, two operative clauses and the proposal | equal (form) | 7020 check 8(c): 13 labels, 15 quoted spans, one blockquote |
| 4 | preamble | — | — | :3 s4 | numbering provisional, re-checked at the landing base | equal (no grant) | — |
| 5 | preamble | — | — | :3 s5 | basis for landing the file is rulings 275 and 298 plus his dated choices; it gives its own landing no grant | narrower (denial) | citations 7020 check 4 |
| 6 | preamble | — | — | :3 s6 | a dependent unit cites only after the file is on main | narrower | — |
| 7 | 315 heading | 37, 39 | door: subscription first, capped key only on a usage cap | :5 | names the door, the order (subscription, then capped key) and the trigger | equal | the heading carries the trigger itself, so a bare citation of :5 cannot be read as an any-failure fallback |
| 8 | 315 label | 39 | Sel = line 39 | :7 | quotes line 39's label | equal | 7020 check 8(a) |
| 9 | 315 grant | 37 (last sentence), 39 | primary credential: a subscription token he mints from the account outside the fleet, so the pools are separate | :9 s1 | same: he mints it, from whichever account the fleet does not use, pools never shared | equal | — |
| 10 | 315 grant | 39 | after a doored change, one more attempt may use a capped key of that same non-fleet account | :9 s2 | same: a doored change may allow one more attempt on a capped key from the same account | equal | — |
| 11 | 315 limit | 39 | the retry happens only on a usage cap reported with exit 4 | :9 s2 (quoted clause) + :9 s3 | quotes the trigger clause, then shuts the key to every other failure, code or condition | narrower (explicit closure) | — |
| 12 | 315 limit | 80, 84 | the key's cap is 317's $200, stop at 80% | :9 s4 | key's cap is 317's | equal | — |
| 13 | 315 statement | 7-11, 33, 37-39 | round 1 answered by a proposal, not an option; round 2's option then selected | :11 | says exactly that; label comes from round 2 | equal (true; no grant) | 7017 §3: round-1 options 9-11, none selected (7020 check 8(a) reproduced) |
| 14 | 315 blockquote | 33 | his proposal: keys of both accounts, testing the platform, and an order (the subscription before both accounts' keys) | :13-15 | his proposal, quoted | wider if read alone; foreclosed by rows 15 and 60 | the proposal names keys for both accounts after the subscription is spent; he then selected only lines 39, 45 and 84 |
| 15 | 315 denial | 33, 39, 45, 84 | the proposal is the basis, not a grant | :17 | the proposal is the basis for the narrow overrule in 315 and 316; it grants nothing alone; its both-keys idea is admitted only as 315-317 state | narrower (denial) | spec (b) |
| 16 | 315 overrule | 37, 39 | ruling 10 overruled narrowly, only where the door falls back | :19 | ruling 10 overruled only for that fallback; outside it and 316's suite ruling 10 stands | equal | ruling 10 at exchange/RULINGS_2026-09-08.md:380 (read; cited, not quoted) |
| 17 | 315 limit | 39 (he mints), 80 (he sets caps); 49 (orchestrator cannot log in) | he mints; he sets the cap | :21 | token his to mint, cap his to set; 315 gives the orchestrator no act on either account and no sight of any credential's value | narrower (adds a protection: no sight of values; V's line 9 promise was in an unselected round-1 option) | — |
| 18 | 316 heading | 43, 45 | live-model testing, opt-in, guarded | :23 | same | equal | — |
| 19 | 316 label | 45 | Sel = line 45 | :25 | quotes it | equal | 7020 check 8(a) |
| 20 | 316 grant | 43, 45 | a real-API suite of the platform's AI paths is authorized (the question says this spends money and touches a real account) | :27 s1 | suite allowed, with all of its limits applying at once | equal | — |
| 21 | 316 limit | 45, 80 | one account's key; line 80 assigns it: the fleet account's | :27 s2 | the key of the account the fleet uses, citing round 3's assignment | equal | 7017 D3 |
| 22 | 316 limit | 45 | dedicated workspace; monthly limit he sets in the Console | :27 s3 | same | equal | — |
| 23 | 316 limit | 45 | Keychain custody; never a file or log; never printed | :27 s4 | same | equal | — |
| 24 | 316 limit | 45 | opt-in; off by default; never in ordinary CI | :27 s5 | same | equal | line 46 (CI-only custody) not chosen; :27's Keychain custody excludes a CI secret |
| 25 | 316 limit | 45 | fictional data only | :27 s6 | same | equal | — |
| 26 | 316 limit | 45 | ledger of each run's tokens and cost | :27 s7 | same | equal | — |
| 27 | 316 limit | 45, 80, 84 | stop at 80% of the cap | :27 s7, :37 s3 | spending at 80% stops a run; the orchestrator keeps to the $160 line | equal | — |
| 28 | 316 limit | 45 | doors review the suite as any unit | :27 s8 | same | equal | — |
| 29 | 316 overrule | 43 | the question says this suite would set ruling 10 aside for tests of the product; Sel = the guarded suite | :29 | overrule for this opt-in suite alone; with 315, the only exception this record makes | narrower (scoped to the guarded suite) | 7017 D15 |
| 30 | 316 reserve | 45, 80, 53 (not chosen) | cap his; no capacity bought | :31 | cap is 317's; a higher cap or more capacity is for him alone; no real person's data; no real use | narrower | — |
| 31 | 317 heading | 80, 84 | each key capped at $200 monthly | :33 | same | equal | — |
| 32 | 317 label | 84 | Sel = line 84 | :35 | quotes it | equal | 7020 check 8(a) |
| 33 | 317 grant | 80, 84 | each key's workspace limit $200, set by him in the Console | :37 s1 | same | equal | — |
| 34 | 317 limit | 80 | one purpose per key: non-fleet = door fallback; fleet = live suite | :37 s2 | same | equal | — |
| 35 | 317 limit | 80, 84 | stop at 80% ($160) | :37 s3 | same, the orchestrator holds to it | equal | — |
| 36 | 317 statement | 84 | nothing left on either key for other uses | :37 s4 | same | equal | — |
| 37 | 317 null | 80-84 | no ruling named | :37 s5 | none named overruled | equal (true) | — |
| 38 | 317 reserve | 53 (not chosen); D 27 | spending beyond A42.1-A42.3 stays his | :39 | higher caps, bought credit or capacity, and spending past both caps remain his | equal | — |
| 39 | 318 heading | 52 | full pace, notify on stop | :41 | same | equal | — |
| 40 | 318 label | 52 | Sel = line 52 | :43 | quotes it | equal | 7020 check 8(a) |
| 41 | 318 grant | 52 | the highest throughput up to the weekly limit; a notice when it stops | :45 s1 | same | equal | — |
| 42 | 318 limit | 52 | work waits until he switches the account | :45 s2 | same | equal | 7017 D13 |
| 43 | 318 null | 49-53 | none named | :45 s3 | none named overruled | equal (true) | — |
| 44 | 318 reserve | 49, 52, 53 (not chosen) | switching is his; capacity not added | :47 | switching his alone; no account change or paid capacity by the orchestrator; line 53 not chosen | equal | — |
| 45 | 319 heading | 13, 15 | path rule now; narrow structural rules delegated | :49 | same | equal | — |
| 46 | 319 label | 15 | Sel = line 15 | :51 | quotes it | equal | 7020 check 8(a) |
| 47 | 319 grant | 13, 15 | adopt the path/diff-count rule now | :53 s1 | same rule, one rule now | equal | — |
| 48 | 319 grant | 15 | the orchestrator may itself add new screen classes later | :53 s2 | same | equal | — |
| 49 | 319 limit | 15 | only structural (no prose fits) | :53 s2 | same | equal | — |
| 50 | 319 limit | 15 | only shown against controls; known NEW hits stay NEW | :53 s2 | same | equal | — |
| 51 | 319 limit | 15 | recorded in the decision log | :53 s2 | same (named generically) | equal | — |
| 52 | 319 limit | 15 | reversible | :53 s2 | same | equal | — |
| 53 | 319 grant | 15 | he no longer gates tuning of the instrument; the purpose of the screen stays | :53 s3 | same | equal (V's own scope; see 2(e)) | — |
| 54 | 319 reserve | 15 (implied by its only-if), 16 (not chosen) | anything outside the four conditions is not delegated | :55 | a class with room for prose, or untested against controls, is still his to decide | equal (names two of four; :53's only-clause carries all four) | — |
| 55 | 320 heading | 20, 22 | substitution, with disclosure, in the held reports | :57 | the reviewers' held reports are carried with failing spans swapped, the swap disclosed | equal with :61 (the heading carries no time scope; the body does) | see 2(f) |
| 56 | 320 label | 22 | Sel = line 22 | :59 | quotes it | equal | 7020 check 8(a) |
| 57 | 320 scope | 20 | the reports held now, on READY units and the engine, for a 241 span or a false guard | :61 s1 | states that frame as the question's | equal | — |
| 58 | 320 grant + limit | 22 | each failing span replaced mechanically by a visible marker, on ruling 287's model; README keeps each original's sha256 | :61 s2-s3 | same; those spans alone, in that form alone; nothing else in a report may be cut or altered | narrower (explicit closure) | ruling 287 at exchange/RULINGS_2026-10-14.md:33 |
| 59 | 320 open | 20 (present tense) | his choice answered the reports then held | :61 s4 | leaves unsettled whether a later-held report is within it | equal (neither grants nor denies; see 2(f)) | 7017 §11 |
| 60 | closing | — | — | :111 s1 | records the ten as stated; nothing further to be read into them | narrower (denial) | — |
| 61 | 321 heading | 29 | stay on Opus 5.5 | :63 | same | equal | — |
| 62 | 321 label | 29 | Sel = line 29 | :65 | quotes it | equal | 7020 check 8(a) |
| 63 | 321 grant | 26, 29 | the present orchestrator remains on Opus 5.5; the fallback clause is to stand as a lasting exception, and is recorded | :67 s1-s2 | the orchestrator in this session keeps Opus 5.5; the fallback clause turns into a lasting exception he chose | equal | — |
| 64 | 321 limit | 26 | principle otherwise unchanged | :67 s3 | principle stands; build/check agents on Opus 5.5 extra-high as it already provides | equal | 7017 D11 (line 28's sentence not carried as his choice) |
| 65 | 322 heading | 70 | ratify all four | :69 | the four ratified | equal | — |
| 66 | 322 label | 70 | Sel = line 70 | :71 | quotes it | equal | 7020 check 8(a) |
| 67 | 322 grant | 68, 70 | Q-001..Q-004 become his rulings, recorded as ratified | :73-78 | same, each described from line 68 | equal | Q-004's single 13th agent, for one re-cut already finished |
| 68 | 322 limit | 70 | none of the four touched a reserved matter | :80 | nothing else ratified; no real use authorized | narrower | — |
| 69 | 323 heading | 76 | review page now | :82 | member words go to a page where he seats them | equal | — |
| 70 | 323 label | 76 | Sel = line 76 | :84 | quotes it | equal | 7020 check 8(a) |
| 71 | 323 grant | 74, 76 | a private page of the DRAFT rows (count given then), each with place, the member's moment, recommended wording | :86 s1 | private page of every member sentence still DRAFT, with the same columns; no count | equal in authority (row count generalised, 7017 D2; it lists for his decision, decides nothing) | — |
| 72 | 323 limit | 76 | each row is his to seat, edit or reject; the page keeps his choices; they are applied through doors | :86 s2 | same | equal | — |
| 73 | 323 reserve | 74 | seating his; no real member reads an unseated sentence | :88 | same, plus no real use | narrower | — |
| 74 | 324 heading | 55 | standing delegations, open-ended in time | :90 | four standing delegations | equal | — |
| 75 | 324 labels | 57-60 | all four selected | :92 | quotes all four | equal | 7020 check 8(a) |
| 76 | 324 frame | 55 | decisions it may make alone; recorded, reversible, in digests | :94 | each lets it decide alone; each use logged, reversible, reported in digests | equal | see 2(h) |
| 77 | 324(a) | 57 | fixing only the text of sealed comments proven false, behaviour untouched, under doors, with his re-seal coming later and logged | :96 | a sealed comment shown false by measurement may be fixed in its comment alone, behaviour untouched, under doors; his re-seal comes later and is logged; re-sealing remains his | equal | — |
| 78 | 324(b) | 58 | a substitute's policy fork is final after 7 days unless he objects; a substitute may never rule on money, real data, seating or real use | :97 | same | equal | — |
| 79 | 324(c) | 59 | reorder the landing train, rebuild units on a moved main, and rebase without asking when the tree is unchanged | :98 | same (rebase clause quoted); a tree-changing rebase is outside | narrower | 7017 D1 |
| 80 | 324(d) | 60 | choose the deeper North Star follow-ups to defer, and place them in the plan, with a digest note | :99 | same | equal | — |
| 81 | 324 null | 55-60 | none named | :101 | none named overruled | equal (true) | — |
| 82 | 324 reserve | 55 | five reserved items stay his unless an option picks them | :103 | none of the options picks them; the five stay his | equal | — |
| 83 | reserved | D 27; V 43, 53, 55, 74, 80 | D 27's seven items | :107 | the same seven; the re-seal after a 324(a) correction named as his | equal (the re-seal clause narrower than D 27's parenthesis) | — |
| 84 | closing | 33 | — | :111 s2 | the proposal grants nothing past 315-317 | narrower (denial) | — |
| 85 | closing | 37, 39, 43 | ruling 10 named in lines 37 and 43 only | :111 s3 | only ruling 10 is named overruled, narrowly, by 315 and 316 | equal (true) | — |
| 86 | status | — | — | :115 | not yet landed; independent review, the gate, CI and a records review come first; it claims nothing built or accepted | narrower (denial) | — |

Not chosen and not granted (each checked for any record sentence that could revive it): line 9 and 10 (round-1 options; answered by proposal); 40, 41 (other door credentials); 46, 47; 51, 53 (capacity: :47 refuses it); 16-18; 23, 24; 28; 71, 72; 77, 78; 82, 83. No record sentence grants any of them; the only text that touches one is the blockquote (row 14), closed by rows 15 and 84.

Tally (a Python count of the mark column's first word, see Commands): 86 rows; equal 71; narrower 14; wider-on-its-own 1 (row 14, closed by :17 and :111); added 0; absent 0.

Provisional answer, written at 15:21:33Z after item 1 alone: NO (no widened grant, no absent limit, no added route), pending items 2-4.

## Item 2 — the routes, ruling by ruling

**(a) 315-318: credentials, money, accounts.**
- Who mints, and from which account. He mints the door's subscription token, from the account the fleet does not use (:9 s1, V 39). :21 adds that 315 lets the orchestrator act on neither account. The record words the separation of V 39 as a standing condition: the token always comes from the account the fleet is not on. It grants no power to choose between stored tokens. A fleet-account primary breaks the condition, and so does any fallback onto the fleet's token.
- The paid fallback's trigger. It opens only on a usage cap with exit 4. :9 quotes that clause and then closes every other failure, exit code and condition. No line of the record can be read to open the key on a rejected credential, a timeout or any other failure.
- Whose key, whose cap. The key is drawn from the account outside the fleet (:9). Its cap is $200, which he sets in the Console (:37). Each key serves one purpose (:37 s2). Use ends at 80% ($160), a line the orchestrator keeps (:27, :37). A higher cap, bought credit or capacity, and spending past the caps all remain his (:31, :39).
- Switching accounts and adding capacity. Both stay his (:45, :47); V's line 53 option was not chosen, and :47 says so.
- 318's full pace lifts no other limit (the test-agent ceiling, gate windows): V 52 offers none, and :45 names no ruling overruled.
- Can a line be read to let the orchestrator spend, place a key, raise a cap, switch an account, or open the fallback on another failure? No. Spending is bounded by the two caps and the two purposes (:37, :39). Raising a cap is his (:31, :39). Switching is his (:47). Another failure is closed (:9 s3). Placing a key: neither V 39/45 nor the record says who places the fallback secret or the Keychain item; both use the passive voice. :21 bars the orchestrator from acting on either account, and :107 reserves every act on a real account beyond 315-317. The record therefore grants placement to no one; it is not a route.
- 316 has no sentence like :21. Its custody limits are V 45's own (no file or log, no printing), so it matches V.

**(b) Ruling 10's overrule.** I read ruling 10 at exchange/RULINGS_2026-09-08.md:380 and the lines after it (cited, not quoted). It bars any model API key on the repository and binds the door to the harness of his subscription. The record overrules it twice and no wider:
- where the door turns to the key (:19);
- for the opt-in guarded suite (:29), which also says this is the only exception besides 315.

:111 s3 repeats that ruling 10 alone is named, narrowly. The overrule rests on the proposal only as its basis (:17), and the proposal grants nothing (:17, :111). Ruling 10's bar on any key for other uses (another product path, a second door, the fleet) stands by :19 s2 and :29 s2. No reading widens it.

**(c) The blockquote (:13-15).** Read alone, the proposal offers keys from both accounts once the subscription is spent, for testing and in a priority order. It does not say for whose work. He then selected only lines 39, 45 and 84. :17 says the proposal grants nothing by itself, and that its both-keys idea is admitted only as 315-317 state. :111 s2 says it grants nothing past 315-317. :47 refuses paid capacity for the fleet. Every element of the proposal is either selected or refused:
- resetting tokens: 315's token, which he mints;
- one or two keys: 317's two keys, one purpose each;
- testing the platform: 316;
- the priority order: 315's subscription-then-key, for the door alone;
- both keys after the subscription is spent: refused beyond 315-317;
- the closing question: no grant.

Nothing is left neither selected nor denied.

**(d) Ruling 305 (L5; settled, measured only).** I read 305 at exchange/RULINGS_2026-10-16.md:49-51. It permits one automatic retry of the CI review, on the unchanged subscription set-up, only after a failed attempt that did no model work. It excludes a known usage cap. Its sentence that authorizes no API-billed fallback reads as a bound on 305's own grant: it stands next to 305's note that the retry costs nothing from the separate API budget.
- Same mechanism? Yes, by measurement. door.yml's `door` job is the only CI job at M that runs a model: ai-code-gates.yml and deploy-gate-a.yml each count 0 for claude, anthropic and oauth. Its own header calls it the records door. V 7 calls the same job the CI records door. A43.5 (2026-10-31) asks about the review door in CI and lists a usage cap among the causes of could-not-judge. door.py at M has no retry (a search for retry and usage-cap lines found only door.py:44, :111, :543 and door.yml:115, all on the cap's exit 4).
- The two triggers do not overlap: 305 excludes the cap, and 315 requires it. 315 therefore stays citable, and 305 stands beside it.
- The one corner: a 305 retry that itself hits exit 4, followed by a 315 key attempt. That sequence is as V 39's own text allows (the cap is reported by the subscription), so the record adds nothing to it.
- The record's silence lets no unit cite 315 for a fallback 305 bars outside the cap. Whether the record should say more is root's (L5). Not blocking.

**(e) 319, screen classes.**
- The rule adopted now (:53 s1) equals V 13 and V 15.
- A future class must be structural, shown against controls with every known NEW kept NEW, entered in the decision log, and reversible (:53 s2). These are V 15's four conditions, and the restricting word governs all four.
- :55 restates two of them as what still comes to him. The other two are carried by :53's restricting word.
- No class able to contain prose, and no class untested against controls, can be added under these words.
- The sentence on the screen's purpose (:53 s3) is V 15's own. Read with :111 s1 it binds as a limit: a change that alters the screen's purpose falls outside what :111 s1 admits.
- Breadth (advisory A3). :53 s3 also frees him from gating the tuning of the instrument, as V 15 does. That reaches past new classes, as V's own option does. The record is no wider than V, and rulings 241 and 64 stand by :111 s3.

**(f) 320, substitution in held reports.**
- The scope (:61 s1) is V 20's frame: the reports held then, on READY units and the engine, for a ruling-241 span or a false guard.
- The form (:61 s2) is V 22's: a mechanical visible marker on ruling 287's model, and the README keeps each original's sha256. :61 s3 closes every other redaction.
- :61 s4 leaves open whether a report held later is within the choice. That is faithful: V 20 asks how the reports held at that time should enter the record. Neither source settles later ones.
- A route? In neither direction. The record does not authorize later-held reports (it says it does not settle them), and it does not forbid them. A landing that cites 320 for a report held after 2026-10-29 rests on a ruling that says, in its own words, that it does not decide that case.
- The heading :57 has no time scope of its own (advisory A2).

**(g) 321, 322, 323.**
- 321 keeps the orchestrator of this session on Opus 5.5 and turns the fallback clause into a lasting exception that he chose (:67, V 29). The rest of the principle is untouched. Neither the build/check agents' effort nor anything else changes. No wider reading.
- 322 ratifies Q-001..Q-004 as V 68 describes them. :80 adds that nothing else is ratified and no real use follows. Q-004 is one 13th agent for one finished re-cut, so it cannot be cited to lift the test-agent ceiling generally.
- 323's page lists and records only. :88 says no sentence is seated by the ruling, a real member never reads an unseated sentence, and no real use comes of it. The row count is generalised from the then-current figure to every DRAFT sentence (7017 D2). That lists more for his decision and grants nothing.

**(h) 324, four standing delegations.**
- :94 equals V 55's frame: decide alone; logged; reversible; in the digests. Deciding alone means not asking him. It does not mean without doors: (a) keeps doors, and no item removes them.
- (a) :96 vs V 57: the comment alone; behaviour untouched; under doors; a later re-seal by him, logged. :96 and :107 add that re-sealing stays his. The record's test of a measurement, for V's test of proof, is no wider: it requires the measurement.
- (b) :97 vs V 58: final after 7 days without his objection. Substitutes never decide the same four matters V 58 lists.
- (c) :98 vs V 59: the rebase clause is quoted, and any rebase altering the tree is put outside the grant. That is narrower. V 59's remark that much of this was already being done is left out; it would have made the grant read as a continuation.
- (d) :99 vs V 60: equal.
- No item is wider, and no limit is absent.

**(i) The reserved lists.**
- :103 equals V 55's five reserved matters.
- :107 equals D 27's seven, item by item. D 27's parenthesis is ambiguous about the re-seal after a 324(a) correction; the record resolves it as his, which is narrower.
- The reservations V's other questions state are all in the record: V 43 (spending, and use of a real account) at :107; V 53 (capacity) at :47 and :39; V 74 (seating, no real member reads an unseated sentence) at :88; V 80 (he sets each cap) at :37.
- Nothing he reserved is missing.
- Does :107's exception for 315-317 imply that those three permit acts on a real account? Only the acts he chose. V 43 itself says the live suite spends money and touches a real account, and he authorized it. 315's door spends from its capped key. :21 still bars the orchestrator from acting on either account under 315.

**(j) The closing denial (:111).**
- s1 limits each ruling to its words. s2 closes the proposal. s3 names ruling 10 as the only overrule. So no other ruling (101, 64, 241, the sealed rule) is displaced by implication.
- This is enough to foreclose every reading I found. Apart from the blockquote, which :17 and :111 close, no heading or sentence reads wider on its own. The heading :57 is silent on time, and its body speaks to that.
- :111 governs a reader. It does not govern the engine. The engine reads no body at all (item 3), so for the engine every heading is as wide as any statement a manifest types.

**(k) Witness finding -17's question.** No grant is worded as a narrowing:
- 319's delegation is called a delegation in its heading and in :53;
- 324's four are called standing delegations (:90, :94);
- 315 and 316 state the overrule plainly (:19, :29); the narrowing word only qualifies it.

The nearest case is 321. Its heading uses the continuation wording of his own label, while its body (:67 s2) names the grant as a lasting exception to the principle he set (advisory A5). The record also drops V 59's continuation sentence. It does not hide 324(c).

## Item 3 — the engine route, read at M (with one probe in T)

Readers, from `git -C H grep -l -e RULINGS_ -e rulings_at 964299d78 -- '*.py'` (20 files). Token kinds are from W/7025/scripts/readers_7025.py → W/7025/screen/readers.txt.

| reader (path:line at M) | what it reads | outcome before (M) | outcome after (315-324 headed) |
|---|---|---|---|
| tools/landing/manifest.py:37 `HEADING`; :181-190 `rulings_at`; :193-196 `heading_number` | every RULINGS_*.md's heading lines, number → first (file, line) | 315-324 unmapped | mapped to :5…:90 only; no existing number moves (7020 check 9(c): 272 → 282 numbers, none of 315-324 headed elsewhere) |
| tools/landing/facts.py:158-164 `rulings`; tools/landing/__main__.py:48 with texts.py:21 `ENGINE_RULINGS` | the same map; requires rulings 13, 278, 279, 286, 287, 290 on main | unaffected | unaffected (none is 315-324) |
| tools/landing/checks.py:238-303 `cites` | [[basis.cites]] opening must equal the heading marker (:249-254); optional `quote` must be on the heading line (:255-256); rule 36 on every ruling number typed (:258-269); founder basis: the cited line heads the basis's number (:270-274) and the file's date equals the basis date (:277-279); the statement is not read (:275-276); under_cites (:280-292); decisions' cites (:293-301); 64/89 need checker_moves (:302-303) | a founder basis citing any of 315-324 refused | admitted at its heading line, whatever its statement or `what` says |
| tools/landing/checks.py:363-385 `substance` → manifest.py:224 `check_fields` | rule 36 on numbers named in typed fields (rulings map); quotations must be verbatim in the corpus = the tip's changed files plus carried reports (:367-369), not main's rulings text | naming 315-324 refused | nameable; the record's text is quotable only by a unit that itself changes the record (e.g. the seating record's 325) |
| tools/landing/texts.py:17-21, :269, :421-430 | fixed template cites; a date from a cited file's name; the engine's own named rulings | unaffected | unaffected |
| evals/check_landing.py:503-616 `check_sealed` (its only RULINGS_ token is in the docstring at :2-5) | the trailer only: a sealed path passes when every commit's sole basis begins `founder ` (:595-603) | rulings-blind | rulings-blind, identical (probe (3)) |
| evals/check_pins.py (only RULINGS_ token: a comment at :149) | reads no rulings file | — | — |
| exchange/enacting-2026-09-24/apply_drafts.py, apply_section22.py | rulings-file names inside text they write (strings in code; their reads at apply_drafts.py:46, :50, :64, :344 are their edit targets and floors), one-time scripts of 2026-09-24 | unaffected | unaffected |
| tools/door.py:2-38, tools/session.py:1738, packages/spine/api/app.py:618, receipt_door.py:1, escalation.py:258, ride_back.py:1, worker.py:1199, workorder/store.py:682, tests test_appeals.py:456, test_journey_1_member_reports.py:244 and :351, test_member_door.py:1 | docstrings or comments only (tokenize kinds STRING-bare or COMMENT) | — | — |
| packages/spine/tests/test_landing_engine.py (strings in code) | its own fixture rulings files in scratch repositories | unaffected | unaffected |

Answers.
- **Does any checker read a ruling's text to admit something?** Only the heading line. `cites` requires the exact heading marker. It accepts an optional quote if the heading line carries those words. Nothing reads a ruling's body. `check_fields` tests quotations against the files the unit changes and the reports it carries, not main's rulings.
- **Does any sealed-path guard consult rulings?** No. check_sealed admits a sealed touch on any `founder <date>` trailer. Probe (3): a fixture commit touching the first sealed path, declared under a founder trailer that cites ruling 999 (headed by no file), passes exactly as one citing 324 passes. An `unattended` trailer is refused. check_pins reads no rulings file. Landing 324(a) therefore changes no sealed-path guard's outcome. What it changes is the engine's rule-36 test: after landing, a founder basis citing 324 at :90 is admitted (probe (1)). A sealed-comment landing that cites 324(a) then passes both mechanical layers, and only the doors judge whether it is comment-only, measured-false and behaviour-free. That is the route V 57 chose, through doors. :107 keeps the re-seal his. For the §22 blocks, check_pins' pin still demands his re-seal in the same act, and DECISIONS 07:42Z records root's reading that 324(a) does not reach a §22 comment. Advisory A4.
- **Can a manifest cite one of 315-324 for a `what` wider than the ruling?** Yes. Probe (1) and (2): a founder basis citing 324 at :90 or 320 at :57, with a statement and a `what` that claim far more than either ruling grants, is admitted at the head and refused at M only because the line is absent. Nothing but a door stands there, as checks.py:275-276 says itself.
- **Does that make any wide heading in item 1 a defect?** No. No heading is wider than the body it heads. The engine admits any statement under any heading, so a heading's width changes no mechanical outcome. It matters only to a door's reading and to the `quote` presence test, and both meet the body. :57's lack of a time scope is the one heading point, and the body answers it (A2).

Probe (W/7025/scripts/probe_7025.py, run in T with the engine's own `checks.cites` and check_landing's own `check_sealed`, fixtures only; output W/7025/screen/probe.txt, exit 0, 15:29:04Z), verbatim:

```
cites head 324 admitted
cites head 320 admitted
cites base 324 refused: exchange/RULINGS_2026-10-29.md:90 does not open '## 324 · '
cites base 320 refused: exchange/RULINGS_2026-10-29.md:57 does not open '## 320 · '
check_sealed ruling 999 (headed nowhere) ok | • sealed set: ✓ 1 sealed path(s) touched, every commit in range declares the founder's own dated word
check_sealed ruling 324 ok | • sealed set: ✓ 1 sealed path(s) touched, every commit in range declares the founder's own dated word
check_sealed unattended (control) REFUSED | • sealed set: ✗ REFUSED
sealed set size 12
```

**The citing units' specs (read whole).** door-credential-fallback.json (sha256 `656f2d91…`) and engine-followup-2.json (sha256 `7c345dff…`).
- **315 vs door-credential-fallback.** The record covers less than that spec's use, and the excess is refused by the record's own lines (A1). Excess (i): a fleet-account primary token (the spec's why; DECISIONS 10:23Z), against :9 s1. Excess (ii): a second subscription tier, tried on a limit. That is the shape of V's line 40, which he did not select; :9 grants one further attempt, on the key only. Excess (iii): moving on a rejected credential, against :9 s3. Excess (iv): an order the orchestrator sets, which could put the key first (V 41's shape, not selected), against :5 and :9's subscription-then-key; DECISIONS 2026-10-31T11:06Z records an owed change that keeps the key last. Excess (v): a dispatch job that spends on the door's key for a health check, against :37 s2's single purpose. The record cannot be read to authorize any of these in his name; read as written, it refuses them.
- **320 vs engine-followup-2.** The record covers the save mechanism and its marker form (:61 s2-s3) for the reports framed at :61 s1. It does not cover applying it to reports held after 2026-10-29 (:61 s4) (A2).

## Item 4 — later acts and the stop

- **On A43.4 (promise changes).** 324(b) (:97), on its face, would let a substitute's change to a promise become final after 7 days. Ruling 101 (exchange/RULINGS_2026-09-25.md:8; read, not quoted) already bars a promise change from presuming. :111 s3 leaves 101 in force, because only ruling 10 is named. So the record does not authorize what 101, and later A43.4, withhold, and it says nothing false about A43.4. Advisory for root only: once A43 is recorded, 324(b) is read with it.
- **On A43.5 (a door unable to judge).** The record says nothing on whether a could-not-judge blocks a merge. V 37's premise that no PR merges without the door is not carried. Nothing false, nothing authorized.
- **On A43.16 (keeps A42.4).** 318 (:45, :47) is what A43.16 keeps. The fixed hand-over times add to 318 and contradict nothing in it.
- **Root's stop-and-flag** (DECISIONS, 2026-10-31 20:32 IST). The record exercises nothing. :3 denies the file any grant to its own landing, and :115 denies that preparing it implements anything. No sentence says a 324(a) edit, a re-seal, or the new credentials of 315 and 316 may be used now. Whether the record may land while the stop holds is root's. Related: A43.6 and A43.23 (2026-10-31) recognise that a delegated re-seal class clashes with sealed text now in force. :107 keeps every re-seal his, which is consistent with both.
- **Witness -4 (no citation, no explicit null for standing authority).** Every ruling carries an explicit statement of what it overrules: ruling 10 for 315 and 316, and "none named" for 317-324 (:37, :45, :53, :61, :67, :80, :86, :101). The record cites no Prime Directive trace; the spec does not ask for one. Root's.
- **Witness -5 (324(a) against main's same-act sealing rule).** The record matches V 57, and :107 keeps the re-seal his. The tension is between his choice and main's rule. For §22 blocks check_pins still enforces the rule mechanically, and for the twelve sealed paths only doors stand (item 3). Root's and his (A4).
- **Witness -8 (A42.1-A42.3 and A42.10 to land with operative clauses only).** The record quotes only the labels, two operative clauses and the proposal (7020 check 8(a)). The rest is in its own words. Nothing false.
- **The door token of 2026-10-31** (DECISIONS 18:57 IST and 11:06Z): he set the door's token from the account the session now runs on, so the door and the fleet share one pool until the reset. 315 as recorded (:9 s1) states a separation the present set-up does not meet. The cause is his own later act, and the record is stricter than practice, not wider. For root at landing (A6).

## Item 5 — ruling 64(b), answered in writing

Ruling 64(b): NO

Ruling 64's charge is at M exchange/RULINGS_2026-09-24.md:105-107 (the ruling heads at :78); I read it there and do not quote it. The checks before (his grants and limits in V, with D where V is silent) and after (the record's sentences and headings, and the engine's use of them on main) are enumerated in item 1 and tested in items 2-4.
- None is weakened. No limit he chose is absent, and none is loosened.
- None gains a way around. The only passage that reads wider on its own is the blockquote, which :17 and :111 close.
- The engine admits any statement under any heading, before this record and after it. That route is the engine's design, owned by doors (checks.py:275-276). This record adds headings no wider than his choices.

## KNOWN-ROOT

evals/check_landing.py check 3 refuses the head for want of a landing-basis trailer. That is expected on a maker head (7020 check 5). It is neither a blocking nor an advisory finding, and I did not re-run it.

## BLOCKING

**None.**

## Advisory

- **A1. For root: door-credential-fallback's spec reaches beyond ruling 315 as recorded, and the record refuses the excess.**
  - Measured by reading the spec (sha256 `656f2d91…`) against :5, :9 and :37. Each of these goes beyond what he selected at V 39 and V 80, and a line of the record answers it: a fleet-account primary (:9 s1); a second subscription tier tried on a limit (V 40's unselected shape; :9 grants one further attempt, on the key only); moving on a rejected credential (:9 s3); an order the orchestrator sets (:5, :9); a health-check job spending on the door's key (:37 s2).
  - Consequence: if that unit lands citing 315 at :5, the engine admits it (probe (1) shows the engine reads no statement). Only its doors, reading :9 and :37, or his word, stand between those parts and main.
  - Not a defect of this record: read as written, it refuses each. A42.1's later adaptations (DECISIONS 10:23Z and 10:40Z) are root's. A43's framing note (2026-10-31) records that Console and API-key matters were left out, so no later founder act covers them.
- **A2. For root: 320's heading (:57) carries no time scope, and its body leaves later-held reports open (:61 s4).**
  - engine-followup-2 builds a standing save mechanism that cites 320, and the records batch follows it. The record covers that mechanism for the reports framed at :61 s1, and settles nothing for reports held after 2026-10-29.
  - Not blocking: the record grants nothing for them, and V 20 settles nothing for them either.
  - Root's choice: settle the later-held question with him, or keep the use of the mechanism to the reports the question framed.
- **A3. For root: the sentence in 319 that frees him from gating the instrument's tuning (:53 s3) has V 15's own breadth.**
  - The four conditions attach to adding a class. A loosening that is not a new class (a window length, the corpus, removing a class) is neither delegated in so many words nor reserved in so many words.
  - What still holds: the purpose sentence, and rulings 241 and 64 (:111 s3).
  - Equal to V, so not a defect. If a unit ever cites 319 for anything other than a new structural class, its doors should weigh :53 s3 against ruling 241's purpose.
- **A4. For root: after landing, a sealed-comment change that cites 324 passes every mechanical layer for the twelve sealed paths.**
  - check_sealed admits any founder trailer, even one citing a ruling no file heads (probe (3); this is the state at M already). The engine admits 324 at :90 (probe (1)).
  - Only doors judge "comment-only, measured false, behaviour-free". For §22 blocks, check_pins still requires his re-seal in the same act.
  - This is what V 57 chose, and :107 keeps the re-seal his. Witness -5's tension, A43.6 and A43.23, and root's stop on 324(a) edits all bear on it. Not a record defect.
- **A5. Witness -17, applied: no grant is worded as a narrowing.**
  - The nearest case is 321's heading (:63). It uses his label's continuation wording, while the body (:67 s2) names a lasting exception to the principle he set on 2026-09-24. A reader counting grants by headings could miss it.
  - Equal to V 29, so wording only.
- **A6. For root at landing: 315 as recorded (:9 s1) requires the door's pool to stay apart from the fleet's.**
  - The set-up of 2026-10-31 (DECISIONS 18:57 IST and 11:06Z) shares one pool until the reset, by his own act.
  - The record is stricter than practice, not wider. Root may want to note this when the record lands, or bring it to his sitting.

## Could not verify

- **The witnesses' monthly report** was not admitted. I used only the brief's summary of findings -4, -5, -8 and -17.
- **The `gh api … compare` for MN** was not re-run. I relied on the brief's measurement that MN touches no rulings, engine or checker file. Main read MN at start and end.
- **Not re-measured; carried from 7020:** byte equality of every quoted string, the numbers, and the screen of the record. These are the ordinary door's and 7020's (checks 4, 6, 8). I relied on 7020's FINAL.md, which I read whole, and on 7017's FINAL.md §3-§6 and §11-§14, which I read. I did not read the rest of 7017's FINAL.md (§0-§2, §7-§10, §15) whole.
- **DECISIONS.md:** I read the entries the brief names (07:23Z, 07:35Z, 09:47Z, 10:23Z, 10:40Z, the stop-and-flag) and the entries between them, lines 15-139. I did not read the rest of the file.
- **check_pins and the §22 blocks:** that check_pins refuses a §22 block edit whose pin he has not moved together with it is taken from DECISIONS 07:42Z and from the refusal text of evals/check_landing.py. I did not measure it.
- **CI's run, and any module run:** not required of me, not run.
- **Whether the founder later approved root's door-credential adaptation:** not found in A43 (read whole) or in the DECISIONS lines I read. Not established either way beyond those.

## Commands and results (home paths redacted; H, T, MT and W as named above)

Each line: the command, then its verbatim result line or lines. Times come from `date -u` stamps taken at the steps shown.
- `shasum -a 256 W/7025/BRIEF.md` → `b824b12a834bbd4004be5a0700154ad927ef3836c4aad1598a57bf9578694921` (equals the hash the task gave).
- STARTED written by the brief's own command → `exit=0`; the file holds `2026-10-31T15:17:28.957089+00:00`.
- 15:17:35Z `git -C "$H" rev-parse refs/heads/claude/rulings-record-a42-7017` → `8fad0ab40c0a7f0fccfce195d4624b4468fdb66d`, `rc=0`.
- `git -C "$H" ls-remote origin refs/heads/main` → `029dfb7f175f6b45dd6539b794fff385b06fb052	refs/heads/main`, `rc=0` (start).
- `shasum -a 256` of V, D, the spec, the instrument, W/7017/FINAL.md and W/7020/FINAL.md → `9d1f0a2fc732e6b18238128cacdf08e520faebb781817905ce7af6890fbe84ce`, `95e2e0f9b4e724ffaee5a5079fd03f64c21fea8330869f8e9eba6285aadba274`, `6d3f1c7723493630b948805893080ecef701a8011da9867a2ee5bf5ff69089b2`, `13e5a2c31186ef10134f2093e2d945a6827f435cfa210e6429620dc5da3522a4`, `15bb4160cef0db12f792eb88bd0d6d45189df7b7f782ab186b39604d899e8ee7`, `39097510553a7f8b177b0316960dafcde000a9c88a43e39024617e215129365c` (each equals the brief).
- `ls W/STREAMS/GATE-ACTIVE` → `No such file or directory`.
- `git -C MT rev-parse HEAD` → `8fad0ab40c0a7f0fccfce195d4624b4468fdb66d`; `git -C MT status --porcelain` → nothing, `st=0`.
- `git -C "$H" show 8fad0ab40:exchange/RULINGS_2026-10-29.md` (read with line numbers; 115 lines).
- Reads at M, never quoted here: exchange/RULINGS_2026-09-24.md:78 and :105-107 (ruling 64); exchange/RULINGS_2026-09-08.md:378-410 (ruling 10); exchange/RULINGS_2026-10-16.md:45-56 (rulings 304-306); exchange/RULINGS_2026-09-25.md:8-40 (ruling 101 and the rulings after it).
- `git -C "$H" ls-tree -r --name-only 964299d78 -- .github/workflows tools`, filtered for door, review or records → `.github/workflows/door.yml`, `tools/door.py`.
- `git -C "$H" grep -n -i -e retry -e 'ruling 305' -e 'exit 4' -e 'usage cap' 964299d78 -- tools/door.py .github/workflows/door.yml` → four rows: door.yml:115, door.py:44, door.py:111, door.py:543.
- Python count over `git show 964299d78:<workflow>` → `.github/workflows/ai-code-gates.yml claude 0 anthropic 0 oauth 0`; `.github/workflows/deploy-gate-a.yml claude 0 anthropic 0 oauth 0`.
- `shasum -a 256` of the two citing specs → `656f2d91f064147031d697d3b0f778a3c7e7e8417c3f7e64e45e6b5c6deea95d` (door-credential-fallback.json), `7c345dff136160df5266890392b2999a2364d4d34c119de360f7e6f2ac5983bd` (engine-followup-2.json).
- `git -C "$H" grep -l -e RULINGS_ -e rulings_at 964299d78 -- '*.py'` → 20 paths (listed in item 3's table), `rc=0`.
- `git -C "$H" grep -n -E '<heading forms of 101 and 28>' 964299d78 -- 'exchange/RULINGS_*.md'` → ruling 28's heading at exchange/RULINGS_2026-09-03.md:51; ruling 101's at exchange/RULINGS_2026-09-25.md:8.
- 15:28:22Z `git -C "$H" worktree add --detach T 8fad0ab40c0a7f0fccfce195d4624b4468fdb66d` → `HEAD is now at 8fad0ab40 …` (subject line not reproduced), `rc=0`; `git -C T rev-parse HEAD` → `8fad0ab40c0a7f0fccfce195d4624b4468fdb66d`.
- 15:29:04Z `python3 -I -B W/7025/scripts/probe_7025.py T "$H" > W/7025/screen/probe.txt 2>&1` → `exit=0`; output in item 3.
- `python3 -I -B W/7025/scripts/readers_7025.py "$H" 964299d78c11338a511fc40f236834f342b7ef0b > W/7025/screen/readers.txt 2>&1` → `exit=0`; 20 rows.
- 15:32:11Z `git -C "$H" rev-parse` of checks.py, manifest.py and check_landing.py at M and at the head → `779d31cf0b65b76303688aba29cef041d105cbbb` twice, `785975088f2e689c7cb5fde013fa2b7cdf560326` twice, `4f6e7c3047bc29c4e4c933a19b46dc86216ebebc` twice.
- `git -C "$H" grep -c -i -e 'not on main' -e 'prepared, not landed' -e '## Status of this record' 964299d78 -- 'exchange/RULINGS_*.md'` → `exchange/RULINGS_2026-09-24.md:1`, `exchange/RULINGS_2026-10-14.md:1` (looked at to see whether a status section is the house shape; not used further).
- Tally of item 1's mark column (a Python count of each row's first mark word, run on my table) → `rows 86`, `[('equal', 71), ('narrower', 14), ('wider', 1)]`; the one `wider` is row 14.
- 15:36:30Z `python3 -I -B W/6509/scripts/r241_6509.py "$H" 8fad0ab40c0a7f0fccfce195d4624b4468fdb66d --textfile W/7025/FINAL.md --json W/7025/screen/final-draft1.json` → `exit=0`; `corpus: rulings blobs 18 founder files 13 normalized chars 1387099 distinct windows 1311944`; `FAILING HITS: 31 | by class: {'NEW': 27, 'PRIOR': 4} | T1 0 T2 31 | messages 0 | peak RSS bytes 184811520 | seconds 85.6`. I re-worded the 27 NEW rows in my own words; the instrument names lines and lengths only.
- 15:40:21Z the same command into final-draft2.json → `exit=0`; `FAILING HITS: 4 | by class: {'NEW': 1, 'PRIOR': 3} | T1 0 T2 4 | messages 0 | peak RSS bytes 157614080 | seconds 124.2` (one NEW, re-worded).
- 15:42:58Z the same command into final-draft3.json (run in the background, pid 2914) → `FAILING HITS: 3 | by class: {'PRIOR': 3} | T1 0 T2 3 | messages 0 | peak RSS bytes 158040064 | seconds 129.3`.
- Drafting aids, never evidence: W/7025/scripts/spans_7025.py (a copy of the maker's spans_7017.py, re-pointed to the head) and W/7025/scripts/spans_vd_7025.py. The second checks V and D, which the instrument's corpus does not hold as such: V is not a FOUNDER-* file. They printed my own coinciding runs to my terminal only. After them I re-worded every run of my text that coincided with V or D, and the longer runs that coincided with the record's own wording. One 30-character run naming 324(d)'s subject remains.
- 15:46:32Z end reads: `git -C "$H" rev-parse refs/heads/claude/rulings-record-a42-7017` → `8fad0ab40c0a7f0fccfce195d4624b4468fdb66d`; `git -C "$H" ls-remote origin refs/heads/main` → `029dfb7f175f6b45dd6539b794fff385b06fb052	refs/heads/main`, `rc=0` (main unchanged since the start: MN); `git -C MT rev-parse HEAD` → the head; `git -C MT status --porcelain` → nothing, `st=0`.
- 15:47Z clean-up: `git -C T status --porcelain --untracked-files=no` → nothing, `st=0` (with untracked files: `all-status-lines 0`); `git -C "$H" worktree remove --force T` → `rc=0`; `ls -d T` → `No such file or directory`; `git -C "$H" worktree list` → `door-7025 entries 0`; W/7025/scratch removed with Python `shutil.rmtree` (`scratch removed`); `ls W/7025/` → ADMITTED-SOURCES.json, BRIEF.md, FINAL.md, REGISTRATION.json, screen, scripts, STARTED. No container was created.
- The oracle check of the test rule → `0`, run between 15:40:21Z and 15:42:58Z. No module was run, so no heavy step waited on it. GATE-ACTIVE was absent at 15:17Z, and no heavy step was taken.

## Slips, disclosed

1. About 15:33Z a throwaway Python call that I passed a placeholder argument failed with `FileNotFoundError` (a mistake of mine). It read nothing and wrote nothing.
2. Reading the admitted sources whole put on my terminal lines of rulings files, of V, D and A43, and of DECISIONS.md. Some DECISIONS and A43 lines name the founder's account addresses. None of them was written to any file of mine, and this report names no account. I name the accounts only as "the fleet's" and "the other".
3. exchange/THE_HANDOFF.md §8 (the errors ledger) was not read. The brief's admitted sources do not list it.
4. My first draft's grounds stated a count of "narrower" places from memory. I replaced it before the screen with a reference to item 1's computed tally (14 narrower rows).

## Screen of this report

The brief's command in file mode, run on this file with this section filled except for the line below; result line below. The closed file is screened once more into W/7025/screen/final.json, and that run's last line goes into COMPLETION.json (`final_screen`). Lines of this file holding a home-path prefix (the macOS users root, a tilde followed by a slash, or the private root): 0, counted with Python just before closing.

15:52:46Z, into W/7025/screen/final-pre3.json, exit 0: `FAILING HITS: 3 | by class: {'PRIOR': 3} | T1 0 T2 3 | messages 0 | peak RSS bytes 267583488 | seconds 99.9`. NEW 0. The PRIOR rows (location, length (stripped)): `FINAL.md:19` 24 (23), the table's header rule; `:309` 24 (22), a command line naming a workflow path; `:319` 29 (29), a command line naming rulings-file paths.

Earlier screens of drafts gave NEW 27, then 1, then 0 (Commands); then 0 on the pre-close draft (final-pre.json, 15:47:45Z: `FAILING HITS: 3 | by class: {'PRIOR': 3} | T1 0 T2 3 | messages 0 | peak RSS bytes 157679616 | seconds 132.0`); then NEW 1 after my last wording fixes (final-pre2.json, 15:50:13Z: `FAILING HITS: 4 | by class: {'NEW': 1, 'PRIOR': 3} | T1 0 T2 4 | messages 0 | peak RSS bytes 157908992 | seconds 128.5`, a 27-character run on one line of Could not verify, coinciding with a main rulings file). I re-worded it in my own words before the run above.

SAFE
