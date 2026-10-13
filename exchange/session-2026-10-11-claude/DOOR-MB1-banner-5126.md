*Saved verbatim by the orchestrating hand from door 5126's round-1 SubagentHandback message (the fresh banner door on MB-1's landing package, maker 5092's MB-1 LAND round 5: REFUSED on B1 — the entry's sentence that the message carries every ruling it cites with its line, when rulings 64, 89, 123 and 235 are cited without lines — and B2 — the message's :24 and the doors README's :23 attribute to the banner door a read of the join, the map and the contract 'on this base', which cannot exist before the window; every sha, figure, door span, answer to door 5113, cite, trailer, labelled copy, window refusal and order guard holds; the ledger test green on a merged index and red with main's ledger; ten advisories; one wall-hygiene slip disclosed; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 03:46 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. The hand's decisions: B1 cured by giving the message the four lines the window verifies; B2 in the door's wording in both texts; A1 (the banner's digit- and quote-led lines), A2, A3, A4, A5, A8 taken in maker 5092's next MB-1 round; A6 (door 5113's report quotes rule 36's selected text, which is canon on main) the hand reads as outside ruling 241's withholding; A7 noted; A9 handled by the appeals' round 15; A10 (walled files checked out in a scratchpad stand-in) noted — every landing clone carries them by construction and none is opened or landed.*

# DOOR 5126: the fresh banner door on MB-1's landing package (`<S>/mb1-land/round9/`, MB-1 LAND round 5)

**Who and when.** Worker 5126, Opus 5.5 (`claude-opus-5-5`), report-only; I built none of MB-1 and none of its package. Clock (`TZ=Asia/Kolkata date`): opened Wed Oct 14 03:16:37 IST 2026, closed 03:43:23 IST.

**What I touched.** Nothing in H: porcelain 0 lines at close. Nothing in W: only tree reads (`rev-parse`, `rev-list --count`, `diff --shortstat`, `--numstat`, `--name-status` between two commits). Nothing in the maker's package or its stand-in: `stand` porcelain 0 lines at close. I ran no fetch, pull or push and made no `gh` write. My only network reads were one `git ls-remote origin refs/heads/main refs/heads/claude/mb1-recut-5080` and two `gh` reads (`gh pr list --state open`, `gh pr view 330 --json files`). Containers named 5126: 0. I wrote only under `<S>/5126/`. One slip is disclosed at the end.

**Verdict: REFUSED, on two blocking findings, both of them sentences the landing would commit.** The log entry says the message carries every ruling it cites with its line, and the message does not. The message and the doors README say the banner door reads, before the window, things that exist only once the window runs. Everything else I measured holds: every sha, every figure, every quoted door span, the four answers to door 5113, rule 36, ruling 241, the trailers, the labelled copies, the window's refusals and order guards, and `test_capability_ledger` green on a merged index (red with main's ledger).

## The mandate, item by item

### 1. The shas, the fixed records, the guard, the labelled copies
- **SUMS.** `shasum -a 256 SUMS-mb1.txt` gives `985f5caee8aa675b…`. I recomputed every entry (sha256, `wc -l`, `wc -c`).
  - 18 of the 19 entries match.
  - `held_runs_5092.sh` now gives `7395b4b10c10bb36…` (32 lines, 3513 bytes). This is the change that round 5b discloses, and no pin covers the file. `held_runs_5092.v1.sh` hashes to the SUMS value `f2e9e62a…`.
  - These match: the window `9dbcbfef…` (340 lines), the resolver `8c58b927…`, the message `e7aecd62…` (32 lines), the banner `070bace0…` (1 line), the entry `43c3e239…` (6 lines), the READMEs `8159a79f…` and `5bfc2378…`, the ledger `4029e04e…`, the three copies `0bd08f85…`, `cddda622…` and `0301ad64…`, and the table `a742d06e…`.
  - The window's own pins (lines 40–48) are the same values.
- **The fixed records in H.** Each is tracked and clean, at the window's pin, with the last line it pins:
  - `journeys/DOOR-MB1-a-5087.md`: `8decc157…`, ends SAFE.
  - `journeys/DOOR-MB1-a-r2-5087.md`: `cd1bc5fa…`, ends SAFE.
  - `journeys/DOOR-MB1-b-r2-5088.md`: `ff86250b…`, ends SAFE.
  - `DOOR-MB1-banner-5113.md`: `38d7cabb…`, ends REFUSED.
  - `journeys/M-MB1-RECUT-5080-round2-report.md`: `25c18457…`. The window pins no last line for it.
  - The three originals, `DOOR-MB1-b-5088.md` `9da9f3d5…`, `INV-MB1-STATUS-5073.md` `d0c67f90…` and `M-MB1-RECUT-5080-report.md` `302a34a7…`, equal the window's `ORIG_FIXED` and the sha each copy's first line names.
  - The sixth byte-equal record is this report. No pin can cover it before it exists; the window requires it to end SAFE and `cmp`s it.
