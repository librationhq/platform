*Saved verbatim by the orchestrating hand from door 5074's round-7 SubagentHandback message (DOOR-AC10-a round 7, the ordinary door over AC-10's delta `77b93485c..436acf0de` and its landing package; REFUSED on the window's unanchored origin check; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 21:18 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5074, round 7 (ordinary door): AC-10's delta `77b93485c..436acf0de` on `claude/ac10-crash-5021`, and its landing package under `<S>/5021/land/`. Report-only: nothing edited, committed, pushed or fetched; no `gh`; no containers; nothing written in H or in the package.

**Verdict: REFUSED, on one blocking finding, in the landing package; the branch delta is clean.**
- **The delta is comment-only, as claimed.** By my own `cmp`, 0130's SQL from `BEGIN;` to the end is byte-equal before and after (12,246 bytes, sha256/16 `8403fc2938137160`). The register is +20 −0.
- **The package texts hold, fact by fact.** The net diff, the floor table, the exclusions, every door account, all 17 cited lines, the trailers, `check_landing --message` and the person-data guard all match the bytes.
- **The window's merge, carry and verification steps are real.**
- **The block (B1): the window's origin check is not the one the hand decided.** Line 91 still uses R-1's unanchored regex and refuses the same way on a dry run. As built, it admits a non-GitHub host whose URL merely ends in `github.com/librationhq/platform.git`.

**Opening (measured).**
- Clock (`date`): 21:06:35 IST at start, 21:13:43 IST at close, 2026-10-13.
- W's HEAD: `436acf0de088b2cdb89fe19282585a3f3b969813` at start and close. `status --porcelain --ignored`: 0 lines both times.
- Containers named 5074: 0 at start and close.
- Read whole first: the maker's round-7 and round-8 reports, and door 5075's round-6 report.
- The package files' sha256 equal the round-8 SUMS: message `17e70615…`, banner `48a4941b…`, entry `4ecdf2f7…`, READMEs `1854b107…` and `06956a48…`, window `969672a6…`, resolver `c7248203…`.
- All 19 branch-side files at `436acf0de` are in `SUMS-ac10.txt` (19 of 19). The four fixed records in H match their pins: `e03722c6b1e70824`, `efd9a258b901d098`, `d20dec9e05588f01`, `a59862d2b5842e07`.
- **A slip I disclose:** one shell call (filling a scratch copy of the message) ended with `cd <my scratch>/main 2>/dev/null; true`. That is a `cd` in a command chain, which the brief forbids. It changed nothing; the next call's working directory was reset.

## 1. The delta

**`db/migrations/0130_…sql`** (+4 −2, header only).
- The two lines ending "…register's entry 32; and the 0129 the hardener branch carries / (`0129_the_hardener_names_its_catalogs.sql`) is the known sibling." become four.
- The new four say "register's entry 32 (numbered 33 at landing, the hand's assignment of 2026-10-13: HARDENER-1 is entry 32 on main)", then the same sibling sentence.
- `BEGIN;` moves from line 172 to line 174. The SQL from there to the end is `cmp`-equal before and after.

**`exchange/CHECKER_CHANGES.md`** (+20 −0).
- A dated italic line sits directly under the entry's opening note: "Numbered **33** at landing (2026-10-13, the hand's assignment; round 7)…". It names the eight `### 32 · round N` sub-headings and the two in-text mentions. Both mentions exist as quoted: "Appended to entry 32" at :749 and "entry 32's round-2 `Digest:`" at :794.
- Then the round-7 note. Its quotations are accurate against the saved reports:
  - mine: "**Verdict: SAFE.**" (:5) and "**None.**" (:128);
  - 5075's: :5, :114, and the ruling-123 line at :130, "— NO" each;
  - 5075's A1 sentence "The landing is a merged state, not this tip." is at its :121.
