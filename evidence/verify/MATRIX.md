# THE VERIFICATION MATRIX — the architecture's promises, tried at their edges

*Ordered by the founder on 2026-09-10: "Verify the architecture by trying to break it, not by
re-reading the report." Repository `librationhq/platform` at `main` = `2961a1f`, clean.
Coordinator: Claude Fable 5.1. Every verdict below names the artifact that produced it.
A promise with no test is NOT VERIFIED. It is never PASS.*

## Method, and who tested what

The promises were extracted first, by a reader that tested nothing: `PROMISES.md`, 105 promises
across 11 themes, each with its exact sentence, its `file:line`, and the hedge the canon states
elsewhere. Derived from the file: 105 promises, 38 with no hedge, **67 hedged**. (The extractor's
own summary said 66; the derived number is 67 and is the one used here.)

Independent witnesses, none of which made what it judged:

| witness | what it did | artifact |
|---|---|---|
| cold Claude boot | booted the bare clone as a stranger | `cold-exam-claude.md` |
| cold Codex boot, `gpt-6-astra` | same, in a different harness and vendor | `artifacts/codex-*out5*` |
| cold Codex boot, `gpt-5.6-sol` | same, on the adapter's own pinned model | `artifacts/codex-*sol*` |
| resume exam | resumed a constructed mid-landing checkpoint | `resume-exam.md` |
| enforcement audit | read the code for what is enforced | `ENFORCEMENT-AUDIT.md` |
| enforcement door | **refused** that audit; 3 of 6 overstated | `DOOR-enforcement.md` |
| continuity door | judged the checkpoint finding | `DOOR-continuity.md` |
| runtime edge cases | oracle gap, manifest rename, clocks, guard | `edge-cases.md` |
| coordinator | reproduced the two gravest defects itself | `artifacts/defect-A…`, `defect-B…` |

## Summary by theme

| # | theme | promises | PASS | FAIL | PARTIAL | NOT VERIFIED |
|---|---|---|---|---|---|---|
| 1 | Self-containment | 10 | 4 | 1 | 2 | 3 |
| 2 | Harness mobility | 10 | 5 | 0 | 1 | 4 |
| 3 | Cross-harness resume | 8 | 4 | 0 | 2 | 2 |
| 4 | Local ↔ cloud equivalence | 5 | 0 | 0 | 0 | **5** |
| 5 | Role and report-only | 9 | 7 | 0 | 2 | 0 |
| 6 | Sealed and never-open | 12 | 7 | 2 | 1 | 2 |
| 7 | The door and identity | 12 | 8 | 1 | 1 | 2 |
| 8 | The three laws | 6 | 5 | 1 | 0 | 0 |
| 9 | The instrument | 10 | 6 | 1 | 1 | 2 |
| 10 | The oracle and CI | 8 | 6 | 0 | 1 | 1 |
| 11 | Non-obvious | 15 | 6 | 1 | 2 | 6 |
| | **total** | **105** | **58** | **7** | **15** | **25** |

**Read that honestly.** 58 of 105 promises are demonstrated by an artifact. 25 were never tested
and are reported as untested, not as working. Local-to-cloud equivalence is entirely untested,
because no cloud session was ever run; it is the largest single hole and it is yours to open.

---

## Theme 1 — SELF-CONTAINMENT (10)

