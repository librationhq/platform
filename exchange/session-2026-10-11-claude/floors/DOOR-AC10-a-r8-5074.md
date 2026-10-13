*Saved verbatim by the orchestrating hand from door 5074's round-8 SubagentHandback message (DOOR-AC10-a round 8 under §4.8b: the cure of its round-7 B1 in AC-10's third-cut package, and the delta `436acf0de..dd03c699c`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 21:34 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed. This file is the window's `DOOR_5074_R8` input.*

DOOR 5074, round 8 under §4.8b: the cure of my round-7 B1. AC-10's branch delta `436acf0de..dd03c699c` on `claude/ac10-crash-5021`, and the landing package's third cut under `<S>/5021/land/`. Report-only: nothing edited, committed, pushed or fetched; no `gh`; no containers; no `cd` in any command chain this round; nothing written in H or in the package.

**Verdict: SAFE.** My round-7 B1 is cured as the hand decided.
- **The origin check.** On a real run the window now refuses any origin that does not match `^(https://github\.com/|git@github\.com:)librationhq/platform(\.git)?$`. Under `DRY_RUN=1` it prints the URL and the real-run outcome, then goes on.
- **The rest of the cut holds.** The resolver's and the anchor's tightenings are real, and the six controls' outputs are exactly what the code prints.
- **The texts.** Every fact checked against `dd03c699c` and the saved reports is true, including my own round-7 refusal, copied verbatim.
- **The delta** is the two dated register lines and nothing else.
- **One residue, advisory (A-r8-1):** the anchored check reads the fetch URL. A `remote.origin.pushurl` or a `url.*.pushInsteadOf` rule can still send the gate's push elsewhere. I measured that in a scratch repository.

**Opening (measured).**
- Clock (`date`): 21:29:34 IST at start, 21:32:42 IST at close, 2026-10-13.
- W's HEAD: `dd03c699c6cd655817424d6db86c9a7ef0fd74cb` at start and close. `status --porcelain --ignored`: 0 lines both times.
- Containers named 5074: 0 at start and close.
- Read whole first: the maker's round-9 report, the window, the resolver, the two READMEs, the three texts, and the outputs and diffs in `land/dryrun9/`.
- **The package's sha256 match the round-9 SUMS:**
  - window `fa332166f92c190c`, resolver `84eeedcfaabfd557`;
  - READMEs `40e4c053c95e69bb` and `f8f82d2d76e01321`;
  - message `686cf058a4cb03a4`, banner `9cd4f164771de999`, entry `ce75c09bfc76a0dc`.
- **The seven fixed records in H match their pins in `CARRY_FIXED`, with their pinned last lines:**
  - r6 a `e03722c6b1e70824` SAFE; r6 b `efd9a258b901d098` SAFE;
  - r7 a (mine) `d066b7315084c08c` REFUSED; r7 b `60a4d556322226e4` SAFE;
  - M6 `d20dec9e05588f01`, M7 `a59862d2b5842e07`, M8 `af462546aa077192`.

## 1. The delta

- `git diff --stat 436acf0de dd03c699c`: `1 file changed, 2 insertions(+)`, `exchange/CHECKER_CHANGES.md` +2 −0. No SQL, code or test moved.
- `git rev-list --count a2eed0dfb..dd03c699c` = 37. `git diff --numstat a2eed0dfb dd03c699c` gives 19 files, +2819 −43. The register is +246 against base (244 + 2).
- **The A-r7-1 line.** "the count is **+20/−0**, measured with `git diff --numstat 77b93485c 436acf0de -- exchange/CHECKER_CHANGES.md`". I re-ran that command and it printed `20 0`. True.
- **The A-r7-2 line, and the maker's narrowing.** The measurement holds. Against `MERGED_FLOORS_PROPOSAL.md:62` at `659efeedd`, by substring:
  - **in the row:** "1,000 = 5 kill points × 2 channels × 100", "100 concurrent CMMS search/create races on one correlation key", "15-minute ambiguity reconciliation window", "the 5 founder kill points are a subset of the 12";
  - **absent from the row:** "before durable claim", "after claim/before call", "provider call in flight", "zero dropped intents", "visible and linked", "at most one canonical foreign projection may result", "reconciles or escalates".
  - So "the kill points' five names and the required results … are not in that row, and neither are the race leg's closing words … Until the file lands, those words can be checked only against it" is exactly true.
  - The line names the two test files. It does not name the register's own `:745` citation of the same file, which sits in the same entry a few screens above.

## 2. The texts, re-checked where the bytes moved

