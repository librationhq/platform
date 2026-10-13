*Saved verbatim by the orchestrating hand from door 5106's SubagentHandback message (DOOR-R2-records-327: the §4.7 records door over pull request #327, HARDENER-1's landing commit `630024078`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:39 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5106: records door (§4.7) over PR #327, HARDENER-1's landing

I made none of what I judge. I did not build the unit, the package, the banner or the message, and I did not run the gate. I spawned no agent. I wrote nothing in H. I committed, pushed and fetched nothing in H, and used `gh` for reads only.

## Opening (measured)
- **Clock (`date`, IST):** start `07:22:15`, close `07:36:14` on 2026-10-13.
- **What I wrote:** only in `<S>/5106/`, where `<S>` is the session scratchpad. That covers my own fresh clone of `https://github.com/librationhq/platform.git` (one network read), the fetch of the PR branch into it, captures, and one scan script. I checked out `630024078` detached in my own clone only.
- **Docker:** containers named 5106 at close: `0`. I started none.
- **H at close:** HEAD `ee828ab2a`, which is the hand's own local commits since `79c56758b`. Its porcelain shows only the hand's entries. None are mine.
- **The PR:**
  - `gh pr view 327`: `OPEN`. One commit, `630024078befe7f07ac17fb3fe69986203a3369d`, on `land-the-ri-hardener-names-its-catalogs-and-pins-its-search`. Base `main` at `e397136c595aa51ca14dbf7da33827b55ab3850f`. Created `2026-10-13T01:46:00Z` (07:16 IST).
  - My clone's `origin/main` is `e397136c5` and `630024078^` is `e397136c5`.

## 1. The commit equals the package: HOLDS
- **Paths:** `git diff --stat --no-renames e397136c5..630024078` shows the twelve paths and nothing else: `12 files changed, 975 insertions(+), 3 deletions(-)`.
- **sha256/16 of `git show 630024078:<path>`:** every one equals maker 5092's round-2 table and the window's SUMS:
  - `ARCHITECTURE_MAP.md` `1918f4060a20e41e`
  - `0129…sql` `919e8642d1ff0b49`
  - `test_hardener_names_its_catalogs.py` `b7fc1553312c2668`
  - `test_migrations.py` `6979531830c0b285`
  - `exchange/CHECKER_CHANGES.md` `28d5bdc4e940cc83`
  - `INV-HARDENER-1-5076.md` `833afe67645c4574`
  - `M-HARDENER-1-5081-report.md` `0667ad764c9e4386`
  - makers `README.md` `6fb88e4d7428d28d`
  - `DOOR-HARDENER-1-a-5085.md` `0c71ea324521d2b2`
  - `DOOR-HARDENER-1-b-5086.md` `802f29d7c83cdd7e`
  - doors `README.md` `d1cd2a83e8030d73`
  - `fix_plan.md` (12th path) `bf53143391137d81`: see item 5.
- **The four code files are the doored bytes:** their git blob ids at `630024078` equal those at `0a8bbce92` (`origin/claude/hardener1-5081` = `0a8bbce92105ce536fa55d992aeefb5c50e8eede`): `eb3f75e5…`, `c0d39dc0…`, `f86ecc5a…`, `bde4e35b…`.
- **The message:**
  - The commit object's raw message is `cmp`-equal to `<S>/hardener1-land/land-msg-hardener1.txt` (exit 0, 5987 bytes; the file's sha256/16 is `789d66cb552ea0cc`).
  - `git log -1 --format=%B` prints 5988 bytes, because `git log` adds one newline. That byte is the formatter's, not the commit's.
- **Trailers:** `git interpret-trailers --parse` gives exactly `Landing-Basis:`, `Claude-Session:` and `Co-Authored-By:`, in the last paragraph with no blank line between them.
- **The checker:** `PYTHONDONTWRITEBYTECODE=1 python3 -P evals/check_landing.py --base e397136c5… --head 630024078…` exits 0 and prints `check_landing: ✓ all five checks clean`:
  - sealed set: none of the 12 sealed paths touched, no never-open lane touched;
  - append-only: `fix_plan.md +47 -0`;
  - trailers: parsed;
  - digests: 0 claims;
  - person-data: clean over 975 added lines in 12 files.
