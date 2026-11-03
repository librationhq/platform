*Saved verbatim from the report of door 6583 on EM-1-J6; nothing below this line is added or removed.*

#6583 — ordinary door, full scope: the EM-1+J6 stack at ce5dbacc9 (item em1-j6-cure, round 2, door pass 2)

Worker 6583, ordinary vantage, against main `7d9185ace`. Started 2026-10-27T23:31:32Z (W/6583/STARTED). Every time below comes from `date -u` or from a run's own record. Paths: H is the hand's checkout, T is my detached worktree at the head, W is the campaign folder; home paths are written `<HOME>`. I built none of this stack and judged no earlier round of it. I did not sign anything (see item 6).

## Subject and preconditions

- The head ref: `git -C "$H" rev-parse refs/heads/claude/em1-j6-r241-6572` printed `ce5dbacc9c72d94ba818e30720df6f16c718473c` (23:31:39Z).
- Main: `git -C "$H" ls-remote origin refs/heads/main` printed `7d9185acef112b0da5b3123350f9de6e9428066c refs/heads/main` (23:31:39Z). The end-of-run reading is in the section "Close".
- GATE-ACTIVE was absent; the oracle count `ps … run_evals|statespec_shards` printed `0`; the unittest count printed `1` before my W-J6-1 runs (ceiling 12). I never waited.
- T: `git -C "$H" worktree add --detach <HOME>/Work/libration-worktrees/door-6583 ce5dbacc9…`. Its tree is `9995130d50f162a9cc316cadc6cf4f0b1d2d11e2`. I created no S worktree because I ran no sabotage probe.
- Stats, re-measured because my judgment rests on them. `git diff --shortstat 7d9185ace ce5dbacc9` (with the wall exclusions) printed ` 17 files changed, 3869 insertions(+), 60 deletions(-)`. `git diff --stat 561c7cec8 ce5dbacc9` printed `24 files changed, 87 insertions(+), 3141 deletions(-)`: the 13 deletions and the 11 modified paths, each with the counts the brief gives.

## Item 1 — the cure, judged first

### 1(a) E3b, line 9 and the sentence it belongs to (`git log -1 --format=%B a6c75414a`, lines 8-13)

I read door 5192's round-1 report at line 54 and its round-2 report at lines 1-10 and 78-84, plus the last line. I read door 5193's round-2 report at lines 1-12, 25-35 and the last line. All three were read through `git -C "$H" show HEAD:exchange/session-2026-10-11-claude/journeys/…`, in my terminal only. I copied no line of them.

| clause (first words) | branch at head | branch as pushed | main after squash | evidence | class |
|---|---|---|---|---|---|
| the re-cut note's clause "no door has signed" is not true as written | TRUE | TRUE | never enters main (squash) | 5192 r1:54 is a signature over the journey-1 file at the digest | true |
| door 5192 signed journey 1 at the 64-hex digest | TRUE | TRUE | n/a | 5192 r1:54 and r2:81-83 name `242f9825…2947` whole. This equals my `shasum -a 256` of the head's journey file (item 6) | true |
| (ruling 123) for condition 1 | TRUE | TRUE | n/a | 5192 r1:54 names ruling 123's condition 1. The first digit run on main's `exchange/RULINGS_2026-09-30.md:15` is `123` (my scripts/rtok.py) | true |
| solely on base f97e1c88b | TRUE | TRUE | n/a | 5192 r1:54 limits it to that base, tip and composition. r2:7 names base `f97e1c88b4b3…`, tip `dc0adf8ee…` and the frozen tree | true |
| door 5193 round 2 gave a written NO to ruling 123's second-door question | TRUE as read | TRUE | n/a | 5193 r2:10 is its ruling-123 question answered NO. Main's ruling lines 17-18 carry a second-door clause (I tested a keyword boolean, never the text) | true |
| on the same composition | TRUE | TRUE | n/a | 5193 r2:25-27 give the same base, tip and frozen tree as 5192 r2:7 | true |
| neither scope extends to 7d9185ace | TRUE | TRUE | n/a | both scope statements name `f97e1c88b` only | true |
| conditions 1 and 2 on this base are owed at the signing door | TRUE at the head | TRUE until a signing door signs | n/a | Every record I read agrees. I cannot prove that no signature exists anywhere | true (volatile) |

Message line 15 holds a PRIOR row. Its clause restates door 5079's round-4 A1, the two corrections to the round-5 note's lines, and cites ruling 292 by reference. That is true of the register lines it describes (2439-2440 onward). Line 9 is new in this round. It now carries the digest whole. The facts are unchanged from the line it replaced (who, what digest, which ruling and condition), and it is TRUE.

### 1(b) Register line 2435 at the head

| fact or citation (6572 R1-R6) | kept? | evidence |
|---|---|---|
| door 5192, round 1, signs journey 1 at the whole digest | yes | :2435 and the r1 report at line 54 |
| ruling 123, `RULINGS_2026-09-30.md:15-17` | yes | the token at :15 is `123` |
| solely on base `f97e1c88b`, frozen tip `dc0adf8ee`, that composition, citing r1:54 | yes | as written |
| round 2 gives that scope at r2:7 | yes, and the tree is now named by that line | r2:7 holds the tree id, the base and the tip |
| affirms the signature at `:81` | yes, **and TRUE**: r2:81 is the sentence affirming the ordinary ruling-123 signature over the journey-1 file, and r2:83 is the digest | read whole in my terminal. 6572's count read that found no SAFE on that line says nothing either way; the affirmation is in words |
| ends SAFE | yes, TRUE | the r2 report's last line is the word SAFE |