**The message** (filled in my scratch with `659efeedd`, `evidence/doors/ac10-2026-10-13/DOOR-AC10-a-r8-5074.md` and `M-AC10-5021-round9-report.md`).
- **Net diff:** "a2eed0dfb..dd03c699c (37 commits …), 19 files, +2819 −43". Every per-file pair is as measured.
- **Round 7, line 43.** My report's own words:
  - "**Verdict: REFUSED, on one blocking finding, in the landing package; the branch delta is clean.**" is verbatim from `DOOR-AC10-a-r7-5074.md:5`;
  - the B1 "The landing window's origin check is not the hand's decision, and as built it admits a non-GitHub remote." is verbatim from `:171`, without the bold `B1.` prefix;
  - the report ends `REFUSED`.
  - Door 5075's round 7: "**Verdict: SAFE.**" (`:5`), "**None.**" (`:97`), "— NO" on its ruling-123 line (`:120`), and the report ends `SAFE`.
- **Rounds 1 and 2:** unchanged and verbatim, as in my round 7.
- **The records paragraph:** five door reports (r6 a/b SAFE, r7 a REFUSED "carried as history", r7 b SAFE, the round-8 report SAFE) plus README, and maker reports 6–9 plus README. That is eleven, equal to `CARRY_FIXED` (7) + `DOOR_5074_R8` + `MAKER_R9` + 2 READMEs.
- **The basis parenthesis** "(door 5075 at 436acf0de and door 5074 at dd03c699c, carried under evidence/doors/ac10-2026-10-13/)" is true of the signatures as they stand.
  - Door 5075's round-7 report read `77b93485c..436acf0de` and signed it.
  - This report reads `436acf0de..dd03c699c` and signs it.
  - It stays true only with this report ending SAFE, and the window refuses a `DOOR_5074_R8` that does not end SAFE (`:59–63`).
- **Checks on the filled message:**
  - main's `evals/check_landing.py --message` (from `659efeedd`): exit 0, printing the basis "founder 2026-10-11 · ruling 242 …";
  - `git interpret-trailers --parse`: exactly `Landing-Basis:`, `Claude-Session:` and `Co-Authored-By:`, on lines 70–72 after one blank line;
  - person-data: `['email']`, one address, the trailer; `[]` with it set aside.

**The banner.**
- **The doors sentence is true:**
  - "Door 5074 refused round one and door 5075 round two, and both then signed every round through round six": 5074 signed rounds 2–6 and 5075 rounds 3–6;
  - "In round seven door 5075 signed … and door 5074 refused …, its B1 headed "…"" is verbatim;
  - "door 5074's round eight, `__DOOR_5074_R8__`, signs it SAFE" holds once this report is filled in.
- "at `dd03c699c`" in A MERGED STATE.
- Person-data `[]`.

**The entry.**
- "`dd03c699c` (37 commits …, +2819 −43 …)".
- "both signed rounds 3 to 6; door 5075 signed round 7; door 5074 refused round 7 on the landing window's origin check and signed round 8 once it was cured".
- "door reports of rounds 6 to 8 … the round-7 refusal as history … maker 5021's reports of rounds 6 to 9".
- All true. Six lines. Person-data `[]`.

**The READMEs.**
- **Doors:** the table rows and shas match the files. The B1 quotation is verbatim, and the regex is the window's `GITHUB_ORIGIN`. "Door 5075's round 7 signed with four advisories" matches its A1–A4.
- **The pii line:** door 5075's round 7 holds one address. By value it equals the tree's `_COMMIT_TRAILER` row, which I compared without printing it. Mine holds none.
- **Makers:** the rows match. "The round-8 report's account of the origin check … is the defect door 5074's round 7 refused" is true of my round-7 B1.
- Both READMEs: person-data `[]`.

## 3. The window (`fa332166…`) and the resolver (`84eeedcf…`), read whole

**The origin** (`:41`, `:95–101`).
- `ORIGIN_URL="$(git remote get-url origin)"`, then `grep -Eq "$GITHUB_ORIGIN"`.
- On a real run it is `REFUSE: origin is not the GitHub remote: <url>` unless it matches.
- Under `DRY_RUN=1` it prints `origin: <url> — a real run would PASS|REFUSE it (anchored: …); a dry run goes on`.
- **That is the hand's decision.**

**My round-7 origin table, re-measured against the window's `GITHUB_ORIGIN` on a real run:**

| URL | round 7 (as built) | now |
|---|---|---|
| `https://github.com/librationhq/platform.git` | admits | **PASS** |
| `https://github.com/librationhq/platform` | admits | **PASS** |
| the SSH form (user `git`, host `github.com`, path `librationhq/platform.git`) | admits | **PASS** |
| `https://mirror.example.org/github.com/librationhq/platform.git` | admits | **REFUSE** |
| `/tmp/stand/github.com/librationhq/platform.git` | admits | **REFUSE** |
| `https://github.com/librationhq/platform-fork.git` | refuses | **REFUSE** |
| `https://github.com/librationhq/platform.git/` (trailing slash) | — | REFUSE |
| a `https://` URL carrying a user before `github.com` | — | REFUSE |
| the `ssh://` scheme form of the GitHub URL | — | REFUSE |