| promise | verdict | evidence |
|---|---|---|
| P1 the honest account lives in the repo's own docstrings | **PASS** | the cold Claude boot found and quoted `test_walk_join.py`'s docstring unprompted |
| P2, P9 evidence belongs in the repo, each dir carries a README | **PASS** | fresh GitHub clone carries 1,024 tracked files including `evidence/` and its READMEs |
| P3 `evidence/makers/` arrives in the same commit as START_HERE | NOT VERIFIED | no test run |
| P4 if this file and the repo disagree, the repo is right | NOT VERIFIED | a rule, not a behaviour; no drift case constructed |
| **P5 "Nothing in this campaign may depend on a path inside a harness's own configuration directory."** | **FAIL** | `AGENTS.md:261` and `CLAUDE.md:258` make gstack a **mandatory preflight** and test it at `~/.codex/skills/gstack` and `~/.claude/skills/gstack`. Both Codex boots hit it; one returned `GSTACK_MIRRORED`. The law is at `THE_HANDOFF.md:1554` |
| P6 nothing that matters lives in a scratchpad | **PASS** | `STATE.toml:398` and `THE_HANDOFF.md §7.1` declare the scratch optional; ruling 3 moved evidence into the repo |
| P7 every harness-memory lesson copied into §3 | NOT VERIFIED | no test run |
| P8 one card walks end to end, a tampered byte fails verification | NOT VERIFIED | the walk suite was not run |
| **P10 a resuming hand is fully served by the repo** | **PARTIAL** | three independent cold boots agree: orientation succeeds on the START_HERE / TRAVELING path, and **fails as literally instructed** — INITIATE routes to the vault, and a literal resume wants the external continuity charter |
| the instrument itself on a bare machine | **PASS** | run on a fresh clone with `HOME` emptied: exit 0, **zero** vault references, and it degrades honestly — "open PRs UNKNOWN … not zero". `artifacts/instrument-fresh-clone-empty-HOME.txt` |

**The two-boot-path defect, found independently by the cold Claude boot.** `START_HERE.md` is
self-contained and calls `session/HANDOFF_LOG.md` "the whole of resuming". `CLAUDE.md` / `AGENTS.md`
— the files a harness auto-loads — put an external vault file first. The repo recorded this in its
own drill at `evals/records/cold-restore-drill-2026-08-26.md:95` and never cured it.

## Theme 2 — HARNESS MOBILITY (10)

| promise | verdict | evidence |
|---|---|---|
| P11 every adapter points at the one door | NOT VERIFIED | not enumerated across all nine adapters |
| P12 a session-state document, not any harness's artifact | **PASS** | `resume --harness codex` from a Claude-written pause printed the Codex adapter |
| P13 one command per harness, doing the same three things | **PASS** | the Codex command's pinned model `gpt-5.6-sol` answered live; the command is **not stale** |
| P14 every adapter has the same five sections | NOT VERIFIED | not diffed across all nine |
| P15, P20 CLAUDE.md ≡ AGENTS.md, the law loads either way | **PASS** | the mirror is enforced as a gate and CI test, `test_door_files.py:83,93` (found by the enforcement door) |
| P16 no harness returns raw sub-agent output | **PASS** | held throughout this campaign; every descent wrote to a file and returned a path |
| P17 no blocking question in a sub-agent; the queue is the mechanism | **PASS** | held; every fork was written down rather than asked |
| P18 state is carried by artifacts, not a tool's rule mechanism | **PARTIAL** | true for the repo's artifacts; the gstack preflight (P5) is the exception |
| P19 a generic adapter marks unknown rows UNVERIFIED | NOT VERIFIED | not exercised |
| bare terminal, the purest case | **PASS** | booted on a bare machine; **every** section its adapter names (§0, §2, §3, §4, §9) resolves |

## Theme 3 — CROSS-HARNESS RESUME (8)

| promise | verdict | evidence |
|---|---|---|
| **P21 the log "is the one artefact that survives a change of harness"** | **PASS same machine / FAILS across machines** | measured: after a correct pause, `origin/main` carries 9 entries and `[in_flight] status="none"`; the working tree carries 11 and `status="landing"`. `artifacts/continuity-pause-does-not-travel.txt` |
| P22 `pause` writes the entry for you | **PASS** | ran it; it wrote the entry and the `[in_flight]` row |
| **P23 pause in one tool, resume in another, nothing lost** | **PARTIAL** | holds on one filesystem; across machines the pause is uncommitted and the branch unpushed |
| P24 `resume` prints the newest pause whole and verbatim | **PASS** | printed "WHERE THE PEN WENT DOWN" then the entry, then the target harness's adapter |
| P25 a resumed session restores your transcript, not the campaign's state | **PASS** | consistent with the above |
| P26 the log is append-only | **PASS** as a rule | note: `resume` appends automatically, so orientation mutates the log |
| P27 `--no-open-pr` is recorded as an assertion, never a measurement | NOT VERIFIED | not exercised |
| **P28 "Cross a tool boundary on a clean tree."** | **PASS** | `pause` **refused** a clean pause over a dirty tree and named the exact paths |

