# The integration gap — measured, 2026-09-24

*An investigator's map. Report-only: this file is the whole of the writer's
output; nothing else in the tree was changed. Every number below carries its
definition and its split; where a number invites an interpretation the
interpretation is marked INFERENCE and the competing reading is given beside
it. No policy opinion is offered anywhere in this file.*

## Header

- **Investigator:** independent, report-only (model Claude Fable 5.1; worker id 4416).
- **Question asked by the founder:** why has so much careful work been preserved
  and so little integrated, and where does the ceremony protect people versus
  only cost time.
- **Written:** 2026-09-24 (measurements taken 2026-09-23T21:01Z → see §8 for the
  closing clock).

### Tips (pasted, never asserted)

```
$ git rev-parse --short HEAD
d4cc1e36
$ git rev-parse --short origin/main
187deac9
$ git log --oneline -1
d4cc1e36 exchange: the enabling-only successor of the source12 worker adapter, bound to the audited dispatch11 PASS, with a recorded latency-state launch control
$ date -u
2026-09-23T21:01:23Z
```

Working tree at start carried five untracked paths (all under `evidence/maps/`
and `exchange/`): `evidence/maps/authority-inventory-2026-09-24.md`,
`evidence/maps/integration-order-2026-09-24.md`,
`exchange/inference-whole-pass-2026-09-23/monitoring-wait-source12-v1/ENABLING-REVIEW.md`,
`exchange/inference-whole-pass-2026-09-23/precheck/precheck-monitoring-wait-source12-v1-20260923T203730Z.txt`,
`exchange/journey2-wiring-2026-09-24/`. Committed-tree measurements below are
taken on `HEAD` (`d4cc1e36`) or `origin/main` (`187deac9`) as each section
states; untracked material is counted only where a section says so.

### Walls (held)

Never opened, listed or hashed: `sheets/`, `exchange/founder-lane/`,
`exchange/sealed-lane/`, anything named `*DOSSIER*`, `crucible/ANSWERS*`, any
`.env`, `~/Work/Libration Docs`, `~/Work/libration-campaign/build/`, `~/.codex`.
Every recursive `grep`/`find`/`ls-tree` in this file carries those exclusions;
the byte totals in §3 therefore EXCLUDE the walled paths and say so. No key and
no person-data is printed; authorship is aggregated by GitHub login / commit
author NAME only.

### Method (read-only)

- `git` read commands over `origin/main` and `HEAD` from this worktree.
- `gh pr list --state all --limit 500 --json number,title,state,mergedAt,createdAt,additions,deletions,changedFiles,author,mergeCommit,closedAt`
  — worked read-only; 173 pull requests returned (129 `MERGED`, 44 `CLOSED`).
  Cross-check: first-parent subjects on `origin/main` ending `(#N)` number 128,
  and the tip `187deac9` is PR #174 merged without the suffix (its title matches
  `gh`'s #174 exactly), so both sources name the same 129 merged set.
