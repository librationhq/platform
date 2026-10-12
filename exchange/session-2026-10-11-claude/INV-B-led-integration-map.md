# INV-B — the LED integration map under Q93 (worker 4838)

*Disclosure by the hand: the investigator returned this report as its hand-back text and wrote no file, saying its harness forbids report files. Extracted by script from the agent's own transcript and saved verbatim by the accountable hand on 2026-10-11, unedited below the rule. Harness figures for the run: 257,123 tokens, 71 tool uses, 725 s.*

---

# INV-B: LED integration map (Q93, first option)

**Status: finished, with one exception: I did not save the file.** The harness tells sub-agents not to write report files, and I have no Write tool. Writing it through Bash would be going around that rule, so I did not try. This message is the whole report. It still needs saving verbatim at `/Users/deepankerseth/Work/Libration AI Platform/.claude/worktrees/libration-phase-1-784211/exchange/session-2026-10-11-claude/INV-B-led-integration-map.md`.

**Method.** Everything was read-only: git show, ls-tree, diff, merge-base and for-each-ref, plus wc, shasum and the version flags. I ran no test, container, docker daemon command, fetch or write. Clock (`date -u`): Sat Oct 10 20:11:43 UTC 2026.

**Disclosures.**
1. To check the register literals I hashed five of the nine "later contract bodies" on main: journey_1, living_loop, third_party_verifier, `tools/stranger.py` and `verifier/verify_libration_export.py`. All five match. None of them is walled for me. But the Q93 packet treats them as bodies admitted only for the positive check_source purpose (Q93 json:1296), and R124 keeps "the held verifier" hold (RULINGS_2026-09-30.md:22). You decide whether that was a slip. I hashed none of the other four.
2. One command chain started with a needless `cd /`, which repeats ledger row E-3. It was read-only and changed nothing.
3. The Q93 packet itself lists walled paths by name (`sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`) as gate inputs (json:999–1258). I saw only those names and opened none of the files.

Location shorthand: T = ed40 worktree (HEAD 820f50b8). C = the continuation worktree. DataW = the led1-operational-data worktree. "…/" = `exchange/session-prepared-2026-09-25/`.

---

## A. The LED package: 25 paths

The packet says 25 paths (Q93 json:54, list at 55–513). That is 21 runtime differences plus 4 binding/provenance postimages (json:908; independent door :314).

- I hashed every postimage. All 25 match the packet's bytes and sha256.
- Source for 23 of them: `git show ab26a7e1:<path>` in DataW.
- Source for the last 2: uncommitted files in the DataW working tree. `git -C DataW status` shows exactly ` M exchange/CHECKER_CHANGES.md` and ` M tools/stranger_sources.json`.
- Each file's destination on main is the same path.