- **The person-data guard.** I used main's `packages/spine/pii.py` (from `89416c7b7`) and printed, per file, the raw kinds, the kinds net of the one `_COMMIT_TRAILER` address, and that address's count.
  - All ten carried files (the five above, the three copies, both READMEs) give `[] [] 0`.
  - The originals give `['email'] ['email']` (5088 r1), `['email'] ['email']` (5073) and `['email', 'phone'] ['email', 'phone']` (5080 r1).
  - **No carried file fails.**
- **The copies against their originals.** My comparator prints no value. Each copy is two added head lines (the label, then a blank) followed by the original's lines in order. These are the only differences:
  - **5088 r1:** original line 101 (copy line 103). One email-shaped token is replaced by `[address redacted]`.
  - **5073:** original line 58 (copy line 60). The same token, the same replacement.
  - **5080 r1:** original line 52 (copy line 54), the same token. Also original line 143 (copy line 145): one E.164-shaped token, ten digits after `+` in the form `+NPA55501xx` (fiction digits), replaced by `[number redacted]`.
  - So the body lines changed are 1, 1 and 2, in the order 5088, 5073, 5080 r1. That is the set the brief gives as "1, 2 and 1", in a different order.
  - Each label states exactly its replacements: 5080 r1's names the number, and the other two name the address once.
  - The replaced address hashes to sha16 `78a4a5c134103e15`, the author address of `474625022`. That is the one commit of the 23 not under the hand's identity: by address hash, 22 commits give `bad47f659d9a6f49` (H's configured `user.email`) and 1 gives `78a4…`, author name `Codex`.
- **Can a reader tell whose words are whose?** Yes. Line 1 is the maker's label, in italics, opening "Labelled copy made by maker 5092 at 02:38:30 IST, 2026-10-14". Line 3 is the hand's "Saved verbatim…" line, and the agent's text follows. The hand's "nothing added or removed" now sits below a label that says what was replaced, so a reader going top-down is told first.
- **The `35ffbfaad` claim is true.**
  - `git -C H log -1 --format='%H %ci' 35ffbfaad` gives `35ffbfaad8329174da54c0ef32daadf1f4dd364b 2026-10-13 03:14:58 +0530`.
  - `git -C H branch --contains 35ffbfaad` gives `* claude/libration-phase-1-784211`. `branch -r --contains` prints nothing (local refs; I ran no fetch).
  - `log --diff-filter=A` shows each original added in `35ffbfaad`, with no later commit touching it. At that commit each hashes to the sha its copy names.

### 2. The message, fact by fact
- **The unit against the code at `db89321a7`.**
  - In `api/app.py`, the `app.get("/r/{receipt}", …)` decorator on `def report_read` (:505–506) calls `receipt_door.read`, `status`, `render`, `refused_page` and `unavailable_page`.
  - The `app.post("/api/reports", …)` decorator (:599) calls `receipt_door.token` (:639).
  - The `app.get("/api/reports/{report_id}", …)` decorator is at `a2eed0dfb:…app.py:522` and is gone at the tip.
  - `receipt_door.py`'s docstring carries everything the message, banner and entry say of it: the 43 characters of base64url, the HMAC over (campus, report), one `refused_page()` for the three refusal cases, `unavailable_page()`, "Nothing here writes", the never-shows list, the two filled slots, "DRAFT, not locked", BEFORE ANY REAL CAMPUS and F-6.
  - `ReportPage.tsx` adds `ReceiptLink` (an anchor to `/r/${receipt}`).
- **The figures.**
  - `git -C W rev-list --count a2eed0dfb..db89321a7` gives `23`.
  - `git -C W diff --shortstat a2eed0dfb db89321a7` gives `30 files changed, 5629 insertions(+), 143 deletions(-)`.
  - `--name-status` gives `21 A`, `9 M`.
  - `--numstat` matches all eleven per-file pairs in the message. The 19 evidence files sum to +3990 −0.
  - The register's +203 holds three notes (tip lines 727, 855 and 861) and headings 32a–32e (tip lines 739, 777, 789, 809 and 830), each `(provisional, MB-1 (i)…(v))`.
  - The tip is on origin: `ls-remote` gives `db89321a7…` for the branch and `89416c7b7…` for main.
- **42 staged, 32 A / 10 M.** I merged `db89321a7` into a scratch clone of a copy of the stand-in and resolved it by the package's stated rule, with my own code (register = HEAD's + the addition; map = HEAD's hunk side). I then copied the packaged ledger and the ten fixed carried files and staged them. `--name-status` gives 31 A and 10 M. The eleventh carried file, this report, is the 32nd A.
  - The 27 other branch paths in my index, checked against the tip with `diff --cached --quiet db89321a7 -- <p>`: 27 checked, 0 differ.