- The note's revert line equals `git log a2eed0dfb..77b93485c` with the round-7 commit at its head, by construction.
- One defect, A-r7-1: the note says "Round 7 touches two files, this register (+N/−0)". The `N` was never filled.

## 2. The package texts, fact by fact

**`land-msg-ac10.txt`.**
- **The unit in its own words.**
  - The witness's opening, verbatim from `test_ac10_crash_replay.py:1–2`.
  - The migration's heading, verbatim.
  - The floor, against `MERGED_FLOORS_PROPOSAL.md:62` at `659efeedd`. "the sealed twelve-boundary × 250 matrix, the 100-race CMMS leg and the 15-minute reconcile-or-escalate assertion" matches the merged column. "1,000 = 5 kill points × 2 channels × 100" and "15-minute ambiguity reconciliation window" are verbatim from the same row.
  - `walk.py`'s docstring (9 lines) and `test_walk_join.py`'s (44 lines) at `659efeedd` say nothing this unit changes: no line mentions ambiguity, resend, crash, reaper or AC-10. So nothing in them goes stale, and the message does not claim the loop runs end to end.
- **The named exclusions.** All four are in the code's own words: the rail not walked (the witness's docstring); one lookup per row per beat, no cap and no timeout; `accepted_at` stamped at the reconcile; a `refused_other` row never closes (the `ponytail:` comments in `send.py`).
- **The net diff.** `git rev-list --count a2eed0dfb..436acf0de` = 36. `git diff --numstat a2eed0dfb 436acf0de` gives 19 files, +2817 −43, every file's pair equal to the message's: 0130 +408, `send.py` +279 −12, `worker.py` +97 −2, and so on down to the map +7 −4.
- **The floor table** (400 / 301 / 151 / 148, 1,000 rows, none FAILED) equals my round-5 and round-6 runs. Door 5075's rounds 5 and 6 report the same table (`DOOR-AC10-b-r5-5075.md:106`, `-r6-5075.md:90`).
- **The run lists.**
  - "by door 5074 and by maker 5021, each: …": exactly my round-6 list. The maker's round-6 report lists the same, plus `test_stranger`.
  - Door 5075's list matches its round-6 table (`:99–108`).
- **Anchor 110, and "Main's HARDENER-1 entry had expected 108".** Main's register at `659efeedd` reads "moves the anchor to 108" at `:756`. My round-6 count was 107 + 3 = 110.
- **The door accounts, each against its report** (`sed -n`/`grep` on the saved files):
  - Round 1, door 5074: "**Verdict: REFUSED, on one blocking finding.**" at `DOOR-AC10-a-5074.md:5`. Its B1 sentence is verbatim from `:137` without the bold `B1.` prefix. The report ends `REFUSED`.
  - Round 1, door 5075: ends `SAFE`.
  - Round 2, door 5075: the B1 sentence is verbatim from `DOOR-AC10-b-r2-5075.md:134`, and the report ends `REFUSED`.
  - Rounds 2 to 5 for door 5074, and rounds 3 to 5 for door 5075: each ends `SAFE`.
  - Round 6: as quoted.
- **The carried-records paragraph matches the window's carry step:** `CARRY_FIXED`'s four, the two round-7 reports, `MAKER_R8`, and two READMEs, 9 in all. "The commit carries the 19 branch-side paths, these nine, fix_plan.md and session/HANDOFF_LOG.md" equals the window's staged-set check plus its read-back.
- **The basis line's five cites open as cited.**
  - At `659efeedd`: `RULINGS_2026-10-11.md:33` "**Ruling 242 — …", `MERGED_FLOORS_PROPOSAL.md:62` "| **AC-10** |" (the tenth `**AC-n**` row, after :53–61), and `RULINGS_2026-09-12.md:262` "## 13. …".
  - In H, `exchange/RULINGS_2026-10-13.md` (sha256 `475970897b525c61…`, the pin, not yet on `659efeedd`): `:21` "**265 — …" and `:51` "**276 — …".
  - All 17 cites the window checks open as cited (17 of 17, my own run).