- **Commit = PR:** the PR title equals the subject, and the PR body equals the message minus its subject, trailers included (byte-equal after stripping the edge newlines).

## 2. The basis: TRUE of the bytes
- **The citation:** `exchange/STANDING_AUTHORITY.md:53-55` at `630024078` is ruling 19's three lines ("The hand lands without asking when all three hold: the oracle is green, a checker that did not build it signed, and the landing declares its basis.").
- **(i) The oracle's verdict in the gate's capture.** `land-capture-hardener1.txt` holds one complete run:
  - `-- 3 · before verification · BINDING HOLDS` and `-- 4b · after verification · BINDING HOLDS`;
  - `-- 4 · verifying · index tree 33c09a48a519afea5caca8feb509f30d9bbeb450`, which is the `tree` line of `git cat-file commit 630024078`;
  - every oracle gate `✓ pass`, then `== RESULT: GREEN ✅ ==`;
  - the commit `630024078` and `pr https://github.com/librationhq/platform/pull/327`.
- **The first run's RED capture** shows the same index tree, `spine-statespec … ✗ TIMEOUT`, `== RESULT: RED ❌ ==` and "land: ✗ RED — the oracle failed. Nothing committed."
- **(ii) Two checkers that built none of it signed.**
  - Door 5085 (ordinary): `## BLOCKING` / `**None.**` / last line `SAFE`.
  - Door 5086 (64(b)): "I made none of what I judge." / "**The bypass question: NO.** …" / `**None.**` / `SAFE`.
  - Both judged `0a8bbce92`, whose four code blobs are the commit's.
  - Message line 13 discloses what no door read: the 19 register lines and the two READMEs.
- **(iii) Declared:** parsed, as in item 1.
- **No sealed path moved**, so `unattended` is lawful (§4.7 fact 8).

## 3. The checks as they stand (read by raw API; times IST)
- **The failed door run.**
  - The door's first run, attempt 1 of run `38333692782`, completed with `failure` at 07:16:40 (`01:46:40Z`).
  - Its review `5497885186`, `COMMENTED`, at 07:16:36 reads verbatim: "THE DOOR COULD NOT JUDGE … exit 2 … **Reason:** the harness exited 1: [claude-code:unrecognized_model] {"model":"claude-opus-5-5","query_source":"sdk"}".
  - The job log shows `HARNESS_VERSION: 2.1.263`, `2.1.263 (Claude Code)` and `DOOR_MODEL: claude-opus-5-5`.
- **The variables** (`gh variable list`):
  - `DOOR_MODEL=claude-opus-5-5` (updated `2026-10-12T21:14:48Z` = 02:44:48 IST);
  - `DOOR_EFFORT=xhigh`;
  - `DOOR_HARD_TIMEOUT=2800`;
  - `DOOR_HARNESS_VERSION=2.1.296` (updated `01:53:09Z` = 07:23:09 IST).
- **The re-run.** Attempt 2 started at 07:24:23. Its log shows `HARNESS_VERSION: 2.1.296`, `install.sh: OK`, `2.1.296 (Claude Code)`, `DOOR_MODEL: claude-opus-5-5`, `DOOR_EFFORT: xhigh` and `RECORDS SAFE`. The check run completed with `success` at 07:33:28.
- **The new review.** Review `5497972299`, `APPROVED`, at 07:33:24. Its meta line: `harness: claude; model served: claude-opus-5-5; effort requested: xhigh`. Both reviews on the PR are by `libration-door[bot]`.
- **§4.7 fact 7:**
  - The served model is the one `DOOR_MODEL` names (re-pointed by the hand under class 8 with its reason in the state notes, 02:44).
  - Whether it is the most capable model the harness could reach that day is **not established** by these artifacts.
- **Check runs at 07:36:14:** 11 in all. Ten are `completed success`: console witnesses, the deterministic checker, the door, shards 1–6, and `success-condition (the oracle)` at 07:36:07. `AI code review (advisory)` is `in_progress`. `mergeStateStatus` was `BLOCKED` at 07:33.
- §4.6 is the hand's to re-read at merge time.

