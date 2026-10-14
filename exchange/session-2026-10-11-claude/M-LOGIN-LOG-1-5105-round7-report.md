*Saved verbatim by the orchestrating hand from maker 5105's round-7 SubagentHandback message (LOGIN-LOG-1's package: door 5132's round-2 B1, B2 and A1–A5 cured, A6 and A7 left; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 11:34 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. Not carried by the round-7 cut (it is saved after it).*

MAKER 5105 — LOGIN-LOG-1 landing package, ROUND 7 — COMPLETE

## STATE
- **Clock** (`date`): opened Wed Oct 14 11:15:37 IST 2026; closed Wed Oct 14 11:30:55 IST 2026.
- **H at open:** `d7ab06c90`, porcelain 0. The brief named `cf1ba4efe`; H had moved one commit past it, and that commit touched only STATE and the cost ledger.
- **H at close:** `b376ede49`, porcelain 0. The commits in between touched no LOGIN-LOG-1 row: the cost ledger, STATE, REG-1's and STAGING-1's door reports, and J6's round-19 report. All 12 rows match H at close (12 of 12).
- **W:** `3fe1f0ee3`, porcelain 0, untouched.
- **What I wrote, and where:** only under J = `<scratchpad>/5105/land/`. Nothing in H or W. No fetch, no `gh`, no module, no container. Nothing pushed.
- **Load before the heavy steps** (`uptime`): 11:25 3.74 / 3.40 / 3.83; 11:26 3.42; 11:27 4.21; 11:29 4.44 / 4.70. Never above 8.
- **Round 6b's files are kept as `*.round6b.*`:** the nine package files and the four helpers. **Naming slip:** `free-tree-window-login1.r6b.sh` already existed; it is round 6's second intermediate pin (346f7522). So round 6b's copies take the longer suffix, and nothing was overwritten (the first copy loop stopped on the clash before writing anything).

## The rows (measured)
| row | sha256/16 | lines | last line | where |
|---|---|---|---|---|
| `DOOR-LOGIN-banner-5132.md`, re-pinned | ad41c5a73a57dec2 (was b07033467c171ff4) | 258 | REFUSED | doors |
| `DOOR-LOGIN-banner-r2-5132.md`, new | a2563473128634a1 | 207 | REFUSED | doors |
| `M-LOGIN-LOG-1-5105-round6b-report.md`, new | 7b76ef4bef7055bf | 176 | "- **Cost:** tokens unmeasured." | makers |

- Round-1 report re-cut: `git diff --numstat c9e247ee5 cf1ba4efe` on its path gives `1	1`.
- **A1, decided: round 6b's report is carried.** Main's guard reads raw `[]` and net `[]` on it; receipt-runs 0, digest-lines 0, account name 0, SSH-shape 0, `@` 0. The round-6 report stays uncarried (guard raw `['email']`, net `['email']`, SSH-shape 2).
- **Its header is a collision for the hand.** The hand's own first line says "Not carried". The makers README now discloses that at :25: "the hand wrote it before round 7 carried the report". If you re-cut that header instead, the row's pin moves and the :25 line must go, which means a re-pin.

## Counts (from carry-fixed.txt)
- **Fixed rows: 12** — 7 to doors, 5 to makers.
  - Doors: 5109 r1, 5110 r1, 5109 r2, 5110 r2, 5029 r3, 5132 r1, 5132 r2.
  - Makers: INV-5093, M r1, M r2, M round5, M round6b.
- **N_CARRIED: 15** = 12 fixed + 1 signing report + 2 READMEs.
  - Doors: 9 = 7 + signing + README.
  - Makers: 6 = 5 + README.
- **Staged:** 27 = 12 branch-side + 15. **Residue:** 29 = 27 + fix_plan + log.
- **Account name:** 6 occurrences in 4 files, unchanged.
- **Rule-36 cites:** 13 → 14, adding ruling 237 at `exchange/RULINGS_2026-10-11.md:13`. The cite is on stand-in main and on origin main `89416c7b7`. The texts now cite ruling 237, so rule 36 binds it.

