*Saved verbatim by the orchestrating hand from door 5121's round-2 SubagentHandback message (the banner door on STAGING-1's landing package after maker round 8: SAFE, no blocking item, five advisories; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 02:36 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. The hand's decisions: A1 (the STATE-file guard, two lines), A3 (the makers README's 'last three maker rounds') and A4 (the §4.8b bullet) go to maker round 9 with re-pins, then this door's round 3; A2 is taken (the batch file joins the next records landing); A5 is the hand's policy question for the founder's batch.*

# DOOR 5121, round 2 — the banner door on STAGING-1's landing package after maker 5100's round 8, the cure of my round-1 refusal

**What I read.** This opening names it, because the doors README's row for this report says so.
- Round 8's package under `<S>/5100/land/`, each file whole:
  - the message, banner, entry and two READMEs;
  - the window and the resolver;
  - `SUMS-staging1.txt` and every file in `dryrun/`.
- Their round-7 copies under `land/round7/`. These are byte-equal to what I judged in round 1: `729174ce`, `656173dc`, `ffae5d16`, `23d2a8f5`, `f08a23ae`, `052f88c1` and `c4e5e0b2` (sha256/8).
- Maker 5100's round-8 report, whole.
- Investigator 5099's report, by its headings, its base and a scan for words of the founder.
- Doors 5101 and 5102: their round-4 advisory lines.
- Commit `b170850df`'s subject.
- Main at `89416c7b7`: the cited lines, the STATE file, and the batch file (by a count only).
- FOLD-ROLE-1's line in H.
- R-1's staged file list, read with `--no-optional-locks`.

**What round 1 refused, so that this carried report stands alone.** My round-1 report (REFUSED, written for package round 7) had two blocking findings:
- **Round-1 B1.** The message called H's `STATE-2026-10-11.md` "a file not on main". It is on main.
- **Round-1 B2.** The log entry said ruling 262 commits the closure of all four open ceilings. Its three closures reach two of them.

It also had nine advisories. The ones that bear on this round:
- **Round-1 A1:** no push-URL check in the window;
- **Round-1 A2–A8:** wording;
- **Round-1 A9:** investigator 5099's report was cited by the migration's header but not carried.

Maker round 8 is the cure.

**About this report.** I am Claude Opus 5.5, worker 5121, and I built none of this. Report only:
- nothing written in H or W, no fetch, pull or push, no `gh` write, no container, no module run, no window run;
- the `gh` reads were `gh api …/commits/main` and `gh pr list`.

Clock (local machine clock, IST, read with `date`): opened Wed Oct 14 02:24:25 IST 2026, closed 02:32:43 IST.

Notation: `<S>` is the session scratchpad, H the hand's checkout, W the unit's worktree `staging1-5100`.

## The charge, item by item

### 0. The bytes
`shasum -a 256` over the package equals the round-8 SUMS. SUMS itself is `9bfff67e8d789f1b…`.

| file | sha256 (16 hex) |
|---|---|
| message | `da5eecee8bb9c91d` |
| banner | `04b029f8aff82656` |
| entry | `b28ef22625df2403` |
| doors README | `36745fab572ffa98` |
| makers README | `364217c439e1708a` |
| window | `abe888897cc00d3d` |
| resolver (unchanged) | `a304b044a5b7cf35` |
| `INV-STAGING-1-5099.md` in H | `9ecbe0f0514b1501` |

- The six earlier fixed records are unchanged, and so is the round-7 report `bf61286957b85bcf`.
- My `sums14.py` over the round-8 SUMS printed `branch-side: ok=14 bad=0`.
- Main is `89416c7b7`, by local `refs/remotes/origin/main` and by `gh api repos/librationhq/platform/commits/main --jq .sha` → `89416c7b76aa…`. Its parent is `659efeedd`.
- `git diff --stat 659efeedd 89416c7b7` touches six files: RULINGS-1's records, `fix_plan.md` and the log. So main's `pii.py`, `sqltext.py` and `check_landing.py` are unchanged from round 1.

### 1. B1: cured, and true at `89416c7b7`
Message line 17 now reads "(exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1332 in the hand's checkout; main's copy of that file predates the line)". The window's comment (:78) carries the same words.

On main the file has 427 lines, and in H it has 1796:
- `git -C H show "89416c7b7:exchange/session-2026-10-11-claude/STATE-2026-10-11.md" | wc -l` → `427`;
- `wc -l <` H's file → `1796`.