- **The merge paragraph.** I ran `git merge-tree --write-tree --name-only bea2abefc db89321a7` on a `--mirror --no-hardlinks` copy of the stand-in in `<S>/5126/`.
  - Exit 1. Conflicted: `ARCHITECTURE_MAP.md` and `exchange/CHECKER_CHANGES.md`. Also "Auto-merging tools/stranger_sources.json". Merge base `a2eed0dfb`.
  - `^<<<<<<< ` counts are 2 (map) and 1 (register).
  - This matches `merge-output-mb1.txt` and `probe-merge-output.txt`, which are identical. My scratch merge (`merge --no-ff --no-commit`) also exited 1 with the same output.
  - **Register:** the prefix plus HEAD's side equals HEAD's register. The tip's side is the addition less its one joining newline. HEAD is 1146 lines (288,700 bytes) and the addition 203 lines (32,865 bytes); the join holds the addition, and each of its five headings, once.
  - **Map:** both hunks are count lines (modules and symbols 98/496 against 99/501; files 166 against 164).
  - **Contract:** HEAD moved journeys 3 and 4 and the tip moved journey 1, with none moved by both. The merged file equals the key-by-key composition (14 keys), and its other fields are HEAD's.
  - **"Three paths changed on both sides":** `comm -12` of the branch's 30 paths against the union of `a2eed0dfb`→{`89416c7b7`, `dd03c699c`, `fcffe8192`} gives exactly the map, the register and the contract. R-1's #330 (`gh pr view 330 --json files`: 11 paths under `exchange/`, plus `fix_plan.md` and `session/HANDOFF_LOG.md`) meets none of them.
- **The ledger's five lines.** `diff` of main's ledger (`89416c7b7`, `e8deb960…`) against the packaged one gives `113,114c113,114`, `222c222`, `230c230` and `238c238`.
  - States go J-1 AMBER→AMBER, J-1.interrupted RED→AMBER and J-1.outsider AMBER→AMBER. A tally of the status column gives AMBER 61 and RED 62.
  - `route:GET /api/reports/{report_id}` goes 1 → 0.
  - Against maker 5080's drafted file (`4c1673778ab28a3f`), the packaged ledger differs only on line 230, and that line equals the drafted one with `; evidence/doors/mb-1-2026-10-12/DOOR-MB1-a-r2-5087.md` appended to its evidence cell.
  - Main's ledger is `e8deb960…` at `a2eed0dfb`, `db89321a7`, `89416c7b7`, `dd03c699c`, `fcffe8192` and the stand-in.
- **Door accounts, read with `sed -n`.**
  - 5113 `:13` opens "**Verdict.** REFUSED, on four blocking findings: rule 36, …". The message carries the span verbatim to "does not make true."; the banner carries it without the "**Verdict.**" prefix.
  - 5113 `:122`, the B1 heading, is carried verbatim.
  - 5088 r1 `:151` and `:153`, the B1 and B2 headings, are carried as their heading text, without the "B1. "/"B2. " label or the bold.
  - 5088 r1 `:137–138` read RULING 123 ANSWER, YES; its last line is REFUSED.
  - These spans were each found verbatim by `grep -F`: 5087 r1 `:7`, 5087 r1 A1's sub-point `:209`, 5087 r2 `:7` and `:83`, 5088 r2 `:5`, `:18`, `:38`, `:112`, `:114` and `:120`.
- **The four answers to door 5113 are true.**
  - **B1:** the rulings file is on main at `89416c7b7` (#329), sha256 `475970897b525c61…`. It is not among the 42 staged paths, and the window refuses a base without it at that pin.
  - **B1's second ground (265's reach):** ruling 276 (`RULINGS_2026-10-13.md:51`, on main) records his selection of its second option. By its recorded meaning, that admits MB-1's basis citing 265 once the file is on main.
  - **B2:** "offered and selected" occurs in the texts only inside door 5113's quoted verdict.
  - **B3:** the message says "three notes: the one before 32a, the correction and the round-2 note", which matches the register.
  - **B4:** the message carries the correction note's two facts. `git log -1 --format=%B 474625022` holds "Nothing had ever run on these bytes before this branch." once, and its last non-blank line is the `(cherry picked from commit ed1a78abb…)` line. `INV-MB1-STATUS-5073.md` holds "in any record I found" once.
- **The entries' reading.** Banner, message and entry all say "read as 35a to 35e (headed 32a to 32e)". None says that the number is the hand's reading, put to the founder as batch item 9 (`STATE-2026-10-11.md`, 22:14 line). See A4.
- **The basis and rule 36.**
  - The 12 cites, opened at `89416c7b7` with `sed -n`, all open as the window expects: `RULINGS_2026-09-30.md:154` "## 144 · IN PHASE 1 A RECEIPT OPENS ONE REPORT'S STATUS; …"; `RULINGS_2026-10-13.md:21` "**265 — Item 42, …"; `:51` "**276 — Ruling 265's reach.**"; `RULINGS_2026-09-12.md:262` "## 13. THE AUTHORITY THAT REPLACES IT …"; `RULINGS_2026-09-30.md:27` "## 125 · …"; `:174` "## 147 · …"; `:15` "## 123 · …"; `RULINGS_2026-09-24.md:78` "## 64 · …"; `:989` "## 89 · …"; `RULINGS_2026-10-11.md:5` "**Ruling 235 — …"; `STANDING_AUTHORITY.md:143` "**36 · …"; `:158` "**38 · …".
  - The rulings file on main hashes to `475970897b525c618699766b0ce2ab7d438915e6241a73af07807c2008228a6b`.
  - Every ruling or rule number in the five texts: 13, 64, 64(b), 89, 123, 125, 144, 147, 235, 265 and 276; rules 36 and 38. Only 265 and 276 are 259 or higher, and they are cited as the delegation. Both are on main before any base of MB-1's turn.
