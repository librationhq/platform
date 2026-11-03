*Carried by the landing engine, the account's home directory written as `<HOME>` (ruling 287), 3 times; the original's sha256 is `cec4a359263d4290`, as this directory's README records.*

*Saved verbatim from the report of maker 7028 on RULINGS-RECORD-A42; nothing below this line is added or removed.*

#7028 — MAKER, rulings-record-a42 round 2 (cure): exchange/RULINGS_2026-10-29.md re-cut onto main 029dfb7f1, B1 and B2 cured at their roots — INCOMPLETE (the record and every witness are done; the module passes were clocked out: test_member_door and the six 3.12 modules not run)

Worker 7028 (Opus 5.5, extra-high), stream L, maker. Brief sha256 `d89b5520740462fbf01e04f2e297f766d40db296e8038faa77e209cb1d116e44`, verified before anything was written. Names: H the hand's checkout (shown `<H>`), W the campaign folder, WT my worktree <HOME>/Work/libration-worktrees/rulings-record-a42-7028, V the verbatim questions file, D root's A42 directive, R1 round 1's commit `8fad0ab40`. This report copies no line of V, D, any rulings file, the record's quoted spans, the brief's walls or its test rule; a quoted span is named by line, byte length and sha256 prefix, and every limit is put in my own words.

## 0. Clock

W/7028/STARTED holds `2026-10-31T16:09:36.905077+00:00` (my first command). Mandatory stop 17:39:36Z, hard stop 17:49:36Z. Commit made at 16:24:46Z (`git log -1 --format=%cI`: `2026-10-31T21:54:46+05:30`). Every time below is UTC from the system clock.

## 1. Preflight (each its own command; result line verbatim)

| command | result line |
|---|---|
| `git -C "<H>" ls-remote origin refs/heads/main` (16:11:10Z) | `029dfb7f175f6b45dd6539b794fff385b06fb052	refs/heads/main` (exit 0): main has not moved from the lead's reading; no moved-main diff needed. |
| `git -C "<H>" cat-file -t 029dfb7f175f6b45dd6539b794fff385b06fb052` | `commit` |
| `git -C "<H>" diff --name-only 964299d78c11338a511fc40f236834f342b7ef0b 029dfb7f175f6b45dd6539b794fff385b06fb052 -- exchange/` | `exchange/CHECKER_CHANGES.md` (one path; no rulings file moved between the two bases) |
| `python3 -I W/7028/scripts/headings_7028.py 029dfb7f1…` (a `git -C "<H>" grep -nE` over `exchange/RULINGS_*.md` for seven heading forms, printing only form, maximum and file:line) → W/7028/screen/headings-029dfb7f1.txt | `'## N — ' max 314 at exchange/RULINGS_2026-10-17.md:5`; `'## N · ' max 233`; `'**Ruling N — ' max 256`; `'**N — ' max 293`; `'## N. ' max 26`; `'**N. ' max 30`; `'N. ' max 22`; `headings numbered 315 or more: []` |
| `git -C "<H>" rev-parse refs/heads/claude/rulings-record-a42-7017` | `8fad0ab40c0a7f0fccfce195d4624b4468fdb66d` |
| `git -C "<H>" show 8fad0ab40…:exchange/RULINGS_2026-10-29.md \| shasum -a 256` | `cfd9abc05544f342443bbcf90f2248f66b127b0e0459ad970bdaa3c52a44c37c  -` (zsh pipestatus `0 0`) |
| `git -C "<H>" rev-parse --verify --quiet refs/heads/claude/rulings-record-a42-7028` | (no output) `exit=1` |
| `git -C "<H>" show 029dfb7f1…:exchange/RULINGS_2026-10-29.md` | `fatal: path 'exchange/RULINGS_2026-10-29.md' does not exist in '029dfb7f175f6b45dd6539b794fff385b06fb052'` `exit=128` |
| `shasum -a 256` V, D, r241_6509.py, r241_lead.py, check_7017.py, sabotage_7017.py, cites_probe_7020.py (one call) | `9d1f0a2f…84ce`, `95e2e0f9…a274`, `13e5a2c3…22a4`, `48d8afe6…11eb`, `ae02a548…8e25`, `a26bbb61…549d`, `4d13a2b7…1cb6`: each equal to its pin. |
| `ls` STREAMS/GATE-ACTIVE (16:11Z, 16:25Z, 16:29Z) | `No such file or directory` each time |

The seven heading forms of the grep are round 1's six (its numbers-table row for 314) plus `**N. `, which the engine's heading pattern also admits.

## 2. Branch, head, commit

- `git -C "<H>" worktree add -b claude/rulings-record-a42-7028 <WT> 029dfb7f1…` → `HEAD is now at 029dfb7f1 land: … (#347)` `exit=0`.
- The file was started from R1's bytes (`git show` into WT, sha256 `cfd9abc0…` confirmed before the first edit), then changed only by W/7028/scripts/edit_7028.py (exact one-line replacements with asserts; it refuses unless the input is R1's bytes).
- Branch `claude/rulings-record-a42-7028`; one commit on main 029dfb7f1; head **`0425d03853b0f0472635645d559519f746e45e30`**.
- `git -C <WT> diff --numstat 029dfb7f1… HEAD` → `115	0	exchange/RULINGS_2026-10-29.md` (the only path).
- The file at head: 115 lines, 12389 bytes, sha256 `5387fb28b42f0701` (full `5387fb28b42f0701dc3b30529ed322d4ef2d4228f9d093871d702ce628a34d51`).
- `git -C <WT> diff --check 029dfb7f1… HEAD` → nothing, `exit=0`. `git -C <WT> status --porcelain | wc -l` → `0`.
- Commit message: composed fresh, W/7028/screen/commit-message.txt (1444 bytes, sha256 `15693fe9fdcc5cfb`); as committed (`git log -1 --format=%B`, one trailing newline added) W/7028/screen/commit-message-as-committed.txt, 1445 bytes, sha256 `c706b68511c35f29`. It names no worker id, private path, clock time or A-series label; it says it corrects an earlier prepared draft without unit numbers; it ends with the brief's two trailer lines and carries no landing-basis trailer.
- **Not pushed; nothing landed** (the brief: no push, never land). Branch sha pushed: none.
- Revert: never land the branch, or `git -C <HOME>/Work/libration-worktrees/rulings-record-a42-7028 revert 0425d03853b0f0472635645d559519f746e45e30`.

## 3. The declared set and the delta (item 6, witness (k))

Declared changed lines: **3, 55, 96, 115**. No other line was found by item 1's or item 5's sweep to need a change (sections 4 and 7).