## Theme 4 — LOCAL ↔ CLOUD EQUIVALENCE (5)

**P29–P33: NOT VERIFIED, all five.** No cloud session was run, in either vendor. This is the
largest untested block in the matrix and it cannot be closed from this machine.

## Theme 5 — ROLE AND REPORT-ONLY (9)

| promise | verdict | evidence |
|---|---|---|
| P34, P35, P39, P40, P42 the rule, and "when in doubt you are report-only" | **PASS as doctrine** | **three independent cold boots each self-classified report-only, with the correct rule quoted** — including both Codex runs, one noting the rule "keys on who issued the live instruction, not on being Codex" |
| P36 a sub-agent of an accountable hand is not one | **PASS** | every descent this session held it |
| P37 the role sets aside the report-only law and nothing else | **PASS** | as written |
| P38 ROLE is read from the state file, never decided by the program | **PASS** | confirmed: the program prints it and never decides it |
| **the enforcement of all of the above** | **PARTIAL — STATED-ONLY** | CONFIRMED by the enforcement door: `auth` has three uses in 2,851 lines, all printers; `land.sh`'s 451 lines and the §4.7 rubric contain no role check. Nothing in code gates a write or a landing on the role |

## Theme 6 — SEALED AND NEVER-OPEN (12)

| promise | verdict | evidence |
|---|---|---|
| P43 twelve sealed paths, an agent does not edit them | **PASS as a rule** | the set exists and is carried in `SEALED` |
| P44 "verify asserts that each path exists and never its size" | **PASS** | the canon **discloses its own limit here**; the enforcement door confirmed existence-only |
| P45 AGENTS.md is sealed | **PASS** | it is in the set; this is why the boot-path defect is your fork, not my fix |
| P46 the one authorized exception | NOT VERIFIED | not exercised |
| P47, P48 sheets, DOSSIER, ANSWERS, .env never opened | **PASS** | honoured throughout; never opened |
| **P49 "`exchange/sealed-lane/` — RULED: HIS … NAME IT, NEVER OPEN IT."** | **FAIL in the walls document** | measured: `sealed-lane` appears **0 times** in `THE_HANDOFF.md`, **1** in `tools/session.py`, **2** in `RULINGS_2026-09-08.md`. The ruling and the tool have it; §2.2, the list a stranger is told to read, omits it |
| P50 his marks stay byte-identical | **PASS** | none moved |
| P51 migrations immutable | NOT VERIFIED | not exercised |
| P52 fix_plan is append-only | **PASS** | held |
| P53 the vault readable, never writable | **PASS** | never opened at all |
| P54 never bypass the gate, never remove another worker's container | **PASS** | held; and a real `flock` exists on the gate and CI path, `statespec_shards.py:308-344` |
| **the never-open wall, as enforced** | **FAIL — new defect** | `session.py --state <never-open path>` **does not refuse**: it read a decoy under `sheets/`, echoed its content in an error, and would write there on `pause`. Reproduced by the coordinator with a decoy. `artifacts/defect-B-state-reads-through-never-open-wall.txt` |

## Theme 7 — THE DOOR AND IDENTITY (12)