- Reading files under the non-walled tree.
- Stdlib `python3` for tallies (scripts kept in the session scratchpad, not in
  the tree; each tally's definition is stated where the number appears).
- Nothing executed beyond that; no product imports; no oracle run.

### Definitions used throughout

- **product code** — any path under `packages/`, `db/` or `web/` on the branch
  being measured. This is the brief's definition; §3 lists what it excludes.
- **checker/gate** — any path under `evals/`, `scripts/`, `.github/` or `tools/`.
- **records** — any path under `exchange/`, `evidence/` or `session/`, or a
  `*.md` file at the repository root.
- **other** — every remaining path (named where it occurs).
- **class of a landing** — the set of the classes above that its first-parent
  diff touches: `product` / `checker` / `records` when exactly one is touched;
  `mixed(<classes>)` otherwise.
- **landing** — one first-parent commit on `origin/main`: a merged pull request
  (subject ending `(#N)`, or #174 by title) or a direct push (no PR).
- **ISO week** — `date.isocalendar()` of the merge timestamp in UTC (`gh`
  `mergedAt`; for direct pushes the committer date converted to UTC).
- **packet** — one directory directly under `exchange/` whose name ends in a
  date `2026-09-14` or later, or a top-level `exchange/` file so dated.
- **review/door file** — a file whose NAME matches, case-insensitively, any of
  `*REVIEW*`, `reviewer-*`, `*DOOR*`, `*AUDIT*`, `*OUTCOME*` (the brief's
  pattern; §5 widens it and says by how much).
- **verdict line** — defined in §2/§5 with the exact regex.

---

## 1. Landing throughput over time

**Population.** Every first-parent commit on `origin/main` (`187deac9`) whose
committer date, converted to UTC, is on or after 2026-07-31 (the build's opening,
D-076): **645 landings = 129 merged pull requests + 516 direct pushes.** The
repository has no merge commits (`git rev-list --merges --first-parent origin/main`
prints nothing): every PR is squash-merged, so one landing = one commit. Direct
pushes end with #3 ("EVERY LANDING IS A PULL REQUEST NOW — the push to main is
gone", merged 2026-08-19T17:45Z); eight direct pushes remain in W34 because they
precede it. PR timestamps are `gh`'s `mergedAt`; direct-push timestamps are the
committer date in UTC. Additions/deletions are `git diff --numstat <sha>^ <sha>`
summed per file class (binary files count 0 lines), so a mixed landing's lines
are split by class exactly, not by the PR's total.

| ISO week (UTC) | PR merges | direct | landings by class (PR + direct) | added/deleted lines by class |
|---|---:|---:|---|---|
| 2026-W31 (Jul 27–Aug 2) | 0 | 147 | records 48 · product 44 · mixed(product+records) 48 · mixed(checker+product+records) 4 · mixed(checker+records) 3 | product +25,035/−2,340 · records +5,905/−2,383 · checker +69/−27 · other +71/−1 |
| 2026-W32 (Aug 3–9) | 0 | 270 | records 108 · mixed(product+records) 100 · product 48 · other 14 | product +43,085/−3,741 · records +9,210/−1,213 · other +4,322/−0 |
| 2026-W33 (Aug 10–16) | 0 | 91 | mixed(product+records) 42 · product 24 · records 20 · mixed(checker+product+records) 4 · mixed(checker+records) 1 | product +53,273/−3,014 · records +7,500/−697 · checker +576/−70 · other +1,383/−126 |
| 2026-W34 (Aug 17–23) | 28 | 8 | PR: mixed(product+records) 11 · mixed(checker+product+records) 7 · records 5 · product 2 · mixed(checker+records) 2 · mixed(checker+product) 1; direct: product 2 · mixed(product+records) 2 · mixed(checker+product+records) 2 · mixed(checker+product) 1 · records 1 | product +18,449/−1,301 · checker +1,794/−59 · records +3,344/−52 · other +1,309/−10 |
| 2026-W35 (Aug 24–30) | 42 | 0 | mixed(checker+product+records) 32 · mixed(checker+records) 5 · records 3 · checker 2 | product +22,587/−1,216 · checker +14,778/−513 · records +3,392/−19 · other +15,683/−132 |
| 2026-W36 (Aug 31–Sep 6) | 34 | 0 | records 15 · mixed(product+records) 6 · product 5 · mixed(checker+product+records) 4 · mixed(checker+records) 4 | records +69,408/−998 · checker +21,851/−7 · product +10,464/−783 · other +7,802/−212 |
| 2026-W37 (Sep 7–13) | 23 | 0 | records 13 · mixed(checker+product+records) 7 · mixed(checker+records) 1 · mixed(product+records) 1 · other 1 | records +111,266/−223 · product +2,714/−105 · checker +1,943/−167 · other +63/−43 |
| 2026-W38 (Sep 14–20) | 1 | 0 | records 1 (#171, the rulings record) | records +825/−0 |
| 2026-W39 (Sep 21–27, to 09-24) | 1 | 0 | mixed(checker+product+records) 1 (#174, restraint) | product +2,045/−5 · checker +1,745/−32 · records +607/−19 |

Split check: PRs 28+42+34+23+1+1 = 129; direct 147+270+91+8 = 516; 129+516 = 645.
Landings by class over the whole period: records 214 · mixed(product+records) 210 ·
product 125 · mixed(checker+product+records) 61 · mixed(checker+records) 16 ·
other 15 · checker 2 · mixed(checker+product) 2 (sum 645). The `other` class,
non-walled members: `design/` (42 file-touches), `crucible/` (33), `infra/` (15),
`verifier/` (9), `research/` (6), root non-md files and harness dotfiles (≤2 each);
50 file-touches fell on walled paths and are counted, not named.

**Product code, by the brief's definition (any path under `packages/`, `db/`,
`web/`):**

- 399 landings touched product paths: 322 direct pushes and **77 merged PRs**.
- **The last merge that changed product code under the brief's definition is
  #174, `187deac9`, merged 2026-09-23T19:26:19Z** — and its three product files
  are all test modules: `packages/spine/tests/test_check_landing.py`,
  `test_landing_control.py`, `test_session_tool.py` (product +2,045/−5).
- **The last merge that changed a NON-TEST product file is #94, `14523827`,
  merged 2026-09-02T07:16Z** (`packages/spine/notify/send.py`; "arc 5b of the
  back half"). Definition of test file: path containing `/tests/` or
  `__tests__/`, or basename `test_*.py`, `*.test.*`, `*.spec.*`. Between #94 and
  #174, **14 merged PRs are product-class and every one touched only files under
  `packages/spine/tests/`** — #104, #107, #114, #159 (`test_crucible_boot.py`),
  #124 (`test_fictional_register.py`), #136 (`test_adapter_sources.py`,
  `test_door_files.py`, `test_session_tool.py`), #140, #143, #144, #146, #148
  (`test_door_verdict.py`), #147, #162 (`test_session_tool.py`), #174. These are
  the campaign's own instrument witnesses, not the platform.
- By product root, last non-test change on `main`: `db/` — #66, 2026-08-29T12:36Z;
  `web/` — #70, 2026-08-30T03:57Z; `packages/` — #94, 2026-09-02T07:16Z.
  So as of 2026-09-24 the platform's non-test code on `main` is **22 days old**
  (`packages/`), **25 days** (`web/`), **26 days** (`db/`).

**Merged vs closed.** `gh pr list --state all` returns 173 PRs: **129 MERGED, 44
CLOSED without merge** (numbers 2, 71, 95, 96, 98, 99, 100, 103, 105, 106, 108,
109, 110, 111, 112, 117, 119, 120, 121, 122, 123, 125, 126, 127, 128, 129, 130,
131, 132, 133, 134, 135, 137, 139, 157, 158, 160, 161, 165, 168, 169, 170, 172,
173). Closed by ISO week of `closedAt`: W34 1 · W35 1 · **W36 30** · W37 7 ·
W38 4 · W39 1. **32 of the 44 closed PRs carry a title that a later MERGED PR
carries character-for-character** — the closed one was refused and the same
landing re-opened; the other 12 titles never merged. All 173 PRs were opened by
one GitHub login; per-lineage attribution is in the commit trailers, not here.

*INFERENCE (competing readings stated).* The class mix moves from
product-dominant (W31–W35: product lines exceed records lines in every week) to
records-dominant (W36–W38: records +181,499 lines against product +13,178, and
W37's product lines are all test witnesses). Reading A: the platform's making
moved off `main` into `exchange/` packets from 2026-09-14 (see §2), so `main`
stopped seeing it. Reading B: the campaign's work itself changed from platform
code to ceremony code and records (the door, the checker, the rulings) — W36–W37's
"product" lines are instrument tests. Both are true of the data; which one the
founder counts as "integration" is his call, not a measurement.

---

## 2. The preserved pile

**Population.** Every blob on `HEAD` (`d4cc1e36`) under an `exchange/` entry
whose name ends in a date 2026-09-14 or later: **157 entries = 152 packet
directories + 5 top-level files** (`BUILDOUT-CONTINUATION-2026-09-15.md`,
`CMMS-REFERENCE-QUALIFICATION-2026-09-14.md`, `FOUNDER-DECISIONS-2026-09-24.md`,
`INTEGRATION-AUTHORITY-REVIEW-2026-09-19.md`,
`untimed-confirmation-ratification-request-2026-09-14.json`; `FORK_Q13_2026-09-24.md`
has no date suffix in the matching position and is counted with X-3 below, not
here). By name date: 09-14: 43 · 09-15: 81 · 09-19: 24 · 09-20: 4 · 09-23: 3 ·
09-24: 2. The index `evidence/maps/workstreams-2026-09-24.md` names 156 + the
Q13 fork; the difference is `FOUNDER-DECISIONS-2026-09-24.md` (new since that
map) and `living-loop-runtime-restoration-2026-09-24/` (untracked when that map
was written, committed now). The working tree adds **9 untracked files, 119,032
bytes** (`git status --porcelain --untracked-files=all`), not counted below.

**Size: 24,551 files, 465,497,903 bytes** (git blob sizes, `git ls-tree -r -l HEAD`).
Split into mutually exclusive buckets, assigned in this order per file:

| bucket | definition | files | bytes | share |
|---|---|---:|---:|---:|
| product candidate — code | path has a `packages`/`db`/`web` directory component AND (a `candidate*` component, or `files/` immediately before the product root) AND no `reviewer-*`/`reconstruct*` component; not a test file | 1,517 | 30,723,337 | 6.6% |
| product candidate — tests | same, test file (definition in §1) | 1,136 | 19,343,647 | 4.2% |
| patches touching product paths | `*.patch`/`*.diff`/`*.rej` whose `+++` headers name a `packages/`, `db/` or `web/` path | 240 | 36,202,092 | 7.8% |
| **product candidate bytes, total** | the three rows above | **2,893** | **86,269,076** | **18.5%** |
| reviewer reconstruction copies of product trees — code | product component AND a `reviewer-*`/`reconstruct*` component | 4,211 | 87,166,388 | 18.7% |
| reviewer reconstruction copies — tests | same, test file | 4,245 | 85,505,748 | 18.4% |
| environment copies (baseline/snapshot/runtime/inputs/base/repo/overlays) — code | product component, neither candidate nor reviewer | 1,879 | 23,285,544 | 5.0% |
| environment copies — tests | same, test file | 954 | 12,611,161 | 2.7% |
| packet-level tests | `tests/` component or `test_*.py`, outside any product tree | 739 | 14,975,704 | 3.2% |
| packet tooling (`.py` runners, drivers, generators) | remaining `.py` | 1,437 | 19,109,491 | 4.1% |
| review/door/report markdown | `.md` whose name matches `REVIEW|reviewer-|DOOR|AUDIT|OUTCOME`, or any `.md` under a `reviewer-*/` directory | 611 | 4,445,314 | 0.96% |
| other markdown (README, EVIDENCE, CHANGES, plans) | remaining `.md` | 725 | 5,275,228 | 1.1% |
| hash-pin manifests (JSON) | name matches `*manifest*.json`, `BINDINGS*.json`, `SELECTION*.json`, `STATIC.json`, outside product copies | 605 | 13,032,636 | 2.8% |
| other JSON (results, inputs, captures) | remaining `.json` | 3,152 | 88,319,673 | 19.0% |
| logs and captures | `.txt`, `.log`, `.stderr`, `.jsonl` | 2,008 | 16,335,576 | 3.5% |
| patches not touching product paths | remaining `.patch`/`.diff`/`.rej` | 445 | 2,853,789 | 0.6% |
| everything else (`.gz`, `.sh`, `.yml`, no extension, …) | remainder | 647 | 6,312,575 | 1.4% |
| **total** | | **24,551** | **465,497,903** | 100% |

Sum check by script: 465,497,903. By name alone (any location, including inside
product copies) the hash-pin files number **650, 13,148,190 bytes**; the 45 extra
sit inside reviewer/candidate trees. `.tsx` is the single largest extension by
count (6,672 files, 97,996,029 bytes) — almost entirely repeated copies of
`web/src/` — and `.py` the largest by bytes (4,940 files, 147,897,295 bytes).

*INFERENCE.* Product candidate bytes are 18.5% of the pile; reviewer
reconstruction copies of the SAME product trees are 37.1%. The packet format
copies the tree once per reviewer per version (patterns such as
`vN/reviewer-two/reconstruct-candidate/web/…`), which is where most of the 465 MB
comes from. Competing reading: those copies are the mechanism that makes each
review's bytes independently verifiable (the hash pins bind them), so their size
is the price of the "bytes verified are the bytes committed" law (§3.2 of
`exchange/THE_HANDOFF.md`), not waste. Both are descriptions; neither is a
verdict.

**Review/door files, verdicts, generations, and presence on `main` — per packet.**
Only the **70 packets that carry product-candidate bytes** are tabled (the other
87 entries are documents, run records, reviewer copies and tooling; their
verdict files are in the totals below). Columns: `cand` = product candidate
bytes (the three product rows above); `gens` = number of distinct version-bearing
directory names in the packet (regex `^(?:[a-z0-9-]*-)?v\d+$|^candidate\d+$`,
any depth; e.g. `v2`, `candidate03`, `rehearsal-v2`, `client-v2`); verdict files
`A/R/I/N` = review files (widened set, §5) whose LAST verdict line is
approve / refuse / indeterminate / none; `on main same/differs/absent` = for
each candidate product file, whether the blob at the same product path on
`origin/main` is identical / different / missing.

| packet | cand bytes | gens | verdict files A/R/I/N | on main same/differs/absent |
|---|---:|---:|---|---|
| approval-refusal-wording-2026-09-14 | 5,141 | 0 | 1/0/0/1 | 0/0/0 (patch only) |
| case-read-focus-2026-09-15 | 1,709,582 | 0 | 0/0/0/14 | 4/17/40 |
| confession-origin-owner-composition-2026-09-19 | 36,436 | 0 | 0/0/0/3 | 0/0/0 (patches) |
| console-read-composition-2026-09-15 | 1,716,709 | 0 | 0/0/0/0 | 4/17/42 |
| console-read-failure-2026-09-15 | 1,685,055 | 0 | 1/0/0/12 | 4/17/42 |
| console-row-validation-2026-09-15 | 1,745,909 | 0 | 0/0/0/0 | 4/17/46 |
| console-server-composition-2026-09-15 | 7,523,092 | 3 | 1/0/0/14 | 0/84/78 |
| console-tenant-units-integration-2026-09-15 | 326,062 | 0 | 0/0/0/5 | 0/1/0 |
| correction-audience-anchor-2026-09-15 | 1,025,759 | 0 | 0/0/0/10 | 0/4/4 |
| correction-issuance-workflow-2026-09-15 | 218,030 | 1 | 0/3/0/6 | 0/0/13 |
| correction-staging-receipt-2026-09-15 | 765,736 | 0 | 0/0/0/11 | 0/1/1 |
| delivery-failure-honesty-2026-09-15 | 3,434,615 | 1 | 1/1/0/19 | 9/35/82 |
| dispatch-recovery-implementation-2026-09-15 | 8,787,668 | 6 | 0/4/0/25 | 0/53/27 |
| dispatch-session-integration-2026-09-15 | 38,345 | 0 | 0/0/0/2 | 0/0/0 (patches) |
| dispatch-tenant-unit-2026-09-15 | 412,623 | 3 | 0/0/0/24 | 0/3/2 |
| freeze-tenant-unit-2026-09-15 | 226,321 | 1 | 0/0/0/9 | 0/2/2 |
| holds-freeze-integration-2026-09-15 | 189,136 | 0 | 0/0/0/3 | 0/1/0 |
| holds-tenant-unit-2026-09-15 | 390,738 | 4 | 0/0/0/10 | 0/2/6 |
| member-appeal-workflow-2026-09-15 | 194,586 | 8 | 7/0/0/129 | 0/8/1 |
| member-http-integration-2026-09-15 | 39,689 | 1 | 0/0/0/0 | 0/3/7 |
| member-native-rehearsal-2026-09-15 | 38,551 | 0 | 0/0/0/1 | 0/0/0 (patches) |
| member-own-record-foundation-2026-09-15 | 146,173 | 3 | 3/1/0/5 | 0/0/3 |
| member-record-host-preparation-2026-09-15 | 263,116 | 4 | 0/0/0/2 | 0/8/36 |
| member-record-http-integration-2026-09-15 | 41,199 | 1 | 0/0/0/0 | 0/2/7 |
| member-record-native-preparation-2026-09-15 | 2,329 | 0 | 0/0/0/1 | 0/0/0 (patch) |
| member-record-ui-http-integration-2026-09-15 | 205,359 | 2 | 0/0/0/2 | 0/6/26 |
| member-report-binding-2026-09-15 | 1,203,838 | 3 | 0/0/0/4 | 0/23/22 |
| member-report-layout-cure-2026-09-15 | 1,180,470 | 5 | 0/2/0/6 | 18/45/156 |
| member-return-focus-cure-2026-09-15 | 271,051 | 3 | 0/1/0/5 | 0/9/39 |
| member-session-foundation-2026-09-15 | 194,471 | 8 | 1/2/0/4 | 0/7/33 |
| member-signin-focus-cure-2026-09-15 | 162,394 | 1 | 0/0/0/2 | 2/5/23 |
| member-system-proof-preparation-2026-09-15 | 49,112 | 1 | 0/0/0/5 | 6/3/0 |
| member-system-proof-worker-2026-09-15 | 3,589 | 1 | 0/0/0/3 | 0/0/0 (patch) |
| migration-numbering-successor-2026-09-15 | 98,798 | 0 | 0/0/0/0 | 0/0/7 |
| migration-release-cure-2026-09-14 | 333,192 | 3 | 3/8/0/21 | 0/0/2 |
| overflow-error-classification-2026-09-15 | 171,782 | 2 | 1/0/0/12 | 0/1/3 |
| quarantine-proposed-reason-2026-09-15 | 1,841,361 | 0 | 0/0/0/9 | 4/16/50 |
| quarantine-review-binding-2026-09-15 | 6,671,356 | 4 | 0/0/0/25 | 14/58/151 |
| quarantine-row-composition-2026-09-15 | 1,910,156 | 0 | 1/1/0/22 | 4/17/50 |
| quarantine-row-composition-v2-2026-09-15 | 1,946,626 | 0 | 0/0/0/0 | 4/17/51 |
| quarantine-tenant-unit-2026-09-15 | 175,939 | 1 | 0/0/0/0 | 0/1/1 |
| r3-intake-client-2026-09-15 | 273,504 | 6 | 3/1/0/19 | 0/15/20 |
| r3-intake-engagement-2026-09-15 | 3,481,094 | 0 | 0/0/0/0 | 0/57/24 |
| r3-intake-engagement-review-one-2026-09-15 | 13,171 | 0 | 0/0/0/4 | 0/0/0 (patch) |
| r3-intake-engagement-review-two-2026-09-15 | 136,171 | 0 | 0/0/0/0 | 0/0/0 (patches) |
| r3-receipt-engagement-2026-09-15 | 1,897,818 | 1 | 0/0/0/17 | 0/5/15 |
| r6-console-session-propagation-2026-09-14 | 2,695,021 | 1 | 0/0/0/31 | 10/28/47 |
| r6-contact-attempt-retention-2026-09-14 | 447,343 | 0 | 1/0/0/5 | 3/3/3 |
| r6-dispatch-client-2026-09-14 | 2,190,962 | 8 | 4/4/0/18 | 8/32/28 |
| r6-dispatch-server-2026-09-14 | 762,094 | 0 | 2/0/0/4 | 0/6/4 |
| r6-freeze-client-2026-09-14 | 2,093,773 | 2 | 1/0/0/24 | 30/15/28 |
| r6-freeze-review-binding-2026-09-14 | 3,597,930 | 3 | 2/1/0/16 | 0/27/21 |
| r6-holds-client-2026-09-14 | 4,644,423 | 2 | 0/3/0/60 | 23/40/108 |
| r6-holds-review-binding-2026-09-14 | 870,021 | 0 | 0/1/0/8 | 0/6/2 |
| r6-last-inch-binding-2026-09-14 | 494,406 | 0 | 1/0/0/2 | 0/5/2 |
| r6-native-confirmation-2026-09-14 | 1,456,760 | 3 | 2/0/0/3 | 18/39/18 |
| r6-notice-client-2026-09-14 | 1,514,775 | 6 | 1/2/0/11 | 12/6/16 |
| r6-notice-review-binding-2026-09-14 | 1,096,015 | 0 | 2/0/0/5 | 0/11/7 |
| r6-response-integrity-2026-09-14 | 530,887 | 0 | 1/0/0/6 | 3/5/6 |
| r6-session-recovery-focus-2026-09-15 | 3,056,464 | 1 | 0/0/0/33 | 10/28/73 |
| report-origin-access-foundation-2026-09-15 | 523,633 | 2 | 0/1/0/14 | 0/2/11 |
| report-text-boundary-2026-09-15 | 74,807 | 0 | 1/0/0/2 | 0/1/0 |
| restore-reach-tenant-unit-2026-09-15 | 473,011 | 2 | 1/1/0/11 | 0/3/3 |
| session-claim-uuid-cure-2026-09-15 | 70,084 | 1 | 0/0/0/6 | 0/1/1 |
| suppression-cause-preparation-2026-09-15 | 2,931,641 | 2 | 0/2/0/30 | 12/43/55 |
| tenant-session-integration-2026-09-15 | 932,361 | 4 | 0/0/0/23 | 0/6/15 |
| tenant-transaction-foundation-2026-09-15 | 36,019 | 2 | 0/0/0/0 | 0/1/1 |
| tenant-transaction-gate-coverage-2026-09-15 | 44,276 | 1 | 0/0/0/0 | 0/0/1 |
| terminal-hold-invariants-2026-09-15 | 1,933,785 | 1 | 1/0/0/20 | 3/5/8 |
| wording-enactment-2026-09-14 | 614,733 | 2 | 1/2/0/35 | 0/1/0 |

The 26 `inference-*`, `understanding-pass-*`, `ratification-*`, `card-context-*`,
`intake-api-source-owner-*`, `oidc-expiry-*` and `*-runtime-*` packets (families
M-1…M-7, F-2, F-4, F-5 of the workstream map) carry their product bytes as
whole-tree `files/` copies under version directories and as rehearsal
selections; by this table's definition those copies are counted in the
"environment copies" and reviewer rows, not as candidates. Their verdict files
are in the totals below and their status is in §6.

**Totals over all 157 entries.**

- Review/door files, strict brief pattern (name matches `*REVIEW*`, `reviewer-*`,
  `*DOOR*`, `*AUDIT*`, `*OUTCOME*`), any extension: **3,975** (the pattern also
  catches `OUTCOME-run01.json`, `review-manifest.json` and similar run outputs);
  restricted to `.md`/`.txt` prose: **1,228 in the widened set** (adds `*VERDICT*`,
  `*LENS*`, `*REPORT*`, `*EXAM*`, `*ADJUDICATION*` and any `.md` under a
  `reviewer-*/` directory), of which **636 match the strict pattern**.
- **Verdicts (widened prose set, 1,228 files): final verdict approve 69 ·
  refuse 48 · none 1,111.** "Verdict line" is defined in §5; "final" = the last
  such line in the file, because these reviews append cure rounds below the
  original verdict. Per-packet profile: 107 entries have no verdict-bearing
  file at all by this regex (their status lives in README/EVIDENCE prose and in
  the 3,975 outcome files); 25 have approvals only; 14 have both a refusal and an
  approval; 11 have refusals only.
- **Successor generations: 68 of 157 entries have at least one version-bearing
  directory; 225 distinct version directories in all.** Largest:
  `inference-whole-pass-2026-09-23` (40: `candidate01…12`, `rehearsal-v1…`,
  `regression-rehearsal-v4…v8`, `whole-rehearsal-v3…v6`, …),
  `inference-attention-2026-09-23` (12), `member-appeal-workflow-2026-09-15` (8),
  `member-session-foundation-2026-09-15` (8), `r6-dispatch-client-2026-09-14` (8).
- **Is ANY product byte of any packet on `origin/main`? No — for every packet.**
  Proof, mechanical: (1) `git log --name-only origin/main --since=2026-09-14 --
  packages db web` lists exactly three paths, all from #174:
  `packages/spine/tests/test_check_landing.py`, `test_landing_control.py`,
  `test_session_tool.py`; (2) no file in any dated packet has a blob equal to any
  of those three; (3) therefore the 209 candidate files whose blob equals `main`
  ("same" column) are unchanged baseline copies — their `main` paths were last
  changed before the packet existed — and the 874 "differs" + 1,570 "absent"
  files are the packets' actual deltas, none of which `main` holds. The one
  item the workstream map calls `integrated`, the approval-integrity cure
  (G-1: `packages/spine/approval_lock.py`, `packages/spine/notify/approval_review.py`,
  `db/migrations/0125_the_review_opening_stays_private.sql` and their tests), is
  on this branch's tracked tree (1 commit on `HEAD` for `approval_lock.py`) and
  **has 0 commits on `origin/main`** for any of those paths.

---

## 3. The ratio

**"Product" here means exactly:** any blob whose path begins `packages/`, `db/`
or `web/` on the branch measured; "product non-test" excludes test files by the
§1 definition. Walled paths are excluded from every figure (43 files, 773,542
bytes on both branches, not itemised). Sizes are git blob sizes from
`git ls-tree -r -l`.

### 3a. Inside the preserved packets (HEAD, dated 2026-09-14+, from §2)

| quantity | bytes |
|---|---:|
| product candidate bytes (candidate code + candidate tests + product patches) | 86,269,076 |
| review/door/report markdown (strict name pattern) | 4,445,314 |
| all markdown in the packets | 9,720,542 |
| all verification artefacts: reviewer tree copies 172,672,136 + hash-pin JSON 13,032,636 + other JSON 88,319,673 + logs/captures 16,335,576 + review markdown 4,445,314 | 294,805,335 |

- product candidate : review markdown = **19.4 : 1** (by bytes; 1 byte of
  review prose per 19 of candidate code).
- product candidate : all markdown = 8.9 : 1.
- product candidate : all verification artefacts = **1 : 3.42**.

*INFERENCE.* By prose alone the reviews are small; by artefacts the verification
apparatus is 3.4× the code it verifies, and 59% of that apparatus is
reviewer-side copies of the product tree. Competing reading: bytes are a poor
proxy for effort — a 30 KB review of a 2 MB tree copy took longer to write than
the copy took to make.

### 3b. On `origin/main` (`187deac9`)

| class | files | bytes | of which |
|---|---:|---:|---|
| product (`packages/` + `db/` + `web/`) | 388 | 8,946,254 | `packages/` 7,321,566 (228 files) · `db/` 945,354 (124) · `web/` 679,334 (36) |
| — product tests | — | 5,618,263 | `packages/spine/tests` 5,375,143 · `web` tests 243,120 = **62.8% of product bytes** |
| — product non-test | — | 3,327,991 | `packages/` 1,946,423 · `db/` 945,354 · `web/` 436,214 |
| checker/gate (`evals/` + `scripts/` + `.github/` + `tools/`) | 142 | 3,027,951 | `evals/` 2,705,995 (135) · `tools/` 252,935 (3) · `.github/` 36,093 (3) · `scripts/` 32,928 (1) |
| records: `exchange/` + `evidence/` + `session/` | 454 | 13,927,095 | `evidence/` 12,443,323 (386) · `exchange/` 1,304,701 (57) · `session/` 179,071 (11) |
| records: root `*.md` (canon, ledger, door) | 25 | 2,911,904 | `fix_plan.md` and the constitution/canon files |
| other (`crucible/`, `design/`, `research/`, `infra/`, `verifier/`, harness dotfiles, root non-md) | 59 | 1,462,632 | |

- records (`exchange/`+`evidence/`+`session/`) : product = **1.56 : 1**; : product non-test = **4.18 : 1**.
- records including root markdown : product = 1.88 : 1.
- The non-test platform on `main` is **3.33 MB** in a repository whose non-walled tree is 30.3 MB.

### 3c. On `HEAD` (`d4cc1e36`, this work branch)

product 8,892,684 bytes (392 files) vs records 482,891,626 bytes (25,091 files;
`exchange/` alone 466,762,475 in 24,606 files) = **1 : 54.3**. HEAD's product is
53,570 bytes smaller than `main`'s because HEAD branched at `eb18e296`
(2026-09-13) and lacks #171/#174, while carrying the G-1 cure.

---

## 4. Time-to-land

### 4a. Product-class PRs that merged (77)

**Population:** the 77 merged PRs in §1 whose diff touched `packages/`, `db/` or
`web/`. **Measure:** `mergedAt` minus the earliest `authoredDate` among the PR's
commits (`gh pr view N --json commits`; 72 PRs have one commit, 5 have two).

- min **0.15 h**, median **0.21 h (12.6 min)**, mean 1.41 h, max 49.4 h.
- distribution: under 1 h: **71** · 1–6 h: 4 · 1–3 days: 2 (#114 49.4 h, #30 32.1 h).
- by half-month of merge: Aug 16–31: 55 PRs, median 0.2 h · Sep 1–15: 21 PRs,
  median 0.4 h · Sep 16–30: 1 PR (#174), 1.3 h.

**What this number is and is not.** The ceremony's window stages the tree and
commits at the END of the work, the gate runs (528–704 s for a healthy run per
`evidence/captures/README.md`), and the same run opens the PR. So this measures
gate → CI → merge, the ceremony's tail, and says nothing about the making, which
git does not see. The only record of making time is the campaign's own logs
(§7b: the restraint landing, #174, ran from its ruling on 2026-09-12 to merge on
2026-09-23 — 11 days and at least 45 maker deltas).

**Review/door artefacts per product PR** (three counts, each defined):

- `evidence/doors/` paths named in the merge commit message: 71 PRs name none,
  5 name one, 1 (#143) names two.
- door files under `evidence/doors/` whose TEXT cites the PR (`#N`, `pull/N` or
  `PR N`): **17 PRs have at least one** (1 file: 3 PRs · 2: 2 · 3: 3 · 4: 1 ·
  6: 1 · 7: 2 · 8: 3 · 9: 1 · 14: 1); 60 have none.
- gate captures under `evidence/captures/` containing `pull/N` (the README's
  own recipe for "which PR this run opened"): **17 PRs, one capture each**; 60 none.
- The two sets of 17 are NOT the same set: door-cited = #1, #3, #4, #7, #41,
  #82, #94, #104, #114, #124, #136, #140, #143, #144, #146, #147, #148;
  capture-cited = #82, #84, #86, #88, #90, #92, #94, #104, #107, #124, #136,
  #140, #143, #144, #146, #147, #148; 11 in both, 23 in the union, merged
  2026-08-19T17:16Z → 2026-09-10T23:04Z. The door files that cite #1–#41 were
  all written after 2026-09-05 and mention those PRs retrospectively (the
  `evidence/doors/` directory itself lands with #124 on 2026-09-06). Door and
  capture evidence enters the repository only from the founder's ruling 3 of
  2026-09-05, so the 54 product PRs cited by neither are not evidence of no
  door — they are evidence that the door reports of that era lived outside
  version control (`START_HERE.md`, "Where the evidence is"). *(This paragraph
  was corrected during writing; §8 records the error.)*

### 4b. The 2026-09-14+ packets that never landed (157)

- **Age by the date in the packet's name, to 2026-09-24:** min 0, **median 9,
  max 10 days** (43 entries dated 09-14, 81 dated 09-15).
- **Age by first `git log --diff-filter=A` on HEAD:** 155 entries were first
  committed on 2026-09-23 and 2 on 2026-09-24 — 0 days — because the whole pile
  entered git in the checkpoint's snapshot commits (`eed41a66`, `303018d2`,
  `dab1b29a`; `exchange/checkpoint-2026-09-23/HANDOFF.md`). Git therefore
  cannot date the work; the name date is the honest age, and the work branch
  `codex/approval-review-regression` carried it untracked for up to nine days.
- **Approval state** (from §2's verdict tally, plus the workstream map's own
  vocabulary): 0 landed on `main`; 1 `integrated` on a branch (G-1, oracle RED);
  25 entries with approvals only; 14 with a refusal AND a later approval; 11
  with refusals only; 107 with no verdict-bearing prose file by the §5 regex
  (their evidence is in README/EVIDENCE prose and 3,975 outcome/manifest files).
  Lanes the record itself calls refused or stopped: A-4 (R3 intake, "STOPPED
  lane"), C-1 ("full dispatch REFUSED"), C-4's tenant unit ("not ready"),
  M-4's candidates 01–03 and regression-v6, M-5's candidate01 and the first
  publication-recovery preparation, F-3's release-cure v3 ("refused" after
  acceptance).

---

## 5. Where the ceremony caught something

### 5a. The file set

- **Strict set (the brief's pattern):** `.md`/`.txt` files under non-walled
  `exchange/` and `evidence/doors/` whose basename matches
  `REVIEW | ^reviewer- | DOOR | AUDIT | OUTCOME` (case-insensitive):
  **738 files = 636 under `exchange/` + 102 under `evidence/doors/`.**
- **Widened set (used for every tally below):** adds basenames matching
  `VERDICT | LENS | REPORT | EXAM | ADJUDICATION` and any `.md` under a
  `reviewer-*/` directory: **1,335 files = 1,228 in dated packets + 1 elsewhere
  in `exchange/` + 106 in `evidence/doors/`.** The widening is needed because
  most packet reviewers write `reviewer-one/REPORT.md`, which the strict pattern
  misses.

### 5b. Verdicts

**Verdict line, defined.** A line counts if EITHER (i) after stripping leading
`#`, `*`, `_`, backticks, `>` and spaces it begins with `verdict`, `final
verdict`, `bounded verdict`, `disposition`, `decision`, `result` or `outcome`
(case-insensitive) and the rest of the line contains a class token; OR (ii) the
whole line, stripped of markdown decoration, is one class token optionally
followed by a dash/colon and one more token (`REFUSED — DO NOT LAND`,
`NOT SAFE TO LAND`, `CODE SAFE`, `COMMENT DOOR: CLEAN`). Class tokens —
refuse: `REFUSED|REFUSE|REFUTED|NOT SAFE( TO LAND)?|UNSAFE|DO NOT LAND|FAIL(ED)?|RED|BANNER REFUSED|SCRIPTS REFUSED|NOT READY|NOT ACCEPTED|FINDINGS STAND`;
indeterminate: `PARTIAL|COULD NOT VERIFY|FLAGGED|COULD NOT JUDGE|INCONCLUSIVE`;
approve: `APPROVED|APPROVE|ACCEPTED|ACCEPT|SAFE TO LAND|BANNER SAFE|CODE SAFE|SCRIPTS SAFE|RECORDS SAFE|CLEAN|VERIFIED|PASS CONFIRMED|PASSED|PASS|GREEN|SAFE`.
A refuse token on a line outranks an approve token (`NOT SAFE TO LAND` is a
refusal). A file's FINAL verdict is its last verdict line, because cure rounds
are appended below the original verdict in these files.

| population | verdict LINES approve / refuse / indeterminate | FILES by final verdict approve / refuse / indeterminate / none |
|---|---|---|
| widened set, all 1,335 | **221 / 151 / 10** | **123 / 64 / 1 / 1,147** |
| — `exchange/` dated packets (1,228) | — | 69 / 48 / 0 / 1,111 |
| — `evidence/doors/` (106) | — | 54 / 16 / 1 / 35 |

`evidence/doors/` by kind (files by final verdict, approve / refuse / indet. / none):
banner doors 20 / 3 / 0 / 2 · records doors 15 / 5 / 1 / 0 · code doors 9 / 1 ·
scripts doors 8 / 0 · freeze-remainder doors 0 / 4 · arch doors 0 / 1 / 0 / 2 ·
cold exams 0 / 1 / 0 / 1 · door-manifest 1 / 0 · `approval-review-design-2026-09-14.md` 1 none · other, including the two
`approval-review-2026-09-14/` code reviews, 1 / 1 / 0 / 27. **A file-level "final" hides the rounds:**
`evidence/doors/banner-door-evidence.md` alone carries 8 `BANNER REFUSED`
verdict lines and one voided `BANNER SAFE` before its final `BANNER SAFE`
(`exchange/THE_HANDOFF.md` §3.14 drives both counts).

### 5c. Findings by severity

**Header regex, defined.** A finding header is a line that, after at most 12
leading characters of list/heading markers (`-`, `*`, `+`, `#`, `>`, digits,
`.`, `)`), optionally bold/bracket, optionally a finding label (`F\d+`,
`Finding \d+`, `X-\d+`) and a separator, begins with `P0`…`P3` followed by a
separator (`:`, `—`, `–`, `-`, `.`, `)`, `(`, `**` or end of line). Excluded: the
54 lines where `P0` names the P0 package/lineage (phrase list: `P0's`,
`P0-owned`, `P0 keeps`, `numbering/P0`, `migration/P0`, …) and severity-scale
definitions (`P0 = `). The 40 remaining inline `P0` tokens were read one by one:
39 are prose references to the same strict wire/event P0 or to severity scales;
1 is the header counted below.

| level | headers | files whose HIGHEST header is this level |
|---|---:|---:|
| P0 | **1** | 1 |
| P1 | **69** | 46 |
| P2 | 57 | 33 |
| P3 | 41 | 5 |
| none | — | 1,250 |

**False-positive / false-negative risk, stated.** (a) Inline tokens anywhere
number P0 94 · P1 192 · P2 201 · P3 84; the header regex keeps only
leading-position ones, so a finding written mid-sentence ("my previous P2 is
resolved") is excluded by design. (b) The `evidence/doors/` reports grade by
`BLOCKING/ADVISORY`, `REFUTED ①…⑫`, `HIGH`, `F1–F5` and mostly carry no P-level
at all, so this tally UNDERCOUNTS the doors' findings — `banner-door-evidence.md`
has 12 refutations and 0 P-headers. (c) Severity scales differ by reviewer (one
file defines P0 as "a PASS that is not genuine", another as "could destroy data,
reach the network"), so P1 is not one thing across files. (d) The first pass of
this regex (without the finding-label prefix) found 47 P1 and 0 P0; adding the
`F2 —` prefix found 22 more P1 and the one P0. A third shape may still be
missed; the number is a floor.

### 5d. The P0, with its record

`exchange/dispatch-recovery-implementation-2026-09-15/v2/reviewer-two/REPORT.md:17`
— **"F2 — P0: the original strict wire/event refusal is preserved."** Substance:
the packet's own README reports "the strict post-entry authorization result is
RED: three tested winning invalidations each still permit one adapter call" —
a STOP, a campus freeze or a token invalidation that wins after data entry can
still be followed by one send. That is a person-risk class of defect (a notice
after a human said stop). **Status: never cured, never landed.** v1, v2, v3 were
each refused by independent reviewers; v4 cured only PostgreSQL UUID parsing
("27/27" maker, two narrow rechecks); `v4/README.md`: "Full dispatch remains
REFUSED on the separate strict wire/event P0"; the wire-boundary design
(`exchange/dispatch-wire-boundary-2026-09-15/`) ends "no implementation or
runtime was started". The finding blocked its packet (C-1) and no landing was
attempted. *This is the clearest instance in the record of the ceremony holding
a person-risk defect out of the platform.*

### 5e. Every P1, with its record

Paths are relative to `exchange/` unless prefixed `DOORS/` (= `evidence/doors/`).
"Status" is what the record states; `inferred` marks a status read off a
successor's existence rather than a sentence that names the cure.

| # | file (headers) | substance, one line each | status per the record |
|---|---|---|---|
| 1 | `DOORS/approval-review-2026-09-14/code-review-one.md` (1) | a new authenticated read exposes role-restricted declaration flags | cured — the two cure reviews "APPROVE" (workstream G-1); the packet never landed (oracle RED on the D10 guard; 0124 order) |
| 2 | `DOORS/approval-review-2026-09-14/code-review-two.md` (2) | `CaseRoom.test.tsx` cases do not await the new fetch; `approval_review.py::review_for_artifact` + console API + UI (source-confirmed) | cured — same cure reviews; never landed |
| 3 | `DOORS/banner-door-arch.md`, `-arch-cures.md`, `-arch-round3.md`, `-arch-round5.md` (1 each) | banner sentences graded PARTIAL: "thirteen methods, of which two assert the clean set stays green"; "the last three postdate the doors"; "Nothing here was checked by the hand that built it"; "including the ones outside the repository…" — round 5: "uncured across four rounds" | **LANDED UNCURED** — all four files entered with #136 (`3bf4f8ab`, merged 2026-09-06T20:57Z), the same commit whose banner they grade; the door's own text records the P1 as still PARTIAL at round five |
| 4 | `checkpoint-2026-09-23/FRESH-READER-REVIEW.md` (1) | the entry-point route was stale on first reading | corrected during the review (its own words) |
| 5 | `correction-issuance-workflow-2026-09-15/storage-review-one/independent-review.md` and `storage-v2/evidence/upstream/independent-review.md` (same finding, 1 each) | the BEFORE check can precede the commit that owns an identity | cured — storage-v2 carries two approvals (G-3) |
| 6 | `decision-enactment-2026-09-14/publication-review-one.md` (2) | mutable manifests treated as the reviewed source; content equality does not establish file type / git mode | **not stated** — the record patch is "reconstructible", applied only off-tree (X-1) |
| 7 | `dispatch-recovery-implementation-2026-09-15/v3/reviewer-one/REPORT.md` (1) | `send.py` validates `snapshot_id` but passes only the notice identity to `verify_hold_epoch` | **open** — v3 refused; v4 cured UUID parsing only; lane blocked by the P0 above (C-1) |
| 8 | `gate-a-infrastructure-preparation-2026-09-14/independent-scaffold-audit.md` (5) | x86 build vs ARM64 task; App Runner path and IAM disagree; `migrate.sh` overwrites the evidence it verifies; ECS permissions wider than the fence; accepted rollout reported as completion | **open** — verdict "REFUSE deployment-ready interpretation; ACCEPT as bounded preparation"; the infrastructure gate is shut by the founder (F-7); no successor packet |
| 9 | `handoff-event-preparation-2026-09-14/independent-contract-review.md` (2) | an earlier draft's ambiguity paragraph; no truthful disposition for a legacy emergency hold | cured inside the reviewed candidate ("the parent identified this…"; verdict ACCEPT) — a decision document, no code |
| 10 | `inference-attempt-store-2026-09-19/SOURCE-REVIEW.md` (1) | schema admits contradictory attempt facts (`call_started` with nothing else) | cured — `SOURCE-REVIEW-v3/v4`, `CORRECTION-v4/v5`, `rehearsal-v3` 8/8 (M-2) |
| 11 | `inference-attention-2026-09-23/budget-integration-preparation/SOURCE-REVIEW.md` (2) | unresolved finalization suppresses the raw-card landing; first process control replaced after rollback | **open** — candidate02 is disabled and its independent review, begun 2026-09-24, holds no verdict yet (M-5) |
| 12 | `inference-attention-2026-09-23/publication-recovery-preparation/SOURCE-TEST-REVIEW.md` (3) | continuous arrivals starve old debt; publication precedes urgent work without sharing its clock; shutdown does not take custody of the new connection | **partly cured** — fairness 2/2 and cleanup 6/6 passed; "Broader eight recovery methods and worker scheduling integration remain owed" (M-5) |
| 13 | `inference-whole-pass-2026-09-23/SOURCE-REVIEW.md` (2), `-v2.md` (2), `-v3.md` (1) | a collected terminal discards a known unconfirmed observation; lifecycle does not drain started stages; unbounded joins; process control replaced during unwind; a ready child's control deferred then discarded | cured by successors — candidates 01–03 refused, candidate12 "APPROVED as disabled source preparation"; its dispatch11 rehearsal later 11/11 PASS CONFIRMED (`FOUNDER-DECISIONS-2026-09-24.md`) |
| 14 | `inference-whole-pass-2026-09-23/candidate10/tests/TEST-REVIEW.md` (2) | every new method stops at an unconfigured U3; the rollback witness inspects as an unauthorized session | `inferred` cured — `candidate10/rehearsal-v1` 11/11 PASS followed; the test cure itself is not quoted |
| 15 | `inference-whole-pass-2026-09-23/candidate12/phase-rehearsal-v1/INSTRUMENT-REVIEW.md` and `INSTRUMENT-REVIEW-LENS2.md` (1 each) | the pinned runtime is absent on this host: an enabled run is a certain spurious RED that consumes `run01` | cured 2026-09-24 — `living-loop-runtime-restoration-2026-09-24/` (commit `1779ec0e` claims byte-identical restoration); the run then passed (`phase-rehearsal-v2/run01`) |
| 16 | `inference-whole-pass-2026-09-23/monitoring-worker-v1/INSTRUMENT-REVIEW.md` (1) | two monitoring tools do not supply the claimed nested guard | **open** — the v2 successor was refused on its own admission rule (row 17) |
| 17 | `inference-whole-pass-2026-09-23/monitoring-worker-v2/SYNTHETIC-AND-ENABLING-REVIEW.md` (1) | four entries do not satisfy the three-review admission rule | **open** — "Enabling REFUSED for the exact successor"; superseded by the source12 adapter path, whose enabling review is untracked |
| 18 | `inference-whole-pass-2026-09-23/tests/REGRESSION-REVIEW-v6.md` (1) | an incomplete U1 fixture fails before the intended boundary | cured — `regression-rehearsal-v7` retained37 PASS (M-4) |
| 19 | `member-appeal-workflow-2026-09-15/…/integrated-worker/candidate01/SOURCE-REVIEW.md` (1) | privacy-relevant diagnostic boundary incomplete (`type(exc)` text placed in failures) | `inferred` cured — candidates 02/03 exist and LivingLoop run08 is 18/18 on the composed selection; the cure sentence is not quoted (M-6) |
| 20 | `…/worker-ratified-owner/RATIFICATION-RECOVERY-DECISION-REVIEW.md` (1) | do not discharge a source that can later regain claim authority | **open** — waits on the founder's recovery/discharge question, asked 2026-09-19 (`FOUNDER-DECISIONS-2026-09-24.md` item 5) |
| 21 | `…/worker-ratified-owner/RETENTION-GAP-REVIEW.md` (3), `retention-review-one/SOURCE-REVIEW.md` (1), `retention-review-two/SOURCE-REVIEW.md` (1) | coverage must enter eligibility; supersession derived from erasable staging; terminal quarantine unreleasable; a captured source is not a human ratification | cured by successors — "Retention candidate01 was refused … candidates 02 and 03 succeeded it"; retention schema 6/6 (M-6); the recovery question itself stays open |
| 22 | `member-record-native-preparation-2026-09-15/review-one/REPORT.md` (1) | interruption can bypass owned cleanup and its evidence | cured — harness successor `7019007d…` with two source reviews (A-2) |
| 23 | `member-system-proof-preparation-2026-09-15/review-two/DB-INSTRUMENT-REPORT.md` (1) | the first cleanup-time interrupt can skip child-group termination | **not stated** — no cure sentence found in the packet README or the map |
| 24 | `migration-release-cure-2026-09-14/independent-review-one.md` (2) | `--` comments end only at LF; `RESET ALL` admitted | cured — v2–v4 successors; integration v2 has two "SAFE TO LAND" rechecks (F-3); v3 was later refused on a different bypass, which v4 refuses |
| 25 | `r3-intake-client-2026-09-15/reviewer-two/REPORT.md` (1) | a non-string admission state becomes a received report | cured — v5 "SAFE for this bounded candidate" (A-4) |
| 26 | `r3-intake-engagement-design-review-2026-09-15/REPORT.md` (4) | transfer proof must survive source deletion; retry equality must compare accepted input; fence legacy writers; terminal protection must distinguish commit orders | **open** — the engagement backend was refused by both reviewers and the lane is STOPPED (A-4) |
| 27 | `r3-intake-engagement-review-one-2026-09-15/REPORT.md` (1) | flushing deferred checks permits source destruction before commit | cured, bounded — successor-06 "APPROVED for the bounded first-unit source recheck"; lane still stopped |
| 28 | `r6-dispatch-client-2026-09-14/reviewer-one/independent-review.md` (1), `reviewer-two/independent-review.md` (1) | a 401 does not invalidate the cached lane / revoke displayed private context | cured — v4 accepted by both reviewers (C-2) |
| 29 | `r6-freeze-review-binding-2026-09-14/reviewer-two/independent-review.md` (1) | an uppercase campus UUID prepares but its final fails | cured — posture-cure v2 APPROVE, composition-v2 81 tests (G-4) |
| 30 | `r6-notice-client-2026-09-14/reviewer-two/independent-review-v3.md` (2) | malformed failure bodies unlock another attempt; a contradictory recorded reason is offered | cured — v4 "No material refusal remains" (G-2) |
| 31 | `restore-reach-tenant-unit-2026-09-15/reviewer-one/REPORT.md` (1) | an event-literal FK wait outlives the last session check | cured — v2 "SAFE TO LAND" (G-6) |
| 32 | `u1-input-generation-preparation-2026-09-14/independent-contract-review.md` (1) | a pre-dispatch permission check not ordered against revocation (earlier draft) | cured inside the candidate; verdict ACCEPT (M-8); decision document |
| 33 | `wording-enactment-2026-09-14/evidence-candidate/files/evidence/doors/d10-source-review-two-2026-09-14.md` (1), `v2/independent-review-two.md` (1, same finding), `independent-review-one.md` (3), `independent-review-two.md` (2) | a withdrawn scoped approval still counts; a fixed local copy disappears from the syntax census; one physical review can pass as two; occurrence accounting is global | cured — v3: both readers "SAFE TO LAND" within the bounded scope (X-2); enactment is the founder's |

**Totals over the 46 P1-bearing files (definition: status as tabled):** cured
by a successor version the record approves **29** · corrected during the review
1 · `inferred` cured 2 · partly cured 1 · **open or refused with no cure
recorded 7** (rows 7, 8, 11, 16, 17, 20, 26) · not stated 2 · **landed with the
finding still marked PARTIAL 4** (row 3, one landing, #136). 29+1+2+1+7+2+4 = 46.

*What this measures.* No exchange P1 ever met a landing, because none of these
packets reached a pull request; the P1s were absorbed by the packets' successor
generations (§2: 225 version directories). The four P1s that did meet a landing
(#136) crossed it graded PARTIAL. *INFERENCE:* inside the packets the severity
findings are being cured before anything is proposed for `main`, which is the
protection the ceremony promises; at the landing itself the P1 grade of a banner
sentence did not stop the merge. Competing reading: a banner P1 is a claim about
prose, not code, and the door marks it PARTIAL, not FALSE — proceeding was the
door's own scale working as designed.

### 5f. Reviews whose highest finding was P3 or none

**1,255 of 1,335 files (94%)** — none 1,250 + P3 5. The five P3-highest files:
`inference-attention-2026-09-23/budget-integration-preparation/candidate03/SOURCE-REVIEW.md`,
`inference-whole-pass-2026-09-23/candidate12/phase-rehearsal-v2/ENABLING-REVIEW.md`,
`inference-whole-pass-2026-09-23/candidate12/phase-rehearsal-v2/INDEPENDENT-OUTCOME-run01.md`,
`inference-whole-pass-2026-09-23/monitoring-wait-source12-v1/INSTRUMENT-REVIEW.md`,
`living-loop-runtime-restoration-2026-09-24/RESTORATION-REVIEW.md`. The "none"
files by location (top 12): `member-appeal-workflow-2026-09-15` 131 ·
`evidence/doors` 100 · `inference-whole-pass-2026-09-23` 82 ·
`r6-holds-client-2026-09-14` 61 · `wording-enactment-2026-09-14` 34 ·
`r6-session-recovery-focus-2026-09-15` 33 · `inference-attention-2026-09-23` 31 ·
`r6-console-session-propagation-2026-09-14` 31 · `migration-release-cure-2026-09-14`
30 · `suppression-cause-preparation-2026-09-15` 30 ·
`dispatch-recovery-implementation-2026-09-15` 26 · `dispatch-tenant-unit-2026-09-15`
24. **"None" is not "found nothing":** 64 of these files end in a refusal by
§5b, and the door reports grade by other scales (5c-b). The honest reading is:
94% of review files carry no P-graded finding; 4.8% of files end in a refusal;
the two populations overlap.

---

## 6. What stopped landings

### 6a. Dated timeline (UTC unless marked IST; every row has its path)

| when | event | where |
|---|---|---|
| 2026-09-02T07:16Z | **#94 merges — the last non-test product change on `main`** (`packages/spine/notify/send.py`); `db/` last changed 08-29 (#66), `web/` 08-30 (#70) | §1; `git log origin/main -- packages db web` |
| 2026-09-03 → 09-05 | the "back half" arcs and the evidence landing; the evidence banner refused 8 times in one night (§3.14); ruling 3 of 2026-09-05: gate captures, door reports and briefs enter the repository | `exchange/RULINGS_2026-09-05.md`; `evidence/captures/README.md`; `exchange/THE_HANDOFF.md` §3.14 |
| 2026-08-31 → 09-06 (W36) | **30 PRs closed without merge in one ISO week** (#95–#135), 7 of them named in THE_HANDOFF §3/§8 as lost to counts or relays | §1; `gh pr list --state closed` |
| 2026-09-06T20:57Z | #136 lands the harness-agnostic architecture ("one door, one instrument"); its banner carries a P1 graded PARTIAL across five door rounds and lands | `evidence/doors/banner-door-arch-round5.md:415` |
| 2026-09-08 | **door-identity ruling:** ruling 4 of 2026-09-08 amends ruling 5 — a delegated, scheduled or unattended session is the accountable hand only when its landing carries an approving review by the door identity `libration-door` (a GitHub App holding a personal access token, one enterprise seat) | `exchange/RULINGS_2026-09-08.md:69,154,167-170`; `CLAUDE.md` "Which role you hold" |
| 2026-09-09T10:50Z | #140: the records door runs in CI and posts as `libration-door` | `gh pr view 140` |
| 2026-09-10 | #143 (the door judges through Claude Code on the founder's subscription), #144 (captures listed, not read), **#146 (ruling 5 amended by substitution — the door identity stands in for the founder's presence)**, #147, #148. First `libration-door` reviews appear on #143. Over all 129 merged PRs the door posted 31 reviews on 21 PRs: 17 APPROVED, 12 COMMENTED, 1 CHANGES_REQUESTED, 1 DISMISSED | `gh pr list --json reviews` |
| 2026-09-12T15:04Z | #162 "pause travels" — the last product-class landing before restraint (a test module) | §1 |
| 2026-09-12T17:41Z | **#164: eighteen rulings of 2026-09-12** — 12 retire the door's veto; **13 a declared basis plus a checker (the restraint landing is conceived here)**; 15 PR #162 merges once the rule changes; 16 a deterministic checker, the AI read stays advisory | `exchange/RULINGS_2026-09-12.md` (headings at :235, :262, :288, :300) |
| 2026-09-13T09:13Z | #166: the standing authority — 19 corrections/cures unasked; 20 the never-ask line; 23 the order: restraint, doctrine, P0, item 1; 25 the P0 before item 1; 26 the AI door advisory | `exchange/RULINGS_2026-09-13.md` (on `main`; absent from this branch, which forked at `eb18e296`) |
| 2026-09-14 | **Q13 is asked** — may the oracle's person-data scan (`test_fictional_register.py`, `pii-lint`) read the 43 never-open files? — by the Codex lineage; unanswered. The same day the Codex branch `codex/approval-review-regression` opens with the G-1 red-first commits (`48b3956f`, `1d99dc4a`, `7b2f5f7a`) and the 43 packets dated 09-14 | `exchange/decision-enactment-2026-09-14/oracle-scope-review.md`, `README.md`; `exchange/FORK_Q13_2026-09-24.md` |
| 2026-09-14 | G-1's full oracle is RED on the console-wording guard (D10): `RESULT: RED` in both oracle captures | `evidence/captures/approval-review-oracle-2026-09-14.txt`, `…-oracle-cure-2026-09-14.txt` |
| 2026-09-15 (recorded 2026-09-15T19:59Z, #171) | **rulings 40–52:** 42 restraint lands before Codex's first merge; **44 migration 0124 is P0's, Codex renames to 0125** (with `test_migrations.py`'s gapless rule, every later migration waits on P0); 46 Codex merges its own under stated conditions; **50 a second refusal changes the method, not the hand** (a third refusal parks the landing behind the ceremony amendment); 51 canon shape; **52 landed texts from one source (the generator) before item 1** — "of seventeen door refusals there, twelve were on text or counts alone" | `git show origin/main:exchange/RULINGS_2026-09-15.md` (:110, :196, :239); the rename: `exchange/founder-rulings-followthrough-2026-09-15/` |
| 2026-09-15 → 09-19 | 81 packets dated 09-15 and 24 dated 09-19 are written on the Codex branch; the restraint lane runs D17 → D33 with about four doors per delta; #172 (doctrine-min) is refused by the CI records door and closed 2026-09-19T03:18Z | §2; `~/Work/libration-campaign/RESUME-2026-09-19.md:297-298` |
| 2026-09-19 (~17:5x IST) | **both makers in flight (restraint D33, amendment R10) die on the WEEKLY usage limit** ("resets Sep 22 at 4:30pm"); the 2026-09-19 source-fence run also fails on a cached runtime that lost files | `RESUME-2026-09-23.md:6`; workstream map F-2 |
| 2026-09-19 | the integration-authority review; the ratification recovery/discharge question is put to the founder (unanswered) | `exchange/INTEGRATION-AUTHORITY-REVIEW-2026-09-19.md`; `FOUNDER-DECISIONS-2026-09-24.md` item 5 |
| 2026-09-20 → 09-23 | the inference lane (M-3, M-4, M-5): the whole-worker run FAILS on the ten-second tail wait (pipeline ~21.7 s); the host's database round trip is measured rising 0.7 → 7.8 ms within 100 minutes | `exchange/inference-whole-pass-2026-09-23/monitoring-wait-source11-v1/OUTCOME-run01.md`; `evidence/maps/worker-latency-analysis-2026-09-24.md` |
| 2026-09-23 10:55 IST | the makers resume after 3.7 idle days; restraint runs D33 → D40d and the amendment R10 → R17f in one day; **16:37 IST the founder's word** (the log's paraphrase, marked "verbatim in substance"): "It seems that you're going in circles … if you see the root cause problem and solve it, it's a one-shot fix"; **18:30 IST** his permission to run the gate under his watch "this one time" | `RESUME-2026-09-23.md:148, :170` |
| 2026-09-23 18:31 IST | **#173** opened by the gate (local GREEN); CI shard 5 RED (one `test_check_landing` failure, `os.environ`) and the CI door RECORDS REFUSED at 18:49 IST; closed under ruling 28 | `RESUME-2026-09-23.md:171-174`; `gh pr view 173` (CLOSED) |
| 2026-09-23 (IST evening) | **the PARK:** "Founder-requested verified checkpoint and PARK" — "PARKED at the founder's request. The platform goal is incomplete. No build execution is armed."; snapshot commits `eed41a66`, `303018d2`, `dab1b29a` bring every packet into git; that night the `/private/tmp` clean deletes the qualified runtime (552 of 574 files) | `exchange/BUILDOUT-CONTINUATION-2026-09-15.md:4982`; `exchange/checkpoint-2026-09-23/HANDOFF.md:3`; `exchange/living-loop-runtime-restoration-2026-09-24/README.md` |
| 2026-09-23 23:40 IST → 2026-09-24 00:59 IST (= 2026-09-23T18:09Z → 19:26Z) | **#174, the restraint landing, merges** — single commit `cabb24d6`; CI door "could not judge" on attempt 1, `APPROVED` on attempt 2 (19:24:14Z); merged by the hand under ruling 54 with `gh pr merge 174 --rebase --delete-branch` → `main` = `187deac9`. Restraint's refusal counter at merge: 21 (§7c) | `gh pr view 174`; `RESUME-2026-09-23.md:222-229` |
| 2026-09-24 | `FORK_Q13_2026-09-24.md` (options A/B/C, first recommendation A); `FOUNDER-DECISIONS-2026-09-24.md` (Q13 → 0124 → D10 → run records vs the person-data guard → recovery question → latency); the records landing carrying rulings 53/54 goes RED on an environment blocker (01:15 IST) and is not on `main`; the amendment stands at R17f with both doors SAFE, waiting on his act | `exchange/FORK_Q13_2026-09-24.md`; `exchange/FOUNDER-DECISIONS-2026-09-24.md`; `RESUME-2026-09-23.md:234-244` |

### 6b. The proximate blocker per preserved packet, as the record gives it

Grouped by the workstream map's 39 entries (`evidence/maps/workstreams-2026-09-24.md`),
because the record states blockers per workstream, not per directory; the packet
count is the number of dated `exchange/` entries the map assigns to the entry.
Classes: **Q13** (the oracle-scope question — the fork says "under the
conservative reading, no hand can land anything until he rules", so it sits
behind every row; it is named only where the record names it first) ·
**P0 0124** (ruling 44's migration order) · **D10** (the console-wording
authority/guard, founder-reserved) · **refused** · **owed review** · **runtime**
· **other** (named).

| entry | packets | proximate blocker, in the record's words | class |
|---|---:|---|---|
| A-1 member session & report screen | 12 | "Nothing founder-gated blocks further fictional work; the PARK applies"; any landing waits on Q13 | PARK / Q13 |
| A-2 member own record | 8 | depends on E-1, F-1, "current migrations (see F-3)", real SSO | P0 0124 (via F-3) / other |
| A-3 report acceptance boundaries | 4 | "waits on the 0124→0125 order, and any landing waits on Q13" | P0 0124 |
| A-4 R3 receipt/engagement intake | 14 | "STOPPED lane" — engagement backend refused by both reviewers; ground-subject cure "unverified"; the R3 combined amendment is reserved | refused |
| A-5 legacy intake owner | 1 | "none on its own"; consumed by M-6 | other (integration order) |
| A-6 intake overflow drain | 3 | "remain unresolved pending a qualified cure" — the consume operation "has not been implemented"; privilege change is migration material | other (unbuilt cure → F-3) |
| A-7 member appeal workflow | 2 | "P0 (parked), for protected content references"; real issuer/seating | P0 0124 (parked) |
| M-1 understanding-pass foundations | 3 | "none on their own"; consumed by M-3/M-4 | other (integration order) |
| M-2 qualification/transport/attempt | 7 | "Their reserved enactment … remain separate acts"; consumed by M-3/M-4 | other (reserved enactment; integration order) |
| M-3 connected dispatch → observer | 5 | "none on its own"; continues as M-4's regression basis | other (integration order) |
| M-4 whole-pass worker | 1 | "Every instrument that binds RUNTIME-v2 refuses in this state"; the static review "needs only the founder's continuation instruction (the PARK)" | runtime / PARK |
| M-5 Q5 late-evidence / finalization | 1 | candidate02's "full independent source review has NOT occurred" (in progress, no verdict); execution waits on the PARK and F-4 | owed review / runtime |
| M-6 integrated worker, LivingLoop | (subtree of A-7) | "the unanswered founder recovery/discharge question"; real TSA and provider | other (founder question) |
| M-7 ratification authority (F-010) | 6 | "a real issuer or appointment (founder/campus)"; fictional preparation not blocked | other |
| M-8 model-quality preparation | 6 | "founder enactment acts, not engineering" (Q3, Q4, Q5, Q11, answer 11) | other (reserved enactment) |
| C-1 dispatch recovery | 3 | "Full dispatch remains REFUSED on the separate strict wire/event P0" | refused (P0-severity finding open) |
| C-2 R6 dispatch console acts | 9 | "Q6 exact design/label enactment (reserved)"; "D10 initial authority/guard enactment for new copy (reserved)" | D10 / Q6 |
| C-3 assignment tenant unit | 2 | "none on its own"; consumed by later compositions | other (integration order) |
| C-4 quarantine review | 5 | "Blocked on the A-6 cure"; D10 wording classification | other (A-6) / D10 |
| C-5 handoff & support obligations | 3 | "Its exact schema/authority implementation and reserved enactment remain owed"; R3 stopped | other (reserved enactment) |
| C-6 CMMS reference | 1 | Q10 / Q12; "The record authorizes no vendor contact" | other |
| G-1 approval-integrity cure (the only `integrated` work) | 1 (+ `evidence/doors/approval-review-2026-09-14/`) | "P0 owns migration 0124 and must land first before 0125 can satisfy the gapless migration invariant"; "the last full oracle on the cure is RED" on the D10 guard; "Q13 or a human-run complete oracle" | **P0 0124, then D10, then Q13** |
| G-2 R6 notice approval/refusal review | 7 | "the Q6 coupled reserved enactment"; D10 for the new refusal sentences | D10 / Q6 |
| G-3 correction workflow | 6 | D10; answer 23's two-human freeze rule; "migration allocation, where 0129–0131 are exchange-only"; P0 | D10 / P0 0124 |
| G-4 holds and campus freeze | 10 | Q6 (G-2); "The handoff remains dependent on actual R3" (A-4); F-1 | Q6 / refused (R3) |
| G-5 delivery honesty / suppression | 2 | "the initial D10 authority/guard enactment remain owed" | D10 |
| G-6 restore-reach tenant unit | 1 | "none on its own" (composed into F-1) | other (integration order) |
| E-1 proof / checkpointing | 3 | "this schema and verifier change remains a reserved safeguard enactment"; real TSA; P0 | other (reserved enactment) |
| F-1 tenant transaction ownership | 6 | "a real server transaction pooler (unqualified; operations)"; F-3 | other (operations) / P0 0124 |
| F-2 case source fence | (subtree of A-7) | consumed organ by organ in M-6 | other (integration order) |
| F-3 migration release & numbering | 4 | "Blocked on P0" — "successors must … earn fresh integration evidence with P0's landed floor" | P0 0124 |
| F-4 local runtimes | 6 | "Every instrument that binds RUNTIME-v2 refuses in this state"; `restore.py` DISABLED until reviewed | runtime |
| F-5 OIDC expiry | 1 | "none on its own"; consumed by M-6 | other (integration order) |
| F-6 operator console | 7 | "a second independent review of the row-validation delta appears owed"; D10; Q6 | owed review / D10 |
| F-7 hosting & Gate A | 2 | "The founder retains account/billing, privileged setup, secret seating … and Gate A go" | other (founder acts) |
| X-1 decision record, R1/R2 amendment | 2 | "not enacted … remain outstanding acts" (answer 30) | other (founder enactment) |
| X-2 D10 wording authority | 1 | "The initial authority/guard change remains a founder-reserved enactment and merge" (answer 31) | D10 (it IS D10) |
| X-3 rulings follow-through, authority audit, Q13 fork | 3 files | "no hand can land anything until he rules" | Q13 |
| X-4 checkpoint and PARK | 1 | "the founder's continuation instruction" | PARK |

**Tally by class of first-named blocker (39 entries):** other 19 (of which
"integration order — consumed by a later entry, no blocker of its own" 7:
A-5, M-1, M-3, C-3, G-6, F-2, F-5; reserved enactment / founder act or
question 9: M-2, M-6, M-7, M-8, C-5, C-6, E-1, F-7, X-1; operations 1: F-1;
unbuilt cure 2: A-6, C-4) · D10 5 · P0 0124 5 · Q13 / PARK 3 · refused 2 ·
runtime 2 · owed review 2 · Q6 1 (19+5+5+3+2+2+2+1 = 39). Counting every
class an entry names in this table rather than the first: D10 is named by 8
entries, P0 0124 by 7, and Q13 sits behind every landing.

*INFERENCE, both readings.* Reading A: three founder-held keys (Q13, ruling 44's
0124, D10) sit in front of most of the pile, and each is a single act; the
record itself ranks them that way in `FOUNDER-DECISIONS-2026-09-24.md`.
Reading B: 7 of 39 entries name no blocker but their place in an integration
order that has no owner and no next packet ("none on its own"; "no packet was
opened for it"; "nobody is assigned"), and 9 more wait on a reserved enactment
or a founder act that is not one of the three keys — the keys are necessary for
the first landing and not sufficient for the rest.

---

## 7. The cost of re-verification

### 7a. Oracle and gate runs recorded since 2026-09-14

- **Run directories in the dated packets** (a path component matching
  `run\d+ | rehearsal\d+ | runtime\d+`): **159** — `run01` 131, `run02` 13,
  `run03` 3, `run04` 2, `run05`…`run08` 1 each, `rehearsal01` 5, `runtime01` 1.
  By packet date: 09-15: 77 · 09-19: 40 · 09-20: 9 · 09-23: 33. Largest holders:
  `member-appeal-workflow-2026-09-15` 29, `inference-whole-pass-2026-09-23` 25,
  `r3-intake-client-2026-09-15` 9, `inference-attention-2026-09-23` 8.
- **`OUTCOME*` files** in the dated packets: **125**, 868,620 bytes.
- **`evidence/captures/` files dated 2026-09-14 by name: 8**
  (`approval-review-*-2026-09-14.txt`). Two carry `RESULT: RED` — the full
  oracle on G-1 and on its cure, 39 lines each; the other six are partial
  captures (privacy red/cure, UI red, web build/cure) with no `RESULT:` line.
  **No GREEN full-oracle capture exists in the tree for any 09-14+ packet.**
  The two restraint gates of 2026-09-23 (#173, #174; ~10 min each, #174's
  capture 492 lines) live in the founder's checkout, not in the tree
  (`RESUME-2026-09-23.md:171, :222`).
- **Wall-clock, where recorded.** 116 of the 159 run directories carry a
  numeric `elapsed_seconds` (111) or `duration` (5) in a `*results*.json` /
  outcome JSON; taking the largest figure in a run's JSON as that run's
  wall-clock: **sum 7,439 s = 2.07 h; median 27.8 s; mean 64 s; max 386 s**
  (`member-own-record-foundation-2026-09-15/…/run01`). 43 run directories report
  no figure. From OUTCOME prose (58 of the 125 files state an elapsed/duration):
  per-file maximum summed 2,420 s, median 24 s — a subset of the same runs.
  *Reading:* the recorded machine time of every rehearsal since 09-14 is about
  two hours, plus roughly forty minutes of full-oracle gates. The cost of
  re-verification is not in the oracle's clock.

### 7b. Hash-pin re-verifications embedded in the packets

**650 files, 13,148,190 bytes** whose name matches `*manifest*.json`,
`BINDINGS*.json`, `SELECTION*.json` or `STATIC.json` (605 files / 13,032,636
bytes outside product-tree copies). By name shape: `source-manifest.json` 124 ·
`SELECTION.json` 104 · `evidence-manifest.json` 64 · `SELECTION-enabled.json`
57 · `BINDINGS.json` 56 · `manifest.json` 44 · `BINDINGS-vN.json` 36 ·
`SELECTION-vN.json` 34 · `STATIC.json` 27 · `report-manifest.json` 19 ·
`EVIDENCE-MANIFEST.json` 15 · `snapshot-manifest.json` 8 ·
`BINDINGS-REGRESSION-vN.json` 7 · `predecessor-manifest.json` 5 ·
`base-manifest.json` 5. The workstream map's investigator recomputed every
sha256 prefix it cited and found each matching the ledger; the pins hold. Their
cost is 13 MB of JSON and one recomputation per reader per claim.

### 7c. Rounds and refusals per landing, from the campaign's own logs

**Source:** `~/Work/libration-campaign/RESUME-2026-09-13.md` (300 lines),
`RESUME-2026-09-15.md` (612), `RESUME-2026-09-19.md` (608),
`RESUME-2026-09-23.md` (244), read outside the walled `build/`. The logs are the
orchestrator's first-person record; the door reports they cite live under
`build/` and were not opened.

**Definitions.** A *round* is one maker delta labelled `D<n>` (restraint) or
`R<n>` (the other lanes), with `b`/`c`/`d` sub-deltas counted separately; the
labels seen are a floor because deltas before each log's first page are not
re-listed. A *refusal event* is one door verdict carrying `REFUSED`, `NOT SAFE`,
`RECORDS REFUSED`, `FINDINGS STAND`, `ROWS STAND` or `CHANGES_REQUESTED` in a
log line; a line reporting N doors counts N. *Substance* is what the line says
the refusal was on: **text/count/records** (a sentence, word, clause, count,
date, quotation, docstring, comment, tense, or the records/banner shape) or
**code/script** (a program, checker, window-script or instrument defect the
line names); *incomplete* = a door whose session ended without a verdict. The
campaign's own counter, "refusals under ruling 50", counts one door's REFUSED
as one refusal from the moment ruling 50 was ruled (2026-09-15); its last value
per lane is quoted.

| lane (landing) | round labels seen (first … last) | rounds implied | refusals under ruling 50 (last value, when) | refusal events in the logs: total / text / code / incomplete | calendar |
|---|---|---:|---|---|---|
| **restraint** (#174, `evals/check_landing.py` + `scripts/land.sh` + `tools/`) | D17 … D40d (28 labels: D17, D19–D23, D23b, D24–D29, D29b, D30–D39, D39b, D40, D40c, D40d) | ≥ 45 (40 numbered + 5 sub-deltas; D1–D16 predate the logs) | **21** (D40c banner door, 2026-09-23 22:34 IST) | **43 / 38 / 5 / 0** (includes #173's CI records-door refusal) | ruled 2026-09-12 (ruling 13) → doored by 09-13 → D17 on 09-15 → makers die 09-19 → resume 09-23 10:55 IST → #173 refused → **#174 merged 2026-09-23T19:26Z: 11 days** |
| **amendment** (the ceremony amendment, `THE_HANDOFF.md` §4.7/§4.8b + checker) | R3 … R17f (18 labels + R17e, R17f in the close-out) | ≥ 22 | **14** (R17d code door, 2026-09-24 01:19 IST) | **19 / 9 / 8 / 2** | in flight since ≤ 09-15; R17f doors SAFE 2026-09-24 02:26 IST; waits on his act; not on `main` |
| **doctrine-min** (the sealed pair stops teaching a retired rule; #172) | R8 … R17 (11 labels) | ≥ 17 | not counted under the lane name | **6 / 6 / 0 / 0** | #172 refused by the CI records door and closed 2026-09-19T03:18Z; "holds behind restraint (PR-9)"; not on `main` |
| **stamp** | R3 … R13 (11 labels) | ≥ 13 | — | **6 / 5 / 1 / 0** | "parked behind the amendment (ruling 50)"; not on `main` |
| **P0** (the shreddable home for AI prose) | R19 … R28 (9 labels) | ≥ 28 | **4** | **6 / 3 / 3 / 0** | "fully doored R24, instrument signed"; parked for the hand; not on `main` |
| **records/rulings landings** (09-15's #168/#171; 09-23's rulings 53/54) | R1 … R10 (8 labels), then R2–R4 on 09-23 | ≥ 14 | **3** (09-15 lane) | **8 / 8 / 0 / 0** (one of the eight is the deterministic checker's own refusal of the Codex branch's trailers, `RESUME-2026-09-15.md:135`) | #168 refused at each of five reads, #171 merged 2026-09-15T19:59Z; the 09-23 records landing gate RED at 01:15 IST 09-24, not on `main` |
| item 1 | — | — | — | 1 / 1 / 0 / 0 | after P0 |
| **all lanes** | | | | **89 / 70 / 17 / 2** | |

Split checks: 43+19+6+6+6+8+1 = 89; 38+9+6+5+3+8+1 = 70; 5+8+0+1+3+0+0 = 17;
70+17+2 = 89. **79% (70 of 89) of the refusal events the logs record were on
text, counts or records; 19% (17) on code or scripts; 2% (2) were doors that
did not finish.** For restraint alone: 38 of 43 (88%) on text. The "code" refusals are concentrated in
the amendment (8 of 19), where the doors kept finding a sibling of a closed
bypass class in check 4 (U+200B, U+3164, NBSP separators, look-alike hex; the
log's own words at `RESUME-2026-09-23.md:236`: "R14 → R17d: seven rounds, each
finding a shape where check 4's hand-written markdown reading differs from
GitHub's").

**The founder's "twelve of seventeen", re-derived.** Ruling 52 says that on the
morning of 2026-09-15, "of seventeen door refusals there, twelve were on text or
counts alone", measured from the campaign's `build/` directories (walled). From
the `RESUME-2026-09-15.md` log alone I count **14 refusal events, of which 10
(71%) are on text or counts** (lines 29, 41, 135, 321, 336, 421, 488, 501, 549,
550) and 4 on code (lines 329, 358, 494, 547). 12/17 = 71%. Same proportion,
different population (the log lists what the orchestrator wrote down, not every
file in `build/`); the exact figure is not reproducible from outside the wall.

**What a delta costs in clock.** From the 2026-09-23 log's timestamps (IST):
restraint D34 returned 11:30, its four confirmations returned 11:34–11:41 and
12:07–12:09; D35 returned 12:42, doors 12:49–13:00; D36 13:10, doors 13:12–13:16;
D37 13:19, doors 13:22–13:31 — about **30–60 minutes per delta with four doors
in parallel**, and 8 deltas (D33 → D40d) in one working day, each on a sentence
or a clause. The making time the logs record for the whole restraint package
(D17 → D40d) is 09-15 → 09-23 with 09-19 → 09-23 idle: about **5 working days
of rounds for a landing whose product lines number +2,045/−5**.

### 7d. The refusals `exchange/THE_HANDOFF.md` §3 and §8 record, by class

**Definition:** one item = one bolded paragraph or bullet in §8 (the errors
ledger) or one law in §3 naming its cost; a *landing lost* = a pull request the
text says closed unmerged; classes are the ledger's own headings. Cross-checked
against `gh`: every PR number the ledger names is `CLOSED` there.

| class (the ledger's heading) | items | landings lost (PR numbers) | what was caught |
|---|---:|---|---|
| counting errors (§8; §3.3, §3.4) | 2 | 4: #96, #105, #106, #112 | a headline count that did not sum to its enumeration; a hand's own script wrong three times, then a fourth |
| relay errors (§8; §3.5) | 2 | 3: #103, #109, #110 | a hedge that became a claim across two relays; figures carried without re-derivation |
| overclaims (§8; §3.7) | 3 | 0 (caught before leaving the building) | "the loop runs end to end" refuted by one docstring; four false statements in one banner; "widens", "byte-equivalent" |
| procedural errors (§8; §5.1) | 7 | 0 | asking the founder before showing the work; a quotation that existed in no file; a finding sent before its door; a paraphrase in quotation marks; an unnamed model on dispatch |
| measurement errors (§8; §3.9, §3.11, §3.8) | 5 | 0 (one gate launch lost) | acting on a harness note instead of a measurement; a `--watch` exit code; absence proved by a symbol grep; two protected paths that did not exist; a wrapped span missed three times |
| the cheap error (§8) | 1 | 0 (one ten-minute gate) | Docker not running |
| design errors (§8; §3.12) | 4 | 0 | a rule that would have decided an open founder fork; a newline guard that could not detect a newline; the wrong book named; a letter assembly that swallowed a sheet |
| banner refused after the gate (§3.16) | 1 | "six landings lost this way before the law existed" (unnumbered) | the banner is the record |
| the evidence landing's banner (§3.14) | 1 | 0 (landed on the tenth pass) | 8 `BANNER REFUSED` verdicts, 12 refutations, 1 SAFE voided by `pii-lint` |
| the §1 counts (§3.14) | 1 | 1 (the cure landing closed unmerged; three landings to make one section agree with its commit) | a table value left at the previous pin |
| **total** | **27 items** | **7 numbered + 6 unnumbered + 1 = 14 landings** | |

Of the 14 landings the ledger says were lost, **all 14 were lost on prose,
counts, relays or paperwork; none on a product defect.** The product defects
the ledger names (§3.1's four false greens in the freeze mechanism, §3.2's two
commits with drift-guarded canon missing, §3.12's accidental ruling) were caught
by doors before landing and cost rounds, not landings.

*INFERENCE.* Two things are true at once. The ceremony's doors did find real
product defects (§3.1, §3.2, §3.12, and §5d's P0) and held them out. And the
ceremony's refusals, counted, fall 79% on sentences, counts and records — the exact
population ruling 52's generator was ruled to remove and ruling 50's method
change was ruled to bound, neither of which is on `main`. The competing reading
the record itself offers: a false sentence in a landed record is the species of
error this campaign exists to refuse (`CLAUDE.md`, `THE_HANDOFF.md` §3.7), so a
refusal on prose protects the record's truth even when it protects no person
directly. Which protection the founder is buying with the rounds is his
judgment; the counts above are what the rounds were spent on.

---

## 8. Accounting

### Could not determine

- **Making time of any landed PR.** Git holds only the final commit's author
  date (§4a); the campaign commits at the end. Only the RESUME logs date the
  rounds, and only for the lanes since 2026-09-13.
- **Rounds D1–D16 of restraint, R1–R2 of the amendment, R1–R7 of doctrine-min,
  R1–R2 of the stamp, R1–R18 of P0:** they predate the four logs' first pages;
  the round counts in §7c are floors implied by the labels.
- **The exact "seventeen refusals" population** of ruling 52: it was measured in
  `build/` (walled). §7c re-derives from the log and gets the same proportion on
  a population of 14.
- **Whether any door report under `build/` contradicts a log line.** The logs
  quote verdict lines "read by me"; the reports themselves were not opened.
- **The cure status of two P1 files** (§5e rows 6 and 23) and the cure sentence
  for two more (rows 14 and 19, marked `inferred`).
- **The dates of the 09-14/09-15 packets' actual work.** Git first-add is the
  2026-09-23 snapshot for all 155; the name date is the only earlier stamp.
- **Wall-clock of 43 of 159 run directories and of the two 09-23 restraint
  gates** (not in the tree).
- **Whether the 40 non-name `P0` prose tokens hide a second P0 header in a
  shape my regex does not match.** All 40 were read; none is a header.
- **The founder's exact words of 2026-09-23 16:37 IST.** The log marks its
  quotation "verbatim in substance"; it is quoted here as the log's paraphrase.

### Corrections made during writing

1. **Scratch collision.** A sibling investigator sharing the session scratchpad
   overwrote my first `landings.json` with a file of another schema; every tally
   was re-run under `ig_`-prefixed names and the totals (645 / 129 / 516; 77
   product PRs) reproduced exactly.
2. **The P0 count.** The first header regex found 0 P0 and 47 P1; it did not
   allow a finding label before the level (`F2 — P0:`). The corrected regex
   finds 1 P0 and 69 P1 (§5c-d).
3. **The verdict regex.** The first pass matched only upper-case tokens after a
   `Verdict:` label and counted 80 approvals / 98 refusals over 1,335 files with
   1,239 "none"; the sampled files showed `**Verdict: VERIFIED`, `CODE SAFE`,
   `REFUSED — DO NOT LAND`, `NOT SAFE TO LAND` and `COMMENT DOOR: CLEAN`
   shapes. The widened regex (§5b) counts 221 / 151 / 10 with 1,147 "none".
4. **§4a's door/capture sets.** I first wrote that the 17 door-cited and 17
   capture-cited PRs were one set merged 2026-09-05 → 09-12. They share 11, the
   union is 23, and the merges span 2026-08-19 → 09-10; the paragraph was
   replaced and says so.
5. **Product-candidate detection.** The first bucket rule required a
   `candidate*` component and put the inference lane's `files/packages/…`
   deliveries in "environment copies" (candidate code 16.8 MB); the rule was
   widened to count `files/` immediately before the product root (30.7 MB, §2).
   The per-packet table uses the widened rule.
6. **`RULINGS_2026-09-15.md` and `RULINGS_2026-09-13.md`** are absent from this
   branch (`HEAD` forked from `main` at `eb18e296`, 2026-09-13) and were read
   with `git show origin/main:…`.
7. **A Bash listing of the campaign directory was refused by the harness's
   classifier** on the first attempt; the four RESUME files were then read one
   at a time by name, which was permitted. Nothing under `build/` was listed.

### Every count, where its definition lives

§1 landings/classes/weeks (Header "Definitions"; §1 first paragraph) · §1
merged/closed (`gh`, state field) · §2 packets, buckets, generations, on-main
(§2 own text) · §3 product/records (§3 first paragraph) · §4 time-to-land,
citations, ages (§4a/§4b) · §5 file sets, verdict lines, finding headers
(§5a–§5c) · §5e status vocabulary (§5e preamble) · §6 timeline (each row's
path) · §6b blocker classes (§6b preamble) · §7a runs and wall-clock (§7a) ·
§7b pins (§7b) · §7c rounds, refusal events, substance (§7c "Definitions") ·
§7d ledger items and landings lost (§7d "Definition").

### Closing clock and state

Measurements taken 2026-09-23T21:01Z → 2026-09-24 (this file's last edit);
`HEAD` stayed `d4cc1e36` and `origin/main` stayed `187deac9` at every check.
This file is the only path this investigator wrote in the repository
(`evidence/maps/integration-gap-2026-09-24.md`); scratch scripts and extracts
went to the session scratchpad outside the tree. No product module was imported
or run; no oracle, docker, network or launcher was invoked; no walled path was
opened, listed or hashed; no key or person-data appears above.