- **The basis cites no ruling numbered 259 or above except 265 and 276, as the delegation.** The subject reads "(rulings 242 265 276; 64 89 123 235)". Ruling 259, class 7, appears only in the body, for the number, and its paraphrase matches class 7's text on `RULINGS_2026-10-13.md:7`.
- **Ruling 241.** The message quotes no words of the founder. Its quotations are code, a migration heading and the ratified row on main. The rulings are described in the hand's headings' terms.
- **The trailers.** `Landing-Basis:`, `Claude-Session:` and `Co-Authored-By:` sit on lines 67–69, with no blank line between them. `git interpret-trailers --parse` returns exactly those three.
- **`check_landing.py --message`** (main's, from `659efeedd`) on my own filled copy (`__BASE_SHA__`=`659efeedd`, the two round-7 basenames, the round-8 basename): exit 0. It printed the parsed basis, opening "founder 2026-10-11 · ruling 242 …".
- **Person-data** (main's `pii.non_fictional_pii`):
  - the filled message: `['email']`, from the attribution trailer only, and `[]` with addresses set aside;
  - banner `[]`, entry `[]`, both READMEs `[]`;
  - the carried records: all `[]`, except the round-7 maker report's single address. By value, that address equals the tree's one `_COMMIT_TRAILER` row (prefix `evidence/`).

**The banner** (one line, 4,060 bytes, with three placeholders). It is true against the same bytes:
- the product;
- the walls and the ceilings;
- the table, reported by "the maker's runs and in each door's runs of rounds five and six" (true for both doors);
- the exclusions, including the rail's two deaths, verbatim from the witness's docstring;
- "0130 … entry is 33 … anchor is 110";
- "door 5074 refused round one, door 5075 refused round two, and each door signed every later round";
- "No sealed file, no ledger row, no activation, no real wire". None of the 19 paths is in `SEALED` or the ledger.

**The log entry** (six lines).
- It agrees with the message.
- "both signed rounds 3 to 7" anticipates this round's reports. It is true only if both round-7 reports end SAFE, which the window enforces before it writes.

**The two READMEs.**
- The quoted 5075 sentence, "Both re-bindings signed: … and the instrument is not weakened.", occurs exactly once in `DOOR-AC10-b-r6-5075.md`.
- Door 5075's round 6 has one advisory, A1 (`:118`), as the README says.
- The `_COMMIT_TRAILER` sentence and the shas are accurate.

## 3. The window, read whole

**Refusals: every one in the round-8 list is present, in order, and reachable under `set -euo pipefail`.**
- **The inputs:** the three door paths must end SAFE (`:54–58`); the `MAKER_R8` path (`:59–60`); no basename may overwrite a carried file (`:63–64`); the four fixed records must match their pins (`:65–67`); the pins of the banner, entry, READMEs and resolver (`:70–74`); no placeholder left (`:75`); the message's pin, read back with its four fills mapped to their placeholders (`:76–85`).
- **The base:** on `main` and HEAD = `EXPECT_BASE` (`:88–89`); the origin (`:91`); `ls-remote` (`:92`); a clean tree and no `MERGE_HEAD` (`:93–94`); `gh pr list` (`:95`).
- **The branch and the numbers:** the tip and its refs (`:97–100`); the ancestry (`:101–102`); last migration 0129 (`:104`); no `## 33` (`:106`); no evidence directories yet (`:107`).
- **Rule 36:** the rulings file pinned (`:109`), then the 17 cites (`:110–135`).
- **The two edited files untouched** (`:136`).
- **Merge:** exit 1, exactly the three files, with hunk counts 1, 1 and 4 (`:146–151`).

**The resolver (`resolve_5021.py`, sha `c7248203…`), read whole.**
- One rule, both sides whole and main's first:
  - the register `ours + "\n" + theirs`;
  - the map, main's rows then the unit's rows and the unit's Total, though the window regenerates the map anyway (`:153`);
  - `test_migrations.py` hunks 1–2 `ours + theirs`, hunk 3 `ours + "\n" + theirs`;
  - hunk 4: main's comment lines up to its `self.assertEqual(`, then the unit's comments and its single `110` assertion. Main's `107` is dropped and printed.
- It asserts that no conflict marker is left.

**The verification is real** (`:178–243`, Python, against the working tree and the index).
- `git diff --quiet <tip> -- <p>` and `git diff --cached --quiet <tip> -- <p>` for every branch-side path outside the three.
- The staged set is exactly the branch-side paths plus the 9 records, and the working tree equals the index.
- No conflict marker remains.
- The register: HEAD's is a byte-prefix, and the tail equals the branch's appended entry byte for byte.
- Exactly one ALWAYS assertion, whose value equals `ANCHOR` and the count measured with the tree's own `sqltext.strip_comments`.
- The migrations are contiguous, ending at `0130_…`.
- `ALLOWED_WEAKENINGS` has no duplicate key and holds 0129 and 0130.
- The 7 copied reports are `cmp`-equal to the hand's files (`:175–176`). Every one of the 9 is pii-checked, net of the one trailer address. Its literal equals the tree's `_COMMIT_TRAILER` value, which I compared by value without printing it.

**Insertion and append are as claimed.**
- The banner goes under the Now anchor and asserts `new.replace(b, "", 1) == s` (insertion-only).
- The entry asserts `nl[:len(L)] == L` (append-only).
- The read-back refuses any removed line (`:280`) and checks the exact residue (`:281–282`).

**`DRY_RUN=1` writes nothing in `<clone>`.** The merge, the carry and the checks run in a `--shared` temporary clone under the package directory, deleted by trap (`:138–140`). The banner step exits before writing (`:269–273`), and the script exits at `:277`.

**The origin check: no, the window as it stands does not do what the hand decided** (B1).
- Line 91 reads `grep -Eq 'github\.com[:/]librationhq/platform(\.git)?$' <<< "$ORIGIN_URL" || { echo "REFUSE: origin is not the GitHub remote"; exit 1; }`. It is unanchored, and it is the same on a real run and a dry run.
- Measured against the window's regex and the hand's anchored one:

| URL | window as built | the hand's anchored form |
|---|---|---|
| `https://github.com/librationhq/platform.git` | admits | admits |
| the SSH form (user `git`, host `github.com`, path `librationhq/platform.git`) | admits | admits |
| `https://mirror.example.org/github.com/librationhq/platform.git` | **admits** | refuses |
| `/tmp/stand/github.com/librationhq/platform.git` | **admits** | refuses |
| `https://github.com/librationhq/platform-fork.git` | refuses | refuses |

- The maker's dry run (b) and its real run into a throwaway pass this check only through that suffix, as its round-8 report says.

## 4. The dry-run outputs (`land/dryrun8/`)

- **Each output is a line the window prints, in the window's order.**
  - (a) is `:109`'s refusal.
  - The three controls are `:89`, `:57` and `:91`'s refusals.
  - (b) and the real run print exactly `:134`, the resolver's lines, `:155`'s check, `:193`, `:212`, `:224`, `:233`, `:241`, `:242`, then `:270–272` (dry) or `:275` and `:279–283` (real).
- **`inserted-fix_plan.diff`:** 60 added lines (59 banner + 1 blank), 0 removed.
- **`inserted-log.diff`:** 6 added lines, 0 removed.
- **`staged-numstat.txt`:** 28 paths. **`residue.txt`:** 30 lines.
- **The inserted banner's wrap, re-measured:** 59 lines, longest 78, and no line opens with a number, a list marker, `#` or `>` after the `> ` prefix.
  - The stand-in fills used the round-5 basenames, which are the same length as the real round-7 ones.
  - The window re-checks the wrap at run time anyway (`:259–260`).

## 5. `exchange/FLOOR-ENUMERATIONS.md` as provenance: a rule-38 matter or not?

**Where it stands.**
- Three branch files cite it as the source of the floor's wording: `test_ac10_crash_replay.py:4`, `test_workorder.py:245`, and the register's `:745`.
- It is not on `659efeedd`. It is committed only locally in H (`35ffbfaad`, "not pushed").
- Its own header says it is "THE HAND'S until the founder keeps or strikes it … its landing is a digest line". It was published under ruling 257.
- The kill-point wording the witness quotes ("before durable claim, …") appears nowhere on main today (`git grep` at `659efeedd`).

**My reading: not rule 38's letter.**
- Rule 38 forbids resting a landing on an unretrievable *report*.
- The landing's basis now rests on ruling 242 and `MERGED_FLOORS_PROPOSAL.md:62`, both on main and cited beside the file.
- The message rests no sentence on it (my grep agrees with the maker's).

**But it is rule 38's principle**, in its own words: "a citation a reader cannot retrieve is worse than no citation". Once landed, three files would point a reader at a file main does not hold. That is A-r7-2, not a block, because:
- the quoted words are in the docstring whole;
- the ratified row is on main beside the citation;
- the file's own path to main is named (a digest line).

## BLOCKING

**B1. The landing window's origin check is not the hand's decision, and as built it admits a non-GitHub remote.**
- **The defect.** `free-tree-window-ac10.sh:91` (sha256 `969672a6…`) uses R-1's unanchored `github\.com[:/]librationhq/platform(\.git)?$` and refuses identically in both modes.
- **The hand's decision**, as this brief states it: on a real run it must be `^(https://github\.com/|git@github\.com:)librationhq/platform(\.git)?$`; under `DRY_RUN=1` it may print and not refuse.
- **What I measured** (table above): any URL ending in `github.com/librationhq/platform(.git)` passes the window as built, including `https://mirror.example.org/…` and a local path.
- **Why it matters.** Every later base check reads that remote (`git ls-remote origin` at `:92`), and the gate it hands to pushes there. So a mis-set or hostile origin whose `main` matches `EXPECT_BASE` would pass the window.
- **The cure,** for the orchestrator to dispatch:
  - anchor the regex on a real run;
  - under `DRY_RUN=1`, print the mismatch and continue;
  - re-pin the window in `SUMS-ac10.txt`, so the next door reads the changed bytes.
- **The branch delta and the five texts are not affected,** and they need no change for this.

## Advisory

- **A-r7-1. An unfilled placeholder in an append-only record.** The register's round-7 note says "this register (+N/−0)". The measured value is +20/−0. Since the register is append-only, a dated line after it is the cure.
- **A-r7-2. `FLOOR-ENUMERATIONS.md` is cited as provenance in three landed files, but is not on main** (item 5). Either it lands first, by its digest line, or a dated register line says where the quoted floor words can be checked.
- **Carried, unchanged:**
  - A-r6-2: the migration number in `send.py`'s ERROR string, which the hand carries;
  - A-r5-1: a `refused_other` row never closes (P2);
  - round-2 A5: PS-104's 60 s is below PS-9's 300 s, the founder's.

## Could not verify

- **The window's real run against GitHub:** `ls-remote origin`, `gh pr list` and the push. I made no network call and no `gh` call. The maker's dry runs used local stand-ins.
- **The stand-in commit `0c39ea2ea`,** which simulates #328. I did not re-run the window. I read its outputs and its code.
- **The landing's own oracle,** which the brief leaves to the gate. No module ran this round. The delta is comment-only by the SQL `cmp` and `git diff` above.
- **The founder's clearance for publishing the founder lane's floor wording to main** (ruling 257's reach beyond FLOOR-ENUMERATIONS itself). That is his and the hand's to judge.
- **The banner door's report and the round-7 reports' final names.** They are inputs at run time.

REFUSED
