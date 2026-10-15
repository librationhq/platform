*Labelled copy made by maker 5092 at 02:38:30 IST, 2026-10-14, for MB-1's landing: the original is `exchange/session-2026-10-11-claude/journeys/INV-MB1-STATUS-5073.md` in the orchestrating hand's checkout, committed on its local session branch at `35ffbfaad` (2026-10-13 03:14:58 IST; not pushed), sha256 d0c67f90f6c567d3a638dc5d0c7e982e9b50674691c868ba815bccf9fdb12649. The person-data guard (`packages/spine/pii.py`, which check 5 of `evals/check_landing.py` applies to every added line) refuses the original, so this copy replaces exactly 1 occurrence of the Codex lane's commit-author address (an email address the person-data register does not admit) by `[address redacted]`; nothing else differs.*

*Saved verbatim by the orchestrating hand from worker 5073's SubagentHandback message (INV-MB1-STATUS, the report-only investigation of MB-1 before it re-enters the queue; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 01:52 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# INVESTIGATOR 5073: MB-1 ("the receipt door"): what it is, its state, its doors, the Codex cure, and its place in the queue

Worker 5073. Report-only. I edited nothing, committed nothing, pushed nothing, fetched nothing, ran no `gh`, ran no test and started no container. I spawned no agents. My scratch files are only under my scratchpad (`h/`, `mf-*/`, `mf.sh`, `f-*.txt`, `t-*.txt`, `ss-main.json`, `j1-main.py`, `bound*.txt`, `mt-direct.txt`).

## Opening (measured)
- **Clock** (`date`, IST): started Mon Oct 12 01:36:11; last reading 01:49:19.
- **H:** `git -C H log --oneline -1` printed `a2eed0dfb Integrate the reviewed delivery-receipt matrix (DL1) (#323)`. `rev-parse main` gives `a2eed0dfb42a3…`.
- **C:** tip `e884b36e9`.
- **MB-1's branches** (`for-each-ref`, local refs; no fetch):
  - `claude/mb1-receipt-door-build-4795` = `ed1a78abb`, and `origin/…` = `ed1a78abb`. The origin reflog has two entries: `update by push` 2026-10-01 12:03:20 +0530 (`c9d9b1cc2`) and 2026-10-02 20:11:11 +0530 (`ed1a78abb`).
  - `claude/mb1-receipt-door-witness-4766` = `604cfc7d1`, the same on origin.