- **Ruling 241.** I listed the quoted spans: 19 in the message, 6 in the banner, 0 in the entry, 0 in the doors README and 1 in the makers README.
  - Exactly one span is his words: ruling 144's option sentence, inside the option he selected (`RULINGS_2026-09-30.md:156`). It is the basis's operative clause.
  - Every other span is a door's, the investigator's, a commit message's or a code string ("DRAFT, not locked").
  - The basis line's 144 gloss is unquoted.
- **Trailers and `check_landing`.**
  - I filled a copy with `__BASE_SHA__`=`bea2abefc` (a stand-in) and `__BANNER_DOOR__`=`evidence/doors/mb-1-2026-10-12/DOOR-MB1-banner-5126.md`.
  - `git interpret-trailers --parse` gives `Landing-Basis`, `Claude-Session` and `Co-Authored-By`. The last blank line is 29 of 32, so the three are contiguous.
  - `check_landing.py` from `89416c7b7`, run with `--message` on the filled copy, exits 0. Stderr is 0 bytes, and stdout is the basis line opening "founder 2026-09-30 · ruling 144 (exchange/RULINGS_2026-09-30.md:154 — …".
  - I replayed the window's message check on this fill: each fill occurs once, and the copy maps back to `PIN_MSG` (True).
  - Person-data: raw `['email']`, from the one trailer address; net `[]`.

### 3. The banner
- **The wrap.** I wrapped it with my fill, using the window's own call (`textwrap.fill(width=78, "> ")`, line 303).
  - 71 lines plus a blank line. The longest is 78 and none is over 78.
  - The window's regex flags no line. There is no at-sign, and person-data is `[]`.
  - Lines 31 ("> 60 → 61 and RED 63 → 62. …") and 52 ("> 2026-10-13 landed first, …") open with a digit. Lines 35 and 45 open with a straight double quote. See A1.
- **The sentences, against the bytes.**
  - These sentences are true:
    - WHY (144 by line; the route on main).
    - WHAT CHANGED (the docstring; 306 lines; +53 −67; ReportPage +23 −4; a11y +83; `test_member_door` 658 lines, 6 tests, its `test_a_MEMBER_holds_her_RECEIPT_from_REPORT_to_CLOSE`).
    - The byte-and-header comparisons (doors 5087 r2 and 5088 r2, items 1 and 2).
    - The digest `65c7ab56…` → `3daaecf5…` (`git diff` of the contract; `shasum` of journey 1 at the tip).
    - The five entries.
    - The ledger sentence (item 2 above).
    - Matrix row M (`design/ACCESSIBILITY_MATRIX.md:29` at `89416c7b7` names GET `/api/reports/{report_id}`; neither AC-10 nor STAGING-1 touches `design/ACCESSIBILITY_MATRIX.md`).
    - 5087 r1's A1 words (`:209`).
    - THE ORDER.
    - The two refusals as history.
    - The nine records (six byte for byte, three copies).
    - WHAT DOES NOT CHANGE (no `db/migrations/` path among the 30; no SEALED path; the docstring's ceilings; J-1.interrupted's other half, from ledger line 230's own text; door 5088 r2's `:7` and A1).
  - **The coverage sentence holds round by round, from each door's own heading.** 5087 r1 `:3` and r2 `:3` name "the ordinary door", and both end SAFE. 5088 r1 `:3` names "ruling 123 and ruling 64(b)". 5088 r2 answers both: Item 1 is B1 (ruling 123) and Item 2 is B2 (64(b)'s narrowing), with RULING 123 ANSWER NO, and it ends SAFE. Door 5113's account is copied.

### 4. The entry
- It is six lines: `grep -c ''` gives 6, and it opens `\n## `. It has no at-sign, and person-data is `[]`.
- Its figures are true (23 commits, 30 files, +5629 −143, AMBER 60 → 61, RED 63 → 62). It says "headed 32a to 32e, are read as 35a to 35e".
- Its last sentence is false. See B1.

