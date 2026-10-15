*Saved verbatim by the orchestrating hand from door 5146's SubagentHandback message (the code door on the landing engine, branch claude/landing-engine-5143 at 3e564e0f3: REFUSED; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 18:09 IST, 2026-10-15. Disclosure: the text below is the agent's own; nothing added or removed. The hand's classification: a refusal on the code's behaviour, the first on this unit; the cure is maker 5143's round 3, read by this door's round 2.*

# DOOR 5146: the code door on the landing engine (`tools/landing/`, branch `claude/landing-engine-5143`)

## STATE
- **Clock (IST, `date`):** opened 17:44:26 and closed 18:04:59, Thu 2026-10-15.
- **Sha read:** `3e564e0f347b8e59220407156645f5d6c105840b`.
  - `git rev-parse HEAD origin/claude/landing-engine-5143` gave that sha for both refs, in my own clone at `<S>/5146/platform`. The clone was made with `git clone --branch claude/landing-engine-5143 https://github.com/librationhq/platform.git`.
  - Six commits sit over origin/main `35ce008d87b58d68e6a5d44430c3bb081102fbbe`, which is also the merge base.
  - At 18:04 the same `rev-parse` gave the same sha again.
- **What I wrote, and where:** only under `<S>/5146/`:
  - the clone;
  - nine probe scripts;
  - a TMPDIR for the test run;
  - one test log.
  - All of it was deleted at 18:04. `ls -d <S>/5146` then printed "No such file or directory".
- **What I did not touch:**
  - Nothing was written in H. H's porcelain was empty at 18:04, and its three newest commits are the hand's records saves (newest `a84b381bf` at 18:03:24).
  - I did not enter the maker's worktree.
  - No fetch into H, no `gh` call, no push, no container.
- **Load before each module run:**

  | clock | 1-minute load | run |
  |---|---|---|
  | 17:50 | 4.71 | test |
  | 17:52 | 3.26 | probe |
  | 17:52 | 3.27 | probe |
  | 17:56 | 4.35 | probe |
  | 17:58 | 4.14 | probe |
  | 18:01 | 4.10 | probe |

  - `find <S> -name 'land-capture-*.txt' -mmin -3` printed nothing before the test run.
  - The `ps` count of `run_evals.py` was 0.
- **The maker's file tables check out.** Line counts and sha256/16 of all 16 changed files equal the maker's two tables (e.g. `merge.py` 437 `13bdceac099fa690`, `carry.py` 288 `461e1c97028e0f25`, the test 878 `d8e998e942db4468`).

## THE MANDATE, ITEM BY ITEM

**1. Nothing reaches a real remote except through `scripts/land.sh` — HOLDS.**
- **The engine's subprocess calls.** I grepped `subprocess|Popen|os.system|check_output|.run(` over `tools/landing/*.py` and the test. The engine's only call sites are `__init__.run` (`__init__.py:55-57`) and `gate.py:106` (`land.sh`).
- **No remote writes in the engine.** A grep for `push|fetch|ls-remote|gh |merge|commit` finds:
  - no `push` and no `fetch`;
  - no `gh pr merge`, `gh pr create` or `gh api` with a method or fields.
- **The calls that reach the network are reads only:**
  - `git ls-remote origin refs/heads/main` (`checks.py:47`);
  - `gh pr list` (`checks.py:55`);
  - `gh pr view` and `gh api …/check-runs` (`gate.py:84,87`).
  - `git clone --shared <clone>` is a local path (`__main__.py:94`).
- **`gate.py`, read whole:**
  - `hold`: a load of 8 or more refuses, `run_evals.py` in `ps` refuses, and `docker info` must succeed.
  - It then checks that the message exists and that the clone is not clean.
  - `land.sh` runs in the foreground with its output to the capture (`:105-107`).
  - It parses the capture, polls the check runs and prints the ruling-13 state.
  - No merge call exists anywhere in the package.
  - `land.sh` itself pushes `git push -q -u origin "$BRANCH"` (`land.sh:580`).
