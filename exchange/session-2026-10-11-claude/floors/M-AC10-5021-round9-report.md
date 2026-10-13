*Saved verbatim by the orchestrating hand from maker 5021's round-9 SubagentHandback message (AC-10's landing package, third cut: the cure of door 5074's round-7 refusal and door 5075's three advisories; the branch at `dd03c699c`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 21:29 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed. This file is the one the window's `MAKER_R9` input names. The hand's decision on the basis parenthesis: as the maker wrote it — each door named at the tip it signed — unless door 5075's round 8 signs the new tip, in which case both are named at `dd03c699c`.*

MAKER 5021: AC-10 round 9, the cure of door 5074's round-7 refusal, in the package at `<S>/5021/land/` (the third cut).

All six items are done, and every dry run and control behaves as intended. One consequence of the cure to know before round 10: with the anchored origin check, a real run can now pass only in a clone whose origin really is GitHub. So the throwaway real run refuses at the origin, by design. The inserted bytes are now proven inside dry run (b) instead.

`<S>` = `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad`.

**State**
- New branch tip: **`dd03c699c6cd655817424d6db86c9a7ef0fd74cb`**, one comment-only commit on `436acf0de`.
- Porcelain 0, 0 containers named 5021.
- Nothing pushed, no fetch, no `gh` write, nothing in H, no module runs.
- Clock 21:18:44 → 21:27:13 IST.
- I read both round-7 reports whole:
  - 5074: `DOOR-AC10-a-r7-5074.md`, REFUSED, B1 at :171;
  - 5075: `DOOR-AC10-b-r7-5075.md`, SAFE, A1–A4.

## 1. The origin (5074's B1; 5075's A3)

I chose **print-and-continue on a dry run**, not `url.insteadOf`. The reason is measured: `git remote get-url` expands insteadOf. In a scratch clone with origin `https://github.com/librationhq/platform.git` and an insteadOf to the local stand-in, `get-url` printed the local path, while `config remote.origin.url` printed the GitHub URL. So insteadOf cannot make a stand-in pass the anchored check, and the check also catches an insteadOf redirection (control below).

- **Real run:** the origin must match `^(https://github\.com/|git@github\.com:)librationhq/platform(\.git)?$`, otherwise `REFUSE: origin is not the GitHub remote: <url>`.
- **`DRY_RUN=1`:** it prints, for example, `  origin: <S>/5021/land/stand/github.com/librationhq/platform.git — a real run would REFUSE it (anchored: ^(https://github\.com/|git@github\.com:)librationhq/platform(\.git)?$); a dry run goes on`, and continues.
- **Before → after:** `grep -Eq 'github\.com[:/]librationhq/platform(\.git)?$' <<< "$ORIGIN_URL" || { echo "REFUSE: origin is not the GitHub remote"; exit 1; }` → `GITHUB_ORIGIN='^(https://github\.com/|git@github\.com:)librationhq/platform(\.git)?$'`, then the `ORIGIN_OK` branch above.

## 2. The resolver (5075's A1)

`<S>/5021/r6/resolve_5021.py`: sha `c7248203…` → **`84eeedcfaabfd557ed1170f553b5b9fcd20414d02c8772c00bc37b62ede0ba47`**.

In `mig()` hunk 4, the dropped text of ours must now equal exactly these three lines, or the resolver exits with `REFUSE: test_migrations.py hunk 4 would drop more than main's single ALWAYS anchor head:` and the text:
```
        self.assertEqual(
            sum(len(re.findall(r"ENABLE\s+ALWAYS\s+TRIGGER", s, re.IGNORECASE))
                for s in stripped), 107,
```
Every kept line of ours above them must be a comment, or it also refuses. It is re-pinned in the window and in SUMS.

## 3. `ANCHOR` (5075's A2)

The input is gone. The check is now `int(vals[0]) != measured → REFUSE: the ALWAYS anchor: the assertion's literal N is not the measured M`, where `measured` comes from the tree's own `sqltext.strip_comments`. Dry run (b) printed `test_migrations.py: one ALWAYS assertion, stripped), 110, — the measured count over 130 migrations (0001–0130) is 110`.