### 5. The READMEs (#327's shape, read against `git -C H show 659efeedd:evidence/doors/hardener-1-2026-10-12/README.md`)
- **The rows.** Each row's file, door or maker, round, last line and sha16 matches the files and copies.
  - The doors table: `8decc157c99763fe` SAFE, `cd1bc5fa6a08d0ce` SAFE, `0bd08f852be3d2cd` REFUSED (labelled copy), `ff86250b9b87fb1c` SAFE, `38d7cabb6f2d258b` REFUSED, and the banner door's row "measured by the window".
  - The makers table: `cddda622b9ee8aa0`, `0301ad641e1ccae3` and `25c184570cf69e73`.
  - The copies' rows say "(labelled copy)", and the paragraphs above each table say why.
  - The refusals (5088 r1, 5113) are stated as history.
  - Neither README holds a placeholder; the banner door's row is accounted for without one.
- **The account-name class, counted and not printed** (`grep -o -F` of the account name): 5087 r1 has 1 occurrence; the 5080 r1 copy 2; 5080 r2 1. All other carried files, both READMEs and the three texts have 0. The doors README discloses three files, and the makers README discloses "the round-1 copy twice and the round-2 report once". Both are true. This report holds none.
- **Wording.** The makers README's "The landing message quotes two of these reports" is loose (A3). The doors README's line 23 is part of B2.

### 6. The window, whole, and the resolver
- **Every refusal is present and reachable under `set -euo pipefail`.**
  - Each one is a `cond || { echo REFUSE…; exit 1; }`, a Python `sys.exit("REFUSE…")` or a failing `assert` under `python3 -I`, which still runs assertions.
  - The negated forms are safe under `-e`: `grep -q … && {…}` (line 96) and `! git merge-base --is-ancestor …` (line 136).
  - These are all present: `ANCHOR` refused (line 67); `SKIP_LEDGER` only with `DRY_RUN` (68); the inputs' shapes (69–78); the fixed records by sha and last line (80–84); the originals (85–87); the pins (89–95); placeholders (96); the message map-back (97–106); the origin (111–126: `remote.origin.url` exactly once and anchored; the `insteadOf`-expanded fetch URL anchored except under `DRY_RUN`; every `pushurl` anchored; any `pushinsteadof` refused; `get-url --push --all` equal to the fetch URL); `ls-remote` main = `EXPECT_BASE` (127); porcelain (128); no merge in progress (129); the tip present and refs agreeing (131–134); `a2eed0dfb` an ancestor (135); the tip not on main (136); the order guards (140–162); main's ledger (164); the rulings pin and the 12 cites with 144's option (166–190); `fix_plan`/log untouched (191); no open PR (192); merge exit 1 with exactly {map, register} and hunks 2/1 (203–208); the resolver (209); `archmap --check` (211); `merge --quit` (214–215); the carry's `cmp` (220–224); the verification block (226–286: 30 paths, 27 at the tip's blob in index and on disk, contract tree = index, 11 carried, 42 staged as 32 A / 10 M, tree = index, no migration, no SEALED path from the tree's own `tools/session.py`, no marker, register = HEAD's + 203 once, the ledger's five lines, three rows, counts, `route:` 1/0/1 and evidence cell, the guard); the ledger test in a `checkout-index` copy with the walls excluded, where a red refuses (288–298); the banner insertion-only directly above STAGING-1's banner, with the wrap regex, at-sign and person-data checks (300–318); the entry six lines and append-only (319–325); and the read-back (330–334, residue 44).
  - The resolver's rules (`resolve_5092.py`) are as listed: exactly the two conflicted files and no marker elsewhere; the register's one hunk at the file's end, HEAD's side whole, the tip's side as the addition over the merge base up to its joining blank, the headings 32a–32e in order, and each once; the map's dropped lines only count or Total lines, with migration rows kept; the contract's moved-key sets exactly {journey 1} from the tip and {3, 4} from HEAD, none moved by both, and other fields HEAD's.
  - `archmap.py` and `test_capability_ledger.py` both take their root from `__file__`, so the resolver's map regeneration and the ledger test read the tree they are in, not the caller's directory.