- **The tests:**
  - They push only to an explicit temporary bare repository (`test:376, :416`).
  - Their own git calls carry `GIT_ALLOW_PROTOCOL=file`, `GIT_CONFIG_NOSYSTEM` and `GIT_CONFIG_GLOBAL=/dev/null` (`:38-40`).
  - `setUpClass` patches `os.environ` with `GIT_ALLOW_PROTOCOL=file` for the engine's own git calls (`:313-314`).
  - `remote_main` and `open_prs` are mocked in every real-origin test, or skipped on the stand-in (`:366-370, :427-428`).
  - `gate.hold` refuses at the mocked load before `ps` or `docker` (`:644-647`).
  - `gate.gate` and `check_runs` are never called.
- One timing gap remains: see A1.

**2. Fail closed — HOLDS for check and dry, with the exceptions in A13 and A14.**
- **One refusal line.** `refuse()` raises a one-line `Refused` (`__init__.py:51-52`). `main` prints `REFUSE: …` and returns 1 (`__main__.py:213-215`).
- **The order in the code:**
  - `checks.pre` (`checks.py:316-317`): inputs (A, B) → base (C) → origin (D, C3, C6) → cites (F) → deps (G, E3, E4, X1) → substance.
  - `prepare` (`__main__.py:48-58`): rule 36 on the engine's own rulings and template cites, then the register number.
  - Then, in a temporary shared clone:
    - the merge (H1–H8);
    - the records-lane guard, before any carry (`__main__.py:76`);
    - the code-lane carry (I);
    - `merge.after` (`merge.py:297-361`): staged set, markers, E1/E2/E5, `check_pins` (E6–E8), migrations, archmap, `check_source`, ledger;
    - facts → texts → write (W, J5, J6) → size → basis (T14, T15).
- **Against the brief's order:**
  - The sealed-set rows E3/E4 run after the rule-36 cites.
  - The §22 seal can only run on the merged tree.
  - Both still come before any write to `<clone>`.
- **check and dry leave the clone clean** (the test asserts an empty porcelain, `test:386`).
- **Coverage:** groups A–X are all present, 148 rows, with the same per-group totals as `INV:112-126`.

**3. Catalogue map — NOT fully honest (B5).**
- **The disposition counts are right.** Counted by script: 148 rows; 117 implemented, 30 generated away, 1 dropped (G8). No duplicate ids.
- **The headline witness count is not.** 82 implemented rows have a witness and 35 have "—", but 5 of the 82 name only E2E (B5).
- **Every named test and function exists.** 55 test method names and 55 function references; none missing.
- **Code spot-checks**, read against the row and its named test:
  - group A: A6, A7–A13, A15, A16, A18 (`checks.py:62-108`, `__main__.py:118-120`, `manifest.py:71-72`);
  - group B: B2, B3, B5, B6, B9;
  - group C: C1, C3–C13 (`checks.py:124-151, 180-185`);
  - group D: D1–D7 (`checks.py:154-185`);
  - group E: E1–E8 (`merge.py:340-351`, `checks.py:250-258`);
  - group F: F2, F3 (`checks.py:189-210`);
  - group G: G1, G2, G4–G7, G10 (`checks.py:214-249`);
  - group H: H1–H4, H6–H8, H10, H11, H13, H16, H19–H27, H29, H32;
  - group I: I1–I4, I8, I10, I12;
  - group J: J1–J6;
  - group T: T5, T8–T10, T12–T15;
  - group W: W1–W7;
  - group X: X1.
- **The 30 "generated away" rows.** All are true except:
  - G9 (false, see B2);
  - F1 (only partly true);
  - G3's witness quote (wrong).
