*Saved verbatim by the orchestrating hand from maker 4956's round-18 SubagentHandback message (J6's package: door 5133's round-3 B1, B2 and A1–A3 cured; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 11:10 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed.*

# MAKER 4956, round 18: door 5133's round-3 B1, B2 and A1–A3 cured

Round 18 is done and nothing failed: the dry run exits 0, all three controls you asked for (plus one extra, n8) refuse, check_landing exits 0, and the guard is clean. The one surprise was the banner wrap: my first wording put "13's" at the start of a line, so I reworded one phrase (see B2).

Worker 4956, report-only. This round touched the package only:
- no branch commit, nothing pushed;
- no fetch, no `gh` write;
- nothing written in H or W;
- no module, no container.

**State at the end.** W is at HEAD `ef62f2a2f6538ad237b2e2d2907d3a5cd246541e`, porcelain 0. H is at HEAD `63ec99313` (the hand's commits), porcelain 0.

**Clock** (`date`): 10:59:37 to 11:06:47 IST, 2026-10-14. The 1-minute load was 5.28 at open, 4.82 to 5.23 before the dry run, and 3.66 to 4.80 for the controls.

**Abbreviations:** `<S>` = the session scratchpad; `<L>` = `<S>/4956/land`; `J` = `H/exchange/session-2026-10-11-claude/journeys`.

Round 17's package is kept at `<L>/r17/` (19 files, copied with `cp -p`).

## The record, measured by me

| report in `J` | sha256 | lines | last line |
|---|---|---|---|
| `DOOR-J6-banner-r2-5133.md` | `8d3ee5f6929aba00dcf802160a622d496a5eebe2bc328857c34b40e75c658971` | 167 | `SAFE` |
| `DOOR-J6-banner-r3-5133.md` | `187a096466c6107df4cdd0182fe19dc2abe1f6a8d5095ed0af7dedaec4c575c1` | 119 | `REFUSED` |
| `DOOR-J6-banner-r2-5129.md` | `1827d5330653953743439b75775158f717a7bc91bed86bcf2a02c4e0890c7c65` | 155 | `REFUSED` |

- **r2-5129 header.** Its sha matches your correction, `1827d53306539537`. Line 1 now reads "under ruling 237 a fresh door, door 5133, reviewed the next cut". It also discloses the change: "its classification clause was shortened at 10:59 IST on door 5133's round-3 A3, the earlier wording in commit 913ccbcc4". Its headings at `:3` and `:121` are unmoved; the round-15 quote block passes, 9 checked, 0 failures.
- **Guard.** All three files: raw `[]`, net `[]`, 0 receipt-shaped runs, 0 digest lines, 0 account name.

**`carry-fixed.txt`** (sha16 `c4e2f017bcb64c0e`) has **48 rows**:
- 35 under doors, by last line: 29 `SAFE`, 5 `REFUSED`, 1 `READ — awaiting heavy ok`.
- 13 under makers.

**Re-derived totals** (they match the hand's figures):
- doors directory: 35 fixed + the signing report + README = **37**;
- makers directory: 13 fixed + `MAKER_R13` + README = **15**;
- in all: **52** = 50 reports + 2 READMEs.

**Saved J6 files.** `J` holds 54. The 48 rows plus 6 excluded files make 54. The excluded six are maker rounds 11, 13 (the `MAKER_R13` input), 14, 15, 16 and 17. The round-18 report and `DOOR-J6-banner-r4-5133.md` are not yet saved; `carry_4956.py` now excludes both.

## Each change, before → after, with its source

### B1: the signing row

Source, `sed -n '77p' J/DOOR-J6-banner-r3-5133.md`:
`**B1. Doors README `:53`, the signing banner door's row, says that door read "the landing package, as maker 4956's round 16 left it". The package it reads is round 17's.**`

- **Doors README, now `:55`:** "the landing package, as maker 4956's round 16 left it" → "the landing package, as maker 4956's round 18 left it".

### B2: door 5133's rounds 2 and 3 carried, and every universal sentence scoped

Source, `sed -n '84p'`:
`**B2. The texts say every door report on this unit is carried, but door 5133's round 2 is saved at `J` and is not carried.**`

**The window's carry, `:89` → `:89–91`:**
```
- 9938fc62ae1d7daa7f97c1cb07aace166cf38d83f93ac41a452498ee37f90f65 exchange/session-2026-10-11-claude/journeys/DOOR-J6-banner-r2-5129.md evidence/doors/j6-2026-10-14 REFUSED
+ 1827d5330653953743439b75775158f717a7bc91bed86bcf2a02c4e0890c7c65 exchange/session-2026-10-11-claude/journeys/DOOR-J6-banner-r2-5129.md evidence/doors/j6-2026-10-14 REFUSED
+ 8d3ee5f6929aba00dcf802160a622d496a5eebe2bc328857c34b40e75c658971 exchange/session-2026-10-11-claude/journeys/DOOR-J6-banner-r2-5133.md evidence/doors/j6-2026-10-14 SAFE
+ 187a096466c6107df4cdd0182fe19dc2abe1f6a8d5095ed0af7dedaec4c575c1 exchange/session-2026-10-11-claude/journeys/DOOR-J6-banner-r3-5133.md evidence/doors/j6-2026-10-14 REFUSED
```

**Round 3's two headings.** Both are verbatim, with only the verdict word and a round descriptor beside them, in three places:
- **Message `:49`:** "… Its round 2, evidence/doors/j6-2026-10-14/DOOR-J6-banner-r2-5133.md, ends SAFE. Its round 3, evidence/doors/j6-2026-10-14/DOOR-J6-banner-r3-5133.md, ends REFUSED: "<B1>", "<B2>". The banner door's report that signed these texts is __BANNER_DOOR__."
- **Banner:** "…; its round two, `…/DOOR-J6-banner-r2-5129.md`, REFUSED: "<5129 r2 B1>"; and door 5133's round three, `evidence/doors/j6-2026-10-14/DOOR-J6-banner-r3-5133.md`, REFUSED: "<B1>", "<B2>". Door 5133's rounds one and two, `…/DOOR-J6-banner-5133.md` and `…/DOOR-J6-banner-r2-5133.md`, SAFE, are carried there too, and the banner door's report that signed, `__BANNER_DOOR__`, is carried at run time;"
- **Doors README `:57`:** "Five of these reports end REFUSED. … The fifth is door 5133's round 3, `DOOR-J6-banner-r3-5133.md`: "<B1>", "<B2>"."

**Two new table rows,** each "what it read" taken from that report's own heading:
- `:53` `| `DOOR-J6-banner-r2-5133.md` | 5133, the banner door | 2 | the landing package, as maker 4956's round 16 left it | J6's landing package (maker 4956's round-16 cut) | SAFE | `8d3ee5f6929aba00` |`. Its heading (`sed -n '3p'`) is `# DOOR 5133, round 2: … (maker 4956's round-16 cut)`.
- `:54` `| `DOOR-J6-banner-r3-5133.md` | 5133, the banner door | 3 | the landing package, as maker 4956's round 17 left it | J6's landing package (maker 4956's round-17 cut) | REFUSED | `187a096466c6107d` |`. Its heading is `# DOOR 5133, round 3: … (maker 4956's round-17 cut)`.

**The universal sentences, scoped:**
- **Banner:**
  - Before: "Under rule 38 every door report on this unit is carried in that directory, one read with no verdict and four refusals among them:"
  - After: "Under rule 38 every door report on this unit that the hand saved before this cut is carried in that directory, one read with no verdict and five refusals among them:"
  - My first wording was "saved before this cut". The wrap check refused it: a line opened "> 13's.**", inside round 1's B3 quote. "that the hand saved before this cut" passes for both fills, and it matches the message's wording.
- **Entry:**
  - Before: "every door report on this unit (33, the four refusals, …, and one read with no verdict and door 5133's round 1 among them) and the banner door's report are carried under `evidence/doors/…`,"
  - After: "every door report on this unit saved before this cut (35: the five refusals, door 5129's rounds 1 and 2 and door 5133's round 3 among them, and, among them, one read with no verdict and door 5133's rounds 1 and 2, SAFE) is carried under `evidence/doors/j6-2026-10-14/`, the banner door's report that signed is carried there at run time, and …"
- **Message `:52`:**
  - Before: "every door report on this unit that the hand saved there, 33 files, the four that end REFUSED (…), and the one read that ends with no verdict and door 5133's round 1 among them, then the banner door's report that signed, and README.md (35 files);"
  - After: "every door report on this unit that the hand saved there before this cut, 35 files, the five that end REFUSED (door 5129's rounds 1 and 2 and door 5133's round 3 among them) and, among them, the one read with no verdict and door 5133's rounds 1 and 2, SAFE; then the banner door's report that signed, carried at run time; and README.md (37 files);"
  - This wording also takes door 5133's round-2 A2 (the one-item parse). I took it in passing and did not name it in the message.
- **Doors README `:3`:**
  - Before: "here that is every door report on this unit."
  - After: "here that is every door report on this unit saved before this cut, and the banner door's report that signed, which the window carries at run time."
- **Doors README `:5`:**
  - Before: "The thirty-three door reports … saved at `…/journeys/`, door 5129's rounds 1 and 2 as the banner door, each REFUSED, and door 5133's round 1, the banner door's third read, SAFE, among them, and the banner door's report that signed this package."
  - After: "The thirty-five door reports … saved at `…/journeys/` before this cut, door 5129's rounds 1 and 2 as the banner door, each REFUSED, and door 5133's rounds 1 and 2, each SAFE, and its round 3, REFUSED, among them, and the banner door's report that signed this package, which the window carries at run time."
- **Doors README `:59`:**
  - Before: "**The banner door's third read.** Door 5133's round 1, `DOOR-J6-banner-5133.md`, ends SAFE."
  - After: "**Door 5133's rounds 1 and 2.** Its round 1, `DOOR-J6-banner-5133.md`, and its round 2, `DOOR-J6-banner-r2-5133.md`, each end SAFE."

**What remains of the old universal wording:** "every door report on this unit is carried" now appears only inside round 3's quoted B2 heading (message, banner, doors README).

**Counts:**
- message `:54`: "50 files: 48 reports … 35 under" → "52 files: 50 reports … 37 under";
- message: "these 50 records" → "these 52 records";
- message `:67`: "four records fewer than the round-16 cut" → "six records fewer than the round-18 cut" (46 against 52);
- doors README `:3`: thirty-four → thirty-six reports;
- doors README `:5`, `:13` and `:82`: thirty-three → thirty-five.

### A1: the not-carried lists made complete (rounds 11 and 14 to 18)

Source, `sed -n '101p'`: `- **A1. Maker 4956's round-17 report is saved at `J` and appears in no list.**`

- **Message `:54`:** "Maker 4956's round-11 report, on this package's first cut, its round-14 report, …, and its round-16 report, on its round-16 cut, are at" → "Maker 4956's round-11 report, on this package's first cut, and its reports of rounds 14 to 18, each on that round's cut, are at".
- **Makers README `:40`:** the same form: "… and its reports of rounds 14 to 18, each on that round's cut; the texts rest on none of their words."
- **Window header `:16–18`:** "except maker 4956's reports of rounds 11 and 14 to 18 … 52 files, 37 doors and 15 makers".
- **Window carry comment `:63`:** "or those of rounds 14 to 18".

### A2

Source, `sed -n '104p'`: `- **A2. Doors README `:14`'s "Nothing in them is changed" now sits beside `:55`'s disclosure that two save headers were re-cut.**`

- **Doors README `:14`:** "Nothing in them is changed." → "Nothing in them is changed by the carry."
- **Makers README:** its identical line is unchanged; its files were not re-cut.

### A3: the hand's second re-cut, covered by the README sentence

Source, `sed -n '107p'`: `- **A3. The round-2 5129 header's classification restates ruling 237's procedure in near-option words, without quotation marks.**`

- **Doors README `:57`:**
  - Before: "Their save headers were re-cut by the hand on 2026-10-14 to the bare form, each header saying so."
  - After: "Their save headers were re-cut by the hand on 2026-10-14 to the bare form, and the round-2 report's once more to shorten its classification, each header saying so."
  - Both re-cuts are disclosed in the header itself, as checked above.
- **Message `:61`, new bullet:** `- door 5133's round-3 "<A1>" and "<A2>" are taken in maker 4956's round 18, and its "<A3>" by the hand, who shortened that header's classification;`. Each heading is verbatim, as pasted above.

### Other changes
- **Guard range:** `free-tree-window-j6.sh:196-207` → `:198-209`, in message `:62` and doors README `:69`. Re-derived: `:198` opens the settings-guard comment, `:208` is its `print`, `:209` is `PY`.
- **Window:**
  - `:115` 46 → 48 rows; `FIXED_NAMES` gains `DOOR-J6-banner-r2-5133.md` and `DOOR-J6-banner-r3-5133.md` (49 names); `:117` `N_CARRIED=50` → `52` (37/15);
  - `:130` comment: "… and door 5133's rounds 1 to 3";
  - `:353` ED check 35 → 37.
- **Edit mechanics:** `<L>/edit_r18.py` (each replacement asserted to match once), then two `sed -i ''` edits: the guard range (1 hit each in the message and `readmes_4956.py`) and the banner wording (1).

## Wrap at 78 for the round-4 fill

`evidence/doors/j6-2026-10-14/DOOR-J6-banner-r4-5133.md`, run through the window's own rule:
```
names DOOR-J6-banner-r4-5133.md 0 | placeholder 1 | fill present False
  lines 73 longest 78 bad [] fill on one line: True @: 0
```
- The stand-in fill gives the same result: 73 lines, `bad []`.
- `DOOR-J6-banner-r4-5133` appears 0 times in all five texts and in the window.

## Re-freeze sweep

- **"this cut" occurrences:** message 1 (`:52`), banner 1, entry 1, doors README 2 (`:3`, `:5`), window header 1. Each means the cut that lands.
- **"last cut"** appears only inside 5129 round 2's quoted B1.
- **"round 16 left it"** appears only inside round 3's quoted B1 and in the `DOOR-J6-banner-r2-5133.md` row. "round 18 left it" appears once, in the signing row.
- **Moved sentences:** message `:49`, `:52`, `:54`, `:61`, `:62`, `:67`; banner; entry; doors README `:3`, `:5`, `:13`, `:14`, `:53–55`, `:57`, `:59`, `:69`, `:82`; makers README `:40`; window as listed. Every other sentence is unchanged from round 17, and the counts derive from `carry-fixed.txt` as above.

## Window diff (round 17 → round 18)

New window: `ba417f4286a326e553dccc5696236446a425647a57905ebf64c649b772e63655`, 444 lines, `bash -n` exit 0. The diff is in `<L>/r18-window.diff` (50 lines, `3f29ee20b1a0adb8`):
- **`16,18c`:** header.
- **`51,55c`:** pins, `PIN_BANNER=609151c59d6289d19f8880af9a35f060ae97c12b37782f72690977ef29511f08`, `PIN_LOGENTRY=f70623684f864a5e8ed1f378a8c0b7bbb1a9aa598b4676c86a63badca835dea8`, `PIN_MSG=ffac4bef4a04c42c9b0d2a1470a013669ca6a733b709fe50175775059153c6a8`, `PIN_README_DOORS=cbc25a87c837d28f84c9780f6f1e2168fae7c0df7e5ec1f1218da961f8bf7bc7` and `PIN_README_MAKERS=77e6fd23ea48c7ba9e140e064ea91682e7718958e765c871bba87a312221d851`.
- **`61,63c`:** carry comment.
- **`89c89,91`:** the three rows above.
- **`113,115c115,117`:** 48 rows, `FIXED_NAMES`, `N_CARRIED=52`.
- **`128c130`:** comment.
- **`351c353`:** 37.

`PIN_HANDOFF`, `PIN_RESOLVER`, `PIN_RULINGS13`, the 18 `CITES` and the other 45 rows are unchanged.

## Dry run

A fresh clone of the stand-in (`<L>/r18-dry`, HEAD `850569f16`), with the real H, `BANNER_DOOR=…/DOOR-EM1-banner-r2-5122.md`, and the re-filled message (`4c713a2e42f4569a`):
- `exit=0`;
- 52 `carried:` lines, each `pii []`;
- the clone's porcelain is 0, and no `dry.*` directory is left;
- the capture is `runs/r18-dry-realH.txt` (84 lines, `cb62e49987b420df`).

The diff against `runs/r17-dry-realH.txt`, in full:
```
49c49,51  DOOR-J6-banner-r2-5129.md 9938fc62ae1d7daa -> 1827d53306539537; + DOOR-J6-banner-r2-5133.md 8d3ee5f6929aba00 pii []; + DOOR-J6-banner-r3-5133.md 187a096466c6107d pii []
59c61     doors README 59e57293bb63a2d9 -> 53cfc80a70e36b54
74,76c76,78  makers README efabd8fd4898cf06 -> e5c71dfef2115b41; "staged: 61 paths = 11 branch-side + 50 carried records" -> "63 paths = 11 branch-side + 52 carried records"; 65 banner lines + 1 (+66) -> 73 + 1 (+74)
```
These are identical to round 17: the merge (tree `81b84e709807`, the four files), the resolver, `PIN_HANDOFF`, the branch side, `check_source`, rule 36, the state-file line, and the banner's last line.

## Controls (`<L>/controls18/`)

Each ends `exit=1` with the window's own string:
- **p1, the message one word off:** `REFUSE: the message differs from the pinned bytes beyond its two fills`
- **p2, one byte appended to the new row `DOOR-J6-banner-r3-5133.md`** (an `H_DRY` copy of 48 rows + 2 inputs = 50 files): `REFUSE: exchange/session-2026-10-11-claude/journeys/DOOR-J6-banner-r3-5133.md in the hand's checkout is not the pinned bytes`
- **p3, a REFUSED row pinned SAFE** (the derived window differs on 2 lines): `REFUSE: exchange/session-2026-10-11-claude/journeys/DOOR-J6-c-r4-5042.md does not end with its pinned last line`
- **n8, extra:** door 5133's round 2, round 17's input, passed as the input again: `REFUSE: the banner already names DOOR-J6-banner-r2-5133.md`

## check_landing, trailers, guard, quotes, SUMS

- **check_landing.** `controls18/msg-r4-5133.txt` is filled with `89416c7b7` and the round-4 path; 0 `__` left. `PYTHONDONTWRITEBYTECODE=1 python3 -P H/evals/check_landing.py --message …` gives `exit=0` (in `runs/check-landing-r18.txt`, captured without a pipe).
- **Trailers.** `git interpret-trailers --parse` gives `Landing-Basis`, `Claude-Session`, `Co-Authored-By`. The message is 78 lines, and its last blank line is 75.
- **Guard over the five texts:**
  - message: raw `['email']`, net `[]`;
  - banner (round-4 fill, wrapped), entry and both filled READMEs: `[]` / `[]`;
  - all five: 0 SSH spellings, 0 account name, 0 receipt runs, 0 digest lines.
- **Guard over the 48 rows:** 0 raw-dirty, 0 net-dirty, 0 SSH spellings, 0 digest lines. Two figures are unchanged from round 17:
  - 16 files carry the account name, the class already disclosed;
  - the scan flags 3 43-character runs; they are the same identifier-shaped strings as before.
- **Quotes** (`quotes_4956.py`):
  - `checked 24 failures []`;
  - round 14: `22 failures []`;
  - round 15: `9 failures []`;
  - round 16: `10 failures []`;
  - `round-18 quotes checked 7 failures [] lines [77, 84, 101, 104, 107, 3, 3]`.
  - B1 and B2 each appear once in the message, the banner and the doors README. A1 to A3 appear once each in the message. The two heading phrases appear once each in the doors README.
- **SUMS.** `sums_4956.py` adds `edit_r18.py` and `controls18/*.sh`, and gives `39 rows`. A recompute gives `rows 39 failing []`.

## Files changed in `<L>` (lines, sha16)

| file | lines | sha16 |
|---|---|---|
| `free-tree-window-j6.sh` | 444 | `ba417f4286a326e5` |
| `free-tree-window-j6.template.sh` | 380 | `d01da69507313594` |
| `land-msg-j6.txt` | 78 | `ffac4bef4a04c42c` |
| `banner-j6.txt` | 1 | `609151c59d6289d1` |
| `log-entry-landing-j6.txt` | 6 | `f70623684f864a5e` |
| `README-doors-j6.md` | 82 | `cbc25a87c837d28f` |
| `README-makers-j6.md` | 44 | `77e6fd23ea48c7ba` |
| `carry-fixed.txt` | 48 | `c4e2f017bcb64c0e` |
| `SUMS-j6.txt` | 39 | `57b79273b1cafc49` |
| `carry_4956.py` | 28 | `8dd6594547c71868` |
| `readmes_4956.py` | 153 | `5a6050324bf9a304` |
| `quotes_4956.py` | 101 | `e2317ceec4f146e6` |
| `sums_4956.py` | 10 | `7f508dbcadcc02b0` |
| `edit_r18.py` (new) | 100 | `c1fae7e84ad67d39` |
| `filled/land-msg-j6.standin-850569f16.txt` | 78 | `4c713a2e42f4569a` |
| `controls18/window-refused-pinned-safe.sh` (new) | 444 | `50cb4d86eca80edc` |
| `runs/r18-dry-realH.txt` (new) | 84 | `cb62e49987b420df` |
| `r18-window.diff` (new) | 50 | `3f29ee20b1a0adb8` |

`derive_4956.py`, `pin_4956.py`, `resolve_4956.py` and `fill_4956.py` are `cmp`-equal to `r17/`.

## For the hand, and not established

- **A stale clause in a carried header.** Line 1 of `DOOR-J6-banner-r2-5133.md` says "this file is the report J6's window takes as its banner-door input and carries at run time". From this round it is a fixed row, not the input. The header is the hand's, so I did not touch it. A records door may flag it, and the cure is a disclosed re-cut, as with 5129's headers. Re-cutting it moves its row's pin.
- **Not established:**
  - door 5133's round 4 (the window refuses it unless it ends SAFE);
  - the real main at J6's turn (main is now `4de20a160` per door 5133's round 3);
  - the hand's clone construction (5133's round-1 A1).

## Revert and push

**Revert:** `cp -p <L>/r17/banner-j6.txt <L>/r17/carry_4956.py <L>/r17/carry-fixed.txt <L>/r17/free-tree-window-j6.sh <L>/r17/free-tree-window-j6.template.sh <L>/r17/land-msg-j6.txt <L>/r17/log-entry-landing-j6.txt <L>/r17/README-doors-j6.md <L>/r17/README-makers-j6.md <L>/r17/readmes_4956.py <L>/r17/sums_4956.py <L>/r17/SUMS-j6.txt <L>/r17/quotes_4956.py <L>/`, then re-fill the stand-in message with `fill_4956.py 850569f16 DOOR-EM1-banner-r2-5122.md <L>/filled/land-msg-j6.standin-850569f16.txt`.

**Branch sha pushed:** none. W stays at `ef62f2a2f6538ad237b2e2d2907d3a5cd246541e`.