## 4. The branch commit `dd03c699c` (register +2 −0; no SQL, code or test)

Two dated lines are appended directly after the round-7 note:
- A-r7-1: "the count is **+20/−0**, measured with `git diff --numstat 77b93485c 436acf0de -- exchange/CHECKER_CHANGES.md`" (the measurement printed `20 0`).
- A-r7-2: the floor words in `test_ac10_crash_replay.py:4` and `test_workorder.py:245` cite `FLOOR-ENUMERATIONS.md`, which is not on main; it is the hand's file, and its landing is the founder's (docketed).
  - I wrote this line more narrowly than the brief's wording, because the bytes say so. The ratified row `MERGED_FLOORS_PROPOSAL.md:62` carries "1,000 = 5 kill points × 2 channels × 100", "100 concurrent CMMS search/create races on one correlation key", "15-minute ambiguity reconciliation window" and "the 5 founder kill points are a subset of the 12".
  - It does **not** carry the kill points' five names, the required results, or the race leg's closing words, "at most one canonical foreign projection may result". I checked by substring against the row.
  - So the line says those words can be checked only against the file until it lands.

## 5. The texts, before → after (full diffs in `land/dryrun9/*.r8-to-r9.diff`)

**Message** (sha `17e70615…` → `686cf058a4cb03a4e6c3a95370f8d1c37fd798c99801b5a0f4e26b13edca941c`)
- Net diff: "a2eed0dfb..436acf0de (36 commits …; tip 436acf0de…), 19 files, +2817 −43" → "a2eed0dfb..dd03c699c (37 commits …; tip dd03c699c6cd…), 19 files, +2819 −43". The register goes from (+244) to (+246).
- "the reports of rounds 6 and 7 are carried" → "rounds 6 to 8"; "read every round:" → "read rounds 1 to 7, and door 5074 round 8:".
- "- round 7, on 436acf0de and this package: __DOOR_R7_A__ and __DOOR_R7_B__." becomes two entries:
  - round 7: door 5074 "**Verdict: REFUSED, on one blocking finding, in the landing package; the branch delta is clean.**", its B1 "The landing window's origin check is not the hand's decision, and as built it admits a non-GitHub remote." (:171); door 5075 "**Verdict: SAFE.**", blocking "**None.**", ruling 123 "— NO";
  - "- round 8, door 5074 alone, on dd03c699c and the package's third cut, which cures its round-7 B1 (the window's origin check anchored on a real run): __DOOR_5074_R8__."
- The records paragraph now lists:
  - **doors:** r6 a and b (SAFE); r7 a (REFUSED), "carried as history beside door 5074's round-8 signature"; r7 b (SAFE); the round-8 report (SAFE);
  - **makers:** rounds 6–9, with `__MAKER_R9__`;
  - and "The signing reports are door 5075's round 7 and door 5074's round 8. A carried refusal is history … these eleven".
- Advisories: added 5074's A-r7-1 and A-r7-2 (taken, `dd03c699c`), and 5075's round-7 A1–A3 (taken) and A4 (left to the gate).
- The runs paragraph adds "round 9 appended two dated lines to the register".
- **Basis parenthesis, a change to the hand's exact wording, for you to approve:** "(doors 5074 and 5075 at 436acf0de, …)" → "(door 5075 at 436acf0de and door 5074 at dd03c699c, carried under evidence/doors/ac10-2026-10-13/)". The tip moved in this round, and door 5075 signed `436acf0de`, not `dd03c699c`. Whether door 5075 should read `436acf0de..dd03c699c` (two register lines) is yours to decide.