| line | what changed | R1 bytes → head bytes | sha256 prefix R1 → head | finding it cures |
|---|---|---|---|---|
| :3 | the numbering sentence only (sentence 5 of 7) | 1131 → 1154 | `99b1bd6b85abdba8` → `e57763baecd487e9` | B1's class (7024 A1; R2) |
| :55 | 319's closing sentence | 85 → 214 | `d7652e26184398ed` → `668d8a417dee7e32` | R4 (7024 A2) |
| :96 | 324(a)'s condition (the words before its first comma-separated limit) | 197 → 238 | `2cec9de8bbadc002` → `8dd1979e2ff28582` | B2 (R3) |
| :115 | the status section's first two sentences, now one | 278 → 279 | `ff50c576c60170bd` → `69db875e2b674560` | B1 (R2) |

Producer: W/7028/screen/edit.txt (edit_7028.py) and check (k)'s PASS line at head (W/7028/screen/witness-head.txt), which recomputes the same four rows from a difflib over R1's blob and the head's blob.

## 4. Items 1 and 2 — the self-state sweep and B1's cure

Producer: `python3 -I W/7028/scripts/tables_7028.py selfref <rev>` → W/7028/screen/selfref-8fad0ab40.txt (27 rows) and selfref-0425d0385.txt (26 rows). It lists every sentence carrying a self-reference key (this file, this record, here, these rulings, numbering, landing, on main, preparing, the per-ruling no-overrule sentence); the truth columns are my reading. "Head" means my branch, unlanded; "main" means the same bytes after a landing.

Round 1's file (R1):

| sentence | what it says of the record, in my words | at head | on main |
|---|---|---|---|
| :3 s1 | what the file records and from which session | true | true |
| :3 s2 | his opening message is only pointed to, and no ruling stands on it | true | true |
| :3 s3 | which kinds of his words appear and why | true | true |
| :3 s4 | the rest is in the record's own words | true | true |
| :3 s5 | the numbers are provisional, follow 314 at 964299d78, and are still to be re-checked at the landing base | stale base (964299d78, not 029dfb7f1) | **false** (no longer provisional; the re-check is spoken of as pending) |
| :3 s6 | its landing rests on rulings 275 and 298 with his dated choices; it grants nothing to its own landing | true | true |
| :3 s7 | dependants cite only after it is on main | true (a rule) | true (a rule, then satisfied) |
| :29 s2 | 316 with 315 is the only exception to ruling 10 it makes | true | true |
| :47 s2 | 318 adds no capacity | true | true |
| :61 s4 | it leaves the later-held question open | true | true |
| :37, :45, :53, :61, :67, :80, :86, :101 (one sentence each) | no ruling named as overruled | true | true |
| :109, :113 | the two closing headings | true | true |
| :111 s1 | it records the ten decisions and nothing more is to be inferred | true | true |
| :115 s1 | it is prepared, not landed, not on main | true | **false** |
| :115 s2 | it still needs review, gate, CI, records review and a landing before it lands | true | **false** |
| :115 s3 | preparing it proves no implementation, qualification or acceptance | true | true |

Key hits that do not speak of the record (the word "landing" in the landing engine, the landing train and a label): :61 s1, :92 s1, :98 s1. Sentences about the rulings' content without a key (:17, :21, :88, :111 s2-s3) make no state claim and hold in both states.

**The lead's reading is confirmed**: :3 s5 and :115 s1-s2 fail on main; every other sentence about the record holds in both states.

After the cure (head):

