*Saved verbatim from the report of maker 7163 on J3-STALE; nothing below this line is added or removed.*

#7163 — MAKER, the text cure of J3 stale approvals (id `J3-STALE`) before its signing door: two commits on `46749bcdc39343d38050fb2931a0af5c494ebc4f`, on `claude/j3s-cure-7163` at `60b4fba78a81a16e684737ba9d50256043beaa73`

**Result.** The module's docstring now ends in investigator 7160's Form A sentence, one comment no longer says `at main`, and no executable line moves. All 22 citations land at the commit that sentence names. The manifest follows the cure, and its population gains this report, the second prep's and 7160's. On the head merged over main `07d9a787f`, on macOS 3.14 with worker 7163, the module, `test_fictional_register` and `test_landing_engine` each ran green, which is what maker 7131 left owed. Both dries pass, and every hand clause is byte-identical between them.

Worker 7163 (Opus 5.5), stream L, under root 6319. I checked the brief's sha256 with `shasum -a 256` before reading it; it printed the value I was given. STARTED records `2026-11-04T06:55:54.258328+00:00`, so the mandatory stop is 09:25:54Z and the hard stop 09:35:54Z. Every time below is UTC from a system clock.

Notation. W is the reviews folder. H is the hand's checkout, read only. `<F>` is my folder outside every checkout: `<F>/clone` (a fresh clone of origin, whose refs hold the branch), `<F>/cure` (my worktree), `<F>/merged` (a local merge for the tests, never pushed), `<F>/run-<label>` (the stand-ins and their clones). `<S>` is my scratch folder. HD is my head, TIP is `46749bcdc`, B is the unit's base `7d9185ace`. `J3:n` is line n of the module; the line count did not change, so a door's `M:n` holds at both TIP and HD. `man:n` is line n of the manifest at HD. `scripts/…`, `evidence/…`, `msgs/…` and `saves/…` are relative to this report's folder.

## Built on

- `git clone -q https://github.com/librationhq/platform.git <F>/clone` printed `clone=0`; `rev-parse HEAD` printed `07d9a787f380f4007f0d25b85afd50844d6de334`. It borrows no objects.
- `git -C <F>/clone fetch -q <7131's clone> refs/heads/claude/j3s-prep-7131:refs/heads/claude/j3s-prep-7131` printed `fetch=0`; the ref reads `46749bcdc39343d38050fb2931a0af5c494ebc4f`. `merge-base main` of that ref reads `7d9185acef112b0da5b3123350f9de6e9428066c`.
- `git -C <F>/clone worktree add -q -b claude/j3s-cure-7163 <F>/cure 46749bcdc…` printed `wt=0`.
- Origin's main at 08:11Z, by `git ls-remote`: `07d9a787f380f4007f0d25b85afd50844d6de334`. The branch is not on origin.

## The commits

| commit | tree | message |
|---|---|---|
| `720bbc0996ee0ae1c3be46d5af335378e017dd57` | `c0772ea3d5474d1bd663bc09e6337b31a4055e2c` | `msgs/m1.txt`, the module |
| `60b4fba78a81a16e684737ba9d50256043beaa73` | `8c13442cc24b53c5dfaf2c042d94bbf890082800` | `msgs/m2.txt`, the manifest |

Each message ends with the brief's two trailer lines, and neither holds a Landing-Basis line. **Branch sha pushed:** none to origin, as the brief orders; only to my local stand-ins.

## Files changed

`git diff --stat 46749bcdc HEAD` prints these two paths and `2 files changed, 32 insertions(+), 19 deletions(-)`.

| path | over TIP | lines | bytes | sha256 (16) | blob (12) |
|---|---|---|---|---|---|
| `packages/spine/tests/test_journey_3_failure_stale_approvals.py` | +3 −3 | 294 | 19984 | `6f83104f17ea118d` | `c04cbdc9a899` |
| `tools/landing/manifests/j3-stale.toml` | +29 −16 | 486 | 25892 | `1543e127d51084e0` | `2cc02364c07a` |