**Banner** (`48a4941b…` → `9cd4f164771de999f2d6a14ee62e441152bc8036a83360f3d7b84193621c2a7e`; 64 wrapped lines, longest 78, 0 bad)
- The tip: "at `436acf0de`" → "at `dd03c699c`".
- The doors sentence before: "…read every round; door 5074 refused round one, door 5075 refused round two, and each door signed every later round: … round seven `__DOOR_R7_A__` and `__DOOR_R7_B__`. Those four reports are carried …"
- After:
  - "…read rounds one to seven. Door 5074 refused round one and door 5075 round two, and both then signed every round through round six: …";
  - "In round seven door 5075 signed, `…/DOOR-AC10-b-r7-5075.md` SAFE, and door 5074 refused, `…/DOOR-AC10-a-r7-5074.md`, its B1 headed "The landing window's origin check is not the hand's decision, and as built it admits a non-GitHub remote." The window was cured in this package's third cut, and door 5074's round eight, `__DOOR_5074_R8__`, signs it SAFE.";
  - "The five reports are carried with this landing under rule 38, the refusal as history, beside maker 5021's reports of rounds six to nine …".

**Log entry** (`4ecdf2f7…` → `ce75c09bfc76a0dc96cb7f11a2ee91b76bf27ddd0c8c37a5edb34d917a94cded`)
- The tip and counts: `436acf0de` / 36 commits / +2817 → `dd03c699c` / 37 / +2819.
- "both signed rounds 3 to 7" → "both signed rounds 3 to 6; door 5075 signed round 7; door 5074 refused round 7 on the landing window's origin check and signed round 8 once it was cured".
- Records: "door reports of rounds 6 to 8 … the round-7 refusal as history … maker 5021's reports of rounds 6 to 9".

**READMEs**
- **Doors** (`1854b107…` → `40e4c053c95e69bb119f25ef51a90715c3547b277cafa7bd50fdf4b664fcff6d`):
  - five reports, with the line "The signing reports are door 5075's round 7 and door 5074's round 8. Door 5074's round 7 refused, and it is carried as history";
  - table rows: r7 a REFUSED `d066b7315084c08c`, r7 b SAFE `60a4d556322226e4`, and r8 with placeholders;
  - a paragraph quoting 5074's B1 and naming the anchored regex;
  - the pii line updated: 5075 r7 holds the one trailer address.
- **Makers** (`06956a48…` → `f8f82d2d76e013212bc64426f14f6cb60f5cb72069be1ef023604f76c40a7102`):
  - rounds 6–9; round 8 fixed at `af462546aa077192`; round 9 a placeholder;
  - it states that the round-8 report's account of the origin check is the defect door 5074 refused.

**The window's SAFE rule.** "Every carried door report ends SAFE" now applies to the signing reports, plus the banner door's:
- `BANNER_DOOR` and `DOOR_5074_R8` must end SAFE (inputs);
- each fixed record carries its required last line in `CARRY_FIXED`: r6 a SAFE, r6 b SAFE, **r7 a REFUSED**, r7 b SAFE, the maker reports `-`;
- these are checked with `tail -n 1` beside the sha pin.

## 6. The window diff (round 8 → 9, `land/dryrun9/free-tree-window-ac10.sh.r8-to-r9.diff`, 292 lines)

- `TIP` is now `dd03c699c6cd655817424d6db86c9a7ef0fd74cb`.
- Inputs are `EXPECT_BASE`, `LANDMSG`, `BANNER_DOOR`, `DOOR_5074_R8` and `MAKER_R9`. `ANCHOR`, `DOOR_R7_A/B` and `MAKER_R8` are gone.
- `CARRY_FIXED` holds 7 records with their last lines. The carry is 11 files: 5 doors + README, 4 makers + README.
- Placeholders:
  - message: `__BASE_SHA__`, `__DOOR_5074_R8__`, `__MAKER_R9__`;
  - banner: `__BANNER_DOOR__`, `__DOOR_5074_R8__`;
  - READMEs: `__R8_A_NAME/SHA16__`, `__R9_NAME/SHA16__`.
- The anchored origin check, with the dry-run print.
- The anchor check without `ANCHOR`.
- The staged set must be 19 + 11 = 30, and the residue 32.
- **A dry run now writes the banner and the entry into its temporary clone**, reads them back there, and prints the inserted block's sha256 and the `-U0` diff. That replaces the real-run byte proof the anchored check now prevents.
- All pins are updated.

