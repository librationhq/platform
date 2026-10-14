*Saved verbatim by the orchestrating hand from door 5120's round-3 SubagentHandback message (the banner door on AC-10's seventh cut: REFUSED on B1 — the order sentence's 'and lands when he gives it' claims a landing not happened, against the hand's own record of what waits on the founder, and 'eleven files' counts R-1's landing short — and B2 — the makers README's :30 retells door 5074's round-7 refusal beside the heading it copies; everything else holds, the hand's rule applied across the five texts; four advisories; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 04:56 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. The hand's classification: both faults are the hand's own words from its brief, confined to landing texts, every fact verified, the door having signed the sixth cut — ruling 259 class 1, cured in maker 5021's round 14 for this door's round 4; a further refusal goes to a fresh door under ruling 237, not another loop. A1 (the one-line refusal) and A2 (round 1's refusal and the advisories left, named) are taken in the same cut; A3 and A4 stand.*

# DOOR 5120, round 3: the banner door on AC-10's landing package (seventh cut, maker 5021 rounds 13 and 13b)

**What the earlier rounds of this door did.** Both are saved under `exchange/session-2026-10-11-claude/floors/`.
- **Round 1** (`DOOR-AC10-banner-5120.md`) read the fifth cut and ended `REFUSED`. In its own heading (`:165`): "**B1. As cut, the package cannot land in the order the brief and the hand's record name, after MB-1. On that base three of its facts are false, and the window refuses there only by accident, after it has merged, resolved, carried and staged in the real landing clone.**"
- **Round 2** (`DOOR-AC10-banner-r2-5120.md`) read the sixth cut, with BLOCKING "**None.**" (`:132`), and ended `SAFE`.
- This round reads the seventh cut.

**Run details.**
- **Model:** Opus 5.5 (`claude-opus-5-5`), as my harness states. I cannot see the run's effort level.
- **Clock** (`TZ=Asia/Kolkata date`): opened 04:45:15 IST, closed 04:53:56 IST, 2026-10-14.
- **Abbreviations:** `<H>` is the hand's worktree, `<W>` is AC-10's worktree, `<S>` is the session scratchpad, `<L>` = `<S>/5021/land`, `<F>` = `<H>/exchange/session-2026-10-11-claude/floors`.
- **What I wrote:** report-only. Writes went only to `<S>/5120/r3/` (`spans.py`, `textcheck3.py`, `check_landing.out`, `trailers.txt`, `banner-wrapped-r3.txt`); nothing went into `<H>`, `<W>` or the package.
- **Commands:** no fetch, no window run and no module run. `gh` was used for reads only. I made one `bash -n` syntax check. Clones were read with `--no-optional-locks`. No `cd` in any chain.
- **State at open and close:** `<W>` HEAD `dd03c699c6cd655817424d6db86c9a7ef0fd74cb`, `status --porcelain --ignored` 0. `<H>` porcelain 0.
- **GitHub:** main is `89416c7b76aaa5b87ef0dcd0c530a72fb64d5cee`, and the open-PR count is 0.

## The bytes this report judges (sha256 at 04:46, again at 04:53; each row matches `<L>/SUMS-ac10.txt`, sha `f0901bd2…`, 54 lines)

| file | sha256 |
|---|---|
| window | `24cb13022ceca13d38b9ab60ad1c31251e3c897af071d4587b78756ba5abe843` (306 lines) |
| message (template = `filled/`) | `524518256efb6368471d8e612e2ed1f7343081eb97f76f1a269c168328a7a88f` |
| banner (template = `filled/`) | `5558913b7429dbfaff0f45419eda6f37eb1ffc94e76bcaa84168a900d964467e` |
| entry | `90d09661f47121d2bfca0b5e4c7e9d9be910cf96b10adbfeac754d5650f7cd64` |
| doors README (template = `filled/`) | `acc4270b0f0ce77cbd810fff101474f2c145ea5afbe696c947a9f6ce72d60a77` |
| makers README (template = `filled/`) | `4736fe31a917afafb3aad70c12ecf0e038c9db6a16ad317542382c7cb7b9d884` |
| resolver | `84eeedcfaabfd557…` (unchanged) |
| the hand's filled message for `89416c7b7` (`dryrun13b/`) | `c947294ca0f275aea442247f065438f8657b0043b252bd8813dd1574ce400e8b` |

`<L>/round12/` holds exactly the bytes I signed in round 2: message `32d66b27…`, banner `e4d2bf9a…`, entry `a6539d47…`, READMEs `8a6ffb2f…` and `8f8c9af2…`, window `39f21759…`.

## The charge, item by item

**(1) The order sentence** (banner; message line 5; entry line 4; doors README line 48). Its words: "AC-10 lands after RULINGS-1 and before MB-1; R-1, a records landing of eleven files under exchange/ and no code, register, map, contract or ledger path, is held for the founder's word (the hand's batch item 13, exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1826, a line main's copy of that file predates) and lands when he gives it."

- **"after RULINGS-1": true.** The base is `89416c7b7` (#329). The window's rule-36 pin binds it (`:141`): `git show 89416c7b7:exchange/RULINGS_2026-10-13.md | shasum -a 256` gives `475970897b525c61…`. Control 4 refuses a `659efeedd` base with that line's string.
- **"before MB-1": true and guarded.** At `89416c7b7` there is no `## 33[ (]` or `## 32a` heading, there are 0 `mb-1`/`ac10` evidence directories, and the last migration is `0129_the_hardener_names_its_catalogs.sql`. The guards are `:137` and `:138`, and control 3 refuses with `:137`'s string.
- **"is held for the founder's word": true.**
  - `<H>`'s state file (1838 lines now) has `:1826`, the 04:01 entry "Added to his next batch — item 13, R-1's third refusal by the fresh door, a page under ruling 237", and `:1830`, the 04:13 amendment carrying the hand's rule.
  - `:1834`, the 04:25 entry, reads "**R-1 IS HELD for the founder — item 13, amended a second time.** … no window runs for R-1 until his word", and its queue gives "**AC-10 lands first** on main at `89416c7b7`".
  - Main's copy has 427 lines (`git show 89416c7b7:… | wc -l`), so "a line main's copy of that file predates" is true.
- **R-1's staged index.** `git --no-optional-locks -C <S>/r1-5/clone6 diff --cached --name-status` (HEAD `89416c7b7`) lists 11 lines, all `A`, all under `exchange/`. A grep for code, register, map, ledger, contract, `fix_plan`, `HANDOFF_LOG` or `evidence/` patterns counts 0.
- **But the sentence holds two claims the evidence does not carry. See B1.**
- **The guard question.**
  - "After RULINGS-1" is bound by the rule-36 pin, which suffices: that file reached main only with RULINGS-1.
  - "R-1 is held" is bound for the planned run by `EXPECT_BASE=89416c7b7`, held exactly at `:104` and `:121`. R-1's closeout file is absent there (`git ls-tree 89416c7b7 exchange/CODEX-CLAUDE-CLOSEOUT-2026-10-11.md` prints 0 lines).
  - Off-plan, a base carrying R-1 would pass every refusal. The records door's read of the PR base is a real second check, so the one-line refusal is not owed. Because B1 moves the pins anyway, it would cost nothing (A1).

**(2) The hand's rule of 04:13** (`STATE-2026-10-11.md:1830`).
- **The four replacements of round 13b.** My script compared each quoted span with the bold span of its source line (`DOOR-AC10-a-r7-5074.md:171`, `DOOR-AC10-b-r2-5075.md:134`):
  - entry line 6: “B1. The landing window's origin check …” is the exact `:171` span, with `B1.`;
  - message round-8 bullet: "The landing window's origin check …" is the exact `:171` span, with "B1" outside the quote as in its round-7 bullet;
  - makers README `:6`: “B1. The resend guarantees 0129 claims for `spine_app` …” is the exact `:134` span;
  - makers README `:30`: the exact `:171` span, with `B1.`.
- **The words beside them, judged under the rule:**
  - **Entry line 6:** "door 5074 refused round 7, in its own heading: …" carries no count, scope or summary. It complies.
  - **Message round-8 bullet:** "the package's third cut, which cures door 5074's round-7 B1, …" names the cure in the texts' own words. It complies.
  - **Makers README `:6`:** "door 5075's round-2 B1 cured, in its own heading: … with the loop and the exact witnesses". The trailing words describe round 3's other work, not the refusal. It complies.
  - **Makers README `:30`:** "The round-8 report's account of the origin check is what door 5074's round 7 refused, in its own heading: …" does not comply. See B2.
- **Read across all five texts for words about a refusal beside a door's name:**
  - **Counts of refusing reports by name:** message `:50` and doors README `:14` ("Three reports refused … door 5074's rounds 1 and 7, and door 5075's round 2"), and banner and entry "the three refusals as history" (each names the three in the same paragraph). These are counts of refusing reports by name, which the hand's answer keeps. They comply.
  - **Doors README `:14`:** "Each refusal was cured in the next round, and the same door signed the cure." This states when and who, with no findings, and it was verified in round 2 (5074 r2 `:5`, 5075 r3 `:5`, 5074 r8 `:5`). It complies.
  - **Doors README `:39`:** "(0129 is the number 0130 then bore.)" glosses a number inside the copied heading, not the findings. It is true (the round-6 re-key). It complies.
  - **Doors README `:40`:** "The window was cured in the package's third cut: on a real run the origin must match `…`. Door 5074's round 8 signed that cure." It names the cure by the window's own literal. It complies.
  - **Banner:** "The window was cured in this package's third cut" names the cure in the texts' own words. It complies.
  - **Makers README `:12`:** "the cure of door 5074's round-7 refusal" carries no scope. It complies.
  - **The copied verdict lines** "**Verdict: REFUSED, on one blocking finding.**" (message `:39`, doors README `:38`) and the round-7 form (message `:43`) are the doors' own words, verbatim, kept on the hand's instruction (see A3).

**(3) Pins, mapping, syntax, window identity.**
- `PIN_BANNER` `5558913b…`, `PIN_LOGENTRY` `90d09661…`, `PIN_MSG` `52451825…`, `PIN_README_DOORS` `acc4270b…`, `PIN_README_MAKERS` `4736fe31…` and `PIN_RESOLVER` `84eeedcf…` each equal their file.
- The hand's filled copy maps back with its one fill: the base sentence appears once and there are 0 `__`, and it hashes to `524518256efb…` (= `PIN_MSG`).
- `bash -n <L>/free-tree-window-ac10.sh` exits 0.
- `diff round12/free-tree-window-ac10.sh free-tree-window-ac10.sh` gives `7,9c7,12` (the header comment) and `33,37c36,40` (five pin lines: banner, log entry, message and both READMEs; round 13 moved four and 13b three, five in all). No guard, refusal string or `CARRY_FIXED` row changed.
- The 23 carried records are unchanged: the same pins I verified in round 2.

**(4) The dry runs, against the code** (line numbers are the seventh cut's).
- **`dryrun13b/dry-run-89416c7b7.txt`** (151 lines), on a shared clone of `<L>/clone` at `89416c7b7`, prints in code order:
  - `:108` origin and `:117` push (the shared clone's origin is local, so "would REFUSE");
  - `:166` "17 cited lines";
  - the resolver's 1/1/4 lines with `anchor: … 107,`, then archmap;
  - 16 "= tip's blob" lines (`:213`);
  - `:232` (196,398-byte prefix; 246 lines, 58,751 bytes), `:244` (110 over 130), `:253`;
  - 25 `carried:` lines, the READMEs at `acc4270b0f0ce77c` and `4736fe31a917afaf`, and `:263` "44 paths = 19 branch-side + 25";
  - `:291` "(70 lines + 1 blank, longest 78; …)", inserted above RULINGS-1's banner;
  - `:292` "after its line 1627" (main's log after #329), then "+71 -0 / +6 -0", "46 lines", the inserted bytes, the `-U0` diff (70 `+> ` lines) and the DRY RUN line.
  - The `:169` open-PR read passed silently with the real `gh`, matching my read of 0.
- **`diff` of the 13 and 13b outputs** gives exactly 4 lines: `56c56` (makers README sha16 `8f8c9af25afe2d91` → `4736fe31a917afaf`), `63c63` (log-entry bytes `8eea741d…` → `0df54e96…`), `141c141` (the diff's index line) and `150c150` (the entry's Basis line).
- **The six controls**, each the window's own string:
  - (i) the sixth cut's window against the new texts: `REFUSE: the banner is not the pinned bytes`, which is `:86`'s string in the sixth cut;
  - (ii) the old order words: `REFUSE: the message differs from the pinned bytes beyond its base sha` (`:99`);
  - (iii) a `## 32a` base: the origin and push lines, then `REFUSE: main already holds MB-1's register entries (## 32a): AC-10 lands before MB-1` (`:137`);
  - (iv) a `659efeedd` base: the origin and push lines, then `REFUSE: exchange/RULINGS_2026-10-13.md is not on main at its pinned bytes (rule 36)` (`:141`);
  - (v) round 13's window against the 13b texts: `REFUSE: the log entry is not the pinned bytes` (`:87`);
  - (vi) round 13's filled message against the 13b window: `REFUSE: the message differs from the pinned bytes beyond its base sha`.
- **`<L>/clone` (read-only):** HEAD `89416c7b7`, porcelain `--ignored` 0. `remote get-url origin` and `get-url --push --all origin` both print `https://github.com/librationhq/platform.git`, so the real run's `:110` and `:119` checks would pass.

**(5) Text checks.**
- `PYTHONDONTWRITEBYTECODE=1 python3 -P <H>/evals/check_landing.py --message <the hand's filled copy>` exits `0`. It prints "founder 2026-10-11 · ruling 242 (exchange/RULINGS_2026-10-11.md:33 — …". `<H>`'s checker, `pii.py` and the register test equal `89416c7b7`'s (`git diff --stat` empty).
- `git interpret-trailers --parse`, unpiped into my scratch, exits 0 with `Landing-Basis`, `Claude-Session` and `Co-Authored-By`. The last blank line is 70 of 73. The session id equals my own attribution instruction (count 1).
- **The guard:**
  - message `['email']` (one "@", the trailer's) and `[]` with it set aside;
  - banner wrapped with the r2 or r3 fill: `[]`, 0 "@";
  - entry `[]`, 0 "@", 6 newlines, no placeholder;
  - doors README `[]` (its one "@" sits in the escaped regex);
  - makers README `[]`, 0 "@".
- **The wrap at 78.**
  - The r2 fill gives 70 lines, longest 78, 5,172 bytes, sha256 `20e378208f64ca33…` (the maker's figure).
  - The r3 fill (`exchange/session-2026-10-11-claude/floors/DOOR-AC10-banner-r3-5120.md`) gives 70 lines, longest 78, 5,172 bytes, sha256 `0badf2efebe7c7c2…`.
  - Both fills appear once. No line opens with a digit, a list marker, a heading, a quote or a fence.
- **Every new quoted span is verbatim** in its source (item 2). The counts: message 25 straight, banner 3, entry 1 curly, doors README 8, makers README 2 curly.

**(6) The rest.**
- Every unchanged sentence keeps my round-2 reading.
- The window's 17 `CITES` are byte-identical, and I read each opening at `89416c7b7` in round 2 (same commit). Rule 36 holds.
- Ruling 241: the new sentences quote nothing of his. "held for the founder's word" is not his words, and every new span is a door's heading.

**(7) My round-2 advisories.**
- **A1** (no "after R-1" guard) is moot: the words are gone (`grep -c 'after R-1'` gives 0 per the maker, and my diff agrees). Its successor is this round's A1.
- **A2** (the round-1 refusal unnamed) stands. The texts name only "the banner door's report …, a file not on main". §4.8b says "A lesser finding does not block, but say in the banner which lesser findings you did not apply and why". The hand took the same point for MB-1 (door 5126's A1; `STATE-2026-10-11.md:1828`).
- **A3** (the date) stands as advisory, on the precedents I cited (`e397136c5`; #327).

## BLOCKING

**B1. The order sentence asserts a landing that has not happened, and it counts R-1's landing short.**
- **The claim.** In all four texts the sentence ends "is held for the founder's word … and lands when he gives it". That claims R-1 will land: a run that has not happened (§3.16: "Never write a claim about a run that has not happened"; §4.8 charges the banner door to flag it).
- **It is not established against the hand's own record.** `STATE-2026-10-11.md:1834` lists what waits on him: "whether R-1's loop continues …, whether a second fresh door replaces door 5026 for R-1's texts, or whether the eleven Codex records land another way". On the third option, "R-1 … lands when he gives it" is false.
- **The count.** The same sentence calls R-1 "a records landing of eleven files under exchange/ and no code, register, map, contract or ledger path".
  - Eleven is R-1's staged payload (clone6).
  - R-1's own message (`<S>/r1-5/land-msg-r1-5.cure8.txt`) says "Also in this landing: this landing's entry appended to session/HANDOFF_LOG.md and the banner at the head of fix_plan.md's Now section", and its window writes both (`free-tree-window-r1-5.cure8.sh:4`).
  - AC-10's own message counts those two paths separately for itself ("the 19 branch-side paths, these twenty-five, fix_plan.md and session/HANDOFF_LOG.md").
  - The repository's door calls `fix_plan.md` "the ledger" ("THE LEDGER READS TAIL-FIRST"), while these texts use "ledger" for the capability ledger ("no ledger row").
- **The cure is the hand's.** One form: "R-1, whose payload is eleven records under `exchange/` and no code, register, map or contract path, is held for the founder's word (the hand's batch item 13, `…STATE-2026-10-11.md:1826`, the hold at `:1834`, lines main's copy of that file predates)." That is present tense with no future clause, applied in the four texts with their pins and the window's header comment re-cut.

**B2. Makers README line 30 retells door 5074's round-7 refusal in the maker's words beside the heading it copies, against the hand's rule of 04:13 and §4.7(3).**
- **The sentence.** "The round-8 report's account of the origin check is what door 5074's round 7 refused, in its own heading: “B1. …” (`DOOR-AC10-a-r7-5074.md:171`)." The clause "… is what door 5074's round 7 refused" states the refusal's object in words that are not the door's.
- **The door names a different object.** Its B1 body names the window: "`free-tree-window-ac10.sh:91` (sha256 `969672a6…`) uses R-1's unanchored …" (`:172`). The round-8 report's own account flagged that check "For your decision — the origin check is unanchored" (`M-AC10-5021-round8-report.md:140`).
- **This is the pattern the hand's rule names** at `:1830`: "a sentence that summarises a refusal in the hand's words beside the heading it copies".
- **The cure is the hand's.** For example, the bare form the entry uses: "Door 5074's round 7 (`DOOR-AC10-a-r7-5074.md:171`) refused, in its own heading: “B1. …”". Or delete the sentence: the doors README already carries the refusal.

This is this door's second refusal of AC-10's banner (round 1 and round 3). §4.8b's sentence on two refusals, and ruling 259 class 1's line between wording and substance, bear on what follows. Both are the hand's to apply.

## Advisory

- **A1. "R-1 is held" has no window refusal.**
  - `EXPECT_BASE=89416c7b7` binds the planned run, and the records door's read of the PR base is a second check. That suffices.
  - Since B1 moves the pins, one line would close the off-plan case at no cost: refuse when `exchange/CODEX-CLAUDE-CLOSEOUT-2026-10-11.md` is in `git ls-tree HEAD`.
- **A2. The texts do not name this door's round-1 refusal or the advisories left (§4.8b).**
  - Round 1 is `floors/DOOR-AC10-banner-5120.md`, whose heading is copied above. The advisories left are round 2's A2 and A3.
  - Under the hand's rule, the round-1 report would be named with its heading verbatim and nothing else. The MB-1 precedent took the same point.
- **A3. The copied verdict lines carry the doors' own count ("on one blocking finding").** The rule's letter allows "its heading verbatim". These are verdict lines, kept verbatim on the hand's instruction. They are the doors' words, not a summary in the hand's, so the hand may keep them. I note them so the records door reads the same line.
- **A4. The dates "2026-10-13" in the banner head and the entry heading** stand on the precedents of round 2 (`e397136c5`'s 10-11 entry landed 10-13; #327's 10-12 banner landed 10-13). The landing is now 2026-10-14 at the earliest.

## Could not verify

- **The real run and the gate from `<L>/clone`.** I verified its HEAD, porcelain and both remote URLs, not the run.
- **Which of the three options at `:1834` he will choose.** That is why B1(a) is a claim and not a fact.
- **Hold-close paraphrase in the 23 carried records** beyond my round-2 name scans. That is a disclosure door's reading.
- **The gate, CI, the records door and the merge.**
- **This report as the hand saves it.** I checked my text before handing it back: no email-shaped string, no home-directory path, no account name.

REFUSED
