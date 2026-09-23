# Integration order — the preserved work of 2026-09-14 → 09-24, mapped onto `main`

*An investigator's map, 2026-09-24. Report-only. This is the one file this run
writes; nothing else in the tree, in git, or in configuration was changed by it.*

## 0. Who wrote this, from where, under what walls

**Who.** An independent INVESTIGATOR (Claude Fable 5.1, worker id 4414), spawned by
the accountable hand; report-only under THE LAWS. Not the maker of any packet it
maps, not the door of any. Every statement here is a claim for a later checker,
never an instruction. **A previous investigator with this brief died after writing
only the header of this file; this run overwrote that file from scratch** (its
header, 3,479 bytes, carried no findings). Nothing of the earlier text is reused.

**Where.** Worktree `/Users/deepankerseth/Work/Libration AI Platform/.claude/worktrees/new-session-10d07a`,
branch `claude/checkpoint-continuation-20260923`.

**Tips, pasted at start (tip gate), 2026-09-23T21:00:20Z UTC:**

```
$ git rev-parse --short HEAD
d4cc1e36
$ git rev-parse --short origin/main
187deac9
$ git log --oneline -1
d4cc1e36 exchange: the enabling-only successor of the source12 worker adapter, bound to the audited dispatch11 PASS, with a recorded latency-state launch control
$ git status --short
?? evidence/maps/integration-order-2026-09-24.md
?? exchange/inference-whole-pass-2026-09-23/precheck/precheck-monitoring-wait-source12-v1-20260923T203730Z.txt
?? exchange/journey2-wiring-2026-09-24/
```

Both tips match the brief (`d4cc1e36`, `187deac9`); the gate passes. HEAD did not
move during this run (re-read at the end; see the Accounting). Two untracked items
besides this file were present: the accountable hand's in-flight
`exchange/journey2-wiring-2026-09-24/DESIGN-INVESTIGATION.md` (180 lines when read;
ends at its §2.11, no design section yet) and one pre-check capture. Both are read
as untracked, never as landings.

**Walls honoured.** Never opened, listed or hashed: `sheets/`,
`exchange/founder-lane/`, `exchange/sealed-lane/`, anything named `*DOSSIER*`,
`crucible/ANSWERS*`, any `.env`, `~/Work/Libration Docs`,
`~/Work/libration-campaign/build/` (the four parked packages — p0, item1, restraint,
doctrine — are cited only by what repository files and the two notes below SAY
about them), `~/.codex` (packets citing `~/.codex/worktrees/c380` paths were read
from the same-named copies in this tree). No key and no person-data is printed
here. Mid-run the launching agent named two files OUTSIDE the walled `build/`
directory as readable: `~/Work/libration-campaign/NOTE-FOR-THE-OTHER-HAND-2026-09-23.md`
and `~/Work/libration-campaign/RESUME-2026-09-23.md`. Both were read (the RESUME by
grep, its board and its last entries; never whole); nothing under `build/` was
touched. That message also asked me to verify a claimed collision between the
approval cure and P0 on `packages/spine/understand/pipeline.py`; §3 and §A record
that the claim is FALSE for the tracked cure and TRUE for the inference lane.

**Method.** Static only: `git show`, `git ls-tree`, `git diff --stat`, `git log`,
`git cat-file -e`, file reads, patch-header parsing (`--- a/`, `+++ b/`,
`diff --git` lines; never applied to any tree), sha256 over file bytes and over
`git show <ref>:<path>` output, and stdlib python for tallies. Five scripts ran, all
in the session scratchpad outside the repository: a packet inventory, a
product-path extractor, a files-tree-versus-`origin/main` delta, a verdict
harvest, and a byte-lineage resolver. No tests, no docker, no psql, no network, no
product imports, no launcher.

**Definitions used throughout.**

- **Dated entry**: a directory or file under `exchange/` whose name carries a date
  of 2026-09-14 or later. Count at first listing: **159** = 153 directories + 6
  top-level files (`BUILDOUT-CONTINUATION-2026-09-15.md`,
  `CMMS-REFERENCE-QUALIFICATION-2026-09-14.md`, `FORK_Q13_2026-09-24.md`,
  `FOUNDER-DECISIONS-2026-09-24.md`, `INTEGRATION-AUTHORITY-REVIEW-2026-09-19.md`,
  `untimed-confirmation-ratification-request-2026-09-14.json`).
- **Product path**: a path under `packages/`, `db/`, `web/`, `evals/`, `scripts/`,
  `infra/`, `tools/` or `.github/`.
- **Product packet**: a dated directory that proposes bytes for a product path,
  by (a) a patch whose headers name the path, (b) a `files/` tree holding the path,
  or (c) a `BINDINGS`/`SELECTION`/`PREDECESSORS` json that maps a product module
  (`packages.spine.worker` → `packages/spine/worker.py`) to a candidate file. By
  (a)+(b): **60** directories. By (c) only: **26** more (the 2026-09-19 → 09-23
  lane). Product packets in all: **86** of 153. The other 67 are documents, runs,
  reviews or witnesses with no proposed product bytes (listed in §2.9).
- **Own delta**: the paths a packet's own patch changes (`own-delta.patch`,
  `candidate.patch` headers). **Composition**: every path a packet's `files/` tree
  or `source-manifest.json` selects, including bytes inherited from parents.
  Composition manifests' `composition` field is a lane label (`correction`,
  `quarantine`, `reader`, …), NOT an own-versus-inherited marker; own deltas were
  taken from patches, never from that field.
- **Effective delta versus `main`**: for a `files/` tree, the paths whose bytes
  differ from `origin/main`'s blob (`modified`) or have no blob there (`new`).
  Measured by sha256, per tree.
- **Base**: the bytes a packet recorded as its inputs (`source_sha256` in its
  manifests), resolved to `main@eb18e296`, to HEAD's G-1 blobs, or to the packet
  that produced them (a sha256 index over every `.py/.tsx/.ts/.sql/.css/.yml/.sh/.cjs/.mjs`
  file under the dated packets, 24,552 files walked, product-like extensions
  hashed).
- **Independent verdict**: a review or audit file inside a packet whose author
  states it made none of the reviewed bytes and which carries an outcome word
  (APPROVE/APPROVED/SAFE TO LAND/ACCEPT/PASS versus REFUSE/REFUSED/NOT SAFE TO
  LAND/NOT APPROVED/FAILED). Quoted verbatim with the file's sha256 prefix (first
  12 hex of the whole file's bytes, recomputed here).
- **Maker-only claim**: an outcome asserted by the packet's own maker with no such
  independent file.
- **Exists on `origin/main`**: `git cat-file -e origin/main:<path>` succeeds at
  `187deac9`.
- **Conflict with `main` now**: the packet modifies a path whose `origin/main` blob
  differs from the blob the packet recorded as its base, or whose
  `git log origin/main -- <path>` shows a commit after the packet's base commit.

*(Sections below are appended as they are finished, so a stopped run still leaves
evidence. Each carries its own sources.)*

## 1. The ground, as measured — what every landing unit below stands on

### 1.1 `main`, the merge-base, and what moved between them