- **The captures match the code.** Every line of `dry-run-stand-1.txt`, `held/real-run-throw.txt` (the rehearsal's window output) and `controls-run-1.txt` matches a print statement or refusal string in the window or the resolver; the 13 control strings are the window's own, character for character. `held-runs-output-2.txt` shows the rehearsal exit 0 and residue 44, with `test_capability_ledger` "Ran 3 tests in 0.595s OK".
  - `held/window-rehearsal.sh` differs from the pinned window on line 114 only (it also admits the stand-in fetch URL). `diff` against the pinned window shows that one hunk.
- **The order guards, judged.**
  - The literals at lines 147–152 equal `dd03c699c:exchange/CHECKER_CHANGES.md:727` and `fcffe8192:…:727` byte for byte (Python equality: True, True). AC-10's heading is the same at its round-6 tip `77b93485c:727` (`cmp` 0).
  - **True on the main of MB-1's turn, as the order produces it, by reading:**
    - The last migration is 0131: STAGING-1 brings it, and nothing between STAGING-1 and MB-1 adds one.
    - There is no `evidence/*/mb-1-2026-10-12`.
    - Each heading stands once. AC-10's and STAGING-1's windows each assert that HEAD's register is a byte-prefix and that the branch's entry follows byte for byte, so neither rewrites a heading. `## 32a` and `## 35` counts are 0 at `89416c7b7`, `dd03c699c` and `fcffe8192`, and the 22 lines between `77b93485c` and `dd03c699c` add no `## ` line.
    - None of MB-1's 203 lines is there.
    - STAGING-1's banner sits directly under the anchor. Its opening matches the guard (the stand-in's `fix_plan.md:19`), and STAGING-1's final banner is byte-equal to the round-8 banner the stand-in used (`04b029f8aff82656` both).
  - **REFUSED on every earlier main:**
    - main now (`89416c7b7`): last migration 0129, measured;
    - after R-1: R-1 adds no migration;
    - after AC-10: 0130 (measured at `dd03c699c`; the maker's control 2 on `1b983a141` refused on exactly this);
    - STAGING-1 before AC-10: 0131, but AC-10's heading count is 0.
  - **REFUSED after MB-1 itself:** line 141 (the evidence directories), as well as the 203 lines.
  - **REFUSED if the appeals land first:** 0132 and the 203 lines. **REFUSED if EM-1 lands first:** EM-1's `## 32a…` headings.
- **The no-open-PR guard (line 192).** It refuses today, because R-1's PR #330 is open (`gh pr list` read at about 03:20). The window will not run until #330, and then AC-10's and STAGING-1's PRs, have merged.
- **The stand-in, and how it differs from the real base.**
  - `staging1-window-for-stand.sh` differs from STAGING-1's round-8 window (`abe888897cc00d3d`) on line 163 only: the real-run `MERGE_OUT` path is moved from `$L` to `<S>/mb1-land/round9/stand-merge-output-staging1.txt`.
  - STAGING-1's final window (round 9, `6f609f8b…`) adds only the FOLD-ROLE-1 STATE check and a comment. Its round-9 text edits touch only its makers README and message, so nothing that reaches MB-1's merge or guards.
  - `stand-staging1-window-run.txt` reads "staged: 25 paths = 14 branch-side + 11 carried records" and "residue: 27 lines".
  - `stand-fsck.txt` is 0 bytes. The exit 0 is the maker's claim; the capture holds no status. My own clone of the stand-in found every object it needed.
  - **The differences from the real main of MB-1's turn, judged against `git diff --stat 77b93485c dd03c699c`** (`…0130_an_ambiguous_send_reconciles_or_resends.sql | 6 ++++--` and `exchange/CHECKER_CHANGES.md | 22 +++`):
    - The 22 register lines are appended inside AC-10's entry and add no heading, so the conflict stays one hunk at the file's end. The resolver's rule does not depend on HEAD's length.
    - The 0130 header change leaves the last migration 0131, and the map is unchanged between the two commits (not in the stat).
    - The contract is not in the stat, so journeys 3 and 4 still come from HEAD.
    - The stand-in sits on `659efeedd` plus a stand-in rulings commit, not on `89416c7b7`. `git diff --stat 659efeedd 89416c7b7` lists six paths (the rulings file, three files under `evidence/doors/rulings-1-2026-10-13/`, `fix_plan.md` and `session/HANDOFF_LOG.md`), and the stand-in's rulings file hashes to the same `475970897b525c61…`.
    - R-1's 13 paths meet no MB-1 path, cited file, ledger, register, map, contract or migration.
    - So I find no difference that could change the merge's shape or any guard. This is reasoning: the real base does not exist yet.

### 7. Rule 38
- Every report the texts rest on is carried: 5087 r1 and r2, 5088 r1 (a copy) and r2, 5113, this report, 5073 (a copy) and 5080 r1 (a copy) and r2.
- Everything else they rest on is on main: rulings 144, 13, 125, 147, 64, 89, 123, 235, 265 and 276, rules 36 and 38, #326 at `e397136c5` (`merge-base --is-ancestor e397136c5 89416c7b7` true) and #329. PLAN-V2 F-6 is in the branch's own carried `PLAN-INV-4732-v2.md`.
- **Maker 5092's MB-1 LAND rounds 1–4, and this round's two reports, are not carried, and no text rests on a claim made only in them.** Each claim I traced is either re-derivable from git at the base or asserted by the window at run time. Decision 5 holds.
- Door 5113's carried report does cite two of that maker's uncarried reports (its round-2 decision 1 and its round-5 captures). A reader of that history cannot follow those two citations (A6).

## BLOCKING

**B1. The log entry commits a sentence about the message that the message does not make true.** Entry line 6 ends: "The landing message carries every ruling it cites with its line." The message cites rulings 64, 89, 123 and 235 with no file and no line: title line 1 "(rulings 64 89 123 144 235)", line 22 "Ruling 123, for the one bound file MB-1 moves", and line 26 "The instrument (rulings 64, 89, 123 and 235)". Measured with `grep -o -E '(RULINGS_[0-9-]+|STANDING_AUTHORITY)\.md(:[0-9]+)?'` on my filled copy, the message's file-and-line cites are `RULINGS_2026-09-12.md:262` ×1, `RULINGS_2026-09-30.md:154` ×2, `RULINGS_2026-09-30.md:27` ×1, `RULINGS_2026-10-13.md:21` ×2 (each followed by "and :51"), `STANDING_AUTHORITY.md:158` ×1, and `RULINGS_2026-10-11.md` ×1 with no line (the #326 sentence). `RULINGS_2026-09-24.md`, which holds 64 and 89, does not occur at all. Rule 36 appears in the message only inside door 5113's quoted words (its line 18), so it is not one of the message's own cites. The entry is a permanent, append-only record, and it would point a reader at lines the message does not carry. This is the class door 5113 refused as its B4. The cure is the hand's to choose, and either option re-pins `PIN_MSG` or `PIN_LOGENTRY`: (a) give the message the lines the window already verifies: 64 at `exchange/RULINGS_2026-09-24.md:78`, 89 at `:989`, 123 at `exchange/RULINGS_2026-09-30.md:15`, 235 at `exchange/RULINGS_2026-10-11.md:5`; or (b) strike the entry's sentence, or narrow it to the rulings it does carry with lines (144, 125, 265, 276, 13 and rule 38).

**B2. Two texts say the banner door reads, before the window, the merge on this landing's base, which cannot exist before the window.** Message line 24: "What neither code door read: the register's join and the regenerated map on this base, the contract's clean merge, the evidence-cell addition in the ledger, the two READMEs and the three labelled copies' first lines; the banner door reads them before the window, and the window asserts the join, the map, the contract and the ledger at run time." The doors README, line 23: "No code door read those three on this base, nor the ledger's evidence-cell addition, the READMEs or the labelled copy's first line. The banner door reads them, and the window asserts the register, the map, the contract and the ledger when it runs." This door read the resolver's code, the maker's dry-run and rehearsal captures, its own `merge-tree` and scratch merge on a copy of the stand-in (the join by the resolver's rule, the map's two conflict hunks and the contract's clean merge), and, in the bytes that land, the ledger's evidence-cell addition, both READMEs and the three first lines. It did not read the join, the regenerated map or the contract on "this base". That is main after STAGING-1, which does not exist until R-1, AC-10 and STAGING-1 land. I also regenerated no map: `archmap` is not in my brief, so "the regenerated map" is the maker's captured `archmap: … byte-equal` line, not my reading. So a carried report, this one, contradicts the coverage that both sentences attribute to it. Door 5123 refused the appeals' texts on this class (its B1), and §4.8 asks the banner door to flag a sentence about a run that has not happened. Nothing escapes a check: the window asserts the join, the map and the contract on the real base at run time, and the second clause of each sentence says so. The fault is the attribution. A cure, the hand's to word, for the message: "…; the banner door read the resolver, and the join, the map's hunks and the contract's merge as made on a stand-in of this base, and read the ledger change, the READMEs and the first lines as they land; the window asserts the join, the map, the contract and the ledger on this base at run time." The doors README needs the same distinction. This re-pins `PIN_MSG` and `PIN_README_DOORS`.

## Advisory
- **A1. Four banner lines open with a digit or a quotation mark** under the window's wrap with this fill (and with any fill of the same length).
  - Line 31 opens "60 → 61 and RED…", line 52 "2026-10-13 landed first…", and lines 35 and 45 a straight double quote.
  - None is a list marker under CommonMark (a digit run must be followed by `.` or `)`), and the window's regex admits all four, so the rendering is unaffected.
  - The brief's literal criterion "no line opening with a number" is not met. The cure round for B1 and B2 moves the wrap anyway; re-check it then.
- **A2. "19 records" (message line 5) and "nine records and two READMEs" (line 11) use two definitions of "record" in one message** (§3.3).
  - The branch's 19 evidence files include its two READMEs, `codex-finite-cure/MANIFEST.md` and `STATIC.json`.
  - "19 files" would agree with line 11's definition. The figure itself (+3990) is true.
- **A3. The makers README's "The landing message quotes two of these reports" (line 19)** is true for investigator 5073 ("in any record I found" is quoted). It is not true for maker 5080's round-2 report: the message states its two times as that report's claim but quotes none of its words. "Cites" would be exact. The README's next sentence says what is carried, so the content is not misstated.
- **A4. The texts present the 35a–35e reading as settled.** Banner, message and entry all say "read as 35a to 35e". None says the number is the hand's reading, put to the founder as batch item 9 (`STATE-2026-10-11.md`, 22:14 line), and I found no ruling that settles it. Door 5123's A6 noted the same for the appeals, and AC-10's and STAGING-1's signed texts use the same scheme.
- **A5. The doors README says the guard returned `[]` for each file "with or without the `_COMMIT_TRAILER` exemption".** For the banner door's report, that holds only if the report carries no trailer address. The window checks only the net kinds for a non-README file (line 281). This report contains no at-sign, so the sentence holds for this package. A raw check on `$ED/$BD` would make it hold by construction.
- **A6. Door 5113's carried report**, as history:
  - It cites two reports of maker 5092 that are not carried (its round-2 decision 1 and its round-5 `run5-*` captures).
  - At `:122` it quotes rule 36's text, including the option he selected. That text is already on main at `exchange/STANDING_AUTHORITY.md:144`.
  - Whether ruling 241 reaches a carried door report that quotes canon already on main is the hand's reading to make. I flag it and do not judge it.
- **A7. Two of the maker's relayed figures are loose**, and no landing text carries either:
  - Round 5's "That is the ledger's only `route:` reference, 1 → 0": `grep -c 'route:'` gives 63 on main and 64 on the packaged ledger, because J-1.interrupted gains `route:GET /r/{receipt}`. Only the `route:GET /api/reports/{report_id}` reference goes 1 → 0, and the texts say exactly that.
  - The copies' changed body lines are 1, 1 and 2 (5088, 5073, 5080 r1), not "1, 2 and 1" in that order.
- **A8. A refusal after line 203 of a real run leaves the clone mid-merge or staged.** It fails closed, but the clone must be discarded and re-made. Door 5123's A7 said the same for the appeals. The window prints nothing to say so.
- **A9. Cross-unit:** MB-1's package now appends nothing after the branch's 203 lines, which removes the register conflict the appeals' window expected (door 5123's A2). The hand's state records maker 4976's round 15 proving that case on a stand-in made from this package. That proof is the appeals' doors' to read, not mine.
- **A10. Wall hygiene in the scratchpad, not in the landing.** The maker's stand-in `<S>/mb1-land/round9/stand` is a checked-out clone: 43 walled names are in its index and all 43 are present on disk (counted by name, none opened). That is the same extraction as my disclosed slip. Nothing of it reaches the package or the landing, but the hand may want the stand-ins made with no checkout, or those files removed.