- **The dropped row, G8, is honest.**
- **§6's "must not lose" rows:**
  - Row A12 is early, but covers only substance and decisions.
  - Row B9 checks containment, not "opens" (A10).
  - G9 is lost for four typed fields (B2).
  - D1–D7 are present.
  - H32 is present but has no witness.
  - F3 is present, but the basis's ruling number is unchecked (B3).
  - B5 is present (`carry.py:195-200`).
  - I7/T6 are generic, through the placeholder-text comparison (`__main__.py:143-146`).
  - I11 is generated.
  - Row A11 covers the signing door only and has no witness.
  - E1–E8, T14/T15, G10 and X1 are present.

**4. The substance rule — BYPASSED (B2).**
- **Direct probe of `manifest.check_substance`.** Refused: "It drives 112 refusals.", "Built on 2026-10-14." and the word "round". Passed:
  - "It drives 112/112 refusals.";
  - "Built on 2026/10/14.";
  - 'Its anchor reads "112" after the unit.';
  - "It keys `0001` and adds 2 more.";
  - "Its tip is ef62f2a2f over dc0adf8ee.";
  - "As the second door left it after the sixth re-cut, the fold stands.";
  - "Door five thousand and one refused the first cut because the fold was unsafe; the cure answers it.";
  - "The trunk already holds the predecessor; HEAD moved twice since the base.";
  - the decision disposition "left; maker round 7 carried 112 tests on 2026-10-14 and main's head moved".
- **End-to-end `dry` on the fixture.** With typed facts in six fields, dry exited 0 (PACKAGE `9cd05c788e87c5e3`). Each string reached the generated texts:
  - title → all 8 texts;
  - gloss → message and log entry;
  - cites' `what`, the disposition and `not_carried`'s `why` → the message;
  - substance → banner and message.

**5. The two lanes and the cap.**
- **The manifest shape cannot carry the basis's signers in the code commit (B1).** The records PR's basis is false (B1).
- **The split threshold is sound:**
  - The default is 400,000 (`carry.py:20`).
  - `split_bytes` must be a whole number no larger than `tools/door.py`'s MAX_DIFF_BYTES (`carry.py:97-100`).
- **The size measurement:**
  - `diff_bytes` (`carry.py:130-135`) uses the door's command shape (`door.py:367-369`): prefixes excluded, default renames, bytes whole.
  - It skips the door's `moved_from` max (`door.py:370-378`), which only matters for renames out of `evidence/captures/`.
  - The records message's figure is understated (B4).
- **Redaction (ruling 287) works:**
  - It covers the home path and its dash spelling (`carry.py:32-38`).
  - A header line pins the original's sha16 (`:64-70`), and so does the README's last column (`:147-148`).
  - `put` re-reads the original at its pin (`:199-200`).
  - `guard_name` refuses the account name anywhere carried or generated (`carry.py:41-43`, `texts.py:350, :380`, `write.py:96`).
  - The E2E shows `<HOME>/Work/x` and `<HOME>-Work-y` carried and no fixture account name in the outputs (`test:395, :407-409`).
- **The git-remote URL form** is refused by the person-data guard, and both sample manifests name those reports not-carried with the reason (`staging-1.toml:150`, `j6.toml:219`). That is fail closed (A15).

**6. Generated texts.**
- **Counts carry their splits:**
  - door/maker (`texts.py:142-153`);
  - added/modified/deleted (`:41-44`);
  - verdicts (`:250-252`).
- **Dates come from the clock** (`__main__.py:27-28`).
- **Descriptors:** the engine's own words carry none. `DESCRIPTOR` matches three literal shapes only (`texts.py:21-22`); the hand's words can carry one (B2).
- **Headings are pasted** (`carry.py:60`, `texts.py:223-243`; see A9).
- **Banner wrap:** ids under 1000 are re-spelled (A4).
- **Can a glued id exceed 76 characters? Yes.** I put a 73-character final-maker path in front of "5129". The result was "REFUSE: a banner token is longer than the wrap admits". That fails closed and never writes an over-long line.
- **Register number, on the real register** (the branch does not touch it): `facts.register_number` returns 35, after:
  - 32 HARDENER-1 #327;
  - 33 AC-10 #332;
  - 34 STAGING-1 #334.
- **The maker's concern is real** (A6): one commit carrying two entries counts as one.