## 7. Outputs

**Dry run (a)**, the literal stand-in at `659efeedd`. Exit 1:
```
  origin: <S>/5021/land/stand-a/github.com/librationhq/platform.git — a real run would REFUSE it (anchored: …); a dry run goes on
REFUSE: exchange/RULINGS_2026-10-13.md is not on main at its pinned bytes (rule 36)
```

**Dry run (b)**, the stand-in at `0c39ea2ea` (`659efeedd` plus the rulings file, kept from round 8; synthetic, local, never pushed). Exit 0. Its key lines:
```
  origin: <S>/5021/land/stand/github.com/librationhq/platform.git — a real run would REFUSE it (anchored: …); a dry run goes on
  rule 36: 17 cited lines open as cited, on main at this base
exchange/CHECKER_CHANGES.md hunk 1: ours 34 lines, theirs 245 lines -> 280 lines
  anchor: main's assertion dropped:                 for s in stripped), 107,
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
  (16 lines "= tip's blob: …")
  register: HEAD's 196398 bytes are a byte-prefix; the tail is the branch's entry byte for byte (246 lines, 58751 bytes)
  test_migrations.py: one ALWAYS assertion, stripped), 110, — the measured count over 130 migrations (0001–0130) is 110
  ALLOWED_WEAKENINGS: 65 keys, no duplicate, 0129 and 0130 each once
  carried: …/DOOR-AC10-a-r5-5074.md  0fac70782bcb7d4d  pii []  ends SAFE   (stand-in for round 8)
  carried: …/DOOR-AC10-a-r6-5074.md  e03722c6b1e70824  pii []  ends SAFE
  carried: …/DOOR-AC10-a-r7-5074.md  d066b7315084c08c  pii []  ends REFUSED
  carried: …/DOOR-AC10-b-r6-5075.md  efd9a258b901d098  pii []  ends SAFE
  carried: …/DOOR-AC10-b-r7-5075.md  60a4d556322226e4  pii ['email'] (the trailer address only)  ends SAFE
  carried: evidence/doors/ac10-2026-10-13/README.md  fd1fbafb638ea012  pii []
  carried: …/M-AC10-5021-round5-report.md  3632c7204fc35ca6  pii []   (stand-in for round 9)
  carried: …/M-AC10-5021-round6-report.md  d20dec9e05588f01  pii []
  carried: …/M-AC10-5021-round7-report.md  a59862d2b5842e07  pii ['email'] (the trailer address only)
  carried: …/M-AC10-5021-round8-report.md  af462546aa077192  pii []
  carried: evidence/makers/ac10-2026-10-13/README.md  302ecd82d2babf95  pii []
  staged: 30 paths = 19 branch-side + 11 carried records; the working tree equals the index
banner inserted … at fix_plan.md line 19 (64 lines + 1 blank, longest 78; no line opens with a number, a list marker, a heading or a quote; person-data [] for the banner and the entry) …
=== read-back (DRY RUN: in the temporary clone) ===
  fix_plan: +65 -0   log: +6 -0   (removed must be 0)
  residue: 32 lines (…), as expected
  inserted bytes: fix_plan.md block sha256 cb661eb646b214c5, log entry sha256 e3f516ee64572181
DRY RUN — every refusal passed (the origin as printed above); … <clone> was not written
```
The full output, with the inserted `-U0` diff, is in `land/dryrun9/dry-run-b-0c39ea2ea.txt`.

**The real run into a throwaway `--shared` copy** (origin a local path), then deleted. Exit 1, nothing written (porcelain 0):
`REFUSE: origin is not the GitHub remote: <S>/5021/land/stand/github.com/librationhq/platform.git`

**Controls** (all on a real run unless marked; each refused before any write):