## Could not verify
- **The real base of MB-1's turn** (main after R-1, AC-10 and STAGING-1). It does not exist yet. The merge's 2/1 shape, the moved contract keys and every order guard on it are my reasoning from the stand-in, the three unit tips and `git diff --stat 77b93485c dd03c699c`. They are not a run.
- **`archmap --check`, the four other modules and `check_source`.** I did not run them: they are outside my brief. I read the maker's captures. `test_capability_ledger` is the one module I ran (below).
- **The rehearsal's `gh` read.** It was answered by the maker's stand-in `gh`. The real window's `gh pr list` has only refused so far (#330 is open).
- **The founder's word beyond the rulings files.** For rulings 144, 265 and 276 I read the dated rulings on main, which are the hand's record of his selections. I read no GitHub artifact of his account. Under §4.7(8), his word on them is established by the dated ruling and by nothing else I can reach.
- **"Made by maker 5080" for the 22 commits.** Git shows one identity, the hand's. Which agent ran them is the maker's claim.
- **This report as saved.** I checked my text before hand-back (person-data `[]`, no at-sign, no account name, no home path). The bytes the hand saves, and their sha, are the hand's to confirm. The window re-checks the last line and the person-data net.
- **The gate, CI, the records door and the real window run.** These are out of my lane.