`archmap --check` at HD printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `archmap=0`. Outside the repository, under this report's folder: `saves/`, `scripts/`, `evidence/`, `msgs/`, this report and COMPLETION.json.

## Cure 1: the sentence and the 22 citations

J3:96 is now, whole, the sentence 7160's Form A gives. It replaces the undated claim that the module is green at main's bytes.

`scripts/cites_7163.py` reads each citation at B, testing whether the token its sentence names stands in the cited lines. I also read every cited line myself at B, except that `db_util.py:27` holds a test fixture's database DSN and `:415` a fixture's secret, which stay out of this report. Its last line (`evidence/cites-base.txt`):

`cites 22 land at the base 22 land at main 9`

The 13 that miss at main are the 13 7160 lists, and the 9 that hold are its 9. No citation needed a fix by symbol. The script's tokens are my reading of each sentence, so the count is a claim of mine that a door can re-derive from that file.

## The AST witness

`scripts/ast_7163.py` parses two versions, strips every docstring, and compares `ast.dump`. `scripts/sabotage_7163.sh` runs it against TIP's blob, then on a scratch copy with one token changed (the cookieless status `401` read as `403`), then again. `evidence/ast.txt`, verbatim:

```
docstrings stripped 1 1; ast sha256 d5c8611c2afab1ba d5c8611c2afab1ba; dump chars 24291 24291; equal True
witness exit=0
docstrings stripped 1 1; ast sha256 d5c8611c2afab1ba 360111a08a3e3bdd; dump chars 24291 24291; equal False
sabotage exit=1
docstrings stripped 1 1; ast sha256 d5c8611c2afab1ba d5c8611c2afab1ba; dump chars 24291 24291; equal True
undone exit=0
```

Comments do not reach the AST, so the proof for J3:110-111 is the diff, which I read: three lines replaced, no line added. The module's blob at `c8b1370e3` (the head doors 6903 and 6904 name) and at TIP is the same `3e10a1dca…` by `rev-parse`, so "the tree its last review's doors read" at `man:143` is that tree.

## The sweep of the module

I read the whole file. **Changed:**

| where | was | now | why |
|---|---|---|---|
| J3:96 | undated, of main | Form A | Cure 1 |
| J3:110-111 | the tables are traced `at main` | `at this unit's base`, reflowed in the same two lines | an undated state word; 7160's first NOT ESTABLISHED |

**The two 7160 left NOT ESTABLISHED, settled:**

- **J3:110.** At B each of the eight names stands in a statement on the confession path by my reading: notices, approvals, audiences, impact snapshots, outbox, cards and events in `notify/confession.py`, event staging in `notify/compose.py`'s `record_approval`, which `confession.py` imports and calls. The comment calls the set a floor, and the snapshot is not limited to it, so I do not claim the set is complete. Door 6868's report reads the same comment as true.
- **J3:63-66, the sealed-expiry question.** The sentence names a question left out of scope; it says nothing of what any file holds. `git grep` at B over the tree's non-walled paths for that phrase, and for `J5` near `expir`, printed nothing, so the phrase has no home in the tree. The brief of maker 6803 gives what it means, and the module asserts nothing about it. Kept, since it cannot go false by a landing. Its neighbours there: G-1 stands on the ledger's :233 at B, AC-2 at its :138, ⑦ in journey 3's module at :42, and the ride-back approval in `console_api.py`'s header at :147-148.

**Kept, each with why:**