| sentence | in my words | at head | on main |
|---|---|---|---|
| :3 s5 | the numbers continue after 314, the highest ruling number on main at 029dfb7f1 when the record was prepared; a landing re-checks the numbering on its own base | true (314 measured at 029dfb7f1, section 1) | true (a past fact about preparation, and a statement of how landings work) |
| :115 s1 | preparing it is no claim that it is on main; the review, gate, CI, records review and an ordinary landing were required before it could land | true | true |
| :115 s2 | (R1's s3, unchanged) | true | true |

Every other row of the head's selfref file is byte-equal (same sha prefix) to R1's row.

**Witness (h)** (check_7028.py): six pattern keys derived from R1's three failing sentences (not-landed, not-on-main, provisional, to-be-checked, still-needs, before-it-lands), applied case-insensitively to every sentence of the file.
- R1's file: `(h) FAIL: self-state claims that turn false on main: :3 s5 ['provisional', 'to-be-checked']; :115 s1 ['not-landed', 'not-on-main']; :115 s2 ['still-needs', 'before-it-lands']` (W/7028/screen/witness-r1-file.txt).
- sab9 (head with R1's :115 restored): `RESULT FAIL: … h=FAIL i=PASS j=PASS k=PASS` (witness-sab9-r1-status.txt).
- Head: `(h) PASS: no sentence matches the 6 self-state pattern keys […]`.
- Known edge, deliberate: the past-tense form "before it could land" is not matched, because it is the past-safe form door 7024 offered for B1.

## 5. Item 3 — B2's cure (:96), witness (i)

324(a) at head conditions the correction on the comment being provably false (the record's words: can be proven false), and gives a contradicting measurement only as an example, inside an example marker. Comment-only, no change of behaviour, through doors, the later re-seal recorded and re-sealing staying his are each kept, unchanged. No method of proof other than the example is named. No quotation was added (324's one clause stays at :98, L3).

Example marker, as defined in check (i): the words "for example" through the next comma or semicolon. Check (i) asserts, within the one line opening 324's item (a): a provability form is present; no measurement form lies outside the example marker; and the five limits are present (keys `comment-only`, `no-behaviour-change`, `doors`, `later-re-seal-recorded`, `re-seal-his`).
- R1's file: `(i) FAIL: no provability form in (a); 1 measurement form(s) outside the example marker (measurement as the condition)`.
- sab10 (head with R1's (a) restored): `RESULT FAIL: … h=PASS i=FAIL j=PASS k=PASS`.
- Head: `(i) PASS: 324(a): provability form present; measurement only inside the example marker ('for example' to the next comma or semicolon); limits [...] present`.
- :107 re-checked against the new wording: it reserves to him the re-seal that follows a correction under 324(a); that still agrees with (a)'s last clause, so :107 needs no change.

## 6. Item 4 — R4's cure (:55), witness (j)

:55 now says a class failing any one of :53's four conditions still goes to him, and names each way: prose could fit in it; it was not shown against controls in the manner :53 sets; it was not entered in the decision log; it cannot be reversed. It is the exact complement of :53's grant, neither wider nor narrower.
- R1's file: `(j) FAIL: 319's closing sentence omits ['log', 'reversible'] and does not say a class failing any one comes to him`.
- Head: `(j) PASS: 319's closing sentence names ['controls', 'log', 'reversible', 'structural/prose'] and says a class failing any one of the four comes to him`.

## 7. Item 5 — the differences, complete (V wins each)

**D1-D16** (7017 FINAL.md §5) are each still resolved at head: every record line their resolutions rest on (:9, :11, :17, :27, :29, :37, :45, :47, :61, :67, :73-80, :86, :98, :103, :107, :111) is byte-equal to R1's line, by check (k), and none of the four changed lines bears on them.

| id | V line | D line | difference, in my words | record at head |
|---|---|---|---|---|
| D17 (new, B2) | 57 | 22 | V conditions the sealed-comment correction on provability and gives a measured case as an example; D makes measurement the condition | :96 follows V (section 5); R1 followed D, narrower than his choice |
| D18 (7024 A3) | 39 | 12 | D writes the fallback's restrictive word in capitals; V in lower case | :9 quotes V's clause; resolved for V |
| D19 (7024 A3) | 13, 15 | 16 | D qualifies the diff-count tokens as the engine's and names the rule; V does neither | :53 follows V |
| D20 (7024 A3) | 45 | 13 | D makes the runs the subject of the 80% stop; V makes the suite the subject | :27 (a run halts at 80% of spend) read with :37 (each key's use stops at 80%) carries V's limit; per the lead's R5 this is cured here in the list, not in the record |
| D21 (7024 A3) | 52 (frame 49) | 15 | D speaks of a weekly limit; V's option of the limit, its frame of the weekly limits | :45 follows V's frame; per R5, cured here |

**The systematic sweep (B2's root).** For each ruling, every limiting word or qualifier in the selected option(s) and in the frame the record relies on, compared with D's line and the record's line. "Equal" means the record is as wide as V; "follows" names whose breadth it takes. Producer: my reading of V, D and the record at head, line by line; no V or D text is reproduced.

| ruling | limit (my words) | V | D | record | vs V | follows |
|---|---|---|---|---|---|---|
| 315 | the token is minted by him on the non-fleet account | 39 | 12 | :9 | equal | both agree |
| 315 | the door's pool and the fleet's kept apart | 39 | 12 | :9 | equal | both |
| 315 | the fallback needs a doored change | 39 | 12 | :9 | equal | both |
| 315 | the fallback opens only on the usage-cap signal and its exit code | 39 | 12 | :9 (quoted from V; no other failure opens it) | equal | V (D18) |
| 315 | the key is capped and from the same non-fleet account; cap per 317 | 39, 80 | 12 | :9, :37 | equal | V |
| 315 | ruling 10 overruled narrowly, for the fallback only, as a new ruling | 39 | 12 | :19 | equal | both |
| 315 | the minting is set for the day of the answer | 39 | — | :9 says he mints it, without a day | equal in effect: a timing of his own act, no limit on any grant | — |
| 316 | one account's key, which round 3 assigns to the fleet account | 45, 80 | 13 | :27 | equal | V (D3) |
| 316 | a workspace set aside for the key, named for the vendor | 45 | 13 (no vendor) | :27 | equal | V |
| 316 | monthly spend limit that he sets, in the Console | 45 | 13 (no who, no where) | :27 | equal | V (D12) |
| 316 | Keychain custody; never a file or log; never printed | 45 | 13 | :27 | equal | both |
| 316 | opt-in; off by default; never in ordinary CI | 45 | 13 | :27 | equal | both |
| 316 | fictional data only | 45 | 13 | :27 | equal | both |
| 316 | each run's tokens and cost to a ledger | 45 | 13 | :27 | equal | both |
| 316 | stop at 80% of the cap | 45 | 13 | :27 with :37 | equal in effect | D20, listed |
| 316 | doors review the suite as any unit | 45 | 13 | :27 | equal | both |
| 316 | ruling 10 overruled for product tests | 43 | 13 | :29 (this opt-in live suite alone) | equal: the suite is the only product test authorized | V with spec (a) (D15) |
| 317 | each key capped at $200 monthly | 84 | 14 | :37 | equal | both |
| 317 | stop at 80%, which is $160, held by the orchestrator | 80, 84 | 14 | :37 | equal | both |
| 317 | he sets each cap as a workspace monthly limit in the Console | 80 | — | :37 | equal | V |
| 317 | each key serves one purpose | 80 | — | :37 | equal | V |
| 317 | no headroom left for anything else | 84 | — | :37 | equal | V (D14) |
| 318 | full throughput until the limit stops it | 52 (frame 49) | 15 | :45 | equal | V's frame (D21) |
| 318 | he switches the account when he can; work waits until then | 52 | 15 (no waiting) | :45 | equal | V (D13) |
| 318 | no added capacity; the orchestrator cannot change accounts | 49, 53 | — | :47 | equal | V (D7) |
| 319 | one rule now: a span of path and diff-count tokens is a path, not new text | 13, 15 | 16 | :53 (file-path tokens, as V:13 frames the paths) | equal | V (D19) |
| 319 | a further class only if structural, no prose can fit | 15 | 16 | :53, :55 | equal | both |
| 319 | shown against controls with known new-text hits still new | 15 | 16 | :53, :55 | equal | both |
| 319 | entered in the decision log | 15 | 16 | :53, :55 | equal | both |
| 319 | reversible | 15 | 16 | :53, :55 | equal | both |
| 319 | he stops gating tuning; the screen's purpose unchanged | 15 | — | :53 | equal | V |
| 320 | scope: reports held from the public lane for a span matching his rulings or a false guard | 20 | 17 (two kinds of span) | :61 | equal | V's frame (D10) |
| 320 | every failing span swapped by machine for a marker a reader sees | 22 | 17 | :61 | equal | both |
| 320 | on ruling 287's model for home paths | 22 | 17 | :61 | equal | both |
| 320 | the README keeps each original's digest | 22 | 17 | :61 | equal | both |
| 320 | only those spans; nothing else in a report changed | 22 | 17 | :61 | equal | both |
| 320 | reports held later: not addressed | 20 | — | :61 leaves it open | equal | V |
| 321 | stay on Opus 5.5 rather than move | 29 | 18 | :67 | equal | both |
| 321 | the fallback clause becomes a standing exception, recorded | 29 | 18 | :67 | equal | both |
| 321 | the build-and-check agents' model | 26 (frame); 28 unselected | 18 | :67 (as what the principle provides) | equal | V (D11) |
| 322 | all four ratified now, as his rulings, recorded as ratified | 70 | 19 | :73 | equal | both |
| 322 | what each of the four decided, and the date of 2026-10-25 | 68 | 19 (numbers only) | :73-78 | equal | V (D9) |
| 322 | Q-004 had already run its course | 70 | — | :78 | equal | V |
| 323 | a private page | 76 | 20 | :86 | equal | both |
| 323 | its rows: the DRAFT, unseated sentences members will read (V gives a count) | 74, 76 | 20 | :86 (by state, no count) | equal at the time of choice | V:74's definition (D2, round 1's lead) |
| 323 | per row: the sentence, where, what the member is doing, the recommended wording | 76 | — | :86 | equal | V |
| 323 | he accepts, changes or declines each row; the page keeps his choice; doors apply it | 76 | 20 | :86 | equal | both |
| 323 | seating stays his; no real member reads an unseated sentence | 74 | 20 | :88 | equal | both |
| 324 frame | each use logged, reversible, in the digests | 55 | 21 | :94 | equal | both |
| 324 frame | reserved matters stay his unless an option picks them | 55 | 27 | :103 (V's list) | equal | V (D16) |
| 324(a) | **the comment must be provably false; measured only as an example** | **57** | **22** | **:96** | **equal at head (R1 narrower)** | **V at head; R1 followed D (D17)** |
| 324(a) | comment-only | 57 | 22 | :96 | equal | both |
| 324(a) | behaviour-free | 57 | 22 | :96 | equal | both |
| 324(a) | through doors | 57 | 22 | :96 | equal | both |
| 324(a) | the re-seal he does afterwards is logged, and stays his | 57 | 22, 27 | :96, :107 | equal | both |
| 324(b) | final after 7 days without his objection | 58 | 23 | :97 | equal | both |
| 324(b) | no substitute decides money, real persons' data, real use or seating | 58 | 23 | :97 | equal | both |
| 324(c) | re-sequence the train; re-cut onto a moved main; without asking | 59 | 24 | :98, :94 | equal | both |
| 324(c) | only tree-identical rebases | 59 | 24 (dropped) | :98 (quoted) | equal | V (D1) |
| 324(d) | decide which deeper follow-ups wait; schedule them; tell him in the digest | 60 | 25 | :99 | equal | both |
| closing | matters reserved to him | 55 | 27 | :107 (D's longer list) | reserves more than V:55; narrows no selected option (the extra matters are reached by none, and (a)'s re-seal is left with him by V:57 itself) | D (D16, a note) |

Result: the only place the record followed D's breadth where V differs on a limit of his choice was 324(a) (D17), now cured. **No new finding**; no further line was added to the declared set.

**7024's A4 corrected** (numbers table, section 9): the hyphenated form of ruling 241 is at :53 only; :61 holds the spaced form, as does :3.

## 8. Items 6 and 9 — the witnesses together (check_7028.py, run with `python3 -I`)

check_7028.py is check_7017.py copied and re-pointed (WT, BASE, the printed base string), with (e) asserting the exact heading lines, (d) also banning 7028, `--map` also printing the round-1 door question's row (7020 A5), and (h)-(k) added. Diffs against the originals: W/7028/screen/diff-check.txt (134 lines) and diff-sabotage.txt (30 lines).

| run | result line (verbatim) |
|---|---|
| at 029dfb7f1 (file absent) | `RESULT FAIL: a=FAIL b=FAIL c=FAIL d=FAIL e=FAIL f=FAIL g=FAIL h=FAIL i=FAIL j=FAIL k=FAIL` (each `… is absent at 029dfb7f1`), exit 1 |
| `--file` W/7028/sab/r1-file.md (R1's file by `git show`) | `RESULT FAIL: a=PASS b=PASS c=PASS d=PASS e=PASS f=PASS g=PASS h=FAIL i=FAIL j=FAIL k=PASS`, exit 1 |
| sab1-label-byte | `RESULT FAIL: a=FAIL b=PASS c=PASS d=PASS e=PASS f=PASS g=PASS h=PASS i=PASS j=PASS k=FAIL` |
| sab2-near-pair | `RESULT FAIL: a=FAIL b=PASS c=PASS d=PASS e=PASS f=PASS g=PASS h=PASS i=PASS j=PASS k=FAIL` |
| sab3-no-blank | `RESULT FAIL: a=PASS b=FAIL c=PASS d=PASS e=FAIL f=PASS g=PASS h=PASS i=PASS j=PASS k=FAIL` |
| sab4-directive-ending | `RESULT FAIL: a=PASS b=FAIL c=PASS d=PASS e=PASS f=PASS g=PASS h=PASS i=PASS j=PASS k=FAIL` |
| sab5-framing | `RESULT FAIL: a=PASS b=PASS c=FAIL d=PASS e=FAIL f=PASS g=PASS h=PASS i=PASS j=PASS k=FAIL` |
| sab6-home-path | `RESULT FAIL: a=PASS b=PASS c=PASS d=FAIL e=PASS f=PASS g=PASS h=PASS i=PASS j=PASS k=PASS` |
| sab7-dash-headings | `RESULT FAIL: a=FAIL b=FAIL c=PASS d=PASS e=FAIL f=PASS g=PASS h=PASS i=FAIL j=FAIL k=FAIL` |
| sab8-wrong-line | `RESULT FAIL: a=PASS b=PASS c=PASS d=PASS e=PASS f=FAIL g=PASS h=PASS i=PASS j=PASS k=FAIL` |
| sab9-r1-status (item 2) | `RESULT FAIL: a=PASS b=PASS c=PASS d=PASS e=PASS f=PASS g=PASS h=FAIL i=PASS j=PASS k=PASS` |
| sab10-r1-324a (item 3) | `RESULT FAIL: a=PASS b=PASS c=PASS d=PASS e=PASS f=PASS g=PASS h=PASS i=FAIL j=PASS k=PASS` |
| sab11-undeclared-line9 (item 6; one word of :9 outside its quotation) | `RESULT FAIL: a=PASS b=PASS c=PASS d=PASS e=PASS f=PASS g=PASS h=PASS i=PASS j=PASS k=FAIL` |
| head 0425d0385 | `RESULT PASS: a=PASS b=PASS c=PASS d=PASS e=PASS f=PASS g=PASS h=PASS i=PASS j=PASS k=PASS`, exit 0 |

Each of round 1's eight sabotages, regenerated from my head's file by sabotage_7028.py, fails its own check exactly as in 7017 §9. The extra FAILs, and why:
- (k) fails on every sabotage that touches an undeclared line or the line count (sab1-5, 7, 8), as a delta witness must. It passes on sab6, which edits :3, a declared line; (d) catches that one.
- (e) also fails on sab3 and sab5. Removing or inserting a line moves the headings, and (e) now asserts the exact heading lines.
- (i) and (j) also fail on sab7. With the dash headings, the 324 and 319 sections cannot be located.

Every new sabotage fails its own check alone. Outputs: W/7028/screen/witness-*.txt.

Head's (e) line, in my words: the engine's own reader finds 315 to 324 at lines 5, 23, 33, 41, 49, 57, 63, 69, 82 and 90 of the record, finds none of them at 029dfb7f1, and its heading parser agrees on each. The verbatim line is W/7028/screen/witness-head.txt line 5; the screen of my first draft found one run of it in one main rulings file (a NEW row of 29 characters), so it is not copied here. (k)'s line is in section 3.

`--map` (W/7028/screen/map.txt): the ten rows equal 7017 §3's row for row, and the added row reads `round-1 door question 7 options [9, 10, 11] selected [] answer 33 value length 535`. The length is the answer value as the checker's own cut takes it, quote marks and trailing separator included; that is why it differs from 7024's 533-byte reading of the free text alone.

**Cites probe, unchanged** (`python3 -I -B W/7020/scripts/cites_probe_7020.py <WT> "<H>"` → W/7028/screen/cites-probe-7020.txt): `head 315 5 admitted` … `head 324 90 admitted` (all ten); every `base 31N …` line `refused: … does not open '## 31N · '`; ruling 10 refused at both (its line's form; 7017 §11). Where its base differs from mine: the probe hard-codes R1 (`8fad0ab40`) as head and 964299d78 as base. My heading lines are byte-equal to R1's at the same line numbers (check (k)), and the record is absent at both bases. So I also ran a copy re-pointed to my head and to 029dfb7f1 (W/7028/scripts/cites_probe_7028.py; diff W/7028/screen/diff-cites_probe.txt, one comment line plus the rev pair). Result, W/7028/screen/cites-probe-7028.txt: all ten admitted at head, at lines 5, 23, 33, 41, 49, 57, 63, 69, 82 and 90; all ten refused at 029dfb7f1; ruling 10 refused at both.

## 9. Item 8 — numbers and quotations

Digit runs at head: producer `tables_7028.py digits 0425d0385…` → W/7028/screen/digits-head.txt, `distinct digit tokens 52 occurrences 103` (file names and citation line numbers count as separate tokens there).

| token (record lines) | source |
|---|---|
| 2026-10-29 (:1, :3 ×3, :73) | V:1, V:5, V:35, V:66 |
| round 1 (:3, :11, :51, :59, :65); round-1 (:11) | V:5 |
| round 2 (:7, :25, :43, :92); round-2 (:11, :47) | V:35 |
| round 3 (:35, :71, :84); round-3 (:27) | V:66 |
| 241 with RULINGS_2026-10-11.md:29 (:3); ruling 241 spaced (:61); ruling-241 hyphenated (:53 only) | at 029dfb7f1 the cited line opens ruling 241, check (f) PASS |
| 275 with RULINGS_2026-10-13.md:49 (:3) | check (f) |
| 298 with RULINGS_2026-10-16.md:21 (:3) | check (f) (wider form; 7017 §11) |
| 10 with RULINGS_2026-09-08.md:380 (:17, :19 ×2, :29 ×2, :111) | check (f) |
| 287 with RULINGS_2026-10-14.md:33 (:61) | check (f) |
| **029dfb7f1 (:3)** | preflight `ls-remote` (section 1); the base of this commit |
| **314 (:3)** | preflight heading grep at 029dfb7f1: maximum 314, nothing at 315 or above in any form |
| 315-324 (headings :5-:90, references :3, :17, :19, :23, :29, :31, :37, :107, :111) | spec (a); check (e) and the cites probe |
| 324(a) (:107) | this record's :96 |
| 4, exit code (:9, inside the quotation) | V:39 |
| $200 (:13 inside the blockquote; :33; :35 inside the label; :37) | V:33, V:80, V:84 |
| 555-01xx (:27) | V:45 |
| 80% (:27, :37); $160 (:37) | V:45, V:80, V:84 |
| sha256 (:61) | V:22 |
| 5.5 (:63, :65, :67 ×2); 5.1 (:67); 2026-09-24 (:67) | V:26, V:29 |
| 2026-10-25, Q-001 to Q-004, EM-2 (:73-78) | V:68 |
| 7 (:92 inside a label, :97) | V:58 |

No 964299d78 remains in the file (it left with :3's old sentence). Every other token and line equals 7024's item-3 table.

Quotations at head: producer `tables_7028.py quotes 0425d0385…` → W/7028/screen/quotes-head.txt. All unchanged from R1, all on lines that did not change.

| span | bytes | sha256 prefix | V lines holding it |
|---|---|---|---|
| :7 | 46 | `334bd5272da30afe` | 39, 64 |
| :9 | 55 | `b3333e35643f1dc0` | 39 |
| :25 | 34 | `d31aea7b9bafb11c` | 45, 64 |
| :35 | 14 | `20f8c58e9eb4e762` | 84, 88 |
| :43 | 28 | `cf916b1e5cf90bcb` | 52, 64 |
| :51 | 49 | `bd9f5fb8488ff051` | 15, 33 |
| :59 | 36 | `0c25619174d458d9` | 22, 33 |
| :65 | 16 | `b9daf7b2a5ccb1c8` | 29, 33 |
| :71 | 33 | `4091dff51083594f` | 70, 88 |
| :84 | 29 | `7437314b928d44e1` | 76, 88 |
| :92 | 38 | `9cfceea9acee78f6` | 57, 64 |
| :92 | 39 | `46f4bef9d11b232f` | 58, 64 |
| :92 | 31 | `4f2b9583d4cf3170` | 59, 64 |
| :92 | 34 | `080c3ab52d3314dd` | 60, 64 |
| :98 | 41 | `a70d592dc671d386` | 59 |
| blockquote :13-15 | 526 decoded | `ec5472e4552c5558` | 33 (S decoded; `equal to V:33 S decoded True`) |

## 10. Item 7 — screens (location, length, class and corpus file names only)

Corpus line of every instrument run: `corpus: rulings blobs 18 founder files 13 normalized chars 1387099 distinct windows 1311944` (equal to 7024's A5 figure).

(a) Branch mode: `python3 -I W/6509/scripts/r241_6509.py "<H>" claude/rulings-record-a42-7028 --frm 029dfb7f1… --json W/7028/screen/branch.json` → `FAILING HITS: 5 | by class: {'NEW': 5} | T1 0 T2 5 | messages 1 | peak RSS bytes 246448128 | seconds 73.5`; `T1 lines 27 messages 1  T2 added non-empty lines 62`; `pass-class hits 7`.

| location | len (stripped) | class | corpus files | lies inside |
|---|---|---|---|---|
| exchange/RULINGS_2026-10-29.md:7 | 31 (31) | NEW | FOUNDER-DIRECTIVE-A42-UNBLOCK-AND-DELEGATE.md | 315's label |
| :9 | 51 (50) | NEW | the same file only | 315's clause |
| :13 | 301 (300) | NEW | the same file only | the blockquote |
| :15 | 206 (205) | NEW | the same file only | the blockquote |
| :43 | 27 (27) | NEW | the same file only | 318's label |

The same five rows as round 1 (lengths equal). No row names a main rulings file or another FOUNDER file. T1 0: the message is clean.

Containment: W/7028/scripts/strip_l3_7028.py (a byte-equal copy of 7020's strip_l3_7020.py, which takes hand, rev and output as arguments, so no re-pointing was needed; `diff` exit 0) → `curly spans blanked 15; blockquote lines blanked [13, 14, 15]`; then `--textfile W/7028/screen/stripped-head.md --json W/7028/screen/contain.json` → `FAILING HITS: 0 | by class: {} | T1 0 T2 0 | messages 0 | peak RSS bytes 457457664 | seconds 42.5`.

Message: `--textfile W/7028/screen/commit-message-as-committed.txt --json W/7028/screen/message.json` → `FAILING HITS: 0 | by class: {} | T1 0 T2 0 | messages 0 | peak RSS bytes 507150336 | seconds 40.8`, so NEW 0. Drafts before the commit: the first gave `FAILING HITS: 2 | by class: {'NEW': 1, 'PRIOR': 1}` (message-draft.txt; rows at :3 len 24, two main rulings files, and :19 len 32 over two rows, one main rulings file); the second `FAILING HITS: 1 | by class: {'PRIOR': 1}` (:3 len 24); the third `FAILING HITS: 0` (message-draft3.txt). Each was re-worded in my own words before the commit.

The draft record, before the commit (`--textfile <WT file>`, draft1.txt): `FAILING HITS: 5 | by class: {'NEW': 5} | …`, the same five rows.

(b) SCREEN LEFT: W/7028/scripts/r241_lead_7028.py is r241_lead.py with M set to 029dfb7f1 and one added comment line (W/7028/screen/diff-r241_lead.txt: exactly that). It was run by W/7028/scripts/run_lead_7028.py with working directory W/7028/lead-screen/ → `exit 0 fails.pkl existed True exists now False`. fails.pkl was deleted unopened by that runner. Output W/7028/lead-screen/lead-screen-branch.txt: `T1 lines 27 T2 added non-empty lines 62`, `rulings files 18 founder files 13`.
- Message (T1): one run, PASS (session URL, len 34); quoted spans 0. **Message FAILING HITS: 0.**
- Record (T2): 15 quoted spans of 12 or more characters; 11 runs. Six are PASS as citations (:3 three times, :19, :29, :61). Five fail: :7 len 31 (315's label), :9 len 51 (315's clause), :13 len 301 and :15 len 206 (the blockquote), :43 len 27 (318's label). **Record FAILING HITS: 5**, the five admitted quotations that spec (d) makes uncurable.

(c) This report: see section 16.

## 11. Item 10 — the bypass self-check (ruling 64(b)'s question)

- **:96, 324(a).** V:57 sets these limits, and the record keeps each:
  - the comment must be provably false: :96, at the label's breadth;
  - the fix is to comment text only: :96;
  - no behaviour changes: :96;
  - the fix goes through doors: :96;
  - his later re-seal is recorded: :96.
  - From V:55's frame: each use is logged, reversible and in the digests (:94); the reserved matters stay his (:103), and so does the re-seal (:96, :107).
  - The new condition is the label's own modality (proof is possible), not wider. Its one example is the kind V:57 gives. No other method of proof is named, and nothing reserved is reached: no behaviour, no history, no seating, no spending.
- **:3 and :115.** Neither grants anything. :3 keeps that the file gives no authority to its own landing and that dependants wait for main. :115 still says preparation establishes no implementation, qualification or acceptance (its last sentence, unchanged).
- **:55.** It reserves exactly what :53 excludes: any class failing any one of the four conditions.
- **No other line changed**, by check (k) at head. Door 7025's row-by-row answer stands for every other line.

## 12. Item 11 — gates and tests at head

GATE-ACTIVE was absent at every check I made, and the oracle count printed `0` at 16:25:28Z. The test-agent count printed `14` at 16:25Z and again at 16:28Z, over the ceiling of 12 (other agents' processes). So the module driver waits before each module while 12 or more run, and logs each wait in W/7028/screen/waits.log (see below).

- `python3 evals/check_landing.py --base 029dfb7f1… --head 0425d0385…`, run by W/7028/scripts/gates_7028.py (working directory WT):
  - macOS Python 3.14.3: exit 1, `check_landing: ✗ REFUSED — check(s) 3`. Check 3: `no landing-basis trailer — git parsed 2 trailer(s): co-authored-by, claude-session`, which is KNOWN-ROOT. Every other check is clean: `• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched`; `• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer`; `• digests: ✓ 0 claim(s) added, 0 checkable against the tree`; `• person-data: ✓ clean over 115 added line(s) in 1 file(s) (…)`.
  - venv Python 3.12.14: the same, exit 1, check 3 only (W/7028/screen/check_landing-venv312.txt).
- `python3 tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0, under both interpreters.
- Venv: my own, <HOME>/Work/libration-worktrees/venv312-7028, made with `/opt/homebrew/bin/python3.12 -m venv` and CI's pip line (RECIPE §6). pip reached PyPI, exit 0; it reports `3.12.14 3.3.4 0.141.1` (Python, psycopg, fastapi). The fallback venv was not used. The emulated linux/amd64 image was not used.

Modules, `SPINE_TEST_WORKER=7028 PYTHONDONTWRITEBYTECODE=1 <python> -m unittest packages.spine.tests.<module>`, one process per module, by W/7028/scripts/run_tests_7028.sh launched at 16:29:23Z. Producer: `python3 -I W/7028/scripts/tests_table_7028.py` → W/7028/screen/tests-table.txt, verbatim:

macOS Python 3.14.3 (tests-mac):

| module | count line | verdict | window (UTC) | exit |
|---|---|---|---|---|
| test_fictional_register | `Ran 13 tests in 148.045s` | `OK` | 16:29:24-16:31:54 | 0 |
| test_pii | `Ran 18 tests in 190.534s` | `OK` | 16:32:25-16:35:38 | 0 |
| test_suite_integrity | `Ran 6 tests in 243.852s` | `OK` | 16:35:39-16:39:43 | 0 |
| test_check_landing | `Ran 85 tests in 270.890s` | `OK` | 16:39:43-16:44:15 | 0 |
| test_landing_engine | `Ran 94 tests in 745.597s` | `OK` | 16:44:15-16:56:42 | 0 |
| test_archmap | `Ran 13 tests in 138.022s` | `OK` | 16:56:42-16:59:02 | 0 |
| test_appeals | `Ran 42 tests in 981.385s` | `OK` | 16:59:04-17:15:39 | 0 |
| test_journey_1_member_reports | `Ran 1 test in 468.700s` | `OK` | 17:15:41-17:23:42 | 0 |

tests-mac: NOT FINISHED at the time of this table
python.txt: Python 3.14.3

venv Python 3.12.14 (tests-312):

| module | count line | verdict | window (UTC) | exit |
|---|---|---|---|---|

tests-312: NOT FINISHED at the time of this table

**Red or not run, reported as such.** Eight of nine macOS modules ran, and each passed. Then, at 17:23:45Z, I stopped my own driver by its pid with W/7028/scripts/stop_7028.py (W/7028/screen/stop.txt, verbatim: `17:24:00Z driver 15818 sent SIGTERM`, and its one child, the 30-second ceiling wait, `17:24:00Z child 29453 sent SIGTERM`). That was 15 minutes before my mandatory stop, so the report could close inside it.
- **test_member_door (macOS): not run.** It was waiting at the test-agent ceiling (waits.log: `2026-10-31T17:23:44Z test-agent ceiling reached before test_member_door; waiting 30 s`).
- **The six modules under Python 3.12: not run.** check_landing and archmap did run under the 3.12 venv (above).
- Cause: host load. `uptime` read load averages of 190 to 238 during the run, and each module took 3.0 to 16.6 times its round-1 time (7017 §13 against the table above) (test_appeals 981 s against round 1's 65 s). There were two waits at the A24 ceiling, 30 s each. Root's clock note of 17:24:13Z records the same load clocking out other units.
- This is a clock-out, not a red: no module failed. A fresh run of test_member_door and of the six 3.12 modules at this head is still owed. It is the orchestrator's to dispatch; CI on the pull request remains the gate of record (A26).

Containers: at 17:07Z `docker ps -a` showed my `spine-intake-test-pg-7028` while the DB modules ran. After the stop: `17:24:03Z containers ending -7028 now: []`. None of mine remains, and I touched no other container.

## 13. Refusal classes, self-checked (one line each)

- A sentence about the record that turns false on main: section 4. Three sentences found, all cured; (h) green at head, red on R1.
- A limit taken from D where V differs: section 7. One found (324(a)), cured; (i) green at head, red on R1. The sweep found no other.
- A cure that widens a grant past the selected option: section 11. None.
- A general statement false of one ruling: the changed lines make none. :55 speaks of 319 alone, :96 of 324(a) alone; :3 and :115 speak of the record.
- A quoted span no landing rests on, or a second clause in one ruling: none added. The 15 spans and the blockquote are R1's (section 9). (a) enforces at most one clause per ruling.
- A count or number that does not trace: section 9. The one new token, 029dfb7f1, traces to the preflight.
- A claim to be on main or authoritative before landing: none. :115 denies that preparation claims main.
- A heading the engine cannot see, or a heading line that moved: none. (e), (k) and both cites probes.
- A private path or a walled name in the record or message: none, by (d) and by the message screen. No walled path was read.
- Wrong encoding or trailing whitespace: none. (g) passes, and `git diff --check` printed nothing.
- An incomplete differences list: D1-D21 plus the sweep table (section 7).
- A measured line with no indexed producer: every table names its producer script and output file. The round-1 map row now comes from `--map` (section 8).

## 14. Not done, not established, slips

- **Not done:** no push and no landing (the brief). test_member_door on macOS and the six modules under Python 3.12 were not run (clocked out; section 12). Status INCOMPLETE for that reason alone.
- **Not established:**
  - CI's own run on a pull request.
  - Whether a landing re-checks numbering automatically or by root's hand. :3 says only that a landing re-checks it on its own base, in the house shape's manner.
- **Member-facing words:** none written; no DRAFT placeholders.
- **The trailer's session link.** The commit carries the session link the brief names. The harness's own attribution note for this agent names a different session link. I followed the brief, because the doors check its lines.
- Slip 1: one command began with a change of folder (`cd …/7028/scripts &&`) to patch my checker copy, which my standing rules bar in a command chain. The patch wrote only check_7028.py, and every later call used absolute paths.
- Slip 2: my first self-reference producer matched its keys case-sensitively, so it missed sentence-initial "This file" and "This record". I corrected it and re-ran; the corrected run overwrote my own output files (selfref-*.txt). The cure did not depend on the producer: (h) is a separate, case-insensitive check.
- Slip 3: a `git show` with `$B:exchange/…` lost its path to zsh's colon modifier (`fatal: ambiguous argument 'xchange/…'`). I re-ran it with the variable braced. It was a read-only call.
- Slip 4: before the first module started I ran `py_compile` on check_7028.py, which wrote a `__pycache__` folder under W/7028/scripts/ (inside my own folder). I removed it before writing the index.
- Slip 5: my call that read the spec also ran an `echo` of a string opening with `=`, and zsh stopped it with `(eval):1: === not found` after the spec had printed in full. I read root's notes in a separate call.
- Slip 6: I wrote two files at the root of my session scratchpad, outside the brief's write list and not in a folder named for my worker id: a copy of exchange/THE_HANDOFF.md at 029dfb7f1 (to read its §3.17-§3.20 and the start of §8, which I did after my preflight began, not before), and the raw output of my first heading grep (which held heading lines of main's rulings files). I re-measured the headings with W/7028/scripts/headings_7028.py, which prints numbers and locations only (same maxima), and deleted both scratch files between 16:39:54Z and 16:40:35Z (two system-clock reads on either side of the `rm`). Nothing from either entered the repository or this report.

## 15. Commands (result lines verbatim; home paths as `<H>`, WT, W)

| UTC | command | result |
|---|---|---|
| 16:09:36 | brief sha; write STARTED | `d89b5520…6e44`; `2026-10-31T16:09:36.905077+00:00` |
| 16:11 | preflight | section 1 |
| 16:12 | `git -C "<H>" worktree add -b claude/rulings-record-a42-7028 <WT> 029dfb7f1…` | `HEAD is now at 029dfb7f1 …` exit 0 |
| 16:12 | R1's file into WT and into W/7028/sab/r1-file.md; `shasum -a 256` | both `cfd9abc05544f342443bbcf90f2248f66b127b0e0459ad970bdaa3c52a44c37c` |
| 16:14 | `check_7028.py 029dfb7f1…` | `RESULT FAIL: a=FAIL … k=FAIL`, exit 1 |
| 16:14 | `check_7028.py 029dfb7f1… --file W/7028/sab/r1-file.md` | `RESULT FAIL: a=PASS b=PASS c=PASS d=PASS e=PASS f=PASS g=PASS h=FAIL i=FAIL j=FAIL k=PASS`, exit 1 |
| 16:15 | `edit_7028.py` (final run, after re-seeding R1's bytes) | `wrote 12389 bytes, 115 lines, sha 5387fb28b42f0701dc3b30529ed322d4ef2d4228f9d093871d702ce628a34d51` |
| 16:17 | instrument `--textfile <WT file>` (draft1.json) | `FAILING HITS: 5 \| by class: {'NEW': 5} \| T1 0 T2 5 \| messages 0 \| peak RSS bytes 192413696 \| seconds 90.3` |
| 16:19-16:23 | instrument on three message drafts | `FAILING HITS: 2 …`, `FAILING HITS: 1 …`, `FAILING HITS: 0 \| by class: {} \| T1 0 T2 0 \| messages 0 \| peak RSS bytes 266354688 \| seconds 79.1` |
| 16:24 | `git -C <WT> add …`; `git -C <WT> commit -q -F W/7028/screen/commit-message.txt` | `add=0`, `commit=0`; `0425d0385 exchange: record the founder's ten choices of 2026-10-29 as rulings 315 to 324` |
| 16:24 | `git -C <WT> diff --numstat 029dfb7f1… HEAD`; `diff --check` | `115	0	exchange/RULINGS_2026-10-29.md`; nothing, exit 0 |
| 16:26 | `check_7028.py 0425d0385…` | `RESULT PASS: a=PASS … k=PASS`, exit 0 |
| 16:26 | `sabotage_7028.py 0425d0385…`; eleven checker runs | eleven copies written; each run exit 1 (section 8) |
| 16:27-16:28 | instrument branch mode | `FAILING HITS: 5 \| by class: {'NEW': 5} \| T1 0 T2 5 \| messages 1 \| peak RSS bytes 246448128 \| seconds 73.5` |
| 16:28 | `cites_probe_7020.py <WT> "<H>"` (unchanged) | exit 0; head 315-324 admitted, base refused |
| 16:29:23 | `nohup bash W/7028/scripts/run_tests_7028.sh … &` | `pid=15818` |
| 16:30 | `run_lead_7028.py` | `exit 0 fails.pkl existed True exists now False`; record `FAILING HITS: 5`, message 0 |
| 16:31 | instrument on stripped-head.md; on the message as committed | `FAILING HITS: 0 \| by class: {} \| T1 0 T2 0 \| messages 0 \| peak RSS bytes 457457664 \| seconds 42.5`; `FAILING HITS: 0 \| by class: {} \| T1 0 T2 0 \| messages 0 \| peak RSS bytes 507150336 \| seconds 40.8` |
| 16:31 | `gates_7028.py /opt/homebrew/bin/python3 mac314` | `check_landing mac314 exit 1`, `archmap mac314 exit 0` |
| 16:33 | venv and pip (RECIPE §6) | `venv=0`, `pip=0`, `3.12.14 3.3.4 0.141.1` |
| 16:33 | `gates_7028.py <venv>/bin/python venv312` | `check_landing venv312 exit 1`, `archmap venv312 exit 0` |
| 16:34 | `cites_probe_7028.py <WT> "<H>"` | exit 0; head 315-324 admitted, base 029dfb7f1 refused |
| 16:34 | `check_7028.py 0425d0385… --map` | exit 0; section 8 |
| 16:34 | `tables_7028.py selfref/quotes/digits` | exit 0 each; sections 4 and 9 |

Later rows:

| UTC | command | result |
|---|---|---|
| 16:37 | `rm -r W/7028/scripts/__pycache__` | `rm=0` |
| 16:37 | instrument `--textfile W/7028/FINAL.md` (final-draft1.json) | `FAILING HITS: 15 \| by class: {'NEW': 9, 'PRIOR': 6} \| T1 0 T2 15 \| messages 0 \| peak RSS bytes 497827840 \| seconds 20.3`; each NEW row re-worded |
| 16:39 | the same (final-draft2.json) | `FAILING HITS: 6 \| by class: {'PRIOR': 6} \| T1 0 T2 6 \| messages 0 \| peak RSS bytes 492699648 \| seconds 26.0` |
| 16:40 | `headings_7028.py 029dfb7f1…` | `git grep exit 0`; maxima as section 1; `headings numbered 315 or more: []` |
| 16:40 | `rm` the two scratchpad files (slip 6) | `rm=0` |
| 16:40 | `git -C <WT> log -1 --format='%cI %aI' HEAD` | `2026-10-31T21:54:46+05:30 2026-10-31T21:54:46+05:30` |
| later | `tests_table_7028.py`; `completion_7028.py`; `index_7028.py` | section 12; COMPLETION.json; INDEX.json |

## 16. Screen of this report

`python3 -I W/6509/scripts/r241_6509.py "<H>" HEAD --textfile W/7028/FINAL.md --json W/7028/screen/final-draft2.json`, run on this file before its tests and closing sections were filled: `FAILING HITS: 6 | by class: {'PRIOR': 6} | T1 0 T2 6 | messages 0 | peak RSS bytes 492699648 | seconds 26.0`, so **NEW 0**. The first draft gave NEW 9 (final-draft1.txt), and every NEW row was re-worded in my own words. The six PRIOR rows (location, length (stripped), corpus files):
- four Markdown table header separators, each spanning 2 or 3 rows; corpus file: the main rulings file dated 2026-09-30; lengths 27 (25), 27 (25), 24 (23), 27 (25);
- two table cells of section 4 that list the review steps, len 30 (28) each; corpus file: the main rulings file dated 2026-10-17.

The closed file is screened once more into W/7028/screen/final.json, and that result line is recorded in W/7028/COMPLETION.json as `final_screen`.