## 4. The trailer's session id: a true name of this session, not a false statement
- **The transcript** (`~/.claude/projects/…784211/aa26989d-8186-45a9-ad0a-25bf7602d819.jsonl`). I read only counts, timestamps and model fields; no content was printed.
  - Both `session_0156dvruAeechNVNWiviCYqm` and `session_01Chhd87BjKWtsAk8BrQpneN` occur only under transcript sessionId `aa26989d-…`.
  - The harness's attribution reminder carried the old id from `2026-10-11T13:16Z` to `2026-10-12T06:36Z`, and the new id from `2026-10-12T20:14Z` (01:44 IST, 2026-10-13).
- **When the line was written:** maker 5092 wrote the trailer into the skeleton in round 1, about 06:5x IST on 2026-10-12, while the old id was current. Nothing later changed it.
- **Co-Authored-By is true:** every main-thread assistant turn in that transcript is `claude-fable-5-1` (4101 turns; 85 since `2026-10-13T01:00Z`).
- **Verdict:** the trailer truly names the session that wrote the texts. It is stale relative to the harness's id at commit time (07:15:54 IST). See A1.

## 5. The banner in `fix_plan.md`: HOLDS
- **Additions only:** the landed file equals `main[:i] + textwrap.fill(banner) + "\n\n" + main[i:]`. Here `i` is just past `## Now (top unchecked item = next pass's work)\n\n` (the anchor at line 17, once). The banner file is `b50aa5bcafab0140`, wrapped at 78 with `> `. The result is `True`.
- **Shape:** difflib shows one `insert` opcode and no deletions. The insertion is 46 blockquote lines plus 1 blank at line 19, widest 78, directly above #326's `⟢ 2026-10-11 · THE BUILD SESSION'S RESTORE POINT …` banner.
- **The collision sentence, re-read against H's refs** (nothing fetched from H):
  - `claude/ac10-crash-5021` = `b999170f4` carries `0129_an_ambiguous_send_reconciles_or_resends.sql`.
  - `b394962ed` carries `0129_a_staged_event_is_kept.sql`. H's `claude/staging1-5100` has since moved to `863156d65`, a descendant that carries the same file.
  - `main`'s latest is `0128_the_reporter_is_asked.sql`.
  - "other unlanded units, among them AC-10 and STAGING-1, also claim 0129; each later lander re-keys to the next free number and re-counts its anchor" is true in any landing order.
- **Other facts spot-checked:**
  - the three quotations in the message are verbatim in INV/5081/5086;
  - 5085's A1 apply-repairs-`O,O`→`A,A`;
  - 5086's "the pin is the operators' only defence, as disclosed";
  - 5085's A3 "by reading";
  - `graph_ri_stays_always` in 0035;
  - "99 lines" and "130 lines".
- **The banner door:** 5095 r5 signed these exact texts SAFE, with no advisory.

## 6. Rule 38 and the evidence: HOLDS
- **`cmp` with H's saved copies:** all four carried records exit 0.
- **The dangling citation:** the session path `exchange/session-2026-10-11-claude/INV-HARDENER-1-5076.md` is absent at `630024078`. That directory holds only #326's four files. It is cited at `0129…sql:24`, `test_hardener_names_its_catalogs.py:4` and `test_migrations.py:1318`.
- **The report is retrievable at the commit** under `evidence/makers/hardener-1-2026-10-12/`. The mapping is stated at `CHECKER_CHANGES.md:750` and in both READMEs.
- **The READMEs** say what the files are, who wrote them, that a maker's report is a claim and a door's report a check, and what a reader may and may not conclude. Their checkable claims hold:
  - the `packed-refs` birth is `2026-10-12 06:38:57 IST` by `stat`;
  - 5086's "I did not observe it" is quoted correctly.

## 7. The register: HOLDS
- **Size:** `+35 −0`, 760 lines.
- **Append-only:** `head -n 725` is `cmp`-equal to `main`'s file, and `head -n 741` to `0a8bbce92`'s. Entry 32 carries the 19 integration lines.
- **Entry number:** `main`'s last numbered entry is `## 31`.
- **The migration and the anchor:** at `630024078` there are 129 migrations, 0129 is the only new one, and `a2eed0dfb..e397136c5` touched nothing under `db/`, `packages/`, `tools/` or `evals/`.
  - `test_migrations` run in my clone at `630024078` exits 0: `Ran 10 tests in 0.441s` / `OK`.
  - The diff's only code changes are the `"0129": ["CREATE OR REPLACE FUNCTION"]` key and `106` → `107`.