## Runs, pasted
`test_capability_ledger`, in a `checkout-index` copy (1816 files) of my merged index. I excluded 43 walled names, counted and not printed; the copy holds 0 of them. The run used `SPINE_TEST_WORKER=5126`, `PYTHONDONTWRITEBYTECODE=1`, `PYTHONPATH=<copy>` and `python3 -P`, on Python 3.14.3.
- `uptime` at 03:35 read `load averages: 4.98 4.88 5.45`. With the packaged ledger: exit 0, `Ran 3 tests in 0.612s`, `OK`.
- `uptime` at 03:35 read `4.36 4.75 5.40`. With main's ledger copied over it (the red control, run second): exit 1, `Ran 3 tests in 0.569s`, `FAILED (failures=1)`, with "J-1.outsider: route `GET /api/reports/{report_id}` is not in the app's served routes".
- No `__pycache__` in the copy (0). The copy, the scratch clone and the stand-in mirror are deleted.

## Disclosures
- **My slip.** For the ledger run I made a non-bare scratch clone of my stand-in mirror under `<S>/5126/lt`. Its checkout wrote the 43 walled files, which the copy's filter later excluded, onto disk there. I opened none of them. I removed all 43 by their index names (`removed 43 of 43`) before the module ran, and later deleted the whole clone. The brief says walled paths are never extracted, and this extracted them for about a minute. The right form was a no-checkout clone with a filtered `checkout-index`.
- **A second, smaller write.** My helper's import of main's `pii.py` under `python3 -I` wrote a `__pycache__` directory inside `<S>/5126/` (`-I` ignores `PYTHONDONTWRITEBYTECODE`). I removed it. It was within my own directory.
- I spawned no agent and touched no container.

REFUSED