| # | path | st | bytes | sha256/16 | source |
|---|---|---|---|---|---|
|1|exchange/CAPABILITY_LEDGER.md|M|166807|9d3ae04b592f5dcf|ab26|
|2|exchange/CAPABILITY_LEDGER_IDS.txt|M|4117|2e2e13b38f359632|ab26|
|3|exchange/LEDGER_OBLIGATION_BASELINE_2026-10-01.json|A|1552676|caaff3c116bd2cc6|ab26|
|4|exchange/LEDGER_SOURCE_MAP_2026-10-01.json|A|1552680|d4ca3fdaca145f6f|ab26|
|5|exchange/LEDGER_SOURCE_MAP_2026-10-01.md|A|10408392|154662e63e58c88a|ab26|
|6|exchange/SETTLE-4836-DISPOSITION-2026-10-01.md|A|12958|65fc468aeb5341ac|ab26|
|7|exchange/SETTLEMENT-2026-10-01-DECISIONS-DRAFT.md|A|30206|2278dd10018e6691|ab26|
|8|…/briefs/CODEX-LED1-NEW-CONTRACT-CURE-2026-10-05.md|A|5951|5e24e3367e854405|ab26|
|9|…/doors/CODEX-LED1-ERRATUM-INDEPENDENT-RECHECK-2026-10-02.md|A|15576|ed49901d39fd43da|ab26|
|10|…/investigations/CODEX-LED1-NEW-CONTRACT-CURE-2026-10-05.md|A|34765|b0fe0b7695129c57|ab26|
|11|…/investigations/CODEX-LED1-PLAN-2026-10-01.md|A|63265|1efd5f146e474c0e|ab26|
|12|…/investigations/roadmap-after-cut-c-INV-4681/PROGRAM-PHASE-1.md|A|63765|5c6cc99843030ff5|ab26|
|13|…/investigations/settle-2026-10-01/SETTLE-4834-ledger-and-activation.md|A|74342|d3e3b1ed34b8baef|ab26|
|14|…/source/led1-normal-integration-stage-2026-10-05/snapshots/CHECKER.py|A|70890|ae3e9fed63a07074|ab26|
|15|…/snapshots/ERRATUM-DERIVED.md (same directory as row 14)|A|58386|7c04984733871772|ab26|
|16|…/snapshots/IDS.txt|A|2112|0fa18bf4680dd1e5|ab26|
|17|…/snapshots/LEDGER.md|A|125260|e8deb960ce026f76|ab26|
|18|…/snapshots/OLD_BRIEF-DERIVED.md|A|4035|564c6a7a81dfab5f|ab26|
|19|…/source/led1-operational-data-2026-10-05/Q61-OPERATIVE-SOURCE.md|A|27089|016be7dcde4a061d|ab26|
|20|**packages/spine/tests/test_capability_ledger.py** (checker)|M|71911|dc209f8b0c63df29|ab26|
|21|**tools/ledger_disposition.py** (API)|A|53455|3e62511b7debecd3|ab26|
|22|…/doors/CODEX-LED1-ROOT-INPUT-PR312-APPROVAL-2026-10-06.json|A|5961|583782f3944495eb|ab26|
|23|…/source/led1-normal-data-binding-2026-10-06/APPROVED-INPUTS-PR312.json|A|7086|f49bc8929e0a3627|ab26|
|24|**tools/stranger_sources.json** (register)|M|2603|288e00212f35ca26|DataW working tree, uncommitted|
|25|**exchange/CHECKER_CHANGES.md** (completion record)|M|192237|fcb39049a5e60c44|DataW working tree, uncommitted|

**What main holds now.** Measured with `git show a2eed0dfb:<path> | wc -c` and `shasum`:
- Checker: 70890 / ae3e9fed63a07074, the old checker. It is identical to row 14.
- Register: 2603 / 5ad0f49208a54015.
- CHECKER_CHANGES.md: 188774 / c955c03e1b4e63e9. The first 188774 bytes of the DataW file hash to the same value, so row 25 is main's file plus one appended 3463-byte entry (R7 disposition:74).
- The old blob ids for rows 1, 2, 20, 24 and 25 match main.

**What the checker change is.** `diff` of the two versions shows two edits:
- IDS_PINNED goes from 212 to 320 (line 260).
- The truth method gains the guard `tools.ledger_disposition` (lines 1264–1283).

**Tests.** The only test module in the package is the checker (row 20). The independent witness suite is *not* selected. It lives at `…/source/led1-witness-2026-10-05/test_led1_disposition.py` and `run_w4.py`, both under `exchange/` in DataW. Statespec only discovers `packages/spine/tests/test*.py` (CLAUDE.md gate chain), so the witness suite will not run in the gate.

**What "register installation" means.** It is neither a database migration nor an append. It is a one-value substitution inside the source-contract register `tools/stranger_sources.json`. The `test_capability_ledger.py` digest changes from ae3e9fed… to dc209f8b… (T REGISTER.forward.r1.diff:7–8; readiness:7). The inverse is REGISTER.inverse.r1.diff, 1061 bytes / 8faf69c55a0df64c.

The append-only register in the R64 sense is `exchange/CHECKER_CHANGES.md` (RULINGS_2026-09-24.md:107–109; RULINGS_2026-09-30.md:26). I found no code on main that enforces append-only on that file: `git grep CHECKER_CHANGES a2eed0dfb -- evals tools scripts packages .github` printed nothing.

A third byte-identical copy of the register postimage sits in T: REGISTER-POSTIMAGE.r1.json, 2603 / 288e00212f35ca26, tracked.