**7. The dry/run stamp — HOLDS:**
- date (`__main__.py:112-113`);
- base (`:114-115`);
- the manifest digest without the signing door (`:31-34, :116-117`);
- the signing door required (`:118-120`);
- the package (`:121-122`);
- the texts compared (`:143-146`);
- a test for each (`test:588-608, :810-818`).

The PACKAGE match is a bare substring (A5).

**8. Tests.**
- `python3 -B -m unittest packages/spine/tests/test_landing_engine.py`, Python 3.14.3, run 17:50:03–17:51:02 at load 4.71: "Ran 58 tests in 58.510s" / "OK".
- **Against the oracle's budget:**
  - `run_evals` caps each row at 1,800 s (`run_evals.py:267`).
  - CI runs 6 shard jobs (`ai-code-gates.yml:41-46`) over a round-robin partition (`statespec_shards.py:268-282`).
  - So the module adds about a minute to one shard, far inside the cap.
  - It is not database-bound, so the `HEAVY` list (`statespec_shards.py:155-156`) does not need it.
- **Against BRIEF-5143's "under 60 seconds":** marginal.
- **Hermetic:**
  - no network;
  - no Docker;
  - no `gh`;
  - temporary repositories only, removed at `tearDownClass` (my TMPDIR was empty after the run).
  - One caveat: A7.

**9. Leanness:** see A8. The split into ten modules is reasonable. `merge.py` would read better as two modules, but it does not need to be split.

