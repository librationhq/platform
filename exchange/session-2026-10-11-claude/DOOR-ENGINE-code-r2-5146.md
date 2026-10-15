*Saved verbatim by the orchestrating hand from door 5146's round-2 SubagentHandback message (the code door on the landing engine, branch claude/landing-engine-5143 at 05815c47a: REFUSED; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 20:02 IST, 2026-10-15. Disclosure: the text below is the agent's own; nothing added or removed. The hand's classification: a refusal on substance (one blocking finding, B1 — the field rule does not read five typed fields) with nine advisories.*

# DOOR 5146, round 2: the code door on the landing engine as the branch stands (`claude/landing-engine-5143`)

## STATE
- **Clock (IST, `date`):** opened 19:40:56 and closed 20:00:43, Thu 2026-10-15.
- **Sha read:** `05815c47a78d37f600bccc6fcc829970a1514e98`.
  - `git rev-parse HEAD origin/claude/landing-engine-5143` read that sha for both refs in my clone at `<S>/5146/r2/platform`.
  - Round 3's two commits sit over `3e564e0f3`: `ea86361d5` and `05815c47a`.
  - The merge base with origin/main is `35ce008d8`.
  - 15 files changed, +1,091 −544. The line counts and sha256/16 of all 15 equal the maker's table.
  - `git interpret-trailers --parse` reads both trailers (Claude-Session; Co-Authored-By: Claude Opus 5.5) on both new commits.
- **What I wrote, and where:** only under `<S>/5146/r2/`:
  - the clone;
  - four probe scripts;
  - a TMPDIR;
  - two test logs.
  - It was deleted at 20:00. `ls -d <S>/5146` printed "No such file or directory".
- **What I did not touch:**
  - Nothing in H; H's porcelain read 0 lines at 20:00.
  - No fetch into H, no `gh`, no push, no container.
- **One process left behind.** A read-only wait loop I started at 19:58 in the background (`ps`, `find`, `sysctl` every 30 s) exits by itself when the host is clear, or at about 20:48. I could not stop it without `pkill`.
- **Load before each module run:**

  | clock | 1-minute load | run |
  |---|---|---|
  | 19:47 | 3.78 | Python 3.14 tests |
  | 19:49 | 5.78 | Python 3.12 tests |
  | 19:52 | 3.88 | first gate-leg probe |
  | 19:53 | 5.37 | second gate-leg probe |

  - For both test runs, no `land-capture-*.txt` under `<S>` had grown in the 3 minutes before (searched excluding tracked `evidence/captures/` copies), and the `ps` count of `run_evals.py` was 0.
- **Slip, disclosed.**
  - The `find` in the same command as my 19:53 probe printed `<S>/rulings2-land/land-capture-rulings2.txt` (mtime 19:52). Another gate had just started, and my command ran the probe anyway, because the read and the run were one command.
  - The probe was git work on the test fixture and lasted about a minute. It overlapped that gate's first minute (load 17.27 at 19:54:56, `run_evals.py` running).
  - The field-rule probe at about 19:50 (pure function calls) had no load read in its own command; the last read was 5.78 at 19:49.
  - After 19:54 I ran nothing more. Three points therefore stand **by reading**, with path:line: the basis date, `under_cites`, and the wrap of "0129".

## THE MANDATE, ITEM BY ITEM

**(1) and (9). Nothing reaches a real remote except through `land.sh` — HOLDS, with one gap (A3).**
- **The grep over the new bytes is clean.** In `tools/landing/*.py` and the test there is no `push`, no `fetch` and no `gh` write. The network reads are:
  - `git ls-remote origin` (`checks.py:49`);
  - `gh pr list` (`:57`);
  - `gh pr view` and `gh api …/check-runs` (`gate.py:87,90`).
- **The engine's subprocess calls:**
  - `__init__.run`;
  - `show_many`'s `git cat-file --batch` (`__init__.py:93`);
  - `gate.py:140` (`land.sh`).