- `git merge-base origin/main HEAD` = `eb18e296d91b619dfa7359eb26694c789e6d84c7`
  (#166, 2026-09-13). `main` has moved by exactly **two** first-parent commits
  since: `92c19335` (2026-09-16, #171, the 09-15 rulings record) and `187deac9`
  (2026-09-23, restraint: "a landing's authority becomes a declared basis, and a
  deterministic checker enforces it"). Instrument: `git log --first-parent
  --since=2026-09-13 --format='%h %ad %s' --date=short origin/main`.
- `git diff --stat eb18e296 origin/main -- packages db web evals scripts infra tools .github`
  = **8 product files, all restraint's**: `.github/workflows/door.yml`,
  `evals/check_landing.py` (new, 1,212 lines), `packages/spine/tests/test_check_landing.py`
  (new), `test_landing_control.py`, `test_session_tool.py`, `scripts/land.sh`,
  `tools/door.py`, `tools/session.py`. **No packet mapped below touches any of the
  eight** (path index, §A) — so for every other product path, "differs from
  `origin/main`" and "differs from `eb18e296`" are the same test.
- Migrations on `origin/main` end at `0123_the_second_ratification_names_the_first.sql`
  (123 files; `git ls-tree --name-only origin/main db/migrations/ | wc -l`). HEAD
  has 124: the same 123 plus `0125_the_review_opening_stays_private.sql`; **no
  0124 anywhere in this tree**.

### 1.2 G-1 on this branch — the only product bytes outside `exchange/`

`git diff --stat eb18e296 HEAD -- packages db web evals scripts infra tools .github`
= **16 files, +1,088/−70**:

| path | on `origin/main`? | HEAD blob (sha256 prefix) | `eb18e296` blob |
|---|---|---|---|
| `db/migrations/0125_the_review_opening_stays_private.sql` (+19) | no | `3218d2049d68` | absent |
| `packages/spine/api/console_api.py` | yes | `bf25e61fff33` | `144268513abd` |
| `packages/spine/approval_lock.py` (+61) | no | `ad4b2ba1e1a3` | absent |
| `packages/spine/criteria/people.py` | yes | `ce674b779649` | `2e243784c103` |
| `packages/spine/notify/approval_review.py` (+91) | no | `7b025c2be983` | absent |
| `packages/spine/notify/compose.py` | yes | `b5d937254916` | `297172287f35` |
| `packages/spine/tests/test_approval_review.py` (+474) | no | `dffe6c38b5c9` | absent |
| `test_console_approve.py`, `test_console_reject.py`, `test_full_loop_rehearsal.py`, `test_living_loop.py`, `test_notify_compose.py`, `test_reason_visible.py` | yes | (modified) | — |
| `web/src/console/ApprovalReview.test.tsx` (+89) | no | `cf6d42b4e3bb` | absent |
| `web/src/console/CaseRoom.test.tsx`, `web/src/console/CaseRoom.tsx` | yes | `058e6bffc2e2`, `a0b5db147025` | `f2da3e24d49b`, `98bac2ce61e5` |

The 0125 file adds one nullable 32-byte column `review_opening` to
`spine.approvals` and self-records version `0125` (`git show HEAD:db/migrations/0125_…`).
**The tracked G-1 delta touches none of P0's or item 1's files**:
`git diff --name-only eb18e296 HEAD -- packages/spine/understand packages/spine/store/envelope.py packages/spine/route packages/spine/walk.py packages/spine/verification.py db/apply_harness.py packages/spine/tests/test_access_matrix.py packages/spine/tests/test_console.py packages/spine/tests/test_migrations.py packages/spine/tests/test_tenant_coherence.py packages/spine/tests/test_understand.py`
prints nothing. The claim relayed to me that "the approval cure collides with P0 on
`packages/spine/understand/pipeline.py`" is therefore **false for the tracked
cure** and **true for the inference lane** (§2.7, §A).

G-1's last full oracle is RED: `evidence/captures/approval-review-oracle-cure-2026-09-14.txt`
line 26 `statespec-shards: RED ❌ · 118 modules · 2254 tests`, line 39 `== RESULT: RED ❌ ==`;
the cause, per `exchange/checkpoint-2026-09-23/TRACKED-WORK-REVIEW.md:77`, is the
console sentence guard refusing `Audience evidence for this approval` — the D10
boundary (§2.8).

### 1.3 The other hand's queue — prerequisite units, in its own words

Source: `~/Work/libration-campaign/NOTE-FOR-THE-OTHER-HAND-2026-09-23.md` (18
lines, item 4) and `RESUME-2026-09-23.md` ("THE BOARD", lines 28–38; "THE
DONE-LIST", 40–52; entries to 02:28 IST 2026-09-24). File sets, verbatim from
item 4:

| queued landing | files it writes | state per the RESUME |
|---|---|---|
| restraint | the 8 product files of §1.1 + `START_HERE.md`, `evidence/doors/records-door-165.md`, `exchange/RULINGS_2026-09-13.md`, `exchange/THE_HANDOFF.md`, appends `evidence/doors/README.md` | **LANDED** `187deac9`, PR #174, 00:59 IST 2026-09-24 |
| records (09-23 rulings) | `exchange/RULINGS_2026-09-23.md`, ledger, log | window run 00:59 IST; **gate RED 01:15 IST on an environment blocker** (§1.4) |
| doctrine-min | `AGENTS.md`, `CLAUDE.md` | "fully doored, window frozen; holds behind restraint" |
| amendment (**his merge**) | `.github/workflows/door.yml`, `evals/check_landing.py`, `exchange/THE_HANDOFF.md`, `packages/spine/tests/test_amendment_scope.py`, `test_check_landing.py`, `test_landing_texts.py`, `tools/landing_texts.py` | R17f: code door and banner door SAFE TO LAND (02:25–02:26 IST) |
| stamp | `crucible/BOOK_0_MANIFEST.md`, `crucible/boot.sh`, `exchange/THE_HANDOFF.md`, `packages/spine/tests/test_crucible_boot.py` | "parked behind the amendment"; R13 to a new maker (02:28 IST) |
| **P0** | `db/apply_harness.py`, **`db/migrations/0124_a_shreddable_home_for_ai_prose.sql`**, `packages/spine/store/envelope.py`, `packages/spine/understand/pipeline.py`, `packages/spine/understand/runs.py`, `packages/spine/tests/{test_access_matrix,test_console,test_migrations,test_tenant_coherence,test_understand}.py` | "fully doored R24, instrument signed"; "after the stamp" |
| item 1 | `packages/spine/route/apply.py`, `packages/spine/walk.py`, `packages/spine/verification.py`, `packages/spine/understand/pipeline.py`, three test modules (unnamed) | "code rebuilt on P0"; texts/doors after the amendment (ruling 52) |
| evidence landing (PR-6) | `evidence/` reports (117 per Q4 → "All 117, abbreviated") | "after item 1" |
| cure-13 | the thirteen files still teaching the retired rule (Q8) | "one small landing after the evidence landing" |

The order the launching agent relayed (doctrine-min → stamp → amendment → P0 →
item 1 → evidence landing) and the RESUME's 02:28 entry ("the composed FINAL base
(`main` `187deac9` + records + doctrine-min + amendment R17f) … STAMP R13") differ
on whether stamp precedes or follows the amendment. Both put **P0 after the
amendment and before item 1**, which is all this map depends on. Item 3 of the
NOTE: "The landing that takes `0124` also moves census pins that any schema work
moves too; whoever lands second re-derives them: `test_migrations.py` (the
`ENABLE ROW LEVEL SECURITY` anchor and the migration-file count),
`test_access_matrix.py` (surfaces), `test_tenant_coherence.py` (governed foreign
keys, RI triggers), `test_console.py` (the column-grant table)." My grep of
`test_migrations.py` on `main` for a literal file count found only the "COUNTING
TRIPWIRE" comment (line 94); I could not locate the count by grep and record the
NOTE's statement as the other hand's claim. `test_console.py` and
`test_access_matrix.py` on `main` mention `approvals` zero times, so the 0125
column probably moves neither (inference, from two greps).

### 1.4 Two blockers that sit in front of every unit

1. **Q13** (`exchange/FORK_Q13_2026-09-24.md`): "under the conservative reading, no
   hand can land anything until he rules." Rulings 19/27 require a green complete
   oracle; the oracle's person-data scan reads the 43 never-open files.
2. **This worktree reds his gate.** `RESUME-2026-09-23.md`, 01:15 IST entry:
   "`gate: spine-statespec` … and `gate-check: pii-lint` … both list **268 files
   under `.claude/worktrees/new-session-10d07a/`** in his checkout that 'carry a
   TELEPHONE NUMBER outside 555-01xx' … git ignores the folder via
   `.git/info/exclude:8:.claude/worktrees/`, but the tree-walking suites read the
   filesystem … **no gate on his checkout can pass until that worktree leaves it.**"
   That worktree is this one. So the records landing, and therefore doctrine-min,
   the amendment, stamp, **P0** and item 1 — every prerequisite unit — waits on
   this worktree moving out of his checkout (or on the docketed checker change
   that makes the suites honour git's exclude, which is his merge). This is a
   fact about the ground, not a recommendation; it is recorded here because the
   brief's "once Q13 and P0 clear" cannot happen while it stands.

The same cause bears on every unit below in a second way.
`exchange/FOUNDER-DECISIONS-2026-09-24.md` item 4: the docker-inspect records that
every rehearsal saves carry ten-digit limits that `pii.py`'s `PHONE` over-refuses;
"such values are in 95 of the 112 run records committed on the work branches";
"any landing that adds one of these records unedited goes RED. Evidence is never
edited to satisfy a guard." Its recommendation (a): raw run records stay on pushed
evidence branches; `main` receives the product change with its reviews and outcome
reports, which bind the raw records by sha256. **Consequence for this map: no
unit may be cut from this branch wholesale; each is cherry-picked product bytes
plus review/outcome files, on a fresh branch from `main`.** (`evals/check_landing.py`
on `main` applies the same guard to added lines: check 5, `check_person_data`,
lines 843–918, using `packages/spine/pii.py` with the `_VERBATIM_RECORD` exemption
table.)

### 1.5 The merge bar every unit is measured against

- `exchange/THE_HANDOFF.md` §4.3 on `main`: one command, `scripts/land.sh`, which
  runs the complete oracle locally, then commits, pushes and opens the pull
  request; a healthy landing shows `RESULT: GREEN`, `BINDING HOLDS` twice, a
  `pull/<n>` line. §4.6: records door SAFE, ten check runs `completed|success`,
  `OPEN · CLEAN`; "Never `--admin`. Never `--auto`." Ruling 57 of 2026-09-23 (per
  the NOTE, item 7): the hand merges with `--rebase --delete-branch`.
- Ruling 27 (as `founder-rulings-followthrough-2026-09-15/README.md` records the
  founder's 15 September bar, and as ruling 46 restates it): "oracle/tests green,
  declared retrievable basis, no actual judging refusal, and two approving
  reviewers who built none of the change. Checker/safeguard changes remain his
  merge." Ruling 40: `evals/check_landing.py` is a required status check
  (confirmed "since 2026-09-23 18:30 IST" by the NOTE, item 7). Ruling 41: three
  trailers on every commit. Ruling 44: "P0 keeps 0124; Codex renames to 0125";
  `test_migrations.py` L3 on `main`: "migration files are gaplessly numbered and
  each records itself in spine.schema_migrations". Ruling 42 (restraint before
  Codex's first merge) is satisfied by `187deac9`.
- What counts as a checker change (his merge): `evals/check_landing.py`,
  `evals/check_pins.py`, `.github/workflows/*.yml`, `tools/door.py`, and — per
  answer 29 as `wording-enactment-2026-09-14` records it — the D10 console-string
  guard. Three packets below touch those paths (§2.8).

## 2. Every product packet: paths, base, migrations, verdict, supersession, conflict

The 86 product packets fall into eight lanes by lineage. Each table gives, per
packet: the **own delta** (paths its own patch changes; `+` marks a path absent on
`origin/main`), the **base** (resolved as defined in §0), **migrations** it adds,
the **latest independent verdict** (file, sha256 prefix, words quoted), what
**supersedes** it, and the **conflict with `main` now**. "G-1 bytes" means the
packet recorded HEAD's G-1 blobs as its inputs for the G-1 file set (with
`test_approval_review.py` at its pre-rename version `3f85fef7a19f`, the one that
asserted ledger version 0124). Two mechanical facts hold across the server and
tenant lanes and are not repeated per row: **(i)** for every one of those packets
the recorded base for the G-1 file set matched HEAD's G-1 blobs and matched
`main@eb18e296` zero times (script output, §0 method; e.g.
console-server-composition 24 matches, dispatch-recovery-implementation 40,
r6-freeze-review-binding 42, terminal-hold-invariants 21, r6-dispatch-server 3,
r6-last-inch-binding 3); **(ii)** none of their paths moved on `main` since
`eb18e296`, so the only conflict with `main` now is the one every G-1-based packet
shares: **G-1 is not on `main`**.

### 2.1 Lane S — the console server stack (base: G-1; all 2026-09-14/15)

Parent order per each packet's `source-manifest.json` `parents` map (script
output, §0): r6-notice-review-binding ⊃ r6-dispatch-server ⊃ r6-last-inch-binding;
r6-holds-review-binding; r6-freeze-review-binding; correction-audience-anchor;
quarantine-review-binding (server-v2) and quarantine-proposed-reason →
**console-server-composition v3** → r3-receipt-engagement v2 →
correction-staging-receipt → report-origin-access-foundation; console-server-composition
→ {tenant-transaction-gate-coverage, tenant-session-integration,
dispatch-recovery-implementation, member-report-binding}.

| packet | own delta (product paths) | base | migrations | latest independent verdict | superseded by | conflict with `main` now |
|---|---|---|---|---|---|---|
| `r6-last-inch-binding-2026-09-14` | `api/console_api.py`, `notify/restore_reach.py`, `notify/restore_reach_review.py`, 4 tests | G-1 bytes (3) + main (2) | none | `independent-review-one.md` [`dee1a28d5fdf`] "SAFE TO LAND" (one reviewer found) | r6-dispatch-server carries it | G-1 not on main |
| `r6-dispatch-server-2026-09-14` | `api/console_api.py`, `console/dispatch_review.py`+, `notify/restore_reach.py`, `notify/restore_reach_review.py`+, 6 tests (10 paths) | G-1 bytes (3) + main (3) | none | `reviewer-one/REVIEW.md` [`ac2a23d04639`] "no material defect found in the four-file Dispatch delta"; `independent-review-two.md` [`758ff28c90b1`] "SAFE TO LAND" | composed into r6-notice-review-binding and console-server-composition | G-1 not on main |
| `r6-notice-review-binding-2026-09-14` | `api/console_api.py`, `console/dispatch_review.py`+, `notify/compose.py`, `notify/freeze.py`, `notify/notice_action_review.py`+, `notify/restore_reach*.py`, 11 tests (18 paths; "All ten targets of r6-dispatch-server … are included", README:11) | G-1 bytes (7) + main (4) | none | `reviewer-one/independent-review.md` [`a761d3e4afec`] "ACCEPT for the bounded server-cure review scope on the exact composition below. No material defect established."; `reviewer-two/…` [`cc097670ea95`] "SAFE TO LAND" | console-server-composition v3 | G-1 not on main |
| `r6-holds-review-binding-2026-09-14` | `api/console_api.py`, `console/holds_review.py`+, `escalation.py`, `notify/lifecycle.py`, `protect.py`, 3 tests (8 own; composition also carries historical `0125_the_switch…`) | G-1 bytes (7) + main (11) | carries `0125_the_switch_names_its_actual_episode.sql` from freeze (not own) | `reviewer-one/…` [`02f8e0aa8ff6`] "Bounded code verdict: APPROVE the eight-file delta with the controlling CONTRACT-PRECISION.md below"; `reviewer-two/…` [`ab2855480ef3`] "Bounded source-review verdict for the exact eight-file delta: SAFE TO LAND" | console-server-composition v3 | G-1 not on main |
| `r6-freeze-review-binding-2026-09-14` (core → v2 → posture-cure/v2 → composition-v2) | `db/migrations/0125_the_switch_names_its_actual_episode.sql`+, `api/console_api.py`, `console/dispatch_review.py`+, `console/freeze_review.py`+, `console/posture.py`+, `notify/compose.py`, `notify/freeze.py`, `notify/notice_action_review.py`+, `notify/restore_reach*.py`, 15 tests (25 paths) | G-1 bytes (7) + main (7) | **0125 (historical number; collides with G-1's 0125)** | core: `reviewer-two/…` [`dca81308d45e`] "NOT SAFE TO LAND" → `reviewer-two/v2/…` [`1d84958d5e4c`] "SAFE TO LAND within this explicitly bounded core review only"; posture-cure/v2: `reviewer-one` [`ce4226fff237`] "APPROVE the four-file posture delta for technical correctness", `reviewer-two` [`a83dd8403e65`] "ACCEPT this bounded posture candidate for the inspected default-deferred caller paths" | console-server-composition v3 | G-1 not on main; migration number taken by G-1 |
| `correction-audience-anchor-2026-09-15` | `db/migrations/0127_correction_snapshot_origin.sql`+, `correction_origin.py`+, `criteria/people.py`, `notify/compose.py`, `notify/confession.py`, `notify/send.py`, `tests/test_c1c_uuid_identity.py`+, `tests/test_correction_origin.py`+ (8) | G-1 bytes (8) + main (16) | **0127 (historical)** | `reviewer-one/…` [`e3d159e2885d`] "Bounded APPROVE of the eight-file delta at the bytes below. No material defect found in this slice."; `reviewer-two/…` [`4fb6c466ef50`] "Bounded APPROVE of the submitted eight-target correction origin/anchor delta" | console-server-composition v3 | G-1 not on main |
| `quarantine-review-binding-2026-09-15` (server-candidate → server-v2) | `api/console_api.py`, `console/quarantine_review.py`+, `intake/damper.py`, `tests/test_console_quarantine.py`+, `tests/test_quarantine_review.py`+, `tests/test_quarantine_review_privacy.py`+ (6) | G-1 bytes (7) + main (13) | none | server-candidate `reviewer-two/REPORT.md` [`752eef6abf7a`] "NOT APPROVED for the frozen five-target delta" → server-v2 `reviewer-one/REPORT.md` [`c6a58b149383`] "APPROVED for this exact two-target successor cure"; `reviewer-two/REPORT.md` [`86ba1e82da10`] "APPROVE the two-target v2 redaction cure within this review's scope" | console-server-composition v3 (server); Lane W (client) | G-1 not on main |
| **`console-server-composition-2026-09-15` v3** (the server tip) | 54 paths: 28 modified vs main, 26 new — every server path above plus `notify/lifecycle.py`, `route/apply.py`, `triage/ratify.py`, `terminal_holds.py`+, `intake/damper.py`, `console/notice_read.py`+ and 29 tests | main (20) + G-1 bytes (8) + parents | **0125, 0126, 0127 (historical numbers)** | v1 `reviewer-one/v1-review.md` [`ed27fd5fb5dd`] "REFUSE the submitted v1 test integration" → v3 `reviewer-one/independent-review.md` [`00adbe84b114`] "Bounded APPROVE of the exact composed server and v3 test-integration correction"; `reviewer-two/…` [`6c6d169111b2`] "APPROVE this exact composition and three-test fixture successor" | — (tip) | G-1 not on main; `route/apply.py` collides with **item 1**; three migration numbers need renumbering (§B) |
| `terminal-hold-invariants-2026-09-15` (guard v2 + state) | `db/migrations/0126_committed_cards_keep_their_holds.sql`+, `api/console_api.py`, `console/holds_review.py`, `notify/notice_action_review.py`, `route/apply.py`, `terminal_holds.py`+, `triage/ratify.py`, 5 tests (12) | G-1 bytes (7) + main (14) | **0126 (historical)** | guard/v2 `reviewer-one` [`7b9fe536444f`] "Bounded approval: v2 resolves my v1 P2 test-discovery finding"; `reviewer-two` [`1d3b4de2df2b`] "SAFE TO LAND for the exact storage/protocol/test-integration candidate … not approval to deploy the guard by itself"; state `reviewer-one` [`2668cccf11c4`] "APPROVE — bounded actual-state engine preparation"; `reviewer-two` [`526c0d5621e3`] "ACCEPT the bounded four-target engineering delta" | composed into console-server-composition | G-1 not on main; `route/apply.py` ⟂ item 1 |
| `r3-receipt-engagement-2026-09-15` v2 | `db/migrations/0128_fold_outcomes_keep_their_actual_source.sql`+, `store/fold.py`, `store/fold_receipts.py`+, `tests/test_fold_receipts.py`+ (4) | main (21) + G-1 bytes (8); parent console-server-composition | **0128 (historical; 4 distinct byte versions of this filename exist across 5 packets)** | `reviewer-one/…` [`9704873da55e`] "Bounded APPROVE of manifest 8e6f7e69…"; `reviewer-two/REPORT.md` [`e1aadd2db34c`] "APPROVED for the exact four-target receipt foundation" | correction-staging-receipt builds on it | G-1 not on main |
| `correction-staging-receipt-2026-09-15` | `notify/correction.py`+, `tests/test_correction_receipt.py`+ (2) | parent r3-receipt-engagement | none of its own | `reviewer-one/…` [`bbdb40eaa31d`] "Bounded APPROVE of the exact two-target producer change"; `reviewer-two/REPORT.md` [`e3bbdb9dd54f`] "APPROVED for the exact two-target producer change" | report-origin-access-foundation builds on it | G-1 not on main |
| `correction-issuance-workflow-2026-09-15` storage-v2 | `db/migrations/0129_correction_operations_keep_their_input.sql`+ (and its successor spelling `0130_…`), `notify/correction_operations.py`+, `tests/test_correction_operations.py`+ | parent correction lane | **0129 → 0130 (two byte versions each)** | storage-review-one [`323b0f226626`] "REFUSED — P1" → storage-v2 `reviewer-two/REPORT.md` [`da0bf3b688dc`] "BOUNDED APPROVE — no landing authority"; `reviewer-one/…` [`482101b93ecc`] (verdict word not captured by my grep; the workstream map records two approvals) | — | G-1 not on main |
| `report-origin-access-foundation-2026-09-15` v2/v3 | `db/migrations/0131_report_origins_do_not_move.sql`+ (4 byte versions across 2 packets), `tests/test_console.py`, `tests/test_report_origin.py`+, `tests/test_report_visits.py`+ | main (1) + parent correction-staging-receipt | **0131 (reserved allocation)** | v2 `reviewer-one/REPORT.md` [`74fa631613e4`] "REFUSED — P2 test integration" → v3 `reviewer-one/REPORT.md` [`e72f4cb158db`] "Bounded approval of this test-discovery cure. My v2 F1/P2 refusal is resolved"; v3 `root-review/REPORT.md` [`8231f6f712be`] "BOUNDED APPROVE of the one-file test-discovery cure" (root, the maker's own lineage); v2 `reviewer-two/REPORT.md` [`3c447fa2f8c0`] (no verdict line captured; map: "BOUNDED APPROVE") | — | **`tests/test_console.py` collides with P0**; "The full narrow-maintenance-role migration still fails at the existing tenants RI hardener" (map A-3, uncured) |
| `dispatch-recovery-implementation-2026-09-15` v1→v4 | `notify/send.py`, `notify/dispatch.py`, `worker.py`, `notify/compose.py`, `tests/test_dispatch_recovery.py`+, `tests/test_dispatch_record_isolation.py`+ | main (23) + G-1 bytes (8); parents console-server-composition, migration-numbering-successor, r3-receipt-engagement | none of its own (composition carries 0125–0128) | `reviewer-one/…` [`e4b2262e1af4`] "REFUSED"; v2 `reviewer-two/REPORT.md` [`99585f9d0a65`] "REFUSED — partial cures do not establish complete recovery"; v3 `reviewer-one` [`63cb601916f0`] "REFUSED / P1", `reviewer-two` [`5c8db9a4eb60`] "NOT SAFE TO LAND"; **v4 `reviewer-two/REPORT.md` [`b4bfa53a0e6f`] "FULL DISPATCH: NOT SAFE TO LAND"**; v4 `reviewer-one/REPORT.md` [`8069090df792`] (no verdict word matched my grep; the decision log records a 9/9 runtime recheck of the narrow UUID cure) | `dispatch-wire-boundary-2026-09-15` (design only; "no implementation or runtime was started") | **REFUSED as a whole**; touches `worker.py` (⟂ inference lane, member-system-proof-worker) |
| `member-report-binding-2026-09-15` | `tests/test_member_report_binding.py`+, `tests/test_member_report_lock_wait.py`+, plus 1 modified/2 new in its own `files/` (the member cookie binding at `POST /api/reports`) | a 41-path composition (`baseline-source01/repo/…`) of console-server-composition v3, r3-receipt v2, report-origin v2, tenant-transaction-foundation, tenant-session-integration, member-session-foundation backend, session-claim-uuid-cure **and `r3-intake-engagement iteration-06`** | carries 0125–0128 and 0131 | `review-one/REVIEW.md` [`fb61cb2d97d7`] "APPROVED FOR BOUNDED PREPARATION"; `review-two/REVIEW.md` [`87339b2ef56b`] "APPROVED FOR BOUNDED PREPARATION"; "neither reviewer executed API/DB tests" (map A-3) | — | **its recorded base includes the STOPPED R3 engagement iteration-06 bytes** (`app.py`, `intake/*`, `route/apply.py`, `triage/release.py`) — not landable as composed |
| `migration-numbering-successor-2026-09-15` | 7 renumbered files `0126_the_switch…`, `0127_committed_cards…`, `0128_correction_snapshot_origin`, `0129_fold_outcomes…`, `0130_correction_operations…` (+ `test_approval_review.py`, `test_terminal_holds.py` number edits) | the frozen 09-15 stack | the successor numbering (§B) | none — "This manifest therefore carries no approval or landing verdict"; "has not been applied or tested as a migration sequence" (README) | — | overlay, not a landing |

### 2.2 Lane T — the tenant transaction units (base: console-server-composition v3 → G-1)

| packet | own delta | base | verdict | note |
|---|---|---|---|---|
| `tenant-transaction-foundation-2026-09-15` | `tenancy.py`, `tests/test_tenant_transaction.py`+ | main's `tenancy.py` (only 3 packets touch it) | **no review file in the packet** (harvest); maker 29/29, "harness is explicitly packet-only" (map F-1) | maker-only |
| `tenant-transaction-gate-coverage-2026-09-15` | `tests/test_tenant_transaction.py` | foundation + console-server-composition + numbering | `verification.json` 29/29 (maker); no review file | maker-only |
| `tenant-session-integration-2026-09-15` v2 | `api/console_api.py`, `api/db.py`, `api/session.py`, `tenancy.py`, `tests/test_approval_review.py`, `tests/test_notice_action_review.py`, `tests/test_session_transactions.py`+, `tests/test_tenant_transaction.py` (8) | console-server-composition + foundation + gate-coverage | v1 `reviewer-three/REPORT.md` [`cbb94ba9f8eb`] "REFUSED — P2 ordinary regression integration" → v2 `reviewer-three/REPORT.md` [`6bb21fae4097`] "APPROVED for the bounded tenant/session integration source scope"; v2 `reviewer-one/REPORT.md` [`02b1fadffec7`] (no verdict word matched; map: "ReviewerONE ran36/36") | edits G-1's `test_approval_review.py` |
| `session-claim-uuid-cure-2026-09-15` | `api/session.py`, `tests/test_session_claim_uuid.py`+ | tenant-session-integration | `reviewer-two/REPORT.md` [`e0784df65c23`] "APPROVED for the exact two-target incremental delta"; `reviewer-one/REPORT.md` [`7c81e05a5310`] (no line matched; map: two approvals) | |
| `dispatch-tenant-unit-2026-09-15` v2 | `api/console_api.py`, `tests/test_console_dispatch.py`, `tests/test_dispatch_transactions.py`+ | tenant-session-integration | v2 `reviewer-two` [`811204360ec2`] "APPROVED for the current cumulative three-target Dispatch delta"; `reviewer-three` [`d81b2c295e51`] "APPROVED within the cumulative three-target scope"; `reviewer-one` [`2f1568f15bc9`] "P1 CLOSED … bounded runtime cure APPROVED. This is not whole-delta maker-of-none approval" (authored two adopted tests) | two non-author approvals stand |
| `dispatch-session-integration-2026-09-15` | composition: `console_api.py`, `session.py`, 3 tests | dispatch-tenant-unit + uuid cure + tenant-session | `reviewer-one/REPORT.md` [`a71a4466014b`] "APPROVED within scope" | **one** reviewer |
| `holds-tenant-unit-2026-09-15` v2 | `api/console_api.py`, `tests/test_console_holds.py`, `tests/test_holds_review.py`, `tests/test_holds_transactions.py`+ | dispatch-session-integration | v2 `reviewer-one` [`d43d01bf9aa8`] "APPROVED for the bounded cumulative four-target successor"; `reviewer-two/REVIEW.md` [`bd8bf901e8b3`] "APPROVED for the cumulative four-target Holds delta" | |
| `freeze-tenant-unit-2026-09-15` | `api/console_api.py`, `tests/test_console_freeze.py`, `tests/test_freeze_review.py`, `tests/test_freeze_transactions.py`+ | dispatch-session-integration | `reviewer-one/REPORT.md` [`6574652f9634`] "APPROVED for this bounded four-target delta"; `reviewer-two/REVIEW.md` [`a8481e02b968`] "APPROVED for the four-target Freeze tenant-unit delta" | |
| `holds-freeze-integration-2026-09-15` | `api/console_api.py` | holds + freeze units | `reviewer-one/REPORT.md` [`555772855339`] "APPROVED for the exact bounded composition" | **one** reviewer |
| `restore-reach-tenant-unit-2026-09-15` v2 | `api/console_api.py`, `tests/test_console_escalations.py`, `tests/test_restore_reach_review.py`, `tests/test_restore_reach_transactions.py`+ | dispatch-session-integration | v1 `reviewer-one` [`f7f3996b6855`] "REFUSED for the submitted current-authority boundary" → v2 `reviewer-one` [`704d9c255e48`] "SAFE TO LAND"; v2 `reviewer-two` [`06f0c7152d1e`] "bounded APPROVE" | |
| `overflow-error-classification-2026-09-15` v2 | `console/quarantine_review.py`, `intake/damper.py`, `tests/test_overflow_error_classification.py`+ | dispatch-session-integration | v1 [`e9579efa5ea5`]/[`ce4be179c558`] REFUSED → v2 `reviewer-one` [`7447eb4c8691`] "APPROVED for the exact cumulative three-target delta over common61. Original refusal R1 is resolved"; `reviewer-three` [`6d0fbbf4909d`] "PASS for the frozen cumulative three-target candidate"; `reviewer-two` [`402df8b660dc`] (no line matched) | the consume-operation cure (A-6) is not built |
| `quarantine-tenant-unit-2026-09-15` | `api/console_api.py`, `tests/test_quarantine_transactions.py`+ | dispatch-session-integration | no review file; README: "not ready for adoption on the existing application role" (grant prerequisite) | **not ready** |
| `console-tenant-units-integration-2026-09-15` (the tenant tip) | `api/console_api.py` own; patch names 12 tests | dispatch-session + holds-freeze + overflow v2 + restore-reach v2 | `reviewer-one/REPORT.md` [`eab762bc6aa1`] "APPROVED for this exact bounded composition. No material composition defect" | **one** reviewer |

### 2.3 Lane W — the web console stack (base: G-1's web files at a packet-produced version)

**Base.** Every web packet's recorded inputs for `web/src/console/CaseRoom.tsx`,
`CaseRoom.test.tsx` and `ApprovalReview.test.tsx` resolve to bytes produced inside
the lane (`170e7364f5d7`/`35a9f654f84e`, `c00be7a03b58`/`0383f1445ed3`,
`5a2baaf11adc`), never to `main@eb18e296` (`98bac2ce61e5`, `f2da3e24d49b`, absent)
and never to HEAD's G-1 (`a0b5db147025`, `058e6bffc2e2`, `cf6d42b4e3bb`). The three
red-first G-1 commits carry `CaseRoom.tsx` unchanged from `main` and
`ApprovalReview.test.tsx` as an empty file then `d27edd27da17`; the snapshot
`eed41a66` carries HEAD's versions. `r6-notice-client` (README:11–14) composed the
D10 product cure and "its CaseRoom intentions" over G-1's test intentions. **So the
lane's `CaseRoom.tsx`, `CaseRoom.test.tsx` and `ApprovalReview.test.tsx` diverge from
the tracked G-1 and will conflict when the lane is rebased onto a landed G-1**
(inference: three-file textual conflict; the rest of the lane's 70 sources are not
G-1 files). Chain, from each README: r6-freeze-client integration/live-v2 (38
sources) → r6-console-session-propagation v2 (41) → r6-holds-client v3 (50) →
r6-session-recovery-focus v2 (51) → suppression-cause v3 + delivery-failure-honesty
read-error-v2 (59) → console-read-failure (60) and case-read-focus (60) →
console-read-composition (61) → console-row-validation (61 + 6 own) →
quarantine-review-binding client-v2 → quarantine-row-composition (69) → v2 (70) →
**quarantine-proposed-reason (70, the tip)**; r6-notice-client v4, r6-dispatch-client
v4, r6-response-integrity, r6-contact-attempt-retention and r6-native-confirmation v6
are the leaf predecessors folded in below r6-freeze-client.

| packet | own delta (all under `web/src/console/` unless noted) | latest independent verdict |
|---|---|---|
| `r6-notice-client-2026-09-14` v4 | `CaseRoom.tsx`, `CaseRoom.test.tsx`, `ApprovalReview.test.tsx`, `NoticeActions.test.tsx`, `noticeReview.{ts,test.tsx,fixtures.ts}` | v3 `reviewer-two/independent-review-v3.md` [`f6567af84d64`] "NOT SAFE TO LAND" → v4 `reviewer-one/v4/…` [`f18e8f54a227`] "SAFE — NOTICE-SPECIFIC SCOPE ONLY"; `v4/reviewer-two/…` [`aa94d3d7c161`] "Bounded verdict: SAFE TO LAND" |
| `r6-dispatch-client-2026-09-14` v4 | `Dispatch.tsx`, `Dispatch.test.tsx`, `ReviewConfirm.tsx`, `ReviewConfirm.test.tsx`, `dispatchReview.ts` | v1/v2 refused (four reports) → v4 `reviewer-one` [`17b38cddb835`] "ACCEPT the exact v4 Dispatch client"; `reviewer-two` [`2fc83219fa93`] "SAFE TO LAND" |
| `r6-response-integrity-2026-09-14` | `Dispatch.*`, `Escalations.*`, `EscalationsRetention.test.tsx`, `actionResponse.{ts,test.tsx}`, `dispatchReview.ts` | `reviewer-one` [`b1abade342b5`] "ACCEPT for the bounded helper + Dispatch/Contact cure scope"; `reviewer-two` [`18e24d330914`] "SAFE TO LAND" |
| `r6-contact-attempt-retention-2026-09-14` | `Escalations.*`, `EscalationsRetention.test.tsx`, `ReviewConfirm.*`, `console-shell.css` | `reviewer-two` [`b99d4fa7b7aa`] "SAFE TO LAND"; `reviewer-one/REPORT.md` [`d1622de28a17`] (no verdict word matched; map: "No material defect") |
| `r6-native-confirmation-2026-09-14` v6 | `ReviewConfirm.*`, `Escalations.*`, `console-shell.css` | `independent-review-one-v6.md` [`6902f80aae72`] "SAFE TO LAND"; `independent-review-two.md` [`76b1b73aa1be`] "Client v5 is REFUSED" then its appended v6 section "SAFE TO LAND" |
| `r6-holds-client-2026-09-14` v3 | `Holds.tsx`, `HoldsReview.test.tsx`, `holdsReview.{ts,test.ts,fixtures.ts}`, `Holds*Probe.test.tsx`, `HoldsRecovery.test.tsx`, `pythonStripFixtures.ts` (45 paths in its cumulative patch) | v1 [`c13d94555a2e`] REFUSE, v2 [`670c19459ed3`] REFUSE / [`8891b2ecde92`] NOT SAFE → v3 `reviewer-one` [`55aa391992b8`] "ACCEPT for the bounded cancellation-ownership cure"; `reviewer-two` [`0ace342f1bc9`] "SAFE TO LAND" |
| `r6-freeze-client-2026-09-14` integration | `CampusSends.*`, `CampusSendsReadRecovery.test.tsx`, `ConsoleShell.*`, `ConsoleSessionOwnership.test.tsx`, `ShellSessionBoundaries.test.tsx`, `Dispatch.tsx`, `Quarantine.*`, `freezeReview.*`, `freezeFixtures.ts`, `actionResponse.ts`, css | `integration/reviewer-one` [`e45ebe20ee2d`] "A — ACCEPT … B — ACCEPT"; `integration/reviewer-two` [`2a1f2c2db54d`] "A … SAFE TO LAND / B … SAFE TO LAND" |
| `r6-console-session-propagation-2026-09-14` v2 | 37 paths incl. `ConsoleShell.tsx`, `consoleSession.ts`, `SessionPropagation*.test.tsx`, `PublicSessionRevocation.test.tsx` | v1 [`5f9adfbbea6d`] REFUSE → v2 `reviewer-one` [`c3f7e3618605`] "bounded ACCEPT"; `reviewer-two` [`56044a807acb`] "SAFE TO LAND" |
| `r6-session-recovery-focus-2026-09-15` v2 | `ConsoleShell.tsx`, `SessionRecoveryFocus.test.tsx`, `SessionRecoveryCommitGap.test.tsx` | v1 `reviewer-two` [`982e05954584`] "REFUSE … one P2" → v2 `reviewer-one` [`fd3f04ff9bd6`] "APPROVE the exact v2 successor"; `reviewer-two/REPORT.md` [`e229069c3cb1`] "APPROVE the v2 focus-departure correction" |
| `suppression-cause-preparation-2026-09-15` v3/final | `packages/spine/console/notice_read.py`, `tests/test_suppression_causes.py`+, `CaseRoom.*`, `SuppressionCauses.test.tsx`+, `lexicon.ts`, `noticeReview.ts` | v1/v2 `reviewer-two` NOT SAFE TO LAND → v3/final `reviewer-one/REPORT.md` [`5716beba685d`] "APPROVE the frozen v3 query preparation"; `reviewer-two` [`512cbc43edd8`] "Bounded query verdict: SAFE TO LAND" |
| `delivery-failure-honesty-2026-09-15` read-error-v2 | `notice_read.py`, `tests/test_delivery_failure_honesty.py`+, `DeliveryFailure.test.tsx`+, `CaseReadFailure.test.tsx`+, `lexicon.ts`, consumers | v1 `reviewer-one` [`712840162835`] "REFUSE … P2", `reviewer-two` [`550ccfa6d5fd`] "NOT SAFE TO LAND" → read-error-v2 `reviewer-one/independent-recheck.md` [`a8c356f221d2`] "APPROVE the bounded four-target successor delta: my original P2 false-absence finding is resolved"; `reviewer-two` [`6c6a324a21c7`] "SAFE TO LAND" |
| `console-read-failure-2026-09-15` | one test on read-error-v2 (`ConsoleReadFailure.test.tsx`+) | `reviewer-one` [`f26b39936841`] "APPROVE — this bounded preparation delta and exact D10 classification"; `reviewer-two` [`499331e8216b`] "SAFE TO LAND" |
| `case-read-focus-2026-09-15` | `CaseRoom.tsx`, `CaseReadFocus.test.tsx`+ | `reviewer-one` [`21005ee79f92`] "Bounded APPROVE of the two-target focus delta"; `reviewer-two` [`48908cf73bd2`] "ACCEPT this bounded two-target delta" |
| `console-read-composition-2026-09-15` (61) | root's composition of read-error-v2 + case-read-focus; no runtime change | **no review file** (harvest); README: "Two independent reviews of each component candidate, and a native API/browser recheck of the final composition, remain owed" — the components are reviewed above; the composition itself is maker-only |
| `console-row-validation-2026-09-15` | 6 own targets: `consoleRows.ts`+, `ConsoleRows.test.ts`+, `ConsoleRowsRead.test.tsx`+, two consumers, one fixture | **no review file**; README: "Root is the maker; two independent reviews are still owed" (the decision log records one bounded approval of the row delta inside `quarantine-row-composition…/reviewer-one/independent-review.md` [`04da01025902`], whose verdict line my harvest did not capture) |
| `quarantine-review-binding-2026-09-15` client-v2 | `Quarantine.*`, `quarantineReview.{ts,test.ts}`, `quarantineFixtures.ts`, `Quarantine{Generation,Predecessor,Review}.test.tsx` | `client-v2/reviewer-one` [`824b588c115f`] "REFUSE on the remaining P2 wording predicate"; `client-v2/reviewer-two/REPORT.md` [`93416e406272`] "NOT APPROVED for the frozen client-v2 candidate" → cured by the two packets below |
| `quarantine-row-composition-2026-09-15` (69) / `-v2` (70) | byte-exact compositions | `reviewer-two/independent-client-review.md` [`55ec14406fbd`] "NOT SAFE TO LAND within the submitted client composition: F1 below remains"; `reviewer-two/independent-server-review.md` [`013d0c90f075`] "SAFE TO LAND"; v2 has **no review file of its own** |
| **`quarantine-proposed-reason-2026-09-15` (70, the tip)** | one label in Quarantine ReviewFacts; "All 69 other target bodies match the exact parent" (README:26) | `reviewer-one/independent-review.md` [`cd37f42a8387`] "Bounded APPROVE of the one-label correction … This resolves my v2 reason-label refusal only"; `reviewer-two/REPORT.md` [`bb74e130d54c`] "APPROVED for the exact one-label successor"; 685/685 in 23 suites (maker) |

**Landable-as-is verdict for the web tip:** every component carries two
non-builder approvals except `console-read-composition` (composition, maker-only)
and `console-row-validation` (own delta, one bounded approval at most); D10
classification of its new routine strings is owed (§2.8); a native recheck of the
final composition is owed by its own README; and the three-file G-1 divergence
above must be reconciled at rebase.

### 2.4 Lane M — member session, own record, report acceptance, R3 intake

| packet | own delta | base | verdict | conflict / note |
|---|---|---|---|---|
| `member-session-foundation-2026-09-15` backend | `packages/spine/api/member_session.py`+, `tests/test_member_session.py`+ | new files | `review-one/REVIEW.md` [`e67d7cf118f2`] "APPROVED FOR BOUNDED PREPARATION"; `review-two/REVIEW.md` [`8d98cd8d80ec`] same | dead code until `app.py` mounts it (member-report-binding does; §3.11 "adoption is not reach") |
| `member-session-foundation` client (candidate07) | `web/src/ReportPage.tsx`, `ReportPage.test.tsx`, `reportSubmission.ts`, `router.tsx`, `MemberReport.*`, `memberReporting.ts`, `reportSession.ts`, tests, **`web/package.json`, `web/tsconfig.json`, `web/vitest.config.mts`, a `.vite-candidate/…/results.json`** | main's `ReportPage.tsx` | candidate06 refused twice → candidate07 `client-review-one/REVIEW-candidate07.md` [`e1919dc18236`] "APPROVED FOR BOUNDED PREPARATION"; `client-review-two/successor07/REVIEW.md` [`06565e967504`] "APPROVED FOR BOUNDED PREPARATION" | collides with `r3-intake-client` on `ReportPage.tsx`, `reportSubmission.ts`, `package.json`; the config/results files must not land as product |
| member client successors (`member-report-layout-cure`, `member-signin-focus-cure`, `member-return-focus-cure`, password-lifecycle/retry-focus) | member `web/src/` files under candidate trees my extractor did not name (`candidate/`, not `files/`; recorded as an extraction limit) | member-session client | retry-focus [`b3874bdd68d1`]/[`4f24836aa1f0`] APPROVED; sign-in [`584d83bc8b5e`]/[`ba34ac8e376f`] APPROVED; return-focus successor03 [`a5e7d9977a50`]/[`5e86c3d79321`] APPROVED; password-lifecycle [`6895642ac67f`]/[`808f7e1714da`] APPROVED; logout-focus `review-two` [`d370cb18fbb2`] REFUSED (cured by retry successor) | one stack; lands with the member client |
| `member-own-record-foundation-2026-09-15` backend | `api/member_record.py`+, `tests/test_member_record.py`+, `tests/test_member_record_correction.py`+ | new files | `backend/review-one/REVIEW.md` [`6b132000e85f`] "REFUSED" → `successor01` [`4d7fea0144fe`] "APPROVED FOR BOUNDED PREPARATION"; `review-two/successor01/REVIEW.md` [`04654ca7fc0d`] (no verdict word matched); client [`8a0c0744cad4`]/[`065e0cdfd718`], presentation [`8f493282dbdc`]/[`ca0f994710ef`], host [`d46c3e4dfe75`]/[`a56df56a59fb`] all APPROVED | depends on E-1 proof, F-1, migrations (map A-2) |
| `report-text-boundary-2026-09-15` | `packages/spine/api/app.py` (NUL / lone-surrogate refusal) | candidate `app.py` differs from main (base sha not recorded in a manifest I could resolve) | `reviewer-two/REVIEW.md` [`32da9ab37af6`] "PASS within the direct `POST /api/reports` candidate boundary"; `source-review/CANDIDATE-REVIEW.md` [`32a9c8e9a0ba`] "APPROVE for the bounded `POST /api/reports` compatibility cure" — both "zero independent runtime executions" (map A-3) | `app.py` ⟂ r3-intake-engagement (stopped), member-report-binding, intake-api-source-owner |
| `member-binding-extra-checks-2026-09-15` | reviewer-authored probes only | — | evidence [`d20e3c5f…`] | no product bytes of its own |
| `r3-intake-client-2026-09-15` v5 | `web/src/ReportPage.tsx`, `ReportPage.test.tsx`, `reportSubmission.ts` (+ the same config files as the member client) | main | v1 [`9c2feb659345`]/[`655c905710b5`] REFUSED → v5 `reviewer-one/REPORT.md` [`73cd48e223e8`] "SAFE for this bounded candidate"; `reviewer-two/REVIEW.md` [`a9da4ba76c6e`] (verdict word not matched; map: "SAFE for this bounded candidate") | **STOPPED lane** (A-4); collides with member client |
| `r3-intake-engagement-2026-09-15` (iterations 01–07) | `api/app.py`, `api/console_api.py`, `console/quarantine_review.py`, `intake/damper.py`, `intake/intake.py`, `intake/receipt_intake.py`+, `intake/worker.py`, `route/apply.py`, `store/fold.py`, `triage/release.py`, `tests/test_receipt_intake.py`+ | main (14 matches) | `…review-one…/REPORT.md` [`46e55b2dbe2c`] "REFUSED for the bounded first executable component" → `successor-06/REPORT.md` [`5e2e1359992b`] "APPROVED for the bounded first-unit source recheck"; review-two (map): "REFUSED for the frozen iteration-05 eleven-target candidate"; ground-subject cure "unverified", its review stopped on an agent-service error | **STOPPED**; HANDOFF: "Never execute/import the stopped normalizer07, ground-subject candidate, iteration06 Python" |
| `intake-api-source-owner-2026-09-19` | `api/app.py` (`create_report` opens `tenant_connection` + `enter_source_write`) | off-tree app copy on the source fence | `SOURCE-REVIEW.md` [`0ce3274c5e00`] (no verdict word matched; map: "accepted"); `rehearsal/OUTCOME-run01.md` [`ddccfcc2de84`] 4/4 PASS | needs the source fence (§2.5) on `main` first |
| `oidc-expiry-validation-2026-09-19` | `packages/spine/api/oidc.py` (candidate01/oidc.py), `tests/test_session_oidc.py` | main | `OUTCOME-v2.md` [`7fa40fd6c89d`] "The baseline reproduces the defect; the candidate passes the same eleven methods"; `SOURCE-REVIEW.md` [`3e9c32e6230e`] (one review; no verdict word matched) | small, isolated; a second non-builder review owed |

### 2.5 Lane P — proof, source fence, appeal, ratification (2026-09-15 → 09-19)

| packet | product paths | verdict | collision |
|---|---|---|---|
| `member-system-proof-preparation-2026-09-15` | verifier + schema (composition of 130 paths by manifest; no `files/` tree) | `review-one/FINAL-REVIEW.md` [`6caed4be895c`], `db-tests/FINAL-REVIEW.md` [`4f0d7ee2448b`], `review-two/REPORT.md` [`846753a1bc71`] (no verdict words matched by my grep; map E-1: 29 verifier + 10/10 DB) | "this schema and verifier change remains a reserved safeguard enactment" (README, per map) → **founder** |
| `member-system-proof-worker-2026-09-15` | `packages/spine/worker.py` (chain organ) | `assessment/SOURCE-REVIEW.md` [`00aaa583b58e`] "APPROVED for this bounded prospective integration"; `review/REPORT.md` [`8332f6601e93`] (no line matched); 24/24 | `worker.py` ⟂ inference lane, dispatch-recovery v4, new work (i) |
| `member-card-proof-recovery-2026-09-15` | verifier | [`9d62c3a4d91d`] "APPROVED for the bounded verifier recovery"; [`5f2009536df6`] "APPROVED for this bounded source change" | reserved safeguard (E-1) |
| `member-appeal-workflow-2026-09-15` (source-fence candidate01, case-access candidate01, integrated-worker, owners) | `route/apply.py`, `triage/ratify.py`, `intake/intake.py`, `store/envelope.py` (source-fence); `approval_lock.py`, `notify/compose.py`, `notify/lifecycle.py`, `notify/reassess.py`, `understand/runs.py` (case-access); `store/fold.py` (patch) | integrated-worker candidate02 [`f4313b6e804b`] "SOURCE REVIEW PASS"; candidate03 [`e0d78809a673`] "PASS for the narrow source cure"; LivingLoop run08 [`27fcf4e04376`] "PASS … 18/18"; retention-review-four [`7d35bdcd4603`] "PASS"; many per-unit PASS/APPROVED (§verdict harvest, 2026-09-15 packet) | **`store/envelope.py`, `understand/runs.py` ⟂ P0; `route/apply.py` ⟂ item 1**; the eighteen journeys were never re-run on the inference lane's bytes (map M-6) |
| `confession-origin-owner-composition-2026-09-19` | `notify/confession.py` successor (BINDINGS base: member-appeal-workflow's confession-owner candidate01) | `SOURCE-REVIEW.md` [`c10bf1562fed`] "Bounded source APPROVE"; 12/12 [`a80e4119590b`] | stacks on the source fence |
| `ratification-*-2026-09-19`, `verification-retained-ratification-2026-09-19`, `card-context-foundation-2026-09-19` | new modules and SQL selected by BINDINGS; no product path assigned | card-authority 16/16 [`25f1ed2fbf27`] + [`ec6a6d84d92b`] "no material defect found in the SQL's stated storage invariants"; operation-identity [`4c3a29cbc517`] "Bounded source APPROVE" + 7/7 [`da601456d393`]; reconciliation 9/9 [`781bac0ce6a3`]; review-binding 13/13 [`aab987c1c9a2`]; F-010 14/14 [`7d24e712d919`]; card-context [`5c6c910ecbe5`] "no remaining …" + 8/8 [`f155388d6ce6`] | all need a migration slot and a module home; none assigned |

### 2.6 Lane I — the inference lane (whole-file modules through BINDINGS/SELECTION)

`inference-whole-pass-2026-09-23/candidate12/BINDINGS.json` `sources` maps twelve
names to candidate files; four are existing product modules (whole-file
replacements) and eight are new modules with **no product path assigned**:

| module key | candidate file | product path |
|---|---|---|
| `packages.spine.worker` | `candidate04/worker.py` (`7c8d9185a287`) | `packages/spine/worker.py` — **whole-file replacement** |
| `packages.spine.walk` | `candidate01/walk.py` (`4758bc8b5512`) | `packages/spine/walk.py` — replacement; **⟂ item 1** |
| `packages.spine.understand.pipeline` | `candidate07/pipeline.py` (`62ae3f8b4062`) | `packages/spine/understand/pipeline.py` — replacement; **⟂ P0 and item 1** |
| `packages.spine.understand.runs` | `candidate01/runs.py` (`fafb27f6c890`) | `packages/spine/understand/runs.py` — replacement; **⟂ P0** |
| `inference_attempt_store`, `inference_dispatch_composition`, `inference_stage_acceptance`, `inference_stage_completion`, `inference_terminal_store`, `inference_terminal_values`, `qualification_store`, `inference_dispatch_sources` | candidate11/12/10/01 files | **none** — new modules, home not decided |
| `schema` | `candidate06/schema.sql` (41,314 bytes), assembled from a `schema_extension_order` of 5+ predecessor schema files | **no migration number**; "Existing legacy health writers require coordinated migration; this schema cannot be deployed standalone" (ledger, map M-2) |

Lineage: `PREDECESSORS`/`predecessors` chains run
understanding-pass-{inputs,basis,orchestration} → inference-{attempt-store,
dispatch-source, transport-observations, dispatch-composition, stage-acceptance,
terminal-metering, effective-spend, ordered-observer, attempt-completion,
completion-integration} → whole-pass candidates 01–12 → inference-attention
(script parent graph, §0). Their `worker.py`/`walk.py`/`pipeline.py`/`runs.py`
descend from `main`'s modules through `understanding-pass-orchestration`
candidate02 (inference from the predecessor chain; not verified byte-by-byte to
`eb18e296`). **Conflict with `main` now:** none (those four paths did not move on
`main`); **conflict once P0 and item 1 land:** certain, on `pipeline.py`,
`runs.py`, `walk.py`.

Latest independent verdicts (the runtime ones are finite fictional rehearsals):
candidate12 `SOURCE-REVIEW.md` [`49dbe0fbc6b8`] "APPROVED as disabled source
preparation, not runtime qualification"; `phase-regression-preparation/SOURCE-TEST-REVIEW.md`
[`5299ac17f40c`] "APPROVED for separately instrumented fictional qualification";
`phase-rehearsal-v1/INSTRUMENT-REVIEW.md` [`2ee72e00e2f9`] "TWO VERDICTS, KEPT DISTINCT";
`INSTRUMENT-REVIEW-LENS2.md` [`d8161d12a3e3`] "VERDICT: REFUSE (one P1 …)" and its
`…-LENS2-CURE.md` [`3a16a75d2792`]; **`phase-rehearsal-v2/INDEPENDENT-OUTCOME-run01.md`
[`06f70c710a16`] "PASS CONFIRMED"** (11/11 dispatch11); `monitoring-wait-source12-v1/INSTRUMENT-REVIEW.md`
[`7b671beb5306`] "APPROVED"; `…/ENABLING-REVIEW.md` [`aca6e5c18585`] (its verdict line
did not match my grep; commit `d4cc1e36` names it the enabling-only successor);
`SELECTION-enabled.json` `execution_enabled: true`, `unmet_prerequisites: []`; **no
worker-run OUTCOME exists yet in `monitoring-wait-source12-v1/`**. Retained37
[`0e310312adf6`] PASS; whole28 v3 [`9cf8dc205dff`]/v4 [`ffdca8b04844`] FAILED; source11
worker [`5dc6d9dd9131`] FAILED. `inference-attention`: Q5 unit v4 [`39d19a8091e3`]
PASS; budget9 [`d62edb349b41`] PASS; fairness [`ec7cda67dfe8`]/cleanup [`f8fb21b13804`]
PASS; finalization candidate01 [`6d204d1fdd27`] REFUSED → candidate02
`SOURCE-REVIEW.md` [`d51df0110714`] ends "APPROVED" → candidate03 `SOURCE-REVIEW.md`
[`cb4de780312f`] ends "APPROVED" with `ADJUDICATION.md` [`cc3f39ce6d4c`]. Runtime:
`living-loop-runtime-restoration-2026-09-24/RESTORATION-REVIEW.md` [`dc7b9eb3b78a`]
"No claim was refuted"; `RESTORATION-RESULT.json` `passed: True`, `closure_count: 599`,
`drift: []`.

**Landable-as-is verdict:** no. The lane is component evidence on fictional data
plus disabled source approvals; its whole worker is unqualified (source11 FAILED;
source12's one worker run not yet run); its eight new modules have no home; its
schema has no number and cannot deploy standalone; the Q5 enactment it serves is
founder-reserved (answer 34). It is the most collision-prone lane in the tree (§A).

### 2.7 Lane R — the migration release runner (2026-09-14)

| packet | own delta | verdict | note |
|---|---|---|---|
| `migration-release-cure-2026-09-14` integration/v2 | `infra/migrate.py`+ (**absent on `main`**), `infra/migrate.sh` (exists on `main`), `packages/spine/tests/test_migration_release.py`+ | v3 `independent-review-two.md` [`078b62fb531b`] "REFUSED — DO NOT LAND"; integration v1 [`a8b6a2e461d0`]/[`7497693e5214`] "NOT SAFE TO LAND" → **integration/v2 `independent-review-one.md` [`860eff63c51b`] "SAFE TO LAND"; `independent-review-two.md` [`b35f3cf1fd56`] "SAFE TO LAND"** | touches no other packet's path; `migration-release-verification-2026-09-14/independent-review.md` [`bae5c260fafc`]: "REFUSE any interpretation that the current runner is qualified for repeat release or interrupted-release recovery" — landing the code is not release qualification |
| `runtime-role-parity-2026-09-14` | probe only; proposed grant is migration material | [`114a0d89ef30`] "a narrowly directed app-to-reader membership is the appropriate proposed repair. The current migration set does not establish that membership" | not implemented |

### 2.8 Lane X — checker and canon-adjacent packets (his merge)

| packet | product paths | verdict | why his |
|---|---|---|---|
| `wording-enactment-2026-09-14` v3 (D10) | `.github/workflows/ai-code-gates.yml`, `evals/check_pins.py`, `tools/console_strings.cjs`, `packages/spine/tests/test_console_panel_sentences.py` (+ `product-cure.patch`: `CaseRoom.tsx`, `ConsoleShell.tsx/.test.tsx`) | v2 [`206d1857b41a`] "REFUSED — NOT SAFE TO LAND", [`91f52e593147`] "Mechanism verdict: REFUSED — DO NOT LAND" → v3 `independent-review-one.md` [`c1d9606c5554`] "Within this bounded corrected-mechanism and evidence review: SAFE TO LAND"; `independent-review-two.md` [`5fcd09740af7`] "Current bounded verdict: SAFE TO LAND" | a guard is a checker (answer 29); "The initial authority/guard change remains a founder-reserved enactment and merge" (answer 31) |
| `decision-enactment-2026-09-14` (`01-public-selections.patch`, `02-…-v2.patch`) | `evals/check_pins.py` (pins move when canon files move) | record reviews "SAFE"/"ACCEPT" ([`3867a4d97ec8`], [`ad2abef58af2`], [`67f55be4682d`]) | canon + pins: his |
| `buildout-sequence-preparation-2026-09-14` | `evals/check_pins.py` | `independent-authority-review.md` [`a9b98c42ffae`] (no verdict word matched) | pins: his |

### 2.9 Dated entries with no proposed product bytes (67 directories + 6 files)

Documents, witnesses, runs and reviews only — cited where they bear on a unit,
never landed as product: `dispatch-recovery-2026-09-14` (probe; design review
[`a299ff03545f`] "the current recovery claim is not earned"),
`dispatch-wire-boundary-2026-09-15` (design; "no implementation or runtime was
started"), `correction-access-investigation`, `correction-origin-review-preparation`,
`overflow-permission-{analysis,review}`, `handoff-event-preparation`,
`handoff-build-readiness`, `support-obligation-preparation`,
`urgent-support-preparation`, `intake-decision-preparation`,
`r3-combined-amendment-preparation`, `r3-foundation-fit`, `r3-input-compatibility`,
`r3-intake-engagement-design-review`, `r3-intake-http-integration`,
`r3-source-composition`, `r3-ground-subject-cure`, `served-model-qualification-preparation`,
`qualification-outcome-amendment`, `source-minimization-preparation`,
`u1-input-generation-preparation`, `grading-accounting`, `untimed-confirmation-preparation`,
`gate-a-infrastructure-preparation`, `free-hosting-research`,
`migration-release-verification`, `runtime-role-parity`, `founder-rulings-followthrough`,
`checkpoint-2026-09-23`, the runtime packets (`local-spine-runtime-qualification`,
`pipeline-runtime-qualification`, `living-loop-runtime-qualification`,
`living-loop-runtime-restoration`), the member witnesses/rehearsals
(`member-continuity-scope`, `member-http-integration`, `member-*-native-rehearsal`,
`member-native-visibility-witness`, `member-record-{host-preparation,http-integration,ui-http-integration,native-preparation,native-rehearsal,selection-style,style-native-rehearsal}`,
`member-return-focus`, `member-signin-focus-review`, `member-appeal-continuation`,
`member-binding-extra-checks`), the r6 witnesses (`r6-browser-verification`,
`r6-dispatch-live-transport`, `r6-dispatch-v4-browser`, `r6-holds-live-transport`,
`r6-live-transport`, `r6-notice-live-transport`, `r6-python312-verification`),
`tenant-transaction-boundary`, `holds-session-integration`, `journey2-wiring-2026-09-24`
(in flight), and the six top-level files of §0. (Some of the member client
successors listed in §2.4 fall in the "no `files/` tree" set by my extractor's
definition while proposing member `web/src/` bytes under `candidate/` trees; they
are counted in §2.4, not here.)

## A. File-overlap matrix — who touches what

**Definition.** A packet "touches" a path if the path is in its own patch headers
or is `modified`/`new` in one of its `files/` trees versus `origin/main` (script
`delta.py`, §0). Composition-only inheritance is excluded. Inference-lane
whole-file replacements are added from `candidate12/BINDINGS.json`. G-1 is the
tracked delta of §1.2. P0, item 1, amendment and stamp are the other hand's file
sets from §1.3. **190 product paths** are touched by at least one dated packet:
41 by exactly one, 18 by exactly two, 131 by three or more. Every `packages/`
path outside `tests/` touched by any packet is listed; `web/` is summarised.

### A.1 The hotspots the brief names, with every claimant

| path | packets touching it (count) | other claimants |
|---|---|---|
| `packages/spine/worker.py` | dispatch-recovery-implementation (REFUSED), member-system-proof-worker (2) | **inference lane** (whole-file, candidate04); **new work (i)** organ; **new work (ii)** wire candidate |
| `packages/spine/walk.py` | none (0) | inference lane (whole-file, candidate01); **item 1**; new work (i) if it hooks the walk |
| `packages/spine/escalation.py` | console-server-composition, correction-audience-anchor, correction-staging-receipt, dispatch-recovery-implementation, member-report-binding, quarantine-review-binding, r3-receipt-engagement, **r6-holds-review-binding (own)**, terminal-hold-invariants (9; own delta only in r6-holds-review-binding) | new work (i) accountability arm |
| `packages/spine/workorder/store.py`, `contract.py` | none (0) | new work (i) only |
| `packages/spine/notify/send.py` | console-server-composition, **correction-audience-anchor (own)**, correction-staging-receipt, **dispatch-recovery-implementation (own; REFUSED)**, member-report-binding, r3-receipt-engagement (6) | new work (ii) |
| `packages/spine/notify/dispatch.py` | dispatch-recovery-implementation (own; REFUSED) (1) | new work (ii) |
| `packages/spine/notify/freeze.py` | console-server-composition, correction-audience-anchor, correction-staging-receipt, dispatch-recovery-implementation, member-report-binding, quarantine-review-binding, r3-receipt-engagement, **r6-freeze-review-binding (own)**, r6-holds-review-binding, **r6-notice-review-binding (own)**, terminal-hold-invariants (11) | new work (ii) |
| `packages/spine/notify/lifecycle.py` | console-server-composition, correction-audience-anchor, correction-staging-receipt, dispatch-recovery-implementation, **member-appeal-workflow (case-access)**, member-report-binding, quarantine-review-binding, r3-receipt-engagement, **r6-holds-review-binding (own)**, terminal-hold-invariants (10) | new work (ii) |
| `packages/spine/notify/reassess.py` | member-appeal-workflow (case-access candidate01) (1) | new work (ii) |
| `packages/spine/notify/restore_reach.py` | 13: the S lane plus **r6-dispatch-server, r6-last-inch-binding, r6-notice-review-binding (own)** | new work (ii) |
| `packages/spine/notify/token.py` | none (0) | new work (ii) |
| `packages/spine/api/app.py` | member-report-binding, **r3-intake-engagement (own; STOPPED)**, r3-intake-engagement-review-two, **report-text-boundary (own)** (4) | intake-api-source-owner (off-tree copy); new work (ii) |
| `packages/spine/criteria/people.py` | **G-1 (tracked)**; console-server-composition, **correction-audience-anchor (own)**, correction-staging-receipt, dispatch-recovery-implementation, member-report-binding, r3-receipt-engagement (6) | — |
| `packages/spine/api/console_api.py` | **G-1 (tracked)** + **24 packets**: every S-lane and T-lane packet, r3-intake-engagement, r3-intake-engagement-review-two, member-report-binding | the single busiest path |
| `packages/spine/notify/compose.py` | **G-1 (tracked)**, **approval-refusal-wording (own, 2-file successor)** + 12 others (S lane, member-appeal-workflow case-access, dispatch-recovery) (13) | — |
| `web/src/console/CaseRoom.tsx` | **G-1 (tracked)** + 15 web packets (the whole Lane W chain) + wording-enactment product cure | three-file divergence from tracked G-1 (§2.3) |
| `web/src/console/ConsoleShell.tsx` | 15 web packets + wording-enactment | — |
| `web/src/console/*` (56 other paths) | 11–17 packets each (`ReviewConfirm.tsx` 17, `Dispatch.tsx`/`Escalations.tsx` 16, …) — one stacked lane, not 15 independent claimants | — |

### A.2 Collisions with the other hand's queued landings (P0, item 1, amendment, stamp)

| queued file | dated packets touching it | inference lane | G-1 |
|---|---|---|---|
| `db/apply_harness.py`, `db/migrations/0124_…` (P0) | none | — | — |
| `packages/spine/store/envelope.py` (P0) | **member-appeal-workflow** (source-fence candidate01) | — | — |
| `packages/spine/understand/pipeline.py` (P0, item 1) | none by patch/tree | **yes — whole-file (candidate07)** | **no** |
| `packages/spine/understand/runs.py` (P0) | **member-appeal-workflow** (case-access candidate01) | **yes — whole-file (candidate01)** | no |
| `packages/spine/tests/test_console.py` (P0 census pin) | **report-origin-access-foundation** (v2/v3) | — | no |
| `packages/spine/tests/{test_access_matrix,test_migrations,test_tenant_coherence,test_understand}.py` (P0) | none | — | no (but every migration unit re-derives the census pins, §1.3) |
| `packages/spine/route/apply.py` (item 1) | **10 packets**: console-server-composition, correction-audience-anchor, correction-staging-receipt, dispatch-recovery-implementation, member-appeal-workflow (own), member-report-binding, r3-intake-engagement (own), r3-intake-engagement-review-two, r3-receipt-engagement, **terminal-hold-invariants (own)** | — | no |
| `packages/spine/walk.py`, `packages/spine/verification.py` (item 1) | none | walk.py — whole-file | no |
| amendment / stamp files | none | — | no |

So: G-1 is disjoint from every queued landing; the server lane meets item 1 on
`route/apply.py` (own edits in terminal-hold-invariants and member-appeal-workflow;
composed copies elsewhere); the proof/appeal lane meets P0 on `envelope.py` and
`runs.py`; report-origin meets P0 on `test_console.py`; the inference lane meets
P0 and item 1 on three of its four replaced modules.

### A.3 Other cross-lane overlaps worth naming

- `packages/spine/tests/test_approval_review.py` (G-1's test): edited by the S
  lane's numbering (0124→0125), by `approval-refusal-wording`, by
  `tenant-session-integration`, and by `migration-numbering-successor` (13 packets
  carry it). Any unit editing it must start from the tracked G-1 version
  (`dffe6c38b5c9`), not the pre-rename `3f85fef7a19f` its manifests recorded.
- `web/src/ReportPage.tsx`, `reportSubmission.ts`, `web/package.json`,
  `web/tsconfig.json`, `web/vitest.config.mts`: `member-session-foundation` client
  ⟂ `r3-intake-client` v5 (stopped lane).
- `packages/spine/api/session.py`, `api/db.py`, `tenancy.py`: the T lane ⟂
  `member-report-binding` (composition).
- `packages/spine/store/fold.py`: r3-receipt-engagement (own) ⟂ r3-intake-engagement
  (stopped), member-appeal-workflow (patch), correction-staging-receipt,
  dispatch-recovery (compositions).
- `evals/check_pins.py`: decision-enactment, buildout-sequence-preparation,
  wording-enactment — all his.

## B. Migration allocation — every proposed number, its collision, its renumbering

`origin/main` ends at **0123**. Ruling 44: P0 keeps **0124**. G-1's tracked file is
**0125** (`0125_the_review_opening_stays_private.sql`, `3218d2049d68`).
`test_migrations.py` L3: "migration files are gaplessly numbered and each records
itself in spine.schema_migrations" — every file below also carries an `INSERT INTO
spine.schema_migrations (version, …)` naming its own number, so a rename is a
content edit, not a `git mv`.

| historical number and filename (as the 09-15 packets carry it) | packets carrying it (n) | distinct byte versions | successor number (per `migration-numbering-successor` and `founder-rulings-followthrough`) | collision |
|---|---|---|---|---|
| (0124 → 0125) `the_review_opening_stays_private` | G-1 tracked (HEAD) | 1 (`3218d2049d68`) | **0125** — done on this branch | needs P0's 0124 on `main` first (gapless) |
| `0125_the_switch_names_its_actual_episode.sql` | 11 (r6-freeze-review-binding origin; console-server-composition, r6-holds-review-binding, correction-*, dispatch-recovery, member-report-binding, quarantine-review-binding, r3-receipt-engagement, terminal-hold-invariants, numbering) | 1 (`2a033f2e4d0c`) | **0126** (`1f1a8a2b6e7b` in the overlay) | **same number as G-1's 0125** — every S-lane composition carrying it collides with the tracked cure by number |
| `0126_committed_cards_keep_their_holds.sql` | 8 (terminal-hold-invariants origin) | 1 (`4c4717fae88d`) | **0127** (`18c2f4de43f2`) | — |
| `0127_correction_snapshot_origin.sql` | 7 (correction-audience-anchor origin) | 1 (`5f7dabc2f993`) | **0128** (`7bc5d65f7479`) | — |
| `0128_fold_outcomes_keep_their_actual_source.sql` | 5 (r3-receipt-engagement origin) | **4** (`2474aea6fd15`, `847d36d3b49b`, `87f6fbd6dd29`, `90ab638481bc`) | **0129** (`34a5fb83bec1`) | four byte versions under one name across the packets; the overlay picked one — the landing unit must name which |
| `0129_correction_operations_keep_their_input.sql` | 2 (correction-issuance-workflow origin) | 2 (`0308069d4e3b`, `3e5add5976cc`) | **0130** (2 versions: `3ebee6dbf8ef`, `88080a111f12`) | two versions at both numbers; storage-v2's is the approved one — the unit must pin it |
| `0131_report_origins_do_not_move.sql` | 2 (report-origin-access-foundation origin; member-report-binding carries it) | **4** (`20406a23b240`, `42885698ad9c`, `5803fbf250eb`, `8130794e112a`) | **0131** reserved ("Report-origin foundation … 0131 reserved") — but 0130 is the overlay's last used number, so 0131 is contiguous only if 0130 lands first | four byte versions; v3's is the approved one; its narrow-role migration "still fails at the existing tenants RI hardener" (map A-3) |
| inference lane `candidate06/schema.sql` (41,314 bytes) | inference-whole-pass (+ predecessors' partial schemas) | assembled | **none allocated** — next free after the overlay would be 0132, but "this schema cannot be deployed standalone" (§2.6) | Q5 enactment reserved |
| ratification / card-context / retention SQL (Lane P) | 6 packets | — | **none allocated** | E-1 "reserved safeguard enactment" |
| new work (ii) transition-guard migration (0089 lacks `sending → endpoint_suppressed`) | none yet | — | **none** — whatever is free when it lands (§E) | — |
| runtime-role-parity reader membership grant; overflow consume-operation grant | none written | — | none | "reserved-safeguard implications" to be evaluated (map C-4) |

**The renumbering that follows the proposed order (§C):** 0124 P0 → 0125 G-1
(tracked) → 0126 switch-episode → 0127 committed-card holds → 0128 correction
snapshot origin → 0129 fold outcomes → 0130 correction operations input → 0131
report origins → 0132+ unallocated (inference schema, retention/ratification,
transition guard). Every number from 0126 up moves by exactly +1 from the
historical stack, as the overlay already computed; the overlay "has not been
applied or tested as a migration sequence", and its README binds the rule: "At PR
time, rebase once after the founder-owned landings. Obtain the actual main floor,
assemble the then-current coherent candidate, and qualify that exact sequence."
Two numbers (0128/0129 fold outcomes, 0131 report origins) exist in four byte
versions each; the unit that lands them must pin the approved version by sha256
in its manifest and say which reviews cover those bytes.

## C. The proposed landing order onto `main`

**Unit** = one PR-sized coherent change, cut fresh from `main` (never this branch
wholesale, §1.4), carrying product bytes plus the review/outcome files that bind
them, with raw run records left on evidence branches. **Landable as-is** means: two
non-builder approving reviews exist for the exact bytes, no judging refusal
stands, no migration number or founder act is missing, and the only owed step is
the ceremony itself (rebase once, green complete oracle, declared basis, trailers,
door). Everything else says what is owed. Founder acts are named as such and
never assumed.

**Standing prerequisites for every unit below (not repeated per row):** Q13 ruled
(A, B or C); this worktree out of his checkout or the tree-walking suites made to
honour git's exclude (§1.4); ruling 41's three trailers; `--rebase` merge (ruling 57
per the NOTE); the person-data guard clean over added lines (no raw run records).

| # | unit | packets / bytes | prerequisites | approval state and what is owed | expected conflict / rework |
|---|---|---|---|---|---|
| **U0** | **The other hand's queue** (not this hand's to land; listed because every unit below stands on it) | records (RULINGS_2026-09-23) → doctrine-min → amendment → stamp → **P0 (0124 + `pipeline.py`, `runs.py`, `envelope.py`, `apply_harness.py`, 5 tests)** → item 1 (`route/apply.py`, `walk.py`, `verification.py`, `pipeline.py`) → evidence landing → cure-13 | the environment blocker (§1.4); amendment and (per ruling 20) checker changes are **his merge** | per the RESUME: amendment R17f doors SAFE; P0 "fully doored R24"; item 1 "code rebuilt on P0" | none with this branch's product bytes; the queue's own census-pin re-derivation is its own |
| **U1** | **G-1: the approval-integrity cure + its refusal-wording successor** | the tracked 16-file delta (§1.2) with 0125, plus `approval-refusal-wording-2026-09-14/candidate.patch` (`notify/compose.py`, `tests/test_approval_review.py`) | **P0 on `main`** (0124 before 0125, ruling 44 + L3); **D10** — either (a) U-D10 below landed by him, or (b) the one refused sentence reworded and the successor re-reviewed; rebase once onto `main` | cure: `evidence/doors/approval-review-2026-09-14/code-review-one-cure.md` "APPROVE for this bounded ordinary code review of the exact manifest below"; `code-review-two-cure.md` "APPROVE … not a landing approval, the parent's full oracle"; successor: [`136d40923323`] "SAFE TO LAND"; [`dc38d8957477`] "SAFE TO LAND for this exact two-file correction". **Owed:** a green complete oracle (last was RED on the D10 guard), re-derived census pins (§1.3), the declared basis, the door | **none with `main`** (disjoint from restraint's 8 files and from P0/item 1); the two reviewed byte-sets compose (cure + 2-file delta) and the landing declares both |
| **U-D10** (his) | `wording-enactment-2026-09-14` v3 — the D10 authority/guard/catalog | `.github/workflows/ai-code-gates.yml`, `evals/check_pins.py`, `tools/console_strings.cjs`, `tests/test_console_panel_sentences.py`, product cure (`CaseRoom.tsx`, `ConsoleShell.*`) | **founder-reserved enactment and merge** (answers 29, 31); Linux/CI qualification of v3 owed (its README) | [`c1d9606c5554`] "SAFE TO LAND"; [`5fcd09740af7`] "SAFE TO LAND" — within the bounded mechanism/evidence scope | its product cure touches `CaseRoom.tsx` (⟂ G-1's tracked `CaseRoom.tsx`, ⟂ Lane W); land before U1's oracle or accept U1's option (b) |
| **U2** | **Migration release runner** — `migration-release-cure-2026-09-14/integration/v2` | `infra/migrate.py`+, `infra/migrate.sh`, `tests/test_migration_release.py`+ | **none beyond the standing set — needs neither P0 nor G-1** (no migration file, no shared path) | [`860eff63c51b`] "SAFE TO LAND"; [`b35f3cf1fd56`] "SAFE TO LAND". **Landable as-is** after a fresh oracle on the rebased bytes; the separate verification review's refusal ("not qualified for repeat release") is a release-qualification limit, not a landing bar, and the landing must not claim it | none; `migrate.sh` unchanged on `main` since `eb18e296` |
| **U2b** | **Report text boundary** — `report-text-boundary-2026-09-15` | `packages/spine/api/app.py` (NUL / lone-surrogate refusal) | none beyond the standing set | [`32da9ab37af6`] "PASS within the direct `POST /api/reports` candidate boundary"; [`32a9c8e9a0ba`] "APPROVE for the bounded … compatibility cure" — both source/evidence reviews with zero runtime executions. **Owed:** the oracle is the first runtime it gets | `app.py` unchanged on `main`; later ⟂ new work (ii) and member-report-binding |
| **U2c** | **OIDC expiry validation** — `oidc-expiry-validation-2026-09-19` | `packages/spine/api/oidc.py`, `tests/test_session_oidc.py` | none | one review [`3e9c32e6230e`] + outcome [`7fa40fd6c89d`]. **Owed:** a second non-builder review | none |
| **U3** | **The console server composition** — `console-server-composition-2026-09-15` v3 as one unit (r6 notice/dispatch/last-inch/holds/freeze server acts, correction origin/anchor, quarantine server v2, terminal-hold guard+state, the truthful notice reader) | 54 paths (§2.1), with the three migrations renumbered **0126 switch-episode, 0127 committed-card holds, 0128 correction snapshot origin** | **U1** (base is G-1's bytes; `test_approval_review.py` restarts from `dffe6c38b5c9`); **P0**; **item 1 ordering** for `route/apply.py` (terminal-hold-invariants' own edit) — land after item 1 or carry the rebase; D10 for the new routine refusal copy (`r6-notice-review-binding` README:49 names it "pending two independent classifications") | v3 [`00adbe84b114`] "Bounded APPROVE of the exact composed server and v3 test-integration correction"; [`6c6d169111b2`] "APPROVE this exact composition"; every component two approvals (§2.1). **Owed:** the renumbering is a content edit ("Successors must update their actual filenames, ledger versions, dependency maps and assertions, then earn fresh integration evidence with P0's landed floor" — followthrough README) → a bounded re-review of the renumbered bytes plus fresh integration evidence; census pins; full oracle | `route/apply.py` vs item 1 (certain); three migration renames; `console_api.py` is the composition's own so no external conflict. **Fallback split** if a door wants smaller PRs: U3a notice+dispatch+last-inch+holds server acts (no migration; 26 paths; each two approvals) → U3b freeze core+posture (+0126) → U3c correction anchor (+0128) + quarantine server v2 → U3d terminal holds (+0127); each split re-reviewed as its own bytes |
| **U4** | **The tenant transaction units** — foundation → gate-coverage → tenant-session v2 → uuid cure → dispatch unit v2 → dispatch-session → holds v2 → freeze → holds-freeze → restore-reach v2 → overflow classification v2 → `console-tenant-units-integration` (tip); **excluding** `quarantine-tenant-unit` | `tenancy.py`, `api/session.py`, `api/db.py`, `api/console_api.py`, `console/quarantine_review.py`, `intake/damper.py`, 12 tests (§2.2); no migration | **U3** (its `console_api.py` base is the composition) | two approvals on: tenant-session v2 (one verdict line uncaptured), uuid cure, dispatch unit v2, holds v2, freeze, restore-reach v2, overflow v2. **Owed:** second non-builder reviews for `dispatch-session-integration`, `holds-freeze-integration`, `console-tenant-units-integration` (one reviewer each) and for the maker-only foundation/gate-coverage bytes as they land; full oracle | none beyond U3's lineage |
| **U5** | **The web console tip** — `quarantine-proposed-reason-2026-09-15` (70 sources) with its backend reader parts (`notice_read.py`, `test_suppression_causes.py`, `test_delivery_failure_honesty.py`, `test_console_notices.py`) | 56 `web/src/console/*` paths + 4 backend (§2.3) | **U1** (three-file reconciliation with the tracked G-1 web bytes), **U3** (the endpoints the client consumes), **U-D10** (classification of its new routine strings), and the **Q6** question (answer 35: the untimed design/labels' "coupled reserved design/wording/safeguard enactment and verified implementation remain owed" — whether landing the client's labels is that enactment is **his to say**, a fork) | components: two approvals each (§2.3). **Owed:** two reviews of `console-row-validation`'s own delta, a review of the `console-read-composition` composition, the native recheck its README names, the three-file rebase reconciliation, full oracle (`npm --prefix web test` + build run inside `land.sh`) | `CaseRoom.tsx`, `CaseRoom.test.tsx`, `ApprovalReview.test.tsx` vs tracked G-1 (certain, textual); `web/package.json`/config files if the member client (U7) lands first |
| **U6** | **R3 receipt foundation + correction chain** — `r3-receipt-engagement` v2, `correction-staging-receipt`, `correction-issuance-workflow` storage-v2; **`report-origin-access-foundation` v3 only once its RI-hardener failure is cured** | `store/fold.py`, `store/fold_receipts.py`+, `notify/correction.py`+, `notify/correction_operations.py`+, tests; migrations **0129 fold outcomes, 0130 correction operations, (0131 report origins)** | **U3**, **P0**; pin the approved byte version of each multi-version migration (§B); `test_console.py` ⟂ P0 for report-origin | r3-receipt v2 [`9704873da55e`]/[`e1aadd2db34c`]; staging-receipt [`bbdb40eaa31d`]/[`e3bbdb9dd54f`]; storage-v2 [`da0bf3b688dc`] + [`482101b93ecc`] (line uncaptured); report-origin v3 [`e72f4cb158db`] + root [`8231f6f712be`] (root = maker lineage; a second independent review of v3 is owed). **Owed:** renumbering re-review, fresh integration evidence, the RI-hardener cure | `test_console.py` vs P0 (report-origin only) |
| **U7** | **Member session and own record** — `member-session-foundation` backend + client candidate07 + its focus/lifecycle successors; `member-own-record-foundation` backend (+ client/host/presentation) | `api/member_session.py`+, `api/member_record.py`+, `web/src/ReportPage.tsx`, `reportSubmission.ts`, `router.tsx`, `MemberReport.*`, tests; **the `web/package.json`/`tsconfig.json`/`vitest.config.mts` edits need their own scrutiny** | none of U1–U6 for the bytes; but the backend modules are unreached until `app.py` mounts them — that wiring is `member-report-binding`, which must be **recomposed** without the stopped R3 iteration-06 bytes (its recorded base includes them, §2.1) and re-reviewed | two approvals per candidate (§2.4); own-record backend `review-two/successor01` line uncaptured. **Owed:** the recomposed binding + two reviews; its own-record README's dependencies (E-1, migrations) | `ReportPage.tsx`/config vs `r3-intake-client` (stopped; exclude it); none with the console lanes |
| **U8** | **Proof** — `member-card-proof-recovery` (verifier), `member-system-proof-worker` (worker chain organ); `member-system-proof-preparation` (schema + verifier) | `worker.py` organ; verifier modules; schema | **the preparation's schema/verifier is "a reserved safeguard enactment" → his**; the worker organ after that | recovery [`9d62c3a4d91d`]/[`5f2009536df6`] APPROVED; worker organ [`00aaa583b58e`] APPROVED + `review/REPORT.md` (line uncaptured) | `worker.py` ⟂ new work (i) and the inference lane (both small organ additions; port, do not replace) |
| **U9** | **Source fence, appeal, confession, ratification** (Lane P) | `route/apply.py`, `triage/ratify.py`, `intake/intake.py`, `store/envelope.py`, `approval_lock.py`, `notify/{compose,lifecycle,reassess}.py`, `understand/runs.py`, new modules + SQL | **P0** (`envelope.py`, `runs.py`), **item 1** (`route/apply.py`), U3 (compose/lifecycle bases), **migration allocation for its SQL**, the pending ratification-recovery question (FOUNDER-DECISIONS item 5) | component PASS/APPROVED across units; LivingLoop 18/18 on pre-inference bytes. **Owed:** recomposition on the post-P0/post-item-1 base, migration numbers, a fresh journeys run, two reviews of the composed bytes | certain, on four P0/item-1 files |
| **U10** | **The inference lane** — whole-file `worker.py`, `walk.py`, `understand/pipeline.py`, `understand/runs.py` + eight new modules + the schema bundle; `inference-attention` custody | §2.6 | **P0, item 1, U9**; module homes; a migration number for a schema that "cannot be deployed standalone"; the **Q5 enactment (his, answer 34)**; the one source12 worker run and its audit; AC-5 | disabled source approvals + component PASS; dispatch11 PASS CONFIRMED; no whole-worker PASS. **Not landable as-is.** | certain: three modules vs P0/item 1; `worker.py` vs U8, new work (i), new work (ii) |
| **U11** | new work (i), journey-2 wiring — §E(i) | `worker.py` organ, `escalation.py` arm, `workorder/store.py` | see §E | a maker and two non-maker doors (FOUNDER-DECISIONS) | see §E |
| **U12** | new work (ii), the dispatch wire/event candidate — §E(ii) | see §E | **U3** as base; a migration number at PR time | none yet | see §E |

**Parallelism.** U2, U2b, U2c are independent of everything and of each other.
U7's client/backend bytes are independent of U1–U6 (its wiring is not). U11 can be
built on `main` today. Everything from U3 onward is one lineage on G-1 and lands
in order.

## D. What is refused, incomplete or superseded, and what it blocks

| item | standing | blocks |
|---|---|---|
| `dispatch-recovery-implementation-2026-09-15` v1–v4 | **REFUSED as a whole**: v4 `reviewer-two/REPORT.md` [`b4bfa53a0e6f`] "FULL DISPATCH: NOT SAFE TO LAND"; only the narrow v4 UUID-parsing cure has two runtime rechecks | nothing in U1–U9 (it is a leaf); superseded in intent by `dispatch-wire-boundary-2026-09-15` → new work (ii), which subsumes its `send.py`/`dispatch.py`/`worker.py` edits and must preserve its three RED captures |
| `r3-intake-engagement-2026-09-15` (iterations 01–07, ground-subject cure, normalizer07) | **STOPPED**; review-two REFUSED; "Never execute/import …" (HANDOFF) | `member-report-binding` as composed (U7b must recompose); `r3-intake-client` v5 (exclude from U7); C-5 handoff implementation; M-5's R3 responsibility boundaries |
| `quarantine-tenant-unit-2026-09-15` | "not ready for adoption on the existing application role"; no review | excluded from U4; C-4 completion |
| overflow consume operation (A-6 first-best) | not built; "reserved-safeguard implications" to be evaluated | `quarantine-tenant-unit`; the readmission permission failure |
| `report-origin-access-foundation` narrow-maintenance-role migration | "still fails at the existing tenants RI hardener" | 0131 in U6 |
| `console-read-composition`, `console-row-validation` | maker-only composition / one bounded approval | U5's second reviews |
| `tenant-transaction-foundation`, `tenant-transaction-gate-coverage` | maker-only (no review file) | U4 (covered in practice by tenant-session v2's reviews of the cumulative bytes, but the exact landed foundation bytes need naming) |
| `migration-numbering-successor` | "has not been applied or tested as a migration sequence" | every migration unit (U3, U6): renumber and re-verify |
| `member-report-binding` | approved, but its base includes stopped R3 bytes | U7b |
| inference lane: candidates 01–03, regression v4–v6, whole28 v3/v4, source09/10/11 worker runs, monitoring-worker v1/v2, CPU-v2, worker-path v1 | REFUSED or FAILED, all preserved; superseded by candidate12 / retained37 v8 / source12 | U10 |
| `inference-attention` finalization candidate01, publication-recovery first preparation, unit v1–v3, budget v1 | REFUSED/FAILED; superseded by candidate03 (APPROVED), candidate02 (APPROVE), unit v4 (PASS), budget v2 (PASS) | U10 |
| `inference-transport-observations` candidate04, `inference-qualification-store` first test packet | REFUSED; superseded by v5 / v2 | U10 |
| `migration-release-cure` v2, v3, integration v1 | REFUSED / NOT SAFE; superseded by integration/v2 | none (U2 is the successor) |
| `wording-enactment` v2 | REFUSED twice; superseded by v3 | U-D10 |
| web lane predecessors: quarantine client-v2, quarantine-row-composition (client), r6-holds-client v1/v2, r6-dispatch-client v1/v2, r6-notice-client v3, r6-freeze core, delivery v1, suppression v1/v2, r6-session-recovery-focus v1, r6-console-session-propagation v1, native-confirmation v5 | REFUSED/NOT SAFE; each superseded by the version §2.3 names | none (the tip carries the cures) |
| server lane predecessors: console-server-composition v1, restore-reach v1, overflow v1, tenant-session v1, quarantine server-candidate, correction storage v1, report-origin v2 | REFUSED; superseded | none |
| member lane: session client candidate06, own-record backend v1, return-focus v1/successor02, logout-focus | REFUSED; superseded by candidate07 / successor01 / successor03 / retry successor | none |
| `whole-rehearsal-v6` | "still a disabled SOURCE09 selection, not a source12 whole-system test" | must not be run as the current composition |
| founder-gated, not engineering: Q13, P0, D10, Q6 enactment, Q5 enactment, E-1 safeguard enactment, ratification recovery/discharge, Q3/Q4/Q7/Q8, Q9–Q12 | as `evidence/maps/workstreams-2026-09-24.md` §(b) lists them | U1 (Q13, P0, D10), U5 (Q6), U8 (E-1), U9 (recovery question), U10 (Q5) |

## E. Consequences for the new work the accountable hand is considering

### E(i) Production work-order drafting + an accountability clock for routed-but-unassigned cards

**What it touches** (from the in-flight `exchange/journey2-wiring-2026-09-24/DESIGN-INVESTIGATION.md`,
§2.2, §2.7, §2.8, which reads `origin/main`): `packages/spine/worker.py` (a new
organ; §2.7: "drafting may safely run on *every* beat over the set of routed cards
with no live work order" because the 0040 lease makes `draft_work_order`
idempotent), `packages/spine/escalation.py` (a new arm in `sweep_stale`; §2.8:
the statespec's `stale_escalate` guard already admits `Base.ACTIVE`, `kind` has no
CHECK, `report.stale_escalated` is a 0002 literal — "No design in §3 needs a new
literal"), `packages/spine/workorder/store.py` (and F-008's typed cause, ruled A
and unimplemented), and — only if the hook is placed in the walk — `walk.py`. A
clock for `owner_assigned` has **no policy row** (§2.8: "No policy row names a
clock for `owner_assigned`") and its number "is ratified nowhere" (§1.3 of that
file): a new policy row is a migration; reusing `waiting_card_escalation` (240 min)
is a reading; **which one is a fork for him**, not a maker's choice.

**Collisions, from §A:** `worker.py` — the inference lane (whole-file replacement;
it would have to port the organ), `member-system-proof-worker` (another organ;
mergeable), dispatch-recovery v4 (refused; ignore), new work (ii) (its own
`worker.py` change). `walk.py` — **item 1** (queued) and the inference lane.
`escalation.py` — `r6-holds-review-binding`'s own edit (the overdue-task act),
carried into U3; both add code, so the merge is textual and small (inference).
`workorder/` — nobody. A migration — the numbering chain of §B.

**Recommended base: `main` `187deac9` as-is, with the organ in `worker.py` and the
arm in `escalation.py`, and no `walk.py` hook** (the journey2 file's own §2.7
reading makes the hook unnecessary). That base avoids item 1 entirely, avoids the
G-1 lineage entirely, and lands **before** U3 (one small `escalation.py` rebase
either way) and **before** U10 (which must port it). If the clock needs a policy
row, the migration's number is whatever is free at its PR time (after 0125 if it
lands after U1; it must not take 0124 or 0125), and its census pins re-derive.
Order relative to (ii): **(i) first** — it has no server-lane dependency and is
smaller; (ii) then rebases across one organ.

### E(ii) The coordinated dispatch wire/event candidate (`exchange/dispatch-wire-boundary-2026-09-15/README.md`)

**What it touches** (the design's own inventory): `notify/send.py`,
`notify/dispatch.py`, `notify/freeze.py`, `api/app.py` (the `_sms_consent` entry),
`notify/token.py` (issue/revoke), `notify/lifecycle.py` (`_end_notice`),
`notify/reassess.py`, `notify/restore_reach.py` (the sweep reads prepared rows),
`worker.py` (the drain), and "the smallest truthful cancellation guard change" —
0089 lacks `sending → endpoint_suppressed` — i.e. **a transition-guard migration**.

**Collisions, from §A:** `send.py` — `correction-audience-anchor` (own; the
`_signed_audience` change the design itself cites at `send:409`), the whole S-lane
composition, dispatch-recovery v4 (refused). `freeze.py` — `r6-freeze-review-binding`
and `r6-notice-review-binding` (own). `lifecycle.py` — `r6-holds-review-binding`
(own) and `member-appeal-workflow` case-access. `reassess.py` —
`member-appeal-workflow` case-access. `restore_reach.py` — `r6-dispatch-server`,
`r6-last-inch-binding`, `r6-notice-review-binding` (own). `app.py` —
`report-text-boundary` (U2b), the stopped R3 engagement, `member-report-binding`.
`worker.py` — the inference lane, `member-system-proof-worker`, new work (i).
`dispatch.py`, `token.py` — nobody landable.

**Recommended base: the U3 composition (console-server-composition v3's bytes), not
`main` as-is.** The design binds those bytes as its selected sources: "Reuse the
actual selected protocol, not root's older freeze file" (its table row cites
`console-server-composition-2026-09-15/v3/files/packages/spine/notify/freeze.py:36`
and `console/freeze_review.py:32`), and its `source-bindings.json` pins v2's
`send.py` and the v3 composition. Built on `main` as-is it would re-implement
against `freeze.py`/`lifecycle.py`/`send.py`/`restore_reach.py` that U3 replaces —
rework in at least five files. So: prepare it off-tree now on the v3 composition as
its recorded parent (exactly as every 09-15 packet did), land it **after U3** (and
after U2b for `app.py`), rebase once at PR time. Its migration takes the first free
number after U6's 0131 (0132 unless E-1 or the inference schema is allocated
first; §B) and re-derives the census pins. It subsumes dispatch-recovery's
`send.py`/`dispatch.py`/`worker.py` edits and must "Preserve the original three RED
captures" (the design's last section). Its `worker.py` change sequences after
(i)'s organ. Its strict AC-2/AC-10 claim stays P0 per the design ("remains P0
until the actual admission/authority/transport boundary is qualified for that
failure model"); landing the supported-writer cure does not discharge it.

## F. Addendum — the tip moved while this file was being written (append-only; §2.6 is left as written)

HEAD was `d4cc1e36` at the tip gate and `c1bb123a` when re-read after §E. Two
commits by the accountable hand were added, both under `exchange/` and
`evidence/` only; `git diff --stat d4cc1e36 c1bb123a -- packages db web evals
scripts infra tools .github` prints nothing, so **no product byte this map
measures changed**:

- `1b90fe8f` "exchange: the independent enabling review of the source12 worker
  adapter successor, SAFE TO ENABLE under seven operator conditions" — it tracks
  `monitoring-wait-source12-v1/ENABLING-REVIEW.md`. **Correction to §2.6:** the
  prefix I quoted there (`aca6e5c18585`) was the untracked earlier bytes of that
  file; the committed file hashes `ec9724391cd6` and its §8 ends **"SAFE TO
  ENABLE"** (line 743). §2.6's "its verdict line did not match my grep" is
  superseded by this line.
- `c1bb123a` "exchange, evidence: the one enabled source12 worker run, launched
  under the enabling review's seven conditions and recorded unedited; the
  independent outcome audit follows" — it adds `monitoring-wait-source12-v1/run01/`
  (`child-results.json` `passed: true, tests_run: 1, failures: 0, errors: 0,
  elapsed 5.25 s`; `parent-results.json` `passed: true, elapsed 26.5 s`;
  `tests.txt` ends "Ran 1 test in 3.816s / OK"), two pre-check captures and
  `launch-note.txt`/`launch-terminal.txt`; and it appends to `evidence/NEXT_FREE.md`
  (a worker-id ledger — ids 4411–4420 spent by this session's investigators and
  doors; nothing to do with migration numbers). **Correction to §2.6:** "no
  worker-run OUTCOME exists yet" is superseded: the maker's run record now exists
  and reports one method passed. Its **independent audit is untracked and, when
  read, ended at its §2 "Method" with no verdict** (`INDEPENDENT-OUTCOME-run01.md`,
  28 lines, `5d52f80a2383`). Until that audit records a verdict, the run is a
  maker-recorded result, not a PASS confirmed; §C U10's "no whole-worker PASS"
  stands as written, one step closer.

Also newly untracked when re-read: five sibling maps by other investigators
(`evidence/maps/authority-inventory-…`, `integration-gap-…`, `personas-…`,
`skeleton-critical-path-…`, `two-hands-2026-09-24.md`). I did not read them beyond
the first lines of one; nothing here relies on them.

The RESUME's 01:15 IST fact (§1.4) is unchanged by any of this: the worktree these
commits were made in is still `.claude/worktrees/new-session-10d07a` inside his
checkout.

## G. Accounting

### G.1 Counts, each with its definition and split

- **Dated entries: 159** = 153 directories + 6 top-level files (definition §0;
  `ls -1 exchange/ | grep -E '2026-09-(1[4-9]|2[0-9]|30)'` with the walls
  excluded).
- **Product packets: 86** = 60 with product paths in patch headers or `files/`
  trees + 26 that bind product modules through `BINDINGS`/`SELECTION`/`PREDECESSORS`
  json (the 2026-09-19 → 09-23 lane). The other **67** directories propose no
  product bytes (§2.9). Some member client successors sit on the 67 side of that
  mechanical line while proposing member `web/src/` bytes under `candidate/` trees;
  they are described in §2.4 and this is recorded as an extraction limit, not
  re-counted.
- **Files walked under the dated packets: 24,552**; **product-like files hashed
  for the lineage index: every `.py/.tsx/.ts/.sql/.css/.yml/.sh/.cjs/.mjs` among
  them** (the index maps a sha256 to the packet and path that hold those bytes).
- **Product paths touched by at least one packet: 190** (definition §A): 41 by one
  packet, 18 by two, 131 by three or more. `packages/spine/api/console_api.py` is
  touched by 24 packets plus G-1.
- **`main` since the merge-base: 2 commits, 8 product files**, all restraint's,
  none touched by any packet (§1.1).
- **G-1: 16 product files** (+1,088/−70), 7 absent on `main`, 9 modified (§1.2).
- **Migrations: `main` 123; HEAD 124 (0125 added, no 0124).** Proposed by packets:
  7 historical filenames (0125–0129, 0131) carried by 11/8/7/5/2/2 packets; the
  numbering overlay adds 5 successor filenames (0126–0130); byte versions per
  name: 1/1/1/**4**/2/**4** (§B).
- **Verdict files harvested: 117 packets had at least one review/outcome-named
  `.md`**; verdict lines were captured for most; the ones my grep did not match
  are listed in G.2.
- **Landing units proposed: 12 + U0 (the other hand's queue) + U-D10 (his).**

### G.2 What I could not determine

- The verdict words of these review files (my regex matched none; each is cited
  by path and sha in §2 so a reader can open it): `dispatch-recovery-implementation
  …/v4/reviewer-one/REPORT.md` [`8069090df792`]; `overflow-error-classification
  …/v2/reviewer-two/REPORT.md` [`402df8b660dc`]; `tenant-session-integration
  …/v2/reviewer-one/REPORT.md` [`02b1fadffec7`]; `session-claim-uuid-cure
  …/reviewer-one/REPORT.md` [`7c81e05a5310`]; `correction-issuance-workflow
  …/storage-v2/reviewer-one/independent-review.md` [`482101b93ecc`];
  `report-origin-access-foundation …/v2/reviewer-two/REPORT.md` [`3c447fa2f8c0`];
  `r6-contact-attempt-retention …/reviewer-one/REPORT.md` [`d1622de28a17`];
  `r3-intake-client …/v5/reviewer-two/REVIEW.md` [`a9da4ba76c6e`];
  `member-own-record-foundation …/backend/review-two/successor01/REVIEW.md`
  [`04654ca7fc0d`]; `member-system-proof-worker …/review/REPORT.md` [`8332f6601e93`];
  `member-card-proof-recovery …/review/REPORT.md` [`d3b91645ccba`];
  `member-system-proof-preparation …/review-one/FINAL-REVIEW.md` [`6caed4be895c`]
  and `db-tests/FINAL-REVIEW.md` [`4f0d7ee2448b`]; `intake-api-source-owner
  …/SOURCE-REVIEW.md` [`0ce3274c5e00`]; `oidc-expiry-validation …/SOURCE-REVIEW.md`
  [`3e9c32e6230e`]; `quarantine-row-composition …/reviewer-one/independent-review.md`
  [`04da01025902`]. Where the workstream map records a verdict for one of these, I
  say so and attribute it to that map.
- The recorded base of packets whose manifests carry no `source_sha256`
  (`report-text-boundary`, the member packets, `oidc-expiry-validation`,
  `migration-release-cure`); for those I state only whether their candidate bytes
  differ from `main` now.
- Whether the inference lane's `worker.py`/`walk.py`/`pipeline.py`/`runs.py`
  descend from `main@eb18e296` byte-for-byte (inferred from the predecessor chain
  only).
- Whether `test_migrations.py` pins a literal migration-file count (grep found the
  "COUNTING TRIPWIRE" comment only); the NOTE's item 3 is recorded as the other
  hand's claim.
- The exact three test modules of item 1 (the NOTE does not name them).
- Whether the stamp precedes or follows the amendment in the other hand's queue
  (the relayed order and the RESUME differ; §1.3).
- Whether landing the web tip's untimed labels is the Q6 "coupled reserved
  enactment" or an ordinary landing (§C U5: his to say).
- Whether an `owner_assigned` clock policy row is a migration or a reading of an
  existing clock (§E(i): a fork for him).
- The verdict of the untracked source12 worker-run audit (§F: none yet).
- Anything inside the four parked packages, the never-open set, or `build/`.

### G.3 What I corrected along the way

1. **The relayed collision claim.** The launching agent's message said the
   approval cure collides with P0 on `packages/spine/understand/pipeline.py`; the
   tracked G-1 delta does not touch that path (§1.2 command). The inference lane
   does (whole-file). Recorded in §1.2, §2.6 and §A.2.
2. **A first extraction over-counted.** My first path harvest read every product
   string in every manifest and reported ~250 paths per composition packet; those
   were inherited selections, not changes. It was replaced by patch headers plus
   per-tree byte comparison against `origin/main` (§0 definitions). The
   composition manifests' `composition` field turned out to be a lane label, not
   an own/inherited marker.
3. **The web lane's base.** I first assumed the web packets stacked on `main`'s
   web files; their recorded inputs resolve to packet-produced bytes and to G-1's
   web files at a version that is neither `main`'s nor HEAD's (§2.3).
4. **§2.6, twice** (in §F, append-only): the enabling review's sha and verdict, and
   the existence of the maker's worker-run record.
5. **The previous investigator's header** claimed one untracked directory at start;
   this run's own gate (§0) found three untracked items and says so.

### G.4 Method limits

- Every sha256 prefix in this file was recomputed from bytes in this tree during
  this run, except those explicitly attributed to the workstream map, the
  checkpoint HANDOFF or the RESUME.
- Static only; no runtime of any kind. Verdict words were found by regular
  expression over review-named markdown files; a verdict phrased without one of
  the listed words was not captured (G.2).
- `RESUME-2026-09-23.md` (184 KB) was read by grep, its board and its tail, never
  whole; the two campaign notes were read whole. Nothing under `build/` was
  opened.
- This file was scanned before closing for the shapes the person-data guard
  refuses (bare ten-digit runs beginning 2–9; e-mail addresses): none present.
- In the repository this run wrote only this file. Five read-only scripts and
  their outputs live in the session scratchpad, outside the tree.