- **Neighbour tips, read 01:40:47** (`rev-parse --short`): appeals `d099d4a21`, wire `c942de956`, J6 `ba6d5cdf7` (it has moved since 5067's `5bb80cadc`), EM-1 `df4ffa791`, EM-2 `3d383b9d4`. Read later: the EM-1 re-cut `claude/em1-recut-5072` = `50385f18f` at 01:48 (live, moving), QG-1r `claude/qg1r-code-4883` = `1425c79a0`, FD-1 web `claude/fd1-web-4912` = `3c75e9caf`.
- **Corrections to the brief's facts:**
  - `find C/exchange -name 'CODEX-MB1-*'` prints **six** files, not five. The sixth is `briefs/CODEX-MB1-EXISTING-CURE-PREPARATION-2026-10-02.md`, the proposal's own brief.
  - Door 4819's verdict block is three lines: `REFUSED` / `YES` / `NO` (`:272-274`). Its last line is `NO`, but the door REFUSED.
  - `STATE-2026-10-11.md` now has 5 lines with `MB-1` (lines 696, 702, 704, 719 and 736). Lines 1–695 have 0 (`head -n 695 | grep -c` → 0), so the brief's "0 hits" was true before the hand wrote `:696`.

## 1. What MB-1 is
MB-1 builds ruling 144's receipt door (`main:exchange/RULINGS_2026-09-30.md:154`, heading "IN PHASE 1 A RECEIPT OPENS ONE REPORT'S STATUS…"). The plan is investigator 4732's PLAN-V2 (`C/…/investigations/member-receipt-door-PLAN-INV-4732/PLAN-V2.md`), whose design paragraph is at `:124-132`.

**What changes for the reporter:**
- `POST /api/reports` hands a web reporter on a fictional campus a 43-character `receipt`. It is an HMAC over (campus, report), keyed by `session._secret()` (builder 4795 `REPORT.md:26,63`).
- `GET /r/{receipt}` replaces the old read keyed by report id, `GET /api/reports/{report_id}`, in place. The route keeps the name `report_read`.
- The page is server-rendered with the ride-back shell and writes nothing. It shows the safety line first, then that one report's status: seated sentences where their slots fill, otherwise drafts marked "DRAFT — not seated", plus "DRAFT, not locked" once.
- Every link that opens nothing gets one flat refusal page, before any connection opens. A database outage gives a 503 whose log line names no id. A campus that is not fictional gets no receipt, and every link there gets the refusal (4795 `:25-30`; 4732 `:126-131`).
- The web banner and the deflection link to the page (`ReportPage.tsx`).

**Its files** (`git diff --numstat d3c31be4c ed1a78abb`; `--shortstat` gives `11 files changed, 1386 insertions(+), 142 deletions(-)`):

| file | + | − |
|---|---|---|
| `receipt_door.py` (new) | 299 | 0 |
| `app.py` | 53 | 67 |
| `ReportPage.tsx` | 23 | 4 |
| `ARCHITECTURE_MAP.md` | 17 | 5 |
| `test_member_door.py` (new) | 632 | 0 |
| journey 1 (bound) | 164 | 47 |
| `test_deflection_channel.py` | 30 | 8 |
| `test_disposition_preflight.py` | 28 | 11 |
| `a11y.test.tsx` | 83 | 0 |
| `exchange/mb1-finite-cure-2026-10-02/MANIFEST.md` | 15 | 0 |
| `exchange/mb1-finite-cure-2026-10-02/STATIC.json` | 42 | 0 |

**Who wrote what:**
- Witness maker 4766 wrote the witnesses only, red first, with no product byte (`WITNESS-MAKER-4766/REPORT.md:11-23,57-64`).
- Builder 4795 wrote the product on 4766's tip and changed no witness byte (`BUILDER-4795/REPORT.md:31,55-60`).

## 2. The commits
**The build branch:**
- `git -C H rev-list --count aec4670ba..ed1a78abb` gives **26**.
- `git -C H cherry -v a2eed0dfb ed1a78abb` splits them into **16 `-` + 10 `+`**.
- **The 16 `-` commits** (`c1867c019` … `d3c31be4c`) are the r17 ride-back copies. `rev-parse claude/r17-integration` gives `d3c31be4c`. On the product paths, `git diff --quiet d3c31be4c 5beccf8f6 -- packages web db tools evals verifier design 'ARCHITECTURE*.md'` exits 0, and `5beccf8f6` is on main (`--is-ancestor` exit 0).
- **The 10 `+` commits are MB-1's own:**
  - witness maker 4766 (6): `858887d9b` (journey 1), `8dfae0daf` (M1–M7), `37c76b59c` (deflection tooth), `151d4c83f` (preflight REPLACE), `5364070bd` (W1/W1b) and `604cfc7d1` (map);
  - builder 4795 (3): `ee9df716f` (the door), `99de2f643` (the web link) and `c9d9b1cc2` (map);
  - the Codex checkpoint (1): **`ed1a78abb`**, author `Codex <[address redacted]>`, 2026-10-02 20:01:33 +0530, parent `c9d9b1cc2`. `git diff --numstat c9d9b1cc2 ed1a78abb` shows `receipt_door.py` +8 −6, journey 1 +18 −13, `test_member_door.py` +23 −9, and the two exchange files.
- **MB-1's own base is `d3c31be4c` (r17)**, the same as EM-1's.

**The witness branch:** 22 commits, `cherry` = 16 `-` + 6 `+`. `merge-base --is-ancestor 604cfc7d1 ed1a78abb` exits 0, so it is wholly contained in the build branch.

**The Codex commit's trailer would fail the landing check.** Its `Landing-Basis` begins `founder-directed MB1 finite correction…` (`git interpret-trailers --parse`). Main's `evals/check_landing.py:241` has `BASIS_FORMS = ^(founder \d{4}-\d{2}-\d{2}|unattended)(\s|$)`, and testing that regex on the value prints `match: False`. `check_trailers` (`:688-711`) reads every commit in range, so check 3 would refuse `ed1a78abb` as committed. This is by regex, not by running `check_landing`. The nine Claude commits' bases are well-formed (`founder 2026-09-30 · ruling 144 …`).

## 3. The two refusals, and "THIRD STOP C.5"
**Refusal 1: ordinary door 4818, on `c9d9b1cc` over witness tip `604cfc7d`.**
- Path: `C/…/doors/mb1-receipt-door-ORDINARY-DOOR-4818/REPORT.md`, last line `:304` `REFUSED`.
- `## BLOCKING` at `:236`, heading verbatim (`:237`): **"B1. A false statement in product text that lands: `REENTERED_TRIAGE` is said to be shown on any campus, and the bytes show it on the fictional campus only."**
- Its cure (`:246-248`) is a words-only edit of `:29-31` and `:64`. It adds: "Neither journey 1 nor the module's first docstring line may change, so the map and my signature stand." 4818 signs journey 1 at sha256 `ed6c17f0…` and says "B1's cure must not touch this file; if it does, this signature lapses" (`:185`).

**Refusal 2: bypass door 4819, on the same tip.**
- Path: `C/…/doors/mb1-receipt-door-BYPASS-DOOR-4819/REPORT.md`, last three lines `:272` `REFUSED`, `:273` `YES` (ruling 123: the re-binding weakens the instrument), `:274` `NO` (ruling 64 on the ledger rows).
- `## BLOCKING` at `:207`, heading verbatim (`:208`): **"B1. Journey 1's privacy assertions at three of its ⑥/⑥b steps are loosened, two of them past every test in the suite, so the re-binding weakens the instrument."**
- Its cure (`:215-218`): (1) a maker other than the builder makes `shown` assert raw non-disclosure at every step, by moving the kept loop into it and extending it with the fire card's report id; (2) journey 1's digest is re-cut under ruling 123, with an ordinary door on the new bytes and this question answered again.

**Design door 4820:** last line `:273` `SAFE`; BLOCKING "None." (`:195-196`); advisories A1–A15.

**The register confirms the pair.** `SETTLEMENT-REGISTER-2026-10-01.md:1189` reads "MB-1 · §D: REFUSED twice (4818 B1, 4819 B1), cure owed". `grep -c -E 'MB-1|MB1'` over the register gives 45 lines, by report id: 4825 ×2, 4826 ×2, 4827 ×2, 4828 ×26, 4831 ×3, 4832 ×2, 4833 ×2, 4834 ×6. The brief named six of these ids; 4826 (`:103`, `:186`) and 4834 (`:1156`, `:1189`, `:1197`, `:1205`, `:1271`, `:1308`) also name MB-1. The named rows:
- `:446`: "MB-1 (two refusals; TS §C.5 cure)";
- `:889`: "two refusals, cure pending, THIRD STOP C.5";
- `:207`: VR-3 "depends on MB-1".

**What "TS §C.5" is:** `C/exchange/HANDOFF-2026-10-01-usage-limit-stop.md`. Its THIRD STOP heading is at `:131`, §C ("The sixteen hand-backs") at `:156`, and item 5 at **`:164`**, "MB-1 — TWO REFUSALS + SAFE; a two-part cure, then re-checks".
- The cure it orders: (a) words only in `receipt_door.py`, dropping "ruling 187" for the date unless L12 has landed; (b) `shown` asserts raw non-disclosure at every step; (c) `_page_texts` names its ceiling, and M5 gets a default `absent`.
- Then a fresh ordinary door and a fresh bypass door.
- Its landing duties: lane M, after EM-2.

## 4. The Codex finite cure
**The proposal** (`C/…/investigations/CODEX-MB1-FINITE-CURE-PROPOSAL-2026-10-02.md`) changes exactly three files (`:13-17`, diff `:31-131`):
- `receipt_door.py`: comments and docstring only;
- journey 1: the `_page_texts` docstring, raw exclusions on the cross-client page, raw exclusions inside `shown` at all five calls, and the old returned-step loop removed;
- `test_member_door.py`: a mandatory `_page_absent` map filled in `_file`, required in `_says`, and set by hand for the second-campus receipt; plus `absent=("space-loop-wing",)`.

**The independent verdict** (`C/…/doors/CODEX-MB1-FINITE-CURE-INDEPENDENT-VERDICT-2026-10-02.md:3`): "PASS for ordinary three-file authoring and a local maker checkpoint." It "grants no runtime, binding, product acceptance or landing authority". What it withholds, at `:117-125`:
- no fresh positive run, no σ3/σ3b/report-ID rejection and no missing-registration control;
- journey 1's historical signature is invalidated;
- a fresh ordinary signature, a bypass NO, a lawful re-binding and ruling 123's conditions are owed;
- the maps, the ledger, current-base integration, CI and landing are owed;
- U1–U4 remain open.

**`ed1a78abb` is that checkpoint.** I hashed scratch copies (`git show` > file; `shasum -a 256`):
- `receipt_door.py` `6289ae20…`, 14,279 bytes;
- journey 1 `d7fee6f1…`, 54,066 bytes;
- `test_member_door.py` `674e49cb…`, 33,420 bytes.

These equal the verdict's expected identities (`:85-87`) and the handback (`CODEX-MB1-EXACT-THREE-FILE-MAKER-HANDBACK-2026-10-02.md:21-23`). The `c9d9b1cc2` copies hash to the "before" values `7497e511…`, `ed6c17f0…` and `569b1801…`. Two of my own static checks:
- `cmp` of the first three lines of each file, `c9d9b1cc2` against `ed1a78abb`: exit 0 for all three.
- A stdlib AST dump of `receipt_door.py` with docstrings stripped is equal across the two (`True`), so the product's behaviour did not move.

**Has any door read `ed1a78abb`?** I grepped C's and H's `exchange/`, `session/` and `evidence/` for `ed1a78ab`. The only reading of the bytes is a Codex byte confirmation: `C/…/doors/CODEX-FD1-ACTUAL-WEB-WITNESS-CAPTURE-VERDICT-2026-10-02.md:100-123`, headed "Separate MB1 actual-byte confirmation". It matches the hashes and scope and says itself: "This confirms preparation only." Every other hit is a ledger or inventory line (C `PRESUMED_RULINGS.md:2774-2776`, `DOCKET-2026-09-26.md:2146,2151,2254,2265`, `HANDOFF…:753,772,892,903`, two Codex inventories, H's cost ledger and 5067's report). **No campaign door (ordinary with σ runs, or bypass) has read `ed1a78abb`, and nothing has run on it.**

**Does the cure answer each heading? By reading only:**
- **4818 B1: answered in text.**
  - `ed1a78abb:receipt_door.py:30-35` now says `TITLE`/`REFUSED`/`UNAVAILABLE` show on any campus and `REENTERED_TRIAGE` "is shown only on a fictional campus's status page".
  - `:65-66` splits the block comment the same way.
  - That matches `_STATUS`'s `AND t.synthetic` (`:206`) and `render`'s `returned` branch.
  - "(ruling 187)" became "(his decision of 2026-10-01)" (`:35`). Main still has no ruling 187: `git show a2eed0dfb:exchange/RULINGS_2026-09-30.md | grep -n '^## 187 '` finds nothing. So 4818's A1 is met by the date.
  - **But the cure also edits journey 1, so 4818's signature on `ed6c17f0…` has lapsed by its own `:185`.** Of 4818's re-check list (AST equality, M6, `archmap --check`, the four witness modules), only the AST part has been done, statically.
- **4819 B1: answered in text.**
  - `shown` (`ed1a78abb:journey1:728-740`) now raw-asserts that `OKAFOR, SEAT, "boiler", "smoke", fire, HALL, smoke["report_id"], smoke["receipt"]` are absent at all five calls (`:790, :810, :820, :833, :852`).
  - `fire = smoke["card_id"]` (`:725`), and the card id the page carries is `r.card_id` (`receipt_door.py` `_STATUS`).
  - `main:packages/spine/tests/test_console.py:1613` says no production `UPDATE spine.reports SET card_id` exists.
  - So σ3/σ3b (a card id in a `<span>` on the reopened or not_campus page) should now go red. **That is by reading, not by a run.**
  - The false phrases "whole, and nothing else" and "in its words and no others" are gone.
  - 4819's cure step 2 (a re-cut digest, an ordinary door on the new bytes, ruling 123 answered again) is **not done**.
- **TS §C.5 (c), 4819 A5:** done in text (`_page_texts` docstring; `test_member_door.py:128,143,187-189,560`).

## 5. The register entry and the re-binding
**No MB-1 register entry exists anywhere:**
- `git log --all --oneline -G 'MB-1' -- exchange/CHECKER_CHANGES.md` prints nothing.
- `-G "receipt_door|/r/\{receipt\}|receipt's door"` prints nothing.
- `git log aec4670ba..ed1a78abb -- exchange/CHECKER_CHANGES.md` prints nothing.
- Main's register, C's and H's working copy give 0 hits for `MB-1|receipt_door|receipt.s door|/r/\{receipt\}|test_member_door` (grep exit 1 each).
- The drafts live only in maker 4766's report (`:183-210`: (i) the re-binding, (ii) the census moves, (iii) the preflight REPLACE, (iv) the deflection rewrite). 4819 A6 adds that (i) must enumerate each replaced assertion and must not take PR-164's words-only class (`:241-244`).

**The binding:**
- MB-1 does **not** touch `tools/stranger_sources.json` (`git diff --quiet d3c31be4c ed1a78abb -- tools/stranger_sources.json` exit 0).
- Of the 14 files main binds (parsed from `a2eed0dfb:tools/stranger_sources.json`), MB-1 touches exactly one: journey 1.
- Main binds journey 1 at `65c7ab56…`, which is main's own journey 1 sha256 (measured), and also r17's.
- MB-1 moves journey 1 to `d7fee6f1…`, so a re-binding is owed. Under ruling 235 (`H/exchange/RULINGS_2026-10-11.md:5`, selection not quoted; the hand's reading at `:7`), the maker writes it inside the landing branch, and "Ruling 194's permission-rule road is not enacted". The 10-01 blocker "waits on act 1" therefore no longer holds.
- Journey 1 is also the file the 10-01 records name for the EM-1/EM-2/MB-1 re-binding order (4819 `:122-132`).

## 6. Conflicts with main, and with the neighbours
**A direct merge of `ed1a78abb`.** I used `git merge-tree aec4670ba a2eed0dfb ed1a78abb` (the three-argument trivial form, exit 0, writes nothing), which reports 3 "changed in both" files. `git merge-file -p` on scratch copies (conflict count = exit status) gives **5 blocks in 3 files**:

| file | conflict blocks |
|---|---|
| `ARCHITECTURE_MAP.md` | 3 |
| `app.py` | 1 |
| journey 1 | 1 |

**Rebase-style** (base `d3c31be4c`, ours main, theirs `ed1a78abb`):
- **0 conflicts** in the 7 files MB-1 modifies.
- The 2 new product/test files and the 2 exchange files are plain adds (absent on main).
- Main equals r17 in 6 of the 7 modified files; only the map differs (`diff --quiet` exit 0 for the six). `tools/stranger_sources.json` is also equal.

**What moved on main since MB-1's base, and why it matters:**
- **PII-1:** `pii.py` +59 −6 since r17, and `receipt_door.py:221` calls `non_fictional_pii`, so the role fallback must be re-measured on main.
- **The ledger:** main's count lines already read `state AMBER: 60` / `state RED: 63` (`exchange/CAPABILITY_LEDGER.md:112-113`; G-LS-1 moved). Builder 4795's drafted ledger diff changes 59→60 and 64→63, so it is stale and needs re-deriving.
- **The test modules:** 153 at r17, 154 on main (main added `test_your_number_never_reaches_the_mind.py`), so a re-cut gives 155. Every partition figure in the doors (153→154, shard 5) is stale.

**The neighbours.** Ours is MB-1's file at `ed1a78abb`, which equals MB-1 rebased onto main for every file but the map. Each neighbour is measured over its own base. Map counts are not meaningful, because the map is regenerated and MB-1's map side is built on r17.

| neighbour (tip) | files shared with MB-1 | conflicts | the collision in substance |
|---|---|---|---|
| **EM-1** `df4ffa791` (own, over `d3c31be4c`) | map, journey 1 | journey 1: **1** | 4819 A1's abutting docstring hunks |
| **EM-1 re-cut** `claude/em1-recut-5072` `50385f18f` (10 commits on main; live) | map, journey 1 | journey 1: **1** | the same docstring collision |
| **Appeals** `d099d4a21` | `app.py` (+142 −8), journey 1 (+139 −15), preflight (+3 −1), `ReportPage.tsx` (+64), map; it also re-binds `tools/stranger_sources.json` (+2 −2) | `app.py` **3**, journey 1 **4**, preflight 0, ReportPage 0 | **semantic, see below** |
| **QG-1r** `1425c79a0` | `app.py` (+12 −3), journey 1 (+36 −18) | `app.py` 0, journey 1 **1** | the `SESSIONLESS` census comment; QG-1r removes console GETs while MB-1 swaps one, so the merged count must be re-measured |
| **EM-2** `3d383b9d4` (on `aec4670ba`) | `app.py`, journey 1, map | 0 and 0 | digest order only |
| **FD-1 web** `claude/fd1-web-4912` `3c75e9caf` | `ReportPage.tsx`, `a11y.test.tsx` | ReportPage **2**, a11y 0 | the member surface; the floors must be re-measured |
| **The wire** `c942de956` | `app.py`, map | `app.py` 0 | no collision in substance |
| **J6** `ba6d5cdf7`, own delta over `df4ffa791` (11 files) | map only | — | inherits EM-1's journey-1 collision (`--is-ancestor df4ffa791 ba6d5cdf7` exit 0) |

**The appeals collision is semantic, not only textual.**
- Appeals extends `report_read` on `GET /api/reports/{report_id}` and `ReportReadOut`: `d099d4a21:app.py:592-595` shows the contest, "keyed by the report id or by the appeal id" (`M-APPEALS-report.md:28`).
- MB-1 deletes that route and `ReportReadOut` (`ed1a78abb:app.py:505-506` is `GET /r/{receipt}`).
- Appeals door A1 (`appeals/DOOR-APPEALS-a-ordinary.md:205`) found that this id-keyed read lets any outsider read a seat's login name and the answer's reason for any appealed report. Ruling 144's capability is exactly what removes that reach.
- Whichever lands second must re-home the contest display onto (or off) the receipt page, and rewrite journey 1 ⑦'s legs. Appeals' basis is ruling 252 (`H/exchange/RULINGS_2026-10-11.md:73`, selection not quoted; the hand's reading at `:75`: "one unit after the current queue lands").

## 7. What it needs before it can land, and where it belongs
**The 2026-10-01 order and its reasons:**
- `SETTLEMENT-2026-10-01.md:167` (§V.2): "QG-1 → the held verifier fix (needs act 1) → EM-2 → GS-1 → FD-1 → MB-1's cure → EM-1 → …". It also says "Seven of these re-bind `tools/stranger_sources.json` and wait on act 1."
- The handoff roadmap `:181`: "EM-2's re-cut landing (journey 1) → MB-1 after its cure and re-checks → EM-1 (design door first)".
- The handoff `:175` (item 16): EM-1 lands after EM-2 and MB-1 because of "journey 1's abutting docstring hunks — the second to land resolves by hand with a door on the resolved bytes".
- §C.5 `:164`: "At landing (lane M, after EM-2)".
- Settlement V.1 cards MB-1 as a dependency of **NP-1** (`:151`), **FD-3** (`:135`) and the member family **MB-D/MB-2/MB-9/MB-4/MB-1s/MB-5…7** (`:152`). Register `:207` adds **VR-3**.

**Which reasons still hold on today's main:**
- **The act-1 / ruling-194 blocker is gone** (ruling 235, `:7`).
- **The L12 / ruling-187 dependency is gone:** the cure uses the date.
- **PII-1 and DL1 have landed.** DL1 shares no file with MB-1 (main equals the base in MB-1's files). PII-1 changes a function MB-1 calls, so it needs a re-measure, not a re-order.
- **EM-2 is not on main** (`--is-ancestor 3d383b9d4 a2eed0dfb` exit 1). It merges cleanly with MB-1, so "after EM-2" is a journey-1 digest-serialization order, not a textual one.
- **The EM-1-after-MB-1 order was conflict order, not dependency.** The hand has already ruled exactly that at `STATE-2026-10-11.md:696` (f): "It is not a dependency of EM-1 … so EM-1's re-cut does not wait for it". EM-1's re-cut (5072) is live, so **MB-1 will now be the second** of the pair: it owes the hand-resolved journey-1 docstring, with an ordinary door on the resolved bytes.
- The 10-11 adopted order (`STATE:37`) is QG-1 → EM-2 → FD-1 web → STORE → FD1c. MB-1's 10-01 slot sat after FD-1, which still fits the `ReportPage.tsx` overlap.

**Is MB-1 a dependency of anything in flight?** Of the units the state note names in flight (AC-5, J6, the mind, the EM-1 re-cut, the appeals, the wire, CHAIN-1, AC-9, AC-2, TERM-1, AC-16; `STATE:719,736`), none is carded "after MB-1". NP-1, FD-3, MB-2/MB-4 and VR-3 have 0 hits as live work in `STATE`; INV-D `:239` holds NP-1 for MB-1. The appeals unit is the one closest to a dependency: settlement V.1 puts "appeal and contest" (MB-4) after MB-1, and the appeals records never name MB-4 (0 hits). Otherwise MB-1 is a conflict neighbour of EM-1 (and so of J6), the appeals, QG-1r, EM-2, FD-1 web and the wire.

**Owed before MB-1 can land** (inside the landing branch where ruling 235 puts it):
1. **A re-cut onto main** of the 10 own commits, by a fresh maker (not 4795 or 4766).
   - Regenerate the map and re-derive the partition at 155 modules.
   - **Re-cut `ed1a78abb`'s message:** its basis fails `BASIS_FORMS`.
   - Decide whether `exchange/mb1-finite-cure-2026-10-02/*` rides along.
   - Resolve, at whatever has landed by then: journey 1 against EM-1 (and QG-1r, and EM-2's digest), `ReportPage.tsx` against FD-1 web, and the appeals route.
2. **Runs on the cured bytes, red then green:** the 25 witness tests, vitest, M6, `archmap --check`; σ3, σ3b and a report-id leak σ shown red; a missing-registration control in M5; and the role fallback re-measured on PII-1's `pii.py`.
3. **A fresh ordinary door** re-checking 4818 B1 and signing journey 1's final merged bytes, and **a fresh bypass door** answering ruling 123 again (with the refusal recorded first) and ruling 64(b) over D-10 (2)–(4).
4. **The journey-1 re-binding** in `tools/stranger_sources.json`, at the landing base's bytes, under ruling 123's five conditions.
5. **Register entries (i)–(iv)**, with (i) enumerating every replaced assertion (4819 A6, A8; 4818 A10), plus the Codex strengthening.
6. **The ledger rows J-1, J-1.interrupted and J-1.outsider** moved in the same landing (4819 A7; counts re-derived from 60/63; A2–A4 wordings), and matrix rows M and 3.1.1 (4820 A14).
7. **The rule-38 carry:** PLAN/PLAN-V2 (4732), door 4740's reports, 4766, 4795, 4818, 4819, 4820 and the Codex records into `evidence/`. `git ls-tree -r --name-only a2eed0dfb -- evidence/ exchange/ | grep -i -E 'mb1|…|4818|4819|4820|…'` finds 0 on main. All are tracked on C's branch (`git -C C ls-files`).
8. **Later, not landing prerequisites** (§C.5): U1–U4 to a later witness unit; the A5 ceilings named; 4820's A1–A15 to his strike list.

**Where it belongs:** a status-and-cure unit in lane M. It starts now, beside the queue, with nothing waiting on it. It lands after the EM-1 re-cut and EM-2 (journey-1 digest order) and after FD-1 web (`ReportPage.tsx`). The hand must settle its order against the appeals unit **before either lands**, because one retires the route the other extends.

## NOT ESTABLISHED
- Any run. Every green or red here is a door's or maker's measurement on `c9d9b1cc`. Nothing has run on `ed1a78abb`, here or in any record I found.
- That σ3/σ3b now go red. This is by reading: `fire = smoke["card_id"]` is in the tuple, and `Status.card_id = r.card_id`.
- That the new mandatory exclusions (`living.HALL` = `space-loop-hall`, the reporter ref, the words, `T1`) are absent from every lawful page at green.
- Whether the map needs regenerating at `ed1a78abb` itself. The first docstring lines are unchanged, but I did not run `archmap`.
- MB-1's behaviour on main's `pii.py`.
- The partition and shard walls at 155 modules.
- Whether the appeals unit is the settlement's MB-4, and whether carrying the contest onto the receipt page needs a founder word or is ordinary engineering for the hand.
- Whether 4818 A11's append-only qualification exists anywhere. It is not in the four report files, whose last commit (`ad7dd1ac5` / `41d84ca7b`, 2026-10-01) predates the cure.
- Whether 4795's drafted ledger and matrix files still exist. They are in its scratch, outside the repository.
- Whether a design door is owed again after `ReportPage.tsx` is composed with FD-1 web.
- Who pushed `ed1a78abb`. C's `HANDOFF…:753` says "normal backup push"; the local reflog says only `update by push`.
- Whether ruling 220 governs work order.

## Disclosures
- **The two-argument `git merge-tree`:** I used the three-argument trivial form and `git merge-file` on scratch copies instead; nothing was written to the object store.
- **Pipes and exit statuses:**
  - One `git grep … | head` printed `pipestatus[1]=141` (SIGPIPE). I used only its visible lines (the `test_console.py:1613` sentence), never a count from it.
  - One `echo exit=$?` after `git show | grep` reports grep's status, as intended; git show's own status was not captured.
  - The witness cherry split was counted through `cut | sort | uniq -c`; it is a count, not gated on any exit status.
- **Two failed shell calls**, each re-run: `echo ==` hit zsh's `=` expansion (exit 1), and one ugrep pattern exceeded its complexity limit.
- **Python** ran with `-I`, on scratch copies only: an AST parse of `receipt_door.py`, a regex test of the basis string, and a JSON read of `stranger_sources.json`. No product module was imported or run.
- **I read lines that hold the founder's selection text** (`H/exchange/RULINGS_2026-10-11.md:5`, `:73`). They are not reproduced; only the hand's readings are quoted.
- **No walled path was opened**, and no search printed a walled line. Greps over C's exchange excluded `sheets`, `founder-lane`, `sealed-lane`, `*ANSWERS*`, `*DOSSIER*` and `.env`.
- **Cost:** my own tokens were not measured.

## Answer
**MB-1 is built and pushed, cured on paper, and nothing has run on the cure.**
- **What it is:** ruling 144's receipt door. A 43-character HMAC capability opens one report's status at `GET /r/{receipt}` on a fictional campus, replacing the read keyed by report id. It is 10 own commits (6 witness, 3 build, 1 Codex) on r17's `d3c31be4c`, behind 16 r17 copies.
- **Its doors:** 4818 REFUSED B1 (a false "any campus" scope sentence). 4819 REFUSED / YES / NO, B1 (journey 1's `shown` checks only `<p>`/`<h1>`, so σ3/σ3b leaks pass). 4820 SAFE.
- **The Codex cure:** `ed1a78abb` is exactly the independently reviewed three-file cure (all hashes match), and by reading it answers both B1 headings and TS §C.5 (a)–(c). But no campaign door and no run has touched it. It lapses 4818's journey-1 signature, and its own `Landing-Basis` would fail `check_landing`'s form.
- **To land, it needs:**
  - a fresh re-cut onto main: textually clean except the map, with the partition re-derived at 155 and PII-1 re-measured;
  - changed-byte runs and controls;
  - a fresh ordinary door and a fresh 123/64(b) door;
  - the in-branch journey-1 re-binding and register entries (i)–(iv), plus the strengthening, under ruling 235;
  - the ledger rows (counts re-derived from 60/63) and the matrix rows;
  - the rule-38 carry.
- **Where it belongs:** it is not a dependency of EM-1, and the hand has already ruled so. In the queue it follows the EM-1 re-cut, EM-2 and FD-1 web, and owes the hand-resolved journey-1 docstring.
- **The decision that waits on the hand:** the appeals unit extends the very route MB-1 retires, the id-keyed read whose outsider reach appeals door A1 flagged. That order must be settled before either lands.