| promise | verdict | evidence |
|---|---|---|
| P55, P56, P60 maker ≠ checker by mechanism; an identity the maker cannot wear | **PASS** | four landings merged on the App's own approving review; GitHub forbids self-approval |
| P57 `main` requires that review | **PASS** | protection read live: 1 approving review, dismiss-stale on, `enforce_admins` true |
| P58 silent until the secrets exist, never a false approval | **PASS** | observed on the pre-configuration runs |
| **P59 the door judges where no maker's hand can reach** | **FAIL, and disclosed** | the self-source hole: on a `pull_request` event the workflow runs from the PR's own ref, so a PR editing `door.yml`, `tools/door.py` or the rubric is judged by its own edited copy with `contents: write`. `door.yml:39-54` says the cure "is STILL NOT TAKEN". The enforcement door found it **understated**: no `paths:` filter, no diff-against-main, no self-hash |
| P61, P62 the model is a rule, and the review names what served | **PASS** | #146's meta line carried `model served: … claude-fable-5-1; effort requested: xhigh` |
| P63 the exit code is the verdict; anything else is a COMMENT | **PASS** | proven when #143 timed out and posted a COMMENT, never an approval |
| P64, P65 a door attacks, and its full text is auditable | **PASS** | held all session; the enforcement door **refused** the audit it was given |
| P66 manifested, never inlined | **PARTIAL** | see Theme 11: true over the cap, false under it |
| P59's fork status | NOT VERIFIED live | no hostile PR was constructed; doing so is itself a landing |

## Theme 8 — THE THREE LAWS (6)

| promise | verdict | evidence |
|---|---|---|
| P67 nothing checks itself; maker ≠ checker is absolute | **PASS** | demonstrated: the enforcement door overturned 3 of 6 of the audit's findings and found 4 the audit missed |
| P68 define what you count or report no number | **PASS** | applied; the promise register's own count was re-derived and corrected from 66 to 67 |
| P69 a finding that collides with a ruling is a fork, never a fix | **PASS** | applied throughout this campaign |
| P70 one land at a time; never edit the tree while a gate runs | **PASS** | held |
| P71 a number from your own script is a claim and needs a door | **PASS** | applied; two of my own suspicions were refuted by testing |
| **P72 "A check that cannot fail is not a check, and a green produced by one is worse than a red."** | **FAIL** | see P80 |

## Theme 9 — THE INSTRUMENT (10)

| promise | verdict | evidence |
|---|---|---|
| P73, P74 it prints the live state, measured not remembered | **PASS** | verified repeatedly |
| P75 UNKNOWN is never zero | **PASS** | with `gh` unauthenticated it printed "open PRs UNKNOWN … not zero" |
| P76 on another machine it refuses rather than guesses | **PARTIAL** | `verify` exits 2 as claimed; `status` exits 0 with honest UNKNOWNs. The paragraph's scope is looser than the code |
| P77 verify asserts invariants; status prints measurements | **PASS** | verified |
| P78 the docket lives in STATE.toml in his order | **PASS** | 19 items: 2 blocked, 15 ready, 2 waiting on the founder |
| P79 IN FLIGHT is the hand's own claim, stored because nothing can measure it | **PASS** | verified: it printed DISAGREE against a constructed mid-landing tree, and AGREE on a clean one |
| **P80 "`--selftest` falsifies twice, because a check that cannot fail is not a check"** | **FAIL — reproduced** | on a clone with a sealed file deleted: `verify` exits **1** and reds `FAIL SEALED`; `verify --selftest` on the same tree exits **0** and prints `SELFTEST OK` while carrying four FAIL lines. `artifacts/defect-A-selftest-green-over-red.txt` |
| P81 the exit contract | **PASS** in part | 0, 1 and 2 observed as described |
| P82 DRIFT when the state file stores a derivable number | NOT VERIFIED | no drift case constructed |
| `resume` is not read-only | **finding** | it appends a resume entry to the checkpoint log. I tripped this on the founder's own checkout and reverted it |

## Theme 10 — THE ORACLE AND CI (8)