The removed 40-hex id names no object here. `git -C "$H" cat-file -t fce046d0a14b…` printed `fatal: git cat-file: could not get object info`, exit `128`. `git rev-list --all --objects | grep -c '^fce046d0a'` printed `0` (evidence/fce046d0a_revlist.txt). The new wording drops nothing true.

The two REC reports that 2435-2436 cite are not on main. `git cat-file -t 7d9185ace:exchange/session-2026-10-11-claude/journeys/DOOR-EM1-ordinary-5192.md` printed `fatal: path … exists on disk, but not in '7d9185ace'`, and so did the r2 and 5193 r2 reports. Line 2433 says in its own words where they are (the hand's checkout), and line 3036 says that J6's reports land through the records lane. Door 6424's B2 was a draft entry citing `W/` paths with no disclosure, plus a revert that fails on a fresh clone. Here the folder `exchange/session-2026-10-11-claude/` exists on main (its STATE file is a blob at `7d9185ace`), the text states where the reports are, and this text was carried from a doored entry. I class it as advisory (A5).

### 1(c) X1b, the removal

- The files: `git ls-tree -r -l 561c7cec8 -- evidence/doors/em1-texted-end-2026-10-01 evidence/makers/em1-texted-end-2026-10-01 | awk` printed `13 283152`. That is six under the doors folder and seven under the makers folder. Eleven are door, maker and plan reports, and two are READMEs. This matches X1b's message and the note's bullet 1.
- Readers at the head: `git grep -n -I -E '<folder names and the 13 basenames>' ce5dbacc9 -- . <wall exclusions>` found the register's lines 2202, 2220, 2221, 2224, 2227, 2231, 2247, 2248, 2250, 2253, 2254, 2274, 2277 and 2278, plus the note's 3053. It also found four `exchange/` text files that are main's own and unchanged (DOCKET-2026-09-26.md:1035, :1096, :1128, :1149; HANDOFF-2026-10-01-usage-limit-stop.md:105; PRESUMED_RULINGS.md:1909). Each of those names a unit, not a path (`git grep -o` at `7d9185ace` printed the same six hits), and the folders were never on main (`git ls-tree … 7d9185ace | grep -c em1-texted` printed `0`).
- No test, tool, eval, statespec file, stranger contract, map or CI workflow reads either folder or any of the 13 names. The only readers are record prose, and the note names exactly the 14 citing lines my grep found.
- I read the 13 not-carried reasons (W/6572/evidence/not-carried-rows.md) as text for the manifest. Each one says, in the maker's words, which file leaves and why, and none claims a reader. I did not re-screen that file (6575 check 8 lists its one PRIOR row).

### 1(d) X2b's 74 lines

I re-counted the per-path figures from the diff's hunk headers: register 25, settings 4, console_api 7, holds 3, test_human_act_actor 1, test_overlay_release 14, handoff 1, release 6, Holds.test.tsx 2, Holds.tsx 10 and the map 1, which makes 74. The note's list of re-worded lines (18 register lines plus 7 renumber-only lines, which makes 25) matches the hunks. 6575 check 3 established that no code token changed except the `describe` title.

| path:line | kind | what it claims (described) | verdict | facts kept |
|---|---|---|---|---|
| console_api.py:154-155 | module docstring (route list) | contact-attempted is EM-1's act of ruling 126: a named human logs their own try to reach a texter | TRUE of EM-1's entry. It is narrower than J6's widening, exactly as the old line was | yes |
| console_api.py:1029-1030 | comment | a texted report has no deflection, so a named person's own logged attempt moves it | TRUE (release.py:215-280) | yes |
| console_api.py:1157-1158, :1161 | route docstring (OpenAPI) | a named human logs their own try, which moves engaged to contact_attempted and seals human_recorded; the confirmation follows | TRUE (release.py:276-292). The J6 paragraph at :1187-1192 still corrects the 409 list | yes |
| holds.py:267 | field comment | sms_only's overlay moves on a named person's logged attempt | TRUE | yes |
| holds.py:284 | field comment | unrendered_web: a web report whose page sent no render confirmation | TRUE (`web_unrendered`, release.py:169-181) | yes |
| holds.py:289; handoff.py:891; release.py:140; Holds.tsx:183, :497; test_overlay_release.py:1188, :1347 | renumber | PS-108 is this setting | TRUE: settings :210 is the `UNRENDERED_MINUTES = 2` row | yes |
| release.py:32-34 | module docstring | the act moves engaged to contact_attempted as a person's own step, and confirm follows | TRUE | yes |
| release.py:187 (map :832) | def docstring line 1 | a named human logs their own try to reach a texter | TRUE of EM-1's act. J6's widening is the dated paragraph at :195-198 | yes |
| release.py:269 | struck quotation in a comment | presented in quote marks and strike marks as the earlier refusal text | **misleading**: the struck text is no longer the earlier text word for word, yet it keeps the quote marks. The note discloses this (3057), but a reader of the source does not see the note. See A3 | yes, disclosed |
| test_human_act_actor.py:167 | comment | the human-act census, where a named person logs their own attempt | TRUE | yes |
| test_overlay_release.py:242 | comment | person logs, person confirms | TRUE | yes |
| test_overlay_release.py:615 | test docstring line 1 (unittest prints it) | W-E28: the arm takes the oldest texters first | TRUE in substance (the order is by card age), but ambiguous: oldest cards, not oldest people. See A8 | yes |
| test_overlay_release.py:650-653 | comment | cites `RULINGS_2026-09-30.md:37` and describes what was built | TRUE: the first digit run on :37 is `126`, and the description matches the tests below | yes |
| test_overlay_release.py:792 | leg comment | L3: a named person logs an attempt | TRUE | yes |
| test_overlay_release.py:993-994 | comment | PII-1 ceiling | TRUE (main's pii.py carries PII-1, at :34 and :80) | yes |
| test_overlay_release.py:1160-1161 | comment | pass 1c takes and pages past the PROVISIONAL minutes (PS-108) | TRUE (handoff.py:909-919, :1602) | yes |
| test_overlay_release.py:1914 | test docstring | the row's sentence about a page that rendered after the attempt | TRUE: it now names the current product sentence at Holds.tsx:484 (the old one named a round-2 sentence) | yes |
| Holds.test.tsx:564 | describe title (the one token) | a texted emergency where a named person logs an attempt | TRUE of its tests. Only the literal changed (6575 check 3) | yes |
| Holds.test.tsx:752; Holds.tsx:482-483 | struck text, now described rather than quoted | the old sentence said the page had confirmed after the attempt | TRUE | yes |
| Holds.tsx:104, :107, :170, :178, :181, :398 | comments | DRAFT mark once; ruling 267 is the week's lock under 147; the attempt moves the overlay; render after attempt; no render confirmation; replaced by the shortest true sentence | TRUE as read against the code at :403-524 | yes |
| register 2230, 2242, 2255, 2257, 2272, 2342, 2348, 2356, 2395, 2396, 2435, 2454, 2455, 2645, 2655, 2728, 2761, 3043 | record prose | each one re-worded from the READY head's line | TRUE as read; 2342/2396 and 2645/2761 are accounted for by note bullet 5; 2435 is item 1(b) | yes |
| register 3009, 3011, 3012, 3013, 3015, 3016, 3032; settings 210, 212, 214, 218 | renumbering, 7 changed beyond the bare id swap (6575 A2) | round 12's renumber recorded as "the then-next id", read as PS-108 since 2026-10-27 | TRUE of the round each records. Note bullet 6 accounts for them in words: where a sentence would misstate its round's number, it was re-worded. Settings 218 no longer types round 12's PS-106. The note's 3058 holds that fact | yes, with 3058 |

### 1(e) The three new messages

| message, clause | branch at head | branch as pushed | main | evidence | class |
|---|---|---|---|---|---|
| X1b: 13 files, 283152 bytes, 6 + 7, READMEs included | TRUE | TRUE | never enters | the ls-tree count above | true |
| X1b: why (rulings 279, 287, 241; 10 of 13 hold 71 rows) | TRUE | TRUE | — | tokens 279 at `RULINGS_2026-10-14.md:9`, 287 at `:33` and 241 at `RULINGS_2026-10-11.md:29`; the 71 figure is 6575 check 8 | true |
| X2b: 74 lines in place; per-path kinds | TRUE | TRUE | — | my hunk count above | true |
| X2b: 51 rows plus 1 in the map | TRUE (6575 2(g)) | TRUE | — | carried measurement | true |
| X2b: the 2435 paragraph (cat-file 128; no rev-list object with the 9-character prefix; named by the report line; every other fact kept) | TRUE | TRUE (store-relative) | — | my measurements in 1(b) | true |
| X2b: renumbering, 27 occurrences on 20 lines | TRUE | TRUE | — | the note's list matches the hunks; `grep -c PS-108` gives register 10 lines and settings 4, plus 8 code lines | true |
| X2b: the proofs (AST, printer, one token, archmap) | TRUE (6575 checks 3 and 7) | TRUE | — | carried | true |
| X3b: 13 lines after 3049, ten bullets | TRUE | TRUE | — | 3050 blank, 3051 heading, 3052 blank, 3053-3062 ten bullets | true |
| X3b: the six old-to-new ids | TRUE | TRUE; the old ids resolve only in this store | — | they match the brief's table, and `git branch -r --contains` printed 0 for each old id | true |
| X3b: 27 revert lines, 5 and 22 | TRUE | TRUE | — | my list in 1(f) | true |
| each `Revert: git revert <this commit>` | TRUE | TRUE as an instruction. A landing-prep commit on top could make it conflict; not established | — | — | true |

None of these messages enters main's history (the engine squashes). Door 6445's A2 class applies to any inexactness.

### 1(f) The note, register 3050-3062

| bullet | branch | main after squash, with the engine's landing note after it | evidence | class |
|---|---|---|---|---|
| heading (types no entry number; ruling 286) | TRUE | TRUE. The engine's generated landing note (merge.py:74-75 at `92355cdb2`) numbers the entry after 3062 | token `286` at `RULINGS_2026-10-14.md:31` | true |
| Files left out, with reasons | TRUE | TRUE | 1(c) | true |
| 14 citing lines; 2202's sentence that the reports sit in the branch is untrue of this landing | TRUE | TRUE | my grep matches the 14 exactly; 2202 says the reports are carried in the branch | true |
| re-worded list and the 2435 sentence | TRUE | TRUE | 1(d) | true |
| the two proofs | TRUE | TRUE | 6575 check 3 | true |
| what the re-wording leaves (2342/2396, 2645/2761, the struck quotations) | TRUE | TRUE | read | true; see A3 |
| setting number and convention | TRUE | TRUE. Lines naming this setting as PS-104 or PS-106 mean PS-108. RP-1's own PS-106, landing first, is a different setting, and the bullet's words exclude it | settings :210 | true |
| rebuild sentence | TRUE of the register lines it names | TRUE | parents measured: `git log --format='%h %p'` | true. It does not reach the branch messages: see A2 |
| revert bullet: 27, 5 with no order, 22 orders (21 literal, 3047 in words) | TRUE | TRUE | `awk` over 2201-3049 lists 27 lines: 2223, 2224, 2225, 2232, 2251, 2257, 2281, 2338, 2377, 2390, 2429, 2431, 2445, 2458, 2656, 2710, 2716, 2773, 2836, 2880, 2926, 2951, 2978, 2999, 3023, 3038, 3047 | true |
| 2431's order clause names only branch commits | TRUE | — | the order names "this note's commit, then feeac099a". The unresolvable `c3284e34…` is a labelled sha256 prefix of journey 1's old digest, and `7d9185ace`/`a2eed0dfb` are named as base and merge base, outside the order | true |
| 3047 orders in words | TRUE | — | newest first: the addendum's commit, the one beneath, then the note's order | true |
| "the only revert path there" vs the engine's Reversal paragraph (`texts.py:470-480` at `92355cdb2`) | — | TRUE. The engine writes one reviewed reversal PR that reverses the coupled changes together, keeps the register entry and its landing note, and appends a dated reversal account. That is the same whole-unit path, and the same keep-the-lines rule, that 3047 states | read | true |
| line 3023's order not expected to apply cleanly | TRUE as an expectation stated as untested | TRUE | — | true |
| listings: 13 of 217 | TRUE (6575 check 10) | TRUE | carried | true |
| closing sentence | TRUE | TRUE | the stack moves no checker | true |

The revert-pattern hit at 3060 is a past-tense verb in the bullet ("the branches they were written on"). The sentence orders nothing, and it is TRUE.

### 1(g) Neighbours

- 2202-2278: each citing line is answered by note bullet 2, and none is falsified further.
- 2431-2438: 2434-2438 now cite the r2 report's line 7 for the tree. 2437's `242f9825…2947` is a labelled abbreviation of the whole digest on 2435, and it is TRUE.
- 2490, 2551, 2734 (6498 A2): unchanged by this cure. The listings say "verbatim" while the def is named by its label. The note does not mention them. Advisory, left (A9).
- 3016's convention now reads PS-108, and it is TRUE.
- 3027, 3033, 3038, 3044, 3046: they name the doored originals, as the rebuild bullet says. 3033's sentence that `2a20100d9` lies beneath J6's commits on this branch is untrue on the rebuilt branch. The rebuild bullet answers it.
- No comment or test names PS-106 outside the note: `grep -rn PS-106` over packages, web/src, the settings file, verifier and the map printed `0`. In the register, only line 3058 has it.

## Item 2 — the hex class and every id the stack lands

My own script tested every 7-64 hex token holding a digit and a letter on register 2201-3062 (488 tokens) with `cat-file -t`, skipping whole 64-hex tokens. 11 do not resolve: 2240 (two), 2247, 2248 (two), 2253 (two), 2292, 2431, 2437 and 2726. I read the context in my terminal, and **every one is a labelled sha256 value or prefix (a file digest), not an object id**. Journey 1's old digests account for 2240, 2247, 2248, 2253, 2292 and 2431. 2437 abbreviates 2435's digest. 2253's `d36c4f9a02e9f5ad` is a digest measured by door 4802 over a hypothetical hunk. 2726's is the settings-prefix digest. `cat-file` is the wrong test for these, so none is a commit claim that names no object. 6575's four classes and its count of 19 stack-wide use another definition, and my result does not contradict them. E1's message line 19 has a 12-hex labelled prefix of the journey digest (branch only). The commit ids the addition names that resolve on origin only after a push (6498 A4): `git branch -r --contains` printed 0 for `feeac099a`, `e965c3fc1`, `2a20100d9`, `7533defd5`, `671c451f5`, `561c7cec8`, `a6c75414a` and `ce5dbacc9`. Each was carried from a doored round, and 3046 says so with an "as last fetched" qualifier. **Class: advisory for root (A4), not a defect of landed text under 6424 B2**, because the text states where each id lives and orders nothing on main.

## Item 3 — EM-1 as code, at the head (my judgment, formed before reading any of 6498's sections on items 3-5; I read none of those sections)

| path:line | behaviour or claim | verdict | evidence |
|---|---|---|---|
| release.py:121-136 `sms_only` | true iff at least one report and every report is `member_sms` | TRUE | the SQL as read |
| release.py:199-204 | a nameless actor or empty reason raises ValueError. At the route the actor is the guard's handle, and an empty reason is answered 422 by the belt at console_api.py:1195-1196 before any connection | TRUE | read |
| release.py:209-214 | tenant-scoped `FOR UPDATE`; a card of another campus raises LookupError, mapped to 404 (console_api.py:1213-1214) | TRUE, matching the docstring's 404 | read |
| release.py:253-258 | a hold that is not live raises ValueError, mapped to 409 (console_api.py:1215-1216), naming the state | TRUE | read |
| release.py:276-292 | the first attempt moves engaged to contact_attempted; every attempt seals human_recorded with a declared human actor | TRUE | read; fold.py's amended set at :146-154 quarantines an undeclared one, and the machine writers declare `system_job` (api/app.py:516, :559; 0127 :333) |
| release.py:54-110 `confirm_handoff` | moves only from contact_attempted; its refusal text names both attempt kinds | TRUE | read |
| handoff.py:930-938 and loop :1604, pass 1d | engaged, no report, an `uncovered_claim` appeal, no episode, tenant-scoped; once per obligation (NOT EXISTS episode) | TRUE | read |
| W-E/W-I witnesses (test_overlay_release.py:884-998) | I1-I7 through `POST …/contact-attempted`; I4/I4b assert 422 and no echo | TRUE through the production route; for the privacy leg see A1 | read |
| EM-1's product sentences (console_api :154-155, :1029-1030, :1154-1185; release :32-45, :83-93, :187-198; handoff :842-876; fold :37-50; holds :265-269) | as described | TRUE as read | — |

## Item 4 — J6 as code, at the head

| path:line | behaviour or claim | verdict | evidence |
|---|---|---|---|
| handoff.py:909-919, loop :1602 | engaged, aged by `created_at <= clock_timestamp() - UNRENDERED_MINUTES`, holding a `member_web` report, with no staged `contact_attempted` (any surface) and no member_web `deflection_sealed`, no episode, tenant-scoped, LIMIT batch | TRUE to the comment at :888-904. A confirmed card is excluded: a render moves the overlay or stages the seal | read |
| release.py:152-182 `web_unrendered`, gate :215-217, :263-275 | admits a card holding a member_web report with no member_web contact and no seal. Past the clock it is admitted; younger, it gets 409 with the opening moment | TRUE to its docstring. A card that mixes web and SMS passes (6499 A1): the docstring says "holding a `member_web` report", the refusal says "a web report whose page never confirmed", and handoff.py:899-900 says plainly that mixed cards are taken. So it is what J6 says. Whether it is wider than ruling 246's grant (`RULINGS_2026-10-11.md:49`, token `246`) is the bypass door's question | read |
| escalation.py:114-126, :328-397 | a claimed manual episode on a live card escalates when `now() - greatest(claim, latest of the first three human_recorded attempts after it) > 2 min`. A render is excluded by `variant = 'human_recorded'`; a re-claim restarts it; the fourth attempt does not restart the cadence; dedup is per attempt count | TRUE to the comments; ruling 189's token is `189` at `RULINGS_2026-09-30.md:428`. `now` is the database clock throughout (`del now` at :154) | read |
| holds.py:340-366 `read_holds` | `attempt_open = texted or (web and web[1])`, the act's own gate minus liveness | TRUE | read |
| Holds.tsx:419-524 `OverlayRow`, `attemptable` :427 | for each live state the row says either what a human must do or that nothing can be recorded for that channel. No branch tells an operator that a live card is handled | TRUE as read. One shape is documented as a ceiling: a web card sealed before M5a reads "no attempt can be recorded here for this channel" (settings :214) | read |
| W-J6-1 (test_overlay_release.py:1252-1374) | every leg goes through real routes; leg 10 is the stranger's export | TRUE. Legs 5-6 depend on the young card staying under 120 s old; my three runs took about 20 s each | item 11 |
| member-facing words | none added; the stack's new sentences are operator words, marked DRAFT where unseated | — | release.py:223, :261; Holds.tsx:401 |

4(f), P-PRIV, by reading. I found one witness that claims a privacy property: test_overlay_release.py:959-963 (I4, I4b-live and I4b; docstring :886-890 says the refusal holds the number "never echoed"). Gaps, measured against the decision's construction rules: (1) the 422 detail is deterministic but not pinned whole; (3) the no-echo scan checks only the seeded form, not the digit-only form or the other forms pii.py recognises; (4) there is no scope sentence. The product is correct: console_api.py:1199-1205 builds the detail from the guard's kinds only. The decision as recorded (W/STREAMS/DECISIONS.md, the 05:26Z entry) is addressed to stream-P journey witnesses, while the brief reads it as binding every witness. See A1.

## Item 5 — the seams

- Passes 1c and 1d are disjoint by SQL: 1c needs `EXISTS member_web report` (handoff.py:912-913), and 1d needs `NOT EXISTS any report` (:932-933). Pass 1b needs every report SMS (:881-884). So the comment at :926-927 is TRUE.
- A card with both an SMS and a web report is not taken by 1b, is taken by 1c if aged and unrendered, and is admitted by the act. If its page rendered, the overlay moved and pass 1 takes it.
- A web card in an appeal has reports, so 1c governs it. A bare appeal card falls to 1d.
- A web card sealed before M5a meets none of the passes, by design. This is documented as EM-1's base behaviour (settings :214), a carried ceiling.
- The act is the same for texted and web cards (same seal, same confirm). It differs only by the web clock and by the end of attempts after a render, which matches the rulings as the code cites them.

## Item 6 — journey 1 and ruling 123's record

- `git show ce5dbacc9:packages/spine/tests/test_journey_1_member_reports.py | shasum -a 256` printed `242f9825a3b384fc6f00c293b9fd6394153fab41b4d550e2638077dd2b512947  -`. `tools/stranger_sources.json:17` binds that digest (the diff from main is the one line `8af2dbf8…` → `242f9825…`).
- `git diff --stat 561c7cec8 ce5dbacc9` on both paths printed nothing (blob-equal to the READY head).
- `check_source(root=pathlib.Path(T))` returned a dict that begins `{'reviewed_base': 'ac26388c7d…', 'required_ids': [...journey 1…, journey 2…` and raised nothing.
- My reading of the bullet at :125-149: it drops the old word that made the web render the sole mover; it says a texted card reaches an end state only through a person's sealed attempt and the release after it; it says this test does not drive that attempt. All three hold at the head. J6 adds a third mover that the bullet does not name, and the bullet does not say its list is complete. Lines :161-162 list a held-back web report among cases this test leaves undriven, and make no claim about it.
- Register :2431-2438 and E3b's lines 9-13 state the signing history and what is owed truly, on the branch. On main after the squash, the register lines read as the dated record, and the messages never enter main.
- **For the signing door, as evidence only: I judge the journey-1 file at `242f9825…2947` accurate for this stack. This report is not a signature, and it supplies neither of ruling 123's two conditions on this base.**

## Item 7 — the register addition at full scope (2201-3062)

I did not read the 862 lines whole. I read them by targeted passes: lines 2202, 2429-2440, 3005-3062 whole; every revert line; every line holding a door-signed or owed phrase (scripts in my terminal, listed by line); every heading starting `## `; and every hex token. That disclosure is under "Could not verify".

| item | finding | class |
|---|---|---|
| the entry heading and the engine | entry numbers in the addition: 32a, 32b, 32c, 32 (`grep -n '^#'` at 2204, 2235, 2260, 2447). merge.py:63-75 sees one number, `32`, and appends its landing note | true |
| revert orders | 22 orders over branch commits; on main the engine's Reversal paragraph governs, as note bullet 8 says | true (1(f)) |
| door-read and owed sentences (6416 B1 class) | each sits in a dated note and is answered by a later one (2434 answers 2431, and the notes from 2655 on answer the earlier owed lines). 2438's "owed at the signing door" stays volatile until signed | advisory A6 |
| typed counts | console_api's THIRTY-ONE route-decorator lines: `grep -c '^@router.post('` printed `30` at main and `31` at the head. The PS-108 counts and the 27-revert count are measured above | true |
| PS-108 lines vs the settings row | settings :210 is PS-108 with value 2 | true |
| private unit numbers | 11 standalone groups in the 6300-6999 range: register 2431 (2), 2433 (2), 3025 (2), 3027 (2), 3041 (2), console_api.py:123 (1). Each is a maker attribution or a branch name, the same convention main's register already uses for 4xxx and 5xxx makers. None cites a `W/` path | advisory A7 |
| ruling 64 | no checker, gate, pin or build file changes (6575 check 2(h)); fold.py's set change is a product seal rule, recorded in entry 32a | none owed |

## Item 8 — the eleven messages

I read all eleven with `git log --format=%B 7d9185ace..ce5dbacc9`.

- E1: line 19's token is a 12-hex labelled prefix of the digest. Its 25 and 5 path counts overlap: 25 have identical change lines, including two of the five conflicted paths (W/6340/FINAL.md line 21), so the counts are consistent. TRUE.
- E2: TRUE.
- E3b: see 1(a); the clause on line 15 is TRUE.
- **J1b**: its first line names `2a20100d9` as the base; its actual parent here is `a6c75414a`.
- **J2b** says it sits on `7533defd5`. Its parent is `9fa6b0d1e`.
- **J3b's revert order** names `671c451f5` and `7533defd5`. `git merge-base --is-ancestor <c> ce5dbacc9` printed `1` for each, and neither is on origin.
- These three are byte-carried from the READY head, where each was TRUE. The rebuild (item note (3), a binding decision) made them inexact. X3b's six-id map is the disclosure. See A2.
- J1b's method sentence (6487 A1) is left as it was, branch only.
- J4b's sentence about PS-106's cells (6498 A3, 6499 A6) is carried byte for byte and left as it was.
- J5b: TRUE of its own diff.

## Item 9 — what the stack makes false around it

| path:line (head tree) | what it says | verdict | class and cure |
|---|---|---|---|
| exchange/CAPABILITY_LEDGER.md:227 (main's, untouched) | the J-1.distress row says an SMS tripwire card can reach no terminal by any lawful path | FALSE once EM-1 lands (release.py:185-292) | advisory A10; records work owed |
| test_governed_handoff.py:3485-3491 (C-W3) | an engaged web card that is never rendered gets no episode | incomplete: true only under the clock (6498 A6) | advisory, left |
| verifier/EXPORT_FORMAT.md:588 heading | a human-recorded attempt is placed under a heading about a texted report | narrower than the export: W-J6-1's leg 10 exports one on a web card. The body at :590-593 is TRUE | advisory A11 (6488 A4) |
| packages/spine/store/fold.py:37-50, :146-154 | contact_attempted joins the declared-actor set; machine writers declare `system_job` | TRUE | — |
| test_console_panel_sentences.py:202-216 | the eight seated sentences are exempt; cites the session's STATE file | TRUE; that file is on main (blob at `7d9185ace`) | — |

## Item 10 — ruling 241 and the walls on all the stack's text

I read the three messages and the cure's 74 lines myself. Beyond 6575's screen, I found no founder's words, no ruling text and no `W/` path. Of the three lines 6498 A1 named, I measured the longest shared word run with ruling 246's lines 49-60 without printing either text (scripts in the terminal): test_overlay_release.py:1158-1166 shares 4 words, settings :206 shares 2, release.py:38-45 shares 5. Each describes what was built and cites the ruling by line. Whether any of them is a close semantic paraphrase I cannot judge without reading the ruling text, so it is listed under "Could not verify". Private pointers: item 7's 11 unit numbers. Unreachable commits: item 2.

## Item 11 — the timing class, measured

- `npm --prefix T/web ci` logged `added 167 packages, and audited 168 packages in 6s`. Its exit code was not captured separately (slip 2).
- I ran `npx vitest run src/console/Holds.test.tsx` in T/web 30 times (scripts/vitest30.py; evidence/vitest30.json). **All 30 printed `49 passed (49)` and exited 0, with no FAIL line.** Run 1 began at 23:32:59Z and run 30 at 23:39:36Z. The table (also in evidence/vitest30_table.md):

| run | start (UTC) | Tests line | exit |
|---|---|---|---|
| 1 | 23:32:59 | 49 passed (49) | 0 |
| 2 | 23:33:14 | 49 passed (49) | 0 |
| 3 | 23:33:27 | 49 passed (49) | 0 |
| 4 | 23:33:41 | 49 passed (49) | 0 |
| 5 | 23:33:55 | 49 passed (49) | 0 |
| 6 | 23:34:08 | 49 passed (49) | 0 |
| 7 | 23:34:22 | 49 passed (49) | 0 |
| 8 | 23:34:35 | 49 passed (49) | 0 |
| 9 | 23:34:49 | 49 passed (49) | 0 |
| 10 | 23:35:02 | 49 passed (49) | 0 |
| 11 | 23:35:15 | 49 passed (49) | 0 |
| 12 | 23:35:29 | 49 passed (49) | 0 |
| 13 | 23:35:42 | 49 passed (49) | 0 |
| 14 | 23:35:56 | 49 passed (49) | 0 |
| 15 | 23:36:09 | 49 passed (49) | 0 |
| 16 | 23:36:23 | 49 passed (49) | 0 |
| 17 | 23:36:36 | 49 passed (49) | 0 |
| 18 | 23:36:50 | 49 passed (49) | 0 |
| 19 | 23:37:04 | 49 passed (49) | 0 |
| 20 | 23:37:17 | 49 passed (49) | 0 |
| 21 | 23:37:31 | 49 passed (49) | 0 |
| 22 | 23:37:45 | 49 passed (49) | 0 |
| 23 | 23:37:59 | 49 passed (49) | 0 |
| 24 | 23:38:13 | 49 passed (49) | 0 |
| 25 | 23:38:26 | 49 passed (49) | 0 |
| 26 | 23:38:40 | 49 passed (49) | 0 |
| 27 | 23:38:54 | 49 passed (49) | 0 |
| 28 | 23:39:08 | 49 passed (49) | 0 |
| 29 | 23:39:22 | 49 passed (49) | 0 |
| 30 | 23:39:36 | 49 passed (49) | 0 |

- W-J6-1 alone, three times, worker 6583 (scripts/wj61x3.py; evidence/wj61x3.json; it removed my own containers before and after):

| run | start | Ran line | result |
|---|---|---|---|
| 1 | 23:33:12Z | `Ran 1 test in 20.195s` | `OK` |
| 2 | 23:33:33Z | `Ran 1 test in 19.269s` | `OK` |
| 3 | 23:33:53Z | `Ran 1 test in 19.144s` | `OK` |

No red, so no environmental class applied.

## Item 12 — runs

The only runs were item 11's (the gate checks were above) and `check_source` (item 6). I ran no module suite: 6575 check 13 covers them, and my judgment needed no other run.

## Status of earlier advisories at this head

- 6575 A1: the refusal is gone, and nothing remains to cure. A2: left. Each line is true of its round, and the note's renumbering bullet accounts for it in words (1(d)). A3: as 6575 re-measured. A4: a reading; I used my own (1(f)). None is blocking.
- 6568 A1-A5: about R1's texts and the maker's report. Round 2 replaced R1's messages and E3' line. They are not blocking.
- 6498 A1: changed (1160-1161 were re-worded, and the shared runs are measured in item 10). A2: left (1(g), A9). A3: left (branch only). A4: left (A4 here). A5: left; I did not re-measure the per-beat cap. A6: left (item 9). None is blocking.
- 6499 A1: left; the code does what J6 says (item 4); the grant question belongs to the bypass door. A2, A3 and A5: left, not re-measured. A4: left; I read it, and the cadence restart is bounded at three (escalation.py LIMIT). A6: left. None is blocking.
- 6494 A1-A4: about the screen's method and lexers at the READY head. None changes at this head, and none is blocking.

## BLOCKING

**None.**

## Advisory

- **A1. A privacy claim in an EM-1 witness is built by enumeration** (test_overlay_release.py:959-963, docstring :886-890).
  - Its no-echo check tests one form of each seeded number. It does not pin the 422 detail whole, and it has no scope sentence. The product is correct (console_api.py:1199-1205 builds the detail from kinds).
  - Consequence: a regression that echoes the number in digit-only form would stay green.
  - Cure I would accept, in the test only: pin `dirty.json()["detail"]` whole to the expected string for each leg. Then scan `dirty.text` for each seeded number in its seeded form, its digit-only form and its `+1` form. Add one sentence saying that the claim covers the response body only.
  - If root reads its P-PRIV decision as binding this stream, this becomes a cure item.
- **A2. Three carried branch-message clauses became inexact through the rebuild.**
  - J1b's subject names `2a20100d9` as its base. J2b says it sits on `7533defd5`. J3b's revert names `671c451f5` and `7533defd5`, which are not ancestors of the head and are not on origin.
  - These messages never enter main. X3b's six-id map discloses the rebuild, and the identical-message rule is the item's binding note (3).
  - For root: one appended register line or a pushed-branch note that maps J1b-J3b's named ids to the rebuilt ones would close it.
- **A3. The struck quotation at release.py:268-270 keeps its quote marks, but it is no longer the earlier text word for word.** The note (3057) discloses this. A cure I would accept is a comment-only re-wording that drops the quote marks (as Holds.tsx:482-483 did).
- **A4. Five commit ids in the addition resolve in this store only until a push** (3046; `git branch -r --contains` printed 0). The text qualifies this with "as last fetched". This is for root's push.
- **A5. Register 2435-2436 cite REC reports that are not on main.** Line 2433 states where they are, and the reports are held from the records lane. This is advisory under 6424 B2's class because the text gives the location.
- **A6. Volatile owed-door sentences** (2202's sentence that no door has read the re-cut; 2438's "owed at the signing door"). These are dated history, each answered or bounded in the text. For root, the landing record should say who signed.
- **A7. Eleven private maker numbers (6300-6999) in landed text** (register 2431, 2433, 3025, 3027, 3041; console_api.py:123). They follow the register's existing attribution convention. None is a report pointer.
- **A8. test_overlay_release.py:615's printed first line says the oldest texters go first.** It means the oldest cards. A comment-only cure: "W-E28 — the arm takes the oldest cards first".
- **A9. The listings headed at register 2470 and 2733 say verbatim, but 2490, 2551 and 2734 name the def by its label** (6498 A2, left).
- **A10. exchange/CAPABILITY_LEDGER.md:227 becomes false when EM-1 lands** (an SMS card can now end lawfully). The stack does not touch it.
  - Records work owed. The cure text I would accept is a dated correction appended in the ledger's own form, saying that since this landing an SMS tripwire card ends by a named human's own recorded attempt and then the confirmation (ruling 126), and that a never-confirmed web card is taken by pass 1c and admits the same act past PS-108 (ruling 246).
- **A11. verifier/EXPORT_FORMAT.md:588 heads the `human_recorded` section as a texted report's record, yet J6 writes the same record on web cards** (W-J6-1 leg 10 exports one). The body is accurate. Cure I would accept, appended under that section in my own words: a dated line saying that since J6 (ruling 246, cited by its line) the record is also sealed for a web card that never sent a render confirmation, once PS-108's minutes have passed.

## Could not verify

- Whether 6498 A1's three lines closely paraphrase ruling 246's operative clause. I measured shared word runs only (4, 2, 5) and did not read the ruling's text.
- Whether each `Revert:` line applies cleanly on the branch as pushed with root's landing-prep commit on top (that commit does not exist yet).
- That no ruling-123 signature on base `7d9185ace` exists anywhere. I know only that none appears in the records I read.
- CI's six Linux shards on the landing PR (A26), and any landing of this stack.
- I read the register addition 2201-3062 by targeted passes, not whole. I read W/6572/FINAL.md, W/6575/FINAL.md, W/6527, W/6568 FINAL, W/6498 and W/6499 only by targeted greps of their advisory lines and sections, not whole. I did not read W/6572/BRIEF.md, the six msgs files, the scoping folders, or earlier rounds' reports beyond the lines I cite (W/6340/FINAL.md line 21; W/6424/FINAL.md line 122; W/STREAMS/DECISIONS.md lines 288-292). I did not re-judge round 1's decisions 1-9 or R2-1 to R2-7 one by one: I found no defect that any of them causes, and A2 is the one consequence of decision (3) that I noted.
- 6499 A2, A3 and A5 and 6498 A5: not re-measured.

## Slips

1. In the item-6 command I ran `cd /tmp` inside a command chain before calling `check_source`. That breaks the brief's shell hygiene. It wrote nothing and changed no tree.
2. I did not capture npm ci's exit status separately; its log line is the evidence.
3. My first command after verifying the brief's digest was reading the brief, not writing STARTED. STARTED was written right after the brief was read (23:31:32Z), before any repository read.

## Close

- At 23:56:08Z: `git -C "$H" rev-parse refs/heads/claude/em1-j6-r241-6572` printed `ce5dbacc9c72d94ba818e30720df6f16c718473c`, and `git -C "$H" ls-remote origin refs/heads/main` printed `7d9185acef112b0da5b3123350f9de6e9428066c refs/heads/main`. Neither moved.
- I removed T with `git -C "$H" worktree remove --force …/door-6583` (exit 0). `--force` was needed because npm ci had left untracked `node_modules` in my own tree (slip 4). `git -C "$H" worktree list | grep -c door-6583` printed `0`.
- Containers: the W-J6-1 driver ran `docker rm -f -v spine-intake-test-pg-6583 spine-scratch-pg-6583` before and after. `docker ps -a` filtered on those two names counted `0`.
- Slip 5: while finding which words of two draft lines the screen matched, I ran a chunked screen of those lines in the background (read-only; it printed only hit counts). I re-worded the lines before it finished and left it to exit by itself, rather than ending it with a process kill. I also used `pgrep -f` once to look for that process, which matters only for the oracle check and does not affect it.

## Screen of this file
I screened this file with the instrument in file mode before appending this section and the verdict (`python3 -I -B W/6509/scripts/r241_6509.py "$H" 7d9185ace --textfile <this file> --json W/6583/screen/…`; the instrument's sha256 is `afeb9cab…04f0`). The last result line was `FAILING HITS: 14 | by class: {'PRIOR': 14} | T1 0`: NEW 0. COMPLETION.json records the screen of the finished file as `final_screen`.

The PRIOR rows, by location, length and class, with no span shown:

| location | length | class |
|---|---|---|
| FINAL.md:203 | 15 | PRIOR |
| FINAL.md:19 | 24 | PRIOR |
| FINAL.md:23 | 25 | PRIOR |
| FINAL.md:23 | 29 | PRIOR |
| FINAL.md:58 | 28 | PRIOR |
| FINAL.md:85 | 24 | PRIOR |
| FINAL.md:95 | 27 | PRIOR |
| FINAL.md:103 | 27 | PRIOR |
| FINAL.md:116 | 24 | PRIOR |
| FINAL.md:134 | 27 | PRIOR |
| FINAL.md:155 | 27 | PRIOR |
| FINAL.md:230 | 24 | PRIOR |
| FINAL.md:265 | 24 | PRIOR |
| FINAL.md:300 | 27 | PRIOR |

SAFE