**Ancestry.** DataW is main plus 8 linear commits: merge-base = a2eed0dfb, `rev-list` counts 8/0. `git diff --name-only a2eed..ab26` shows 119 paths: 117 under `exchange/` plus the checker and the API. 23 of the selected paths are in that diff and 96 are not (computed with `comm`).

---

## B. The composition rule (clause 1)

Clause 1 text: Q93 json:1301. The changed-path set is exactly the 25 above (json:54–513). Further constraints:
- Every other path keeps main's exact path, mode and blob. Do not merge DataW or continuation ancestry. Do not export the coordinate-bearing MANIFEST (json:909).
- Later records may be appended **only in the existing `exchange/CHECKER_CHANGES.md`**, each with its own reviewed source, postimage and inverse. No new record series or silent extra path (json:911).
- Inverse: restore main's old blob for each modified path, remove the added files, and use the reciprocal diff for the register (json:912).
- Before execution, root must freeze the actual combined commit and tree (json:910, 1538). The packet records `combined_commit` as null (json:39–40).

---

## C. The positive check_source contract (clauses 2–3)

**The 14-file contract.** Q93 json:916–992:
- whole_file_count 14 (json:917);
- six required test IDs (json:918–925);
- the register's 14 path-to-hash entries (json:974–989);
- reviewed_base ac26388c (json:926).

**The nine new reads** (json:927–973; readiness table :71–81):
- test_journey_1 through test_journey_5;
- test_living_loop.py;
- test_third_party_verifier.py;
- tools/stranger.py;
- verifier/verify_libration_export.py.

On main I hashed five of the nine (journey_1, living_loop, third_party_verifier, stranger, verifier). All five equal their register literals; see disclosure 1. The capture supplier `stranger_capture.py` (28317 / d1fc9c4d31d0e7c4) also matches.

**The "reviewed success caller."** It has to be newly qualified. The packet asks for "One separately source/command-qualified success caller; do not reuse the old negative wrapper that raises on unexpected success" (json:991). The reason is readiness:56: the old wrapper turns an unexpected success into a RuntimeError. **No such caller exists on disk yet.** I found none named in the records.

**The accepted refusal (run 9a2627).** The unchanged `check_source` ran once against the register as it stood before rebinding. It raised the real `packages.spine.tests.stranger_capture.Refused` with the message "source differs from reviewed contract: packages/spine/tests/test_capability_ledger.py", at tools/stranger.py check_source line 149. That is the fifth file in hash order, after four matching files (INVOCATION door:61–67, 207–211; R7 disposition:54, 58).

It was an honest refusal because:
- the installed checker (dc209f8b) differed from the digest the register bound (ae3e9fed);
- the exact source, exception class and meaning were checked, not just the exit code (door:211);
- it was neither a harness refusal nor an import failure.

After that, the register was rebound and installed (R7 disposition:72), the CHECKER_CHANGES entry was appended (:74), and both were independently accepted (door:263–269, 281–285).

**R7 disposition file.** It is modified in T's working tree: 16904 bytes / edcc9e6cd986376d, against 9216 / 52b24474 at HEAD, 35 lines added (`git diff --stat`). The packet's pinned prefix, 12927 bytes → 58d4651923decea9, still holds.

---

## D. The gate programme (clause 3)

The packet's commands, in order (json:1309; readiness:142):
- **"Complete local deterministic landing reader"** means `evals/check_landing.py`, not land.sh. Readiness:142 says: "Existing separate deterministic check_landing plus four direct gate commands supply the qualified local programme without firing land.sh's mutation path." The R250 precedent ran it as `python3 -S -B evals/check_landing.py --base origin/main --head HEAD` (C …/makers/CODEX-DL1-R250-ACTUAL-INVOCATION-QUALIFICATION-2026-10-04.md:79).
- `npm --prefix web ci`
- `npm --prefix web test`
- `npm --prefix web run build`
- `python3 evals/run_evals.py`

Each command runs only after the previous one's actual outcome is accepted. There is no automatic chain.