The last three are legitimate GitHub spellings that the anchored form refuses. That fails in the safe direction: the landing clone must use one of the two accepted spellings.

**The resolver.**
- Hunk 4 now refuses unless the dropped text is exactly the three-line `self.assertEqual(` / `sum(len(re.findall(r"ENABLE\s+ALWAYS\s+TRIGGER", s, re.IGNORECASE))` / `for s in stripped), 107,` head (`:42–47`).
- It also refuses unless every kept line of ours above it is a comment (`:48–49`).
- Hunks 1–3 still keep both sides whole, so they cannot drop text.

**The anchor.** `ANCHOR` is gone. `:233` refuses unless the single assertion's literal equals the count measured with the tree's own `sqltext.strip_comments`, and `:226` still requires exactly one such assertion.

**The SAFE rule.**
- `BANNER_DOOR` and `DOOR_5074_R8` must end SAFE (`:59–63`).
- Each fixed record must carry its pinned last line (`:69–72`), so my round-7 `REFUSED` is carried as history and cannot be mistaken for a signature.
- `DOOR_5074_R8` cannot take a carried record's basename (`:67`).

**The carry.**
- 11 records (`:208`); the staged set equals 19 branch-side paths + 11 (`:209–211`).
- Every copied report is `cmp`-equal to the hand's file (`:185–186`).
- Every record is pii-checked net of the one trailer address (`:246–250`). Each door report's last line is printed (`:251–252`).

**The dry run.**
- The merge, the carry, the banner and the entry are written in the temporary `--shared` clone (`WORK`, `:148–150`, `:281`), read back there (`:285–290`) and hashed (`:292`).
- The clone is deleted by trap. Nothing is written in `<clone>`.

**Every refusal is reachable** under `set -euo pipefail`, in order. The unchanged ones are as I read them in round 7.

**The six controls are consistent with the code:**
- mirror URL, real run → `:100`, `REFUSE: origin is not the GitHub remote: https://mirror.example.org/…`;
- local path → `:100`;
- `insteadOf` → `:100`, printing the local path, because `get-url` expands `insteadOf`;
- wrong SHA → `:94`;
- `DOOR_5074_R8` set to my round-7 refusal → `:62`;
- an extra assertion beside main's anchor → the resolver's `:46` refusal, printing the three head lines plus `self.assertTrue(True, …)`.

**The two runs.**
- **Dry run (a)** prints the origin line, then `:119`'s rule-36 refusal.
- **Dry run (b)** prints:
  - `rule 36: 17 cited lines`;
  - the resolver's lines;
  - `register: … (246 lines, 58751 bytes)`;
  - `one ALWAYS assertion, stripped), 110, — the measured count over 130 migrations (0001–0130) is 110`;
  - 11 `carried:` lines, my r7 marked `ends REFUSED`;
  - `staged: 30 paths`;
  - the read-back `fix_plan: +65 -0   log: +6 -0`, `residue: 32 lines`, and the inserted-bytes line.
- **The inserted banner,** re-measured from its `-U0` diff in the output: 64 lines, longest 78, and no line opens with a number, a list marker, `#` or `>` after the `> ` prefix.

## BLOCKING

**None.**

## Advisory

- **A-r8-1. The anchored check reads the fetch URL, and the gate pushes with the push URL.**
  - The window checks `git remote get-url origin`. `scripts/land.sh` (at `659efeedd`, `:580`) pushes with `git push -q -u origin "$BRANCH"`.
  - Measured in a scratch repository, with the fetch URL set to GitHub's:
    - `remote.origin.pushurl` set to a mirror leaves `get-url` at GitHub, while `get-url --push` prints the mirror;
    - a `url.<mirror>.pushInsteadOf "https://github.com/"` rule does the same through rewriting.
  - Either one passes the window and sends the landing's push to the other host. `gh pr create` would then fail, and nothing would reach main, but the commit and its carried records would sit on that host.
  - A fresh clone carries neither by itself; a global `pushInsteadOf` could.
  - **Cure:** also require every `git remote get-url --push --all origin` line to match `GITHUB_ORIGIN` on a real run.
- **Carried, unchanged:**
  - A-r6-2: the migration number in `send.py`'s ERROR string;
  - A-r5-1: a `refused_other` row never closes (P2);
  - round-2 A5: PS-104 against PS-9, the founder's.

## Could not verify

- **The real run against GitHub,** `gh pr list` and the push. No network and no `gh`. The maker's stand-ins are local, and their branch refs were moved with `update-ref`, as its report discloses.
- **The hand's docketing of `FLOOR-ENUMERATIONS.md`** for the founder's next batch. That is stated in the register line, but it is not on the branch.
- **The landing's oracle.** No module ran: the delta is two register lines.
- **The banner door's report,** an input at run time.
- **The inserted-bytes hashes** (`cb661eb646b214c5`, `e3f516ee64572181`). They are the dry run's, under stand-in fills, and I did not reproduce them byte for byte.

SAFE