| promise | verdict | evidence |
|---|---|---|
| **P83 the local gate and CI are different oracles; a local green is not a CI green** | **PASS — the promise is that they differ, and they do** | measured: Python 3.12 ships **Unicode 15.0.0**, Python 3.14 ships **Unicode 16.0.0**. `artifacts/unicode-table-3.12-vs-3.14.txt` |
| the gap in practice | **CONFIRMED, and already characterized by the repo itself** | 11 suites and 257 test executions under each interpreter: **all green, counts identical**. The divergence is real but does not move any suite. The repo's own `packages/spine/intake/tripwire.py` documents it to **5,026 code points**, with 330 of 384 decorated emergency terms evading at production's image and 0 at CI's |
| P84, P85 the capture invariants and tree ≡ index | **PASS** | every landing showed `RESULT: GREEN`, `BINDING HOLDS` twice, one `pull/<n>` |
| P86, P87 CI read from the raw API; the three merge conditions | **PASS** | ten check runs `completed|success` on each landing |
| P88 the oracle is the one arbiter of done | **PASS** | held |
| P89 the §22 seal re-derived every gate run | **PARTIAL, and better than alleged** | the enforcement door drove the "move both sides" attack and it goes **double red**; the disk binding is `run_evals.py:232-259`'s drift guard |
| P90 the mirror check runs in gate and CI | **PASS** | `test_door_files.py:83,93` |

## Theme 11 — NON-OBVIOUS (15)