Line 1332 does not exist on main. `git grep -c -F "FOLD-ROLE-1" 89416c7b7 -- …STATE-2026-10-11.md` exits 1.

"Predates" holds by date as well:
- main's copy (blob `c2351f07`) was last written by `e397136c5` at 2026-10-13 02:22:32 +0530;
- the FOLD-ROLE-1 line first enters H's file at `36d6b11c8` (`git log -S`), at 2026-10-13 12:28:45 +0530.

H's line 1332 still carries the window's fixed string: `grep -c -F` gives `1`.

The sentence's truth depends on main's copy at the landing base. See A1 below.

### 2. B2: cured. A8's banner sentence: true, and consistent with the fourth ceiling
The entry now reads: "…stay open, by name; ruling 262 commits the deployment-side closure of the last two (the fold under its own role, the chain closed to the app role, the owner's DISABLE TRIGGER refused), which the hand's docket carries as FOLD-ROLE-1; the hide and the forged INSERT are later work, as the migration's header names it."

- **The last two.** In the entry's own list, "the last two" are "the app role's direct write of the chain" and "the owner's DISABLE TRIGGER".
- **Ruling 262's line on main** (`89416c7b7:exchange/RULINGS_2026-10-13.md:13`):
  - its question names "the fold under its own role; the app role unable to append to the sealed chain; DISABLE TRIGGER refused to non-superusers";
  - its selected option names "the fold's own role, the chain closed to the app role, and the owner's DISABLE TRIGGER refused".
  - The parenthesis takes its words from those two (question and option text), and it reaches exactly those two ceilings.
- **The header at `fcffe8192`:**
  - :106-111 gives the hide's upgrade as "an `events.staging_id` link … — a later unit";
  - :125-128 gives the forged INSERT's as "the producer's attribution checked at the boundary that stages it; not a table guard".
  - "Later work, as the migration's header names it" is true of both.

The banner now reads: "Ruling 262 commits, before the first real campus, the deployment-side closure of the chain write and of the owner's DISABLE TRIGGER (…), which the hand's docket carries as FOLD-ROLE-1; a superuser stays outside any schema guard, and the hide and the forged INSERT are later work, as the header names it."
- **"A superuser stays outside any schema guard"** is the header's own sentence (:146-147, "A superuser stays outside any schema guard (the apply harness's own honest scope)"). It is true of the schema: no trigger, RLS policy or grant binds a superuser, who can disable or drop the triggers themselves.
- **Consistent with the fourth ceiling.** The banner's fourth ceiling reads "a table owner or a superuser can disable the triggers". Ruling 262 refuses DISABLE TRIGGER to non-superusers. So naming "the owner's DISABLE TRIGGER" as closed and the superuser as outside splits that ceiling exactly as the ruling does. That is why the maker's choice not to write "the last two" in the banner is right.

### 3. A1: the push-URL check, as I measured it
The round-8 window (`r2/window-diff-mine.txt`, my own `git diff --no-index` against `round7/`) has five changes for A1:
- `ORIGIN_RE` is hoisted at :102, with round 7's anchored pattern unchanged;
- the fetch test is `[[ "$ORIGIN_URL" =~ $ORIGIN_RE ]]`, unquoted on the right (:104);
- after :106's rewrite print, a comment (:107) and my five lines (:108-112) are inserted byte for byte as I gave them: `PUSH_CFG` with its while-loop matching each `remote.origin.pushurl`; the `^url\..*\.pushinsteadof$` refusal; `PUSH_URLS="$(git remote get-url --push --all origin)"`; and its equality with `FETCH_URL`;
- all of it sits before `ls-remote` (:113);
- there is no `DRY_RUN` branch, so the refusal is the same in dry and real runs.

**The maker's captures** (`dryrun/`):
- `ctl-push-pushurl.txt` → `REFUSE: a configured push URL of origin is not the GitHub remote: <S>/5100/land/stand-b.git`;
- `ctl-push-pushinsteadof.txt` → `REFUSE: a pushInsteadOf rule would send the gate's push elsewhere`;
- each string is the window's own echo, verbatim;
- `ctl-push-norewrite.txt` → `PASS: push URL(s) … = fetch URL …`, printed by `dryrun/pushblock.sh`.
  - `sed -n '2,12p' pushblock.sh | cmp - <the window's :102-112>` → `cmp=0`, so its body is the window's lines verbatim. Only its `set -euo pipefail` and the final PASS echo are added.