**Checked against main.**
- `scripts/land.sh:532–537` runs exactly those four commands in that order, inside the non-LAND_VERIFY branch.
- Before that, land.sh fetches and checks the remote: `git fetch -q origin`, `ls-remote` branch collision and the currency check (:479–503). Its §0a calls `check_landing.py --message` and writes `.git/land-0a-stderr.txt` (:302–306).
- After the gate it commits, pushes and opens a PR (:569, 580, 585).

**What the oracle runs** (`run_evals.py`):
- the drift guard and the Card (:308);
- canon-pins (:46), spine-statespec (:65), db-apply (:71);
- four wired checks: notice-invariants :124, action-plane-typed :129, policy-floors :140, pii-lint :145;
- two printed waivers: judgment-invariants :125 and exit-drill :146, with the waiver texts at :153–176 ("FOUR WIRED AND TWO WAIVED" :116);
- a per-command timeout of 1800 s (:267).

All four gate sources are identical on main and ab26 and match the packet (json:1540–1569):

| file | bytes | sha256/16 |
|---|---|---|
| run_evals.py | 19408 | adb83571c3c7697d |
| statespec_shards.py | 29014 | 581bd90c2f292250 |
| land.sh | 32928 | eac44f3f0ffe0a59 |
| ai-code-gates.yml | 8848 | 694d3454a53a1b88 |

**CI on main** (ai-code-gates.yml): six shard jobs (:41) on Python 3.12 (:53) and Node 22 (:69), with SPINE_SHARDS 6 (:88, 106). Each runs `run_evals` (:108). Then come the vitest job (:121–134) and the success-condition job (:146–152).

**Gap:** `.github/workflows/door.yml` (20226 / 0e35a585f0d40a70) runs `check_landing` on every pull_request (:128–130, 172) and posts a review publicly. The packet's gate_source_identities do not list it.

---

## E. Suppliers (clause 4)