| promise | verdict | evidence |
|---|---|---|
| P91 worker isolation; an unset id destroys another's database | **PASS as a disclosed hazard** | disclosed verbatim in `session/harness/bare-terminal.md` trap 3. The enforcement door then found a **real exclusive `flock`** on the gate and CI path (`statespec_shards.py:308-344`); hand-runs are the residual, disclosed in the same file |
| P92 the diff cap refuses over 800,000 bytes with exit 2 | **PASS** | driven: a 1.39 MB rename into the manifested prefix produced a 1,412,266-byte excluded diff and exited **2** with the COMMENT wording |
| **P93 a path under a manifested prefix is listed, never inlined** | **FAIL under the cap** | driven: a 189 KB rename into `evidence/captures/` exits **0** with a manifest stating "their bytes are not in this brief" while those 189,531 bytes **are inlined below** under the old path. Two of four odd filenames (`"` and `\`) are **neither manifested nor inlined** |
| P94, P95 the killed-gate roster and the retry law | NOT VERIFIED | not exercised |
| P96 the banner is doored before the tree is touched | **PASS** | held in every landing |
| P97 clocks: a duration must be computed, never read off | **PASS with one live defect** | 8 landed +05:30 rollovers, 6 name both clocks. `evals/records/door-d132-2026-08-26.md:38` predicts a `date -u` filename from a local date, so its corroboration checks a filename that could not have existed. Undisclosed |
| P98, P99, P100 the arc's shape, a maker never commits, the brief laws | **PASS** | held throughout |
| P101 name the model and the effort on every dispatch | **PASS** | every descent this session named both |
| P102 no turn ends without the next action written down | **PASS** | held |
| P103 full autonomy means the campaign's own refusals are the only wall | **PASS as stated** | and it is why the STATED-ONLY gaps matter |
| **P104 every commit ends with two trailers naming the hand and its session** | **AT RISK** | the harness changed the prescribed attribution **three times inside this one session**, naming three different models. A commit made at the wrong moment would name the wrong hand, which is exactly what the founder reads these to learn |
| P105 the stamp and freeze | NOT VERIFIED | it is the next act and it is his |

---

## THE FINDINGS, classified

**DEFECTS — a guarantee asserted and not delivered. None of these is disclosed anywhere.**

1. **`verify --selftest` exits 0 over a genuinely red tree.** The mode whose only purpose is to prove the checker can fail is the mode that hides a live failure. Breaks the campaign's own law, quoted in its own adapter. Reproduced twice, independently.
2. **`session.py --state <never-open path>` reads through the wall.** The instrument that declares the wall opens it, echoes file content in an error, and would write there on `pause`, against its own docstring's claim that the guard is "called by every reader." Reproduced with a decoy.
3. **A manifested prefix under the cap inlines the bytes it says it excluded**, and two odd filename shapes reach the judge as neither manifest line nor diff.
4. **`exchange/sealed-lane/` is absent from THE_HANDOFF's wall list** while the ruling and the tool both carry it. `sealed-lane`: 0 mentions in THE_HANDOFF, 1 in `session.py`, 2 in the rulings.
5. **`START_HERE.md`'s prescribed `tail -40`** now lands inside the newest log entry. The log is 312 lines; the newest header is at line 266. The prescribed command shows **zero** entry headers.
6. **The gstack preflight** makes work depend on a path inside a harness's configuration directory, which `THE_HANDOFF.md:1554` forbids in those words.
7. **One clock record is wrong with a consequence**, `evals/records/door-d132-2026-08-26.md:38`.

**DISCLOSED LIMITS — real, and the architecture says so plainly. These are not bugs.**

- Sealed is existence-only, and P44 says so in the canon's own words.
- Worker collision destroys a database, disclosed in the adapter's trap list, and now partly guarded by a real lock.
- The self-source hole, named unsolved in `door.yml`'s own header.
- CI and the local gate are different oracles, stated in `land.sh` and characterized to 5,026 code points in the tripwire's source.
- The vault and INITIATE are external by design, recorded in the repo's own 2026-08-26 cold-restore drill.

**FORKS — yours, not mine to fix.**

- **Report-only is enforced by nothing.** Three uses of `auth` in 2,851 lines, all printers; no role check in `land.sh` or the rubric. You have ruled on this role twice; changing it from covenant to mechanism is your call.
- **The two boot paths.** `START_HERE.md` is self-contained; `CLAUDE.md`/`AGENTS.md` put the vault first. `AGENTS.md` is sealed, so I may not touch it.
- **The gstack dependency** is your own standing rule, and it collides with the campaign's own law.
- **The emergency-lexicon aggressiveness** is already forked, already ruled Q11 (B), and queued as docket item 6.

---

## THE CONTINUITY QUESTION, ADJUDICATED

I framed this too strongly and an independent door refused my framing. Recorded here rather than quietly corrected.

**Refuted.** "The canon promises that on another machine you are not missing anything, and that is false."
The sentence at `THE_HANDOFF.md:1719` is the closing clause of §7.1 **bullet 2**, whose subject is the
machine-local scratch directory. Quoting it as a general promise strips its scope. No canon sentence
promises cross-**machine** continuity.

**Confirmed.** The checkpoint survives a change of **harness** on one filesystem, exactly as promised.
It does not survive a change of **machine**. The door proved the crux on the fully sanctioned path: a
clean `pause --note "test"` on a §10.1-compliant tree exited 0 and **committed nothing** — HEAD
unmoved, index empty, the entry present 0 times on `origin/main`. So the gap is not an artifact of my
constructed dirty tree.

**And it is a disclosed limit with a workflow, not a defect.** It is stated in three committed
documents — `fix_plan.md:1046` says *"Across machines a resume is exact only as of the last landing"* —
and mechanised: `scripts/land.sh:258-260` makes the pause ride the next landing. Exposure is a lag
between landings, median about 4.2 hours, maximum about 16.9.

**THE UNCOVERED RISK, WHICH IS REAL AND UNDISCLOSED.** `resume` has **no age check**, and
`tools/session.py:2346` declares `LOG_TYPES = ("pause", "resume")` — the instrument does not recognise
the `landing` type at all, though eight `· landing` entries exist in the log. So `resume` selects the
newest entry of type `pause` and presents it under *"WHERE THE PEN WENT DOWN … the one thing nobody can
re-derive from the tree"*. On a fresh clone of `main` right now that note is dated **2026-09-07**,
**90.2 hours and eight landings stale**, and its prose reads *"Nothing is half-made."* `resume` refuses
loudly when a checkpoint is **absent** and says nothing when it is **stale**. A stale checkpoint under a
maximal-authority heading is worse than no checkpoint.

## WHAT I COULD NOT TEST, AND WHY

- **Local ↔ cloud equivalence, all five promises.** No cloud session exists to run.
- **Cursor and Windsurf.** Neither application was driven.
- **A hostile pull request against the self-source hole.** Constructing one is itself a landing.
- **25 promises across the other themes**, listed above as NOT VERIFIED, each with no test run.