**My own replay.** I ran the window's :102-112, extracted (`r2/winpush.sh`), under `GIT_DIR=` each of my four round-1 scratch repositories. Exit statuses were read directly:
- `t1` (insteadOf stand-in): `exit=0 PASS`;
- `t2` (pushurl elsewhere): `exit=1 REFUSE: a configured push URL …`;
- `t3` (pushInsteadOf): `exit=1 REFUSE: a pushInsteadOf rule …`;
- `t4` (plain GitHub origin): `exit=0 PASS`.

Dry run (a) and dry run (b) both print the origin rewrite line and then nothing from the push block, so the stand-in passes it.

### 4. A9: investigator 5099's report carried
- **Guard.** Main's `pii.non_fictional_pii` (round 1's `piicheck.py`) gives `raw [] net []`. Its 6 at-signs are all `example.edu`, which `registered_email` admits.
- **No words of the founder.** A scan for "founder", "his word", "he said" and "selected" finds only the wall-exclusion strings at :23 and :345.
- **Makers README row:** `| INV-STAGING-1-5099.md | investigator 5099 | … measured on main at a2eed0dfb before the unit | 9ecbe0f0514b1501 |`. The report's :3 says "Measured on `main` at `a2eed0dfb`", and its :14 gives the rev-parse.
- **The counts:**
  - window :59 adds it to `CARRY_FIXED`, with the sha equal to the file;
  - :74 adds it to the MAKER_R7 overwrite case;
  - :225 refuses unless the record count is 11 (`!= 11`);
  - `dry-b.txt` prints `carried: …/INV-STAGING-1-5099.md  9ecbe0f0514b1501  pii []` and `staged: 25 paths = 14 branch-side + 11 carried records`;
  - `real-throw.txt` prints `residue: 27 lines`;
  - `wc -l` gives residue 27, staged-numstat 25 and evidence-staged 11;
  - the message says "these eleven";
  - a scan of all five texts for `ten|10|24|25|eleven|11` finds no stale count.

### 5. A2–A8, against the bytes
- **Round-1 A2.** The doors README's :3 now says the landing carries "the reports of door rounds 4 and 5 and the banner door's", and that "the register entry this landing carries records their verdicts". The tip register records all six door-round 1–3 verdicts, with names and SAFE/REFUSED, on lines :760, :789, :790, :812 and :813.
- **Round-1 A3.** The new bullet holds against the bytes:
  - 5101's door-round-4 A1 at :145, A2 at :152, A3 at :153 ("true at `35b4a07cf`") and A4 at :154;
  - 5102's door-round-4 A1 at :141;
  - `b170850df`'s subject ends "(door 5101's round-4 A1, A2)";
  - the count A3 names is the carried round-5 report's :60 ("three in `test_migrations.py`").
  - The doors README's :30 ("which were taken, which left and which answered") is now true.
- **Round-1 A4.** A scan for "round" not prefixed by "door" or "maker" in all five texts finds only two quotations of door 5102's own words (the message's "Round 6 changes words only." and the README's "round 6's 4 files") and file names.
- **Round-1 A5.** "(`spine_app`'s DELETE and TRUNCATE die by privilege, 42501, before the triggers)" is in the message (line 7), the banner and the entry. It is the witness docstring's and tests' fact.
- **Round-1 A6.** :204 reads `l[:1] in ("+", "-")`, and `dry-b.txt` prints "71 lines, line for line" for `db/apply_harness.py`.
- **Round-1 A7.** "the register holds this unit as entry 34 (headed 32 (provisional))".
- **Round-1 A8.** See item 2.

### 6. The re-pins and the runs
- **Every PIN equals its file's sha256.** My script read the PIN lines out of the window: PIN_BANNER, PIN_LOGENTRY, PIN_MSG, PIN_README_DOORS, PIN_README_MAKERS and PIN_RESOLVER each `True`. PIN_RULINGS13 is `True` against H's file and equals main's (`git show 89416c7b7:… | shasum` → `475970897b525c61…`). Each `CARRY_FIXED` sha is `True` against H.
- **The message pin.** I filled a copy with `89416c7b7`, my carried path and the round-7 report's name, and replayed the window's pin check verbatim: `pin holds: True`.
- **The banner wrap.** With `DOOR-STAGING1-banner-5121.md` it gives `lines 54 longest 78 bad [] at-signs 0`. With `DOOR-STAGING1-banner-r2-5121.md` it gives 54 lines, longest 78, bad `[]`. Either name for this report passes.
- **The dry runs and the real run.** Every line of `dry-b.txt` and `real-throw.txt` is a print of the window or the resolver, in code order. That includes "71 lines", the eleven `carried:` lines, "staged: 25 paths …", "Would insert 53 banner lines" (the stand-in fill is 26 characters long), and "fix_plan: +54 -0 log: +6 -0".
- **The staged files.** `staged-numstat.txt` sums to +2697 −22 over 25 paths. `inserted.diff` has 0 removed lines.
- **The six controls.** Each prints the window's own refusal string verbatim: wrong sha, not SAFE, pin off, ANCHOR, wrong URL and suffix URL.

