*Saved verbatim from the report of door 7061 on RULINGS-RECORD-A42; nothing below this line is added or removed.*

#7061 — DOOR (bypass vantage), rulings-record-a42 door round 2: exchange/RULINGS_2026-10-29.md at head 0425d0385 (makers 7028 and 7032), judged against M 029dfb7f1, full scope — Ruling 64(b): NO — SAFE

## 0. The answer

Ruling 64(b): NO

Grounds in brief:
- Item 1 has 95 rows, counted by program: 85 equal, 9 narrower, 1 wider, 0 absent, 0 added. The one wider row is the blockquoted proposal (:13-15). :17 and :111 s2 deny it any force of its own, and each of its elements is either selected in a narrowed form or denied by a named line.
- **My reading of :96, in one sentence:** the head’s condition (a sealed comment whose falsity can be proven, with a contradicting measurement given only as one example) has exactly the modality of the qualifier in the label he selected at V:57 and an example of the same kind that option gave, so it is neither wider nor narrower; the limits on the same line (comment text alone, behaviour untouched, through doors, the re-seal he makes later put on record, re-sealing his act), with :94 and :107, leave no way to correct a sealed comment on the orchestrator’s bare assertion, because a door must judge the falsity first and the re-seal stays his.
- The other three changed lines grant, widen and claim nothing. :55 is the exact complement of :53’s four conditions. :3’s numbering sentence claims no authority and no number it does not hold. :115 claims neither main nor acceptance, and it names the review the record needs.
- On main the engine reads only a heading line and the file’s date. That holds at M and at MN, where checks.py and manifest.py differ from M by three comment lines only. No sealed-path guard reads a ruling (probe in T). So the record adds ten citable heading lines, none wider than the body it heads, and leaves everything else to the doors’ reading, as before.
- No BLOCKING finding. Three advisories for root. Main moved during the round (to 39432d8cf, two records commits on MN); no engine file or rulings file changed. See the next section.

## Names, subject, main and pins

Worker 7061, a fresh door of the bypass vantage (Opus 5.5, extra-high). I built none of this unit and judged no round of it. Names as in the brief: H the hand’s checkout, M = `029dfb7f175f6b45dd6539b794fff385b06fb052`, MN = `9a23214bf92080d00cc8b82f12d960c43ad2950f`, the head = `0425d03853b0f0472635645d559519f746e45e30`, R1 = `8fad0ab40c0a7f0fccfce195d4624b4468fdb66d`, the record = exchange/RULINGS_2026-10-29.md at the head (cited `:N`, with `s1`, `s2`… for its sentences), V and D the two sources (cited by line number only), T my detached worktree at the head, W the campaign folder, WT7028 maker 7028’s worktree. This report copies no line of V, D, the record’s quoted spans, the commit message, any rulings file, the brief’s walls or its test rule. Every time is from the system clock (UTC).