| where | what it says of another file | why it stays |
|---|---|---|
| J3:4-10 | the ledger row owes this witness, door 4551's two sabotages; a state moves only by a landing | read at B; the citations are dated by J3:96; `man:147` says what the row says at the base |
| J3:12-20 | the loop signs in as `SEAT`, `_sign_in` clears the jar | read at B; the module borrows those names by attribute, so a rename fails the module's import or run |
| J3:35, J3:49-50 | the echo; the autocommit connection | read at B; the citations are dated |
| J3:39-48 | the lease; the superuser DSN | read at B; the citations are dated |
| J3:52-57 | the neighbours' witnesses | read at B; journey 3's file is unmoved since B by `git diff --quiet`; see For root 4 |
| J3:58-61 | the living loop's seams | read at B, the `_beat` that this module borrows at :559-566 |
| J3:68-94 | the red table | a past measure, by its heading; I did not re-measure it (Not established) |
| J3:104, :118-120, :132-133, :155-159, comments in the method | about this module's own code, or Postgres's catalog; journey 3's borrow pattern reads at B in its :239-240 | none asserts main's state |

## The manifest

Line numbers are at HD. I read the whole manifest, comments included, and searched it for `conflict`, `clean`, `moved`, `since`, `next`, `main`, `trunk`, `other side`, `landed`, `already`, `now`, `hunk`, `ahead`, `still`, `this prep`, `today` and `current`, then read each hit, and did the same for `prep`, `final maker`, `next change` and `GREEN`.

**Changed, because this cure made it false or incomplete:**