| Control | Exit | Output |
|---|---|---|
| Mirror URL | 1 | `REFUSE: origin is not the GitHub remote: https://mirror.example.org/github.com/librationhq/platform.git` |
| Local path | 1 | the throwaway refusal above |
| GitHub URL redirected by insteadOf | 1 | `REFUSE: origin is not the GitHub remote: <S>/5021/land/stand/github.com/librationhq/platform.git` |
| Wrong SHA (dry run) | 1 | `REFUSE: HEAD 0c39ea2ea != 659efeedd` |
| A signing report not ending SAFE (`DOOR_5074_R8` = the round-7 refusal; dry run) | 1 | `REFUSE: the report does not end SAFE: exchange/session-2026-10-11-claude/floors/DOOR-AC10-a-r7-5074.md` |
| Resolver, with one extra assertion added to main's side of hunk 4 in a throwaway merge | 1 | `REFUSE: test_migrations.py hunk 4 would drop more than main's single ALWAYS anchor head:` followed by the three head lines and `        self.assertTrue(True, "a check main added beside the anchor")` |

**Other checks**
- `check_landing.py --message` on the filled message: exit 0; it printed the basis opening "founder 2026-10-11 · ruling 242 …".
- `git interpret-trailers --parse`: exactly `Landing-Basis:`, `Claude-Session:` and `Co-Authored-By:`.
- Person-data: banner `[]`, entry `[]`, both READMEs `[]` (as templates and as filled in the window), message `['email']` (the trailer only).
- Wrap hazards: none, under two sets of fills.

## 8. SUMS (`land/SUMS-ac10.txt`, rewritten)

- **Branch-side files at `dd03c699c`:** as in round 8, except `exchange/CHECKER_CHANGES.md` `b7b91aebc5ed42eff8ae26631fdd4f902a95b9163d984b7c38c2caade2f4aee8`.
- **The seven fixed records:**
  - r6 a `e03722c6…`, r6 b `efd9a258…`;
  - r7 a `d066b7315084c08c98fce8c162f86167f71ce68dd5c9da03ea157346c6ae8d59`;
  - r7 b `60a4d556322226e40571df19a77e9f139774ba8ed394d8f7bce995b42c853f3e`;
  - M6 `d20dec9e…`, M7 `a59862d2…`;
  - M8 `af462546aa077192b167dd7197c12bcea6522cdf033b5552588627708c33b678`.
- **The package:**
  - message `686cf058…`, banner `9cd4f164…`, entry `ce75c09b…`;
  - READMEs `40e4c053…` and `f8f82d2d…`;
  - window **`fa332166f92c190cb76141e8d9b1a4da19230b67d92479d93144d44a51cf694c`**;
  - resolver `84eeedcf…`.

## Disclosures
- **A slip:** one shell call computed the repository's common git dir as `$(cd /tmp && git -C … rev-parse …)`. That is a `cd` in a command chain, which the brief forbids. It changed nothing.
- **The stand-ins were changed to reach the new tip without a fetch:**
  - I added the main repository's object store as a git alternate in the two stand-in origins and the two stand-in clones (all my scratch);
  - I moved their `claude/ac10-crash-5021` refs to `dd03c699c` with `update-ref`, simulating the push you will make.
- The round-8 copies of every changed file are kept in `land/round8/`.

## What round 10 fills
- `DOOR_5074_R8`, door 5074's round-8 report path in H, which must end SAFE. The message's `__DOOR_5074_R8__` becomes `evidence/doors/ac10-2026-10-13/<basename>`.
- `MAKER_R9`, this report once saved, presumably `exchange/session-2026-10-11-claude/floors/M-AC10-5021-round9-report.md`. The message's `__MAKER_R9__` becomes its basename.
- `__BASE_SHA__`, the landing base, and `BANNER_DOOR` after the banner door signs.
- The real run must be made in a clone whose origin is GitHub's URL.

**Doors owed:**
- door 5074, round 8: the package cure and `436acf0de..dd03c699c`;
- door 5075 on `dd03c699c`'s two register lines, if you want both signatures on the new tip (the basis now names it at `436acf0de`);
- then the banner door and the records door.

dd03c699c6cd655817424d6db86c9a7ef0fd74cb