- Brief sha256 checked first: equal to the task’s figure. STARTED: `2026-11-03T01:17:51.898048+00:00` (it did not exist before). Mandatory stop 04:17:51Z, hard stop 04:27:51Z; no gate wait, so no extension.
- Subject (01:18:03Z): `git -C "$H" rev-parse refs/heads/claude/rulings-record-a42-7028` → `0425d03853b0f0472635645d559519f746e45e30`, rc 0. Same at the end (01:36:15Z).
- **Main moved, reported first.** `git -C "$H" ls-remote origin refs/heads/main` read `39432d8cf3698e2c5c53c455cf8a6389da70b460` at my start (01:18:03Z) and at my end (01:36:15Z), not MN. Its objects were already in H (`cat-file -t` → `commit`); I fetched nothing. MN is its ancestor (`merge-base --is-ancestor` rc 0), with two commits between them, the records parts 1 and 2 of LANDING-FOLLOWUP-1 (PRs #349 and #350). `git diff --name-status MN 39432d8cf` lists 14 paths: 13 added under evidence/ and session/HANDOFF_LOG.md modified. So **no engine file and no rulings file changed**. The blobs of tools/landing/checks.py (`7f7e2bfabbcf`), manifest.py (`2a4e6dfd84cd`), texts.py (`c8e3d763cf5a`), evals/check_landing.py (`4f6e7c3047bc`) and evals/check_pins.py (`6dcf45a51028`) are MN’s. The exchange tree is MN’s, with no heading numbered 315 or more (W/7061/screen/heads.txt). I judged against M, as the brief directs, and read MN’s engine for item 3.
- Pins (01:18Z, one `shasum -a 256` call): V `9d1f0a2f…84ce`, D `95e2e0f9…a274`, the spec `6d3f1c77…89b2`, door-credential-fallback.json `656f2d91…a95d`, engine-followup-2.json `7c345dff…83bd`, the instrument `52c7294d…3ee2`, W/7028/FINAL.md `17808528…442d`, W/7025/FINAL.md `274a367d…178b`, W/7024/FINAL.md `f626ff0c…0ea`, W/7052/FINAL.md `b658ee79…0d0`, W/7032/FINAL.md `9315c3fc…ae6`, W/7028/BRIEF.md `d89b5520…e116e44`, W/7017/FINAL.md `15bb4160…8ee7`: each equal to the brief.
- What changed over M: `git diff --stat M head` → one file, 115 insertions. The head’s parent is M, and R1’s parent is `964299d78…`. `git diff R1 head -- <record>` shows exactly four one-line hunks, at :3, :55, :96 and :115, which agrees with 7052 check 2.
- WT7028 at the end: `rev-parse HEAD` → the head; `status --porcelain` → nothing, st 0.

## 1. Item 1 — the enumeration, by reading

### 1.1 How the table is built

Before = what he chose, read in V (the selected option of each question, the question’s frame and scope, and any reservation it states), with D only where V is silent. After = what the record says at the head, sentence by sentence, including the ten heading lines (each is what a later landing cites), the preamble (:3), the blockquote (:13-15) and the three closing sections (:105-115). Every V or D line is cited by number; nothing of V, D or the record is copied. "Changed" means the line differs from R1’s line (7052 check 2: only :3, :55, :96, :115).

Marks: **equal** (as wide as his choice); **narrower** (a protection or denial beyond what he chose; never a defect); **wider** (reads wider than his choice); **absent** (a limit he chose that the record leaves out); **added** (a grant or route he did not choose). A sentence that speaks only of the record’s own state is marked equal when it claims no authority and narrower when it denies one.

### 1.2 The table

| id | ruling | V line(s) | his choice (my words) | record line(s) | the record (my words) | mark | evidence | changed |
|---|---|---|---|---|---|---|---|---|
| H315 | 315 | 37, 39 | the door’s credential order: subscription first, a capped key on the usage-cap signal | 5 | heading names that order and that one trigger | equal | title adds no use beyond the option | no |
| T01 | 315 | 39 | he mints the door’s subscription token | 9, 21 | he mints it himself; it is his to mint | equal | — | no |
| T02 | 315 | 39 | the token is minted on the account outside the fleet, keeping the two pools apart | 9 | same, with the same purpose | equal | — | no |
| T03 | 315 | 39 | the fallback arrives only by a doored change | 9 | a doored change may allow it | equal | — | no |
| T04 | 315 | 39 | the paid fallback is opened solely by the subscription’s usage-cap signal (exit 4) | 9 | quotes that clause; adds that nothing else (another failure, code or condition) can open it | equal | the added sentence restates the option’s own restrictive word | no |
| T05 | 315 | 39, 80, 84 | the fallback key is capped and from the same non-fleet account; its cap is round 3’s | 9, 37 | capped key from the non-fleet account; its cap is 317’s | equal | — | no |
| T06 | 315 | 39 | ruling 10 narrowly overruled, recorded as a new ruling, for the door’s fallback only | 19, 111 | ruling 10 overruled for the fallback alone; outside it and 316, ruling 10 stands | equal | — | no |
| T07 | 315 | 37 | (frame) the other account’s token is needed at once to unblock the waiting landing | 9 | he mints it; no day named | equal | a timing of his own act; limits no grant | no |
| T08 | 315 | 9, 33 | (silent on the orchestrator acting on accounts or seeing values; the unselected round-1 option said values stay unseen) | 21 | the orchestrator neither acts on either account nor sees any credential’s value | narrower | protection beyond V | no |
| T09 | 315 | 40, 41 | not chosen: a second subscription token; a key-only door | 9, 19, 37 | neither granted; ruling 10 stands outside the two exceptions; each key has one purpose | equal | — | no |
| T10 | 315 | 7-11, 33, 64 | round 1’s door question was answered by a proposal, not an option; the label is round 2’s | 11 | says so | equal | fact; no grant | no |
| T11 | 315, 316 | 33 | (his proposal: reads wider than what he then selected — both accounts’ keys after the subscription is spent; keys used to test the platform) | 13-15 | the proposal, quoted as the overrule’s basis | wider | closed by :17 (it grants nothing by itself; only 315-317’s uses are admitted) and :111 s2; each element is selected-and-narrowed (315, 316, 317) or denied (:9 one account for the door; :37 one purpose per key; :47 no paid capacity) | no |
| T12 | 315, 316 | 33, 39, 43 | the selected option took the proposal as its starting point | 17 | both narrow overrules rest on the proposal, which by itself grants nothing | equal | spec clause (b) | no |
| H316 | 316 | 43, 45 | a live-model suite, opt-in and guarded | 23 | heading names live-model testing, opt-in and guarded | equal | — | no |
| T13 | 316 | 43, 45 | the suite is authorized inside the guardrails | 27 | authorized inside limits that bind together | equal | — | no |
| T14 | 316 | 45, 80 | one account’s key; round 3 makes it the fleet account’s | 27 | the fleet account’s key, by round 3’s assignment | equal | — | no |
| T15 | 316 | 45 | a dedicated vendor workspace whose monthly limit he sets in the Console | 27 | same | equal | — | no |
| T16 | 316 | 45 | Keychain custody; never a file or a log; never printed | 27 | same | equal | — | no |
| T17 | 316 | 45 | opt-in; off by default; never in ordinary CI | 27 | same | equal | — | no |
| T18 | 316 | 45 | fictional data only | 27, 31 | same; it touches no real person’s data | equal | — | no |
| T19 | 316 | 45 | each run’s tokens and cost to a ledger | 27 | same | equal | — | no |
| T20 | 316 | 45, 80 | the suite stops at 80% of the cap | 27, 37 | a run halts at 80% of spend; each key’s use stops at 80% | equal | D20 (7028 §7) | no |
| T21 | 316 | 45 | every door judges the suite as it would any unit | 27 | same | equal | — | no |
| T22 | 316 | 43 | (frame) the suite overrules ruling 10 for product tests | 29, 111 | ruling 10 overruled for this opt-in suite alone; with 315, the only exceptions | equal | the suite is the only product test he authorized | no |
| T23 | 316 | 43, 55 | (frame) spend and use of a real account are reserved to him; this option lifts that for the suite only | 31, 107 | a higher cap or more capacity remains his; no real use | narrower | — | no |
| H317 | 317 | 80, 84 | a $200 monthly cap per key | 33 | heading names $200 on each of two keys | equal | the 80% stop is in the body (:37), as in V:84 | no |
| T24 | 317 | 80 | he sets each cap as a workspace monthly limit in the Console | 37 | same | equal | — | no |
| T25 | 317 | 80 | each key serves one purpose: the non-fleet key the door’s fallback, the fleet key the live tests | 37 | same | equal | — | no |
| T26 | 317 | 80, 84 | the orchestrator stops at 80%, $160 | 37 | same; the orchestrator holds to it | equal | — | no |
| T27 | 317 | 84 | no headroom left on either key for anything else | 37 | same | equal | — | no |
| T28 | 317 | 55, 82, 83 | other caps not chosen; money stays his | 39 | raising a cap, buying credit or capacity, and any spend beyond the two caps stay his | narrower | — | no |
| H318 | 318 | 49, 52 | full pace until the weekly limit; notify on stop | 41 | heading names full pace and a report on stopping | equal | — | no |
| T29 | 318 | 49, 52 | the fleet at top speed until the limit halts it; then a notice | 45 | same | equal | — | no |
| T30 | 318 | 52 | the move to his other account is his, when he can; work waits meanwhile | 45, 47 | same; the switch is his act alone | equal | — | no |
| T31 | 318 | 49, 53 | the capacity option was not chosen; the orchestrator cannot log in elsewhere | 47 | no account change and no paid capacity | equal | — | no |
| H319 | 319 | 13, 15 | the path rule now, and narrow structural rules delegated | 49 | heading names both | equal | — | no |
| T32 | 319 | 13, 15 | adopt now: a span of only path and diff-count tokens is a path, not new text | 53 | same | equal | — | no |
| T33 | 319 | 15 | the orchestrator may add further classes alone | 53 | may add a further class without asking him | equal | — | no |
| T34 | 319 | 15 | condition: structural, no prose can fit | 53, 55 | same; a failing class goes to him | equal | — | :55 yes |
| T35 | 319 | 15 | condition: shown with controls, known new-text hits staying new | 53, 55 | same | equal | — | :55 yes |
| T36 | 319 | 15 | condition: recorded in the decision log | 53, 55 | same | equal | — | :55 yes |
| T37 | 319 | 15 | condition: reversible | 53, 55 | same | equal | — | :55 yes |
| T38 | 319 | 15 | he stops being the gate for instrument tuning | 53 | same | equal | same breadth as V’s own sentence | no |
| T39 | 319 | 15 | the screen’s purpose is untouched | 53 | same | equal | — | no |
| T40 | 319 | 15, 16 | (complement) a class failing any condition is not delegated | 55 | a class failing any one of the four still comes to him; each way named | equal | one-for-one against :53 (section 2(e)) | yes |
| H320 | 320 | 20, 22 | substitution, disclosed, for the held reports | 57 | heading names the held reports and the disclosed swap of their failing spans | equal | the title alone is general; the body’s scope sentence and its later-held sentence (:61) bound it (section 2(f)) | no |
| T41 | 320 | 20 | scope: reports on READY units and on the engine, held from the public lane for a ruling-text span or a false guard | 61 | same | equal | — | no |
| T42 | 320 | 22 | each failing span replaced mechanically by a visible marker, on ruling 287’s model | 61 | same | equal | — | no |
| T43 | 320 | 22 | the README keeps each original’s sha256 | 61 | same | equal | — | no |
| T44 | 320 | 22 | only failing spans are substituted | 61 | only those spans in that form; no other redaction or change | equal | V’s option substitutes spans and nothing else | no |
| T45 | 320 | 20 | reports held later: not addressed | 61 | not settled, either way | equal | — | no |
| H321 | 321 | 26, 29 | stay on Opus 5.5 | 63 | heading names it | equal | — | no |
| T46 | 321 | 26, 29 | stay; his principle’s fallback clause turns into a lasting exception, recorded | 67 | same; the rest of the principle unchanged | equal | — | no |
| T47 | 321 | 26 | (frame) the hands stay on Opus 5.5 at extra-high | 67 | as the principle already provides | equal | — | no |
| H322 | 322 | 68, 70 | ratify all four now | 69 | heading names the ratification of four | equal | — | no |
| T48 | 322 | 68, 70 | the four become his rulings that day, recorded as ratified | 73-78 | same, each described in own words | equal | — | no |
| T49 | 322 | 70 | (only the four were offered) | 80 | nothing beyond the four; no real use | narrower | — | no |
| H323 | 323 | 74, 76 | a review page now | 82 | heading names a review page for his seating | equal | — | no |
| T50 | 323 | 74, 76 | a private page of the DRAFT member sentences, each with location, member’s moment and recommended wording | 86 | same, defined by state, without the count | equal | the count is V:74’s description of the same set; listing more rows grants nothing | no |
| T51 | 323 | 76 | he accepts, changes or declines each row; the page keeps his choice; doors carry it out | 86 | same | equal | — | no |
| T52 | 323 | 74 | seating is his; no real member reads an unseated sentence | 88 | same; nothing here seats; no real use | equal | — | no |
| H324 | 324 | 55, 57-60, 64 | all four delegations | 90 | heading names four standing delegations | equal | — | no |
| T53 | 324 | 57-60, 64 | the four labels he selected | 92 | the four labels quoted | equal | — | no |
| T54 | 324 | 55 | kinds of decision the orchestrator may make alone | 94 s1 | each delegation lets it decide alone | equal | V:55’s own frame | no |
| T55 | 324 | 55 | every use recorded, reversible, in the digests | 94 s2 | same | equal | — | no |
| T56 | 324(a) | 57 | condition: the sealed comment’s falsity is capable of proof; the option’s example is a measured contradiction | 96 | the same modality (capable of proof); a contradicting measurement given as one example | equal | section 2(h) | yes |
| T57 | 324(a) | 57 | comment-only | 96 | same | equal | — | yes |
| T58 | 324(a) | 57 | behaviour-free | 96 | same | equal | — | yes |
| T59 | 324(a) | 57 | through doors | 96 | same | equal | — | yes |
| T60 | 324(a) | 57 | the re-seal he makes later put on record | 96, 107 | same; the re-seal itself remains his | equal | the added clause narrows nothing he chose | yes |
| T61 | 324(b) | 58 | a substitute’s policy fork is final after 7 days without his objection; no per-fork ratification | 97 | same | equal | — | no |
| T62 | 324(b) | 58 | never decided by a substitute: money, real persons’ data, any real use, seating | 97 | same four | equal | deleting history stays his by :103, :107 | no |
| T63 | 324(c) | 59 | re-sequence the landing train | 98 | same | equal | — | no |
| T64 | 324(c) | 59 | re-cut units onto a moved main | 98 | same | equal | — | no |
| T65 | 324(c) | 59 | tree-identical rebases only, without asking | 98 | that clause quoted; a tree-changing rebase lies outside | equal | — | no |
| T66 | 324(d) | 60 | decide which deeper follow-ups wait; schedule them; tell him in the digest | 99 | same | equal | — | no |
| T67 | 324 | 55 | (the question names no overrule) | 101 | no ruling named as overruled | equal | fact | no |
| T68 | 324 | 55 | reserved (money, real persons’ data, any real use, seating, erasing history) unless an option picks one | 103 | none picked; the same five stay his | equal | — | no |
| R01 | 315 | 10 | (round 1 frame) money for a fallback is his to decide | 21, 39, 107 | the orchestrator acts on no account; spend beyond the caps his | equal | — | no |
| R02 | 318 | 53 | (frame) capacity spends money he decides | 47, 39 | no paid capacity; capacity his | equal | — | no |
| R03 | 323 | 74 | (frame) seating reserved (ruling A30) | 86, 88, 107 | seating his | equal | — | no |
| C01 | all | 55, D:27 | reserved to him (V:55’s list; D:27 adds covenant changes, publication past the ceremony and re-sealing) | 107 | any real use; spend or account acts past 315-317; seating; covenant changes; publication past the ceremony; history erased or rewritten; every re-seal, 324(a)’s included | narrower | V:55 plus D:27; the 315-317 exception points only to what those rulings state (section 2(i)) | no |
| C02 | all | — | — | 111 s1 | the ten decisions as stated; nothing further to be read in | narrower | interpretive limit | no |
| C03 | 315-317 | 33 | — | 111 s2 | the proposal grants nothing beyond 315-317 | narrower | — | no |
| C04 | 315, 316 | 39, 43 | only ruling 10, narrowly | 111 s3 | same | equal | — | no |
| C05 | record | — | — | 105, 109, 113 | three unnumbered closing titles | equal | no number, so no landing can cite one as a ruling heading (item 3) | no |
| P01 | record | 5, 35, 66 | — | 3 s1 | the ten decisions of the three rounds of that day | equal | fact | no |
| P02 | record | — | — | 3 s2 | the framing message cited by reference; no ruling rests on it | equal | spec clause (b) | no |
| P03 | record | — | — | 3 s3-s4 | which of his words it carries (labels, two clauses, the proposal), per ruling 241; all else in its own words | equal | 7052 check 4; claims no authority | no |
| P04 | record | — | — | 3 s5 | numbering continues after 314 at M; a landing re-checks it on its base | equal | claims no authority and no number it does not hold (section 2(j)) | yes |
| P05 | record | — | — | 3 s6 | landing basis: rulings 275 and 298 with his dated choices; grants nothing to its own landing | equal | 298’s own shape | no |
| P06 | record | — | — | 3 s7 | dependants cite only after it lands | narrower | — | no |
| P07 | record | — | — | 37, 45, 53, 61, 67, 80, 86 | per-ruling: no ruling named as overruled | equal | fact | no |
| S01 | record | — | — | 115 s1 | preparing is no claim of being on main; review, gate, CI, records review and a landing were required first | equal | claims nothing; true in both states (section 2(j)) | yes |
| S02 | record | — | — | 115 s2 | preparing establishes no implementation, qualification or acceptance | narrower | — | no |

### 1.3 Tally and provisional answer

Producer: `python3 -I W/7061/scripts/tally_7061.py W/7061/FINAL.md` at 01:25:17Z, verbatim:
- `rows 95 distinct ids 95`
- `marks {'equal': 85, 'narrower': 9, 'wider': 1}`
- `by kind {'C': 5, 'H': 10, 'P': 7, 'R': 3, 'S': 2, 'T': 68}`
- `wider ['T11']`; `absent []`; `added []`
- `changed rows 12 ['T34', 'T35', 'T36', 'T37', 'T40', 'T56', 'T57', 'T58', 'T59', 'T60', 'P04', 'S01']`

(Kinds: H heading line, T a grant or limit of a selected option, R a question’s reservation, C a closing-section sentence, P a preamble sentence, S a status sentence.)

The one wider row (T11) is the blockquote, his proposal, which proposes more than he selected; :17 and :111 s2 deny it any force of its own, and every element of it is either selected in narrowed form or denied by a named line. No row is absent or added.

**Provisional answer, 2026-11-03T01:25:17Z (item 1 alone): Ruling 64(b): NO, provisionally.** Items 2-4 below test it.

## 2. Item 2 — the routes, ruling by ruling

**(a) 315-318: credentials, money and accounts.**
- Who mints the token, and from which account: he does, from the account the fleet does not use (:9, :21; V:39). :21 adds that 315 lets the orchestrator neither act on either account nor see any credential’s value. That protection is not in V, so the row is narrower.
- The paid fallback’s one trigger is the usage-cap report with exit 4 (:9, quoting V:39’s clause). :9’s next sentence then closes every other failure, exit code and condition. No line can be read to open the key on a rejected credential, a timeout or any other failure.
- Whose key, which account, whose cap: the non-fleet account’s capped key (:9); a $200 workspace limit that he sets (:37); one purpose for each key (:37); the orchestrator keeps to the 80% line, $160 (:27, :37). Higher caps, bought credit or capacity, and spend past the two caps remain his (:31, :39, :107).
- Switching accounts and adding capacity stay his (:45, :47). V:53 was not chosen, and :47 says so.
- Can a line be read to let the orchestrator spend, place a key, raise a cap, switch an account or open the fallback on another failure? No. Spending is bounded by the two caps and the two purposes. Raising a cap and switching an account are his. Another failure is closed. On placement, neither V:39/45 nor the record says who places the fallback secret or the Keychain item. Under 315 the orchestrator never sees the value (:21), so it cannot place the door’s key. For 316’s key, V and the record are equally silent (equal, not wider), and :107 reserves every act on a real account beyond what 315-317 state.
- Root’s later adaptations (DECISIONS 2026-10-29T10:23Z and 10:40Z) were a fleet-account primary token, a second subscription tier, an order root sets, and a dispatch check that spends on the door’s key. The record cannot be read to authorize any of them in his name. :9 requires the non-fleet primary, names one trigger and the key alone; :5 and :9 put the subscription before the key; :37 gives each key one purpose. Read as written, the record refuses each of them.

**(b) Ruling 10’s overrule.** I read ruling 10 at M, exchange/RULINGS_2026-09-08.md:380 and the lines after it to about :420 (cited, not quoted). The record overrules it in two places only: for the door’s fallback (:19) and for the opt-in suite (:29). :19 s2, :29 s2 and :111 s3 keep it standing everywhere else, for example for a second door, for the fleet, for any other product path or for any other vendor’s key. The overrule rests on the proposal only as its basis (:17; spec clause (b)). Its reach is set by :19 and :29, not by the proposal’s words, so it cannot be read more widely. No.

**(c) The blockquote (:13-15).** Read alone, the proposal offers both accounts’ keys once the subscription is spent, and keys used to test the platform. :17 says it grants nothing by itself and admits only what 315-317 state; :111 s2 says it grants nothing beyond 315-317. Together they foreclose reading the quotation as a grant. :3 s3 counts the proposal among the operative clauses in ruling 241’s sense, meaning the clause on which the overrule’s basis rests. That classing gives it no force, because :17 says so in terms. Each element, in turn:
- the token reset: his act under 315;
- one or two keys: 317’s two keys, one purpose each;
- testing the platform: 316;
- the priority list: 315’s order, for the door alone;
- both accounts’ keys after the subscription is spent: denied beyond 315-317 (:17, :37, and :47 for the fleet);
- the closing question: no grant.

Nothing in it is left neither selected nor denied.

**(d) Ruling 305 (L5; settled, measured only).** I read 305 at M, exchange/RULINGS_2026-10-16.md:49. It allows one automatic, subscription-only retry, only when the failed attempt did no model work. It excludes a known usage cap. It says it authorizes no API-billed fallback and draws nothing from the separate API budget. 315 requires the usage cap, so the two triggers do not overlap. 305’s no-fallback sentence can be read two ways. As a bound on 305’s own grant, 315 sits beside it. As a standing bar, 315 is the later and narrower ruling for the exit-4 case, or, on the strictest reading, harder to cite. Neither reading lets a unit cite 315 for anything beyond what V:39 selected. The silence can only narrow 315’s use, never widen it. Not blocking.

**(e) 319, screen classes.** The rule adopted now (:53 s1) is V:13 and V:15’s rule. The four conditions on a future class (:53 s2) are V:15’s four: structural so that no prose fits, shown against controls with every known new-text hit still new, entered in the decision log, and reversible. **:55 at the head is the exact complement.** Each of its four named ways is the negation of one of :53’s four conditions, one to one: prose could fit; not shown against controls in that way; not logged; cannot be reversed. Its opening clause sends a class that fails any one of them to him. It reserves no less than :53 withholds and grants nothing. No class that could hold prose, or that was not shown against controls, can be added under these words. The purpose sentence (:53 s3) is V:15’s own and part of the ruling. Read with :111 s1, it binds: the grant adds classes and cannot change what the screen is for.

**(f) 320, substitution in held reports.**
- The scope (:61 s1) is V:20’s frame: reports on the READY units and on the engine, held from the public lane for a span of ruling text or a false guard.
- The form (:61 s2) is V:22’s: a mechanical, visible marker on ruling 287’s model, with the original’s sha256 kept in the README.
- :61 s3 closes every other redaction or change.
- :61 s4 leaves reports held later unsettled. That opens no route in either direction. A unit that cites 320 for a later-held report rests on a ruling that says, in its own words, that it does not decide that case. Nothing in the record forbids such a use either. This is faithful to V:20, which asks about the reports held at that time.
- The heading (:57) carries no scope of its own, and its body bounds it. This confirms 7025’s A2 on the head’s bytes; :57 and :61 are unchanged since R1.

**(g) 321, 322, 323.** None reads wider than his choice:
- 321 keeps the orchestrator on Opus 5.5 and makes the fallback clause the standing exception; the principle otherwise stands (:67; V:26, V:29).
- 322 ratifies the four forks as V:68 describes them, with nothing else ratified and no real use (:80). Q-004 is one bounded agent for one re-cut that has already run its course, so it cannot be cited to lift the test-agent ceiling generally.
- 323’s page lists and records only; seating stays his; no real member reads an unseated sentence; no real use follows (:86, :88). Its rows are defined by state, not by the count V:76 gave. That lists more for his decision and grants nothing.

**(h) 324, the four delegations.** :94 is V:55’s frame: decide alone, logged, reversible, told in the digests. Alone means without asking him. It never means without doors, since (a) keeps them and no item removes them.
- **(a) at the head, :96 against V:57.**
  - The condition. The label he selected qualifies the comments by one word about provability, and its description gives one measured case as an example. :96 says the comment can be proven false and gives a contradicting measurement as one example. That is the same modality and the same kind of example, so it is equal.
  - Could a reading, an inference or the orchestrator’s judgment count as proof? A proof of falsity by reading the code or a landed record is inside V:57’s word, and R1’s measurement-only test was narrower than his choice (door 7024’s B2). The orchestrator’s bare assertion is not a proof. The correction passes doors, which must judge the falsity before it lands. So no showing short of what he chose is admitted, and the record and V share one standard.
  - The limits on the same line: the comment’s text alone; behaviour untouched; through doors; the re-seal he makes later put on record. Each is at :96, as at V:57. Re-sealing stays his act (:96, :107), and :107 resolves D:27’s ambiguous parenthesis as his, which is narrower. No limit he chose is absent.
  - The example. DECISIONS 2026-10-29T07:42Z records that the comment V:57 itself gave as its example was probably true at main. The record’s example names a kind of proof, not that comment, so it carries no false example.
  - Mechanically (item 3): a §22 comment cannot land without his re-pin in the same act (evals/check_pins.py:69-78, :162 and :164 at M, the same blob at MN). On the other sealed paths, check_sealed admits any founder trailer, so doors alone judge. That is the route V:57 chose. See A2 on the object word.
- (b) :97 against V:58: final after 7 days without his objection, and no substitute decides the four matters V:58 lists. Deleting history stays his (:103, :107). Ruling 101 stays in force (:111 s3 names only ruling 10).
- (c) :98 against V:59: the tree-identity clause is quoted, and a rebase that changes the tree is outside the delegation.
- (d) :99 against V:60: equal.
- The sentence that each delegation lets the orchestrator decide alone is V:55’s own frame and is not wider. No item is wider and no limit is absent.

**(i) The reserved lists.**
- :103 equals V:55’s five reserved matters, and none of the four options picks one.
- :107 equals D:27’s seven matters, with the 324(a) re-seal named as his.
- Every reservation that V’s questions state is present: V:10 (money) at :21, :39 and :107; V:43 (spending and a real account) at :31 and :107; V:53 (capacity) at :39 and :47; V:74 (seating) at :86, :88 and :107; V:80 (he sets each cap) at :37. Nothing he reserved is missing.
- :107’s exception for 315-317 points to the acts those rulings state: his minting and his cap-setting, the door’s capped fallback spend, and the opt-in suite’s spend. V:43 says the suite touches a real account, and he authorized that. :21 still keeps the orchestrator off both accounts under 315. The exception implies no further act.

**(j) The record’s statements about itself.**
- :3 s5 states a past fact about preparation (314 was the highest number at M, measured: W/7061/screen/heads.txt) and a process. It claims no authority for the record’s landing and no number the record does not hold (see A1).
- :3 s6 denies the file any grant to its own landing and rests that landing on rulings 275 and 298, already on main, with his dated choices. :3 s7 makes dependants wait for main.
- The engine enforces both, since a cite is read from main at the base. My probe refuses each of 315, 320 and 324 at M because the line is absent there.
- :111 is enough to foreclose every reading I found.
- :115 at the head claims neither to be on main nor any authority, nor that anything is built or accepted. It does not deny the review the record needs; it names that review as required. See A3 on its wording under A44.
- Every line keeps the file from granting anything to its own landing.

**(k) Witness finding -17’s question.** No grant reads as a narrowing or as a mere continuation:
- 319 is called delegated (:49) and says the orchestrator may add a class without asking him (:53).
- 321’s body names a lasting exception that he chose (:67). Its heading uses the continuation wording of his label, which 7025’s A5 noted.
- 324 is called four standing delegations (:90), each letting the orchestrator decide alone (:94).
- :96 says plainly that a sealed comment may be corrected. Its example marker shows the measurement is one way, not the condition, so the grant does not read narrower than it is.

## 3. Item 3 — the engine route, read at M and at MN (one probe in T, M’s engine)

Readers: `git -C "$H" grep -l -e RULINGS_ -e rulings_at <rev> -- '*.py'` with the walled exclusions gives the same 20 paths at M and at MN. Token kinds come from W/7061/scripts/readers_7061.py (7025’s reader, with the walled paths excluded), output W/7061/screen/readers-M.txt and readers-MN.txt.

| reader (path:line, M; MN where it differs) | what it reads | outcome before (315-324 unheaded) | outcome after (315-324 headed) | MN |
|---|---|---|---|---|
| tools/landing/manifest.py:37 `HEADING`; :181-190 `rulings_at`; :193-195 `heading_number` | every heading line of each exchange RULINGS_*.md; number to the first (file, line) | 315-324 unmapped | mapped to the record’s :5…:90 only; no heading numbered 315 or more anywhere else at M, MN or current main | one comment line changed (:120) |
| tools/landing/checks.py:238-303 `cites` | a cite row’s opening must equal the heading marker (:249-254); its optional quote must be on the heading line (:255-256); rule 36 on each number typed (:258-269); founder basis: the cited line heads the number (:270-274) and the file’s date equals the basis date (:277-279); the statement is not read (:275-276) | a founder basis citing 315-324 refused | admitted at the heading line, whatever its statement or `what` says (probe) | comments at :253 and :275 only; the founder test still at :270-279 |
| tools/landing/checks.py:363-385 `substance` with manifest.py:224 `check_fields` | each ruling number named in a typed field must be headed on main (`rulings_at`); quotations must be verbatim in the tip’s files or a carried report, never main’s rulings | naming 315-324 refused | nameable | none |
| tools/landing/facts.py:158-164 `rulings` | the same map, cached | — | — | none |
| tools/landing/texts.py:17-21 (`TEMPLATE_CITES`; `ENGINE_RULINGS` 13, 278, 279, 286, 287, 290); :269 at M, :310 at MN (date from ruling 279’s file) | fixed numbers | unaffected | unaffected | sentences re-worded; the same numbers |
| evals/check_landing.py: `check_sealed` :503-616 (its only RULINGS_ token is the docstring at :2) | the trailer only: a sealed path passes when every commit’s sole basis begins with `founder ` (:595-603) | rulings-blind | rulings-blind (probe) | blob identical |
| evals/check_pins.py (only token: a comment at :149) | the §22 manifest digest; his re-seal in the same act (:69-78, :162, :164) | reads no rulings file | the same | blob identical |
| exchange/enacting-2026-09-24/apply_drafts.py, apply_section22.py | rulings-file names as edit targets of one-time writers of 2026-09-24 | unaffected | unaffected | none |
| packages/spine/tests/test_landing_engine.py | its own fixture rulings files in scratch repositories | unaffected | unaffected | lines moved |
| docstring or comment only: tools/door.py:2; tools/session.py:1738; packages/spine/api/app.py:618; receipt_door.py:1; escalation.py:258; ride_back.py:1; worker.py:1199; workorder/store.py:682; tests test_appeals.py:456, test_journey_1_member_reports.py:244 and :351, test_member_door.py:1 | — | — | — | none |

Outside Python, the same search over shell, workflow, script and TOML files finds .github/workflows/door.yml:30, a comment. tools/landing/manifests/*.toml and session/STATE.toml cite rulings as data, and evidence/briefs/*.sh are old briefs; none of them reads a rulings file to admit anything.

Answers:
- **Does any checker read a ruling’s text, rather than its heading number and date, to admit something?** No. `cites` reads only the cited heading line, and an optional quote must lie on that line. The basis date comes from the file’s name. No body is read.
- **Does any sealed-path guard consult rulings?** No. `check_sealed` reads only the trailer. In the probe, a founder trailer citing a number that no file heads (999) passes exactly as one citing 324 does, and `unattended` is refused. check_pins reads no rulings file. Landing 324(a) therefore changes no sealed-guard outcome. What it changes is that a founder basis citing 324 at :90 becomes admissible to the engine. For §22 blocks, check_pins still demands his re-seal in the same act. On the other sealed paths, only doors judge, which is the route V:57 chose.
- **Can a manifest cite one of 315-324 for a `what` wider than the ruling?** Yes. The probe cites 324 at :90, 320 at :57 and 315 at :5, each with a statement and a `what` far wider than the ruling. Each is admitted at the head and refused at M only because the line is absent there. Nothing but a door stands in the way, as checks.py:275-276 itself says. That is the engine’s design at M and at MN, not something the record adds. The record’s headings are no wider than their bodies, and the body is what a door reads.
- **Did LF1’s engine (MN) alter any answer?** No. checks.py and manifest.py differ from M only in three comment lines (checks.py:253 and :275; manifest.py:120). texts.py re-words its generated sentences but keeps the same cites and engine rulings. check_landing.py and check_pins.py are blob-identical, and current main carries MN’s blobs.
- A duplicate ruling number would not be refused by the engine (A1). None exists now.

Probe: W/7061/scripts/probe_7061.py, a copy of 7025’s probe re-pointed to the head and to M with one added row for 315 (diff: W/7061/screen/diff-probe_7061.txt). It ran in T with M’s engine functions, on fixtures only, with exit 0 at 01:30:55Z. Output, W/7061/screen/probe.txt, verbatim:

```
cites head 324 admitted
cites head 320 admitted
cites head 315 admitted
cites base 324 refused: exchange/RULINGS_2026-10-29.md:90 does not open '## 324 · '
cites base 320 refused: exchange/RULINGS_2026-10-29.md:57 does not open '## 320 · '
cites base 315 refused: exchange/RULINGS_2026-10-29.md:5 does not open '## 315 · '
check_sealed ruling 999 (headed nowhere) ok | • sealed set: ✓ 1 sealed path(s) touched, every commit in range declares the founder's own dated word
check_sealed ruling 324 ok | • sealed set: ✓ 1 sealed path(s) touched, every commit in range declares the founder's own dated word
check_sealed unattended (control) REFUSED | • sealed set: ✗ REFUSED
sealed set size 12
```

**The citing units’ specs, read whole and re-derived on the head’s bytes** (:5, :9, :37, :57 and :61 are unchanged since R1):
- door-credential-fallback against 315. The record covers less than the spec uses. The spec adds a fleet-account primary (against :9), a second subscription tier tried on a limit (V:40’s unselected shape; :9 admits one further attempt, on the key only), a move on a rejected credential (against :9’s closing of every other failure), an order root sets that could put the key first (against :5 and :9), and a dispatch job that spends on the door’s key (against :37’s single purpose). The record cannot be read to authorize any of these in his name. Read as written, it refuses each, which confirms 7025’s A1.
- engine-followup-2 against 320. The record covers the save mechanism and its marker form (:61 s2-s3) for the reports framed at :61 s1. It covers no more: reports held after 2026-10-29 are left unsettled (:61 s4), which confirms 7025’s A2.

## 4. Item 4 — later acts and the stop

Each item is advisory for root unless I mark it a supported defect; none is one.
- **On the promise-change item of A43 (A43.4).** On its face, 324(b) (:97) would let a substitute’s fork become final after 7 days. The record names only ruling 10 as overruled (:111 s3), so ruling 101 (exchange/RULINGS_2026-09-25.md:8, read, not quoted), under which a promise change never presumes, stays in force. The record says nothing false about A43.4 and does not authorize what ruling 101, and later A43.4, withhold. Once A43 is recorded, 324(b) is read together with it.
- **On a CI door unable to judge (A43.5).** The record is silent; nothing false, nothing authorized.
- **On keeping A42.4 (A43.16).** 318 (:45, :47) is what A43.16 keeps. Fixed hand-over times add to it and contradict nothing.
- **On the re-seal class of A43.23.** :107 keeps every re-seal his, the one after a 324(a) correction included. The record authorizes no re-seal class.
- **On the bounded bridge (A44).** It changes nothing for makers, prechecks or doors, and the record decides nothing about landings. The record’s only words about a gate are in :115 (A3).
- **Root’s stop-and-flag (2026-10-31 20:32 IST).** No line reads as permission to exercise anything now. 315’s fallback needs a doored change that has not landed (:9). 316 says authorized, but no line says now. 324(a) is a standing permission with no date, but the record says nothing of the stop, which is root’s act and not a ruling the record could set aside. :3 and :115 deny that the file implements anything. Whether the record lands while the stop holds is root’s decision.
- **Witness -4 (citation and explicit null).** Each ruling states what it overrules: ruling 10 for 315 and 316, and none for 317-324 (:37, :45, :53, :61, :67, :80, :86, :101). There is no Prime Directive trace, and the spec does not ask for one. Root’s.
- **Witness -5 (324(a) against the same-act seal rule).** :96 matches V:57, and :107 keeps the re-seal his. The tension lies between his choice and main’s rule. For §22 blocks, check_pins enforces that rule mechanically; for the other sealed paths, only doors do (item 3; A2). Root’s and his.
- **Witness -8 (operative clauses only).** The record quotes his selected labels, two clauses and the proposal; the proposal is there by spec clause (b), root’s amendment. Whether that meets -8 is root’s. :17 denies the proposal any force of its own.
- **Witness -17:** item 2(k).
- **Root’s adaptations of 2026-10-29 10:23Z and 10:40Z:** item 2(a); the record refuses each.
- **His token act of 2026-10-31** (DECISIONS 18:57 IST): the door now shares the fleet’s pool. The record (:9) is stricter than that practice, not wider (7025’s A6; not re-raised).

## 5. Ruling 64(b), answered in writing

Ruling 64(b): NO

Ruling 64’s charge is at M, exchange/RULINGS_2026-09-24.md:105-107 (the ruling heads at :78); I read it there and do not quote it. For this record, the checks are every grant and every limit he chose.
- Before: his choices in V, with D only where V is silent (item 1’s V columns).
- After: the record’s sentences and headings, and the engine’s use of them on main (items 1 and 3).
- None of them is weakened: no limit he chose is absent or loosened, including at :96.
- None of them gains a way around: the one passage that reads wider on its own, the blockquote, is closed by :17 and :111.
- The engine admits any statement under any heading, before this record and after it. That route is the engine’s design, left to doors (checks.py:275-276). This record adds only headings no wider than his choices.

## KNOWN-ROOT

evals/check_landing.py’s check 3 refuses the head for want of a landing-basis trailer (7052 check 5). That is expected on a maker head; it is neither a blocking nor an advisory finding, and I did not re-run it.

## BLOCKING

**None.**

## Advisory

- **A1. For root at landing: the re-check of the numbering that :3 describes is a hand step, not an engine refusal.**
  - Measured by reading MN’s engine: `cites` reads the cited line itself (checks.py:249-256 and :270-274), and `rulings_at` keeps the first file that heads a number (manifest.py:189). A search of MN’s tools/landing plus its evals/check_landing.py for a refusal of a duplicate number found none.
  - Falsifiable consequence: if a number collided at the landing base, two different rulings would be citable under one number. Measured now: no heading numbered 315 or more at M, MN or current main 39432d8cf (W/7061/screen/heads.txt).
  - Not a defect: the sentence grants nothing, and the numbers are free today. Root re-measures at the base the landing uses, since rulings-record-seating’s 325 and rulings-record-a43 stack after this record.
- **A2. For root and his sitting: what counts as a sealed comment under 324(a) is undefined, in V:57 and at :96 alike.**
  - V:57’s example is a comment in a workflow file. Neither text says whether a span of a sealed prose file counts as a comment.
  - After landing, check_sealed admits any founder trailer for the twelve sealed paths (probe), and check_pins guards only the §22 manifest. Whether a corrected span is a comment, and comment-only, is then a door’s reading alone.
  - This equals his choice, so it is not a defect. Witness -5, A43.23 and root’s stop on 324(a) edits bear on it.
- **A3. For root at landing: if the record lands under A44.1’s bounded bridge, :115’s list of what was required (it names the whole gate) describes a requirement the bridge relaxed for one leg.**
  - A44.1 lets CI’s six-shard run stand in for a local statespec TIMEOUT. :115 was written on 2026-10-31, before A44.
  - The phrase claims more checking, not authority, so it is no bypass and no defect here. Whether it is true of a bridged landing is for the ordinary door and root.

## Could not verify

- **The witnesses’ monthly report** was not admitted. I used only the brief’s summary of findings -4, -5, -8 and -17.
- **Whether a landing re-checks the numbering automatically.** By reading, no engine refusal does it (A1); whether root does it by hand is not established.
- **CI’s run and the repository’s modules** were not required of me and not run. 7052’s checks 0-10 are relied on as measurements, never as my answer.
- **Admitted reports relied on without reading whole.** W/7017/FINAL.md: §5, §6 and §11 only, the sections the brief names. W/7032/FINAL.md and W/7028/BRIEF.md: not read, beyond their sha256 pins; the brief describes the first as module runs only and the second as readings that bind the maker. W/7020/FINAL.md and W/7037/FINAL.md: not read. Read whole: W/7028/FINAL.md, W/7025/FINAL.md, W/7024/FINAL.md, W/7052/FINAL.md, V, D, the spec and the two citing specs.
- **DECISIONS.md:** I read lines 14, 18, 20, 46, 52, 54, 60 and 92-175, which hold the entries the brief names. Nothing else.
- **The A43 file:** read in part, items 4, 5, 16 and 23 and the lines my search printed beside them. A44: read whole.
- **Current main beyond MN:** read through objects already in H; never fetched.

## Gate waits

None. GATE-ACTIVE was absent at each check: 01:19:43Z, 01:23:38Z, 01:30:16Z, 01:30:45Z and 01:30:55Z (before T and the probe), 01:36:15Z, and before each instrument run (see Commands). Total 0 minutes, so my stops are unchanged. The oracle count printed `0` at 01:30:55Z. No container was created, and no module was run.

## Commands and results (home paths redacted; H, T, WT7028 and W as named above)

Each line gives the command and its verbatim result line or lines. Times come from `date -u` stamps taken at the steps shown.
- 01:17:51Z `shasum -a 256 W/7061/BRIEF.md` → `8180854b0cd247e3d559f9309bf7001620ac950d91b9ea0a9977e86a61368226`, equal to the task’s figure.
- STARTED written by the brief’s own command; `cat` → `2026-11-03T01:17:51.898048+00:00`.
- 01:18:03Z `git -C "$H" rev-parse refs/heads/claude/rulings-record-a42-7028` → `0425d03853b0f0472635645d559519f746e45e30`, `rc=0`; `git -C "$H" ls-remote origin refs/heads/main` → `39432d8cf3698e2c5c53c455cf8a6389da70b460	refs/heads/main`, `rc=0`.
- `git -C "$H" cat-file -t 39432d8cf…` → `commit`, `rc=0`; then the thirteen pins (section "Names, subject, main and pins"), each equal.
- `git -C "$H" log --format='%H %P %s' MN..39432d8cf` → two rows, `7849c9f91…` (parent MN) and `39432d8cf…` (parent `7849c9f91…`), the records parts 1 and 2 of LANDING-FOLLOWUP-1 (#349, #350); subjects not reproduced. `merge-base --is-ancestor MN 39432d8cf` → `anc rc=0`.
- `git -C "$H" diff --name-status MN 39432d8cf` → 13 `A` rows under evidence/doors/landing-followup-1-2026-11-03/ and evidence/makers/landing-followup-1-2026-11-03/, and `M	session/HANDOFF_LOG.md`, `rc=0`.
- `git -C "$H" rev-parse --short=12 <rev>:<path>` for the five engine and checker files at M, MN and 39432d8cf → `tools/landing/checks.py M=779d31cf0b65 MN=7f7e2bfabbcf NEW=7f7e2bfabbcf`; `tools/landing/manifest.py M=785975088f2e MN=2a4e6dfd84cd NEW=2a4e6dfd84cd`; `tools/landing/texts.py M=fb5e85fcd671 MN=c8e3d763cf5a NEW=c8e3d763cf5a`; `evals/check_landing.py M=4f6e7c3047bc MN=4f6e7c3047bc NEW=4f6e7c3047bc`; `evals/check_pins.py M=6dcf45a51028 MN=6dcf45a51028 NEW=6dcf45a51028`.
- `git -C "$H" show <head>:exchange/RULINGS_2026-10-29.md` (read with line numbers; 115 lines); `git -C "$H" diff R1 <head> -- exchange/RULINGS_2026-10-29.md` → four one-line hunks at :3, :55, :96 and :115, `rc=0`; `git -C "$H" diff --stat M <head>` → `1 file changed, 115 insertions(+)`; `git -C "$H" rev-parse <head>^ R1^` → `029dfb7f175f6b45dd6539b794fff385b06fb052`, `964299d78c11338a511fc40f236834f342b7ef0b`.
- V and D read whole with line numbers (`cat -n`); the spec and the two citing specs printed whole by a Python reader.
- Reads at M, never quoted here: exchange/RULINGS_2026-09-24.md:78-118 (ruling 64); exchange/RULINGS_2026-09-08.md:370-420 (ruling 10); exchange/RULINGS_2026-10-16.md:1-70 (rulings 294-310, with 298 and 305); exchange/RULINGS_2026-10-13.md:49-62; exchange/RULINGS_2026-10-11.md:29-32; exchange/RULINGS_2026-10-14.md:33-36; exchange/RULINGS_2026-09-25.md:8-14 (ruling 101).
- 01:25:17Z `python3 -I W/7061/scripts/tally_7061.py W/7061/FINAL.md` → the five lines quoted in 1.3.
- `git -C "$H" grep -l -e RULINGS_ -e rulings_at <rev> -- '*.py' ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'` at M and at MN → 20 paths each, `rc=0` (item 3’s table).
- `git -C "$H" diff --name-status M MN` → 17 paths (four added evidence files and the LF1 manifest; exchange/CHECKER_CHANGES.md, fix_plan.md, test_landing_engine.py, session/HANDOFF_LOG.md and seven tools/landing files modified), `rc=0`; `git -C "$H" diff M MN -- <engine files>` → in checks.py two comment lines (:253, :275), in manifest.py one comment line (:120); the other changes are listed in item 3.
- `python3 -I -B W/7061/scripts/readers_7061.py "$H" <rev>` at M and at MN → `M rc=0`, `MN rc=0`; `diff` of the two outputs → `diff rc=1`, differing only in test_landing_engine.py’s line numbers, the comment rows at checks.py:253 and :275 and manifest.py:120, and texts.py’s :269 → :310 with a comment at :294.
- Reads at M and MN with `git show` and `sed`: checks.py:230-310 and :363-390; manifest.py:176-260; facts.py:155-166; texts.py:15-22 and :265-272 (M), :290-313 (MN); check_landing.py:134-146, :503-520 and :580-616; check_pins.py:62-80 and :158-168.
- `git -C "$H" grep -l -e RULINGS_ -e rulings_at <rev> -- '*.sh' '*.yml' '*.yaml' '*.js' '*.ts' '*.toml'` (walled paths excluded) → door.yml, two evidence/briefs scripts, session/STATE.toml and the landing manifests (MN adds landing-followup-1.toml), `rc=0`; `git grep -n` of door.yml → `:30`, a comment.
- `git -C "$H" grep -n -i -E 'duplicate|twice|already head|heads ruling|numbering|next free|highest' MN -- tools/landing evals/check_landing.py` → five rows, none a refusal of a duplicate ruling number (the hits are a register heading, migration keys, rule 36’s own refusal at checks.py:274 and a provisional-settings check); `rc=0`.
- `python3 -I -B W/7061/scripts/heads_7061.py "$H" M MN 39432d8cf <head>` → `exit=0`; `029dfb7f1 rulings files 17 highest heading-form number 314 | numbered 315 or more: none`; `9a23214bf rulings files 17 highest heading-form number 314 | numbered 315 or more: none`; `39432d8cf rulings files 17 highest heading-form number 314 | numbered 315 or more: none`; `0425d0385 rulings files 18 highest heading-form number 324 | numbered 315 or more:` the ten heading lines :5, :23, :33, :41, :49, :57, :63, :69, :82 and :90 numbered 315 to 324.
- 01:30:45Z `git -C "$H" worktree add --detach T 0425d0385…` → `Preparing worktree (detached HEAD 0425d0385)`, `HEAD is now at 0425d0385 …` (subject not reproduced), `pipestatus=0 0`; `git -C T rev-parse HEAD` → the head; `git -C T status --porcelain` → nothing, `st=0`.
- 01:30:55Z the test rule’s oracle count → `0`; `ls W/STREAMS/GATE-ACTIVE` → `No such file or directory`; `PYTHONDONTWRITEBYTECODE=1 python3 -I -B W/7061/scripts/probe_7061.py T "$H" > W/7061/screen/probe.txt 2>&1` → `exit=0` (output in item 3).
- `git -C T status --porcelain --untracked-files=all` → nothing, `st=0`; with `--ignored` → `ignored/untracked lines 0`.
- exchange/THE_HANDOFF.md at M: §8’s opening and its curated index §8.8 read (slip 5).
- DECISIONS.md: lines 14, 18, 20, 46, 52, 54, 60 and 92-175 printed; A43: items 4, 5, 16 and 23 printed by a Python search; A44 printed whole.
- 01:36:06Z clean-up of T: `git -C T status --porcelain --untracked-files=no` → nothing, `st=0`; `all-status-lines 0` (`pipestatus=0 0`); `git -C "$H" worktree remove --force T` → `rm rc=0`; `ls -d T` → `No such file or directory`; `git -C "$H" worktree list --porcelain` → `door-7061 entries 0` (`pipestatus=0 0`).
- 01:36:15Z end reads: `git -C "$H" rev-parse refs/heads/claude/rulings-record-a42-7028` → `0425d03853b0f0472635645d559519f746e45e30`, `rc=0`; `git -C "$H" ls-remote origin refs/heads/main` → `39432d8cf3698e2c5c53c455cf8a6389da70b460	refs/heads/main`, `rc=0` (unchanged since my start); `git -C WT7028 rev-parse HEAD` → `0425d03853b0f0472635645d559519f746e45e30`; `git -C WT7028 status --porcelain` → nothing, `st=0`; GATE-ACTIVE absent.

## Slips, disclosed

1. About 01:21Z one read-only call separated two reads with an `echo` of a string that began with `=`, which the brief forbids. zsh stopped the call with `(eval):1: ===== not found` after the first read had printed. I made the second read in its own call. Nothing was written.
2. About 01:23Z I fed a three-line Python test to the interpreter through a shell here-document. It printed one word and wrote no file. Every file I wrote afterwards was written by `python3 -I -c` with the text held in Python.
3. My first edit of FINAL.md re-wrote my own draft in place (`open(…, "w")`). Later edits went through a temporary file and `os.replace`, as my standing practice requires.
4. Reading the admitted sources whole put lines of V, D, rulings files, DECISIONS.md and A43 on my terminal. Some DECISIONS and A43 lines name the founder’s accounts by address. None of it was written to any file of mine, and this report names no account except as the fleet’s or the other.
5. My standing instruction is to read exchange/THE_HANDOFF.md §8 before writing any record or command chain. I read its opening and its curated index (§8.8) at about 01:33Z, after my command chains had begun; the brief’s admitted list does not name that file. My first Python call to find §8 failed with `IndexError`, because it looked for the wrong heading pattern; it was read-only.
6. `git worktree add` printed the first 60 characters of the head’s commit subject to my terminal. They are not copied here.
7. The part files for this report (FINAL.md.part0, .item1, .part2, .part3) were written beside FINAL.md in W/7061/, not in W/7061/scratch, and were deleted by the same Python call that assembled this file (`os.remove`, then a directory listing that no longer showed them).
8. To re-word my draft after its first screen (NEW 26), my drafting aid W/7061/scripts/locate_7061.py printed, to my terminal only, the runs of my own sentences that coincided with corpus text (D, A43 and rulings files at the head), so I could re-word them. None was written to any file, and each was re-worded.

## Screen of this report

Each run is `python3 -I -B W/6509/scripts/r241_6509.py "$H" 0425d03853b0f0472635645d559519f746e45e30 --textfile W/7061/FINAL.md --json W/7061/screen/<name>.json`, with its text output in the matching .txt file. `ls W/STREAMS/GATE-ACTIVE` printed `No such file or directory` before each run. Every run’s first line: `corpus: rulings blobs 18 founder files 14 normalized chars 1389738 distinct windows 1314544`.
- 01:39:22Z, final-draft1: `FAILING HITS: 33 | by class: {'NEW': 26, 'PRIOR': 7} | T1 0 T2 33 | messages 0 | peak RSS bytes 420724736 | seconds 4.5`. Each NEW row was re-worded in my own words. By the corpus files the rows name: 19 coincided with D (one of them also with a main rulings file), two with the A43 file, and five with main rulings files alone (those dated 2026-09-24, 2026-09-30 and 2026-10-16).
- 01:42:09Z, final-draft2: `FAILING HITS: 9 | by class: {'NEW': 1, 'PRIOR': 8} | T1 0 T2 9 | messages 0 | peak RSS bytes 468500480 | seconds 3.9`. One run in row C01 was re-worded.
- 01:42:34Z, final-draft3: `FAILING HITS: 8 | by class: {'PRIOR': 8} | T1 0 T2 8 | messages 0 | peak RSS bytes 424198144 | seconds 4.0`, so NEW 0.
- 01:44:05Z, final-pre (this file with every section filled, before this line was written): `FAILING HITS: 8 | by class: {'PRIOR': 8} | T1 0 T2 8 | messages 0 | peak RSS bytes 440467456 | seconds 3.9`, so **NEW 0**.

Every PRIOR row is text already on main, never blocking: Markdown table header rules and short runs of common wording, which the instrument finds in the main rulings files dated 2026-09-24, 2026-09-30, 2026-10-14 and 2026-10-17 and in exchange/PRESUMED_RULINGS.md. The closed file is screened once more into W/7061/screen/final.json, and that run’s result line is COMPLETION.json’s `final_screen`.

Lines of this file holding a home or temporary path prefix (the macOS users root, a tilde followed by a slash, or the private root): 0, counted by Python on the closed file before its last screen.

SAFE