- **The tests push only to an explicit temporary bare repository** (`test:387, :446`).
- **The tests are isolated.** `setUpClass` patches `GIT_ALLOW_PROTOCOL=file`, `GIT_CONFIG_NOSYSTEM=1` and `GIT_CONFIG_GLOBAL=/dev/null` for every engine git call (`test:322-323`), and the test helper's own calls carry the same (`:38-40`).
- **The gate's order before `land.sh`** (`gate.py:113-140`):
  - hold;
  - the message exists;
  - RUN-STAMP: base, date, manifest, message sha;
  - `checks.origin` (D1–D7, the remote's main, no open PR);
  - the clone is non-empty;
  - main's own `check_landing.py`, read from HEAD;
  - `land.sh`.
- **I drove the gate leg on the test's own fixture**, with the hold and the two network reads mocked. Every tamper refused before `land.sh`:
  - load 9.0 → "the 1-minute load is 9.00";
  - date moved → "the date changed since the run";
  - manifest moved → "the manifest changed since the run";
  - pushurl elsewhere → "a configured push URL of origin is not the GitHub remote";
  - insteadOf rewrite → "git rewrites origin to …".
- **The happy path:** with everything intact, a stub `land.sh` of mine, and `check_runs` mocked, the gate exited 0. It reached the stub and wrote `land-capture-fx-1.txt`.
- **The fixture fails closed too.** My first attempt undid my own tamper by mistake. The gate then passed every check and refused at reading `land.sh`, because the fixture holds none: "REFUSE: the engine raised FileNotFoundError". It never pushed.

**(2) B1 of round 1 — CURED.**
- **The code lane carries what the basis rests on** (`carry.lanes`, `carry.py:100-116`). The `run` probe's staged code-lane evidence was:
  - `DOOR-FX1-a-r2-5001.md`, `DOOR-FX1-b-r2-5004.md` (the two signers);
  - `DOOR-FX1-banner-5003.md`;
  - the final maker's report;
  - two READMEs.
  - The basis says "each SAFE, each in this commit".
- **The records basis now reads:** "Landing-Basis: founder 2026-10-14 · ruling 279 (exchange/RULINGS_2026-10-14.md:5 — "Yes") · on ruling 13's three conditions (exchange/RULINGS_2026-09-12.md:262): the suite green, a checker that built none of it signs at the pull request, the basis in this commit". It names no door.
- **The records README reads:** "The door that reads this pull request is recorded at the merge, in the hand's state file; none is named here in advance."
- **The "signer outside the code lane" refusal (`carry.py:114-116`) cannot be reached** except by sabotaging the line above it (A4).

**(3) B2 of round 1 — every class named is CURED.** I probed `manifest.check_fields` directly. Refused:
- "It drives 58 refusals.";
- "built on 2026/10/14" (gloss);
- "ef62f2a2f";
- "after the second door read it";
- "A door refused it because …";
- the disposition "the records lane holds every report";
- the `why` "it lands later";
- `` `42501` `` and `"112"`;
- "at 9:05";
- "round" in the title;
- "12 rows" in a cite's words;
- a bare "ruling 300".

Passed, all within the stated ceiling (A2):
- "dc0adf8ee" and "a1b2c3d4e";
- "after the door's second reading";
- "as the latest pass left it";
- "A door refused it: …";
- "The door's refusal named …";
- "its report is in this commit beside the code";
- "the fourteenth of October";
- "October 9";
- a quoted count taken from a carried report.

The field rule does not read every typed field, though: B1.

**(4) B3 of round 1 — CURED for what it reads, with one gap.** On the fixture, dry refused:
- `[unit].rulings` "300; 999";
- `[basis].under` "rulings 998";
- `[basis].ruling` 13 at line 15.

The test covers the mismatch case (279 against line 15, which heads 300). The gap: `[unit].ruling_tag` "UNDER 997" passed dry (exit 0), and 997 reached `banner.txt` and `banner-wrapped.txt`. A tag's number is checked only after the word "ruling" (`checks.py:211`). Part of B1.

**(5) B4 of round 1 — CURED.** The records part is measured after the log append (`__main__.py:189-191`). The probe stated 8,566; `carry.diff_bytes` on the staged part read 8566. The E2E asserts the same (`test:460-461`).

**(6) B5 of round 1 — CURED.** I recounted by script:
- 148 rows, no duplicates;
- implemented 116, generated away 31, dropped 1;
- 76 implemented rows with a witness, 40 with "—";
- the "—" rows that mention E2E are exactly B5, H20, I1, I2, I3, I8 and T14, as the header says;
- F1 ("when `[basis].under` is set") and G3 ("lands as entry 5") are corrected; A11 is now generated away;
- the A17 rows sit in a table (H32 at `:158`; delta and rebind at `:267`);
- every test name the map cites exists (68 test methods).

Still wrong: G9's reason and row `:238` claim "any hand-typed field" (B1). Row A11's new reason is slightly off (A8).

**(7) The advisories the hand took:**
- **A3, the capture name: taken.** It is `land-capture-<id>.txt` (`__main__.py:45-47`); the probe wrote `land-capture-fx-1.txt`.
- **A5, PACKAGE as a line: taken.** `^\W*PACKAGE <digest>\b`, multiline (`:126`).
- **A6: taken, but the cure is wrong for the appeals.** The refusal is at `facts.py:36-39`. My judgment is in A1.
- **A7: taken.**
- **A8: taken.** `merge.py` is 284 lines and the new `merged.py` 162; the dead expressions are gone (`merged.py:33, :60`). The unused `words` parameter remains (`texts.py:48`).
- **A9: taken.** A wrapped B heading is pasted (E2E `test:405`), and a REFUSED report with no B heading refuses.
- **A10: taken** (`checks.py:195`).
- **A12: taken.**
- **A13: taken.** Exceptions become one REFUSE line, and the clone is said to be left dirty.
- **A16: taken for `check_landing`** (`gate.py:102-110`). The gate still runs the merged tree's `land.sh`, and prints its sha.

**(8) Tests:**
- Python 3.14.3: "Ran 68 tests in 52.692s" / "OK".
- Python 3.12.14: "Ran 68 tests in 54.748s" / "OK".
- Both are under 60 s, and the TMPDIR was empty after the run.
- The 55th sabotage should be restructured so it reads RED: see A4.

## BLOCKING

**B1. The field rule does not read every word the hand types. Hand-typed text still reaches the subject, the banner head and the Landing-Basis unchecked, and three passages in the code say otherwise.**

`manifest.fields` reads the title, the gloss, the cites' words, the six substance paragraphs, the not-carried reasons and the dispositions (`manifest.py:127-135`). Its docstring calls that "every word the hand types into the manifest". The map's row says the rule covers "in any hand-typed field" (`CATALOGUE_MAP.md:238`), and G9's reason says "no hand-typed field may speak of main".

Five typed values are outside it, each driven by `dry` on the test module's own fixture:
- **`[unit].ruling_tag`**, read only for numbers after the word "ruling" (`checks.py:211`), lands in the banner head (`texts.py:372`).
  - "UNDER RULING 300, AFTER ROUND 7 ON 2026-10-14" passed (exit 0); "ROUND 7" reached `banner.txt` and `banner-wrapped.txt`.
  - "UNDER 997" passed, with 997 on no rulings file of the fixture's main.
- **`[basis].under`**, read only for "rulings N" (`checks.py:212`), lands in the Landing-Basis (`texts.py:225`).
  - "the delegation of 2026-10-13 after round 7, rulings 300" passed; the date and the round reached `land-msg.txt` and `log-entry.txt`.
- **`[unit].rulings`**, read only for its digits (`checks.py:210`), lands in the subject (`texts.py:329`).
  - "300 as main's round" passed, and reached the subject.
- **`[basis].date`, by reading.** It is printed in the basis (`texts.py:221`). It is compared only with itself (`__main__.py:68`), never with the date of the rulings file its `cite` names. The records basis derives its date from that file name (`texts.py:209`).
- **`[basis].under_cites`, by reading.** It is printed as file:line in the basis, beside a file sha (`texts.py:223-225`). Its lines are never checked to head the rulings `under` names.

Both sample manifests already type a date into `under` ("his general delegation of 2026-10-13, rulings 265 and 276", `staging-1.toml:48`, `j6.toml:60`). That is exactly what the rule refuses in every other field.

The cure is small:
- run the field rule over `ruling_tag`, `under` and the words of `rulings`, with the "ruling N" spans masked once rule 36 has read them;
- tie `[basis].date` to the cited rulings file (or generate it);
- check each `under_cites` line as `cites` checks a cite;
- then the docstring and the map rows become true.

## Advisory
- **A1. The two-entries refusal and the maker's finding 2: neither proposed cure.**
  - **The appeals case is real.** The finding holds: `origin/claude/appeals-4976` (`f18b868ee`) adds "## 32 · 2026-10-11 — the appeal …" and "## 33 · 2026-10-11 — the appeal's round 2 …". Landed as one commit, that unit would make `facts.py:36-39` refuse every later landing's register scan.
  - **My own round-1 A6 suggested this refusal**, and the appeals show it is wrong. The engine's own `register_append` already treats a unit as one landing however many numbered headings it adds: it writes one landing note, on the first heading (`merge.py:66-70`).
  - **Main is linear.** `git rev-list --first-parent --min-parents=2 origin/main` printed nothing, across 1,171 first-parent commits. On main, a first-parent commit is one squash landing.
  - **What I recommend:**
    - count one landing per single-parent first-parent commit that adds any numbered heading, as before;
    - refuse only a multi-parent commit on that chain that adds headings — the stand-in's probe merge `d28928c9f`, the only case that produced the miscount;
    - for engine-era commits, optionally refuse a commit that adds two engine landing notes.
  - **Why not the two proposals:**
    - A manifest admission field naming a commit would be a typed literal that every later manifest must repeat: the strict-queue class ruling 282 retired.
    - A reader that treats consecutive numbers with continuing titles as one landing would be guessing.
  - **This must be decided before the appeals land as cut.**
  - **A related gap:** for a multi-entry unit, the landing note says "the entry directly above, headed <first>", but the entry directly above it is the last one.
- **A2. The field rule's stated ceiling leaves real shas through.**
  - The ceiling (map `:248`: "a single digit passes … the door reads the rest") admits shas whose digits never sit side by side. `dc0adf8ee` is J6's real predecessor tip.
  - A hex-shape test (7–40 hex characters containing a digit) would close it mechanically.
  - Paraphrased descriptors, retold refusals and carry claims pass, as the docstring says, and are the door's to read.
- **A3. The gate does not bind the staged tree.**
  - RUN-STAMP pins the base, date, manifest and message (`__main__.py:159-161`), not the index.
  - My probe appended a line to the staged `packages/spine/unit.py` after `run`. The gate passed every check and ran `land.sh` on bytes the run did not produce.
  - Stamping `git write-tree` at `run`, and comparing it at the gate, would close this.
- **A4. Restructure the 55th sabotage's witness so it reads RED.**
  - The guard at `carry.py:114-116` can only fire if `:106-107` is sabotaged.
  - Under that sabotage it fires inside `setUpClass`'s shared dry. That is one class-level ERROR that runs none of the 68 tests.
  - Its named witness never reaches it. `test_a_signer_outside_the_code_lane_refuses` asserts the move into the code lane and the "no such report" refusal (`test:966-975`), and the map's row `:251` repeats the overstated name.
  - Recommendation: compute the shared dry lazily, inside the tests that use it, or record its failure in `setUpClass` instead of raising. The E2E's signer assertion (`test:423-424`) then fails RED by its own assertion. Also rename that test.
- **A5. The wrap still spells some ids. By reading, not driven.**
  - The banner text "after main's last, 0129 (…)" (`texts.py:68`) has "last," before the number, and that word is not in `ID_WORDS` (`write.py:16, :62-66`). A line opening at "0129" would be spelled "one hundred twenty-nine".
- **A6. `manifest.HEADING` misses a heading shape used on main.**
  - Across main's 14 rulings files it matched 252 lines. At least 16 heading-like lines of the shape `**N. Title` are not read.
  - A cite to one of those rulings refuses. That fails closed, but is undisclosed.
- **A7. The gate leg's safety in the test rests on a missing file.**
  - It rests on the tampers refusing first, and on the fixture having no `scripts/land.sh`.
  - A stub that exits non-zero, saying it was reached, would make that explicit if the fixture ever copies the real `land.sh`.
- **A8. Row A11's reason is not quite true.**
  - The new reason "the banner names no carried file" is false as written: the banner names REFUSED reports by basename (`texts.py:392`).
  - A long basename refuses at the wrap, which fails closed.
- **A9. Left per the brief:**
  - my round-1 A2 (the gate's suite verdict counts advisory jobs);
  - my round-1 A14 (the check order);
  - the merged tree's `land.sh` at the gate.

## Could not verify
- The maker's 55-sabotage sweep: I did not re-run it.
- The STAGING-1 and J6 stand-in dry runs: the other door's lane.
- A real `run`, `gate` or `records` on a real unit: none was run.
- The real CI check-run read: mocked in my probe.
- The full oracle: on the never-line.
- `archmap --check` and the shard runner: not named in my brief.
- Three points rest on reading, not runs, because another gate's oracle ran from 19:52 to past 20:00 and I ran nothing after 19:54:
  - `[basis].date` and `under_cites` in B1;
  - the "0129" re-spelling in A5.

REFUSED