**10. Slips and the commit subject.**
- **The f84627b40 subject is wrong, and the correction is accurate.** `45f55c552` already carries `facts.py` (92 lines) and `write.py` (119 lines) (`git show --stat`). `0230ee1c6`'s body correction is true by the diff: `f84627b40` changed the capline argument 2→1 in `__main__.py`, added the glue-ids-≥1000 rule in `write.py`, and added the two contract and function-block tests (56→58 tests).
- **Its body is wrong too** (A11).
- **Trailers: all six commits pass.** `git interpret-trailers --parse` over each commit prints both the `Claude-Session` trailer and `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. The brief said five commits; the sixth is round 2's `3e564e0f3`.

## BLOCKING

**B1. The code commit's Landing-Basis names reports that commit does not carry, and the records pull request's basis names checkers that never read it (rule 38; ruling 13; brief item 5).** The code lane is hard-wired to two reports, the signing door's and the final maker's (`carry.py:86-92`). Every other report goes to `[records].lane`, and `[basis].signers` are accepted from either lane (`checks.py:103-108`). So the hand's reading of ruling 279 beside rule 38 — that the code commit also carries the final-round reports of the checkers its Landing-Basis names — cannot be expressed in the manifest. I drove the test module's own fixture through `run`, a commit, and `records --part 1`. The code commit's evidence was `DOOR-FX1-banner-5003.md`, `M-FX1-5002-round2-report.md` and their two READMEs. Its generated basis read "… 2 checkers that built none of it signed (door 5001's round 2, `DOOR-FX1-a-r2-5001.md`, and door 5004's round 2, `DOOR-FX1-b-r2-5004.md`, each SAFE) …". Neither report is in that commit, which rule 38 (`STANDING_AUTHORITY.md:158`, "A landing may not rest on a report that is not retrievable at that commit") forbids. The same message says "This commit carries 4 files under rule 38". The maker disclosed this half as open concern 1. The second half is not disclosed. The records PR's generated Landing-Basis is byte-identical to the code PR's: it names doors 5001 and 5004 as the checkers that signed a records PR neither read. No field can name the records door: `basis_value` always reads `c.m["basis"]["signers"]` (`texts.py:176`), and `[records].basis` overrides only the kind, date, ruling, quote and gloss. So every records-lane landing would declare a false basis, including ruling 290's remainder, which rests on ruling 28's "two checkers that built none of it signed". The cure's shape is the hand's, or the founder's fork (the maker's (a)/(b)/(c)): carry the signers in the code lane, or refuse a signer outside it. The records lane needs signers of its own whichever way that goes.

**B2. The substance rule can be bypassed, and five other hand-typed manifest fields reach the generated texts with no check (brief item 4; catalogue §6 row G9/B9; the descriptor and retold-refusal classes).** (a) Inside `[substance]`, `manifest.py:119-123` masks every slash-joined token whose last segment has no dot before the digit test at `:126`, without checking it. So "It drives 112/112 refusals." and "Built on 2026/10/14." pass, while "It drives 112 refusals." and "Built on 2026-10-14." refuse. Also passing:
- a sha with no three-digit run ("ef62f2a2f");
- a quoted or backticked digit string found anywhere in the unit's files ("112", `0001`);
- a descriptor ("As the second door left it after the sixth re-cut");
- a retold refusal ("Door five thousand and one refused the first cut because the fold was unsafe").

`texts.DESCRIPTOR` recognises only three literal shapes (`texts.py:21-22`). (b) `[decisions].disposition` is exempt from the number and word checks (`manifest.py:124-125`), and `[unit].title`, `[basis].gloss`, `[[basis.cites]].what` and `[records].not_carried[].why` are never checked. A `dry` on the fixture with "round 7", "112 tests", "2026-10-14", "2026/10/14" and "main's 112 tests" typed into those fields exited 0 (PACKAGE `9cd05c788e87c5e3`). Each string reached the generated texts: the title all eight, the gloss the message's Landing-Basis and the log entry, the others the message. G9's incident — a hand sentence about main's state that was false — can therefore come back through `what`, `gloss`, `why` and dispositions. `CATALOGUE_MAP.md:117`'s "generated away … the substance may not speak of main" is not true of the manifest. The engine's own sample manifests already type rounds, a pull-request number and a line number into `why` (`staging-1.toml:149-150`) and rounds into dispositions (`j6.toml:239-305`). Two-digit and spelled counts pass within the rule as specified (digit-runs of three or more); I record that as the rule's ceiling, not as part of this finding.

**B3. Rule 36 is not checked on the rulings the subject, the banner head and the basis name, and the basis's ruling number is not tied to its cited line.** `prepare` checks only the engine's own rulings and template cites (`__main__.py:48-57`). `check_substance` checks only "ruling N" inside `[substance]`. `cites` checks only that the basis's quote sits in the cited line (`checks.py:205-210`). Meanwhile:
- `[unit].rulings` goes into the subject (`texts.py:253`);
- `[unit].ruling_tag` goes into the banner head (`:287`);
- `[basis].ruling` goes into the Landing-Basis and the log head (`:183, :315`);
- `[basis].under` is unchecked (`:184-187`).

The probe ran on the fixture, whose main heads rulings 13, 278, 279, 282, 286, 287, 290 and 300 only. With rulings "998; 999", tag "UNDER RULING 997" and basis ruling 996, dry exited 0 and generated:
- the subject "land: every fixture is kept by the schema — FX-1 (rulings 998; 999)";
- the banner head "…(FX-1, UNDER RULING 997).**";
- "Landing-Basis: founder 2026-10-14 · ruling 996 (exchange/RULINGS_2026-10-14.md:15 — \"Land the fixture\" …", where line 15 is ruling 300.

The fixture's standard manifest already generates "(rulings 300; 64 89)" with 64 and 89 absent from its main. CI would not catch any of this: `evals/check_landing.py` checks only the basis's form (`check_landing.py:241`).

**B4. Every records-lane message states a diff size smaller than the pull request it describes (a wrong generated figure).** `records()` measures `diff_bytes`, generates the texts from that figure, and only then appends the part's log entry (`__main__.py:176-180`). So "its diff, measured as the CI door measures it, is N bytes" leaves out the `session/HANDOFF_LOG.md` append that the same PR carries. The code lane measures after its write (`__main__.py:83-84`), so it is correct. Probe through the fixture's records part 1: the message stated 5,967 bytes; the staged part, measured by the same `carry.diff_bytes` after the engine finished, was 8,638 bytes (2,671 more). The threshold test (`carry.size_line`, `__main__.py:178`) runs on the understated figure too. A part measured just under `split_bytes` can therefore exceed it without a refusal, while its message says "under it".

**B5. `CATALOGUE_MAP.md` is not honest in five places, one of them its headline count.**
- **The headline count is 77, not 82.** The header (`CATALOGUE_MAP.md:11`), the subject of commit `81f68fc56` and the maker's report (line 78) say 82 of the 117 implemented rows "name a tampered-fixture test". The map defines the witness as "the test … that tampers a fixture so the check must refuse" (`:5`). Five of the 82 name only E2E, which tampers nothing and makes none of them refuse (rows B5, I1, I2, I3, I8, counted by script). That leaves 77 by the map's own definition. Row H20's witness "as H19" also never reaches H20's refusals, because H19's tamper refuses first (`merge.py:49-50`).
- **G9's "generated away" reason is false** (B2).
- **F1's reason, "the digest is computed and printed in the basis", holds only when `[basis].under` is set** (`texts.py:184-187`).
- **G3's witness misquotes the E2E.** It says "lands as entry 4" (`:111`); the E2E asserts "lands as entry 5" (`test:392`).
- **Row A12's "the generated texts name it once, as the signer" (`:28`) is not true.** The fixture's generated message names `DOOR-FX1-banner-5003.md` three times.

## Advisory
- **A1. `gate` does not re-check the remote anchoring or the run stamp before `land.sh` pushes.**
  - `__main__.py:208-209` goes straight to `gate.gate`, and `gate.py:99-107` runs only `hold`. D1–D7 were last checked at `run`.
  - `land.sh` has no anchor of its own (its only remote acts are `git fetch -q origin` and `git push -q -u origin`, `land.sh:483, :580`).
  - Re-running `checks.origin` and the stamp comparison at gate is cheap.
- **A2. The gate's "suite" verdict needs every check run of every pull-request workflow to read `completed|success`** (`gate.py:116-119`).
  - That includes "AI code review (advisory)" and "the door (libration-door)". Under ruling 28 a could-not-judge door does not block, so the gate can print NOT GREEN on a landing ruling 28 admits.
  - It is informational only, since the engine never merges.
- **A3. The gate's capture is named `land-capture.txt`** (`__main__.py:209`).
  - That name does not match the `land-capture-*.txt` glob the load rule uses (this brief; BRIEF-5143 §8). Other agents will not see an engine gate running.
- **A4. The banner wrap re-spells identifiers under 1000.**
  - Probe: "migration 0130" → "migration one hundred thirty"; "(ruling 286)" → "(ruling two hundred eighty-six)"; "…278, 279 and 282 now" → "…and two hundred eighty-two now".
  - "(ruling 279)." is glued instead, because two punctuation marks follow it (`write.py:59-61`).
  - Only the signing door's carried path is length-checked (`checks.py:98`). The final maker's path is checked only when the wrap refuses.
- **A5. The PACKAGE match is a bare substring.**
  - `run` accepts the 16-hex digest anywhere in the signing door's report (`__main__.py:121`), not the line `PACKAGE <digest>` that the engine itself tells the door to quote (`:141`).
- **A6. The register number counts one landing per first-parent commit that adds any numbered heading** (`facts.py:28-41`).
  - A single commit carrying two distinct entries is counted once, silently.
  - That is correct while every unit lands as its own squash commit; a refusal on two distinct entry headings in one commit would make the assumption fail closed.
- **A7. Test hermeticity.**
  - The engine's git calls inside the tests inherit the developer's global git config. Only the test helper's own calls set `GIT_CONFIG_GLOBAL`/`NOSYSTEM` (`test:38-40`); `setUpClass` patches only `GIT_ALLOW_PROTOCOL` (`:313`). A global `pushInsteadOf` or `color.ui=always` would red the module on that machine.
  - Runtime here was 58.5 s at load 4.7, against BRIEF-5143's 60 s.
- **A8. Leanness.**
  - `merge.py` (437 lines) splits naturally into the strategies (`:45-236`) and the merged-state checks (`:288-437`).
  - Dead expressions:
    - `merge.py:303`: `theirs | ours & theirs` is just `theirs`;
    - `merge.py:330`: `(side - deleted) | deleted` is just `side`;
    - `merge.py:260` is a no-op assignment;
    - `texts.py:48`: unused parameter `words`;
    - `carry.py:95`: `"/" in rp["name"]` cannot be true.
  - Duplication:
    - the pii loader appears twice (`__main__.py:41-45`, `carry.py:212-214`);
    - the entry-shape checks appear twice (`write.py:88-93`, `:114-119`).
  - `checks.tree_attr_at` writes a temporary file just to reuse `tree_attr` (`checks.py:268-273`).
  - No module-level function is unreferenced.
- **A9. B-heading extraction matches one line at a time** (`.*?\*\*`, `carry.py:60`).
  - A wrapped or nested-bold heading is truncated or missed.
  - A REFUSED report whose heading wraps would then be described as "(its file holds no **B** heading)" (`texts.py:128-129`), which would be false.
- **A10. Hand cites check containment instead of the opening.**
  - Hand cites use `want not in line` (`checks.py:194`), where catalogue row B9 says "opens as cited".
  - Main cites use `startswith` (`:201`).
- **A11. Commit `f84627b40`'s body is also wrong.**
  - Nine of its eleven listed "new controls" already existed at `45f55c552` (the test count went 56 → 58; only the contract and function-block tests are new).
  - `0230ee1c6`'s correction states what the commit really added.
  - The maker's report names only the subject as wrong.
  - Under a squash landing none of these branch messages reaches main.
- **A12. A malformed bound-files contract fails open.**
  - `facts.py:91-94` turns an unparsable `tools/stranger_sources.json` into an empty set, which silently drops the bound-files sentence.
- **A13. Not every failure is one REFUSE line before a write.**
  - Exceptions other than `Refused` exit 1 with a traceback, not one REFUSE line. Examples: a lane row without `path`; a non-UTF-8 report.
  - In `run`, the real pass writes into `<clone>` before its last checks (`__main__.py:84-88`). A late refusal leaves the clone dirty. The next run then refuses "tree dirty", so it still fails closed.
- **A14. The pre-merge checks run in a different order from the brief.**
  - Rule-36 cites run before the sealed-set checks in `deps` (`checks.py:317`).
  - All of them are read-only refusals before any write, so this has no safety consequence.
- **A15. Not-carried reports never land.**
  - Ruling 279 says every other report lands in a records PR. The git-remote URL form is handled by naming the report not-carried, not by redaction.
  - This is the maker's open concern 2, a fork for the hand.
- **A16. The gate runs the merged tree's own gate code.**
  - It runs the merged tree's `scripts/land.sh` and `evals/check_landing.py`, and neither is in `SEALED` (`tools/session.py`). A unit that edits `land.sh` gates itself with its own copy.
  - This is the same trust model as the windows. Consider running main's copy instead.
- **A17. Some code paths have no witness.**
  - always-anchor in `delta` mode, contract in `rebind` mode, and §6 rows H32 and A11 have no tampered witness.
  - The maker disclosed all of these.

## Could not verify
- The maker's 30 sabotage runs: I did not re-run them.
- The STAGING-1 and J6 stand-in dry runs and their packages under `<S>/5143/`: these belong to the J6 door's mandate.
- The gate's `land.sh` invocation, CI polling and `gh` reads: never exercised, by design.
- Whether `diff_bytes` equals the CI door's figure on a real PR: no PR exists.
- `tools/archmap.py --check`, `test_fictional_register`, `test_suite_integrity`, `test_archmap`, the single-module shard runner, and a Python 3.12 run: none of these is named in my brief.
- The full oracle with this module: on the never-line.
- The engine on a real clone of main beyond `facts.register_number`: not run.

REFUSED