- 6-7, the glob comment: it adds that the final maker's save has a short name outside the glob, named by its path. `ls` of REC's top folder at H printed 0 names holding `J3`, and its journeys folder 16, the older record's count.
- 16-24, the preps and the final maker: the text cure's commits are stated, the reports of both preps stand in the lane, and the final maker is this report, `M-J3-cure-7163-report.md`.
- 28-33, the save names: the final maker's apart, `sweep` added as a layer, `INV-` added as a prefix.
- 70 `[unit].branch`, 110 `final_maker`, 115-116 the two lane rows.
- 143 `what_it_is`: one sentence on the cure, and its AST form.
- 152 `what_it_does_not_do`, the citations bullet (7160's `man-J3:139`): it was true and stays true. It now also says the docstring's last line states the base, and that a reader following a citation opens that commit.
- 444, door 6903's A2, A3 and A4: "left as worded for the next change to the module" read as a promise this change did not keep. It now says neither prep touches the module and the text cure does not reach those sentences. I read those three advisories to check that.

**Changed, because the new population would have made it false:**

- 38-41: "one lane report … names a system folder". 7160's report speaks of a temporary folder in plain words, so the sentence now says the ordinary door's report spells a folder's name and the investigator's uses plain words. Neither holds a path; E2-P reads 0 on 7160's save.

**Added, for 7160's finding:** 43-45, a header comment that its report read the citations against a later tree and is why the docstring's last line reads as it does. It says nothing of what any later tree holds. The finding itself is the report's own bytes, in the lane.

**Kept, each with why:**

- 18's clause on the second prep: a true statement of that commit.
- 53-65, the registered withdrawals and the older record: older than the base, or about folders read by a dated prep.
- 82-87, the map's comment and row, and 160 `merge_note`: each states the row's rule. Its digest is the same as 7131's, `efd75c3ddb7ada34`.
- 95-105, the two `[[basis.cites]]`: `check` reads each against the main it dries on, so a stale one refuses rather than going false. "The reason two sentences … were re-worded" stays true of those two sentences.
- 119-133, the `not_carried` reasons: each is anchored at the unit's base by 7131.
- `what_does_not_change`, `checker_moves`, `revert`: about this unit's own diff, and "the doored head" still names that head.
- Every row saying `answered by a later cure`: those cures are earlier than this one and the module still holds their bytes. Rows on door reports' contents and on what the engine writes: about those reports or the mechanism. `gloss`: root's earlier acceptance stands, and I changed nothing it rests on.

**The population.** The 18 saves of `W/7118/saves`, 7131's and 7160's are now named, 20 in all, with this report as the final maker: 21 saves. `scripts/coverage_7163.py`: `reports 13; ids in the reports 56; ids in the rows 56; rows 54`, `missing []`, `extra []`, `duplicates []`.

- `saves/INV-J3-STALE-sweep-7160.md`: 7160's FINAL.md under the header line, 30034 bytes, sha256 `3a03255989430727818def20cb84545d16e7c7888b325b6462f2cc0d13000cbe`. The FINAL.md it copies hashes to the value this unit's ADMITTED-SOURCES names. It has no advisory heading, so it owes no decision row. See For root 2.
- `M-J3-STALE-prep-r2-7131-report.md` moves to the lane with the pin `2c733d301747326dbbd07a45cc228a450bbd92794dad189c9520d4abfc5c5e2a`, equal to `W/7131/saves` by `shasum` and to `W/7131/COMPLETION.json`. Its last line is INCOMPLETE; the engine's verdict cell reads "see its last line".
- The generated records line reads 5 reports in the lane, `2 door and 3 maker or investigator`, of 20 others. That is the engine's count.

## What 7131 owed: the three modules

`scripts/merged_7163.sh`, `evidence/merged.txt`: `merge=1 conflicted [ARCHITECTURE_MAP.md ] main 07d9a787f380f4007f0d25b85afd50844d6de334`, `map hunks 1`, `merged e1818008125c9198029061ce64044749585d38c8 parents 07d9a787f… 60b4fba78…`, `archmap exit=0`, `paths differing from main: [ARCHITECTURE_MAP.md packages/spine/tests/test_journey_3_failure_stale_approvals.py tools/landing/manifests/j3-stale.toml ]`. The module's blob equals HD's. Never pushed.

`scripts/tests_7163.sh`, worker 7163, one at a time, with a watcher polling GATE-ACTIVE during each module (`evidence/tests-log.txt`; the marker never appeared):

- `07:18:22Z test_journey_3_failure_stale_approvals: Python 3.14.3 Ran 1 test in 305.230s OK  skip-lines 0 test_journey_3_failure_stale_approvals exit=0`
- `07:26:52Z test_fictional_register: Python 3.14.3 Ran 13 tests in 127.245s OK  skip-lines 0 test_fictional_register exit=0`
- `08:10:55Z test_landing_engine: Python 3.14.3 Ran 125 tests in 2367.973s OK  skip-lines 0 test_landing_engine exit=0`
- `my containers after: [] merged porcelain 0`

The oracle count read 0 at each start. The driver waited on the test-agent ceiling alone, 10 logged checks between 07:18:23Z and 07:29:59Z. Its line at `test_landing_engine`'s start reads `test agents 12`, read after the wait passed; see slip 5.

## The two dries under main's engine

`scripts/dries_7163.sh`: (i) a stand-in whose main is GitHub's current main, (ii) one single-parent commit past it whose only change appends a fictional register entry and its landing note (`1 file changed, 6 insertions(+)`). Each dry uses its clone's own `tools/landing`, the manifest from HD's tree and one hand of 21 saves. Each stand-in borrows objects from `<F>/clone` alone.

The lines with this report's real save in place are in COMPLETION.json, since a report cannot hold the digest of its own save. With a placeholder save at HD (`evidence/dries-p1.txt`):

- `p1 i check exit=0: CHECK: every pre-merge refusal passed for J3-STALE on main at 07d9a787f; register entry 44 is next; nothing written`
- `p1 i dry exit=0: PACKAGE c700a0f7e15b0041 — the texts are in <S>/p1-i-out; the signing door's report must quote this line.`
- `p1 ii check exit=0: CHECK: every pre-merge refusal passed for J3-STALE on main at f16b85426; register entry 45 is next; nothing written`
- `p1 ii dry exit=0: PACKAGE 8519e5868b8866a1 — the texts are in <S>/p1-ii-out; the signing door's report must quote this line.`

**The hand-fed clauses** (`scripts/witness_7163.py`, `evidence/witness-p1.txt`):

- `land-msg.txt: i efd75c3ddb7ada34 ii efd75c3ddb7ada34 i==ii True ==merge_note True chars 678`; `dry/land-msg.txt`, `banner.txt` and `banner-wrapped.txt (joined)` give the same digest, `True`, `True`, 678.
- `merge paragraph byte-identical in all four and equal to the manifest: True`
- `refused clauses or an entry number in the merge paragraph: []`
- `hand fields 60; not found whole in land-msg i [] ii []`

**Where the generated lines differ, every word difference across the texts:** `land-msg.txt` and `dry/land-msg.txt`, one word, the generated base (`07d9a787f.` against `f16b85426.`); `DRY-STAMP.json`, the base, the package and one text digest. Both banners, the log entry and the four READMEs compare `equal`.

**The B1 measure of door 7083** (`scripts/proof_b1_7163.py`, a copy of 7131's), on each dry: `rulings-file cites in own words, outside the law-list block: 5`, `set aside (file not on main at the base): []`, `outside law list not in it []`.

## The screens

Positions and classes only. No span is printed here or in `evidence/`.

- **`W/6509/scripts/r241_6509.py --textfile`** (sha256 begins `52c7294d196ffd55`) through `scripts/texts_7163.py`, over the rehearsal's texts of both dries, both joined banners, the manifest, the two messages and the 7160 and 7131 saves (`evidence/screens-p1b.txt`): `TOTAL files 27 NEW 0 private-reference lines 0`. The manifest: `FAILING HITS: 11 | by class: {'PRIOR': 11} | T1 0 T2 11`. Each message: `FAILING HITS: 0`. Each of the two saves: 4, all PRIOR.
- **The M-set copy** (`scripts/r241_6509_m7163.py`, its one change M = `07d9a787f`), over the manifest, the messages and those two saves (`evidence/screens-p1.txt`): `TOTAL files 5 NEW 0 private-reference lines 0`.
- **E2-P:** the manifest, both messages and both saves each print `E2-P lines [] <HOME>-token lines 0`.
- **The lead** (`W/STREAMS/tools/r241_lead.py` copied with only M set to TIP, `scripts/r241_lead.py`), run from my scratch folder: `T1 lines 21 T2 added non-empty lines 32`, `rulings files 18 founder files 17`, `FAILING HITS: 0`. No PRIOR row, so none to name.
- This report and its save, the guard on all three new lane and final saves, and the real save's dries' texts: COMPLETION.json.

## What the brief asked that I did not do, and what is not established

I did everything the Done list names, within the limits below.

- I did not push to origin, run the engine's `run`, `gate` or `records`, write in H, save into REC, or land.
- **Not established:** any of this on Linux Python 3.12, since my runs are macOS 3.14 and I did not build the 3.12 venv, which the brief's Done list does not order; CI's run; root's own dry with the real saves in REC; whether the module's red table still goes red over this main, which no brief has ordered since the first prep's For root; whether a signing door reads the re-worded sentences as I do; that my sweep tables are complete, since they are my reading.
- Stand-in (ii) is one register entry alone. A real landing also adds evidence files, a banner and a log entry.

## For root

1. **Copy 21 saves into REC, byte for byte, before any dry.** None of this unit's is there. 18 from `W/7118/saves`, 1 from `W/7131/saves`, and 2 from `W/7163/saves`: `M-J3-cure-7163-report.md` and `INV-J3-STALE-sweep-7160.md`. COMPLETION.json gives the final maker's digest.
2. **7160's report in the lane is my reading of the brief.** The brief names no save for it, and it asks for the finding in the record the manifest's rules require; those rules place a screened report in the lane or under `not_carried`. Its bytes pass the screen, E2-P and the guard. It also speaks of J2, J4, BEAT-CLOCK-2 and AC-1, so landing this lane records those findings too, with the state of main they were read on. If you would rather keep it out, the row and the comments at 28-33 and 38-45 are the change, and it is another commit.
3. **Your push.** `[unit].branch` is `claude/j3s-cure-7163`. The branch lives in `<F>/clone`'s refs, with no alternates. Its ancestors `25f0f8eee` and `46749bcdc` are on no origin ref I read, so the push carries them. Your scan comes first. Whether `claude/j3s-prep-7131` and `claude/j3s-prep-7118` go up for keeping is yours.
4. **Form A dates citations, not prose.** J3:52-61 name what neighbours hold in undated sentences. They are true at B and, by 7160's reading, at `07d9a787f`, and a later landing that moves those neighbours could falsify them with no check reading it. A date would mean more than the brief's one line, so I left them; the signing door can weigh them.
5. **At each re-dry,** the sentences to re-read are `man:143`, `man:152`, `man:444` and the header at 16-24 and 38-45. By my reading they assert nothing of main since the base.
6. **7131's For-root list** stands as written, apart from its items 2 and 3, which this report's items 1 and 3 replace. I changed nothing for the others.
7. **No member-facing words.** The unit has none, so there is no DRAFT to list.

## What the real landing must re-measure at this unit's slot

Main's head, then `check`, `dry` and the generated merge lines; the local date, which the engine's texts carry; the digest, since my PACKAGE lines stand on stand-ins; `origin` naming the branch at HD after your scan, and open pull requests, which a stand-in does not read.

## Revert

The branch exists in `<F>/clone` and my stand-ins only. To drop it: `git -C <F>/clone worktree remove <F>/cure`, then `git -C <F>/clone branch -D claude/j3s-cure-7163`. TIP and `claude/j3s-prep-7131` are untouched. To undo my commits on the branch: `git -C <F>/cure revert 60b4fba78 720bbc099`. After a landing, the landing commit's own reviewed reversal applies.

## Slips, disclosed

1. **My first screen script read the wrong folder.** It joined the dries' folder name to the scratch root, so the first p1 run read only 5 files and printed a traceback for the joined banners. I saw that on reading the script and fixed the two paths. The 27-file run in `evidence/screens-p1b.txt` is the corrected one, and `evidence/screens-p1.txt` holds the first, which is the M-set copy's only reading.
2. **A zsh modifier, the slip 7160 disclosed.** One chain wrote `$B:exchange/…`, so `git show` printed `fatal: ambiguous argument`. Nothing was read from that line, and I re-ran it braced. I read the output of my other unbraced forms before relying on them.
3. **A pipe that hid the answer.** My first read of GATE-ACTIVE ran `ls` through `cut` and `sed`, and its output could not tell present from absent. I re-read it with `test -e` (absent, oracle count 0) before any test began.
4. **`cd`.** One chain `cd`'d into `<F>` before starting the driver, unguarded, and one into my scratch folder under `&&`. Each ended in my own folder.
5. **The ceiling's reading.** The driver's wait passed the ceiling of 12 on a count below it, and its next line, a moment later, reads 12 at `test_landing_engine`'s start. So the count may have stood at the ceiling, or one over it once my module began; I did not measure that.
6. **Beyond the two reports the brief admits,** I read: root's DECISIONS and Q-007, which the brief names; maker 7159's brief, scripts, evidence and branch, read only, for J1's precedent; `W/7118/saves` and `W/7131/` scripts and COMPLETION.json; `grep` hits in the briefs of 6803 and 6868 for the sealed-expiry sentence; `W/7156`'s name in passing; and the names of REC's J3 files at H, counted.
7. **Fixture values on my terminal.** My read of the cited lines at B printed `db_util.py:27`, a test database's DSN, and `:415`, a fixture's session secret. Both are the test class, and neither is in this report or in `evidence/`. I also printed the banner text and part of the landing message to read them.
8. **The trailer.** The harness that ran me named its own session URL for commit attribution. The brief names root's, exactly, so the commits carry root's, as 7131's did. Disclosed so you can weigh it.
9. **The handoff's errors ledger** was read after my first commands and before my first commit. It changed no line, and slips 2 to 4 are rows of it I paid for again regardless.

COMPLETE