### 7. The cites on main at `89416c7b7`; rule 36; ruling 241; the trailers; the checker
**The cites.** The texts hold 17 full `file:line` strings (14 in the message, 3 in the entry), plus 3 bare continuations (`:989`, `:51`, `:51`): 12 distinct lines. `r2/cites2.py` read each with `git show 89416c7b7:<file>`. The 11 rulings and authority lines open as cited:
- `09-12:262` `## 13. THE AUTHORITY THAT REPLACES IT …`;
- `09-24:78` `## 64 · …`;
- `:989` `## 89 · …`;
- `09-30:15` `## 123 · …`;
- `10-11:5` `**Ruling 235 — …`;
- `10-13:7` `**259 — The ten standing authorities, granted.**`;
- `:13` `**262 — Item 52, the staging area.**`;
- `:21` `**265 — Item 42, …`;
- `:51` `**276 — Ruling 265's reach.**`;
- `SA:143` `**36 · …`;
- `SA:158` `**38 · …`.

The twelfth, `STATE-2026-10-11.md:1332`, is absent on main (the file has 427 lines), as the message now says.

**The basis's words.** Line 13 carries "The record's reading stands; STAGING-1 lands".

**Rule 36.** The 2026-10-13 rulings file is now on main, predating the landing. The `Landing-Basis` rests on 262, 265, 276 and 13 only, and is unchanged from round 7.

**Ruling 241.** Round 8 adds no quotation of his words. The new parentheses are question and option text, unquoted.