## 8. The person-data guard: CLEAN
I applied `pii.non_fictional_pii` per path to the `+` lines of `git diff --no-renames --text -U0 e397136c5 630024078 -- <path>`.
- **Totals:** 12 paths, 975 added lines, 1 raw hit line, 0 after check 5's `_COMMIT_TRAILER` row.
- **The one raw hit** is the attribution address in `evidence/makers/…/M-HARDENER-1-5081-report.md`, which the row admits under `evidence/`.
- **The message:** one hit, line 21, and it is only the attribution address.
- **No founder marks or walls:** no removed line carries ⌁ or ⚑. No path is under `sheets/`, `exchange/founder-lane/` or `exchange/sealed-lane/`, and none matches `DOSSIER`, `crucible/ANSWERS*` or `.env`.

## BLOCKING

**None.**

## Advisory

- **A1. The `Claude-Session:` trailer names the session's pre-re-key id.** It is true (item 4) but was stale at commit time.
  - The next records landing should say once, from the transcript evidence above, that both ids name one session.
  - Later landing texts should take the trailer from the attribution in force when the gate commits.
  - Whether the old claude.ai URL still resolves is not established.
- **A2. The doored code cites a session path that does not exist at the commit.** Rule 38 is satisfied, because the report is carried and the mapping is stated.
  - But `0129…sql:24` becomes immutable on landing and keeps pointing at nothing until a records landing tracks that file, if one ever does.
  - The same immutability makes 0129's header "THE NUMBER IS PROVISIONAL" (line 4) and entry 32's "(provisional)" heading permanent. Only the dated integration lines confirm 0129 and 32, as maker 5092 disclosed.
- **A3. The register line `CHECKER_CHANGES.md:756` carries door 5086's figures without the qualifier the message carries.** The line reads "it renumbers to 0130, adds key "0130" and moves the anchor to 108".
  - It is attributed ("Door 5086's A1:"), so it is not false.
  - It lacks the "as measured at AC-10's `0ab86deae`" qualifier that message line 13 has. The state note of 07:24 lists the claimants' anchor deltas as +1, +1, +2 and +3, so a reader of the register alone may take 108 as the expected value.
  - The later lander's entry is where it gets corrected.
  - Line 758's "carrying the five files above and the four records" also omits the two READMEs and `fix_plan.md`. That is incomplete, not false.
- **A4. `DOOR_HARNESS_VERSION` was re-pointed to `2.1.296` at 07:23:09 IST, which the hand reads as "class 8's means".** Class 8's words are "the hand may set the repository door's model … any other change pages him".
  - The harness version is a different variable, and that reading is not on the face of the ruling.
  - It should go into the daily batch as a reading for his word. It is not a defect in #327's records.
- **A5. Three places where the brief differs from the bytes.** None changes the verdict.
  - The door's reason is `{"model":"claude-opus-5-5","query_source":"sdk"}`, and it was posted as a `COMMENTED` review, not a comment.
  - Maker 5056 says its rounds 1–5 used `Claude-Session: libration-phase-1-784211`, not the old session id. The old-to-new split is door 5063's observation (appeals r5: the first eleven commits carry the old id, `39f4e7ac6` the new).
  - STAGING-1's tip in H is now `863156d65`.
  - Separately, door 5085's report has no first-person statement that it built nothing. That rests on the dispatch record (`STATE-2026-10-11.md:903`, "door 5085 (HARDENER-1 ordinary, fresh)") and on its worker id being different from 5076's and 5081's.

## Could not verify

- **The host loads** (4.6 at the GREEN run; 27–36 at the RED run). They are the hand's state-note figures and appear in neither capture.
- **What served the hand's dry call at 02:43**, and whether `claude-opus-5-5` at `xhigh` was the most capable model the door's harness could reach.
- **The final state at merge time:** `AI code review (advisory)` was still `in_progress` at 07:36:14. §4.6's count, `mergeStateStatus` and the reviews are the hand's to re-read at merge time.
- **I did not re-run the unit's DB-backed witnesses or the full oracle.** The gate's GREEN and CI's shards stand for them.
- **Slip, disclosed:** while extracting the raw message I printed the commit object's header, including the author and committer identity lines with a non-fictional account email, to my own console. It is not reproduced here. No walled path was opened.

SAFE