## Changes, before → after (source: `DOOR-LOGIN-banner-r2-5132.md:N`)
**B1 (:143)**
- **Doors README signing row** (:24 → :25): "…as maker 5105's round 6 left it" → "…as maker 5105's round 7 left it".
- **Sweep for cut descriptors:** nothing now names an earlier cut as the one that lands. Rounds are named 3, 3b, 4, 5, 5b, 6, 6b, 7 throughout:
  - message :38 "rounds 1, 2 and 5" → "rounds 1, 2, 5 and 6b";
  - message :45 → :46 "rounds 3, 3b, 4, 5b and 6" → "rounds 3, 3b, 4, 5b, 6 and 7" (not carried);
  - makers README :24 → :26, the same change;
  - message :71 → :75 adds "and round 7 door 5132's round-2 report and maker 5105's round-6b report as a fourteenth and a fifteenth".
- **The second site** (the round-1 header's cure clause) is the hand's own re-cut. Message :58 credits it: "its B1's second site and its A4, in the hand's re-cut of door 5132's round-1 save header, which says so".

**B2 (:160)**, message :56 → :57.
- **Before:** "…in maker round 6: … controls for the tip's sealed paths, entry 40, the evidence directory, a README placeholder, the stranger-source contract and the capability ledger, rule 36's rulings file and cited lines, and the §22 seal; and the window header names its rounds."
- **After:** "…in maker rounds 6 and 6b: … controls, in round 6, for the tip's sealed paths, entry 40, the evidence directory and a README placeholder, and, in round 6b, for the stranger-source contract and the capability ledger, rule 36's rulings file and cited lines, the §22 seal's comparison and check_pins.py's refusal of the merged tree; the seal's refusal for a check_pins.py that exits 0 without printing the intact line has no control; and the window header names its rounds;"
- **New taken bullet, :58:** "- door 5132's round-2 B1, B2, A1, A2, A3 and A5, in maker round 7: the signing row names round 7's cut; the controls are credited to rounds 6 and 6b; round 6b's report is carried; the uncontrolled seal refusal is named; the doors README's "Nothing in them is changed" is scoped to the window's carry; the window header names rounds 6b and 7; and its B1's second site and its A4, in the hand's re-cut of door 5132's round-1 save header, which says so."

**A1 (:170)**
- **Carried.** Message :45 adds "M-LOGIN-LOG-1-5105-round6b-report.md, which holds the runs of controls c21 to c23b" (6 files); :38 and log entry :6 add "6b".
- **Makers README:**
  - :3 "four" → "five";
  - :5 adds the round-6b report;
  - :7 "four" → "five";
  - new row :18 with `7b76ef4bef7055bf`;
  - :21 and :23 add round 6b;
  - :25 is the new header disclosure;
  - :28 "three" → "four" reports;
  - :30 "four" → "five".

**A2 (:174)**: the uncontrolled :252 refusal is named in message :57, as above. The doors README lists no controls, so nothing changes there.

**A3 (:178)**, doors README :12: "Nothing in them is changed." → "Nothing in them is changed by the window's carry."

**A4 (:181)**: the hand's re-cut, credited at :58. No package text changed for it.

**A5 (:184)**: window header :16 "rounds 3, 3b, 4, 5, 5b and 6" → "rounds 3, 3b, 4, 5, 5b, 6, 6b and 7"; :14 "13 files" → "15 files".

**A6 (:187) and A7 (:191) are left.** Each is named by its heading in message :68–:69 and doors README :39, beside the existing A6.
- No cheap control exercises A7's real-H carry path, because no SAFE report of the guarded name exists in H.
- c16 and c24h do read the real H for the banner report, through the window's checks at :83–:89. The carry from real H first runs at the real run.

**Round 2 is carried and named.** It is named by path and its two headings verbatim, pasted from `:143` and `:160`, in three places:
- **message :40:** `The banner door, door 5132, round 2 (DOOR-LOGIN-banner-r2-5132.md): "**B1. …**" and "**B2. …**"`
- **doors README :29:** "**Two reports here end REFUSED:** door 5132, round 1 (…) …; door 5132, round 2 (`DOOR-LOGIN-banner-r2-5132.md`): "**B1. …**" and "**B2. …**""
- **banner:** "The banner door, door 5132 (`evidence/doors/login-log-1-2026-10-14/DOOR-LOGIN-banner-r2-5132.md`), in its round two: `` **B1. …** `` and `` **B2. …** ``". Double-backtick spans, because B2 contains a backtick.

New doors README row :24: `| \`DOOR-LOGIN-banner-r2-5132.md\` | 5132, the banner door | 2 | the landing package, as maker 5105's round 6b left it | … | REFUSED | \`a2563473128634a1\` |`. FIXED_NAMES gains the name.

**The fresh door** is named only by phrase, never by number:
- message :41: "The signing banner door, the fresh door ruling 237 calls for after door 5132's two refusals, read these texts before the window; its report is __BANNER_DOOR__."
- the same phrase in doors README :5, log entry :6 and the banner.
- Message law list :32 adds "and ruling 237, how a banner hold is cleared (exchange/RULINGS_2026-10-11.md:13)".
- "5139" appears **0** times in the window and the five texts.
- The by-name guard admits it: `re.fullmatch(r"DOOR-LOGIN-banner(-r[0-9]+)?-[0-9]{4}\.md", "DOOR-LOGIN-banner-5139.md")` → **True**.

**Doors README, other lines:** :3 "seven" → "eight" reports; :11 and :44 "six" → "seven" fixed files; :23 round-1 sha → `ad41c5a73a57dec2`; :38 "re-cut to the bare form" → "re-cut twice on 2026-10-14, and says so".

## Wrap (the window's rule: width 78, no line opening with a digit, list marker, `#`, `>` or `"`)
- Fill `…/DOOR-LOGIN-banner-5139.md` (25 characters): 52 lines, longest 78, bad `[]`.
- Stand-in `…/DOOR-LOGIN-banner-r0-0000.md` (28 characters): 52 lines, longest 78, bad `[]`.
- Lengths 20–44: only 39–44 break, and the 38 cap refuses those.
- **Slip, fixed:** my first draft put a comma after the fill, which broke a 38-character fill. I removed it.

## Files changed (sha16, lines)
| file | sha16 | lines |
|---|---|---|
| free-tree-window-login1.sh | 51de08f23f3f9600 | 383 |
| template | 88b9b3c525677702 | 359 |
| land-msg-login1.txt | d7f577ac22dc47dc | 82 |
| banner-login1.txt | c5961f2549475009 | 1 paragraph, 3,727 bytes, 52 wrapped lines |
| log-entry-landing-login1.txt | 23e0f364edcb77c8 | 6 |
| README-doors-login1.md | 3ca513404f85c825 | 44 |
| README-makers-login1.md | f887529b2f358d85 | 30 |
| carry-fixed.txt | fd2c2e1b0a1f0fa5 | 12 |
| carry_5105.py | 1a75e2ce27b19776 | 36 |
| quotes_5105.py | 1e27cea14365cb23 | 72 |
| pin_5105.py (the 237 cite) | 04e1bb55fdf5cebb | 35 |
| controls/rebuild_5105.py (c5 targets the INV row by name; c15 off by one from 15) | 8459b9c633a4d6a3 | 71 |
| filled d56d84227 | c787496b2b1dd9c5 | 82 |
| SUMS-login1.txt | b9dadda0b5798e1d | 35 rows |

Control copies re-derived: realrun ad7c3e06b75c47fe, s1 05cf425ee33930bb, c5 6be4dffb05d04c25, c15 3ee2e44c2b144bf4, c20 945c0c14ddd89071 (README copy 9818deda1606fcc9), and the rest.

## Window diff against round 6b (`runs/window-r6b-to-r7.diff`, 33 changed lines)
- :14 "13 files" → "15 files"; :16 the rounds, as under A5.
- :45–49, five pins:
  - BANNER d67c40d4… → c5961f25494750091f9f58284d64c0d3071febf3bff86a5be2a0974cbc65dcb6
  - LOGENTRY d1ea381c… → 23e0f364edcb77c81bbd6268a506ba6823731fa1e587176c222a5333d46ca118
  - MSG fe5df198… → d7f577ac22dc47dcbe99e4b3c38a403b185922061f9af7052d258c9e83d9661a
  - README_DOORS e87c9600… → 3ca513404f85c825408525577407a8ed4c1173205411ca5e8137e03f3fb80e53
  - README_MAKERS 91f990c0… → f887529b2f358d8592b70cb2dd1aa47b6004443f76e591f066102fa7d94d2725
- :56–57 and :59: the carry comment names round 2's report and round 6b's.
- :67 the 5132 row → `ad41c5a7…5f28`; +:68 `a2563473…0a90c … DOOR-LOGIN-banner-r2-5132.md evidence/doors/… REFUSED`; +:73 `7b76ef4b…c7d8 … M-LOGIN-LOG-1-5105-round6b-report.md evidence/makers/… - **Cost:** tokens unmeasured.`
- :75–77: `= 12` rows; FIXED_NAMES gains both names; `N_CARRIED=15   # 12 fixed reports, the signing banner door's report, and the two READMEs (9 under ED, 6 under EM)`.
- +:221: `('exchange/RULINGS_2026-10-11.md', 13, '**Ruling 237 — '),`
- :303: `!= 9` with "(9 under {ED}, 6 under {EM})".
- `bash -n` exit 0.

## Runs (window 51de08f2)
**s6 dry run:** exit 0. Its diff against round 6b's capture, with shas masked:
```
<   rule 36: 13 cited lines open as cited, on main at this base
>   rule 36: 14 cited lines open as cited, on main at this base
>   carried: evidence/doors/login-log-1-2026-10-14/DOOR-LOGIN-banner-r2-5132.md  <sha>  pii []
>   carried: evidence/makers/login-log-1-2026-10-14/M-LOGIN-LOG-1-5105-round6b-report.md  <sha>  pii []
<   staged: 25 paths = 12 branch-side + 13 carried records; …
>   staged: 27 paths = 12 branch-side + 15 carried records; five sealed, admitted; the working tree equals the index
< DRY RUN — nothing written. Would insert 45 banner lines + 1 blank (+46 -0) …
> DRY RUN — nothing written. Would insert 52 banner lines + 1 blank (+53 -0) …
```
These lines are otherwise identical to round 6b's: "§22: check_pins.py prints the seal intact (5 blocks); the derived manifest and CANON_SECTION22_SHA256 are both d405f18b12f75b8d".

**s5 dry run:** exit 1. `REFUSE: main's last migration is 0132, not REG-1's 0133, so this is not LOGIN-LOG-1's turn`

**Real run, tw10:** exit 0.
```
  staged: 27 paths = 12 branch-side + 15 carried records; five sealed, admitted; the working tree equals the index
  fix_plan: +53 -0   log: +6 -0   (removed must be 0)
  residue: 29 lines (the staged branch-side files and carried records + fix_plan + log), as expected
READY — …
```
- Commit `bc8be21e72ad07e253147d3a4c305582d922d737`.
- `check_landing.py --base d56d84227 --head HEAD`: exit 0. "29 path(s)", sealed ✓ 5, append-only ✓, trailers ✓, digests ✓ 0, "person-data: ✓ clean over 2622 added line(s) in 29 file(s)", "check_landing: ✓ all five checks clean".
- Read-back:
  - 52 banner lines, longest 78, 0 bad openers;
  - evidence holds 9 files under doors and 6 under makers;
  - the carried round-6b, round-2 and round-1 reports hash 7b76ef4bef7055bf, a2563473128634a1 and ad41c5a73a57dec2.

**Message:**
- `check_landing.py --message`: exit 0, printing "founder 2026-10-13 · rulings 259 (class 6) and 270 (exchange/RULINGS_2026-10-13.…".
- `interpret-trailers --parse`: `Landing-Basis Claude-Session Co-Authored-By`.
- The last blank line is line 79 of 82.

**Guard:**
- message raw `['email']`, net `[]` (the trailer address, the one exemption);
- banner, entry and both READMEs raw `[]`, net `[]`;
- 12 rows: net-dirty `[]`, raw-dirty `[]`, receipt-runs 0, digest-lines 0.

**Quotes:** `failures []`. Every 5132 heading appears once in each text that names it:
- r1 B1 and B2, and r2 B1 and B2: once each in the message, the banner and the doors README;
- r1 A6, r2 A6 and r2 A7: once each in the message and the doors README.

## Controls (28 runs, each exit 1; the window's own string)
- c1 `REFUSE: HEAD d56d84227 != 025aa6b5c`
- c2a `REFUSE: main's last migration is 0132, not REG-1's 0133, so this is not LOGIN-LOG-1's turn`
- c2b `REFUSE: main holds REG-1's register entry heading 0 times, not once, so this is not LOGIN-LOG-1's turn`
- c3 `REFUSE: main already holds 2 of LOGIN-LOG-1's 2 register lines`
- c4 `REFUSE: exchange/session-2026-10-11-claude/DOOR-LOGIN-banner-5132.md in the hand's checkout is not the pinned bytes`
- c5 `REFUSE: exchange/session-2026-10-11-claude/INV-LOGIN-LOG-1-5093.md does not end with its pinned last line`
- c6 `REFUSE: a push URL of origin is not the GitHub remote: https://github.com/someone-else/platform.git`
- c7 `REFUSE: a push URL of origin is not the GitHub remote: <J>/controls/elsewhere.git`
- c8 `REFUSE: git rewrites origin to <J>/s6-remote.git (a url.<base>.insteadOf), which is not the GitHub remote`
- c9 `REFUSE: the message differs from the pinned bytes beyond its two fills`
- c10 `REFUSE: a conflict marker is left in exchange/CHECKER_CHANGES.md`
- c11 `REFUSE: main moved a sealed path since e397136c595aa51ca14dbf7da33827b55ab3850f, so the unit's seal must be re-derived first: .gitignore`
- c12 `REFUSE: the message's basis does not open with the founder's dated word of ruling 274: unattended · rulings 259 (class 6) and 270 (exchange/RULINGS_20…`
- c13 `REFUSE: this python3 does not import bcrypt 5.0.0, so the gate's oracle would fail on import; install bcrypt==5.0.0 in it (ruling 270's pin) and record that before the gate`
- c14 `REFUSE: the banner door's basename is 43 characters; the banner's wrap admits at most 38`
- c15 `REFUSE: the carried records are 15 files, not 16 (9 under evidence/doors/login-log-1-2026-10-14, 6 under evidence/makers/login-log-1-2026-10-14)`
- c16 `REFUSE: DOOR-EM1-banner-r2-5122.md is not a LOGIN-LOG-1 banner door report (DOOR-LOGIN-banner[-rN]-NNNN.md)`
- c17 `REFUSE: the tip's sealed paths are not the five`
- c18 `REFUSE: main already holds a register entry 40`
- c19 `REFUSE: main already holds an evidence directory for LOGIN-LOG-1`
- c20 `REFUSE: __BANNER_NAME__ is not exactly once in <J>/controls/README-doors-c20.md`
- c21 `REFUSE: the tip changes the stranger-source contract or the capability ledger`
- c22 `REFUSE: exchange/RULINGS_2026-10-13.md is not on main at its pinned bytes (rule 36)`
- c22b `REFUSE: exchange/STANDING_AUTHORITY.md:143 does not open '**36 · '`
- c23 `REFUSE: the merged tree's §22 manifest and seal are not the unit's d405f18b12f75b8d: d405f18b…208e d405f18b…208e`
- c23b `REFUSE: evals/check_pins.py refuses the merged tree:`, followed by check_pins' `• §22 seal: ✗ THE PIN AND ITS OWN MANIFEST DISAGREE`
- **c24, new** (BANNER_DOOR `DOOR-LOGIN-banner-r2-5132.md`; H_DRY `controls/hdry5`, a copy of hdry3 whose r2 file has `\nSAFE\n` appended so it reaches the name guard): `REFUSE: DOOR-LOGIN-banner-r2-5132.md would overwrite a carried file` (window :90)
- **c24h, new** (the same name, read from the real H, read-only): `REFUSE: the report does not end SAFE: exchange/session-2026-10-11-claude/DOOR-LOGIN-banner-r2-5132.md` (window :86)

Capture sha16:
- c1 02d370ecd84a5be0, c2a cead9a3af20b437c, c2b 6114b87dede52110, c3 c37397d1d4f5739d, c4 1aa8e9a0f83953c5, c5 e1970fa47af893d7, c6 91036ada94cf8b77
- c7 278af7479e853f84, c8 274ed2813c7653fe, c9 55a60a9215fd6f7d, c10 79a54f8676f0e547, c11 68173077eee96d60, c12 aac81091bec20ca2, c13 aac35309d1de0ec1
- c14 cab91e3fc6843d17, c15 6340e2d25e195be9, c16 02d2dc16f30012fd, c17 941d6a255b265e78, c18 97c4923000404cee, c19 4ab2ae187bec14a5, c20 4dec6a285fe44066
- c21 6cbe7559cafc413b, c22 97ec554c59135cb1, c22b 53713a2db4810698, c23 4e4390f234f6fdfa, c23b ab98f82f298b298b, c24 1e13a4dbfdf420aa, c24h 4798b6bb201a3b29

Round 6b's captures are under `controls/r6b-291feb96/`.

## Re-freeze sweep (ruling 237; from the package files and carry-fixed.txt)
**Moved** (round-7 line numbers):
- **message:** :32 (ruling 237), :38, :40 (new), :41, :44, :45, :46, :57, :58 (new), :67–:69, :75;
- **banner:** the round-2 sentence, "round-one and round-two reports", the "signing" clauses, the fresh-door clause, "four reports" (makers);
- **log entry:** :6;
- **doors README:** :3, :5, :11, :12, :23, :24 (new), :25, :29, :38, :39, :44;
- **makers README:** :3, :5, :7, :18 (new), :21, :23, :25 (new), :26, :28, :30.

**Left, checked and still true:**
- **message:**
  - :5 "12 files … +377 −21";
  - :7 "twelve paths";
  - :9 "two files";
  - :12 "ten files";
  - :35 "Each of those four reports ends SAFE";
  - :36–:37 and :39, the round-1 line, whose "round 3" and "round 5b" sit inside verbatim headings;
  - :49–:56;
  - :72 "round 5's dry run … 23 paths = 12 + 11", attributed to round 5 and sitting in the carried round-5 report;
  - :80, the basis's "four files".
- **banner:** "twelve files", "ten files", the code doors' "four reports", the round-1 sentence.
- **log entry:** :4.
- **doors README:** :10, :22, :27, :31 ("The four door reports on the unit end SAFE"), :34, :35 ("twelve files"), :37, :41 ("Two of these reports" carry the account name: 5109 r1 and 5110 r1).
- **makers README:** :14–:17, :22, :24.

## For the hand
1. **Round 6b's report header** says "Not carried". The makers README :25 discloses it; your alternative is to re-cut the header, which moves the row and means a re-pin.
2. **Message :46 and makers README :26** name round 7's report as "in the hand's checkout and not carried". That is true once this report is saved.
3. **Ruling 237** is now cited, so rule 36 binds its line at the real run. The window checks it: 14 cited lines.
4. **The fresh door's** BANNER_DOOR at the real run will be `exchange/session-2026-10-11-claude/DOOR-LOGIN-banner-5139.md`. It must end SAFE. The window fills it, and the wrap is clean for it.

## Not established
- The real main of LOGIN-LOG-1's turn.
- Whether the gate's python3 has bcrypt 5.0.0.
- CI, Python 3.12, a Docker build.
- Module runs on a tree holding records 12–15; only round 5's module runs exist.
- The real-H carry path (A7), which first runs at the real run.
- The fresh door's verdict.

**Revert:** copy each `*.round6b.*` over its live name (9 package files and 4 helpers); `pin_5105.py` loses one line (the 237 cite). Nothing is committed to any repository except scratch stand-ins and the tw10 throwaway.
**Branch sha pushed:** none. `claude/login1-5105` stays at `3fe1f0ee34251950c2c5ffa2f83541cf2a7b320c`.
**Cost:** tokens unmeasured.