**The trailers and the checker.**
- Main's `check_landing.py --message` on my filled copy gave `exit=0` and printed `founder 2026-10-13 · ruling 262 (exchange/RULINGS_2026-10-13.md:13 — the record's reading stands; STAGING-1 lands) · …`.
- `git interpret-trailers --parse` to a file gave `exit=0` and three keys, `Landing-Basis`, `Claude-Session` and `Co-Authored-By`, in the message's last paragraph.

**The guard.** pii over the round-8 texts gives banner, entry and both READMEs `[] / []` with 0 at-signs, and the message `['email'] / []`, the trailer alone.

### 8. The two items the maker left
- **The 0131 header's cite of item 52 of `FOUNDER-BATCH-2026-10-11.md`** (:24-26). It does not block.
  - A migration's header is immutable once landed, so the cure is not an edit. The cure is the cited item reaching main.
  - Main's copy at `89416c7b7` has no item-52 mention (`git grep -c … 89416c7b7 --` exit 1). H's committed copy has it (`grep -c` → `1`; `git status` clean for that file).
  - So the next records landing that carries H's batch file makes the cite retrievable.
  - Meanwhile the substance is on main at `89416c7b7`: ruling 262's line (`RULINGS_2026-10-13.md:13`), which carries item 52's question and the selected option.
  - None of the five texts cites item 52's batch entry, and the landing's basis rests on ruling 262's line, not on it.
  - See A2.
- **The round-7 report's :58 slip** ("Item 52's batch file is not on main either"; the file is on main, and only item 52 is not). It does not block.
  - It is a maker's claim, carried verbatim under rule 38. The makers README frames every maker report as "a claim, not a check". No landing text repeats it.
  - This report, which is carried, records the correction: main's copy of the batch file exists and lacks item 52.

### 9. The rest of round 1, where the bytes moved
- I word-diffed each text against `round7/`. The changes are exactly the maker's list:
  - the message, 16 edits;
  - the entry, 3;
  - the banner, 6;
  - the doors README, 12;
  - the makers README, 12.
- Every changed sentence is read above. Each holds against the bytes I cite, apart from the slip in A3 below.
- Unchanged sentences keep my round-1 reading, which found them true.
- **The doors README's quotations of door 5102** are prefixes of its own lines (door round 4's :150, door round 5's :111 up to its first full stop), kept as written.
- **The makers README's description of 5099's report** matches the report's headings (items 1–5: the attack surface, what rests on it, the witnesses, the reach and the cure shapes) and its :1 ("before and after the fold").
- **Rounds 1–3 and STAGING-1 records on main:** `git ls-tree -r 89416c7b7 -- exchange/ evidence/ | grep -c -E "STAGING1|STAGING-1"` → `0`. So the message's "files not on main" (line 34) still holds.

## BLOCKING

**None.**

## Advisory

- **A1. B1's sentence is true at `89416c7b7`, and nothing in the window keeps it true at the base it will land on.**
  - If any landing before STAGING-1 carries H's `STATE-2026-10-11.md` to main, main's copy would carry FOLD-ROLE-1's line, and "main's copy of that file predates the line" would become false in the commit. R-1's staged set, read with `--no-optional-locks`, does not include it; MB-1's and AC-10's I did not read.
  - Cure, if the hand wants the guarantee, beside the window's FOLD-ROLE-1 check, read whole first as the register is:
    - `STATE_HEAD="$(git show "HEAD:$X/STATE-2026-10-11.md" 2>/dev/null || true)"`;
    - `! grep -q -F 'FOLD-ROLE-1' <<< "$STATE_HEAD" || { echo "REFUSE: main's STATE-2026-10-11.md now carries FOLD-ROLE-1; the message's 'predates the line' would be false"; exit 1; }`.
  - Otherwise the hand confirms it at the window.
- **A2. Name `FOUNDER-BATCH-2026-10-11.md` (item 52) for the next records landing.** That is item 8's cure for the header's immutable cite, beside the records door's report already owed.
- **A3. The makers README's :5 says the carried reports are maker 5100's "for its last three maker rounds", but the last maker round is now 8.**
  - Maker round 8, the cure of the banner door's round-1 refusal, changed only the texts and the window. Its report is not carried.
  - The record stays whole, because this report, carried as `BANNER_DOOR`, reads round 8 change by change.
  - One phrase would make :5 exact: "for maker rounds 5 to 7 (maker round 8 changed only these texts and the window, and the banner door's carried report reads it)". A re-cut means a re-pin of `PIN_README_MAKERS` and SUMS.
- **A4. §4.8b asks the texts to say which lesser findings were not applied, and why.**
  - All of my round-1 advisories were applied except A9's two notes (item 8 above).
  - The message's "Advisories, taken or left" could add one bullet: "banner door 5121's round-1 A1–A9 taken; its notes on the header's item-52 cite (the batch file to the next records landing) and the round-7 report's :58 (append-only) left". A re-cut would need re-pins.
- **A5. A class, not judged here: 5099's report, like the carried maker reports, holds scratchpad paths that include this machine's account name.**
  - Main already holds the same string in many evidence files, by the maker's count 287 at `89416c7b7`. I did not re-count.
  - No guard reads `.md` files for it: `test_session_tool`'s home-path scan covers `.py` sources only.
  - Whether evidence should carry it is the hand's policy question, not this landing's.

## Could not verify

- **The real base.** Main after R-1, MB-1 and AC-10 does not exist. AC-10's branch is still `dd03c699c`. MB-1's carried set I did not read. The window fails closed on any change of merge shape. A1 above covers the one sentence whose truth the base could change.
- **The maker's runs.** I ran no window, dry run or module. The dry-run, real-run and control captures are the maker's, read against the code. My own runs were the pin replay, the checker, the trailer parse, the wrap, the guard and the push block on scratch repositories.
- **His word.** As in round 1: the rulings exist in the hand's rulings file, now on main at `89416c7b7`. I read no GitHub artifact of his account, so under §4.7(8) his word is NOT ESTABLISHED beyond that record.
- **The name this report is saved under.** Both 28- and 31-character names pass the window's regex, its overwrite list and the 78-column wrap.

**Disclosures.**
- No walled path was opened. Of main's and H's batch file I printed only counts. Of H's STATE file I printed only `grep -o` fragments naming R-1, and line 1332's match count.
- The "R-1" fragments are the hand's notes, and I quote none of them here. R-1's staged set I read from its clone's index.
- One read used `git diff … | sed` into a file, so the printed exit status was sed's. The diff's content is what I read.
- Scratch is under `<S>/5121/r2/`: `state-main.md`, `window-diff-mine.txt`, `cites2.py`, `msg-filled.txt`, `check_landing.out`, `trailers.txt`, `win-102-112.txt`, `winpush.sh`, `winpush-t1..t4.out`, `banner-wrapped.txt` and `draft.txt` (this report, as checked by main's guard: pii `[]`, 0 at-signs, no account-name path).

SAFE