**The R250 tables** are in C …/makers/CODEX-DL1-R250-ACTUAL-INVOCATION-QUALIFICATION-2026-10-04.md (25088 / d6ba7293dad6495d, matches the packet's json:1484–1487):
- executables :57–60;
- npm 11.12.1 :71;
- 165-artifact cache :150;
- pgvector image :161–164;
- environment :96–104.

The operator brief is C …/briefs/CODEX-DL1-R250-FULL-GATE-OPERATOR-2026-10-04.md (6979 / 0e286516bbe7612f). The packet's copy of these identities is at json:1373–1380.

**Current machine (metadata, and I hashed the resolved executables):**
- `which python3` → /opt/homebrew/bin/python3, which links to Cellar python@3.14/**3.14.3_1**. `python3 --version` prints 3.14.3. Resolved python3.14 is 52448 / cbf84109626aa101, **equal to R250 :57**.
- `node --version` → v26.0.0, 68384 / 08dad0581f00a0ca, **equal to :58**.
- `npm --version` → 11.12.1. npm-cli.js is 54 / 8e5f6f3429f8cdbe, **equal to :59**.
- `docker --version` → "Docker version 29.8.1, build 4a63305". The resolved CLI is 42998560 / 1ab15b88db480318, **equal to :60**. R250 identified Docker by binary hash, not by version string.
- `web/node_modules` **exists** in the main worktree (directory dated Sep 24). land.sh runs `npm ci` regardless, and the packet requires offline cached inputs.

**Not observed (questions for you, not decisions):**
- whether the pgvector image ID sha256:2ba9ca5f… is cached;
- whether the 165-artifact npm cache map (39271 / 7c226aed…) is present;
- whether the Docker daemon is up;
- whether the fixture names and ports are free.

I found no divergence in the four executables.

---

## F. Resources (clause 5)

**The eight fixtures** (Q93 json:1337–1370):
- spine-intake-test-pg-1 to -6 on ports 5502–5507;
- spine-scratch-pg with no host port;
- spine-intake-test-pg-4805 on 10306.

At most one full programme at a time (json:1371). No worker 0 and no port 5501 (json:1372).

**Where main sets them:**
- Name and port: `db_util.py:24–27`, i.e. `CONTAINER = "spine-intake-test-pg" + -WORKER` and `PORT = 5501 + WORKER`.
- Image tag: `db_util.py:10` `pgvector/pgvector:pg18`. This is a mutable tag. Only the R250 pre-check pins the digest.
- Statespec gives workers 1–6 `SPINE_TEST_WORKER` (`statespec_shards.py:351`). Workers start at 1, and worker 0 / 5501 is left free (:30–31).
- Scratch container: `db/apply_harness.py:109` `"spine-scratch-pg"`. Its run at :316–318 has no `-p` flag, so no host port. Image at :163.
- **4805 appears in no source file.** It is the outer `SPINE_TEST_WORKER` the R250 operator chose (C R250 brief:13; qualification :103, :170). That gives 10306 through db_util:26.
- One-at-a-time: an flock on SPINE_SHARD_LOCK, default `/tmp/spine-shard-gate.lock` (statespec :88–91, 118–119). Runs by hand stay outside that lock by convention (:56–58).
- Statespec warns that SIGKILL can orphan workers (:78–84).

---

## G. Landing (clause 7)

**R64** (main and C are identical, 116281 / a7cf9277). RULINGS_2026-09-24.md:103–110:
> "(a) ruling 27's own floor — a green oracle, a declared and retrievable basis, no refusal from a checker that judged, at least two checkers that built none of it; (b) a third door of a different vantage from the first two, whose written charge is 'enumerate every check before and after; does any weaken or gain a bypass?' and whose verdict is one word; (c) an entry in an append-only checker-change register in this repository, created by the first use, naming the landing, its basis, the three doors by report path, and the revert path; (d) his after-the-fact digest"

**R123** (RULINGS_2026-09-30.md:18 on main; lines 1–296 are identical in C):
> "It lands by the hand when the changed file was signed by an ordinary door AND a second door, charged only with 'does this bind unreviewed bytes or weaken the instrument?', answers NO in writing; one digest per changed file, the refusal recorded first, a register entry, a revert path, your digest."

**R124** (:21–26) keeps the earlier holds. **R142** (:141–147) says every guard refusal is stopped, recorded verbatim and never routed around.

**"Both required landing sign-offs."** The packet does not define them. Readiness:25 says "No … definition of both later signatory roles is supplied". The nearest written rule is STANDING_AUTHORITY.md:59–61 on main, R27: the merge proceeds when "the oracle is green, the basis is declared and retrievable, no checker that actually judged has refused, and **at least two** checkers that built none of it have signed". R28 is at :67–72. The C closeout line 113 says "two independent product-landing sign-offs". That this is the meaning is my inference, not established.

**Landing-Basis trailer** (THE_HANDOFF.md §4.9:1322–1328 on main): every commit ends with
```
Landing-Basis: founder 2026-09-13 · <his word, and where to retrieve it>
Claude-Session: https://claude.ai/code/session_...
Co-Authored-By: <the hand's model> <the hand's no-reply address>
```
These three lines form one unbroken final paragraph: "NO BLANK LINE ANYWHERE INSIDE THAT BLOCK" (:1349). The checker's grammar is `^(founder \d{4}-\d{2}-\d{2}|unattended)(\s|$)` (check_landing.py:241). No selected path is in `tools/session.py` SEALED (checked with an AST extract).

---

## H. Who made what (names as recorded)

**Checker wiring and API** (rows 20–21):
- Maker "N" (Codex). C …/doors/CODEX-LED1-NORMAL-INTEGRATION-STAGED-SOURCE-INDEPENDENT-DOOR-2026-10-05.md:3 says "Maker N authored this integration and API"; also C …/briefs/CODEX-LED1-INSTRUMENT-MAKER-2026-10-05.md:3.
- Reviewer of the staged source: "D".
- The six-scalar APPROVED_INPUTS installation at ab26 was done by `/root/ledger_r289_installer_oct8` (commit trailer `Installer:`; WORK-MANIFEST `actor`, with `original_author: N`).

**Independent witnesses:** "D" (C …/makers/CODEX-LED1-API-OPERATION-PREPARATION-2026-10-05.md:3). Not selected.

**R7 normal programme:** prepared by led_r7_successor_preparation_oct8, independently reviewed by qg_native_qualification_lead_oct8, dispatched by root (R7 disposition:37).

**Register binding and postimage** (semantic author): /root/law07_current_r3_result_review_oct8 (HANDOFF.r1.md:3).
- Ordinary source door: /root/store_r5_independent_review_oct8 (INDEPENDENT-SOURCE-DOOR.r1.md:3).
- R123 written NO: /root/instruction_option2_witness_review_oct9 (R123 door:3).

**Refusal stage:**
- Author of the next action: instruction_option2_witness_review_oct9.
- Source qualification: /root/store_singleton_candidate_oct9 (NEXT-ACTION-INDEPENDENT-SOURCE-QUALIFICATION:3).
- Invocation door: /root/store_definer_compatibility_oct10 (door:3).

**Mechanical installation:** prepared by /root/r290_prequery_source_oct10; root operated; store_definer_compatibility_oct10 checked (MECHANICAL-INSTALLATION:3; door:218).

**CHECKER_CHANGES entry:** written by root and accepted by store_definer_compatibility_oct10 (DataW entry; door:281).

**Handback (readiness):** /root/r290_prequery_source_oct10 (readiness:3).

**Q93 packet:** author /root/r290_prequery_source_oct10; reviewer /root/store_definer_compatibility_oct10 (json:6–7; door:310–316).

**Founder releases record:** recorded by the accountable root (FOUNDER-RELEASES:7). I did not establish that it had an independent review.

Q93 json:1537: mechanical composition "does not transfer semantic authorship or permit maker self-acceptance."

---

## I. Unknowns and blockers

1. **Not yet bound** (json:1538, quoted): "Actual combined commit/tree/path equality; final outgoing disclosure and retrievable provenance; complete module discovery/partition and seven gate/support/cache/lock references from exact R250 tables; current local/CI supplier/runtime/native/image/daemon/absence; successful caller and each actual source/command/environment/private-capture/custody/numerical/recovery nomination; real-origin collision/refresh and new clean-checkout/reproduction operands."
2. **Recovery depends on this machine.**
   - The DataW branch `codex/led1-normal-data-repair-20261006` has no remote-tracking ref (`for-each-ref`; cached view only, no fetch).
   - Rows 24–25 are uncommitted.
   - T is 22 commits ahead of its cached remote, and the Q93 commit d54bb520 is not on that remote.
   - The readiness file is **untracked** in T, along with 7 other LED records (`git status`).
3. **Retrievable basis conflicts with "no extra path."**
   - R64(a) and (c) require a retrievable basis and the three doors by report path.
   - The doors, Q93 and the founder release exist only in T. The DataW entry itself says these references are "not a claim of portable or remote recovery".
   - The composition allows new text only inside CHECKER_CHANGES.md (json:911).
4. **No LED-specific R64 third-vantage door found.** I searched T, C and DataW exchange for "enumerate every check" (with the walls excluded) and found nothing LED-specific. The delivery map still lists that door as owed (C inventory:1664). This does not establish that none exists.
5. **The success caller does not exist yet** (json:991).
6. **door.yml is not among the qualified gate sources** (see D).
7. **4805 comes from the operator, not from source.** A Claude-side worker id other than 4805 would break clause 5 as written.
8. **Walls versus the gate.**
   - My walls name running the full oracle and land.sh as never-line acts for workers.
   - The gate's 44 automated readers read walled paths (json:993–1294).
   - Who runs clause 3 is yours to decide.
9. **The witness suite stays out of the gate** (see A). Adding it would need new qualification under clause 1.
10. **The rulings file differs between main and C.** Main's RULINGS_2026-09-30.md is the redacted "landed copy" (190285 bytes). C's is 199144 bytes and is not a byte-prefix extension of main's. The cited lines (15–26, 141–147) are identical in both.
11. **Prefix pins hold, so these records grew by appending.** INVOCATION door prefixes 34156 / 47561 / 49688 / 54757 → 2bad0568 / 442a8ab0 / ed790524 / 4412d80d. Readiness prefixes 8210 / 25121 → 5a43a720 / b756688a. The current door is 57906 / ef7d92786c7f4fd5.
12. **Current GitHub main was not established by me.** My local view of main is a2eed0dfb with tree 7c955145. The last fetch was by others (C inventory:1721).
