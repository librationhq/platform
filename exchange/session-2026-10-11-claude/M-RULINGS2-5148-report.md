*Saved verbatim by the orchestrating hand from maker 5148's SubagentHandback message (RULINGS-2's landing package: the window, the five texts, SUMS, a dry run, eleven controls; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 18:07 IST, 2026-10-15. Disclosure: the text below is the agent's own; nothing added or removed. Not carried (RULINGS-2 carries its banner door's report and README only).*

MAKER 5148 — RULINGS-2 landing package (package only). Branch sha pushed: none. I made no branch, no commit and no push, and ran no fetch, no gh, no module and no container. Nothing was written in H or in any clone the hand owns.

## STATE
- **Clock (`date`, IST):** opened 17:44:23, closed 18:06:01.
- **H at open:** `4fa17511e`. **H at close:** `a84b381bf`. The hand committed `06f6717dd` and `a84b381bf` during my run. At close, `git status --porcelain` printed 0 lines.
- **The payload is unchanged.** `exchange/RULINGS_2026-10-14.md` was 51 lines with sha256/16 `15b93064f4453e35` at open and the same sha at close. No commit in `4fa17511e..HEAD` touched it.
- **Payload contents, measured:** 16 paragraphs open `**NNN — `, numbered 278 through 293 with none missing. It has no `@` and no account name. Main has no `DOOR-RULINGS2-*` file under `exchange/session-2026-10-11-claude/` in H yet.
- **Where I wrote:**
  - The package: `<S>/rulings2-land/`, six files.
  - Scratch: `<S>/5148/`. It holds two bare stand-ins (`stand.git` with main at `35ce008d8`, which is clone3's `origin/main`; `stand-old.git` with main at `659efeedd`), the clones `clone` and `ctl-dirty`, `ctl-pushio`, `ctl-sealed`, `ctl-old`, the stand-in checkouts `H-stand`, `H-byte`, `H-fixed`, `H-two` and `H-name`, the sabotaged copy `ctl8/`, the helpers, `dry-run.txt` and `ctl-out-*.txt`.
  - clone3 was only cloned from (`git clone --bare`). I then ran `update-ref` inside my own bare copies.
- **Load (1-minute) before each heavy step:**
  - 4.43 before the first dry run.
  - 2.98 and 3.63 before the two control runs.
  - 3.63 before the final dry run and controls (18:04).
  - **At 18:05 it read 8.88**, just before a re-run I meant to make after adding one comment line to the window. Under the load rule I ran nothing. Instead I removed that comment line, which restored the window to the bytes the 18:04 dry run and controls had run on (sha/16 `323e3254b351b8e7`, measured again afterwards).
  - Every result below is on the bytes listed in the next section.

## FILES (lines, sha256/16)
`<S>/rulings2-land/`:
- `free-tree-window-rulings2.sh`: 228 lines, `323e3254b351b8e7`
- `banner-rulings2.txt`: 1 line, `104551d6f44b2539` (the window's PIN_BANNER)
- `land-msg-rulings2.txt`: 33 lines, `ce64247bcb033aa3` (PIN_MSG; its placeholders are unfilled)
- `log-entry-landing-rulings2.txt`: 6 lines, `32670b8f5f8ac6b2` (PIN_LOGENTRY)
- `README-evidence-rulings2.md`: 21 lines, `e9930096659c6534` (PIN_README)
- `SUMS-rulings2.txt`: 9 lines, `69d8048f4e2ca156`. It lists the full sha256 of the payload and of the five package files, and they agree with the window's PIN_ lines.

`<S>/5148/`:
- `wrapcheck.py`: 9 lines, `1d828198809da367`
- `mkclone.sh`: 11 lines, `b52a70cffb0d30f4`
- `repin.sh`: 9 lines, `ebe771b303c36aa3`
- `controls.sh`: 19 lines, `228f9ae5db911c5b`
- `dry-run.txt`: 15 lines, `9d6d10ad0fc9c960`
- the stand-in report `H-stand/exchange/session-2026-10-11-claude/DOOR-RULINGS2-banner-5999.md`: 7 lines, `5c7eb8785f816949`. It is fictional, signs nothing and ends `SAFE`.
- `ctl8/banner-rulings2.txt`: `b63aea9662efc001`
- `ctl8/free-tree-window-rulings2.sh`: `5d2dc1491ee1a46f`. Its diff against the package window is the PIN_BANNER line only.

## THE WINDOW
**Inputs.**
- `EXPECT_BASE` (9 hex), `BANNER_DOOR` (a path in H), and the clone as `$1`.
- `STAND_IN_H` is accepted on a dry run only.
- H is `$HOME/Work/Libration AI Platform/.claude/worktrees/libration-phase-1-784211`. The package directory comes from `realpath`. No account name is typed anywhere.

**What a real run does.**
- Copies the payload from H and stages it.
- Copies the door's report byte for byte, and writes the README with its placeholders filled, both under `evidence/doors/rulings-2-2026-10-14/`, staged.
- Fills `__DATE__` with `TZ=Asia/Kolkata date +%Y-%m-%d`.
- Inserts the banner directly under the one `## Now` anchor, above whatever block is there. No predecessor's head is typed anywhere.
- Appends the entry to the log.
- Writes `land-msg-rulings2.filled.txt` beside the package, with `__BASE_SHA__` set to EXPECT_BASE and `__BANNER_DOOR__` set to the carried path. `python3 -P evals/check_landing.py --message` must exit 0 on it, and the declared basis must open `founder 2026-10-14 · his word in session`. This check runs before anything is written in the clone.

**What `DRY_RUN=1` does.** It runs every refusal except `gh pr list`, which it names as skipped. It makes the writes and their read-back in a temporary `--shared` clone under the package directory and deletes it. It writes nothing in `<clone>`.

**The refusal list.** 60 refusal sites: 34 bash `echo "REFUSE: …"` lines and 26 Python `refuse()` calls. A site is one line of code that emits a refusal string; `pin()` is one site used five times.
- **Inputs:**
  - usage
  - "EXPECT_BASE is not 9 hex (…)"
  - "BANNER_DOOR required…"
  - "a real run reads the hand's checkout; STAND_IN_H is for a dry run only"
  - "BANNER_DOOR is not a door report path under …"
  - "no such report in the hand's checkout: …"
  - "the report does not end SAFE: …"
- **Pins:** "{the banner | the message | the log entry | the README | exchange/RULINGS_2026-10-14.md in the hand's checkout} is not the pinned bytes"
- **Base:**
  - "not on main"
  - "HEAD x != y"
  - "the remote's main is not …"
  - "tree dirty"
  - "a merge is already in progress"
  - "a PR is open" (real runs only)
  - "… is already on main" (the payload)
  - "main already holds evidence/doors/rulings-2-2026-10-14"
- **Door:**
  - "… is a fixed row of this window…" (README.md or the payload's name)
  - "… is a fixed row, already carried on main at …; never this landing's signing door"
  - "BANNER_DOOR is not a RULINGS-2 banner-door report by name: …" (`^DOOR-RULINGS2-banner(-r[0-9]+)?-[0-9]{4}\.md$`)
  - "another RULINGS-2 door report is in the hand's checkout (…); the README says none exists: re-cut it"
- **Remote:**
  - "origin has no URL or more than one"
  - "origin is not the GitHub remote: …"
  - "git rewrites origin to … (a url.<base>.insteadOf), which is not the GitHub remote" (real runs only)
  - "a configured push URL of origin is not the GitHub remote: …"
  - "a pushInsteadOf rule would send the gate's push elsewhere"
  - "origin's push URL(s) … are not its fetch URL …"
- **Sealed (SEALED read by ast from HEAD's `tools/session.py`):**
  - "no SEALED list read…"
  - "a sealed path is staged or would be: …" (index plus planned set, before the clean-tree check)
  - "a sealed path is staged: …" (read-back)
- **Rule 36:**
  - "the texts cite […], which this window does not check on main (rule 36)"
  - "{f}:{n} does not open {want!r} on main at this base (rule 36)"
  - The table has four rows: RULINGS_2026-09-12.md:262 `## 13. `, RULINGS_2026-10-13.md:49 `**275 — `, STANDING_AUTHORITY.md:143 `**36 · ` and :158 `**38 · `.
- **Quotes:**
  - "a quoted span this window does not check: …"
  - "…:49 on main does not carry the quoted span verbatim"
- **Texts:**
  - "{ph} is not exactly once in {name}"
  - "a placeholder is left in {name}: …"
  - "banner head"
  - "the fill is already in the banner"
  - "an at-sign in the banner"
  - "banner lines that break the wrap rule: …" (78 columns; opener regex `> ([0-9]|[-*+] |#|>|")`)
  - "the entry is not six lines appending after a blank line"
  - "an at-sign in the log entry"
  - "… has no '# ' heading line…"
  - "…'s heading carries '|' or '__'…"
  - "check_landing.py --message exits …"
  - "the declared basis is not the founder's dated word: …"
- **Person-data (main's pii.py over the five files):**
  - "the person-data guard returns {kinds} for {name}"
  - "{name} carries the account name" (`id -un`, read at the run)
  - "{name} holds a line check_landing would read as a digest claim"
  - "the message carries the account name"
- **Write:**
  - "Now anchor"
  - "banner already present"
  - "insertion only"
  - "the log does not end in a newline"
  - "the entry is already in the log"
  - "append only"
- **Read-back:**
  - "a carried copy differs from its source"
  - "the staged payload is not the pinned bytes"
  - "the staged set is not exactly the three paths"
  - "a line was removed; discard the clone's edits"
  - "the residue is not the three staged paths and the two edits"

## DRY RUN (18:04 IST)
Inputs: stand-in `clone` (origin configured as `https://github.com/librationhq/platform.git`, rewritten by insteadOf to `stand.git`), `EXPECT_BASE=35ce008d8`, `STAND_IN_H=<S>/5148/H-stand`, `BANNER_DOOR=exchange/session-2026-10-11-claude/DOOR-RULINGS2-banner-5999.md`. Exit 0. Output, verbatim:
```
  H: a stand-in (dry run)
  origin: https://github.com/librationhq/platform.git, rewritten by url.insteadOf to a stand-in for this dry run's reads
  DRY RUN: the open-PR read (gh pr list) is not run; a real run refuses on any open pull request
  date 2026-10-15 (IST, from the clock); the fill evidence/doors/rulings-2-2026-10-14/DOOR-RULINGS2-banner-5999.md
  banner: 36 lines + 1 blank (+37 -0) at fix_plan.md line 19, directly under the Now anchor, above: > **⟢ 2026-10-14 · EVERY STAGED EVENT IS KEPT, BY THE SCHEMA
    first: > **⟢ 2026-10-15 · THE RULINGS OF 2026-10-14 JOIN MAIN (RULINGS-2).** WHAT IT
    last:  > sealed path and no activation.
    longest 78 chars; 2633 bytes inserted, sha256 8f89a7f995cc5391; no line opens with a digit, a list marker, a heading, a quote or a quotation mark
  entry: +6 -0 after the log's line 1639: ## 2026-10-15 — records landing: the rulings of 2026-10-14 join main (RULINGS-2; rule 36; rulings 13
  README filled: sha256 373d169275d541e2; the report: DOOR-RULINGS2-banner-5999.md, sha256 5c7eb8785f816949; its heading: DOOR 5999 (a stand-in): RULINGS-2's banner, message, entry, README and window, b
  message filled: sha256 22a71382786d4b09; rule 36: 4 cited lines, each one of the 4 that open as cited on main; quotes: 1 span, verbatim on main
  person-data: [] for the payload, the report (trailer address set aside), the README, the banner and the entry; no account name in them or the message
  basis (check_landing.py --message, exit 0): founder 2026-10-14 · his word in session from 11:33 IST through the ques…
  read-back: staged exactly evidence/doors/rulings-2-2026-10-14/DOOR-RULINGS2-banner-5999.md evidence/doors/rulings-2-2026-10-14/README.md exchange/RULINGS_2026-10-14.md (none sealed; copies cmp-equal; the payload's index blob at its pin); fix_plan.md +37 -0; session/HANDOFF_LOG.md +6 -0; residue = the three staged + the two edits
DRY RUN — every refusal passed; the writes and their read-back held in a temporary clone (deleted); <clone> was not written
```
Afterwards the stand-in clone's `git status --porcelain --untracked-files=all` printed 0 lines, and no `dry.*` directory remained in the package.

## CONTROLS (18:04 IST, on the bytes above; each exits 1)
```
1-payload-byte   exit 1 | REFUSE: exchange/RULINGS_2026-10-14.md in the hand's checkout is not the pinned bytes
2-wrong-base     exit 1 | REFUSE: HEAD 35ce008d8 != 659efeedd
3-dirty-tree     exit 1 | REFUSE: tree dirty
4-pushinsteadof  exit 1 | REFUSE: a pushInsteadOf rule would send the gate's push elsewhere
5-sealed-staged  exit 1 | REFUSE: a sealed path is staged or would be: AGENTS.md
6-stale-cite     exit 1 | REFUSE: exchange/RULINGS_2026-10-13.md:49 does not open '**275 — ' on main at this base (rule 36)
7-fixed-row      exit 1 | REFUSE: DOOR-RULINGS1-banner-r5-5115.md is a fixed row, already carried on main at evidence/doors/rulings-1-2026-10-13/DOOR-RULINGS1-banner-r5-5115.md; never this landing's signing door
8-digit-opens    exit 1 | REFUSE: banner lines that break the wrap rule: ["> 280; ruling 290 splits records landings to fit the CI door's size cap;", '> 36 (`exchange/STANDING_AUTHORITY.md:143`) a ruling is citable only from an']
9-standin-real   exit 1 | REFUSE: a real run reads the hand's checkout; STAND_IN_H is for a dry run only
10-second-door   exit 1 | REFUSE: another RULINGS-2 door report is in the hand's checkout (DOOR-RULINGS2-banner-5998.md ); the README says none exists: re-cut it
11-not-banner    exit 1 | REFUSE: BANNER_DOOR is not a RULINGS-2 banner-door report by name: DOOR-RULINGS2-records-5997.md
```
How each control was set up:
1. The payload with one byte changed (`cmp -l` counts 1).
2. The wrong base was named for the current clone.
3. An untracked file in a fresh clone.
4. `url.…pushInsteadOf` set in a fresh clone.
5. `git update-index --chmod=+x AGENTS.md` in a throwaway stand-in clone. This is a staged mode change; no byte of the sealed file was edited and nothing was committed.
6. The stale cite: the stand-in main is at `659efeedd`, so `RULINGS_2026-10-13.md` is not on main at that base.
7. RULINGS-1's signing report, already carried on main, was named as the door.
8. **Run on a sabotaged copy** (`<S>/5148/ctl8/`). Its banner has one clause re-worded and its window differs from the package only in PIN_BANNER. No door name that fits the pattern can make a digit open a line in the final banner (measured up to `-r1000000`), so the guard can only be shown biting on a sabotaged text.
9. A real run naming a stand-in H. It refuses before H is read and never reaches gh.
10. A second RULINGS-2 report in the stand-in H. This is the guard for the README's "no other" claim.
11. A name that is not a banner name.

## QUOTES CHECK
- The four texts carry exactly one quoted span, in the message (straight or curly double quotes; counted by script): "A small records landing carrying exchange/RULINGS_2026-10-13.md alone, its basis your dated word given now plus ruling 13 (on main), read by a records door under ruling 241."
- It is found verbatim at `exchange/RULINGS_2026-10-13.md` line 49, and only there, on the stand-in main `35ce008d8`. The window re-checks it at the real base.
- Banner, entry and README: 0 quoted spans.
- Cites in the texts are only the four rows of the window's table.
- `@` appears only in the message's trailer address.
- The account name appears 0 times in all five package files and in every output file.

## WRAP FIGURES (`wrapcheck.py`; the window's own wrap; the date is a fixed width)
| door name (fill) | lines | longest | bytes inserted | lines breaking the rule |
|---|---|---|---|---|
| DOOR-RULINGS2-banner-5999.md | 36 + 1 blank | 78 | 2633 | none |
| -r2- | 36 + 1 blank | 78 | 2636 | none |
| -r10- | 36 + 1 blank | 78 | 2637 | none |
| -r100- | 36 + 1 blank | 78 | 2638 | none |
| -r1000000- | 36 + 1 blank | 78 | 2642 | none |
| -r10000000- | 36 + 1 blank | **79** | 2643 | the fill line; the window refuses |

The inserted bytes' sha256 changes with the date; on 2026-10-15 with the 5999 fill it is `8f89a7f995cc5391`.

## WHAT THE BRIEF ASKED THAT I DID DIFFERENTLY OR DID NOT DO
- **A third README placeholder.** I added `__BANNER_HEADING__`: the window fills it with the report's first `# ` line, so the row says what the door read in its own heading words. It refuses if that line holds `|` or `__`.
- **Extra inputs.** The window also takes the clone as `$1`, and `STAND_IN_H` on a dry run only. It writes the filled message itself rather than taking one as input.
- **Base-shape rows from the investigator's catalogue (INV-LANDING-ENGINE-5141).** C7–C13, the branch-tip rows, do not apply because there is no branch. C14 is covered by C4: the clean-tree check runs before anything is written, and a comment in the window says so.
- **Not exercised by me.** These branches run only on a real run: `gh pr list`, the real-run insteadOf refusal, writing `land-msg-rulings2.filled.txt` in the package, and the READY line. The write path and its read-back did run, in the dry run's temporary clone.
- **One ceiling left unmarked.** The account-name match is a plain substring test, so a very short account name would refuse ordinary words. I removed the `ponytail:` comment for it to keep the window at the measured bytes when the load read 8.88. This report is its record.
- **Slips:**
  - One `cd … &&` chain, in my scratch only, to run `wrapcheck.py`.
  - I once ran main's `check_landing.py --message` (a reader) with the working directory at H. It wrote nothing.
  - I deleted my own stale scratch file `msg-filled-test.txt`, an earlier fill of the message.

## WHAT IS FOR THE HAND
1. **Dispatch the banner door** on the five package files and SUMS. The window then requires its report, saved in H, to:
   - be named `DOOR-RULINGS2-banner(-rN)?-NNNN.md` and end `SAFE`;
   - have a first `# ` line with no `|` and no `__`;
   - carry no account name. The window carries the report byte for byte and refuses the name; it does not redact.
   - carry no person-data beyond `noreply@anthropic.com`.
2. **Any second RULINGS-2 door report in H blocks the window.** That includes a refused banner round or a records door's report saved after a closed pull request (control 10). The README says no other exists, so it must be re-cut, with any refused report's heading pasted verbatim and nothing beside it, as your brief anticipates.
3. **Real run.** Use a fresh clone of the GitHub remote on main:
   `EXPECT_BASE=<9-hex main> BANNER_DOOR=exchange/session-2026-10-11-claude/<report> bash <S>/rulings2-land/free-tree-window-rulings2.sh <clone>`
   On READY it prints the gate command: `scripts/land.sh <S>/rulings2-land/land-msg-rulings2.filled.txt` from the clone.
4. **Revert of the landing,** as the message states: `git revert <landing commit>`. Revert any later landing that cites these rulings first.
5. **Revert of my work:** delete the six package files in `<S>/rulings2-land/` (not `BRIEF-5148.md`) and `<S>/5148/`. No repository holds anything of mine.
6. **`<S>/rulings2-land/BRIEF-5148.md` holds the account name** inside the `<S>` path. It is your file, not mine. Keep it out of anything that gets carried.
