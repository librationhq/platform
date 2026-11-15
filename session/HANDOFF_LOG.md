# HANDOFF LOG — who held the pen, when, and what they left

*Append-only. One entry per pause or resume, newest at the bottom. Written by
`tools/session.py pause`, which appends here and prints the entry; it does not
commit, because every commit in this campaign goes through a ten-minute gate and
a pause that requires a landing is a pause nobody takes. **An uncommitted entry
here is a declared, benign dirty state and rides the next landing.**
`session.py status` says so in one line rather than reporting it as drift.*

**Format.** `## <ISO-8601 local> · <harness> · <pause|resume>` then: the commit,
the tree, what was done, what is next, and what is unfinished. Never edit an
entry; a correction is a new entry pointing back at the one it corrects.

**Every line of an entry is measured at the moment it is written.** An entry may
not describe a landing that has not landed, a tree it has not looked at, or a
state it expects to reach. If you are writing an entry before the thing is done,
you are writing a plan, and a plan does not go in this file.

---

## 2026-09-07T01:54:44+0530 · claude-code · pause

- **commit** `574902c` — `git rev-parse --short HEAD` at the moment this entry
  was written, on `main`.
- **tree** `clean at 574902c when this landing opened; 91 dirty path(s) at the moment this entry was written, all of them this landing's own`
- **what was done** The campaign was made harness-agnostic on the founder's
  rulings 3, 4 and 5 of 2026-09-05. Its evidence moved into `evidence/`; the two
  door files became one mirrored body with a marked harness-specific block each;
  eight per-harness adapters and one canonical door, `START_HERE.md`, were
  written; `tools/session.py` replaced hand-maintained state with a measurement;
  and `exchange/check_handoff.py`, which asserted counts a document carried, was
  deleted rather than repaired, because no document carries a count any more.
- **what is next** The stamp, on his word — `session/STATE.toml`'s docket item
  `stamp`, ruling 2 of 2026-09-03.
- **what is unfinished** Nothing is half-made. Three cures raised by independent
  verifiers are open and named in `fix_plan.md`'s banner rather than here, because
  a banner is read and a log entry is looked up. Two harnesses of the eight were
  observed running; the other six are documented, not driven, and every adapter
  says so in its own text.

---

## 2026-09-08T22:38:09+0530 · claude-code · landing

- **commit** `3bf4f8a` — `git rev-parse --short HEAD` at the moment this entry
  was written, on `main`.
- **tree** `clean at 3bf4f8a when this landing opened`
- **what was done** The founder installed the Cursor CLI, so a harness this
  campaign could only document became one it could drive, and driving it found
  a defect in its own adapter: the boot command in `session/harness/cursor.md`
  omitted `--trust`, and a fresh checkout is untrusted, so a headless run
  refused before reading anything — exit 1, stdout empty, the warning on
  stderr. That is the resume case. The flag is now in the command, with the
  refusal quoted and `--force`/`--yolo` named as the wrong reach.
- **what this entry corrects** The entry above says *“two harnesses of the
  eight were observed running; the other six are documented, not driven, and
  every adapter says so in its own text”*. That was true when written. It is
  now **three driven** — Claude Code, Codex, Cursor — and `cursor.md` no longer
  says it was never observed. **This log is append-only, so the earlier entry
  stands as written and this one supersedes it**. `fix_plan.md`'s two figures
  are left as written too — `THE_HANDOFF.md`:532 puts that file under THE
  WALLS as append-only, and a landed banner is in any case a record correct
  at the moment it stamped. **`evidence/` is written to by this landing** — four
  door reports are added under `evidence/doors/`, and that directory's README is
  re-derived because it counts its own contents. No landed door report is edited:
  those are records correct when they stamped, and ruling 6 refuses editing one so
  a later landing agrees with it. An earlier version of this entry said nothing
  under `evidence/` was touched; a banner door caught it, and it would have been
  false in a file that cannot be edited.
- **what is next** Unchanged: docket item 0, THE STAMP, and it is his.

---

## 2026-09-09T15:34:22+0530 · claude-code · landing

- **commit** `00864bf` — `git rev-parse --short HEAD` at the moment this entry
  was written, on `main`.
- **tree** `clean at 00864bf when this landing opened`
- **what was done** The judging half of the door identity landed: `tools/door.py`
  runs the records door in CI through the spine's own provider seam and maps the
  reply's last line to an exit code that never approves on anything but
  `RECORDS SAFE`; `.github/workflows/door.yml` posts that verdict as a review from
  the GitHub App `libration-door`; `test_door_verdict.py` witnesses the three
  decisions the program makes itself — reading the reply's last line, mapping
  it to an exit code, and what it does when the reading is nothing. The
  workflow is silent — every judging step skipped, the one step that runs saying
  so, the job green with no verdict — until the founder's three repository
  secrets exist, and that silence cannot become a false approval, because only
  the App's own APPROVE will satisfy the review rule once it is required.
- **what this entry corrects** Nothing in the entries above is falsified by this
  landing. The door identity's design is recorded in the banner this landing
  appends to `fix_plan.md`; the code door's report on the package lands beside
  it under `evidence/doors/`, and that directory's README is re-derived. No landed
  door report is edited.
- **what is next** The founder's four steps in `build/identity/RUNBOOK.md`:
  create the App from its manifest, generate its private key, install it on
  `platform`, and set the three secrets from his own shell — the key must
  never pass through a maker's. Then the hand proves on a throwaway repository
  that the App's review satisfies the rule, tests the rollback there, and only
  then flips branch protection on `main`.

---

## 2026-09-09T17:55:55+0530 · claude-code · landing

- **commit** `dac8ebf` — `git rev-parse --short HEAD` at the moment this entry
  was written, on `main`.
- **tree** `clean at dac8ebf when this landing opened`
- **what was done** Phase 3 of the founder's 2026-09-08 order landed: the vault
  tiered as measured, in `exchange/VAULT_TIERS_2026-09-09.md`, on the four
  cloud inventories that land beside it under `evidence/cloud/`. Tier 0 —
  the never-open material already tracked in plaintext — is accepted as-is by the
  founder's word, with the risk and what reopens it written down. An agent
  may hold exactly three secrets, all GitHub Actions secrets set by his shell
  and none existing yet: the App's identifier, the door identity's key and a
  model key. No agent is granted any read of the
  runtime vault; the product's secrets stay behind Gate A, which this landing
  does not touch. `evidence/README.md`'s typed live-tree count is replaced by
  the derivation its own preamble preaches.
- **what this entry corrects** Nothing in the entries above is falsified by this
  landing. The door landing's banner-door report, the records door that
  refused its first pull request, and the records door that cleared its
  re-land (#140) land here, because a landing cannot carry the report of the
  door that clears it. No landed door report is edited.
- **what is next** Phase 4: the amendment to ruling 5 (drafted, not law) and
  `session/harness/copilot.md`'s two-clause cure — landing only once the door
  identity is proven live by the founder's four steps, the throwaway proof,
  and the flip of branch protection on `main`.

---

## 2026-09-10T04:07:13+0530 · claude-code · landing

- **commit** `2ab12f4` — `git rev-parse --short HEAD` at the moment this entry
  was written, on `main`.
- **tree** `clean at 2ab12f4 when this landing opened`
- **what was done** The ceremony's own merge conditions were made true across
  the founder's coming flip of branch protection. `exchange/THE_HANDOFF.md`
  §4.5 and §4.6 said nine check runs; since the door landing there are ten, and
  the tenth, `the door (libration-door)`, is now named with the others. §4.6
  condition 3 said `reviews=0`; it now keys on the review's author and the
  door's latest verdict, never a count — every review present is by the App
  `libration-door`, and its most recent review is an `APPROVE` — and reads
  from `main`'s protection whether that approval is also required: while it
  carries no `required_pull_request_reviews`, no review and the door's
  `APPROVE` both pass; once it does, the door's `APPROVE` is required. In
  `session/harness/copilot.md` the clause that a cloud agent cannot see
  `evidence/` is struck, because ruling 3 put `evidence/` in the repository;
  the clause that it cannot hold the ceremony stands until ruling 5 is
  amended. No code changed: nothing in `tools/session.py` or the tests asserts
  a review count or a check-run count.
- **what this entry corrects** The two counts and the reviews condition above
  were stale or about to be; nothing else in the entries above is falsified.
  The vault landing's door reports land here, because a landing cannot carry
  the report of the door that clears it; the banner door's report lands with
  a marked redaction of two retired claim strings it had quoted, which the
  repository's whole-tree guard forbids outside `fix_plan.md` and its own
  declaring test. No landed door report is edited.
- **what is next** The founder's hand: the App, its key, the installation, the
  throwaway proof run from his shell, the three secrets on `platform`; then one
  pull request judged by the door here; then the flip, which this landing makes
  survivable; then one landing merged on the App's review, carrying the proof's
  evidence and the gate captures not yet in the repository; then ruling 5
  amended.

---

## 2026-09-10T10:30:34+0530 · claude-code · landing

- **commit** `7f6ec4f` — `git rev-parse --short HEAD` at the moment this entry
  was written, on `main`.
- **tree** `clean at 7f6ec4f when this landing opened`
- **what was done** The door judges through Claude Code on the founder's
  subscription. On 2026-09-10 he refused a model key and ruled that the door
  must judge through a harness he already pays for, with no per-token billing
  (ruling 10), under the model rule he had given the same day (ruling 7).
  `tools/door.py` now runs the Claude Code CLI as a subprocess on the
  subscription token — no tools, the pull request's own settings never
  loaded, a fresh working directory, no API key in the child's environment —
  with model `best` and effort `max` as fallbacks that the repository
  variables `DOOR_MODEL` and `DOOR_EFFORT` override without a landing; the
  workflow is configured by the App's two secrets and
  `CLAUDE_CODE_OAUTH_TOKEN`, installs Claude Code instead of the spine's
  dependencies, and still posts the verdict as the App. The witness grew to
  cover the harness call. The rulings' record lands with phase 4; this
  landing cites it by the file that will carry it.
- **what this entry corrects** The door landing's entry said the door
  inherits D-015's pin and judges through the spine's provider seam on an API
  key; from this landing it judges through the harness under the rulings,
  D-015 remains the product runtime's own pin, and the seam is untouched. The
  previous landing's door reports land here. No landed door report is edited.
- **what is next** The founder's two steps — the subscription token as a
  secret, the rotated App key re-set — then this landing's own pull request
  judged by the door, then the flip.

---

## 2026-09-10T14:42:20+0530 · claude-code · landing

- **commit** `d859d82` — `git rev-parse --short HEAD` at the moment this entry
  was written, on `main`.
- **tree** `clean at d859d82 when this landing opened`
- **what was done** The door lists gate captures instead of reading them.
  `tools/door.py` refuses a diff over its byte cap, and the door's job is one
  of the ten check runs §4.6 requires, so a landing whose diff exceeds the cap
  cannot merge; the proof's evidence, the next landing, was measured at about
  three times the cap, most of it gate captures under `evidence/captures/`
  that a judge without tools can verify against nothing. The program now
  carries `MANIFEST_PREFIXES`: a changed path under a manifested prefix is
  never inlined — the brief carries its git status, path, byte size at head
  and the sha256 of the blob, the inlined diff excludes those paths, and the
  cap applies to the inlined diff alone. The harness call, the verdict
  grammar and the exit codes do not move. The witness grew to cover the
  manifest on temporary git repositories. The previous landing's door
  reports land here.
- **what this entry corrects** Nothing in an earlier entry is false; the
  harness landing's entry said the door's brief carries the diff, which it
  still does for every path outside the manifested prefixes. No landed door
  report is edited.
- **what is next** The proof's evidence lands under the flipped protection,
  its captures manifested; then ruling 5 is amended in the record.

---

## 2026-09-10T16:06:03+0530 · claude-code · landing

- **commit** `a1b6a4f` — `git rev-parse --short HEAD` at the moment this entry
  was written, on `main`.
- **tree** `clean at a1b6a4f when this landing opened`
- **what was done** The second landing under the founder's flip, after the
  one that taught the door to list gate captures instead of reading them:
  `main` requires one approving review, and this pull request merged on the
  App `libration-door`'s APPROVE and no other — the mechanism the coming
  amendment to ruling 5 names, exercised twice now before the rule that
  names it lands. The evidence of how that identity was proven lands under
  `evidence/identity/`: the proof record from the throwaway repository, the
  marker it wrote, the two protection objects saved before the flip's two
  attempts and the body GitHub refused on the first, with a README saying
  what each is. Beside them, under `harness/`, 9 records stand behind the
  founder's ruling that there is no API key ever and the door judges through
  Claude Code on the subscription he already pays for, and behind the two
  cures that followed it — the harness design, which the ruling forced, and
  the manifest design, which the diff cap forced once the captures were
  counted — two
  research reports on the two harnesses, the cost measurement, one live
  judgement with its report, and two probes, carried with the hedges they
  were written with. Ruling 3's debt is paid:
  34 gate captures that lived only in the campaign directory land under
  `evidence/captures/`, reaching the door as names, a count and digests
  rather than as bytes, and their README keeps its counts over the
  migration's 43 files as the record they are while gaining a re-derived
  section over everything added since.
- **what this entry corrects** The captures README's whole-directory sentence
  was true at the migration and is re-derived now, with the counts beside it
  left standing as the set they measured; every other entry above stands.
  The previous landing's door reports land here. No landed door report is
  edited.
- **what is next** Ruling 5 amended by substitution — the record of the
  founder's rulings of 2026-09-08, 2026-09-09 and 2026-09-10, every open
  restatement pointed at the amendment, the sealed pair under his written
  permission — landed through the same door; then the campaign parks at the
  buildout's door.

---

## 2026-09-10T18:15:43+0530 · claude-code · landing

- **commit** `27454de` — `git rev-parse --short HEAD` at the moment this entry
  was written, on `main`.
- **tree** `clean at 27454de when this landing opened`
- **what was done** Phase 4, the last of the founder's 2026-09-08 order: ruling 5
  of 2026-09-05 is amended by substitution. `exchange/RULINGS_2026-09-08.md`
  lands as the record of his rulings of 2026-09-08, 2026-09-09 and 2026-09-10,
  with one closing item that records the mechanism's first day rather than
  ruling on it. The amendment, ratified in text: a delegated, scheduled or
  unattended session is the accountable hand only when its landing carries an
  approving review posted by the door identity `libration-door`; absent that
  review it stays report-only, and D-074's closing sentence stands. Every open
  document that restated the barring clause now points at the amendment, the
  mirrored pair `CLAUDE.md`/`AGENTS.md` among them under his written permission
  for that one sealed edit, `tools/session.py`'s never-open set gains
  `exchange/sealed-lane/` on his ruling, and `session/harness/copilot.md` no
  longer bars a cloud agent from holding the ceremony as an absolute.
  `exchange/THE_HANDOFF.md` §4.7 gains a seventh fact for a records door: the
  door's own review carries a meta line naming the model that served and the
  effort the run asked for, and the records door records both and says whether
  that model was the most capable the harness could reach on that path that
  day, or which repository variable was re-pointed and why — the founder's
  ruling 7 made checkable from a pull request's own artifacts. `tools/door.py`
  slices §4.7 out of the canon at run time, so the seventh check reaches the
  judge from the canon — but the program hard-coded the count in three places
  (the brief's order `Run all six.`, the module docstring and the rubric's own
  error string), which a code door refused, so `tools/door.py` now orders every
  check the mandate lists and no count reaches the judge (its docstring names
  only what this landing did), and its review meta line gains
  `effort requested: …` beside `model served: …` because the effort the run
  asked for reached only the transcript artifact and the seventh fact asks a
  records door to read both out of the review itself;
  `packages/spine/tests/test_door_verdict.py` gains the witnesses for all three.
  This landing itself goes through that door and merges on the App's review
  under the protection the founder flipped — the mechanism the rule names,
  exercised by the landing that names it.
- **what this entry corrects** The barring clause as restated in the entries
  above was true when written; from this landing it has a second way to be
  satisfied. Every rewritten file here is main's own copy with this landing's
  hunks applied, re-based after the harness landing, so nothing that landed
  since is reverted by an overwrite. The previous landing's door reports land
  here. No landed door report is edited.
- **what is next** The Libration AI Platform buildout, which this landing does
  not authorise: it ends the four-phase order and parks the campaign at the
  buildout's door, with the open items the record's closing item gathers. Its
  first landing carries this landing's own door reports.

---

## 2026-09-11T01:57:49+0530 · claude-code · landing

- **commit** `2961a1f` — `git rev-parse --short HEAD` at the moment this entry was
  written, on `main`.
- **tree** `clean at 2961a1f when this landing opened`
- **what was done** The five defects of the verification campaign that touch no
  sealed path and collide with no ruling. `tools/session.py`'s `LOG_TYPES` gains
  the `landing` type, which it had never named though the log is mostly landings,
  and `resume` now states above the entry it shows how many entries followed it,
  of what type, and how long ago it was written — it refused loudly on an absent
  checkpoint and said nothing on a stale one. `--state`, the state file at its
  default path, the log that `pause` and `resume` append to, and `status` now all
  pass the never-open guard before anything is read or written, and the wall is
  tested on the case-folded whole path; `--state` had read a walled path, echoed
  bytes of it in a parse error, and would have written to it on `pause`.
  `verify --selftest` now carries the real tree's
  verdict as well as its own; it had exited 0 and printed its own success over a
  tree whose rows were red, which is the one mode whose purpose is to prove the
  checker can fail. `START_HERE.md` step 1 no longer prescribes `tail -40`, which
  had begun inside the newest entry and showed no header, timestamp or commit.
  `exchange/THE_HANDOFF.md` §2.2 now names `exchange/sealed-lane/`, which the
  founder's ruling 6 of 2026-09-08 and `tools/session.py` both carried and the
  wall list did not. `packages/spine/tests/test_session_tool.py` carries the
  witnesses for the three code cures, each red against the previous bytes.
- **what this entry corrects** Nothing landed before this is reverted; every
  rewritten file is `main`'s own copy with these hunks applied. The cross-machine
  gap is NOT closed here: a pause still commits nothing, and a resume elsewhere is
  exact only as of the last landing.
- **what is next** The founder's word on the stamp, docket item 0, which is the
  next act and is his. Three defects are his forks and are not fixed here: the boot
  ritual that routes a cold hand out of the repository, the gstack preflight that
  depends on a harness's own directory, and the report-only role that no code
  enforces. The campaign's own reports and the record of which
  harnesses were and were not driven ride a later landing.

---

## 2026-09-11T03:35:17+0530 · claude-code · landing

- **commit** `68f5d7a` — `git rev-parse --short HEAD` at the moment this entry was
  written, on `main`.
- **tree** `clean at 68f5d7a when this landing opened`
- **what was done** The door's manifest fix, the second of the verification
  campaign's cure landings. `tools/door.py` lists a path under a manifested prefix
  instead of inlining its bytes; a file RENAMED into that prefix defeated the rule
  from the other side, because the old path sat outside the prefix and the
  exclusion never reached it, so the whole body was inlined under the old name
  beneath a manifest block saying it was not in the brief. The door now manifests
  such a rename on one line — status R, both paths, the new path's bytes and
  sha256 — and inlines it under neither path, unless the old name has become a
  directory holding new files, in which case nothing is excluded and everything is
  judged. A capture whose name git C-quotes (a double quote or a backslash, which
  `core.quotePath` never suppresses) was neither manifested nor inlined; the door
  now unquotes what git wrote before it classifies a path. The size the cap is
  measured against is the larger of the diff before and after the exclusion, so a
  rename over the cap still
  exits 2 and a landing the door could not judge cannot become one it approves.
  The briefs for the two most recent real landings rebuild byte-identical.
  `packages/spine/tests/test_door_verdict.py` carries the twelve new witnesses; ten
  are red against the previous program, and the over-cap guard and the
  ordinary-line control are green on both sides by design.
- **what this entry corrects** Nothing landed before this is reverted; both
  rewritten files are `main`'s own copies with these hunks applied. A copy's source
  stays inlined on purpose, an add of an enormous capture is still uncapped as it
  always was, and two landed records now describe a narrower mechanism than the one
  that runs and are not edited.
- **what is next** The evidence landing: the verification campaign's own records,
  the report backlog, and this landing's and the cure landing's door reports land
  under `evidence/`. Then the founder's word on the stamp, docket item 0, which is
  the next act and is his.

---

## 2026-09-11T05:05:05+0530 · claude-code · landing

- **commit** `4133a2b` — `git rev-parse --short HEAD` at the moment this entry was
  written, on `main`.
- **tree** `clean at 4133a2b when this landing opened`
- **what was done** The verification campaign's own records enter the repository
  under the founder's ruling 3 of 2026-09-05, together with the report backlog that
  had queued behind them. `evidence/verify/` is a new directory holding the register
  of the canon's promises, the matrix that tried them at their edges, the enforcement
  audit and the independent door that refused three of its six findings, the
  continuity door, four executed runtime edge cases, a cold boarding exam, a resume
  exam, and every raw artifact those documents were written against. Its own README
  declares per file what each one says about its own hand and refuses to guess where
  a file declares nothing. The backlog of door reports joins `evidence/doors/` and
  one gate capture joins `evidence/captures/`; both directories re-derive their own
  counts through the shared generators rather than being told what they hold. Two
  landed files gain a dated append and neither loses a line:
  `evidence/identity/harness/research/probe-best-after-ci.md` gains the addendum in
  which the experiment its landed text left open was finally run, and
  `evals/records/door-d132-2026-08-26.md` gains a correction naming the one
  corroborating leg of its check C9 that was void on the day it was written, because
  it took `today` on the local clock while the filename it predicted is minted on
  UTC. Both appends are proven append-only by byte prefix rather than by a deletion
  count, which is the only test a line rewritten and re-added in order cannot pass.
- **what this entry corrects** Nothing landed before this is reverted and no landed
  line is edited. The correction to the D-132 record strikes one leg of one check;
  that check's verdict stands on its primary grounds, which the correction re-drove.
  The appended addendum carries one marked redaction, a ten-digit review id dotted
  after its fifth digit because the tree's own person-data guard reads a bare
  ten-digit run as a telephone number, and it declares the redaction in its own text
  rather than editing the note the file already carried.
- **what is next** This landing re-verifies nothing: the documents are one
  campaign's measurements on one day against one commit, and carrying them into the
  repository makes them retrievable rather than true. Every promise standing NOT
  VERIFIED still stands so — nothing here was driven on another machine, in Cursor
  or Windsurf, or in any cloud harness. The door reports of the cure landing and of
  the manifest landing are still being written and ride a later landing; each needs
  a row in the shared provenance before its own window will run.

---

## 2026-09-11T06:57:59+0530 · claude-code · landing

- **commit** `3e16142` — `git rev-parse --short HEAD` at the moment this entry was
  written, on `main`.
- **tree** `clean at 3e16142 when this landing opened`
- **what was done** The door reports of four landings enter `evidence/doors/` under
  the founder's ruling 3 of 2026-09-05, which put the campaign's evidence in the
  repository because a harness on another machine or a fresh clone had none of it.
  The ruling landing's code door and the identity landing's phase-2 scripts door had
  been staged and held back once already, because the records door reads the whole
  diff inlined and refuses above its own cap; they are joined here by the evidence
  landing's own code and scripts doors and by the manifest2 landing's. Each report
  is the bytes its door wrote, carried unedited except where this entry says
  otherwise — two copies carry one dotted id and, at line 3, the landed disclosure
  note that declares it — and each is declared in the shared
  provenance the doors README generator reads — that generator refuses any file in
  the directory whose provenance is undeclared, so a carried report cannot arrive
  anonymously. The README re-derives its own counts, its kind table and its
  door/coordinator/unestablished split from the directory as it stands after the
  copy, rather than being told what it holds. No landed line is edited by any of
  this: every path in the package is an addition, and a staged path that already
  existed on `main` refuses the window before a byte is copied. The three paths the
  window writes besides the package are the landing's own paperwork rather than
  additions — the banner is inserted at the top of `fix_plan.md`'s `## Now` and
  nothing there is removed, one entry is appended to this file, and
  `evidence/doors/README.md` is rewritten in place by the shared generator from the
  directory as it then stands.
- **what this entry corrects** Nothing landed before this is reverted; the one
  rewritten file, `evidence/doors/README.md`, is `main`'s own copy with the shared
  generator's re-derivation applied, and no other landed line is edited. Two carried
  reports each have one bare ten-digit run dotted after its fifth digit in the copy,
  because the tree's own person-data guard reads a bare ten-digit run as a telephone
  number; both are declared in the banner by file and by line. Apart from that dot
  and, at line 3 of each of those two, the landed disclosure note that declares it,
  no byte of any carried report was changed.
- **what is next** This landing re-adjudicates nothing. Every report here is a
  record of what its door measured on the day it was written, against the commit it
  names; carrying it into the repository makes it retrievable rather than correct,
  and where two reports disagree the disagreement is the record. 7 door reports are staged under 2 other evidence landings' packages and absent from `main` — `banner-door-cure`, `banner-door-manifest2`, `code-door-cure`, `code-door-model`, `records-door-147`, `records-door-148`, `scripts-door-cure`, 791,667 bytes between them, for the same
  cap that split this backlog in the first place. The door reports of this
  landing are written after it and ride a later one; each needs a row in the shared
  provenance before its own window will run.

---

## 2026-09-11T08:27:05+0530 · claude-code · landing

- **commit** `6d87a05` — `git rev-parse --short HEAD` at the moment this entry was
  written, on `main`.
- **tree** `clean at 6d87a05 when this landing opened`
- **what was done** The cure landing's own four door reports enter `evidence/doors/`
  under the founder's ruling 3 of 2026-09-05, which put the campaign's evidence in
  the repository because a harness on another machine or a fresh clone had none of
  it. They are that landing's code door, its scripts door, its banner door and the
  records door of the pull request that merged it — the largest single block any one
  landing's doors make up, which is why they were kept together here rather than
  divided between two packages. The backlog is split across evidence landings by
  what was final when each package was staged and by what fits under the cap the
  records door reads the whole diff against, NOT by a rule that keeps one landing's
  reports together: the ruling landing's reports and the manifest2 landing's each
  ride two different evidence landings. A FIFTH REPORT RIDES WITH THEM: the model-rule
  landing's code door, which had never been staged for any landing and carried no
  row in the shared provenance. It was found by counting the campaign's door
  reports against every package rather than against one landing's neighbours, and
  that count is now what the banner's own backlog figure is measured by, so a report
  cannot go missing that way again. Each report is the bytes its door wrote, carried
  unedited, and each is declared in the shared provenance the doors README generator
  reads — that generator refuses any file in the directory whose provenance is
  undeclared, so a carried report cannot arrive anonymously. The README re-derives
  its own counts, its kind table and its door/coordinator/unestablished split from
  the directory as it stands after the copy, rather than being told what it holds.
  No landed line is edited by any of this: every path in the package is an addition,
  and a staged path that already existed on `main` refuses the window before a byte
  is copied. The three paths the window writes besides the package are the landing's
  own paperwork rather than additions — the banner is inserted at the top of
  `fix_plan.md`'s `## Now` and nothing there is removed, one entry is appended to
  this file, and `evidence/doors/README.md` is rewritten in place by the shared
  generator from the directory as it then stands.
- **what this entry corrects** Nothing landed before this is reverted, no landed
  line is edited by any of them, and no byte of any carried report was changed. The
  tree's own person-data guard was driven over all five reports and reds none of them,
  so this landing carries no dotted id and no redaction of any other kind.
- **what is next** This landing re-adjudicates nothing. Every report here is a
  record of what its door measured on the day it was written, against the commit it
  names; carrying it into the repository makes it retrievable rather than correct,
  and where two reports disagree the disagreement is the record. The manifest2
  landing's banner door and its records door are not here and ride a later landing.
  The door reports of this landing are written after it and ride a later one; each
  needs a row in the shared provenance before its own window will run.

---

## 2026-09-11T10:07:18+0530 · claude-code · landing

- **commit** `1ee4b42` — `git rev-parse --short HEAD` at the moment this entry was
  written, on `main`.
- **tree** `clean at 1ee4b42 when this landing opened`
- **what was done** The manifest2 landing's remaining door reports enter
  `evidence/doors/` under the founder's ruling 3 of 2026-09-05, which put the
  campaign's evidence in the repository because a harness on another machine or a
  fresh clone had none of it. They are that landing's banner door and the records
  door of the pull request that merged it. The door-report backlog was split across
  evidence landings because the records door reads the whole diff inlined and refuses
  above its own cap; these bytes were still being written when the earlier packages
  were staged, which is why they ride here and not there. They are final now and they
  are carried unedited. Each is declared in the shared provenance the doors README
  generator reads — that generator refuses any file in the directory whose provenance
  is undeclared, so a carried report cannot arrive anonymously — and the README
  re-derives its own counts, its kind table and its door/coordinator/unestablished
  split from the directory as it stands after the copy, rather than being told what it
  holds. No landed line is edited by any of this: every path in the package is an
  addition, and a staged path that already existed on `main` refuses the window
  before a byte is copied. The three paths the window writes besides the package are
  the landing's own paperwork rather than additions — the banner is inserted at the
  top of `fix_plan.md`'s `## Now` and nothing there is removed, one entry is appended
  to this file, and `evidence/doors/README.md` is rewritten in place by the shared
  generator from the directory as it then stands.
- **what this entry corrects** Nothing landed before this is reverted, no landed
  line is edited by any of them, and no byte of either carried report was changed. The
  tree's own
  person-data guard was driven over every one of the two reports and reds none of
  them, so this landing carries no dotted id and no redaction of any other kind.
- **what is next** This landing re-adjudicates nothing. Each report is a record of
  what its door measured on the day it was written, against the commit it names;
  carrying it into the repository makes it retrievable rather than correct. Each of
  them concluded what its own last line says, read from the staged bytes rather than
  remembered: `banner-door-manifest2` closes `BANNER SAFE`, `records-door-148` closes `RECORDS SAFE`. Where a door refused in one round and cured and re-signed in a
  later one, both rounds are in the file and the later line is the verdict, and this
  landing settles, re-opens and re-adjudicates neither. THE ROOM THIS LANDING HELD IS
  NOW FILLED: it was staged
  holding room for a report that did not exist yet — the records door of the manifest2
  landing, written only after that landing's pull request merged — and that room was
  held by a refusal rather than by a comment, in a declared set checked both ways: a
  declared report absent from the package refuses, and a staged report absent from the
  declaration refuses. The pull request has merged and `main` carries that merge, the
  door has
  written, and the file is carried here. No number was invented while the room was
  open. The door reports of this landing are written after it and ride a later one, on
  the same rule.

---

## 2026-09-11T18:00:00+0530 · claude-code · landing

- **commit** `9ea044a` — `git rev-parse --short HEAD` at the moment this entry was
  written, on `main`.
- **tree** `clean at 9ea044a when this landing opened`
- **what was done** The records of the earlier landings enter the repository under the
  founder's ruling 3 of 2026-09-05, which put the campaign's evidence here because a
  harness on another machine or a fresh clone had none of it: 4 door reports into
  `evidence/doors/`, 7 gate captures into `evidence/captures/` and 4 maker reports into
  `evidence/makers/`. What that ruling covers is not door reports alone — it is the
  record of how the work was done, which is the doors' judgements, the gate runs that
  produced them and the makers' own accounts of what they built and what they got wrong.
  The backlog was split across landings because the records door reads the whole diff
  inlined and refuses above its own cap. Each carried file is placed under the
  convention its own directory states, and every door report is declared in the shared
  provenance the doors README generator reads — that generator refuses any file in that
  directory whose provenance is undeclared, so a carried report cannot arrive
  anonymously. No landed line is edited by any of them: every path in the package is an
  addition, and a staged path that already existed on `main` refuses the window before a
  byte is copied. The four paths the window writes besides the package are the landing's
  own paperwork rather than additions, and which they are is derived from the kinds the
  package carries rather than listed by hand — `fix_plan.md`, the banner inserted at the
  top of its `## Now`, where nothing is removed; `session/HANDOFF_LOG.md`, one entry
  appended to this file; `evidence/doors/README.md`, rewritten in place by the shared
  generator from the directory as it then stands; and `evidence/captures/README.md`, its
  whole-directory sentence and its re-derived section rewritten in place — the 13111
  bytes above that heading are the migration's own record and this landing rewrites
  exactly 1 line of them, the whole-directory sentence the generator re-derives, leaving
  every other paragraph as the migration wrote it. `evidence/makers/README.md` is not
  among them and is written by no landing: it is hand-written and deliberately carries
  no table and no count.
- **what this entry corrects** Nothing landed before this is reverted and no landed line
  is edited by any of them. The tree's own person-data guard was driven over every one
  of the fifteen staged files and reds none of them, so this landing carries no dotted
  run and no redaction of any other kind, and every carried file is its source byte for
  byte.
- **what is next** This landing re-adjudicates nothing. Each record is what its author
  wrote on the day it was written, against the commit it names; carrying it into the
  repository makes it retrievable rather than correct. A door report is a verification,
  a maker report is a claim by the party with the strongest interest in the work being
  sound, and a gate capture is the machine's own stdout — three different weights,
  carried on the same footing and read for what each is. Each carried door report
  concluded what its own last line says, read from the staged bytes rather than
  remembered: `banner-door-evidence2` closes `BANNER SAFE`, `banner-door-evidence3`
  closes `BANNER SAFE`, `records-door-149` closes `RECORDS SAFE` and
  `scripts-door-evidence3` closes `SCRIPTS SAFE`. Where a door refused in one round and
  cured and re-signed in a later one, both rounds are in the file and the later line is
  the verdict, and this landing settles, re-opens and re-adjudicates neither. The door
  reports of this landing are written after it and ride the first later landing whose
  MEASURED headroom under the records door's cap admits them — the buildout's first
  unless a measurement shows an earlier one has room, and no landing promises to carry
  the next one's. The figures are in the banner, measured there; this entry states the
  rule without them, so nothing here goes stale as those reports grow. Each needs a row
  in the shared provenance before the landing that carries it will run.

---

## 2026-09-12T00:16:03+0530 · claude-code · landing

- **commit** `0f931f8` — `git rev-parse --short HEAD` at the moment this entry was
  written, on `main`.
- **tree** `clean at 0f931f8 when this landing opened`
- **what was done** The records of the earlier landings enter the repository under the
  founder's ruling 3 of 2026-09-05, which put the campaign's evidence here because a
  harness on another machine or a fresh clone had none of it: 7 door reports into
  `evidence/doors/` and 1 maker report into `evidence/makers/`. What that ruling covers
  is not door reports alone — it is the record of how the work was done, which is the
  doors' judgements, the gate runs that produced them and the makers' own accounts of
  what they built and what they got wrong. The backlog was split across landings because
  the records door reads the whole diff inlined and refuses above its own cap. Each
  carried file is placed under the convention its own directory states, and every door
  report is declared in the shared provenance the doors README generator reads — that
  generator refuses any file in that directory whose provenance is undeclared, so a
  carried report cannot arrive anonymously. No landed line is edited by any of them:
  every path in the package is an addition, and a staged path that already existed on
  `main` refuses the window before a byte is copied. The three paths the window writes
  besides the package are the landing's own paperwork rather than additions, and which
  they are is derived from the kinds the package carries rather than listed by hand —
  `fix_plan.md`, the banner inserted at the top of its `## Now`, where nothing is
  removed; `session/HANDOFF_LOG.md`, one entry appended to this file; and
  `evidence/doors/README.md`, rewritten in place by the shared generator from the
  directory as it then stands. `evidence/makers/README.md` is not among them and is
  written by no landing: it is hand-written and deliberately carries no table and no
  count.
- **what this entry corrects** Nothing landed before this is reverted and no landed line
  is edited by any of them. The tree's own person-data guard was driven over every one
  of the eight staged files and reds none of them, so this landing carries no dotted run
  and no redaction of any other kind, and every carried file is its source byte for
  byte.
- **what is next** This landing re-adjudicates nothing. Each record is what its author
  wrote on the day it was written, against the commit it names; carrying it into the
  repository makes it retrievable rather than correct. A door report is a verification,
  a maker report is a claim by the party with the strongest interest in the work being
  sound, and a gate capture is the machine's own stdout — three different weights,
  carried on the same footing and read for what each is. Each carried door report
  concluded what its own last line says, read from the staged bytes rather than
  remembered: `banner-door-evidence4` closes `BANNER SAFE`, `banner-door-evidence5`
  closes `BANNER SAFE`, `code-door-evidence4` closes `CODE SAFE`, `records-door-151`
  closes `RECORDS SAFE`, `records-door-152` closes `RECORDS SAFE`,
  `scripts-door-evidence4` closes `SCRIPTS SAFE` and `scripts-door-evidence5` closes
  `SCRIPTS SAFE`. Where a door refused in one round and cured and re-signed in a later
  one, both rounds are in the file and the later line is the verdict, and this landing
  settles, re-opens and re-adjudicates neither. The door reports of this landing are
  written after it and ride the first later landing whose MEASURED headroom under the
  records door's cap admits them — the buildout's first unless a measurement shows an
  earlier one has room, and no landing promises to carry the next one's. The figures are
  in the banner, measured there; this entry states the rule without them, so nothing
  here goes stale as those reports grow. Each needs a row in the shared provenance
  before the landing that carries it will run.

---

## 2026-09-12T02:57:58+0530 · claude-code · landing

- **commit** `a2d8983` — `git rev-parse --short HEAD` at the moment this entry was
  written, on `main`.
- **tree** `clean at a2d8983 when this landing opened`
- **what was done** The records of the earlier landings enter the repository under the
  founder's ruling 3 of 2026-09-05, which put the campaign's evidence here because a
  harness on another machine or a fresh clone had none of it: 6 maker reports into
  `evidence/makers/`. What that ruling covers is not door reports alone — it is the
  record of how the work was done, which is the doors' judgements, the gate runs that
  produced them and the makers' own accounts of what they built and what they got wrong.
  The backlog was split across landings because the records door reads the whole diff
  inlined and refuses above its own cap. Each carried file is placed under the
  convention its own directory states, and every door report is declared in the shared
  provenance the doors README generator reads — that generator refuses any file in that
  directory whose provenance is undeclared, so a carried report cannot arrive
  anonymously. No landed line is edited by any of them: every path in the package is an
  addition, and a staged path that already existed on `main` refuses the window before a
  byte is copied. The two paths the window writes besides the package are the landing's
  own paperwork rather than additions, and which they are is derived from the kinds the
  package carries rather than listed by hand — `fix_plan.md`, the banner inserted at the
  top of its `## Now`, where nothing is removed and `session/HANDOFF_LOG.md`, one entry
  appended to this file. `evidence/makers/README.md` is not among them and is written by
  no landing: it is hand-written and deliberately carries no table and no count.
- **what this entry corrects** Nothing landed before this is reverted and no landed line
  is edited by any of them. The tree's own person-data guard was driven over every one
  of the six staged files and reds none of them as they are carried, and three copies
  carry a ten-digit run the guard reads as a telephone number written with a middle dot
  after its fifth digit — `evidence2-report.md`, `evidence3-report.md` and
  `manifest2-report.md` — each disclosed at line 3 of its own copy in the wording `main`
  already carries, and each proved to differ from its source by that disclosure and
  those runs and by nothing else. That is the whole of what differs between any carried
  file and the file it was copied from.
- **what is next** This landing re-adjudicates nothing. Each record is what its author
  wrote on the day it was written, against the commit it names; carrying it into the
  repository makes it retrievable rather than correct. A door report is a verification,
  a maker report is a claim by the party with the strongest interest in the work being
  sound, and a gate capture is the machine's own stdout — three different weights,
  carried on the same footing and read for what each is. No door report is carried here,
  so there is no verdict line to read: a maker's report ends on no verdict because it is
  a claim and not a verification, which is the standing rule `evidence/makers/README.md`
  states over that whole directory, and a gate capture ends on the machine's own
  `RESULT:` line. The door reports of this landing are written after it and ride the
  first later landing whose MEASURED headroom under the records door's cap admits them —
  the buildout's first unless a measurement shows an earlier one has room, and no
  landing promises to carry the next one's. The figures are in the banner, measured
  there; this entry states the rule without them, so nothing here goes stale as those
  reports grow. Each needs a row in the shared provenance before the landing that
  carries it will run.

---

## 2026-09-12T13:41:44+0530 · claude-code · landing

- **commit** `eb40ec9` — `git rev-parse --short HEAD` at the moment this entry was
  written, on `main`.
- **tree** `clean at eb40ec9 when this landing opened`
- **what was done** The founder's two rulings of 2026-09-12 land together because they are
  one question — what a hand must have before it can work here. **R2, the boot path.** In
  the shared body of `CLAUDE.md` and `AGENTS.md`, the `START_HERE.md` paragraph and its
  `@START_HERE.md` include now stand first, directly under the harness fence, and the
  vault pointer follows them. The include stays exactly where the pair's own parenthetical
  says it must — in the shared body, because two surveyed harnesses honour it and one of
  them reads only one half. The pointer's text is rewritten to say what it now is:
  enrichment that applies only when `~/Work/Libration Docs/1_Truth/CONTINUITY_CHARTER.md`
  is reachable on this machine, never a prerequisite, and depended on by nothing in this
  repository. It stays a pointer because `crucible/BOOK_0_MANIFEST.md` §3 says the vault
  is never copied, never hashed into this repo and never quoted. **R3, gstack.** His
  words: *"Currently I am the only person. There is no team. It is me and my AI agents,
  (which is you- Claude Code, Codex, and Cursor). So no need for GStack team. And the
  architecture remains Harness and IDE agnostic."* So gstack leaves the repository: the
  shared `## gstack (REQUIRED — global install)` section, the Claude Code harness bullet,
  the Codex harness bullet, the hook `.claude/hooks/check-gstack.sh` and its `PreToolUse`
  row in `.claude/settings.json`. The `SessionStart` initiation hook is untouched and is
  now the only hook the file declares. In the same package `START_HERE.md` gains one
  section, *On a new machine*, carrying the clone-and-resume pair, the fact that `resume`
  writes a log entry where `status` does not, what TRAVELING mode is in the initiation
  hook's own words, and what a machine needs to run the GATE as opposed to merely
  orienting — each requirement cited to the file and line that imposes it.
- **what this entry corrects** Nothing landed before this is reverted. What it closes is a
  recorded collision rather than a new opinion: `evidence/verify/MATRIX.md:60` carries the
  campaign's own law P5 — `exchange/THE_HANDOFF.md:1558-1560`, *"Nothing in this campaign
  may depend on a path inside a harness's own configuration directory"* — as **FAIL**,
  against the two door files, on exactly the lines this landing removes. The law itself is
  not amended; it did not need to be. The two harness bullets are removed whole rather
  than to the line numbers the brief named, because in both files the bullet runs one line
  past that range and stopping there would strand a continuation line in the harness
  block. `.gitignore` is not touched and could not have been: it carries no gstack line,
  and it is a drift-guarded EXECUTABLE block of the constitution, compared byte-for-byte
  on every gate run. The record, the constitution and the hash-pinned campaign contract
  keep their gstack mentions untouched.
- **what is next** One mention outside the record is left standing and is his to rule, not
  the maker's: `CAMPAIGN_CONTRACT.md:164`, the parenthetical *"(gstack carries no /goal
  skill — this ledger discipline IS the goal machinery.)"*. It names a tool rather than
  depending on one, so it creates no preflight and breaks no law with gstack gone; and the
  file is hash-pinned by `CONTRACT_SHA256` in `evals/check_pins.py` and declares itself
  agent-unwritable for the campaign's duration, so editing it is a founder-written
  amendment and would redden the pin inside this very commit. It is raised here so the
  sentence is not lost, and changed nowhere. What this landing does not prove: it was
  driven in Claude Code only. Codex and Cursor read the same shared body and the same
  `START_HERE.md`, and the mirror instrument proves the two halves agree, but no run in
  either harness was made against this tree, and the pair's agreement is not a claim that
  either says anything true.

---

## 2026-09-12T16:03:04+0530 · claude-code · landing

- **commit** `6bcfb75` — `git rev-parse --short HEAD` at the moment this entry was
  written, on `main`.
- **tree** `clean at 6bcfb75 when this landing opened`
- **what was done** The freeze's own witness stopped assuming the real `crucible/boot.sh`
  is unstamped. `packages/spine/tests/test_crucible_boot.py` builds every throwaway
  repository it drives from a copy of the REAL boot, and one case —
  `test_an_unstamped_boot_refuses_NOT_STAMPED`, defined at line 454, asserting at line 458
  — reads that copy's `CRUCIBLE_TIP=` line as the placeholder a repository carries before
  its freeze. The founder's stamp writes a real sha into that line, so the copy then names
  a commit no throwaway has and the case reads `TIP UNKNOWN` where it asks for `NOT
  STAMPED`. That is what took the stamp landing's gate RED, recorded in
  `captures/land-capture-stamp.RED-attempt1.txt`: `FAILED (failures=1)` of `Ran 1174
  tests` in the `spine-statespec` shard, no other failure in that capture. The fixture now
  writes the real file's bytes with its one `CRUCIBLE_TIP=` line put back to the
  placeholder, so a fixture is a repository before its freeze whatever the real file
  carries, and the module refuses to import if that line is not found exactly once — a
  witness that cannot build its fixture fails rather than skips, which is the rule the
  three-tool check above it already states. The case now asserts the placeholder in its
  own copy before driving the refusal, so it is a live witness on a stamped tree and an
  unstamped one alike. One file, 29 lines added and 3 removed against `main` at this
  landing's base; the `def test_` census is unchanged, delta 0, `grep -c '    def test_'`
  reading 38 in the file before and 38 in the file after; no assertion weakened and no
  test skipped.
- **what this entry corrects** Where the RED was measured, stated so no later reader
  mis-attributes it. It was NOT produced on a clean `main`: a clone of clean `main` at
  `eb40ec9`, uncured, PASSES that test — driven. It needs the freeze's two files WRITTEN
  INTO THE WORKING TREE AND NOT COMMITTED, which is the state the stamp's gate ran in, and
  that capture's own header says so — `2 dirty path(s)` staged, `crucible/boot.sh` and
  `crucible/BOOK_0_MANIFEST.md`, `index tree 24a0c7cd3bed336cb3566aadf7fde6a4a9882a24`, a
  tree belonging to no commit. The witness reads `crucible/boot.sh` from disk, so the
  stamp line only has to be written, never committed. Separately, one test's MEANING
  changes, and the change is the point rather than a side effect: it read `the REAL
  crucible/boot.sh is unstamped`, which was true of every tree this repository has had and
  becomes false the moment the founder commits the stamp; it now reads `the FIXTURE's copy
  is unstamped`, which is what the module's own first paragraph has always said the
  fixtures are — never the real repo, whose stamp is the founder's act. Nothing else in
  the suite changes and nothing landed before this is reverted. `crucible/boot.sh` is not
  touched by this landing, `crucible/BOOK_0_MANIFEST.md` is not touched, and the stamp's
  design is not touched: the stamp commit may carry only those two files, which is why
  this cure lands before it rather than with it.
- **what is next** The stamp. This landing moves the tip, so the freeze re-runs at the new
  tip and the stamp commit is taken there — `bash crucible/boot.sh --freeze` at a clean
  HEAD, then a commit of exactly `crucible/boot.sh` and `crucible/BOOK_0_MANIFEST.md`. The
  cure was driven off the tree on three throwaway trees and on no other: the stamp gate's
  own state reproduced, a clone at `eb40ec9` with the freeze run and the two files left
  uncommitted, where it goes from `failures=1` uncured to 38 tests OK cured; a clone of
  `main` at `eb40ec9`, never frozen, 38 tests OK cured; and a clone of `eb40ec9` frozen at
  its OWN HEAD with the two stamp files committed there, so its tip is its own stamp
  commit and not `eb40ec9`, where it goes from the same one failure uncured to 38 tests OK
  cured. The real repository was never frozen to prove this and the founder's checkout was
  never written to.

---

## 2026-09-12T19:34:16+0530 · claude-code · landing

- **commit** `1990365` — `git rev-parse --short HEAD` at the moment this entry was
  written, on `main`.
- **tree** `clean at 1990365 when this landing opened`
- **what was done** P21's cure, under the founder's ruling 6 of 2026-09-12 and the
  option he selected of the three the continuity door put up: `pause` now screens the
  entry it just wrote with THE REPOSITORY'S OWN person-data guard
  (`packages/spine/pii.py`, loaded by path — the one definition the repo-wide source scan
  and the runtime prompt guard both read), and then commits the three checkpoint files —
  `fix_plan.md`, `session/HANDOFF_LOG.md`, `session/STATE.toml` — to
  `refs/heads/checkpoint/<harness>-<machine>` and pushes that ref. `status` and `resume`
  fetch those refs and warn, by name and whole up to the instrument's own 60-line cap,
  when one carries a handoff entry this
  tree has never seen, printing the exact `git checkout` that would apply it and never
  running it. The pause stays CHEAP and the working tree is untouched by the commit: it
  is built with plumbing against a temporary index, so HEAD does not move, nothing is
  staged, and the three files stay dirty for `scripts/land.sh` to fold into the next
  landing exactly as today. The push is forced because a checkpoint is parented on HEAD
  and a plain push is rejected non-fast-forward after any landing; both halves of the
  refspec are spelled in full under `refs/heads/checkpoint/`, so `main` is unreachable
  from it. A checkpoint ref is NOT canon and carries no verdict: nothing merges it, the
  gate never reads it, and the instrument says so in its own help, in the line `pause`
  prints when it pushes, and in the warning the other machine reads.
- **what this entry corrects** Nothing landed before this is reverted and no landed line
  is edited: every one of the 10 removed lines in `tools/session.py` is a line rewritten
  in place. The gap this closes is the one `evidence/verify/MATRIX.md` P21 measured and
  `evidence/verify/artifacts/continuity-pause-does-not-travel.txt` captured — after a
  faithful pause, `origin/main` carried 9 handoff entries and `[in_flight]
  status = "none"` while the working tree carried 11 and `status = "landing"`. Four defects
  are cured in it — THREE found by driving this landing's own witnesses and ONE by a code
  door reading the `--json` path — and these are the four, the same four the banner and the
  commit body enumerate: `pause` echoed a refused entry to stdout four lines above a
  sentence promising it would not; the first draft of `checkpoint_view` compared CLOCKS
  rather than asking whether a checkpoint carries an entry this tree has not got; and
  loading the guard wrote a `__pycache__` artefact into the repository being screened and
  refused the very next pause by name, which `.gitignore` hides here and would have hidden
  the defect with it. Those three are the witnesses' own. The fourth is the door's: it
  found that the `--json` path printed the entry above the refusal, so the screened value
  was withheld from a terminal and handed to every machine caller, and the witness for it
  was written after the finding rather than before it.
- **what is next** The instrument's behaviour on a real remote is unmeasured: every push
  and fetch proved here was proved against a local bare repository in a temp directory,
  and the first push to GitHub is the first measurement of how branch protection treats a
  `checkpoint/*` ref. `verify` is deliberately unchanged — a checkpoint newer than the
  tree is a healthy state and `verify` is invariants only — so nothing reddens because a
  checkpoint exists. `exchange/THE_HANDOFF.md` §10 is not rewritten by this landing: no
  sentence of §2, §4 or §10 becomes false. The one landed sentence this landing does
  falsify is the one opening *"Across machines a resume is exact only as of the last
  landing:"* under `fix_plan.md`'s banner of 2026-09-05, and it is corrected the way this
  campaign corrects an append-only document: that sentence stands untouched where it is,
  and the dated banner this landing inserts at the top of `## Now` quotes it whole and
  says what is true after 2026-09-12. No line number is cited anywhere here, deliberately
  — inserting that banner moves every line beneath it.

---

## 2026-09-12T22:31:12+0530 · claude-code · landing

- **commit** `5cfa88f` — `git rev-parse --short HEAD` at the moment this entry was
  written, on `main`.
- **tree** `clean at 5cfa88f when this landing opened`
- **what was done** The founder's eighteen rulings of 2026-09-12 enter the repository as
  `exchange/RULINGS_2026-09-12.md`, each with the question he was asked, the option text
  he selected, and his own words verbatim where he answered in them rather than by
  selection. Three forks that the verification campaign's readiness report named, and
  that no ledger carried against `START_HERE.md`'s own rule, become F-012 (which door a
  machine without the vault opens first), F-013 (whether the repository depends on
  gstack) and F-014 (whether report-only is a mechanism or a covenant), each with its
  ruling beneath it. `session/STATE.toml` marks docket item 0 done, removes the
  founder_open row that item answered, and annotates ambiguities A1 and A2 with his
  rulings 10 and 11.
- **what this entry corrects** Docket item 0 is done and the instrument said otherwise
  until this landing, because the stamp's own commit could carry no paperwork: act 1 of
  `--verify` refuses any path but the two stamp files moving after the tip. The stamp ran
  at `08dd625`, landed as pull request 163 and merged as `5cfa88f`, and `bash
  crucible/boot.sh --verify` at that merged main printed, whole:
  ```
  [1/5] THE TIP
  · 1101 tracked files at the tip are on disk, byte for byte (the two stamp files aside)
  · tip 08dd6252b91221e1bf3d869c32a9caad0a805a5d
  · HEAD 5cfa88f8b79460b1c842352a7872f02fb854bf58 — descends from the tip; nothing bound moved; clean
  [2/5] WHOLENESS
  · skipped — §2 marks it not yet written / regenerating, and it is absent: crucible/BOOK_I_NORTH_STAR.md
  · skipped — §2 marks it not yet written / regenerating, and it is absent: crucible/BOOK_III_WHAT_WAS_BUILT.md
  · 52/52 bound files verified — hash and size, both directions
  VERIFIED — the tree is the frozen record at 08dd6252b91221e1bf3d869c32a9caad0a805a5d
  ```
  Its earlier attempt at `eb40ec9` went red on a fixture that assumed the real boot
  script unstamped; nothing of that attempt was committed, its freeze output was
  discarded, and the cure landed as pull request 159. Two faults in the stamp's own land
  message were caught by its door and are recorded here because they were the
  accountable hand's: the message carried the wrong co-author, and the hand's own
  templating had substituted the new tip into a verbatim quotation of the question the
  founder answered, which would have quoted him approving a tree that did not exist when
  he spoke. Both were cured in the template rather than the rendering.
- **what is next** This landing moves a bound path, so from its merge `--verify` refuses
  with BOUND PATHS MOVED until the re-freeze the docket names before the crucible pass
  opens. That is what ruling 1 of 2026-09-03 calls a rehearsal. Then, in the order he
  ruled on 2026-09-12: one restraint landing carrying ruling 13's declared basis and
  ruling 16's deterministic checker, since both touch the same files; then docket item 1,
  F-010 (A), the first product arc, with the heartbeat instrument riding along. The
  consolidation of ruling 8 becomes a read-only inventory he rules on, executed as arcs
  when it blocks something rather than as a sweep before the work. Every judgment
  behind this landing
  and the four before it is in the campaign directory: `build/loaders/doors/` for
  pull request 156, `build/freeze-test-cure/doors/` for 159,
  `build/pause-travels/doors/` for 162, `build/stamp/doors/` for 163, and
  `build/rulings/doors/` for this one.

## 2026-09-16T01:05:48+0530 · claude-code · landing

- **commit** `eb18e29` — `git rev-parse --short=7 HEAD` at the moment this entry was
  written, on `main`.
- **tree** `clean at eb18e29 when this landing opened`
- **what was done** His rulings of 2026-09-15 and the presumed-rulings ledger enter the
  repository by the hand's ceremony. `exchange/RULINGS_2026-09-15.md` is added — the
  record of his rulings 40 through 52, thirteen by
  `grep -cE '^## [0-9]+ · .* — RULED 2026-09-15$'`, each with the question put to him, the
  option he selected and the options he did not (`grep -c '^\*\*Not selected:'` prints
  `13`). `exchange/PRESUMED_RULINGS.md` is added — the ledger ruling 33
  names, with eight entries by `grep -c '^## PR-'`: PR-1, the records door's mandate and the
  stamp clause, closed by a status paragraph dated before the ledger first landed — in its
  words, *"Neither half was carried as assumed"* and *"Nothing of this entry remains to undo;
  it stays because no entry is ever deleted"*; PR-2, that the rulings record lands by the
  hand's ceremony and not by his commit; PR-3, that a door's signature closes the refusal
  count; PR-4, that ruling 41's three trailers reach his canon commits; PR-5, that ruling
  50's park does not apply where it would seal the landing it is applied to, the method
  change repeating instead; PR-6, that a report judging a freeze lands in the landing that
  follows the freeze it judged; PR-7, that the two extra exemption classes in the
  numeral rule's checker are the hand's design and not ruling 52's words; and PR-8, that a
  banner's provenance paragraph is part of what changed under ruling 14 of 2026-09-12. Its
  header names this landing as the first carrier,
  and the ledger is append-only from it on. Neither file exists at `eb18e29`:
  `git cat-file -e eb18e29:<path>` fails for both. Both are the bytes of this freeze — the bytes
  the doors of this freeze judge — pinned at
  full sha256 by the window, which refuses on any other digest; they were frozen from
  `build/authority/RULINGS_2026-09-15.md` and `build/authority/PRESUMED_RULINGS.md` in the
  campaign directory, `cmp` silent at the freeze, and a later edit to those copies does not
  move this package. `shasum -a 256` prints:
  ```
  b428a90075c3e137bbd26f067a2db77c79c9d50e45710e244942f576d3ec00b2  exchange/RULINGS_2026-09-15.md
  eacc53708f052a45659af1a357530219ecda9da57394dc89eed7c5ea5649057b  exchange/PRESUMED_RULINGS.md
  ```
  This landing carries no report of its own reads. No file is added under
  `evidence/doors/` and `evidence/doors/README.md` is not edited, so every count that file
  carries reads after this merge exactly as it read before it. Ruling 18 of 2026-09-12 says
  where a report goes: *"A report lands when it refuses, discloses a defect, or settles a
  question a later hand must retrieve. Routine clean reports stay in the campaign
  directory."* Under presumed ruling PR-6 of the ledger this landing carries, a report that
  judges a freeze lands in the landing that follows the freeze it judged — carrying a
  freeze's own reports inside that freeze changes the bytes those reports judged. So a read
  of these texts that refused or disclosed a defect lands under `evidence/doors/` in the
  evidence landing that follows, and a routine clean read stays in the campaign directory.
  The reads of this package are in the campaign directory, outside this repository, under
  `build/rulings/`. This landing is built and gated from the Claude Code session
  `https://claude.ai/code/session_01RBrvKWgA736kcFfRnNATCt`, the session the
  `Claude-Session` trailer names; its maker and its doors are subagents of that session,
  each at the model and the effort its brief requested — requested, not measured, because a
  run cannot observe from inside what the harness served it, and neither is read back from
  the harness's own answer.
- **what this entry corrects** The same thirteen rulings were put up as pull request 168 in
  an earlier revision of this file, in the shape of a commit authored under his git
  identity, and the records door refused it at
  each of its five reads: `gh api repos/librationhq/platform/pulls/168/reviews --jq
  'map(.state) | join(" ")'` prints `CHANGES_REQUESTED` five times. The landed file is not
  that file: at the landed commit, `git diff -U1 74f42b4 HEAD --
  exchange/RULINGS_2026-09-15.md` shows 12 hunks, `+70 −37` by `--stat` — two in the
  header and provenance paragraphs,
  nine under the headings of rulings 40, 42, 43, 49, 50, 51 and 52, one in VERIFICATION;
  no `## <n> ·` heading moves, one `**Not selected:**` line is added (ruling 42), and one
  `**Selected:**` line is reworded after its option text (ruling 49: *"Yes, disjoint + local
  checker."* stands; "Ruling 23's stated reason" becomes "The order's purpose as the hand
  read it"). The fifth review,
  retrieved with `--jq '.[-1].body'`, in its own words — its check 1c: *"§4.7 shape unmet:
  `## Now` occurs 0 times, blockquote lines 0, `fix_plan.md` lines added 0."*; its check 5d:
  *"A maker's attestation of its own hand is the one thing this door exists to refuse to
  take on faith. NOT ESTABLISHED, and BLOCKING — the whole authority for landing a rulings
  file rests on an authorship fact the evidence does not show and the nominated command
  cannot establish."*; and its close: *"Four blocking grounds stand. This is not a landing
  with a defect."*, *"RECORDS REFUSED"*. Pull request 168 is closed and not merged —
  `gh api repos/librationhq/platform/pulls/168 --jq '[.state, .merged]'` prints
  `["closed",false]` — with its branch kept on origin; nothing of it is reverted because
  nothing of it merged. PR-2 records the presumed ruling drawn from that refusal, and this
  landing is the shape it names: the one `exchange/RULINGS_2026-09-12.md` took in pull
  request 164 (`git log --oneline main -- exchange/RULINGS_2026-09-12.md`) — banner, doors,
  window, gate, records door. It amends nothing in `exchange/STANDING_AUTHORITY.md`, which
  is in no row of `git diff --name-only eb18e29 HEAD` at the landed commit — where a ruling
  it records narrows or extends one recorded there, the file says so in its own header and
  leaves whether that is an amendment to him; it adds and
  changes no checker; it touches no sealed path — check 1 of restraint's
  `evals/check_landing.py`, run against a throwaway commit of this package, printed
  `• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched`.
  So the merge is the hand's under
  ruling 27. Four paths — `git status --porcelain | wc -l` in the opened window prints
  `4`: the two added files under `exchange/`, and `fix_plan.md`
  and `session/HANDOFF_LOG.md`, the landing's
  own paperwork, both append-only. With this package applied at `eb18e29`, the tree-wide
  person-data guard `packages/spine/tests/test_fictional_register.py` printed
  `Ran 12 tests … OK` under `python3.14` and under `python3.12`, each under
  `SPINE_TEST_WORKER=3025` — it walks every top-level directory the repository has,
  derived rather than named, so it reads both added files. On the same tree
  `packages/spine/tests/test_door_verdict.py` printed `Ran 58 tests … OK` under both
  interpreters; it exercises `tools/door.py` against repositories it builds in a temporary
  directory and reads nothing this landing adds. Both runs were serial, under `unittest`.
  The other module that reads both added files is `packages/spine/tests/test_corpus.py`,
  which walks the repository root with `rglob` and needs a Postgres container; this maker
  starts no container and did not run it.
  LANDING BASIS: rulings 19, 27 and 33 of `exchange/STANDING_AUTHORITY.md`
  at base `eb18e29`, each RULED 2026-09-13 — the standing authority to land without asking,
  the merge, and the presumed ruling — and presumed rulings PR-2, PR-5 and PR-6 in the
  ledger this landing carries, written under ruling 33 — a landing that carries the ledger
  for the first time can cite only its own entries, because no ledger predates the landing
  that creates it. Under rule 36 a landing that records a ruling cites
  only prior rulings: this landing's declared basis rests on rulings 19, 27 and 33 and on
  those three ledger entries, and on none of rulings 40 through 52, which it only records.
  The ledger reasons about them, and says so: five of its eight entries — PR-1, PR-3,
  PR-4, PR-5 and PR-7 — argue from rulings 41, 45, 49, 50, 51 and 52, recorded in the file
  landing beside them, and stand or fall with them. Under §4.8b of `exchange/THE_HANDOFF.md`, a
  lesser finding of the reads of these texts is not applied:
  `exchange/RULINGS_2026-09-15.md` cites two files outside this repository by line number,
  `build/audit/self-sealing-rules.md` and `build/audit/overnight-forks.md`,
  and a line number into a file outside this repository goes stale by construction.
  Amending the record of a ruling is a heavier act than amending a landing's paperwork, so
  the line numbers were dropped only where a quotation hung on them.
- **what is next** Once this merges, `exchange/RULINGS_2026-09-15.md` is present at the
  base of every later landing and citable under rule 36. The three packages whose declared
  basis names a ruling of 2026-09-15 — by
  `grep -lE '^Landing-Basis:.*2026-09-15' build/*/land-msg-*.txt | grep -v as-doored |
  xargs -n1 dirname | sort -u`:
  `build/amendment/`, `build/doctrine-min/` and `build/stamp/` — gate on exactly that:
  each window refuses unless `git cat-file -e` finds `exchange/RULINGS_2026-09-15.md` in
  the tree at its base — `$SHA:exchange/RULINGS_2026-09-15.md` in doctrine-min's,
  `HEAD:$BASIS` under `BASIS="exchange/RULINGS_2026-09-15.md"` in the stamp's and the
  amendment's, cited by what they do because those three windows are outside this repository
  and a line number into them goes stale by construction — and that check is met by this
  merge, whichever hand's commit carries the bytes. The amendment's window additionally
  pins that file's digest and refuses until the digest in the tree matches the one it pins;
  keeping that pin on the bytes this landing lands is the amendment package's to do, not
  this landing's. The ledger is append-only from
  here under ruling 33: later entries are appended, none deleted. Under ruling 18 of
  2026-09-12 and
  presumed ruling PR-6, a read of these texts that refused or disclosed a defect lands
  under `evidence/doors/` in the evidence landing that follows, and a routine clean read
  stays in the campaign directory under `build/rulings/`.

---

## 2026-09-23T23:27:07+0530 · claude-code · landing

- **commit** `92c1933` on `main`, tree clean when this landing opened.

- **what changed**
  - Every commit declares whose word it acts under, as a git trailer in its own final
    paragraph — `Landing-Basis: founder <YYYY-MM-DD> · …` for his live word with its
    date, `Landing-Basis: unattended · …` for the hand alone under ruling 19 of
    2026-09-13. `scripts/land.sh` reads it before it stages a path.
  - `evals/check_landing.py` is added, with no model and no credential: no sealed path
    touched, the declared append-only files really append-only, the required trailers
    present as `git interpret-trailers --parse` sees them, every `<sha256>  <path>` a
    landed text claims matching the file it names, and the repository's own person-data
    guard clean over the added lines. A `checker` job in `.github/workflows/door.yml`
    runs it on every pull request that is not a draft, naming no secret of its own.
  - A LANDING DECLARES ONE BASIS, AND THERE IS ONE READER OF IT. Two `Landing-Basis`
    trailers are refused by name, as is `founder` with a date that does not exist.
    `scripts/land.sh` does not match that field itself: it calls `evals/check_landing.py
    --message`, which is the same function checks 1 and 3 read. A witness feeds
    seventeen hostile shapes, among them both orders of two declarations, three
    declarations, a folded continuation, upper, mixed and lower case keys, impossible
    dates, trailing whitespace and a blank line inside the block — each fed twice, once
    with LF and once with CRLF — to the reader and to the control, and asserts their
    verdicts are identical. It fails if a caller is given a pattern of its own.
  - A sealed path (§2.1) moves only under his dated word, never under `unattended`. The
    exemption for history is ancestry from a pinned sha and never a date, because an
    author date is written by whoever makes the commit.
  - `tools/door.py`'s judge is told what it now is — a reader whose findings are
    evidence, not a gate. `.github/workflows/door.yml` verifies the harness installer
    against a pinned sha256 instead of piping it to `bash`. A fresh clone could not gate
    at all until `scripts/land.sh` installed the locked web dependencies; it does now.
    §4.7 of `exchange/THE_HANDOFF.md` gains an eighth fact, and §4.9 is rewritten to say
    what git actually parses. `tools/session.py`'s pause warns, above the handoff paste,
    when the working tree carries changes the checkpoint on origin does not carry, or a
    local branch carries commits no remote has, that that work does not travel; the
    resume paste it prints now opens with `git clone <origin's URL> platform && cd
    platform` and `git checkout <the tip>` instead of `cd` into this machine's path.
    `packages/spine/tests/test_session_tool.py` gains six witnesses of that warning. In
    the first, a second pause in a row and a change to `fix_plan.md` alone say nothing,
    an untracked file is counted, a branch never pushed is named without the tree called
    dirty, and when origin refuses the push, or no checkpoint is built, a changed path
    is counted unless it is byte for byte what origin's checkpoint held when this clone
    last pushed or fetched it. In the second, a `fix_plan.md` that origin's checkpoint
    never held is counted, although it is untracked, when origin refuses the push. In
    the third, a `fix_plan.md` the index hides with `--skip-worktree` is counted when
    origin refuses the push. In the fourth, a first pause over a clean tree that origin
    refuses counts the files it wrote. In the fifth, a clean sparse checkout, whose
    left-out paths the index marks `--skip-worktree`, says nothing. In the sixth, a file
    outside the record that the index hides with `--skip-worktree` is counted, changed
    and then deleted, when origin refuses the push. No witness checks the paste's `git
    clone` line. `START_HERE.md` says that the gate installs the locked web dependencies
    itself, that a landing must declare its basis or the gate refuses, and that the
    door's approving review is retired as what lets an unattended session land; such a
    session declares `Landing-Basis: unattended · …` and names the checker that signed.
    `packages/spine/tests/test_check_landing.py` is the witness of
    `evals/check_landing.py`: its bench does not pass the runner's `GITHUB_ACTIONS` into
    the checker it drives, and each in-process load restores `GIT_LITERAL_PATHSPECS`.
    `packages/spine/tests/test_landing_control.py` is the witness of `scripts/land.sh`.
    `evidence/doors/README.md`, the index of that directory, is re-derived to count and
    name `records-door-165`.

- **why** Ruling 13 of 2026-09-12, RULED: *“A landing merges when the suite is green, a
  checker that did not build it has signed, and the landing declares its basis in its
  own commit.”* Ruling 16 of the same day, RULED: *“A script in CI enforces the
  mechanical invariants the door was actually reliable at … Free, instant,
  deterministic, and it works when your subscription does not.”* Ruling 12 of the same
  day, RULED, is what they replace: *“Set required approving reviews to zero. The door
  still runs on every PR and posts its verdict publicly.”* What a refusal is instead is
  ruling 28 of 2026-09-13, recorded at `exchange/STANDING_AUTHORITY.md`: a checker that
  judges and refuses *“always blocks, with no override below him”*. That binds the hands
  that merge; it says nothing about what GitHub enforces at the merge.

- **what it cites** Cited from `exchange/RULINGS_2026-09-12.md`, and rulings 22, 23, 24
  and 26 from `exchange/STANDING_AUTHORITY.md` where the hand recorded them, both at
  base `92c1933`. `exchange/RULINGS_2026-09-13.md` is ADDED here and is therefore
  recorded, not cited. Ruling 27 of 2026-09-13, RULED, reserves this merge to him: *“any
  landing that adds or changes a checker is merged by him.”* This adds one.

- **the checker's report** `evidence/doors/records-door-165.md`, the CI door's own
  review of pull request 165, carried under rule 38 because this landing rests on it —
  it is where the date bypass was found. It is the review body verbatim, re-fetchable
  with `gh api repos/librationhq/platform/pulls/165/reviews`. The reads that refused
  nothing stay in the campaign directory, where ruling 18 of 2026-09-12 puts them. The
  `checker` job ran once on GitHub's own runner, on pull request 165, in an earlier
  version of the checker, and passed; the version this landing carries has not run
  there. The pinned installer digest was compared on the runner in that same run, in the
  step `Install the harness, verified by hash`, and matched; an honest change upstream
  reds the job by design. The first is readable with `gh api
  repos/librationhq/platform/commits/d66bc3cc1c6157b40a18b14f291290f4e255f237/check-runs`;
  the second in the steps of that run's `door` job, and the digest it compared in
  `.github/workflows/door.yml` at that head.

- **not established** the served-model family guard has never fired anywhere, and is
  silent on a mixed serve that includes the requested family.

- **recorded, not applied** Recorded and not applied, per §4.8b: `BASIS_EPOCH_COMMIT` is
  not re-pinned forward. Re-pinning widens an exemption, and that is his act.

---

## 2026-09-24T03:19:43+0530 · claude-code · landing

- **commit** `187deac` on `main`, tree clean when this landing opened.

- **what changed** `exchange/RULINGS_2026-09-23.md` is added: his rulings 53 to 62, each
  with the question put to him, the option he selected and the options he did not.
  Presumed ruling PR-9, dated 2026-09-19, is appended to `exchange/PRESUMED_RULINGS.md`,
  which loses no line. Nothing else moves but this landing's banner in `fix_plan.md` and
  its entry in `session/HANDOFF_LOG.md`.

- **basis** The basis is rulings 19, 27 and 33 of 2026-09-13 in
  `exchange/STANDING_AUTHORITY.md`: the authority to land, the merge, and the ledger PR-9
  is appended to under ruling 33. Beside them is presumed ruling PR-2 of
  `exchange/PRESUMED_RULINGS.md`, that a rulings record lands by the hand's ceremony. Both
  files are at base `187deac`. Under rule 36 it rests on none of rulings 53 to 62, which
  it only records. PR-9 declined a page that ruling 50 of 2026-09-15 owes when a refusal
  collides with a ruling, so it is his to confirm or overturn.

- **not established** NOT ESTABLISHED from this repository: that he gave these rulings, or
  the one-time permission the file records with them, which nothing at the base records
  and whose session transcript is outside it; PR-9's account of doctrine-min's refusals,
  whose door reports this repository does not carry; and the model and effort that served
  this landing's maker — Claude Opus 5.5 at maximum effort was requested, and neither was
  measured.

- **not applied** Under §4.8b of `exchange/THE_HANDOFF.md`, lesser findings of its banner
  door are not applied, as wording points that change no ruling's text: that pull request
  172's review, the third refusal PR-9 names, is retrievable with `gh api`; that the
  evidence-landing ruling this landing records displaces PR-6 only for reports whose
  judged bytes never landed; that the 2026-09-15 record's closing section files checker
  merges under ruling 20; that VERIFICATION's trailer reading holds on `main` only after a
  `--rebase` merge; and that PR-9's question field states no question.

- **reports** Those of its door reports that ruling 18 of 2026-09-12 lands go to the
  evidence landing that follows, under PR-6 of `exchange/PRESUMED_RULINGS.md`.

## 2026-09-24T03:48:45+0530 · claude-code · landing

- **commit** `a7faaee` — `git rev-parse --short=7 HEAD` at the moment this entry was
  written, on `main`. The width is pinned because `--short` is auto.
- **tree** `clean at a7faaee when this landing opened`
- **what was done** `AGENTS.md` and `CLAUDE.md` each carried one stanza saying a
  delegated, scheduled or unattended session is the accountable hand only when its landing
  carries an approving review posted by the door identity `libration-door`. Rulings 12 and
  13 of `exchange/RULINGS_2026-09-12.md` retired that mechanism and put a declared basis
  plus a checker in its place; the stanza taught it anyway. One stanza in each file is
  replaced and the replacement is byte-identical in both. The diff of this commit is the
  whole of what changed, and is the evidence for it. BASIS. Ruling 43 of
  `exchange/RULINGS_2026-09-15.md`, his word of 2026-09-15 for this sealed edit: "Sealed
  pair only, under ruling 21." and "This narrows ruling 21's grant of fourteen to two; it
  does not widen it." Ruling 21, which it narrows, is recorded in
  `exchange/STANDING_AUTHORITY.md`. Both files are in the tree at `a7faaee`, this commit's
  base.
- **what this entry corrects** NOT ESTABLISHED HERE. That the replacement is the best
  available wording. What the other files ruling 21's grant names now say — this landing
  reads none of them. What model or effort served any hand that touched this: no harness
  answer was read back.
- **what is next** The files ruling 21's grant names beyond this pair are untouched here
  and are not docketed by this landing.

## 2026-09-24T04:14:08+0530 · claude-code · landing

- **commit** `50e5fd6`
- **what was done** WHY. `spine.ai_runs` is immutable at rest — migration `0007` R4
  makes UPDATE and DELETE both RAISE — so a model's retelling of a member's words had no
  erasable home, and `packages/spine/understand/runs.py::record_step` withheld the prose
  rather than write bytes she could never erase. The shape is the founder's, ruled as
  ruling 48 of `exchange/RULINGS_2026-09-15.md`: "Slice-scoped as built; narrower erase
  when a real need appears." WHAT CHANGED.
  `db/migrations/0124_a_shreddable_home_for_ai_prose.sql` adds `spine.ai_prose`: one row
  per run, carrying the ANCESTOR report's `card_id` and `person_ref` and the model's
  prose as `jsonb`. It is RLS-enabled, RLS-forced and tenant-isolated, and deliberately
  OUTSIDE migration `0007` R4's immutable class, because prose in a row that forbids
  UPDATE is prose a member can never erase. It carries three foreign keys: `tenant_id`
  into the tenant registry `spine.tenants`, and two COMPOSITE edges —
  `(tenant_id, card_id)` into `spine.cards` and `(tenant_id, run_id)` into
  `spine.ai_runs`. Those two are composite because RI checks bypass RLS by design, so a
  single-column edge into a tenant-scoped table admits a row in one campus pointing at
  another campus's row; `ai_runs_tenant_run_key UNIQUE (tenant_id, run_id)` is added for
  the second to resolve against, and `run_id` stays the primary key. Its lines, counted:
  ```
  $ git grep -c -e '' -- db/migrations/0124_a_shreddable_home_for_ai_prose.sql
  db/migrations/0124_a_shreddable_home_for_ai_prose.sql:233
  ```
  `packages/spine/store/envelope.py` registers `ai_prose` in `_CONTENT_OF_CLASS` with
  the same scrub rule as `report_content`, sentinel branch and all, because the store's
  `person_ref` is `spine.reports.reporter_ref` verbatim and nullable like its source.
  `shred_envelope` now erases the whole (tenant × person × card) SLICE — every
  registered class in it, each through its own scrub — instead of the single envelope it
  was handed, so the one act that erases a report erases the paraphrase of it with no
  second call for a caller to remember. `packages/spine/understand/runs.py::record_step`
  writes the withheld prose into that store under a salted commitment computed by
  `envelope.content_commitment` and sealed into the unerasable run row.
  `_withhold_prose` keeps its two-value contract and delegates to
  `_withhold_and_keep_prose`, so the sealed renderer and the seal still strip prose
  through one implementation. `_prose_slice` resolves the ancestor's (card × reporter);
  `_slice_already_shredded` withholds where that slice's `ai_prose` envelope is already
  shredded. Both new set-computing readers call `packages/spine/tenancy.py`'s COMPARING
  half first, because each seam is handed its tenant by its caller.
  `console.card_evidence` folds the prose back under `_prose`, so an operator in
  `triage_review` is shown a step's rationale again; migration `0030`'s four withholding
  arms are byte for byte unchanged. `db/apply_harness.py` gains the grant probes for the
  new table beside migration `0028`'s. `packages/spine/understand/pipeline.py` changes
  docstring prose only: two docstrings strike the clause that the module has nowhere
  shreddable to keep model-authored bytes. Assertions move with the schema, each in the
  file that carries it and each visible in the diff: `ENABLE ROW LEVEL SECURITY` over
  the comment-stripped corpus, in `packages/spine/tests/test_migrations.py`; the
  access-matrix surface count, in `packages/spine/tests/test_access_matrix.py`; and in
  `packages/spine/tests/test_tenant_coherence.py` the governed foreign-key floor and the
  internal RI trigger count. Each pin, at the base (`HEAD~1`) and at this landing
  (`HEAD`), stands on the line above its assertion's own message:
  ```
  $ git grep -n -B1 -e 'the ENABLE ROW LEVEL SECURITY anchor moved' -e 'the surface count moved to ' -e 'the governed foreign-key count moved to ' -e 'the internal RI trigger count moved to ' HEAD~1 HEAD -- packages/spine/tests/test_migrations.py packages/spine/tests/test_access_matrix.py packages/spine/tests/test_tenant_coherence.py
  HEAD~1:packages/spine/tests/test_access_matrix.py-254-            len(self.surfaces), 75,
  HEAD~1:packages/spine/tests/test_access_matrix.py:255:            f"the surface count moved to {len(self.surfaces)}. A table or "
  --
  HEAD~1:packages/spine/tests/test_migrations.py-1615-                               re.IGNORECASE)) for s in stripped), 55,
  HEAD~1:packages/spine/tests/test_migrations.py:1616:            "the ENABLE ROW LEVEL SECURITY anchor moved — same rule, same "
  --
  HEAD~1:packages/spine/tests/test_tenant_coherence.py-285-            governed, 33,
  HEAD~1:packages/spine/tests/test_tenant_coherence.py:286:            f"the governed foreign-key count moved to {governed} (32 → 33 "
  --
  HEAD~1:packages/spine/tests/test_tenant_coherence.py-353-            len(triggers), 336,
  HEAD~1:packages/spine/tests/test_tenant_coherence.py:354:            f"the internal RI trigger count moved to {len(triggers)} "
  --
  HEAD:packages/spine/tests/test_access_matrix.py-254-            len(self.surfaces), 76,
  HEAD:packages/spine/tests/test_access_matrix.py:255:            f"the surface count moved to {len(self.surfaces)}. A table or "
  --
  HEAD:packages/spine/tests/test_migrations.py-1664-                               re.IGNORECASE)) for s in stripped), 56,
  HEAD:packages/spine/tests/test_migrations.py:1665:            "the ENABLE ROW LEVEL SECURITY anchor moved — same rule, same "
  --
  HEAD:packages/spine/tests/test_tenant_coherence.py-285-            governed, 35,
  HEAD:packages/spine/tests/test_tenant_coherence.py:286:            f"the governed foreign-key count moved to {governed} (33 → 35 "
  --
  HEAD:packages/spine/tests/test_tenant_coherence.py-365-            len(triggers), 348,
  HEAD:packages/spine/tests/test_tenant_coherence.py:366:            f"the internal RI trigger count moved to {len(triggers)} "
  ```
  `packages/spine/tests/test_console.py`'s catalogue gains `spine.ai_prose` as
  `{run_id, tenant_id, prose}`, with `person_ref` and `card_id` withheld from the
  definer itself. `packages/spine/tests/test_understand.py` gains the witness block for
  the new behaviour. THE BASIS. The basis is declared in the trailer: `unattended`, the
  hand landing under ruling 19 of `exchange/STANDING_AUTHORITY.md` without the founder's
  dated live word. The signatures are the three door reports carried under
  `evidence/doors/` — `evidence/doors/code-door-p0-0124.md`,
  `evidence/doors/banner-door-p0-0124.md` and `evidence/doors/records-door-p0-0124.md`,
  from a code door, a banner door and a records door that built none of this — and
  `evidence/doors/README.md` is re-derived to list them. Each states a MANIFEST whose
  rows are a full sha256, TWO SPACES and a repository-relative path, covering every
  package path outside that directory, so a reader with the commit alone can recompute
  every signature the basis rests on. Migration `0124` is this landing's number by
  ruling 44 of `exchange/RULINGS_2026-09-15.md`; the tree this was prepared against is
  `50e5fd6`. This banner is added under `## Now` in `fix_plan.md`, and this entry is
  appended to `session/HANDOFF_LOG.md`. DISCLOSED RESIDUALS. A shred of one class's
  envelope now destroys every registered class in that person's slice on that card, and
  a slice that cannot be erased whole reports no shred and raises. The slice query
  matches the card with `IS NOT DISTINCT FROM` while both scrubs match it with `=`, so a
  card-less slice resolves and then raises at the rowcount, erasing nothing. An erasure
  that lands before the first U-step marks no `ai_prose` envelope shredded, so a later
  step mints one and stores prose that remains erasable by a re-shred. When a run's
  `output` is a non-object `jsonb` and a prose row exists, `console.card_evidence`
  returns `claim` as an array; `record_step` writes an object `output` and no production
  path pairs the two. `packages/spine/worker.py::_pending_cards` carries no
  shredded-card exclusion. Migration `0124` is forward-only; the undo is a later forward
  migration that drops the table and removes the class entry in the same change. NOT
  ESTABLISHED. The oracle on these bytes is the gate's; no run is claimed here. The
  model and effort that built and judged this are not read back from the harness and are
  not asserted. `python3.12` is not run locally for the modules that import `psycopg`.
- **what is next** Item 1 lands after this landing, as ruling 25 of
  `exchange/STANDING_AUTHORITY.md` records.
- **what is unfinished** Each residual disclosed above stays open until a later landing
  cures it.

## 2026-09-24 18:41 IST — landing T-1 (re-cut of #209): the session-tool test template stops git's maintenance daemon before its first commit (door 4500 SAFE), cut from main cc207fd5; ruling 89's one line; moved ahead of L3 because the race it cures went red on shard 6 in #203 (runs 35977812352 and 35986119552) and in #208 (run 35999977415, attempts 1 and 2)

## 2026-09-24 18:58 IST — landing L2 (third cut): U11h + U11e + U11e-b + U11e-c (doors 4482, 4470, 4481, 4493, all SAFE), cut from main d54b97b9 after T-1 landed (the shard-6 race that failed #208 three times is cured on this base); ruling 89's one line

## 2026-09-24 19:24 IST — landing L4: U2i (358e1f26), U11f-b (974c7f9e, 5159d6f7), U11j (85c43276); doors 4489, 4490, 4495, all SAFE; cut from main bd48f85c after L2 (U11f-b was built on U11h, U2i on U2h); ruling 89's one line

## 2026-09-24 19:37 IST — landing L3 (re-cut of #212): the proof chain — P-1 (f0f6d09a + the cure e9a6f1b2), P-2 (b4b853c6), P-2b (a20742df), P-1b (096edf1d), P-2c (17b4a13e, f143af81); doors 4483 (REFUSED → re-check SAFE), 4494, 4501, 4504, 4506; cut from main 6a4ff229 after L4 (#212 conflicted on this log after L4 landed beside it); ruling 89's one line

## 2026-09-24 19:51 IST — landing L3b: P-2d (435a85d9) — the chartered act resolves its anchor before any egress; the stranger's CLI gates on OpenSSL 3.x and says why; the path-one refusal witnessed (door 4510 SAFE); cut from main b20f6ade after L3; ruling 89's one line
## 2026-09-24 10:15 IST — landing #184 merged (main 95a4e2b8): instrument: the person-data register's subject is the tracked tree (SR-2(ii)); the checker-change register opens with it — logged late (records door 4515, A8); ruling 89's one line

## 2026-09-24 10:46 IST — landing #185 merged (main 5ff4d941): worker: both wires through the fake seams — email_adapter beside the SMS seam (N2, ruling 71) — logged late (records door 4515, A8); ruling 89's one line

## 2026-09-24 11:02 IST — landing #186 merged (main 3beaedce): infra+api: the landing floor — the migration release runner (U2), the report text boundary (U2b), OIDC finite expiry (U2c) — logged late (records door 4515, A8); ruling 89's one line

## 2026-09-24 11:29 IST — landing #187 merged (main 016bff84): workorder, console: F-008 (A) — our own close takes a typed cause; the console close seals the session's human — logged late (records door 4515, A8); ruling 89's one line

## 2026-09-24 11:41 IST — landing #188 merged (main 73e6c527): notify: the protect track moves, and protect_complete is the law over real rows (D-6, U11d) — logged late (records door 4515, A8); ruling 89's one line

## 2026-09-24 11:55 IST — landing #189 merged (main f808769c): worker: the local test-TSA signer in the process entry (N1; D-8) — anchoring on when SPINE_LOCAL_TSA_DIR is set, honest when not — logged late (records door 4515, A8); ruling 89's one line

## 2026-09-24 12:06 IST — landing #190 merged (main 98c1fdd5): api: the SMS inbound webhook's text boundary — a NUL or lone surrogate is refused with a fixed 400, nothing echoed, nothing written (U2e;… — logged late (records door 4515, A8); ruling 89's one line

## 2026-09-24 12:19 IST — landing #191 merged (main 2ef3f6eb): notify: the export discloses the wire — wire and channel sealed on every move out of sending (N2b; ruling 71; door 4448 A1) — logged late (records door 4515, A8); ruling 89's one line

## 2026-09-24 12:42 IST — landing #192 merged (main 50e01221): worker, anchor: the local TSA seam refuses a broken authority at boot, before any connection; the relative-path cure moves to the root… — logged late (records door 4515, A8); ruling 89's one line

## 2026-09-24 12:55 IST — landing #193 merged (main 01c3f568): notify: the wire is sealed on the move into sending too; a seam without a visible wire is refused before the fence, nothing moved or sealed… — logged late (records door 4515, A8); ruling 89's one line

## 2026-09-24 13:11 IST — landing #194 merged (main dbfe2e90): protect: the track's remaining laws — discharge and every act evaluate, a completed track refuses a draft, a confession reopens it, the ack… — logged late (records door 4515, A8); ruling 89's one line

## 2026-09-24 13:23 IST — landing #195 merged (main 3cf43416): worker: every token the beat stores is verified against the authority first — a refused token is an error, not an anchor (N1c; door 4460… — logged late (records door 4515, A8); ruling 89's one line

## 2026-09-24 13:37 IST — landing #196 merged (main 3f0d8c1c): api: the validation handler cured at the root — no route echoes a refused value, the email events route refuses instead of 500, routes… — logged late (records door 4515, A8); ruling 89's one line

## 2026-09-24 14:09 IST — landing #197 merged (main d4f8ecca): record: the third records landing of 2026-09-24 — rulings' door notes, the docket through 13:4x IST, NEXT_FREE through 4472, the enacting… — logged late (records door 4515, A8); ruling 89's one line

## 2026-09-24 14:22 IST — landing #198 merged (main 8a6815b9): protect, console: a confession off the live span is refused and routed to reopen; the reopen performer and its console act; reassess… — logged late (records door 4515, A8); ruling 89's one line

## 2026-09-24 14:51 IST — landing #199 merged (main 1dbe9ab8): api, console: the text boundary everywhere — the login route and every console text field refuse a NUL or a surrogate value-free,… — logged late (records door 4515, A8); ruling 89's one line

## 2026-09-24 15:09 IST — landing #200 merged (main 99d5b0ad): record: the fourth records landing of 2026-09-24 — PR-10's dated correction (the basis is ruling 33, not SR-7; the reversal keeps the edge… — logged late (records door 4515, A8); ruling 89's one line

## 2026-09-24 15:24 IST — landing #201 merged (main 829dc8de): console: every refusal reader treats a list-shaped detail as no sentence — the existing fallback, never "[object Object]" (W-1; doors 4466… — logged late (records door 4515, A8); ruling 89's one line

## 2026-09-24 16:23 IST — landing #204 merged (main f2bdb7b7): record: the fifth records landing of 2026-09-24 — ruling 98 (the supervised exception) with its five dated notes, the docket through 16:0x… — logged late (records door 4515, A8); ruling 89's one line

## 2026-09-24 17:23 IST — landing #205 merged (main bd1f50a9): the founder's enactment of 2026-09-24 — logged late (records door 4515, A8); ruling 89's one line

## 2026-09-24 17:39 IST — landing #206 merged (main cc207fd5): U2h: no refusal quotes a caller's word (re-cut after the enactment) — logged late (records door 4515, A8); ruling 89's one line

## 2026-09-24 18:57 IST — landing #210 merged (main d54b97b9): T-1: the session-tool test template stops git's maintenance daemon before its first commit (re-cut of #209) — logged late (records door 4515, A8); ruling 89's one line

## 2026-09-24 19:22 IST — landing #211 merged (main bd48f85c): L2: the terminal organ — U11h, U11e, U11e-b, U11e-c (third cut, on the main that carries T-1) — logged late (records door 4515, A8); ruling 89's one line

## 2026-09-24 19:36 IST — landing #213 merged (main 6a4ff229): L4: U2i (the count, not the refs), U11f-b (the reopen edge rides impact.assessed), U11j (a reopened card's stale drafts; the… — logged late (records door 4515, A8); ruling 89's one line

## 2026-09-24 19:50 IST — landing #214 merged (main b20f6ade): L3: the proof chain — P-1, P-2, P-2b, P-1b, P-2c (re-cut of #212 on the main that carries L4) — logged late (records door 4515, A8); ruling 89's one line

## 2026-09-24 20:05 IST — landing #215 merged (main 30c6f776): L3b: P-2d — the chartered act resolves its anchor before any egress; the stranger's CLI gates on OpenSSL 3.x and says why — logged late (records door 4515, A8); ruling 89's one line

## 2026-09-24 06:03 IST — landing #179 merged (main b3c9bc5a): record: the founder's rulings of 2026-09-24, the seated sentences, the maps, the brief, the plan, and his enacting package — logged late (records door 4515 re-check, A1); ruling 89's one line

## 2026-09-24 09:09 IST — landing #180 merged (main 1c34f687): Journey 2: the worker drafts the work order (organ 9), and a routed card nobody assigns gets its clock (the fourth stale arm) — logged late (records door 4515 re-check, A1); ruling 89's one line

## 2026-09-24 09:29 IST — landing #182 merged (main c96283f3): record: rulings 92–97, the founder's list and enacting package, the 2026-09-14 records his commit cites, the sweeps, the first digest — logged late (records door 4515 re-check, A1); ruling 89's one line

## 2026-09-24 09:45 IST — landing #183 merged (main d6693095): item 1 (F-010 A): the routing seal names the leaf and the run that chose it, and attestation reads the routed leaf when no ratification… — logged late (records door 4515 re-check, A1); ruling 89's one line


## 2026-09-24 20:55 IST — note on the late entries above (records door 4515 re-check, A1): the five late lines for #210, #211, #213, #214 and #215 duplicate their on-time entries (18:41, 18:58, 19:24, 19:37, 19:51 IST); this log is append-only, so they stay and this note names them; #179, #180, #182 and #183 are logged late above; every title is cut on a word boundary with an ellipsis; the day's landings are all in this log, on time or late.

## 2026-09-24 20:55 IST — the sixth records landing (fifth cut, after records door 4515's second re-check of #219): the day's rulings (63–99 with ruling 98's notes), the docket with its corrections pointing back, NEXT_FREE, the cost ledger, CHECKER_CHANGES §2, the testing doctrine (§8.1–§8.3) and its pointer package, the cured enacting package, the door-account extractor, door reports 4492, 4502 and 4497 (redacted, disclosed), the day's earlier landings logged late above; every appended file's main copy is a byte-prefix (checked by the cut script); cut from main 30c6f776; ruling 89's one line

## 2026-09-24 21:11 IST — landing L5a: N1d (9968470e) — a refused beat keeps its counts; a mid-loop refusal hides no earlier card's anchor; the terminal names its own refusal (door 4512 SAFE); cut from main 0b7ea982 after the sixth records landing; ruling 89's one line

## 2026-09-24 21:24 IST — landing L5b: W-1b (4ba676ce) — a class guard so no console reader renders a raw detail; the stale comments; the old literal; ReportPage's raw body (door 4514 SAFE); cut from main 6feb8eb8 after N1d; ruling 89's one line

## 2026-09-24 22:11 IST — landing L6: R-1 (64b004d7) — the engine unit: commit_action moves every axis under the lock; the four hand-rolled movers migrate onto it; _arm_approved never arms on OFF_SPAN (door 4522 SAFE); cut from main 74c5ea62 after W-1b; ruling 89's one line

## 2026-09-25 03:23 IST — landing M-3: the architecture map generated from the tree (tools/archmap.py, ARCHITECTURE_MAP.md, test_archmap.py; maker 4529; door 4531 SAFE, bypass door 4532 NO; register entry 3) — cut from main 2a52b6a9; rulings 64 and 89

## 2026-09-25 04:04 IST — landing M-2: the capability ledger v1 (exchange/CAPABILITY_LEDGER.md, 200 rows; GREEN 54 · AMBER 58 · RED 58 · WAITS-FOUNDER 13 · SCOPE 17) and its oracle test (maker 4528; door 4533 SAFE on 245b27a6); the doctrine's four dated appends §8.4–§8.7 land with it (§8.4 G0's two carve-out corrections of 2026-09-24 22:19 IST; §8.5 ruling 110; §8.6 PR-17; §8.7 the loop-ends test admitted to E*, with its correction); re-cut after the CI records door refused #225 on two records grounds; ruling 89's one line — cut from main 7cebfb2d

## 2026-09-25 08:39 IST — the seventh records landing of 2026-09-25, part 7a of four (cut from main d68cc7ad; the full landing is branch claude/land-records-7v3-2026-09-25 at 85b84eeb; the first cut was over the CI records door's 800,000-byte cap; records door 4537 refused the first two cuts on records grounds, all cured): rulings 100–118, the 09:00 digest, the presumed rulings PR-11…PR-19, the measuring system's design, the doctrine's §8.6 correction line, the registers, NEXT_FREE retired, fix_plan's final banner, the ledger rows for rulings 115–118 (G-J1-b superseded), door 4525's report on U11i with its three REFUSED verdicts, the six maker reports of 2026-09-24, THE_HANDOFF's M-1 with a §12 note, dated notes on the three M-3 evidence files and the pointer package's README, the pointer script and draft rewritten for rulings 106/107; the investigations follow in parts 7b–7d; ruling 89's one line

## 2026-09-25 11:52 IST — landing U11i: the reopened card returns to the base it left once every harm correction on it is confessed, served and its harmed reached (the engine's fifth mover in the worker's beat, through the proof gate; correction_holds one function for the organ and the card's read; the never-sent, no-last-inch and correction-unreadable holds kept for the founder's word or a new act (door 4525, A12); migration 0125 the expression index) — maker 4523 (three cure rounds); door 4525 REFUSED ×3 then SAFE on 27eca118; second cut after the CI records door refused #232 on two records grounds, cured; ruling 89's one line — cut from main fc6859d8

## 2026-09-25 12:04 IST — the seventh records landing, part 7b of four (cut from main eb0ede4b): exchange/investigations/ — G7 (the oracle and the tooling; investigator 4524); the reports six of which were re-emitted from their investigators' context after the reboot of 07:30 IST, each disclosed at its head; records door 4537 on the whole; ruling 89's one line

## 2026-09-25 12:17 IST — the seventh records landing, part 7c of four (cut from main 9cda4210): exchange/investigations/ — the testing inventory (4507), the capability map (4526), G0 (4516), G3a (4517) and the parked packages (4530); the reports six of which were re-emitted from their investigators' context after the reboot of 07:30 IST, each disclosed at its head; records door 4537 on the whole; ruling 89's one line

## 2026-09-25 12:30 IST — the seventh records landing, part 7d of four (cut from main d107ad49): exchange/investigations/ — G5 (4520), G4b (4519) and G8 (4521); the reports six of which were re-emitted from their investigators' context after the reboot of 07:30 IST, each disclosed at its head; records door 4537 on the whole; ruling 89's one line

## 2026-09-25 13:42 IST — landing M-2b + M-3b: the measuring instruments' follow-ups — the ledger test (the run marker is the module's own name; a class is its id's; a supersession says supersedes <id>; every state earns its word) and the map generator (routers resolved or listed, never printed prefix-less; no clock in the tool; the teeth run the generator unpatched; openssl by rule) — maker 4534; door 4535 SAFE, bypass door 4536 NO on 3df0d69f (the instrument bytes identical at the re-cut tip 574820f9); register entry 4; rules 21–24 (the pinned hand-over; the ids sidecar with its hash's own lie; the bar-less row refused; the whitelist after every container prefix is stripped: one fence, no |, colon delimiter, table tag or math outside the one table; CRLF read; the ceiling stated as what is measured); the hand's two ledger rows re-stated under rules 17 and 19; rulings 64 and 89 — cut from main 8ca02dcf

## 2026-09-25 16:05 IST — landing M-4 journey 5: the verifier establishing what happened — one rehearsal module (a returned card to the published CLI's verdict in its own process, CA and head pinned; every approval under its human's name from the bundle; a flipped byte, a rewritten tail and a planted imprint refused); maker 4548 (two cures); door 4549 REFUSED twice (B1 forged approvals unasked; B2 the seal order) then SAFE on 65ed4135; the J-5 rows re-stated, no state move; ruling 89's one line — cut from main d96e4277

## 2026-09-25 17:55 IST — landing M-4 journey 1: the member reporting a problem — one rehearsal module (web and SMS receipts, the forged tier refused, the tripwire in two languages, the deflection seal and the handoff hold, ambiguity ratified by route, the interrupted member, the session-less reads pinned to the ruled posture; the stranger's check GREEN in a separate process); maker 4544 (three cures); door 4550 REFUSED three times (B1, B2, B3: the words wider than the assertions) then SAFE on 706582f5; the J-1 rows re-stated, no state move; ruling 89's one line — cut from main 94a280e3

## 2026-09-25 18:22 IST — landing M-4 journey 3: the recipient receiving protective guidance — one rehearsal module ending in an export a stranger verifies in a separate process; maker 4546; door 4551 SAFE on 24b20f02 (EDIT if a cure followed); the J-3 rows re-stated, no state move; ruling 89's one line — cut from main 7ce68558

## 2026-09-25 18:52 IST — landing M-4 journey 2: the operator accepting responsibility — one rehearsal module ending in an export a stranger verifies in a separate process; maker 4545; door 4552 REFUSED (B1–B3: the words wider than the assertions) then SAFE on 3ab46adb; the J-2 rows re-stated, no state move; ruling 89's one line — cut from main f714b7ff

## 2026-09-26 00:19 IST — records part 8 v6 of 2026-09-25 (the sixth cut, after records door 4562 refused #248 on B1–B4, #249 on B5–B6, #250 on B7, #251 on B8 and #252 on B9, each cured): the 2026-09-25 docket (a byte-prefix extension, the corrections as dated lines) and the 2026-09-26 docket (new, with 9 dated lines), the two registers (the 2026-09-25 register extended; the 2026-09-26 register new), doctrine §8.8 (E* gains twenty-three tests), the two handoff notes, the seven investigation reports (six of wave 2 — G1, G2a, G2b, G4a, G6a, G6b — and G3b's final report of wave 1), G5 extended by its appended section, records doors 4537's and 4562's reports; the copies redacted where the account name occurred and disclosed on those copies; ruling 89's one line — cut from main 96a6c051

## 2026-09-26 00:48 IST — landing M-4 journey 4: the maintainer recovering a failed system — one rehearsal module ending in an export a stranger verifies in a separate process; maker 4547; door 4553 SAFE on 03422817; the fixture cure 755d8797 (the living loop's dead-wire fake shut down before close, shard 3's red on #246/#247 — maker 4561, door 4568 SAFE on 755d8797: its report's own line, copied: 'On Linux, the accept thread stays blocked after  (200 of 200 alive). The socket still accepts one connect (199–200 of 200 answered) and refuses the next (200 of 200).'; the cure refuses both in 200 of 200; journey 4 green on Linux and macOS; shard 3 on Linux at the tip 'Ran 442 tests in 431.825s / OK'; no assert or test line changed); the J-4 rows re-stated, no state move; ruling 89's one line — cut from main b0a3bc54

## 2026-09-26 02:38 IST — landing: the per-table RLS probe — packages/spine/tests/test_rls_probe.py (maker 4558; door 4563 REFUSED 8bc3e5fb on B1, an UPDATE-scoped WITH CHECK (true) passed; maker 4567's cure a40ed397; door 4563 SAFE on the cure a40ed397 — 'P8 is red and names the relabel. The relabel bites on 54 of 54 tables.'; its A7, A8 and A10 owed as a wording-and-gating unit, its A9 taken into the rows); R-ALL.tenancy and R-ALL.roles gain the witness, no state move; ruling 89's one line — cut from main e04556f5

## 2026-09-26 03:04 IST — landing G-J4-d: the standing worker survives a database restart — a three-line cure in beat's organ() (raise OperationalError out of the beat when the connection is closed) and the witness class StandingWorkerReconnects; maker 4559; door 4564 SAFE on f3051bc2; G-J4-d RED -> AMBER; ruling 89's one line — cut from main 12c32372

## 2026-09-26 04:03 IST — records part 9 v4 of 2026-09-26 (the fourth cut: records door 4578 refused #258 on B1–B6 and #260 on B9–B10, each cured; the second cut was withdrawn by the hand for an empty generated list): the docket and register extended, doctrine §8.9 (the five rehearsals admitted to E* = 200) and the B13 correction, the night handoff and the 09:00 digest, door 4579's record of the hedged witnesses at CI's OpenSSL, the co-founder account's offering as redacted evidence copies (the account name written as ~ / <user>, the co-founder's name as his role), dated notes on the journeys map, A45_NOTICE_TEMPLATES.md and THE_HANDOFF.md, the ledger corrections and six gap rows by the hand's step; ruling 89's one line — cut from main 3978695a

## 2026-09-26 04:17 IST — landing: the RLS probe gates on column privileges and names its ceilings (door 4563 A7, A8, A10) — maker 4581's cfde9033 and its cure 408d5d75 after door 4584's A1; door 4584 SAFE on cfde9033 and SAFE on the cure; no ledger row moves; ruling 89's one line — cut from main 7bd83e50

## 2026-09-26 04:30 IST — landing: six stale sentences say what the bytes do (the co-founder account's B9, B11, B12, B15, C7) — docstrings in session.py, paging.py, app.py, console_api.py and the two verifier documents; maker 4580; door 4587 SAFE on 7b31345f and SAFE on the second commit ead3b4c8 (its A2–A5 taken); no ledger row moves; ruling 89's one line — cut from main 2b0e9cea

## 2026-09-26 05:19 IST — landing: a stop during the worker's reconnect backoff is honoured (door 4564 A1) and journey 4's not-walked heading says which legs are walked elsewhere (door 4577 A4); maker 4583; door 4588 SAFE on 8c4182e2; G-J4-d gains one sentence and its AMBER clause names both witnesses, no state move; ruling 89's one line — cut from main 23cf69b7

## 2026-09-26 06:20 IST — records part 10 v3 of 2026-09-26: the docket and register to the resume (the register's landed rows kept, a completion row appended), the morning handoff, records door 4578's report, the 09:00 digest's dated corrections (A22, A23, A26), G-A14-f's label and attribution (A21); ruling 89's one line — cut from main df55890c

## 2026-09-26 07:55 IST — landing: the OpenSSL hedge lifted on door 4579's record — HEDGED emptied, five rows AMBER → GREEN (L-S1, L-S3, L-S4, I-5, R-S8.egress), the ids pin advanced (a checker change under ruling 64: door 4589 SAFE, bypass door 4590 SAFE, the register entry); maker 4585; ruling 89's one line — cut from main ce2ecb52

## 2026-09-26 08:22 IST — landing: the route guard's census keeps HEAD- and OPTIONS-only routes (door 4550 A15) — a checker change under ruling 64: maker 4594; door 4605 SAFE; bypass door 4606 SAFE on 561332f2; the register entry; J-1.interrupted, J-all.privacy and R-OP.census deltas, no state move; ruling 89's one line — cut from main c990f6ce

## 2026-09-26 08:37 IST — landing: test_walk_join stops its container (door 4549) and the verifiers' head words say which field missed (door 4549 A4); maker 4595; door 4607 SAFE on b9c6381a and confirmed on b66c96e7; R-S8.truncation gains one clause and one witness, no state move; ruling 89's one line — cut from main b88d604a

## 2026-09-26 08:51 IST — landing: the stale sentences' siblings say what the bytes do (door 4587 A6, A10) and the RLS probe reads on past a refused seed (door 4584 A5, A6); maker 4593; door 4608 SAFE on both commits; no ledger move; ruling 89's one line — cut from main 8e8edac1

## 2026-09-26 09:05 IST — landing: ruling 115 witnessed — a machine's done names system_job and its proof says no human asserted it (row L-S4.machine-done RED → AMBER); maker 4598; door 4610 SAFE; ruling 89's one line — cut from main 13880ed5

## 2026-09-26 09:23 IST — landing: J-1.outsider under ruling 117 — a reopened not-campus card with no dispatched audience re-enters triage and its reporter's read says so (RED → AMBER); maker 4596; door 4611 SAFE; J-1 and J-1.interrupted restated; ruling 89's one line — cut from main e11a0f5a

## 2026-09-26 09:41 IST — landing: a stop during the worker's sleep between beats is honoured (door 4588 A1); maker 4592; door 4603 SAFE on d6008485; G-J4-d gains one sentence, one witness and a dated A2 correction, no state move; ruling 89's one line — cut from main 8190d3be

## 2026-09-26 10:34 IST — landing: ruling 116's clause — every email carries a working opt-out link and using it withholds routine email and nothing else (G-J1-b2 RED → AMBER); maker 4599; door 4612 SAFE; ruling 89's one line — cut from main 9a14322d

## 2026-09-26 11:39 IST — records part 11 of 2026-09-26: the docket and register to the cut, the held ambiguous-hold unit's reports and records door 4604's report as evidence, the ledger's prose law (P4) with its first cures (AC-6, L-S2, G-J4-d) and G-A14-f's attribution wording (4604 A19); ruling 89's one line — cut from main 912ad9eb

## 2026-09-26 11:54 IST — landing: ruling 118's zero-audience rest — a card that protected nobody rests only when nothing it armed is still on the rail (L-S7.zero-audience RED → AMBER); maker 4600; door 4613 SAFE; ruling 89's one line — cut from main 53eee491

## 2026-09-26 12:30 IST — landing: the console route guard refuses a shadowed duplicate route (bypass door 4606 A1) — a checker change under ruling 64: maker 4618; door 4619 SAFE; bypass door 4620 NO on 1111bdc1; the register entry; R-OP.census's witness and evidence, no state move; ruling 89's one line — cut from main 7d940962

## 2026-09-26 12:45 IST — landing: a hostile seq or card_id stays on one verdict line in both verifiers (door 4607 A4) — maker 4617; door 4621 SAFE; R-S8.tamper's sentence, mechanism, witnesses and evidence, no state move; ruling 89's one line — cut from main 7724bf8f

## 2026-09-26 13:43 IST — landing: a field of the wrong shape is its layer's one-line refusal in both verifiers; a card_id is bare only as a UUID (door 4621 A5, A7, A8, A9) — maker 4623; door 4624 SAFE; R-S8.tamper's and R-S8.truncation's sentences, witnesses and evidence, no state move; ruling 89's one line — cut from main 3bd11065

## 2026-09-26 14:11 IST — records part 12 of 2026-09-26: the docket and register to the cut, records door 4614's and investigator 4616's reports as evidence, rulings 119–121 as relayed (exchange/RULINGS_2026-09-26.md, the ruled shape verbatim); no ledger row moves; ruling 89's one line — cut from main 52cbd514

## 2026-09-26 15:09 IST — landing: the deletion batch — four shares (front 4555, engine 4557, notify 4554, console 4556) as one landing under rulings 99, 110 and 64: 56 tests removed or folded (7 + 20 + 7 + 22 by the makers' own counts, after maker 4622's restores) and 54 restored byte-equal to 96a6c051 after the doors (31 + 9 + 9 + 5), each act on a report line, each fold's assertion moved into its E* test first; one ordinary door per share (4566, 4569, 4565, 4570) and a bypass door over the whole (4571); the register entry; ruling 89's one line — cut from main 47c82414

## 2026-09-26 15:25 IST — landing: a bundle nested past 100 is one UNUSABLE line in both verifiers, the table's string types are enforced, a checkpoint_id is bare only as a UUID (door 4624 A1, A2, A4, A5, A6) — maker 4626; door 4628 SAFE; R-S8.tamper's sentence, witnesses and evidence, no state move; ruling 89's one line — cut from main 8829ce77

## 2026-09-26 16:05 IST — records part 13 of 2026-09-26: the docket and register to the cut, records door 4625's report as evidence; no ledger row moves; ruling 89's one line — cut from main 5f149842

## 2026-09-30 06:36 IST — records part 14 of 2026-09-30: the founder's rulings 122–149 (exchange/RULINGS_2026-09-30.md), the presumed rulings PR-20 to PR-154, the docket to the records commit 5ef85272, his continuation prompt, the three handoff notes of 2026-09-29, the activation sheet, the two procurement scopes, and the pin of the records they cite (exchange/RETRIEVABLE-2026-09-30.md); two docket tokens redacted and disclosed; records door 4710; no ledger row moves; ruling 89's one line — cut from main ac26388c

## 2026-09-30 08:42 IST — landing: r16 units 1–20 (#1–#51, #53 of codex/governed-handoff-root-r3); twenty unit doors and the R7 composition door under evidence/; register entries 9–13; no ledger row moves — cut from main 6192c2f3

## 2026-09-30 09:58 IST — landing: r16 units 21–22 (#54–#55 of codex/governed-handoff-root-r3); two unit doors, two bypasses, the ruling-123 bypass door 4704 and the R9 composition and runtime-evidence doors under evidence/; register entry 14; no ledger row moves — cut from main afa45e80d2417333176538d06afd7c9348f62e93

## 2026-09-30 11:00 IST — landing: r16 units 23–25 (#56–#64 of codex/governed-handoff-root-r3); fifteen unit door reports (refused forms, cures and bypasses) and the R10 composition and runtime-evidence doors under evidence/, with seven maker accounts; register entries 15–16; no ledger row moves — cut from main a53fc6a8c467dd510fa77d1684bdf1631350be12

## 2026-09-30 11:44 IST — landing: r16 units 26–30 (#65–#78 of codex/governed-handoff-root-r3); five unit doors, one re-check and the R11 composition door under evidence/, with four maker accounts; no register entry; no ledger row moves — cut from main f42d6527bc030108d23eadd544ad674e4a12fb11

## 2026-09-30 12:20 IST — landing: r16 units 31–32 (#79–#84 of codex/governed-handoff-root-r3); the conditional unit door and its re-check and two records doors under evidence/, with two maker accounts; no register entry; no ledger row moves — cut from main 6efd8538fbca90342e08558a0ba822fe4ace3283

## 2026-09-30 13:37 IST — landing: r16 unit 33 and its ruling-147 mark (#85–#86 of codex/governed-handoff-root-r3, and f3456576 and 274d9f34 of claude/gh-ledger-cutoff-draft-mark-4724); two unit doors, the mark maker 4724 and design door 4723 under evidence/, with the unit maker account; no register entry; no ledger row moves — cut from main b18c04203c89c0691a776ba8ec917772dd365236 (re-cut of #311)

## 2026-09-30 14:15 IST — landing: r16 unit 34 (#87–#88 of codex/governed-handoff-root-r3); the ordinary and design doors, four bypass reports and the maker accounts, the instrument proposal and the R16 integration record under evidence/; a register note, no entry; no ledger row moves — cut from main 76453f0d3d3800f9ebb782682e5162c4a59039e6

## 2026-09-30 15:42 IST — landing: r16 part 8 — the governed fictional emergency handoff, 0127 whole in its final form, and the candidate's remainder: stack commits #89–#152 of codex/governed-handoff-root-r3 (numbered from ac26388c) with the second 0127 amendment and the E-27 cure, 69 commits, the re-binding #148 with its trailers added; 8e736a1b and 5d5a58eb not carried, the mark being on main; the unit doors, bypass door 4725 and the maker accounts under evidence/, the oracle at 5d5a58eb and the web run under evidence/makers/r16-part8-2026-09-30/; contract 4650 under exchange/; register entries 17–24 and a note; no ledger row moves — cut from main fba1b16222028d82775f5ca0db7b975a9ee79918 (re-cut of #314, closed before any door for its subject's undefined count)

## 2026-09-30 21:36 IST — records part 15 of 2026-09-30, re-cut (A): the founder's rulings 150–160, the docket to the records commit 83721028, the presumed rulings PR-155 to PR-188, the Cut C performer note's CHECKPOINTs 5–7 and its correction, the close-of-day and usage-limit handoff notes, three sent digests, three register notes (door 4716's advisories; the records copy tool's cure), the pin's section for this landing; records door 4710; no ledger row moves; ruling 89's one line — cut from main aec4670b

## 2026-10-01 02:51 IST — landing: the reporter ride-back pair, the sixteen commits of claude/r17-integration (aec4670b..d3c31be4): the witnesses, migration 0128, the NO edge, the ask, a lapsed ask closing unverified, journey 1's two re-bindings, and the hand's three after the pair's doors (§11-A35's heading, the three canon texts the founder ratified, a witness comment); the nine door reports under evidence/doors/rideback-pair-2026-09-30/ and the web run under evidence/makers/rideback-pair-2026-10-01/; register entries 25–30 and a note; ledger row G-LS-1 RED → AMBER — cut from main 85434a0e40a8baea4ca094a29e73f407a55e47ff

## 2026-10-01 04:06 IST — landing: PII-1, the person-data guard sees a number written in E.164 and admits only a whole fiction number — the five commits of claude/pii1-e164-build-4768 (aec4670b..954e5804), the map applied cleanly on the new base; ordinary door 4782, bypass door 4783, builder 4768's account and the ride-back pair's landing door 4793 under evidence/ (the plan, plan door 4751's report and witness maker 4758's not carried: the cured copy tool refused their phone shapes at this head); register entry 31 and a note on entries 28 and 29; W1's two tests admitted to E\* (TESTING_DOCTRINE §8.10); L-S5.verify's capability gains a dated sentence and no ledger row moves — cut from main e1273607aef850f73a6adba3d08d67d7eda3bcd3

## 2026-10-03: L12-A1 prepared ordinary copies

Five pinned S2 ordinary records were prepared with reviewed privacy profiles; both existing main prefixes remain exact. Q39 JSON stays valid with its complete original qualified disclosure preserved in exchange/RETRIEVABLE-2026-10-03-L12-A1.md. A2/B and nine supporting report copies remain. This note grants no unit/floor/clone, held-reader, CI, landing or paid acceptance. The seven-path composition still requires complete independent output and custody review.

## 2026-10-03: L12-A2 prepared ordinary history copies

Thirteen pinned S2 Markdown records were prepared with separately reviewed privacy profiles and detached approvals. A1 record blobs and the complete existing session-note prefix remain exact. Historical pending labels remain history; four selected support reports remain in L12-B. This preparation grants no unit/act/floor/clone, held-reader, paid, gate, CI or landing acceptance. Exact provenance is exchange/RETRIEVABLE-2026-10-03-L12-A2.md; independent outputs, actual complete review size and later permissions remain owed.

## 2026-10-05: L12-A2 current-main source composition

The exact reviewed A2 records are composed with current main under founder Q53 FIRST/R253. All main A1 bytes and the original A2 handoff append remain exact. Only the log and A2 retrievability record gain this integration provenance. No local gates, CI, push, PR or landing have run on this composition; different source review and complete qualified R253 programme remain pending.

## 2026-10-03: L12-B1 ordinary record copies

The exact closed B1 cut preserves prior A1/A2 record bytes, the complete existing session-note prefix and original main docket history. Seven selected B records are split as B1 docket and B2 six new records; historical statuses remain history. This local copy grants no held-reader, unit/act/floor/clone, provider/paid, gate, CI, raw archive or landing acceptance. Exact provenance is exchange/RETRIEVABLE-2026-10-03-L12-B1.md; independent output and full review-size judgments remain owed.

## 2026-10-03: L12-B2 ordinary record copies

The exact closed B2 cut preserves prior A1/A2 record bytes, the complete existing session-note prefix and original main docket history. Seven selected B records are split as B1 docket and B2 six new records; historical statuses remain history. This local copy grants no held-reader, unit/act/floor/clone, provider/paid, gate, CI, raw archive or landing acceptance. Exact provenance is exchange/RETRIEVABLE-2026-10-03-L12-B2.md; independent output and full review-size judgments remain owed.

## 2026-10-05 — L12-B current-main source composition

Preserve the seven reviewed B records, original B1/B2 provenance and complete earlier log entries under Q53 FIRST/R253 and PR303. The fresh landing branch starts from accepted A2 main e961009eafb54edd1fabae40b7c98726bd23cbfa; original B/A2 histories remain locally retained outside its ancestry. Different source review, complete qualified gates, CI and normal landing remain owed.

## 2026-10-03 — DL1 integration preparation, not landed

Founder Q36/Q37 release: exact six reviewed DL1 commits carried with `-x` on fresh f05; source HEAD `9f281a1aa1f772477c9db5a9b3917b7c89bd40c3`. Exact two test paths equal reviewed tip093314c0; six approved evidence copies published. No current test/DB run or final records commit. D/root qualification and actual local/CI checks remain. The unchanged fictional-register command consumes separately held record SQL and stays stopped without a narrowed selector. No ledger row, floor, E* or binding moves; G-A3 stays RED/UNMEASURED. Ordinary preparation only, no PR/push/merge.


## DL1 observed local evidence — 2026-10-02T23:32:33.266312+00:00

B is the integration maker; D/root independently reviewed source/copies and observed results. Requested GPT-6.1 Sol High; served telemetry unavailable. T0 ordinary records, off cliff, under the bounded Q37/R237 delivery-receipt release. Earlier no-current-runtime statements remain historical and are superseded only at the following observed scope.

The unchanged source candidate is 9f281a1aa1f772477c9db5a9b3917b7c89bd40c3, tree fcaedfeccfedf8272918861331b9e869dc361dcd, based on f05c1bc6be77437b03643cf3e9b7aac83a8eb36b. delivery_receipt_model.py remains 5923 bytes / e9a046e450cc174262b6880b1d840929b84a67c4652f43c5aaa4e720e4149bff; test_delivery_receipt_matrix.py remains 51143 / 9894057e978d4623f34337d9b4cc93af08bc364fddd97d6d53c53a95675ecd52. All six approved historical report copies remain byte-identical to the prior INTEGRATION identities.

Observed once at the reviewed local Python 3.14 scope: whole matrix 16 tests, tenancy 11, suite-integrity 6, capability-ledger 3 and archmap 13, each native 0 / OK: 49 tests total. archmap --check and stranger.check_source separately exited 0. CI still uses Python 3.12 and was not run on this candidate. The suite-integrity selection imported/collected 154 modules; their other test bodies did not run. Capability-ledger success does not re-accept historical GREEN rows. One Starlette deprecation warning was observed; no installation or dependency change occurred.

The two owned DB child runs ended and exact container 4805 was absent after each. No final port, volume or all-descendant closure is established. Tenancy exercised an existing temporary non-superuser fixture; matrix used the fixture owner. These facts establish neither production RLS/authentication nor a real provider.

Evidence on record branch claude/checkpoint-continuation-20260923, beneath exchange/session-prepared-2026-09-25/:

- makers/CODEX-DL1-MATRIX-TENANCY-RUNTIME-2026-10-03.md: 13672 / 3adcc7d0bdb103812f4980a172f8dae1e91d33225f9d5daa5824d08c7c9a36a2.
- makers/CODEX-DL1-FIVE-NONDB-CHECKS-2026-10-03.md: 10082 / b1aaf0e61a551becc08316d409e446aee6a9219791e269be293c77d337d705cb.
- makers/CODEX-DL1-THREE-REQUALIFIED-CHECKS-2026-10-03.md: 13111 / 65cdf8be04f66a2f27743d146e2aaae0f66714d81020f9c0677a91c452712745.
- doors/CODEX-DL1-OBSERVED-RUNTIME-DOOR-2026-10-03.md: 21142 / 0e0c137951487aa5ff85ca59b3725d39c6f7914b34be86fca1272dd88533162d, PASS only for its captured selections.
- Raw capture homes captures/dl1-nondb-2026-10-03/, captures/dl1-db-2026-10-03/ and captures/dl1-requalified-2026-10-03/ preserve their original bytes. Their PRESERVATION manifest SHA256s respectively are 02b81e62d85d35cbc8e2e97d306488feb050ad44540349758c101859df19130f, 371c4d79dc8c457fc393b6e7277d87ed9a15726b48dee9ecfbdf7b634e827127 and 2e11462272f407690ebb902a9e54d11e010456c5c7ebee825151e74a24738949. Raw captures and account locators are not copied here.

NAMED_CONDITIONS=() and G-A3 RED/UNMEASURED remain. No authoritative conditions, E* list, floor, proof/register/ledger/binding or Phase 1 acceptance is invented. Q39/R239 is saved/asked and unanswered: 44 specially held public inputs still need founder release for the unchanged combined fictional-register/PII reader and normal public CI. No narrower substitute, exception or CI trigger is selected. Final landing gate, PR, merge and candidate CI remain open; no full DL1/G-A3/floor/GREEN/landing verdict follows. This exact nine-file ordinary-record checkpoint completes custody only, with its eventual commit identity reported separately in the maker handback.

## 2026-10-05: DL1 current-main integration preparation

The reviewed DL1 source history is composed with main 71fde761 on a fresh feature branch. Both original handoff appends are retained exactly; exchange/DL1-CURRENT-MAIN-INTEGRATION-2026-10-05.md binds the public authority/result references and proposed PR text. The two witness files and seven reports are unchanged. Prior local gates belong to the old DL1 tree; combined-revision review, applicable full gates, CI and normal landing remain pending. No new runtime or capability acceptance follows.

### DL1 A2 plus frozen B source composition — 2026-10-05

Preserved the full accepted A2-main plus frozen B log, then the exact prior DL1 remainder and its historical integration entry. Frozen B6a7 is a source input with gates/CI/landing pending. Q57 FIRST/R257 governs this named composition; PR300 caps the actual inlined landing diff alone. Old38504 local evidence retains its original tree. No new tests, runtime, resources or publication. Different N/root review and full applicable gates remain owed.

## 2026-10-11 — Claude Code resumes from the Codex closeout (T 820f50b8); nothing landed yet

Clock: 2026-10-11 01:42 IST (from `date`). Hand: the Claude Code session titled "Libration Phase 1 delivery", on its own worktree branch `claude/libration-phase-1-784211` cut from main `a2eed0dfb`, under the founder's live continuation command given in chat this day. Model `claude-fable-5-1` at effort `max` (session metadata); sub-agents are the four definitions in the hand's home `agents/` directory, Opus 5.5 at xhigh.

Restore point read: C's last two sections of `exchange/HANDOFF-2026-10-01-usage-limit-stop.md` (SESSION PAUSE 2026-10-10 18:46:25 UTC; Post-closeout settlement 19:31:05 UTC), then T's `exchange/CODEX-CLAUDE-CLOSEOUT-2026-10-11.md` with its two addenda, the inventory, the authority record, `FOUNDER-RELEASES-Q92-Q93-Q94-2026-10-11.json` (sha256 945a60e9…, recomputed) and the cleanup review (b86e3742…, recomputed), all at commit `820f50b88075d94139db9b7fd2cdce3a1eeb57f7` on `codex/fd1-front-door-20261002`. C is `e884b36e9` on `claude/checkpoint-continuation-20260923`. Main is `a2eed0dfb` locally and in the cached remote-tracking ref; no fetch was run and `tools/session.py status` was not run because it fetches.

Pins pasted: `CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"`; `shasum -a 256 1_Vision.md` → `512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21`.

Done this entry: an arrival record under `exchange/session-2026-10-11-claude/` (kept local until its own disclosure review); worker register `exchange/digests/cost-ledger-2026-10-11.md` opened; four report-only investigators dispatched (the first instruction-control binding, the LED integration map under Q93, the STORE policy map under Q92 R2, the Phase 1 scope and buildable units) and one disclosure door over the closeout records for a possible records landing. Nothing executed, nothing installed, nothing landed, no remote operation.

Next: read the reports as claims and verify the load-bearing ones; brief the LED integration maker and its checkers (priority 1 under Q93), the STORE policy maker (Q92 R2, store before sender), and the first product unit from the buildable list; complete the read-only binding of the first instruction control and surface any actor/custody clause that excludes a successor. Unfinished: everything above; the six instruction controls remain uninstalled and unrun; Phase 1 remains incomplete. All holds in the closeout's authority record stand.

## 2026-10-11 — records landing, third freeze: the build session's restore point and the founder's rulings join main

Six records as bytes, frozen at 15:14:20 IST (by `date`): `exchange/session-2026-10-11-claude/STATE-2026-10-11.md`, `FOUNDER-BATCH-2026-10-11.md`, `REFUSALS-2026-10-11.md` and `DOOR-R2-restore-point-disclosure.redacted.md` (the labelled copy of door 4920's report made at 08:14:38 IST), `exchange/digests/cost-ledger-2026-10-11.md`, and `exchange/RULINGS_2026-10-11.md` (the founder's rulings 235–256, given before the freeze); each is named with its sha256 in the landing message. Disclosure door 4960 read whole its copies of the six, made at 15:03 IST (SAFE, BLOCKING none, once five lines are redacted); seven redactions are made in the copies only, each redacted copy ending with a dated note of the original's sha256 and its count (the state notes 1, the batch 3, the refusal ledger 1, the register 2 — the last two flagged by freeze maker 4983 under ruling 241 and applied by the hand); the 36 lines the session wrote after 15:03 IST are outside its reading and inside its re-run scan (`hits 53; unlisted 0`). Basis: the founder's rulings 235–256, given in session, and his continuation command of 2026-10-11, §8, cited here by reference under his ruling 241 and quoted in the commit's trailer. This is the third freeze of this landing, on ruling 237's road out of its §4.8b hold. Its third cut went to pull request #325 (gate GREEN; the repository's door could not judge on either attempt, recorded as such under ruling 28), which records door 5019 refused — its heading: "B1. The message's wave table names the wrong branch for STORE's tip (§4.7(3)). Records landing in this same commit contradict it, and so does git." — and which was closed unmerged at 19:02 IST; the fourth cut corrected that row and the same door refused it — its heading: "B1. The account of door 5019's refusal is told in the hand's words in all three texts (§4.7(3), the rule ground 3-A applied)."; this fifth cut quotes both headings over the same frozen bytes, on ruling 237's road, and the doors that read it are rows in the session's live register, outside this freeze. The live copies in the session's worktree keep growing; this landing carries the frozen bytes and says so. The resume entry above was drafted at 01:42 IST for R-1 and is appended here because R-2 lands first; its two section cites into the continuation checkout's handoff file do not resolve on main (records door 4925's A2, a records follow-up).

Events since the hand's explicit stop at 08:09 IST, from the state notes, the refusal ledger and the register: R-2's first freeze (08:11:12 IST), door 4920's re-check of it, its re-scan of the labelled copy and its two scans of ACT-0's report copies; banner door 4923's round 1 (REFUSED, nine points) and round 2 (SAFE); the window in the main checkout (08:30); ACT-0 held under §4.8b after banner door 4924's second refusal (08:49); gate run 1 RED in the main checkout on an environmental sweep (08:52); the gate GREEN in a fresh clone of main, which opened pull request #324 (09:16); records door 4925 SAFE on #324 (09:28); the five R-3 disclosure doors 4926–4930 (09:31–09:40), and CI's ten checks green on #324; the retention scoping investigation (4931, 09:47); R-3's payload built by maker 4932 (10:12); the repository's door REFUSED #324 on grounds 3-A and 3-B (posted 04:22 UTC, recorded 10:14 IST), and #324 closed unmerged; the second freeze (10:15:38 IST) and door 4920's scan 5, SAFE; banner door 4923's round 3 REFUSED, and R-2 held under §4.8b (10:23); the retention host transport qualified (maker 4934; door 4935 SAFE) and its dispatch stopped by a classifier refusal (10:56); R-3's payload re-scan REFUSED on staleness (door 4933, 11:12); from 11:15 the five-journey witness (4936), FD1c option 2 (4937), the corpus sweep cure (4938) and the journey cures J1–J5 (4943–4947), each with its doors; the founder in session from about 13:45 IST, his twenty-two rulings 235–256 recorded at 14:45 IST; under ruling 235 the register entries written in their branches by their makers (the corpus sweep, J1, J2, J4, J5, LED-1, LED-2, LED-3 and LED-4); the retention installation's one run under ruling 250 (launched 14:57:07 IST; FAILED, cleanup clean); FD1c's option-A round stopped by two classifier refusals (14:57); new units dispatched under rulings 239, 242, 244, 246, 247, 248, 250, 252, 253 and 254; door 4960's scan of the third freeze (15:03).

State of the wave at this entry's freeze (15:14:20 IST), from the frozen register: LED-1 at 6dee3e203, LED-2 at a484ed2c8, LED-3 and LED-4 at f8ff567d8, FD-1 at 683fe6269, STORE at 830c3c157 (its database gate GREEN there), ACT-0 at 8e4aaed7c, QG-1r at d466a9d4b, FD1c at 725724341 (option A uncommitted after the two refusals), the corpus sweep at 809a418ec, J1 at 89e6a236d, J2 at 3762bdd41, J3 at 3638060f8 (refused; v1.12 in its round), J4 at e15804792 and J5 at 9eadb3d28, each with the doors the landing message's table names; 26 register rows read "in flight" (19 dispatches, 7 continued rounds). The records name no `scripts/land.sh` or CI run for any of these units. R-1 and ACT-0 stay held under §4.8b until each takes ruling 237's road. The founder's batch records items 1–16 closed (14:46 IST); with the founder at the freeze: the classifier's two refusals of FD1c's option-A round, brought to him in session (the refusal ledger, 14:57 IST). Next, in the order the state notes of 14:46 IST give: R-1 (re-cut for after R-2), LED-1, LED-2/3/4, FD-1, STORE, ACT-0, QG-1r, FD1c (with option 2 and the option-A cure), then the J units, the corpus sweep and the ledger-correction records, one landing at a time.

## 2026-10-13 — records landing: the rulings of 2026-10-13 join main (RULINGS-1)

One rulings file, `exchange/RULINGS_2026-10-13.md` (61 lines, sha256 `475970897b525c618699766b0ce2ab7d438915e6241a73af07807c2008228a6b`), copied byte for byte from the hand's session checkout, where it is committed on the hand's local session branch and not pushed (earlier commits there hold its 57-line and 59-line texts): the hand's record of the founder's rulings 259–277, nineteen rulings in five batches, given in session through the question tool; eighteen record the question as asked and the option as offered and selected, and ruling 265 (line 21) records his own-words answer on item 42, whose reach his ruling 276 (line 51) settles. Three dated notes close it: its line 57 (17:33 IST) corrects line 45, which called the file the hand's untracked record, and says that the reach the hand recorded for ruling 265 (line 21) "is settled by his ruling 276 above"; its line 59 (17:44 IST) records that batch 5's heading was re-worded under ruling 241 to cite his continuation word by reference rather than quote it; and its line 61 (18:12 IST) corrects the 17:33 note's own history of line 45, says that line 3's claim is false for ruling 265, and records that line 21 now cites a sentence of his goal statement by reference instead of quoting it. One clause of line 57 stays uncorrected: its "lands it on main under ruling 275" names the act this landing's basis cites as his dated word, not as ruling 275 (rule 36) — the same act in substance; line 61 does not reach it, and the file's next batch carries the dated correction, because changing the frozen payload would re-pin R-1's window and the signature door 5026 gave it. It lands first, alone, under rule 36 (`exchange/STANDING_AUTHORITY.md:143-146`): Door 5113 refused MB-1's landing package under the heading "Carrying `exchange/RULINGS_2026-10-13.md` in this landing does not satisfy rule 36, and both texts give rule 36 as the reason for doing exactly that." (its B1, one of four; `exchange/session-2026-10-11-claude/DOOR-MB1-banner-5113.md:122`, a file not on main), whose body there reads: “Yet the `Landing-Basis:` cites "ruling 265 (exchange/RULINGS_2026-10-13.md, carried by this landing)": a ruling that this landing itself records, which the rule's last sentence forbids.” This landing is a re-cut: its first pull request, #328, was refused by the CI door identity `libration-door` under the headings "Door 5113's refusal is retold, not copied." and "Door 5115's round-2 refusal is dropped while its aftermath is kept." (its review on #328, saved at `exchange/session-2026-10-11-claude/DOOR-CI-328-libration-door.md`, lines 80 and 90, a file not on main), and by the hand's records door 5119 under the heading “The banner and the log entry relay door 5115's non-blocking judgments and advisories but drop both of its refusals of these texts, including the one that caused the 18:22 HOLD; a door's refusal is not copied from its own text (§4.7(3), §3.5, §8 "a ground dropped from another door's list").” (`exchange/session-2026-10-11-claude/DOOR-RULINGS1-records-5119.md:196`, a file not on main); the hand closed #328 unmerged at 19:24 IST. No code, no migration, no sealed source and no activation change.

Basis: his word given in session at 17:31–17:32 IST through the question tool, to land this file first before any landing cites it (recorded in the file as ruling 275 and not cited as a ruling here, under rule 36), on ruling 13's three conditions (`exchange/RULINGS_2026-09-12.md:262`). Door 5115's round 1 refused on three findings, which line 61 cures, among them "B3. The payload's header (line 3) is false for ruling 265, and no dated note corrects it." (`exchange/session-2026-10-11-claude/DOOR-RULINGS1-banner-5115.md:92`, `:100` and `:109`, a file not on main); in the same report its A1 read rule 36's first sentence strictly — read so, his word, recorded only in this landing's payload, does not stand on its own as a prior artifact — and judged it not a block because ruling 275's selected option names this basis itself. Its round 2 refused under the heading "The landing commits a record that is false about the landing itself, and it departs, without saying so, from the basis written into the option he selected." (`exchange/session-2026-10-11-claude/DOOR-RULINGS1-banner-r2-5115.md:76`, a file not on main). The hand's state notes record what followed under the heading "18:22 IST, 2026-10-13 — A HOLD on RULINGS-1's banner: door 5115's second refusal; the founder paged with both reports" (`exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1537`): the hand put the choice to him, and he kept the basis he had selected (the section headed "18:24 IST, 2026-10-13 — HIS ANSWER ON THE HOLD: RULINGS-1 rests on the basis he selected"); neither section is in the copy of those notes on main. Its round 3 signed SAFE, and its round-3 fold (`exchange/session-2026-10-11-claude/DOOR-RULINGS1-banner-r3b-5115.md`, a file not on main) extended that signature to the bytes of the first pull request. Four lesser findings of door 5115 are not applied, and the file's next batch carries them: its round-2 A1 (line 61's "03:13/03:14" wording), A4 (line 21's close paraphrase) and A5 (four local commits carry the quoted forms), because the payload is frozen at the bytes R-1's window pins, and its round-3 A4 (his 18:24 word has no ruling number yet). Door 5115's round-4 report (a full read of the texts re-cut after the first pull request) and its round-5 fold (the signature on these bytes, which the banner names) are carried under `evidence/doors/rulings-1-2026-10-13/`, beside a README, under rule 38 (`exchange/STANDING_AUTHORITY.md:158`); the records door's report and the CI door's review are written after this commit and are not carried. The hand's records door (§4.7, a sub-agent that built none of it), door 5119, reads the landing at its pull request; its report is filed under `exchange/session-2026-10-11-claude/` by its worker number. The CI door identity `libration-door` reads every pull request too — its refusal binds (ruling 28) and its approval gates nothing (`START_HERE.md:136-137`). Ruling 27 (`exchange/STANDING_AUTHORITY.md:58-61`) has the hand merge "when the oracle is green, the basis is declared and retrievable, no checker that actually judged has refused, and **at least two** checkers that built none of it have signed"; for this landing the two are door 5115 and door 5119. Ruling 28 (`:68-73`): a checker that "**cannot** judge is recorded as could-not-judge and does not block", and one that "**does** judge and refuses **always blocks**". R-1's texts and MB-1's package cite this file and are to be re-cut to cite it once it is on main; neither has landed.

## 2026-10-13 — product landing: an ambiguous send reconciles or resends once, and a killed send is recovered by the beat (AC-10)

AC-10 lands after RULINGS-1 and before MB-1; R-1, whose payload is eleven records under `exchange/` and no code, register, map or contract path, is held for the founder's word (the hand's batch item 13, `exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1826`, the hold at `:1834`, lines main's copy of that file predates). AC-10 lands as a merged state: main at this landing's base merged with `claude/ac10-crash-5021` at `dd03c699c` (37 commits by maker 5021, 19 files, +2819 −43 against `a2eed0dfb`), the register, the map and `test_migrations.py` resolved by one rule (both sides whole, main's first, one ENABLE ALWAYS assertion), and the map regenerated. It adds migration 0130 (`0130_an_ambiguous_send_reconciles_or_resends.sql`; HARDENER-1 holds 0129), whose trigger holds one resend per row, only while its notice may still be served, with its seal kept, and a reconcile only onto the row's own channel's rung; the beat's dispatch organ resumes a stranded notice, calls a row stranded `sending` past PS-104's PROVISIONAL 60 s `outcome_ambiguous`, reconciles it from the provider's list or resends it once after the 15-minute window (PS-105, PROVISIONAL), and a row still ambiguous after that opens a last-inch task under `outcome_unknown` (ruling 131). Its witness `test_ac10_crash_replay` walks 1,000 seeded rows (five kill points, two channels, 100 trials): 400 driven once, 301 resent once, 151 reconciled, 148 resent with the duplicate visible and linked, none FAILED; the sealed twelve-boundary matrix stays SEALED — PENDING, and the notice-level rail above every intent is not walked. The register entry is numbered 33 at landing by the hand (batch item 9, `exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1729`, a line main's copy of that file predates; HARDENER-1 holds 32), and the ALWAYS anchor is 110, measured over the merged corpus.

Basis: founder 2026-10-11 — ruling 242 (`exchange/RULINGS_2026-10-11.md:33`; AC-10 is the tenth of the sixteen floors, `exchange/MERGED_FLOORS_PROPOSAL.md:62`), landed under his general delegation of 2026-10-13 (rulings 265 and 276, `exchange/RULINGS_2026-10-13.md:21` and `:51`), on ruling 13's three conditions (`exchange/RULINGS_2026-09-12.md:262`); the number 0130 is the hand's under ruling 259, class 7, and the instrument changes stand under rulings 64, 89, 123 and 235. Doors 5074 (ordinary) and 5075 (bypass and ruling 123) read rounds 1 to 8: 5074 refused round 1 and 5075 refused round 2, and both signed rounds 3 to 6; door 5075 signed round 7; door 5074 refused round 7, in its own heading: “B1. The landing window's origin check is not the hand's decision, and as built it admits a non-GitHub remote.” (`DOOR-AC10-a-r7-5074.md:171`); both signed round 8 at `dd03c699c`. Under rule 38 every report of the two code doors' rounds 1 to 8 is carried under `evidence/doors/ac10-2026-10-13/`, door 5075's round 8 as its re-issue 8b and the three refusals as history, with door 5120's four reports, PR #331's two refusals, door 5128's round 1 and the banner door's report on this cut, which the banner names and the window carries at run time; maker 5021's reports of rounds 3 to 9 are carried under `evidence/makers/ac10-2026-10-13/`. The landing message carries every ruling it cites with its line.

## 2026-10-14 — product landing: every staged event is kept by the schema, for every writer (STAGING-1)

STAGING-1 lands as a merged state: main at this landing's base merged with `claude/staging1-5100` at `fcffe8192` (28 commits, 14 files, +948 −22 against `a2eed0dfb`), the register and `test_migrations.py` resolved by one rule (both sides whole, main's first, one ENABLE ALWAYS assertion), and the map regenerated. It adds migration 0131 (`0131_a_staged_event_is_kept.sql`; HARDENER-1 holds 0129 and AC-10 0130), whose function `spine.a_staged_event_is_kept()` and two ENABLE ALWAYS triggers keep every staged event for `spine_app` and the owner alike (`spine_app`'s DELETE and TRUNCATE die by privilege, 42501, before the triggers), folded or not: `staging_rows_are_kept` admits only the fold's flip of `folded`, false to true, with every other column equal, and refuses every other UPDATE and every DELETE; `staging_never_truncated` refuses every TRUNCATE. Its witness `test_staging_kept` drives 82 refusals in a run; seven owner-run cleanups in six test modules that deleted staged rows are re-shaped with every assertion identical. The hide by a writer's own flip, a forged or backdated INSERT, the app role's direct write of the chain, and the owner's DISABLE TRIGGER stay open, by name; ruling 262 commits the deployment-side closure of the last two (the fold under its own role, the chain closed to the app role, the owner's DISABLE TRIGGER refused), which the hand's docket carries as FOLD-ROLE-1; the hide and the forged INSERT are later work, as the migration's header names it. The register entry is numbered 34 (HARDENER-1 holds 32 and AC-10 33), and the ALWAYS anchor is 112, measured over the merged corpus.

Basis: founder 2026-10-13 — ruling 262 (`exchange/RULINGS_2026-10-13.md:13`: the record's reading stands; STAGING-1 lands), landed under his general delegation of 2026-10-13 (rulings 265 and 276, `exchange/RULINGS_2026-10-13.md:21` and `:51`), on ruling 13's three conditions (`exchange/RULINGS_2026-09-12.md:262`); the number 0131 is the hand's under ruling 259, class 7, and the instrument changes stand under rulings 64, 89 and 235, with ruling 123's contract untouched. Doors 5101 (ordinary) and 5102 (bypass and ruling 123) read every door round: 5102 refused door round 1, its B1 "**B1. The witness for the one admitted write does not measure its claim: a sabotage that narrows the whole-row comparison stays green in every witness.**", and both signed door rounds 2 to 5. Banner door 5121 refused its door round 1, its B1 "**B1. The message says FOLD-ROLE-1's file is "a file not on main", and it is on main.**" and its B2 "**B2. The log entry says ruling 262 commits the closure of all four open ceilings, but its three closures reach only two of them.**", and signed its door rounds 2 and 3; pull request 333 was gated GREEN, approved by the CI door, refused by records door 5135, its B1 "**B1. The banner retells door 5102's round-1 refusal in the hand's words, with its scope changed, instead of copying it.**", and closed by the hand; the fresh door ruling 237 calls for after door 5121's round 1 and records door 5135 signed this package. Under rule 38 the code doors' reports of door rounds 4 and 5, banner door 5121's three reports, records door 5135's report, the CI door's review of pull request 333 and the fresh door's report are carried under `evidence/doors/staging-1-2026-10-13/`, and maker 5100's reports of maker rounds 5 to 7 and investigator 5099's report under `evidence/makers/staging-1-2026-10-13/`. The landing message carries every ruling it cites with its line.

## 2026-10-15 — product landing: the receipt's door opens one report's status and nothing else (MB-1)

MB-1 lands after STAGING-1 and before the appeals, as a merged state: main at this landing's base merged with `claude/mb1-recut-5080` at `db89321a7` (23 commits, 30 files, +5629 −143 against `a2eed0dfb`), the register main's whole and then the branch's 203 lines, the map regenerated, and the stranger-source contract taking each digest from the side that moved it. Under the founder's ruling 144 a web reporter on a fictional campus gets a receipt, her report's id and an HMAC over (campus, report), and `GET /r/{receipt}` (`packages/spine/api/receipt_door.py`) replaces `GET /api/reports/{report_id}`: one refusal page for a receipt that does not verify, a report that does not exist or a campus that is not fictional, one outage page, no write, and nothing of another report, a reporter, a contact, an operator's name, her words or an id. Journey 1, `test_deflection_channel` and `test_disposition_preflight` read her receipt's page byte for byte, and journey 1's stranger-source digest moves `65c7ab56…` → `3daaecf5…`. The five register entries, headed 32a to 32e, are read as 35a to 35e, the hand's numbering by landing order, put to the founder as batch item 9 (`exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1729`, a line main's copy of that file predates). The capability ledger's rows J-1, J-1.interrupted and J-1.outsider move under ruling 125 (AMBER 60 → 61, RED 63 → 62); matrix row M stays false until its cure (door 5087's round-1 A1). No migration.

Basis: founder 2026-09-30 — ruling 144 (`exchange/RULINGS_2026-09-30.md:154`), landed under his general delegation of 2026-10-13 (rulings 265 and 276, `exchange/RULINGS_2026-10-13.md:21` and `:51`), on ruling 13's three conditions (`exchange/RULINGS_2026-09-12.md:262`); the instrument changes stand under rulings 64, 89, 123 and 235. Door 5087 (ordinary) signed both rounds; door 5088 (rulings 123 and 64(b)) refused round 1 and signed round 2 at `db89321a7`, its ruling-123 answer NO. Banner door 5113 refused this landing's earlier package under its B1 heading “Carrying `exchange/RULINGS_2026-10-13.md` in this landing does not satisfy rule 36, and both texts give rule 36 as the reason for doing exactly that.”, its report saved in the hand's checkout and not carried; the rulings of 2026-10-13 then landed first, alone, in RULINGS-1. Banner door 5126 refused this package's round-5 texts under the headings “B1. The log entry commits a sentence about the message that the message does not make true.” and “B2. Two texts say the banner door reads, before the window, the merge on this landing's base, which cannot exist before the window.”; that round 1, its round 2 (SAFE) and its round 3 (REFUSED) are saved in the hand's checkout and not carried, the headings of rounds 1 and 3 being carried in its round 5, which with its round 4 (each SAFE) is carried; its advisories are taken, noted or left as the landing message says. Under ruling 237's different-door clause (`exchange/RULINGS_2026-10-11.md:13`) a fresh banner door read this package. Under rule 38 the doors' reports, door 5126's rounds 4 and 5 and the fresh banner door's rounds 1 and 2 among them, are carried under `evidence/doors/mb-1-2026-10-12/`, and investigator 5073's and maker 5080's reports under `evidence/makers/mb-1-2026-10-12/`, five of the eleven as labelled copies. The landing message carries every ruling it cites with its line.

## 2026-10-15 — records landing: the rulings of 2026-10-14 join main (RULINGS-2; rule 36; rulings 13 and 275)

`exchange/RULINGS_2026-10-14.md`, the hand's record of the founder's rulings 278–293 (sixteen rulings, each a paragraph that opens with its number in bold, given in session through the question tool), joins main first and alone, before any landing cites it, on the road ruling 275 set (`exchange/RULINGS_2026-10-13.md:49`) under rule 36 (`exchange/STANDING_AUTHORITY.md:143`). It carries the report of the banner door that read these texts before the window, under `evidence/doors/rulings-2-2026-10-14/` beside a README, under rule 38 (`exchange/STANDING_AUTHORITY.md:158`); no code, no migration, no sealed path and no activation change.

Basis: founder 2026-10-14 — his word in session through the question tool, recorded in the file this landing carries; on ruling 275's road and on ruling 13's three conditions (`exchange/RULINGS_2026-09-12.md:262`).

## 2026-10-13 — product landing: the appeal — a person told a disposition says it is wrong through the door she reported through, and her receipt shows the contest and who holds it (ruling 252; register entry 36, migration 0132)

The appeals land as a merged state: main at this landing's base merged with `claude/appeals-recut-4976` at `dcfb9c51b` (107 commits over `a2eed0dfb`: MB-1's 23, to its doored tip `db89321a7`, then maker 4976's 84), with `db89321a7` as the merge base because MB-1 lands first as its own commit, so this commit carries the appeals' 27 files (+4,365 −102), and where the appeals changed MB-1's files further, the appeals' side lands; the register (main's whole, then the appeals' 829 lines, whether git merges it clean or not), the map (regenerated) and the stranger-source contract (each bound line from the side that moved it) are resolved by one rule, each hunk's drop asserted. It adds the appeal organ, `packages/spine/appeal.py`: an anchored appeal carries her receipt (MB-1's, ruling 144) and an un-anchored one births a card of its own; each is sealed and routed to a named human when the campus has one; a witnessed seat's answer is sealed, and her page shows its outcome with the hand's DRAFT why-not sentence (ruling 263), never the seat's typed reason. It adds the contest form on her receipt's page (ruling 261), the §5.8 deflection for an emergency contest, and migration 0132 (`0132_the_appeal_count_has_an_index.sql`, one index). Its witness `test_appeals` holds 42 tests, and journey 1's ⑦ and ⑧ walk the appeal end to end. The register entry reads as 36 (the branch's 32 and 33 read together; MB-1's entries are read as 35a to 35e), the hand's numbering by landing order; his ruling 286 (`exchange/RULINGS_2026-10-14.md:31`) answered item 9 for the engine's landings, the number assigned from main's register at the real run and never typed, and this landing, cut before the engine, carries the number its window reads from main's register at the real run, 36, under the hand's transition rule for the four packages doored before the engine; the ALWAYS anchor stays 112, 0132 needs no L6 key, and the window refuses unless MB-1's capability-ledger rows are on the base and `test_capability_ledger` is green on the merged tree.

Basis: founder 2026-10-11 — ruling 252 (`exchange/RULINGS_2026-10-11.md:73`, the minimal appeals path in Phase 1), landed under his general delegation of 2026-10-13 (rulings 265 and 276, `exchange/RULINGS_2026-10-13.md:21` and `:51`), on ruling 13's three conditions (`exchange/RULINGS_2026-09-12.md:262`); the number 0132 is the hand's under ruling 259, class 7, and the instrument changes stand under rulings 64, 89, 123 and 235. Door 5011 refused round 1 and door 5050 round 2; an ordinary door and a bypass door read rounds 1 to 12, and a ruling-123 door every round up to 13 that moved the stranger-source contract (rounds 1 and 2, doors 5013 and 5051; rounds 5b to 7, door 5064, ruling 123 in its charge from round 5b on); ordinary door 5063 and bypass door 5064 read every round from 3 to 12, refused rounds 3 and 7, and signed the rest, the last at `edc2b102a` and on the merged probe; door 5063 alone read the round-13 note, the register's reading of the entry as 36, SAFE in its round 10; `c51a506d1` cures the one red the first gate met (`test_notice_templates`; an alias in `packages/spine/api/app.py`), and the branch's last commit, `dcfb9c51b`, cites ruling 261 by its line, quoting only his selected option's words, and re-binds journey 1 under ruling 123, its register note naming the two doors ruling 123 requires on those bytes. Banner door 5123 refused this package as round 14 left it, and read the cure. The fresh round-eighteen source-only reports `DOOR-APPEALS-a-r2-5159.md` and `DOOR-APPEALS-b-r2-5160.md` sign complete journey 1 at `8af2dbf8a955eff0e6183926aad4319d85435b482d261e38715ca9397924364f`: ordinary door 5159 "**Verdict: SAFE for the round-18 source change and ordinary journey-byte signature.**"; second door 5160 "**Verdict: SAFE for the round-18 source re-binding. Ruling 123: NO. Ruling 64(b): NO.**". Neither ran modules or approved a merged state or this package. Records door 5137 (`DOOR-APPEALS-records-5137.md`), REFUSED, read closed PR #338 at `119ca7191` on `fafca3cf0`; that report carries the register's historical A3 citation. Door 5162 (`DOOR-APPEALS-banner-5162.md`) read the preceding frozen package, "**Verdict: REFUSED.**". That report is carried as historical evidence; the signing banner report is the later report named by the window. Under rule 38 the 27 door reports on the branch's rounds 1 to 13 (the refusals and the two restored first reads of round 3 among them), the banner door's refused first read, its fourth read, which records its third read's runs, the two fresh source reviews, the historical records review, the preceding frozen-package report and the signing banner report are carried under `evidence/doors/appeals-2026-10-13/`, the carried fourth read records its second and third reads as SAFE on maker 4976's round-15 and round-16 texts; those two reports are saved under the session directory and not carried, and maker 4976's 14 reports, rounds 1 to 13, under `evidence/makers/appeals-2026-10-13/`. The landing message carries every ruling it cites with its line and every refusal in its door's own words.

## 2026-10-16 — founder rulings 294–313, separate records unit

The twenty dated founder choices enter as an operative records unit with the exact checksum-copy identity table, two complete scoped preparation reports, their README and a fresh independent package/banner report. The second preparation checker is a distinct replacement actor. The root-authored banner is inserted unchanged; the record supplies no own prior authority.

No implementation, runtime qualification or acceptance result is claimed. Floor and prototype artifacts still owe reviewed public carry before dependent public claims; the dated session basis, full gate, CI and independent records review govern landing.

## 2026-10-17 — ruling 314, separate records unit

The founder's dated choice records exactly two additional checksum-line conversions in the complete operative identity table. This records unit carries the exact ruling, one complete exact-text review, its README and the separately supplied independent package/banner signing report. The root banner is carried without rewording. The two identified original report bodies are not converted in this unit.

The basis is the founder's instruction of 2026-10-17 and prior ruling 298 through the existing ceremony; ruling 314 is not its own prior authority. Dependent implementation must use the landed ruling and complete fresh review. No implementation, runtime qualification or acceptance result is claimed; the full gate, CI, records review and normal landing remain required.

## 2026-10-17 — PR341 prospective correction with current assessment

Reviewed head `6944956c11975fa8fae1ca14912a7e83b21ff864` and squash
`316f4013ca924e6531c4961816d7bb7729e930c2` share tree
`84fd56b0e1d593c2abcd7dfc192ce4bb240a777d`. Git's retained squash parse
contains only the coauthor after a blank separated the basis/session.
The old object remains formally defective; no retrospective compliance follows.

The new incident and current assessment use primary records and their own
stated scopes. Historical5303/5304 originals stay unchanged outside this tree;
this candidate does not rely on their signatures or claim their retrieval.
Actual5348 preparation failed125/child1 at the public guard before record writes.
No guard exception, old-report formatting conversion or retry is supplied.

Ordinary basis: standing19/89, with rule38 and the existing ceremony.
R314 remains unchanged; its dependent conversions remain unapplied here.
Independent review, public guards, full gate/CI and actual trailers remain owed.

## 2026-10-28 — product landing: the landing engine: a single tool that reads one manifest for each unit and writes each landing text from what it measured (LANDING-ENGINE, ruling 278; register entry 37, no migration)

LANDING-ENGINE lands as a merged state: main at this landing's base merged with `claude/landing-engine-5143` at `fd3414ace` (70 commits over `35ce008d8`; 17 files, +5,767 −1 over `35ce008d8`). The landing engine, whose package docstring opens: "One tool, driven by a per-unit TOML manifest (`tools/landing/manifests/<unit>.toml`), performs each check of the eight bespoke landing windows except those its catalogue map marks generated away or dropped, generates each sentence of the five landing texts that its own measurements determine, carries the evidence in two lanes (ruling 279) with the home path of the account redacted (ruling 287), splits records pull requests so that each stays below the cap of the CI door (ruling 290), and drives a landing to its gate. Its own code runs no `git commit`, no `git push` and no pull-request merge (a `merge` unit's merge is `--no-commit`, then quit; a `merge-tree` unit's is `git merge-tree --write-tree`, then `git read-tree`): the hand merges." Its commands are `check`, `dry`, `run`, `gate` and `records`, and each refusal it makes is one line opening "REFUSE: ", while a command line that argparse cannot parse is refused by argparse's own usage message. Its catalogue map, tools/landing/CATALOGUE_MAP.md, traces each check of the windows' catalogue to where the engine does it: for a check the engine performs, it names the test that tampers a fixture so that the check must refuse where one exists, and says why where none does; for a check generated away or dropped, it gives the reason. Its witnesses are one hermetic test module, packages/spine/tests/test_landing_engine.py. None: the unit adds its own test module and moves no existing checker.

Basis: founder 2026-10-14 · ruling 278 (exchange/RULINGS_2026-10-14.md:7): this unit is the landing engine itself: one program that reads a manifest for each unit and writes every landing text from what it measured · on ruling 13's three conditions (exchange/RULINGS_2026-09-12.md:262): the oracle's verdict in the gate's capture and in CI, a checker that built none of it signed: door 6587's report, `DOOR-ENGINE-banner-r7-6587.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-ENGINE-banner-r7-6587.md`, the checker the Landing-Basis rests on; the final maker's, `M-LANDING-ENGINE-engine-r18-6586-report.md`, the claim that door read; and a generated README.md in evidence/doors/landing-engine-2026-10-28/ and in evidence/makers/landing-engine-2026-10-28/. The records lane (ruling 279) carries 23 reports, 11 door and 12 maker or investigator, of the unit's other 67, in 2 pull requests after this one, each split under the hand's 550,000-byte threshold under ruling 290 (the CI door's cap is 800,000): part 1, 19 files (9 door, 10 maker or investigator); part 2, 4 files (2 door, 2 maker or investigator). Each carried file is the hand's saved bytes, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. No carried record contains the home path of the account. Not carried: `DOOR-ENGINE-precheck-r3-6401.md`, `DOOR-ENGINE-precheck-c5c-6419.md`, `DOOR-ENGINE-bypass-r3-6405.md`, `INV-LANDING-ENGINE-5141.md`, `M-LANDING-ENGINE-5143-report.md`, `M-LANDING-ENGINE-5143-round2-report.md`, `M-LANDING-ENGINE-5143-round3-report.md`, `M-LANDING-ENGINE-5143-round4-report.md`, `DOOR-ENGINE-code-5146.md`, `DOOR-ENGINE-code-r2-5146.md`, `DOOR-ENGINE-code-r3-5146.md`, `DOOR-ENGINE-package-5147.md`, `DOOR-ENGINE-package-r2-5147.md`, `DOOR-ENGINE-package-r3-5147.md`, `INV-ENGINE-REVERSAL-5165.md`, `M-ENGINE-REVERSAL-5166-preparation.md`, `REVIEW-ENGINE-REVERSAL-5165-static.md`, `REVIEW-ENGINE-REVERSAL-5168-static.md`, `M-LANDING-ENGINE-5143-round5-report.md`, `M-LANDING-ENGINE-cure-6328-report.md`, `M-LANDING-ENGINE-cure-r2-6336-report.md`, `M-LANDING-ENGINE-cure-r3-6346-report.md`, `M-LANDING-ENGINE-cure-r4-6418-report.md`, `M-LANDING-ENGINE-engine-r4-6439-report.md`, `DOOR-ENGINE-ordinary-6332.md`, `DOOR-ENGINE-bypass-6333.md`, `DOOR-ENGINE-ordinary-r2-6342.md`, `DOOR-ENGINE-bypass-r2-6343.md`, `DOOR-ENGINE-ordinary-r3-6404.md`, `DOOR-ENGINE-ordinary-r4-6455.md`, `DOOR-ENGINE-bypass-r4-6456.md`, `DOOR-ENGINE-precheck-r4-6450.md`, `M-LANDING-ENGINE-engine-r5-6470-report.md`, `DOOR-ENGINE-precheck-r5-6476.md`, `M-LANDING-ENGINE-engine-r6-6481-report.md`, `M-LANDING-ENGINE-engine-r7-6504-report.md`, `DOOR-ENGINE-precheck-r10-6524.md`, `DOOR-ENGINE-disclosure-6533.md`, `DOOR-ENGINE-disclosure-r2-6544.md`, `INV-ENGINE-queue-6321.md`, `INV-ENGINE-ceremony-speed-6407.md`, `INV-ENGINE-ceremony-prep-6459.md`, `INV-ENGINE-train-6508.md` and `DOOR-ENGINE-disclosure-r3-6556.md`, each named in the landing message with the hand's reason. The landing message carries every ruling it cites with its line, and quotes in its door's own words every refusal it carries that holds a `**B<n>.` heading; `DOOR-ENGINE-precheck-c5c-6419.md`, `DOOR-ENGINE-bypass-r3-6405.md`, `DOOR-ENGINE-code-5146.md`, `DOOR-ENGINE-code-r2-5146.md`, `DOOR-ENGINE-code-r3-5146.md`, `DOOR-ENGINE-package-5147.md`, `DOOR-ENGINE-package-r2-5147.md`, `DOOR-ENGINE-ordinary-6332.md`, `DOOR-ENGINE-bypass-6333.md`, `DOOR-ENGINE-ordinary-r2-6342.md`, `DOOR-ENGINE-bypass-r2-6343.md`, `DOOR-ENGINE-ordinary-r4-6455.md` and `DOOR-ENGINE-precheck-r5-6476.md`, not carried, end REFUSED and are not quoted.

## 2026-10-28 — product landing: the living loop's quiet beat is held at every campus minute (LIVING-LOOP-CLOCK, ruling 123; register entry 38, no migration)

LIVING-LOOP-CLOCK lands as a merged state: main at this landing's base merged with `claude/living-loop-clock-prep-6563` at `4eb5a151b` (3 commits over `7d9185ace`; 4 files, +241 −3 over `7d9185ace`). A test cure for the living loop's expired-apology test. Its quiet-hours leg used to write a fixed window that cannot hold the last minute of the campus day, so the leg failed whenever it ran in that minute; it now writes a window computed around the present campus moment by one helper, `_quiet_window_covering`, and the fixture and the helper read the campus timezone from one constant, `CAMPUS_TZ`. A database-free witness, `QuietWindowHoldsAtEveryCampusMinute`, asks the product's own channel planner whether the helper's window holds a routine notice half a minute before midnight in daylight time and in standard time, and on both sides of the repeated autumn hour. The named replay binds the test module's bytes, so the stranger-source contract, tools/stranger_sources.json, moves the one digest it keeps for that module, and the checker-change register gains one entry for that move. The stranger-source contract moves the digest it keeps for packages/spine/tests/test_living_loop.py to the new bytes, and every other field of the contract stays as it was; that test module gains one helper and one database-free test class, and its quiet-hours leg takes the helper's window; no existing assertion is edited, removed or loosened.

Basis: founder 2026-09-30 · ruling 123 (exchange/RULINGS_2026-09-30.md:15): moving the digest the source contract keeps for a lawfully changed file counts as a change to an instrument; the hand may make that move once an ordinary door has signed the new bytes, another door has answered in writing that it binds nothing unread and weakens no check, the other conditions the ruling sets being met as well · on ruling 13's three conditions (exchange/RULINGS_2026-09-12.md:262): the oracle's verdict in the gate's capture and in CI, a checker that built none of it signed: door 6588's report, `DOOR-LIVING-LOOP-CLOCK-banner-6588.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-LIVING-LOOP-CLOCK-banner-6588.md`, the checker the Landing-Basis rests on; the final maker's, `M-LIVING-LOOP-CLOCK-prep-6563-report.md`, the claim that door read; and a generated README.md in evidence/doors/living-loop-clock-2026-10-28/ and in evidence/makers/living-loop-clock-2026-10-28/. The records lane (ruling 279) carries 3 reports, 1 door and 2 maker or investigator, of the unit's other 5, in 1 pull request after this one, each split under the hand's 400,000-byte threshold under ruling 290 (the CI door's cap is 800,000): part 1, 3 files (1 door, 2 maker or investigator). Each carried file is the hand's saved bytes, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. 3 carried records had the account's home path replaced by `<HOME>` at carry (5 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256. Not carried: `DOOR-LIVING-LOOP-CLOCK-precheck-r2-6518.md` and `DOOR-LIVING-LOOP-CLOCK-bypass-r2-6521.md`, each named in the landing message with the hand's reason. The landing message carries every ruling it cites with its line and every refusal in its door's own words.

## 2026-10-29 — product landing: a native model refusal reaches triage priority before its pass ends (K1-NATIVE-REFUSAL, ruling 64; register entry 39, migration 0133)

K1-NATIVE-REFUSAL lands as a merged state: main at this landing's base merged with `claude/k1-prep-6591` at `6a6ca565e` (9 commits over `7d9185ace`; 10 files, +1,112 −128 over `7d9185ace`). A native refusal by the model now reaches triage while its pass is still running. The Anthropic provider reads the provider's own stop reason after the stream completes and, when that reason is a refusal, returns a typed abstention whose cause is a refusal instead of off-contract empty text; a refusal written as model text stays rejected. The understanding pipeline seals that step at once and engages the card's triage without waiting for a sibling step still on the wire. A new migration re-states the triage-signals view so that its refused flag also reads such a step: a staged abstention whose cause is a refusal and whose actor is the very model run it names, on one of the pipeline's steps. The migration lint admits that one view re-statement by a new key, and the database apply harness gains a live probe of the re-stated view. An end-to-end witness drives the production provider factory against a loopback fake that sends the documented refusal, runs the pipeline on a real database, and reads the card's triage signals from a second connection while a sibling step is held on the wire, with every budget that could resolve that sibling set beyond the reads. The migration lint's table of admitted weakening shapes gains one key, for the new migration's view re-statement, under a comment naming what is re-stated and what is unchanged; the database apply harness gains one live probe of the re-stated view, called once beside the older view's block; the checker-change register gains the unit's one entry, byte for byte as its doors read it in draft, except its heading's number, written in the provisional form whose number the generated landing note replaces, its heading's date, the day the entry was written into the branch, and the one sentence under the heading that names them, re-worded to say that both are filled in.

Basis: founder 2026-09-24 · ruling 64 (exchange/RULINGS_2026-09-24.md:78): the hand may put a change to a checker or another instrument into the repository itself, provided a door of a different vantage has compared, check by check, what governed the changed bytes before and what governs them after, and found nothing weakened or bypassed, the change has its entry in the register of checker changes, it can be reverted, and the founder reads it afterwards in his digest · on ruling 13's three conditions (exchange/RULINGS_2026-09-12.md:262): the oracle's verdict in the gate's capture and in CI, a checker that built none of it signed: door 7000's report, `DOOR-K1-NATIVE-REFUSAL-banner-r2-7000.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-K1-NATIVE-REFUSAL-banner-r2-7000.md`, the checker the Landing-Basis rests on; the final maker's, `M-K1-NATIVE-REFUSAL-prep-r2-6599-report.md`, the claim that door read; and a generated README.md in evidence/doors/k1-native-refusal-2026-10-29/ and in evidence/makers/k1-native-refusal-2026-10-29/. The records lane (ruling 279) carries 5 reports, 3 door and 2 maker or investigator, of the unit's other 14, in 1 pull request after this one, each split under the hand's 400,000-byte threshold under ruling 290 (the CI door's cap is 800,000): part 1, 5 files (3 door, 2 maker or investigator). Each carried file is the hand's saved bytes, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. 1 carried record had the account's home path replaced by `<HOME>` at carry (2 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256. Not carried: `M-K1-NATIVE-REFUSAL-6415-report.md`, `M-K1-NATIVE-REFUSAL-r2-6429-report.md`, `DOOR-K1-NATIVE-REFUSAL-precheck-6423.md`, `DOOR-K1-NATIVE-REFUSAL-ordinary-6424.md`, `DOOR-K1-NATIVE-REFUSAL-bypass-6425.md`, `DOOR-K1-NATIVE-REFUSAL-ordinary-r2-6431.md`, `DOOR-K1-NATIVE-REFUSAL-bypass-r2-6432.md`, `DOOR-K1-NATIVE-REFUSAL-precheck-r3-6434.md` and `DOOR-K1-NATIVE-REFUSAL-ordinary-r3-6435.md`, each named in the landing message with the hand's reason. The landing message carries every ruling it cites with its line, and quotes in its door's own words every refusal it carries that holds a `**B<n>.` heading; `DOOR-K1-NATIVE-REFUSAL-ordinary-6424.md` and `DOOR-K1-NATIVE-REFUSAL-ordinary-r2-6431.md`, not carried, end REFUSED and are not quoted.

## 2026-11-03 — product landing: the landing engine's generated texts are in its own words, their counts name what they count, and every commit message it writes passes the person-data guard (LANDING-FOLLOWUP-1, ruling 64; register entry 40, no migration)

LANDING-FOLLOWUP-1 lands as a merged state: main at this landing's base merged with `claude/engine-followup-prep-7021` at `9ab2ec2fb` (33 commits over `964299d78`; 11 files, +1,419 −178 over `964299d78`). The landing engine's generated texts change their fixed words. The records message's opening and its correction paragraph, the code message's reversal paragraph, the code basis statement, the gloss of the home-path token, the redaction sentence, the header over a copied report, the verdict cell's fallback and the README lines are re-worded into the engine's own words, and a corpus witness renders the templates through the engine's own measure and screens them. The records lane's basis statement keeps the words it had. The counts of reports say what they count: the reports the hand saved and the manifest names as of the landing commit, a report written after that commit, such as the CI door's review of the pull request, being left out and said to be. The log entry says that its law list holds the rulings the message's own words cite, and a ruling named only inside a quoted heading is not listed. A copied report that ends REFUSED is retold by its heading and last line, or quoted by its blocking headings, whatever its writer's kind: one that is not a door's has its own line after the doors list and its own block in the banner. A blocking heading in the CI door's form is quoted too, its words before their full stop crossing one line break at most. A decision's id must be an advisory id, a capital A or R and a number with no leading zero, on every route, checked before the decision's route reads its report. The code message and each records message pass the tree's person-data guard before they are written. The gate sees an oracle run by an interpreter whose basename contains python. One records file over the hand's threshold is let through, and under the CI door's cap it is not called the remainder. The message's label for what a unit does not do, the log entry's label for the checker moves, and the banner's labels for what the unit is, what it does not do, its checker moves, its merge note and what does not change say that the hand's words follow. New tamper witnesses make refusals fire that the engine's catalogue listed without one, and the catalogue names them. Only the engine's own test module moves, packages/spine/tests/test_landing_engine.py: the assertions on the re-worded sentences assert the new words, element for element, and tests are added; the checker-change register gains the unit's one entry, appended after the other side's whole register, with its heading's number in the provisional form that the generated landing note numbers.

Basis: founder 2026-09-24 · ruling 64 (exchange/RULINGS_2026-09-24.md:78): a change to one of the hand's instruments may reach the repository once a door that did not make it has set the checks that governed the changed bytes before beside those that govern them after and found none weakened or bypassed, with the change entered in the register of checker changes, revertible, and read afterwards by the founder in his digest · on ruling 13's three conditions (exchange/RULINGS_2026-09-12.md:262): the oracle's verdict in the gate's capture and in CI, a checker that built none of it signed: door 7055's report, `DOOR-LANDING-FOLLOWUP-1-banner-r5-7055.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-LANDING-FOLLOWUP-1-banner-r5-7055.md`, the checker the Landing-Basis rests on; the final maker's, `M-LANDING-FOLLOWUP-1-prep-7021-report.md`, the claim that door read; and a generated README.md in evidence/doors/landing-followup-1-2026-11-03/ and in evidence/makers/landing-followup-1-2026-11-03/. The records lane (ruling 279) carries 10 reports, 7 door and 3 maker or investigator, of the unit's other 12, in 2 pull requests after this one, each split under the hand's 400,000-byte threshold under ruling 290 (the CI door's cap is 800,000): part 1, 8 files (5 door, 3 maker or investigator); part 2, 2 files (2 door, 0 maker or investigator). Each carried file is the hand's saved bytes, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. No carried record contains the home path of the account. Not carried: `DOOR-LANDING-FOLLOWUP-1-precheck-r2-7002.md` and `DOOR-LANDING-FOLLOWUP-1-precheck-r3-7012.md`, each named in the landing message with the hand's reason. The landing message carries every ruling it cites with its line and every refusal in its door's own words.

## 2026-11-03 — records landing: the landing engine's generated texts are in its own words, their counts name what they count, and every commit message it writes passes the person-data guard, the records lane, part 1 of 2 (LANDING-FOLLOWUP-1, ruling 279)

8 reports on LANDING-FOLLOWUP-1, after its code landing, in evidence/doors/landing-followup-1-2026-11-03/ and evidence/makers/landing-followup-1-2026-11-03/, and a generated README-records-1.md in each of them; No carried record contains the home path of the account.

Its basis: founder 2026-10-14 · ruling 279 (exchange/RULINGS_2026-10-14.md:9): the code pull request takes two reports, and every other report follows in a records pull request · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the suite green, a checker that wrote none of it signs at this pull request, and this basis in the commit.

## 2026-11-03 — records landing: the landing engine's generated texts are in its own words, their counts name what they count, and every commit message it writes passes the person-data guard, the records lane, part 2 of 2 (LANDING-FOLLOWUP-1, ruling 279)

2 reports on LANDING-FOLLOWUP-1, after its code landing, in evidence/doors/landing-followup-1-2026-11-03/, and a generated README-records-2.md in each of them; No carried record contains the home path of the account.

Its basis: founder 2026-10-14 · ruling 279 (exchange/RULINGS_2026-10-14.md:9): the code pull request takes two reports, and every other report follows in a records pull request · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the suite green, a checker that wrote none of it signs at this pull request, and this basis in the commit.

## 2026-11-03 — product landing: ten decisions the founder took in one sitting, written down as numbered rulings in a new file of their own (RULINGS-RECORD-A42, ruling 275; no migration)

RULINGS-RECORD-A42 lands as a merged state: main at this landing's base merged with `claude/rra42-prep-7077` at `a15b2f029` (3 commits over `029dfb7f1`; 2 files, +521 −0 over `029dfb7f1`). One new file (exchange/RULINGS_2026-10-29.md:1) sets down ten decisions the founder took in one sitting, one numbered heading for each, when he answered three sets of questions the orchestrator put to him. Between them they settle which credential the CI door uses, testing against the live model, run only when someone opts in and kept under guard, a monthly spending limit on each of the two keys, the pace at which the agent fleet works and how it says it has stopped, the screen's rule on paths and the narrowly drawn structural rules it may gain at the orchestrator's hand, how a held reviewer report can still reach the record with its failing spans replaced and the replacement disclosed, which model the orchestrator runs on, four decisions a substitute made, now ratified, a page where the words members read wait for him to seat them, and four lasting delegations of authority to the orchestrator. After the ten rulings the file lists what stays reserved to the founder, says what the record does not decide, and gives the record's status. It names one earlier ruling as narrowly overruled by two of the ten, each for a single purpose, and says that ruling otherwise stands.

Its basis: founder 2026-10-13 · ruling 275 (exchange/RULINGS_2026-10-13.md:49): a file of rulings goes to the repository by itself, in a separate landing resting on what he decided and when, and only after that may another unit cite what it holds; a later choice of his, of the sixteenth of October, makes that path a standing one for every later file of rulings, and this landing follows it for the file that sets down his later choices · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 7088's report, `DOOR-RULINGS-RECORD-A42-banner-r2-7088.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-RULINGS-RECORD-A42-banner-r2-7088.md`, the checker the Landing-Basis rests on; the final maker's, `M-RULINGS-RECORD-A42-prep-r2-7084-report.md`, the claim that door read; and a generated README.md in evidence/doors/rulings-record-a42-2026-11-03/ and in evidence/makers/rulings-record-a42-2026-11-03/. The records lane (ruling 279) carries 8 reports, 5 door and 3 maker or investigator, of the 12 other reports the hand saved and this manifest names as of this commit, in 1 pull request after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 8 files (5 door, 3 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. 2 carried records had the account's home directory written as `<HOME>` at carry (5 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256. Not carried: `M-RULINGS-RECORD-A42-7017-report.md`, `DOOR-RULINGS-RECORD-A42-precheck-7020.md`, `DOOR-RULINGS-RECORD-A42-precheck-r2-7037.md` and `DOOR-RULINGS-RECORD-A42-precheck-r2-7052.md`, each named in the landing message with the hand's reason. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); it quotes in its writer's own words each carried report's refusal that holds a `**B<n>.` or `**B<n> — <words>.` heading, `DOOR-RULINGS-RECORD-A42-ordinary-7024.md` and `DOOR-RULINGS-RECORD-A42-banner-7083.md`; `DOOR-RULINGS-RECORD-A42-precheck-r2-7037.md`, not carried, ends REFUSED and is not quoted.

## 2026-11-03 — records landing: ten decisions the founder took in one sitting, written down as numbered rulings in a new file of their own, the records lane, part 1 of 1 (RULINGS-RECORD-A42, ruling 279)

8 reports on RULINGS-RECORD-A42, after its code landing, in evidence/doors/rulings-record-a42-2026-11-03/ and evidence/makers/rulings-record-a42-2026-11-03/, and a generated README-records-1.md in each of them; 2 carried records had the account's home directory written as `<HOME>` at carry (5 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256.

Its basis: founder 2026-10-14 · ruling 279 (exchange/RULINGS_2026-10-14.md:9): the code pull request takes two reports, and every other report follows in a records pull request · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the suite green, a checker that wrote none of it signs at this pull request, and this basis in the commit.

## 2026-11-03 — product landing: a texted distress card ends only under a named operator's record of the attempt to reach its sender, and a web report whose page never showed that it rendered keeps an owner until the card ends (EM-1-J6, ruling 126; register entry 41, no migration)

EM-1-J6 lands as a merged state: main at this landing's base merged with `claude/em1-j6-prep-7023` at `a5e8894db` (18 commits over `7d9185ace`; 18 files, +5,048 −60 over `7d9185ace`). A card raised by a text holding a danger word can now reach its end. When every report on an `engaged` card arrived by text, an operator logs under their own name, through a new console route, the steps they took to try to reach the sender, described in their words. The act seals each such entry, and the first one changes the card's overlay state from `engaged` to `contact_attempted`; the confirm step already in place then closes the card as before. The act records a person's statement of their own attempt, and never a send, a reach or a render by the machine. A web card raised in distress, when the browser never reported back that it showed the card's guidance, now has an owner and an end. After a provisional two minutes, registered as `PS-108` in `exchange/PROVISIONAL_SETTINGS.md`, a new pass of the governed handoff's sweep picks such a card up, a bounded number per beat, as a manual obligation and alerts the campus's on-call contact where one is set; the operator's logged attempt then works on that card exactly as on a texted one, while a card under two minutes old is turned away with the time it becomes eligible. When a named human has claimed such an obligation and lets the cadence pass with no further attempt, an escalation task opens. The console's holds page lets the seated operator record the attempt and shows the clock's value, which the holds read serves. The human-act census, the console panel sentences' witness, journey one's witness of member reports and its digest in the stranger-source contract, the published export format's notes and the checker-change register follow the change, and the overlay release witness module gains end-to-end witnesses of both acts. Eight of those witnesses, each following a claimed owner's clock, wait on the database clock while the cadence passes. Run one after another, they kept the CI run's shard that holds the module past its time limit, so a test-only change on the branch's prep stage has the eight wait together, each in its own thread on its own isolated campus, and every assertion, wait condition, bound and message stays as it was. The checker moves, in the hand's words: The human-act census in `packages/spine/tests/test_human_act_actor.py` admits the one new sealed human act, the recorded contact attempt, beside the confirmation; journey one's witness of member reports gains the distress bullet, and the stranger-source contract re-binds that file to its new digest; the SMS distress witness's leg that asserted no send now asserts a positive control on the same campus; the console holds witness re-pins its sentence for an `engaged` card, which the operator's own attempt can now move; the console panel sentences' witness keeps the holds page exempt, with a longer reason naming the sentences the founder seated; the checker-change register gains the unit's four entries under one provisional number, with dated notes that record the stack's rebuild and its cures; the engine numbers the entry at the merge.

Its basis: founder 2026-09-30 · ruling 126 (exchange/RULINGS_2026-09-30.md:37): a card raised by a text holding a danger word may close once a specific operator logs, under that operator's name, the steps taken to try to reach the sender; the existing confirm step then runs unchanged · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 7102's report, `DOOR-EM-1-J6-banner-r3-7102.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-EM-1-J6-banner-r3-7102.md`, the checker the Landing-Basis rests on; the final maker's, `M-EM-1-J6-prep-r4-7089-report.md`, the claim that door read; and a generated README.md in evidence/doors/em-1-j6-2026-11-03/ and in evidence/makers/em-1-j6-2026-11-03/. The records lane (ruling 279) carries 14 reports, 7 door and 7 maker or investigator, of the 35 other reports the hand saved and this manifest names as of this commit, in 2 pull requests after this one, each part under the hand's 650,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 9 files (5 door, 4 maker or investigator); part 2, 5 files (2 door, 3 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. 5 carried records had the account's home directory written as `<HOME>` at carry (17 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256. Not carried: `DOOR-EM-1-J6-em1-ordinary-6344.md`, `DOOR-EM-1-J6-em1-bypass-6345.md`, `M-EM-1-J6-em1-r2-6400-report.md`, `DOOR-EM-1-J6-em1-precheck-r2-6408.md`, `DOOR-EM-1-J6-em1-precheck-r2-6437.md`, `DOOR-EM-1-J6-em1-ordinary-r2-6441.md`, `M-EM-1-J6-j6-6452-report.md`, `DOOR-EM-1-J6-j6-precheck-6467.md`, `M-EM-1-J6-j6-r2-6474-report.md`, `DOOR-EM-1-J6-j6-ordinary-r2-6487.md`, `DOOR-EM-1-J6-j6-bypass-r2-6488.md`, `M-EM-1-J6-j6-r3-6491-report.md`, `DOOR-EM-1-J6-j6-precheck-r3-6494.md`, `DOOR-EM-1-J6-j6-ordinary-r3-6498.md`, `DOOR-EM-1-J6-j6-bypass-r3-6499.md`, `DOOR-EM-1-J6-cure-precheck-r2-6575.md`, `DOOR-EM-1-J6-cure-ordinary-r2-6580.md`, `DOOR-EM-1-J6-cure-bypass-r2-6581.md`, `INV-EM-1-J6-wait-7072-report.md`, `DOOR-EM-1-J6-wait-ordinary-7081.md` and `DOOR-EM-1-J6-wait-bypass-7082.md`, each named in the landing message with the hand's reason. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); it quotes in its writer's own words each carried report's refusal that holds a `**B<n>.` or `**B<n> — <words>.` heading, `DOOR-EM-1-J6-cure-precheck-6568.md` and `DOOR-EM-1-J6-banner-7059.md`; `DOOR-EM-1-J6-em1-precheck-r2-6408.md`, `DOOR-EM-1-J6-j6-precheck-6467.md`, `DOOR-EM-1-J6-j6-ordinary-r2-6487.md`, `DOOR-EM-1-J6-cure-ordinary-r2-6580.md` and `DOOR-EM-1-J6-cure-bypass-r2-6581.md`, not carried, end REFUSED and are not quoted.

## 2026-11-03 — records landing: a texted distress card ends only under a named operator's record of the attempt to reach its sender, and a web report whose page never showed that it rendered keeps an owner until the card ends, the records lane, part 1 of 2 (EM-1-J6, ruling 279)

9 reports on EM-1-J6, after its code landing, in evidence/doors/em-1-j6-2026-11-03/ and evidence/makers/em-1-j6-2026-11-03/, and a generated README-records-1.md in each of them; 4 carried records had the account's home directory written as `<HOME>` at carry (13 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256.

Its basis: founder 2026-10-14 · ruling 279 (exchange/RULINGS_2026-10-14.md:9): the code pull request takes two reports, and every other report follows in a records pull request · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the suite green, a checker that wrote none of it signs at this pull request, and this basis in the commit.

## 2026-11-03 — records landing: a texted distress card ends only under a named operator's record of the attempt to reach its sender, and a web report whose page never showed that it rendered keeps an owner until the card ends, the records lane, part 2 of 2 (EM-1-J6, ruling 279)

5 reports on EM-1-J6, after its code landing, in evidence/doors/em-1-j6-2026-11-03/ and evidence/makers/em-1-j6-2026-11-03/, and a generated README-records-2.md in each of them; 1 carried record had the account's home directory written as `<HOME>` at carry (4 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256.

Its basis: founder 2026-10-14 · ruling 279 (exchange/RULINGS_2026-10-14.md:9): the code pull request takes two reports, and every other report follows in a records pull request · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the suite green, a checker that wrote none of it signs at this pull request, and this basis in the commit.

## 2026-11-04 — product landing: the report page says its guidance was recorded only when the server confirms the render, and a confirmation that fails or outlasts its bound ends in failure words and a retry (WEB-CURE, unattended; register entry 42, no migration)

WEB-CURE lands as a merged state: main at this landing's base merged with `claude/webcure-prep-7138` at `5b7ede38b` (8 commits over `7d9185ace`; 6 files, +1,168 −16 over `7d9185ace`). When a member's report shows the emergency guidance, the report page now confirms that render with the server and handles every way the confirmation can fail. At this unit's base the page sent the confirmation and never looked at the answer, so a failed request escaped as an unhandled rejection, and one such escape turned a full web test run red, and the page said the redirect was a recorded step whatever had happened. The page now treats a rejected request, an answer that is not a success, a body it cannot read and an acknowledgment that does not confirm the seal as one failed state, and nothing escapes. The sentence that calls the redirect a recorded step shows only once a seal is confirmed. Where the admission returned a receipt, which it does for the fictional campus, a status region says that the guidance was recorded, or, on failure, that it could not be confirmed, with a retry button, each under a mark that the words are a draft. Each attempt, the first or a retry, waits at most a provisional bound, `SEAL_WAIT_MS = 10000` registered as `PS-107` under `exchange/PROVISIONAL_SETTINGS.md`, for its headers and its body; when the bound elapses the attempt is aborted and ends in the same failed state. The page's witness file gains end-to-end witnesses of the contained failure, of repeated failed retries, of an acknowledgment that does not confirm, and of the bound, and two of its counts of the seal's post now wait for the post they count; the accessibility census's teardown and its admitted case follow the change, and the register of checker changes gains the unit's entry. The checker moves, in the hand's words: `web/src/ReportPage.test.tsx` gains a witness that a failing seal reaches no unhandled rejection and claims no record, witnesses of repeated failed retries and of an acknowledgment that does not confirm, and the bound's witnesses (a seal that never answers, headers without a body, a retry's own bound, no live bound after a settled attempt, no abort at unmount); its helper hands each request's options to the seal's stub, one expectation now expects the request to carry an abort signal, and two of its counts of the seal's post wait for the post they count; `web/src/a11y.test.tsx` cleans up before it restores its stubs; its stub answers the seal with a confirming acknowledgment, its admitted case waits for its one seal call, and its queued case checks that no seal is posted; the register of checker changes gains this unit's entry, whose number the engine writes when the unit is merged.

Its basis: unattended · the founder's ruling that orders this cure among the protections is a lettered ruling kept in his own campaign record, while the engine admits a founder basis only from a numbered ruling's heading in a rulings file · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 7144's report, `DOOR-WEB-CURE-banner-r2-7144.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-WEB-CURE-banner-r2-7144.md`, the checker the Landing-Basis rests on; the final maker's, `M-WEB-CURE-prep-r3-7138-report.md`, the claim that door read; and a generated README.md in evidence/doors/web-cure-2026-11-04/ and in evidence/makers/web-cure-2026-11-04/. The records lane (ruling 279) carries 12 reports, 6 door and 6 maker or investigator, of the 22 other reports the hand saved and this manifest names as of this commit, in 2 pull requests after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 8 files (4 door, 4 maker or investigator); part 2, 4 files (2 door, 2 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. 4 carried records had the account's home directory written as `<HOME>` at carry (10 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256. Not carried: `M-WEB-CURE-seal-6447-report.md`, `DOOR-WEB-CURE-seal-precheck-6457.md`, `DOOR-WEB-CURE-seal-precheck-r2-6475.md`, `DOOR-WEB-CURE-seal-ordinary-r2-6478.md`, `DOOR-WEB-CURE-seal-bypass-r2-6479.md`, `M-WEB-CURE-cure-6526-report.md`, `DOOR-WEB-CURE-cure-precheck-6540.md`, `DOOR-WEB-CURE-cure-precheck-r2-6573.md`, `DOOR-WEB-CURE-cure-precheck-r4-6594.md` and `DOOR-WEB-CURE-cure-ordinary-r2-6576.md`, each named in the landing message with the hand's reason. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); it quotes in its writer's own words each carried report's refusal that holds a `**B<n>.` or `**B<n> — <words>.` heading, `DOOR-WEB-CURE-cure-ordinary-6567.md`, `DOOR-WEB-CURE-cure-bypass-r2-6577.md` and `DOOR-WEB-CURE-banner-7134.md`; `DOOR-WEB-CURE-cure-ordinary-r2-6576.md`, not carried, ends REFUSED and is not quoted.

## 2026-11-04 — product landing: the landing engine reads a save that marks withheld spans by its header and checks that header against its row, guards the records log entry before writing it, and refuses a held report that shares a copied row's file name (LANDING-FOLLOWUP-2, ruling 64; register entry 43, no migration)

LANDING-FOLLOWUP-2 lands as a merged state: main at this landing's base merged with `claude/efu2-prep-7125` at `e4e718aea` (25 commits over `39432d8cf`; 8 files, +1,181 −27 over `39432d8cf`). The records log entry passes the tree's guard, the attribution address set aside, before it is appended to the log; a hit refuses with a kind, never a value, and the log is left as it was. The engine reads a save that marks withheld spans, the form a separate save tool writes, by its two header lines and an empty third line. It compares the header's writer, its role and its number, with the kind and the agent the file's name and heading give, and refuses a save filed under another writer, naming the file only. It keeps the header's count of withheld spans and the digest of the writer's original report. A header not matched whole, a count that is not the number of markers, a marker under no header and a marker outside its fixed form, its count in ASCII digits only, each refuse, naming the file only. Marker shapes are counted after the text's format characters are removed and NFKC is applied, so a look-alike written with a format character inside its words or with compatibility forms refuses too. Where a save stands among the reports, its README row gives its count and its writer's digest as its header states them, and the README's head and its sentence on saves say so; the substitution sentence stands beside the redaction sentence at each of its sites over the same population, says what each save's header states, and says that the engine never compares a save with its original; and the banner says once what a marker is when a heading it quotes holds one, decided before the heading's cut. The input check refuses, before any text is generated and naming the file only, a copied row named twice and a held report that shares a copied row's file name. New witnesses make each of these refusals and sentences fire, and the catalogue map names them. The checker moves, in the hand's words: Of the checkers, only the engine's test module changes, packages/spine/tests/test_landing_engine.py, where tests are added and made stronger and no test is dropped or skipped; the register of checker changes takes this unit's single entry at its end, after every earlier line, and its heading holds a provisional number, kept as written, while the landing note the merge appends after the entry numbers it.

Its basis: founder 2026-09-24 · ruling 64 (exchange/RULINGS_2026-09-24.md:78): the hand may alter one of its own instruments once a door other than the alteration's maker has set the old checks on those bytes beside the new ones and found no check weakened and none bypassed; the register of checker changes records the alteration, it can be undone, and the founder later sees it among what he reviews · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 7149's report, `DOOR-LANDING-FOLLOWUP-2-banner-r3-7149.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-LANDING-FOLLOWUP-2-banner-r3-7149.md`, the checker the Landing-Basis rests on; the final maker's, `M-LANDING-FOLLOWUP-2-prep-r4-7125-report.md`, the claim that door read; and a generated README.md in evidence/doors/landing-followup-2-2026-11-04/ and in evidence/makers/landing-followup-2-2026-11-04/. The records lane (ruling 279) carries 15 reports, 8 door and 7 maker or investigator, of the 19 other reports the hand saved and this manifest names as of this commit, in 2 pull requests after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 7 files (4 door, 3 maker or investigator); part 2, 8 files (4 door, 4 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. No carried record contains the home path of the account. Not carried: `DOOR-LANDING-FOLLOWUP-2-precheck-7016.md`, `DOOR-LANDING-FOLLOWUP-2-precheck-r2-7035.md`, `M-LANDING-FOLLOWUP-2-r3-7045-report.md` and `DOOR-LANDING-FOLLOWUP-2-precheck-r3-7058.md`, each named in the landing message with the hand's reason. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); it quotes in its writer's own words each carried report's refusal that holds a `**B<n>.` or `**B<n> — <words>.` heading, `DOOR-LANDING-FOLLOWUP-2-ordinary-7018.md`, `DOOR-LANDING-FOLLOWUP-2-ordinary-r2-7041.md`, `DOOR-LANDING-FOLLOWUP-2-banner-7097.md` and `DOOR-LANDING-FOLLOWUP-2-banner-r2-7123.md`.

## 2026-11-04 — product landing: a new end-to-end test takes the opener on an accessible entrance from a web report to the resolved state through routes and worker beats, with a console close and a seat's recorded weakening, and the published verifier judges its export (AC-1-ENTRANCE, ruling 76; no migration)

AC-1-ENTRANCE lands as a merged state: main at this landing's base merged with `claude/ac1-prep-7133` at `143fc1e0d` (8 commits over `7d9185ace`; 3 files, +1,214 −1 over `7d9185ace`). A new test module, `packages/spine/tests/test_ac1_entrance_opener.py`, walks one story in a fresh tenant of the seeded campus, after a fixture seeds one audience member and two login roles, through the product's own routes and the real worker beat, on a stub model and a fake wire. A member reports the Aspen west door opener by web. A beat routes the card on the entrance leaf to its seeded seat and drafts one notice. The signed-in seat approves the notice, a beat sends it, and the seat ends it, which is what moves the protect axis. The seat assigns, acknowledges and closes the work order with the cause done by the console's close route, answers the card's open clocks, and attests verification, which the product accepts only as the recorded weakening of the leaf's class. One beat with the local test authority ends the card at `resolved`, `verified_resolved` and `protect_complete`. The published verifier, in its own process with the certificate authority and the head pinned, judges the route's export, and the test reads the story's acts in order from that verified chain, each act but the route with its actor. Three instruments hold the walk to its road. The story reads on a login role that holds only reads on two schemas, and the test shows the database refusing it a write, before and after a switch to read-write and a bid for the superuser's role, and again when the story ends. Each beat's chain report is compared whole, and the tenant's checkpoint rows are read before the ending beat and after it. An `ast` check over the file holds its imports and attributes to closed lists, refuses dynamic lookup and the names of the relayed close and of anchoring, and fixes the places where the machine connection and any new connection may stand. The unit also gives `ARCHITECTURE_MAP.md` the module's row and moves its counted line, as `tools/archmap.py` writes them, and adds this manifest.

Its basis: founder 2026-09-24 · ruling 76 (exchange/RULINGS_2026-09-24.md:573): of the two lawful stories on the seeded campus, the accessible-entrance opener is the one that walks the skeleton; this module walks that story as far as the product reaches at these bytes, the hand chose to build it, and the ruling names no module · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 7151's report, `DOOR-AC-1-ENTRANCE-banner-7151.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-AC-1-ENTRANCE-banner-7151.md`, the checker the Landing-Basis rests on; the final maker's, `M-AC-1-prep-r2-7133-report.md`, the claim that door read; and a generated README.md in evidence/doors/ac-1-entrance-2026-11-04/ and in evidence/makers/ac-1-entrance-2026-11-04/. The records lane (ruling 279) carries 3 reports, 1 door and 2 maker or investigator, of the 15 other reports the hand saved and this manifest names as of this commit, in 1 pull request after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 3 files (1 door, 2 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. 2 carried records had the account's home directory written as `<HOME>` at carry (9 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256. No carried report is a save with withheld spans. Not carried: `M-AC-1-ENTRANCE-6839-report.md`, `DOOR-AC-1-ENTRANCE-precheck-6844.md`, `DOOR-AC-1-ENTRANCE-ordinary-6851.md`, `DOOR-AC-1-ENTRANCE-bypass-6852.md`, `M-AC-1-ENTRANCE-r2-6862-report.md`, `DOOR-AC-1-ENTRANCE-precheck-r2-6876.md`, `DOOR-AC-1-ENTRANCE-precheck-r3-6892.md`, `DOOR-AC-1-ENTRANCE-ordinary-r3-6897.md`, `DOOR-AC-1-ENTRANCE-bypass-r3-6898.md`, `M-AC-1-ENTRANCE-r4-6905-report.md`, `DOOR-AC-1-ENTRANCE-precheck-r4-6908.md` and `DOOR-AC-1-ENTRANCE-bypass-r4-6916.md`, each named in the landing message with the hand's reason. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); no carried report ends REFUSED; `DOOR-AC-1-ENTRANCE-ordinary-6851.md`, `DOOR-AC-1-ENTRANCE-bypass-6852.md`, `DOOR-AC-1-ENTRANCE-ordinary-r3-6897.md` and `DOOR-AC-1-ENTRANCE-bypass-r3-6898.md`, not carried, end REFUSED and are not quoted.

## 2026-11-04 — product landing: a new end-to-end test walks journey one's failure path where the model declines a report: the card waits for a named human, and a stranger verifies the export (J1-AMBIGUITY, ruling 99; no migration)

J1-AMBIGUITY lands as a merged state: main at this landing's base merged with `claude/j1-cure-7159` at `e28bde6df` (13 commits over `7d9185ace`; 3 files, +1,083 −1 over `7d9185ace`). A new test module, `packages/spine/tests/test_journey_1_failure_ambiguity.py`, walks one story, after a fixture seeds its campus, through the routes the product serves and the real worker beat, on a stub model. A member reports by web. The stub declines step U3 with the cause `low_confidence`, and the card parks in `triage_review` with nothing routed or drafted. A signed-in seat sees it on the queue. A ratify with no session is refused and a body naming the human is refused, and around each of those two refusals the test compares the base tables and sequences outside the system catalogs, before and after. The witnessed seat's ratify moves the card, the next beat routes it and drafts a notice, and the verifier as published, in its own process with the certificate authority and the head pinned, verifies the route's export. From that verified export the test reads, in order, the report, the machine's declination, the seat's `claim.ratified`, the route and the draft. It pins whole the staged and the verified payloads of the ratification, the declination and the conclusion, and the output U3 sealed. It scans for the stub's exact sentence, which must be absent from the card's staged events and from the export, and, among those base tables, stand only in `spine.ai_prose`, its erasable home. The unit also gives `ARCHITECTURE_MAP.md` the module's row, as `tools/archmap.py` writes it, and adds this manifest.

Its basis: founder 2026-09-24 · ruling 99 (exchange/RULINGS_2026-09-24.md:1471): the essential journeys are to be walked end to end, failure paths included, and such a run finishes in something a stranger can check with the published verifier; this module is one such walk, chosen by the hand, and the ruling names no module · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 7171's report, `DOOR-J1-AMBIGUITY-banner-r2-7171.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-J1-AMBIGUITY-banner-r2-7171.md`, the checker the Landing-Basis rests on; the final maker's, `M-J1-cure-7159-report.md`, the claim that door read; and a generated README.md in evidence/doors/j1-ambiguity-2026-11-04/ and in evidence/makers/j1-ambiguity-2026-11-04/. The records lane (ruling 279) carries 17 reports, 10 door and 7 maker or investigator, of the 22 other reports the hand saved and this manifest names as of this commit, in 2 pull requests after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 10 files (6 door, 4 maker or investigator); part 2, 7 files (4 door, 3 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. 2 carried records had the account's home directory written as `<HOME>` at carry (6 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256. No carried report is a save with withheld spans. Not carried: `M-J1-AMBIGUITY-witness-6806-report.md`, `DOOR-J1-AMBIGUITY-witness-precheck-6814.md`, `DOOR-J1-AMBIGUITY-witness-precheck-r2-6825.md`, `DOOR-J1-AMBIGUITY-witness-ordinary-r2-6826.md` and `DOOR-J1-AMBIGUITY-witness-bypass-r2-6827.md`, each named in the landing message with the hand's reason. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); it quotes in its writer's own words each carried report's refusal that holds a `**B<n>.` or `**B<n> — <words>.` heading, `DOOR-J1-AMBIGUITY-cure-bypass-6956.md`, `DOOR-J1-AMBIGUITY-cure-bypass-r2-6976.md` and `DOOR-J1-AMBIGUITY-banner-7156.md`; `DOOR-J1-AMBIGUITY-witness-precheck-6814.md`, not carried, ends REFUSED and is not quoted.

## 2026-11-04 — product landing: a rehearsal walks a hand-off nobody acknowledges past its own ack clock in real time, through the page, the redirect and the named answers (J2-UNAVAILABLE, unattended; no migration)

J2-UNAVAILABLE lands as a merged state: main at this landing's base merged with `claude/j2-cure-7169` at `33c14eecc` (10 commits over `7d9185ace`; 3 files, +1,339 −1 over `7d9185ace`). One new test module rehearses, through the real routes and the worker's beat, the arm that journey two's own rehearsal leaves out: a hand-off nobody acknowledges. A report is routed to a desk, a named dispatcher hands it to a seat on the smallest clock the assign route takes, and nobody answers. The module waits on the database's own clock until the assignment's deadline has passed; the next beat opens one ack task, the page lane's count shows one page, and that task's own page row is read whole. The dispatcher then redirects the hand-off with a reason, the named human who takes it acknowledges, a night desk answers the ack clock and the dispatcher answers the routed clock, each under a session older than the latest sign-in, and each answer's record names the session that gave it. The module also holds eight records of that walk, the two escalation page rows and six staged or folded payloads, by exact values, by raw-text forms and by one scan for the resident identifiers its fixtures and the member-contacts table name; its docstring says what stays outside that claim. The architecture map gains the module's row and its count, and this manifest comes with them. The fresh doors read the module at the head they signed; a landing prep then changed one comment line in it, the fold's citation, from line numbers to the file and its function, and a cure then re-worded its docstring and comments, so that its privacy paragraph says only what its scan reads and its other sentences hold in any landing order. With every docstring stripped, the module's syntax tree, positions included, is equal to the one they read. The module's red-first list was measured over the base's product bytes and stays true as that. The landing prep ran the whole list again, its thirty-five sabotages and its one fixture change, each for one run, over this unit merged into a tree later than the base, which this prep's report names: all thirty-six went red, each at the same line of the module as when it was first measured. That measure holds of that tree, and it says nothing of a later one. The cure changed no executable line and ran no sabotage again. The checker moves, in the hand's words: None: the unit adds one witness module, the map's row for it and this manifest, changes no existing test, gate or checker, and adds no register entry.

Its basis: unattended · the founder's directives this witness was built under are lettered rulings kept in his own campaign record, while the engine admits a founder basis only from a numbered ruling's heading in a rulings file · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 7177's report, `DOOR-J2-UNAVAILABLE-banner-r2-7177.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-J2-UNAVAILABLE-banner-r2-7177.md`, the checker the Landing-Basis rests on; the final maker's, `M-J2-cure-7169-report.md`, the claim that door read; and a generated README.md in evidence/doors/j2-unavailable-2026-11-04/ and in evidence/makers/j2-unavailable-2026-11-04/. The records lane (ruling 279) carries 7 reports, 4 door and 3 maker or investigator, of the 26 other reports the hand saved and this manifest names as of this commit, in 1 pull request after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 7 files (4 door, 3 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. 3 carried records had the account's home directory written as `<HOME>` at carry (7 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256. No carried report is a save with withheld spans. Not carried: `M-J2-UNAVAILABLE-6807-report.md`, `M-J2-UNAVAILABLE-r2-6836-report.md`, `DOOR-J2-UNAVAILABLE-precheck-r2-6848.md`, `DOOR-J2-UNAVAILABLE-bypass-r2-6858.md`, `M-J2-UNAVAILABLE-r3-6859-report.md`, `DOOR-J2-UNAVAILABLE-precheck-r3-6874.md`, `DOOR-J2-UNAVAILABLE-ordinary-r3-6878.md`, `DOOR-J2-UNAVAILABLE-bypass-r3-6879.md`, `DOOR-J2-UNAVAILABLE-precheck-r4-6895.md`, `DOOR-J2-UNAVAILABLE-precheck-r4-6910.md`, `DOOR-J2-UNAVAILABLE-ordinary-r4-6917.md`, `DOOR-J2-UNAVAILABLE-bypass-r4-6918.md`, `M-J2-UNAVAILABLE-r5-6922-report.md`, `DOOR-J2-UNAVAILABLE-precheck-r5-6930.md`, `DOOR-J2-UNAVAILABLE-ordinary-r5-6931.md`, `DOOR-J2-UNAVAILABLE-ordinary-r5-6941.md`, `DOOR-J2-UNAVAILABLE-bypass-r5-6942.md`, `M-J2-UNAVAILABLE-r6-6947-report.md` and `DOOR-J2-UNAVAILABLE-ordinary-r6-6980.md`, each named in the landing message with the hand's reason. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); it quotes in its writer's own words each carried report's refusal that holds a `**B<n>.` or `**B<n> — <words>.` heading, `DOOR-J2-UNAVAILABLE-banner-7162.md`; `DOOR-J2-UNAVAILABLE-bypass-r2-6858.md`, `DOOR-J2-UNAVAILABLE-ordinary-r3-6878.md`, `DOOR-J2-UNAVAILABLE-bypass-r3-6879.md`, `DOOR-J2-UNAVAILABLE-precheck-r4-6895.md`, `DOOR-J2-UNAVAILABLE-ordinary-r4-6917.md`, `DOOR-J2-UNAVAILABLE-bypass-r4-6918.md`, `DOOR-J2-UNAVAILABLE-ordinary-r5-6931.md`, `DOOR-J2-UNAVAILABLE-ordinary-r5-6941.md` and `DOOR-J2-UNAVAILABLE-bypass-r5-6942.md`, not carried, end REFUSED and are not quoted.

## 2026-11-05 — product landing: the founder's seating of the twenty-five sentences for members that his review page listed, and by this ruling of no other, written down as one more numbered ruling at the end of the record of his choices of the twenty-ninth of October (RULINGS-RECORD-SEATING, ruling 275; no migration)

RULINGS-RECORD-SEATING lands as a merged state: main at this landing's base merged with `claude/seating-prep-7229` at `7c582b89e` (3 commits over `8d58c293a`; 2 files, +386 −0 over `8d58c293a`). One section is added at the end of the rulings record of the founder's choices of the twenty-ninth of October, as one more numbered ruling after the ten already there. It records that he seated, on the private review page one of those ten set up, each sentence meant for members that the page listed, and its table gives each sentence byte for byte with the place in the code it is meant for and how he seated it: as drafted, with the orchestrator's revision, or in his own words. The section limits his seating to the wording at those places, keeps any decision on real use for him, and confines what the file's earlier sections say of the record and of its ten decisions to those ten. Its one reviewed commit was made again by cherry-pick on the unit's base, the commit its branch stands over, with its message and the record's bytes as the doors read them; a landing prep then added this manifest, and a later prep changed this manifest and nothing else. A precheck read the commit before this manifest's last change and ended REFUSED by its red rule on one row, in a test module that reads neither of this unit's paths, and that module's blobs are equal on the base and on that commit. On runs beyond its rule, that row alone read red at high load on the base in three runs of eight and on that commit in five of eight; at low load it read red on the base in none of eight and on that commit in one of eight, and the module read green whole on that commit. The cause is not established: this is consistent with a child that cannot start and print inside its budget on a loaded host and does not prove it. The hand read no defect shown. A signing door also read that commit's package and ended REFUSED, and the title and the statement were re-worded after it; the engine quotes that report where it stands.

Its basis: founder 2026-10-13 · ruling 275 (exchange/RULINGS_2026-10-13.md:49): a file of rulings goes to the repository by itself, in a separate landing resting on what he decided and when, and only after that may another unit cite what it holds; a later choice of his, of the sixteenth of October, makes that path a standing one for every later file of rulings, and this landing follows it for the section that records his seating of the twenty-five sentences for members that his review page listed, a section that seats no sentence outside its table, added at the end of the file of his choices of the twenty-ninth of October · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 7230's report, `DOOR-RULINGS-RECORD-SEATING-banner-r2-7230.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-RULINGS-RECORD-SEATING-banner-r2-7230.md`, the checker the Landing-Basis rests on; the final maker's, `M-RULINGS-RECORD-SEATING-prep-r2-7229-report.md`, the claim that door read; and a generated README.md in evidence/doors/rulings-record-seating-2026-11-05/ and in evidence/makers/rulings-record-seating-2026-11-05/. The records lane (ruling 279) carries 2 reports, 2 door and 0 maker or investigator, of the 7 other reports the hand saved and this manifest names as of this commit, in 1 pull request after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 2 files (2 door, 0 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. No carried record contains the home path of the account. No carried report is a save with withheld spans. Not carried: `M-RULINGS-RECORD-SEATING-7071-report.md`, `DOOR-RULINGS-RECORD-SEATING-precheck-7080.md`, `DOOR-RULINGS-RECORD-SEATING-ordinary-7093.md`, `DOOR-RULINGS-RECORD-SEATING-bypass-7094.md` and `M-RULINGS-RECORD-SEATING-prep-7196-report.md`, each named in the landing message with the hand's reason. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); it quotes in its writer's own words each carried report's refusal that holds a `**B<n>.` or `**B<n> — <words>.` heading, `DOOR-RULINGS-RECORD-SEATING-precheck-r2-7205.md` and `DOOR-RULINGS-RECORD-SEATING-banner-7220.md`.

## 2026-11-05 — product landing: the member pages the web app serves show every emergency number as a tap-to-call link, and the standing safety header stands in the page's first bytes (FD1-RECUT, unattended; register entry 44, no migration)

FD1-RECUT lands as a merged state: main at this landing's base merged with `claude/fd1-prep-7226` at `f2428e2a6` (10 commits over `8d58c293a`; 19 files, +2,231 −175 over `8d58c293a`). The served page `web/index.html` now holds the standing safety header before any script runs: `<header id="standing-safety">` comes first in the body, with its `tel:911` and `tel:555-0199` links and a link to the help page, and the root block holds a served help that the app's first render replaces. So a member with scripts off, or whose bundle never loads, still reads both numbers and the help, and can tap them. In the app, the standing line, the help page, the report page's sending, failed and queued banners and its deflection show each emergency number as a tap-to-call link. The app's line becomes a frame that draws the line only where no standing header is on the page. When the app's navigation from the header's help link does not open the help, a status in the header says so. On the report page a reply that raises the guidance keeps it raised, each completed send moves focus to the status, or on a deflection to its heading, a send while one is in flight is ignored, and leaving the page aborts the request without reading that as a failure. The failed banner stops saying the report was not received, since the server may have committed it. The receipt link stops drawing the page's draft mark, so a member page the app serves shows that mark once, in the header. The floor checker reads the source page and a fresh build, the web witnesses walk the served page and the app's listed member states, and the register of checker changes gains the unit's entry. The checker moves, in the hand's words: `packages/spine/tests/test_member_surface_floor.py` pins `web/index.html` and `web/src/main.tsx` by their bytes, requires the root route and the failure page to render the frame and the served header to hold both numbers, refuses a source that branches on the build mode through `import.meta.env` or `process.env.NODE_ENV`, and gains a test that builds the page into a fresh temporary directory and reads the header and the root block from the build; `web/src/a11y.test.tsx` gains W-TEL (an emergency number outside a matching tel: link, on the served page, the routes and the listed report-page states) and W-MARK (one page mark on each of those surfaces, inside a header); MB-1's four page-mark tests now count the header's mark, and one failure-path test becomes the replacement its comment names. By `git diff -U0`, five added lines hold an `it(` call and three removed lines do: W1 and W1b re-titled, that failure-path test replaced, and two calls new, each inside a loop over the surfaces, so the module goes from twenty-one such calls to twenty-three; `web/src/ReportPage.test.tsx`'s contest test looks for the page mark in the banner, with its count of one unchanged; six `web/src/FrontDoor.*` files are added: five witness files and one fixture they share; `web/vitest.config.ts` stops reading environment files and the project's style configuration and moves its cache, and `web/.gitignore` ignores that cache; the register of checker changes gains this unit's entry, whose number the engine writes when the unit is merged.

Its basis: unattended · the founder's rulings that keep this unit among the protections and in the first track are lettered rulings kept in his own campaign record, while the engine admits a founder basis only from a numbered ruling's heading in a rulings file · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 7241's report, `DOOR-FD1-RECUT-banner-r3-7241.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-FD1-RECUT-banner-r3-7241.md`, the checker the Landing-Basis rests on; the final maker's, `M-FD1-RECUT-prep-r3-7235-report.md`, the claim that door read; and a generated README.md in evidence/doors/fd1-recut-2026-11-05/ and in evidence/makers/fd1-recut-2026-11-05/. The records lane (ruling 279) carries 10 reports, 6 door and 4 maker or investigator, of the 12 other reports the hand saved and this manifest names as of this commit, in 2 pull requests after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 7 files (4 door, 3 maker or investigator); part 2, 3 files (2 door, 1 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. 2 carried records had the account's home directory written as `<HOME>` at carry (6 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256. No carried report is a save with withheld spans. Not carried: `DOOR-FD1-RECUT-precheck-r2-7067.md` and `INV-FD1-RECUT-establish-7623.md`, each named in the landing message with the hand's reason. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); it quotes in its writer's own words each carried report's refusal that holds a `**B<n>.` or `**B<n> — <words>.` heading, `DOOR-FD1-RECUT-precheck-r3-7202.md`, `DOOR-FD1-RECUT-banner-7214.md` and `DOOR-FD1-RECUT-banner-r2-7232.md`.

## 2026-11-10 — product landing: a text made only of reserved words is held and paged, two grave stem lists join the tripwire, and journey one's words are re-bound (GS1-EM2, ruling 127; register entry 45, no migration)

GS1-EM2 lands as a merged state: main at this landing's base merged with `claude/gs1-prep-7225` at `b097408f0` (19 commits over `8d58c293a`; 13 files, +2,587 −41 over `8d58c293a`). A text made of nothing but reserved words, or one in which either short reserved word stands as its own word, now brings the hold, with a page, as a danger word does. The rule is `reserved_word_hit` in `packages/spine/intake/tripwire.py`, sealed under its own `reserved_word` key and its own version label, on texts only. `intake._verdicts` reads the two verdicts for a text: `intake_report`'s hold and sealed record read it directly, and the lane, the burst carve-out, the quarantine's lane and the SMS reply read it through `intake.engages`. The tripwire lexicon gains two stem lists, self-harm and sexual violence, at a new lexicon version, and the space inside each multi-word term of the lexicon's earlier lists now matches any run of whitespace. Those words now take the path a danger word takes through the tripwire, and the register entry's Ceiling line says what that does at an un-anchored appeal. Journey one's docstring corrects its sentence on the reserved words, in words only, and the stranger-source contract moves that one file's digest. A new witness in `test_overlay_release.py` follows a text of one reserved word to its end by a named human's own attempt, and `test_intake.py` and `test_sms_inbound.py` gain the witnesses of the two lists, the whitespace match and the reserved-word rule. The architecture map gains the new symbols, and the register of checker changes gains the unit's entry. The checker moves, in the hand's words: `tools/stranger_sources.json` moves one digest, journey one's, and the register entry lists each condition of re-binding that instrument; `packages/spine/tests/test_intake.py` gains the two lists' witnesses and a group that takes every multi-word term of the earlier lists across three kinds of whitespace; `packages/spine/tests/test_sms_inbound.py` gains the reserved-word rule's witnesses, and `packages/spine/tests/test_overlay_release.py` gains W-RW-END; the bypass door's written answer names one check as weaker in its reach, the lawful end of a held card with no report, and the register entry's Ceiling line states that widening; the register of checker changes gains this unit's entry, whose number the engine writes when the unit is merged.

Its basis: founder 2026-09-30 · ruling 127 (exchange/RULINGS_2026-09-30.md:43): on a text, a message that is one reserved word, or one where either short reserved word stands as its own word, takes the hold and the page; that ruling names neither a text of more than one longer reserved word with no other word, which this unit also holds and pages, nor the whitespace match this unit also seats; the two grave stem lists this unit seats have a ruling of their own, which the law list names · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 8000's report, `DOOR-GS1-EM2-banner-r5-8000.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-GS1-EM2-banner-r5-8000.md`, the checker the Landing-Basis rests on; the final maker's, `M-GS1-EM2-prep-r5-7296-report.md`, the claim that door read; and a generated README.md in evidence/doors/gs1-em2-2026-11-10/ and in evidence/makers/gs1-em2-2026-11-10/. The records lane (ruling 279) carries 17 reports, 11 door and 6 maker or investigator, of the 22 other reports the hand saved and this manifest names as of this commit, in 2 pull requests after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 8 files (6 door, 2 maker or investigator); part 2, 9 files (5 door, 4 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. No carried record contains the home path of the account. No carried report is a save with withheld spans. Not carried: `DOOR-GS1-EM2-texts-r3-7234.md`, `M-GS1-EM2-7113-report.md`, `DOOR-GS1-EM2-ordinary-7147.md`, `DOOR-GS1-EM2-ordinary-r2-7178.md` and `DOOR-CI-367-libration-door.md`, each named in the landing message with the hand's reason. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); it quotes in its writer's own words each carried report's refusal that holds a `**B<n>.` or `**B<n> — <words>.` heading, `DOOR-GS1-EM2-bypass-7148.md`, `DOOR-GS1-EM2-bypass-r2-7179.md`, `DOOR-GS1-EM2-banner-7243.md`, `DOOR-GS1-EM2-banner-r3-7275.md` and `DOOR-GS1-EM2-banner-r4-7292.md`; `DOOR-GS1-EM2-texts-r3-7234.md` and `DOOR-GS1-EM2-ordinary-7147.md`, not carried, end REFUSED and are not quoted.

## 2026-11-10 — product landing: the landing engine's ledger check gives the copy it runs the ledger's test module in a git index of its own, so that module reads the copied tree (LEDGER-FORM, ruling 64; register entry 46, no migration)

LEDGER-FORM lands as a merged state: main at this landing's base merged with `claude/ledger-form-cure-7269` at `8bf496e1c` (5 commits over `2f2f1ef9f`; 5 files, +367 −4 over `2f2f1ef9f`). The engine's ledger check runs the ledger's own test module in a temporary copy of the merged tree: the files the clone's index names, less the walled names. That copy had no git index, so the module's own listing of the tracked files failed there, and its fail-closed rules refused every landing that staged the ledger. Now the copy gets an index of its own, after the copy loop and before the module runs: a git init and a forced add of everything copied, the force so that no ignore rule narrows the list. The copy loop, the wall and the module are unchanged. Two new tests in the engine's test module witness the check, and the catalogue map's row for it names them. The checker moves, in the hand's words: The one checker this unit edits is the engine's own test module: it gains two tests, their fixture helper and a stand-in module, it loses no test and marks none to skip, and its path is packages/spine/tests/test_landing_engine.py; the register of checker changes takes this unit's single entry at its end, after every earlier line, and its heading holds a provisional number, kept as written, while the landing note the merge appends after the entry numbers it.

Its basis: founder 2026-09-24 · ruling 64 (exchange/RULINGS_2026-09-24.md:78): an instrument the hand uses may be altered by the hand once a door other than its maker has compared the earlier checks with the altered ones and found none of those checks weakened or left open to bypass; the alteration is logged as a checker change in the hand's register, can be reversed, and reaches the founder in his later review · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 8024's report, `DOOR-LEDGER-FORM-banner-r2-8024.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-LEDGER-FORM-banner-r2-8024.md`, the checker the Landing-Basis rests on; the final maker's, `M-LEDGER-FORM-cut-8018-report.md`, the claim that door read; and a generated README.md in evidence/doors/ledger-form-2026-11-10/ and in evidence/makers/ledger-form-2026-11-10/. The records lane (ruling 279) carries the other 9 reports the hand saved and this manifest names as of this commit, 5 door and 4 maker or investigator, in 1 pull request after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 9 files (5 door, 4 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. 5 carried records had the account's home directory written as `<HOME>` at carry (9 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256. No carried report is a save with withheld spans. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); it quotes in its writer's own words each carried report's refusal that holds a `**B<n>.` or `**B<n> — <words>.` heading, `DOOR-LEDGER-FORM-precheck-7262.md` and `DOOR-LEDGER-FORM-banner-7295.md`.

## 2026-11-10 — product landing: a row deferred by the founder's word to a named later phase can be recorded by the capability ledger's test, and the ledger takes dated corrections and one split row (WP0-RECUT, ruling 283; register entry 47, no migration)

WP0-RECUT lands as a merged state: main at this landing's base merged with `claude/wp0-prep-7238` at `fa213860c` (23 commits over `5d5786a19`; 6 files, +416 −20 over `5d5786a19`). The capability ledger's test gains one form for a row the founder has put off to a named later phase, `DEFERRED→phase` in the ledger's words. The test admits it only on a row its pin `FOUNDER_DEFERRED` names, with the phase the pin names and evidence naming the record the pin names. The pin is empty, so the test refuses that state on every row and this landing defers none. The ledger's state vocabulary gains a dated bullet for that form, and its counts block gains `state DEFERRED: 0`. Row `G-A14-b` splits: the new row `G-A14-b2` takes its automated half and reads RED, and its id joins the ledger's id file. Rows, that one among them, gain dated passages after the words they already held. Row `G-A14-d` is corrected by one dated passage. The register of checker changes gains the unit's entry. The added words also cite two rulings of the sixteenth of October whose headings the engine does not read as rulings, so they stand outside the generated list of the law, and the manifest's header comment names them. The checker moves, in the hand's words: `packages/spine/tests/test_capability_ledger.py` gains the deferral rule, its empty pin, the counts line, one honest fixture row and eleven `LIES` entries the rule refuses by name, and the register entry says the one line it changes; `tools/stranger_sources.json` moves one digest, that test file's, and the register entry lists each condition of re-binding that instrument; `exchange/CAPABILITY_LEDGER_IDS.txt` gains the split row's id; the register of checker changes gains this unit's entry, whose number the engine writes when the unit is merged.

Its basis: founder 2026-10-14 · ruling 283 (exchange/RULINGS_2026-10-14.md:21): Phase 1 counts as met only where each ledger row is GREEN or he has put it off, by his own word, to a later phase he names; this unit gives the ledger's test one form that can hold such a word, and puts off no row; the ruling names no test rule, no pin and no form in the ledger, and those are the hand's means · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 8055's report, `DOOR-WP0-RECUT-banner-r2-8055.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-WP0-RECUT-banner-r2-8055.md`, the checker the Landing-Basis rests on; the final maker's, `M-WP0-RECUT-prep-r3-8050-report.md`, the claim that door read; and a generated README.md in evidence/doors/wp0-recut-2026-11-10/ and in evidence/makers/wp0-recut-2026-11-10/. The records lane (ruling 279) carries the other 8 reports the hand saved and this manifest names as of this commit, 5 door and 3 maker or investigator, in 2 pull requests after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 6 files (5 door, 1 maker or investigator); part 2, 2 files (0 door, 2 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. 2 carried records had the account's home directory written as `<HOME>` at carry (3 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256. No carried report is a save with withheld spans. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); it quotes in its writer's own words each carried report's refusal that holds a `**B<n>.` or `**B<n> — <words>.` heading, `DOOR-WP0-RECUT-precheck-7137.md`, `DOOR-WP0-RECUT-precheck-r2-7176.md` and `DOOR-WP0-RECUT-precheck-r3-7193.md`.

## 2026-11-10 — product landing: a bare appeal card reaches an end when a named human's attempt is written down, the seat confirms, and the seat takes its own exit (BARE-APPEAL-END, unattended; register entry 48, no migration)

BARE-APPEAL-END lands as a merged state: main at this landing's base merged with `claude/bae-prep-8041` at `3a0ef8e54` (20 commits over `d8cb12a7d`; 12 files, +1,216 −36 over `d8cb12a7d`). `packages/spine/triage/release.py` lets a signed-in seat record a named human's own attempt to reach the person on a third kind of card, which its `bare_appeal` names. An unreachable person's card stays live until a named human confirms. `packages/spine/appeal.py`'s `_same_words` passes an un-anchored hit over a card that holds no live overlay. The row's sentence is marked as a draft. The checker moves, in the hand's words: `packages/spine/tests/test_overlay_release.py` gains a class of witnesses for this card, and `web/src/console/Holds.test.tsx` gains rows for its sentence; the register entry lists the base's legs whose meaning moved with no byte changed; the register of checker changes gains this unit's entry, whose number the engine writes when the unit is merged.

Its basis: unattended · the founder's word this unit's act rests on is a lettered ruling kept in his own campaign record, while the engine admits a founder basis only from a numbered ruling's heading in a rulings file · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 8074's report, `DOOR-BARE-APPEAL-END-banner-8074.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-BARE-APPEAL-END-banner-8074.md`, the checker the Landing-Basis rests on; the final maker's, `M-BARE-APPEAL-END-prep-8041-report.md`, the claim that door read; and a generated README.md in evidence/doors/bare-appeal-end-2026-11-10/ and in evidence/makers/bare-appeal-end-2026-11-10/. The records lane (ruling 279) carries 13 reports, 7 door and 6 maker or investigator, of the 15 other reports the hand saved and this manifest names as of this commit, in 2 pull requests after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 11 files (7 door, 4 maker or investigator); part 2, 2 files (0 door, 2 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. 2 carried records had the account's home directory written as `<HOME>` at carry (4 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256. No carried report is a save with withheld spans. Not carried: `M-BARE-APPEAL-END-7158-report.md` and `DOOR-BARE-APPEAL-END-bypass-r2-7219.md`, each named in the landing message with the hand's reason. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); it quotes in its writer's own words each carried report's refusal that holds a `**B<n>.` or `**B<n> — <words>.` heading, `DOOR-BARE-APPEAL-END-precheck-7199.md` and `DOOR-BARE-APPEAL-END-ordinary-r2-7218.md`; `DOOR-BARE-APPEAL-END-bypass-r3-7247.md` ends REFUSED with no `**B<n>.` or `**B<n> — <words>.` heading, retold by heading and last line.

## 2026-11-10 — product landing: the T3 trail moves into the repository, chained and append-only, and check 6 refuses, within its ceilings, a governed change with no row (T3-TRAIL-LEDGER, unattended; register entry 49, no migration)

T3-TRAIL-LEDGER lands as a merged state: main at this landing's base merged with `claude/t3-prep-7249` at `59337b088` (46 commits over `2f2f1ef9f`; 9 files, +1,825 −48 over `2f2f1ef9f`). `exchange/T3_TRAIL.md` is the T3 trail, a header and rows each chained by its hash to the row before, and `evals/t3_trail.py` is its verifier, standard library only. `evals/check_landing.py` gains check 6: the trail's bytes at the base must be a byte-exact prefix of its bytes at the head, the trail may not be deleted, the chain must verify at the head, and a range whose diff touches a governed path must add at least one row. `run()` also refuses, before any check runs, a range whose tree at either end lists one path twice. The register entry names the governed set, who can cause each refusal and the ceilings all of this stands within. The rows end at the thirty-second, so an act after that row's is not among them. The checker moves, in the hand's words: `evals/check_landing.py` gains check 6, the refusal of a tree that lists one path twice, and `--ignore-submodules=none` on each of its `git diff` calls; `evals/t3_trail.py` and `packages/spine/tests/test_t3_trail.py` are new, and `packages/spine/tests/test_check_landing.py` gains the class `TheTrailCheck`, with the other changes to that file named in the register entry; the comment above the `checker` job in `.github/workflows/door.yml` counts the trail's verifier among the modules the checker executes; the register of checker changes gains this unit's entry, whose number the engine writes when the unit is merged.

Its basis: unattended · the founder's choice of this trail's home and design is a lettered ruling kept in his own campaign record, while the engine admits a founder basis only from a numbered ruling's heading in a rulings file · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 8091's report, `DOOR-T3-TRAIL-LEDGER-banner-r3-8091.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-T3-TRAIL-LEDGER-banner-r3-8091.md`, the checker the Landing-Basis rests on; the final maker's, `M-T3-TRAIL-LEDGER-prep-r6-8053-report.md`, the claim that door read; and a generated README.md in evidence/doors/t3-trail-ledger-2026-11-10/ and in evidence/makers/t3-trail-ledger-2026-11-10/. The records lane (ruling 279) carries 16 reports, 9 door and 7 maker or investigator, of the 39 other reports the hand saved and this manifest names as of this commit, in 3 pull requests after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 5 files (4 door, 1 maker or investigator); part 2, 6 files (3 door, 3 maker or investigator); part 3, 5 files (2 door, 3 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. 1 carried record had the account's home directory written as `<HOME>` at carry (4 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256. No carried report is a save with withheld spans. Not carried: `M-T3-TRAIL-LEDGER-7026-report.md`, `M-T3-TRAIL-LEDGER-r2-7031-report.md`, `DOOR-T3-TRAIL-LEDGER-precheck-r2-7034.md`, `DOOR-T3-TRAIL-LEDGER-bypass-r2-7040.md`, `M-T3-TRAIL-LEDGER-r3-7044-report.md`, `DOOR-T3-TRAIL-LEDGER-precheck-r3-7054.md`, `DOOR-T3-TRAIL-LEDGER-ordinary-r3-7064.md`, `DOOR-T3-TRAIL-LEDGER-bypass-r3-7065.md`, `DOOR-T3-TRAIL-LEDGER-precheck-r4-7092.md`, `M-T3-TRAIL-LEDGER-r5-7114-report.md`, `DOOR-T3-TRAIL-LEDGER-precheck-r5-7127.md`, `DOOR-T3-TRAIL-LEDGER-bypass-r5-7142.md`, `M-T3-TRAIL-LEDGER-r6-7145-report.md`, `DOOR-T3-TRAIL-LEDGER-precheck-r6-7153.md`, `DOOR-T3-TRAIL-LEDGER-ordinary-r6-7164.md`, `M-T3-TRAIL-LEDGER-r7-7173-report.md`, `DOOR-T3-TRAIL-LEDGER-precheck-r7-7181.md`, `DOOR-T3-TRAIL-LEDGER-ordinary-r7-7185.md`, `M-T3-TRAIL-LEDGER-r8-7206-report.md`, `M-T3-TRAIL-LEDGER-r8-7210-report.md`, `DOOR-T3-TRAIL-LEDGER-precheck-r8-7215.md`, `DOOR-T3-TRAIL-LEDGER-ordinary-r8-7221.md` and `DOOR-CI-370-libration-door.md`, each named in the landing message with the hand's reason. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); it quotes in its writer's own words each carried report's refusal that holds a `**B<n>.` or `**B<n> — <words>.` heading, `DOOR-T3-TRAIL-LEDGER-ordinary-r2-7039.md`, `DOOR-T3-TRAIL-LEDGER-ordinary-r4-7098.md`, `DOOR-T3-TRAIL-LEDGER-ordinary-r5-7141.md`, `DOOR-T3-TRAIL-LEDGER-bypass-r6-7165.md` and `DOOR-T3-TRAIL-LEDGER-banner-7266.md`; `DOOR-T3-TRAIL-LEDGER-ordinary-r3-7064.md`, `DOOR-T3-TRAIL-LEDGER-bypass-r5-7142.md`, `DOOR-T3-TRAIL-LEDGER-ordinary-r6-7164.md` and `DOOR-T3-TRAIL-LEDGER-ordinary-r7-7185.md`, not carried, end REFUSED and are not quoted.

## 2026-11-10 — product landing: a page reaches the named on-call seat of a fictional campus through a wire the organ is given, and it holds under either send-freeze switch (PG-1-RECUT, unattended; register entry 50, migration 0134)

PG-1-RECUT lands as a merged state: main at this landing's base merged with `claude/pg1-prep-7256` at `506c89992` (9 commits over `2f2f1ef9f`; 24 files, +2,531 −25 over `2f2f1ef9f`). `packages/spine/page_delivery.py` sends a page row to the on-call seat that a fictional campus's current roster names, through a wire it is given, and seals each attempt; this unit gives the worker no wire, and every wire in its tests is a fake. Its migration creates a roster table and a table of attempts, and the roster route sets the roster. A send freeze, by either switch, holds a page at `_attempt`, the one function that calls the wire, with no attempt row and no wire call. A lift sends nothing itself: the next pass sends what was held, a first try for each page still unanswered and any owed try 2 with try 1's `client_ref`. The checker moves, in the hand's words: `packages/spine/tests/test_migrations.py`, `test_access_matrix.py`, `test_tenant_coherence.py` and `test_schema_immutability.py` move their pins for the unit's migration, as the register entry lists them; `db/apply_harness.py` gains a probe of the page-delivery word, and `tools/stranger_sources.json` re-binds journey two and the living loop, whose test files change as the register entry says; `packages/spine/tests/test_page_delivery.py` and `test_page_delivery_journeys.py` are new; the register of checker changes gains this unit's entry, whose number the engine writes when the unit is merged.

Its basis: unattended · that a page waits out a send freeze was chosen for the founder by a stand-in while he was away, and the engine admits a founder basis only from a numbered ruling's heading in a rulings file · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 8094's report, `DOOR-PG-1-RECUT-banner-8094.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-PG-1-RECUT-banner-8094.md`, the checker the Landing-Basis rests on; the final maker's, `M-PG-1-RECUT-prep-r5-8058-report.md`, the claim that door read; and a generated README.md in evidence/doors/pg-1-recut-2026-11-10/ and in evidence/makers/pg-1-recut-2026-11-10/. The records lane (ruling 279) carries 11 reports, 4 door and 7 maker or investigator, of the 28 other reports the hand saved and this manifest names as of this commit, in 2 pull requests after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 7 files (4 door, 3 maker or investigator); part 2, 4 files (0 door, 4 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. 4 carried records had the account's home directory written as `<HOME>` at carry (8 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256. No carried report is a save with withheld spans. Not carried: `M-PG-1-RECUT-6622-report.md`, `M-PG-1-RECUT-r2-6630-report.md`, `M-PG-1-RECUT-r3-6664-report.md`, `DOOR-PG-1-RECUT-precheck-r3-6668.md`, `DOOR-PG-1-RECUT-ordinary-r3-6674.md`, `DOOR-PG-1-RECUT-bypass-r3-6675.md`, `M-PG-1-RECUT-r4-6678-report.md`, `DOOR-PG-1-RECUT-precheck-r4-6685.md`, `DOOR-PG-1-RECUT-ordinary-r4-6690.md`, `M-PG-1-RECUT-r5-6787-report.md`, `M-PG-1-RECUT-r5-6794-report.md`, `DOOR-PG-1-RECUT-precheck-r5-6797.md`, `DOOR-PG-1-RECUT-precheck-r5-7302.md`, `M-PG-1-RECUT-r5-7303-report.md`, `DOOR-PG-1-RECUT-ordinary-r5-7306.md`, `DOOR-PG-1-RECUT-precheck-r6-7321.md` and `DOOR-PG-1-RECUT-precheck-r7-7331.md`, each named in the landing message with the hand's reason. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); it quotes in its writer's own words each carried report's refusal that holds a `**B<n>.` or `**B<n> — <words>.` heading, `DOOR-PG-1-RECUT-bypass-r5-7307.md`; `DOOR-PG-1-RECUT-bypass-r3-6675.md`, `DOOR-PG-1-RECUT-precheck-r5-6797.md` and `DOOR-PG-1-RECUT-precheck-r6-7321.md`, not carried, end REFUSED and are not quoted.

## 2026-11-11 — product landing: the landing engine's records form gains a joint part: one records pull request carrying the owed reports of several landed units, under the engine's joint limit, each report at its pin and in its own unit's record (RECORDS-PARTS, ruling 64; register entry 51, no migration)

RECORDS-PARTS lands as a merged state: main at this landing's base merged with `claude/records-parts-8036` at `9927b2255` (7 commits over `d8cb12a7d`; 7 files, +654 −15 over `d8cb12a7d`). The records form gains a joint part: given several landed units' manifests, in an order the hand names, it builds one records pull request from their owed reports, those lane rows whose destination the trunk does not yet hold, in that order and in each lane's order; a part whose diff, measured after its last write, is over the limit refuses. The limit is `JOINT_LIMIT` in tools/landing/carry.py, the diff of a records part the CI door judged; an argument may lower it, never raise it, and it is never above the door's cap read from the tree. Each manifest passes the checks the one-manifest form applies to it, by the same code; each report lands where that form would put it, at its pin's bytes, and each directory the part writes gets a README the engine generates, whose dated sentence says that the count of records pull requests the unit's code-lane README gives no longer counts every one for that unit. A unit named twice, a report whose bytes would ride the part twice or already stand under evidence/ in the trunk, a report the trunk holds at its destination at other bytes, a wrong digest or pin, an unlanded manifest, an over-limit part, an empty part, another pull request open, and a clone that is dirty or off the trunk's branch each refuse in one line. New witnesses make each of these refusals and the two orders of the two forms fire, and the catalogue map names them. The checker moves, in the hand's words: Of the checkers, only the engine's test module changes, packages/spine/tests/test_landing_engine.py, where one class of tests is added at its end and no existing test is dropped, skipped or changed; the register of checker changes takes this unit's single entry at its end, after every earlier line, and its heading holds a provisional number, kept as written, while the landing note the merge appends after the entry numbers it.

Its basis: founder 2026-09-24 · ruling 64 (exchange/RULINGS_2026-09-24.md:78): the hand may change one of its own instruments once a door that did not make the change has read the old checks on those bytes beside the new ones and found none weakened and none bypassed; the register of checker changes records the change, it can be undone, and the founder later sees it among what he reviews · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 8106's report, `DOOR-RECORDS-PARTS-banner-r2-8106.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-RECORDS-PARTS-banner-r2-8106.md`, the checker the Landing-Basis rests on; the final maker's, `M-RECORDS-PARTS-prep-r3-8075-report.md`, the claim that door read; and a generated README.md in evidence/doors/records-parts-2026-11-11/ and in evidence/makers/records-parts-2026-11-11/. The records lane (ruling 279) carries 18 reports, 14 door and 4 maker or investigator, of the 19 other reports the hand saved and this manifest names as of this commit, in 3 pull requests after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 8 files (6 door, 2 maker or investigator); part 2, 6 files (5 door, 1 maker or investigator); part 3, 4 files (3 door, 1 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. No carried record contains the home path of the account. No carried report is a save with withheld spans. Not carried: `M-RECORDS-PARTS-7255-report.md`, named in the landing message with the hand's reason. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); it quotes in its writer's own words each carried report's refusal that holds a `**B<n>.` or `**B<n> — <words>.` heading, `DOOR-RECORDS-PARTS-bypass-7268.md`, `DOOR-RECORDS-PARTS-ordinary-r2-7284.md`, `DOOR-RECORDS-PARTS-precheck-r3-7299.md`, `DOOR-RECORDS-PARTS-ordinary-r3-8028.md`, `DOOR-RECORDS-PARTS-bypass-r3-8029.md` and `DOOR-RECORDS-PARTS-ordinary-r4-8051.md`.

## 2026-11-11 — product landing: the wire gate's done bar lists six items that must hold before real use, the Gate A runway and the activation sheet each point at it, and a witness holds the three (GO-LIVE-GATE-DOCS, unattended; register entry 52, no migration)

GO-LIVE-GATE-DOCS lands as a merged state: main at this landing's base merged with `claude/go-live-gate-docs-8085` at `88aba065b` (11 commits over `51288eb0f`; 7 files, +301 −3 over `51288eb0f`). The wire gate checklist's done bar, its fourth section, gains six unchecked items that must hold before real use: every console read behind an operator session, an end for a notice left `dispatching` past its expiry, a deflection render that a bare report id cannot seal, the provider signatures, the zero-width appeal on both its routes, and emergency handoffs on campuses that are not synthetic. The bar's opening sentence names them among what a real send needs, and one line names the commit their line numbers are of. The Gate A runway in `infra/README.md` and the activation sheet each gain one line pointing at that section, and the runway gains one line naming items 4a, 4c and 4d as what must be closed before the service answers on a host reachable from outside, unless that host is reachable only from a private network. A new test module holds the six items, the two pointing lines and the runway's line on those three items by their text, and the register of checker changes gains the unit's entry. The checker moves, in the hand's words: `packages/spine/tests/test_wire_gate_done_bar.py` is new, and no test is removed, skipped or loosened; the architecture map's list of test modules gains its name, regenerated by `tools/archmap.py`; the register of checker changes gains this unit's entry, whose number the engine writes when the unit is merged.

Its basis: unattended · the decision behind this unit is the orchestrator's, made under the founder's standing directive and kept in its own campaign log, while the engine admits a founder basis only from a numbered ruling's heading in a rulings file · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 8142's report, `DOOR-GO-LIVE-GATE-DOCS-banner-8142.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-GO-LIVE-GATE-DOCS-banner-8142.md`, the checker the Landing-Basis rests on; the final maker's, `M-GO-LIVE-GATE-DOCS-r3-8137-report.md`, the claim that door read; and a generated README.md in evidence/doors/go-live-gate-docs-2026-11-11/ and in evidence/makers/go-live-gate-docs-2026-11-11/. The records lane (ruling 279) carries 3 reports, 2 door and 1 maker or investigator, of the 10 other reports the hand saved and this manifest names as of this commit, in 1 pull request after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 3 files (2 door, 1 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. 2 carried records had the account's home directory written as `<HOME>` at carry (3 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256. No carried report is a save with withheld spans. Not carried: `INV-GO-LIVE-GATE-DOCS-8082.md`, `INV-GO-LIVE-GATE-DOCS-8083.md`, `DOOR-GO-LIVE-GATE-DOCS-precheck-8095.md`, `DOOR-GO-LIVE-GATE-DOCS-bypass-8111.md`, `M-GO-LIVE-GATE-DOCS-r2-8115-report.md`, `DOOR-GO-LIVE-GATE-DOCS-precheck-r2-8121.md` and `DOOR-GO-LIVE-GATE-DOCS-bypass-r2-8128.md`, each named in the landing message with the hand's reason. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); it quotes in its writer's own words each carried report's refusal that holds a `**B<n>.` or `**B<n> — <words>.` heading, `DOOR-GO-LIVE-GATE-DOCS-ordinary-8110.md` and `DOOR-GO-LIVE-GATE-DOCS-ordinary-r2-8127.md`.

## 2026-11-11 — product landing: the founder's answers of one sitting, as he was shown them in a source document and as numbered rulings citing it (RULINGS-RECORD-A56, ruling 275; no migration)

RULINGS-RECORD-A56 lands as a merged state: main at this landing's base merged with `claude/rulings-record-a56-recut-8133` at `ef2f0a96b` (1 commit over `d7baec247`; 4 files, +1,065 −0 over `d7baec247`). A source document holds, as written, the founder's message and what he was shown and chose in one sitting, with one phrase of an option he did not choose withheld and marked in place, under his answer on his own words, and its name keeps it out of the rulings files the engine's wording test reads; a new file of rulings cites it by line, one numbered ruling per question, and one row appended to the T3 trail records the sitting.

Its basis: founder 2026-10-13 · ruling 275 (exchange/RULINGS_2026-10-13.md:49): a file of rulings goes to the repository by itself, in a separate landing resting on what he decided and when, and only after that may another unit cite what it holds; a later choice of his, of the sixteenth of October, makes that path a standing one for every later file of rulings, and this landing follows it for the file that sets down his later choices · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 8155's report, `DOOR-RULINGS-RECORD-A56-banner-r2-8155.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-RULINGS-RECORD-A56-banner-r2-8155.md`, the checker the Landing-Basis rests on; the final maker's, `M-RULINGS-RECORD-A56-recut-8133-report.md`, the claim that door read; and a generated README.md in evidence/doors/rulings-record-a56-2026-11-11/ and in evidence/makers/rulings-record-a56-2026-11-11/. The records lane (ruling 279) carries 3 reports, 2 door and 1 maker or investigator, of the 11 other reports the hand saved and this manifest names as of this commit, in 1 pull request after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 3 files (2 door, 1 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. No carried record contains the home path of the account. No carried report is a save with withheld spans. Not carried: `M-RULINGS-RECORD-A56-8078-report.md`, `M-RULINGS-RECORD-A56-8087-report.md`, `DOOR-RULINGS-RECORD-A56-precheck-8092.md`, `M-RULINGS-RECORD-A56-8096-report.md`, `M-RULINGS-RECORD-A56-8098-report.md`, `DOOR-RULINGS-RECORD-A56-precheck-r2-8105.md`, `DOOR-RULINGS-RECORD-A56-ordinary-8112.md` and `DOOR-CI-376-libration-door.md`, each named in the landing message with the hand's reason. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); no carried report ends REFUSED; `DOOR-RULINGS-RECORD-A56-precheck-8092.md`, not carried, ends REFUSED and is not quoted.

## 2026-11-11 — product landing: the standalone verifier reads export format version 2: a tenant checkpoint covers a campus's card-free events (PROOF-TENANT-CHECKPOINT, ruling 123; register entry 53, no migration)

PROOF-TENANT-CHECKPOINT lands as a merged state: main at this landing's base merged with `claude/ptc-prep-8084` at `9c6662a3b` (34 commits over `51288eb0f`; 19 files, +3,134 −91 over `51288eb0f`). The standalone verifier reads export format version 2: a tenant checkpoint covers a campus's card-free events, and a card-scoped bundle's gaps pass only under audit paths into a verified tenant checkpoint; its contract digest moves. Any other declared version is UNUSABLE, exit 2. The checker moves, in the hand's words: The contract file `tools/stranger_sources.json` changes in one value only, the digest it keeps for `verifier/verify_libration_export.py`; the verifier reads a declared `format_version`.

Its basis: founder 2026-09-30 · ruling 123 (exchange/RULINGS_2026-09-30.md:15): moving the digest the source contract keeps for a lawfully changed file counts as a change to an instrument; the hand may make that move once an ordinary door has signed the new bytes, another door has answered in writing that it binds nothing unread and weakens no check, the other conditions the ruling sets being met as well · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 8162's report, `DOOR-PROOF-TENANT-CHECKPOINT-banner-8162.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-PROOF-TENANT-CHECKPOINT-banner-8162.md`, the checker the Landing-Basis rests on; the final maker's, `M-PROOF-TENANT-CHECKPOINT-prep-r4-8144-report.md`, the claim that door read; and a generated README.md in evidence/doors/proof-tenant-checkpoint-2026-11-11/ and in evidence/makers/proof-tenant-checkpoint-2026-11-11/. The records lane (ruling 279) carries 23 reports, 14 door and 9 maker or investigator, of the 24 other reports the hand saved and this manifest names as of this commit, in 4 pull requests after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 6 files (3 door, 3 maker or investigator); part 2, 6 files (4 door, 2 maker or investigator); part 3, 5 files (4 door, 1 maker or investigator); part 4, 6 files (3 door, 3 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. 13 carried records had the account's home directory written as `<HOME>` at carry (41 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256. No carried report is a save with withheld spans. Not carried: `M-PROOF-TENANT-CHECKPOINT-7625-report.md`, named in the landing message with the hand's reason. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); it quotes in its writer's own words each carried report's refusal that holds a `**B<n>.` or `**B<n> — <words>.` heading, `DOOR-PROOF-TENANT-CHECKPOINT-precheck-r2-7632.md`, `DOOR-PROOF-TENANT-CHECKPOINT-precheck-r3-7642.md`, `DOOR-PROOF-TENANT-CHECKPOINT-ordinary-r4-7647.md`, `DOOR-PROOF-TENANT-CHECKPOINT-bypass-round4-7648.md`, `DOOR-PROOF-TENANT-CHECKPOINT-ordinary-r6-7652.md`, `DOOR-PROOF-TENANT-CHECKPOINT-bypass-round6-7653.md` and `DOOR-PROOF-TENANT-CHECKPOINT-precheck-r7-7656.md`.

## 2026-11-11 — product landing: the landing engine's gate verb leaves the spine-statespec row of the oracle to CI's shard jobs, requires every check run of the base's workflow names on the commit land.sh made to succeed, and scans the push set with the base's own rules before land.sh runs (GATE-TO-CI-1, ruling 64; register entry 54, no migration)

GATE-TO-CI-1 lands as a merged state: main at this landing's base merged with `claude/gate-to-ci-1-8077` at `e27e12593` (11 commits over `d7baec247`; 10 files, +1,157 −29 over `d7baec247`). The gate verb leaves the spine-statespec row of the oracle to CI's shard jobs when the landing moves nothing under .github/ and none of evals/run_evals.py, evals/statespec_shards.py and tools/landing/delegate.py: it sets a switch to the stamped tree in land.sh's environment only, and land.sh, finding the switch equal to the index tree it verifies, runs tools/landing/delegate.py, which runs the tree's own oracle with that one leg printed as delegated. A landing that moves one of those paths runs the leg locally, and the gate says why. Before land.sh runs, the gate scans the push set with the scan module and rules of the base commit, read from an archive of its tools/landing. The scan reads every path that a commit of the push set names, and the net change, NUL-separated, against the wall and every path rule, and the content of each new blob once. A walled path, a path holding a control character and an entry that resolves to no blob refuse always; any other hit refuses unless --accept-scan names that scan's id, which binds the tree, the message's digest and the report. The gate reads the verdict from the scan's exit status and the report's lines at fixed positions. The report holds kinds, object ids, paths that match no rule and line numbers, never a matched span. After land.sh, the gate accepts a delegated capture only with the delegation line once, no statespec command line and every other leg passing or waived as the base's oracle declares it. It polls the commit land.sh made, refuses a pull request whose head is another commit, and requires every check run of every name the base's workflow files give to have succeeded. The generated message's sentence on the oracle's verdict says only that the verdict is not the message's. The checker moves, in the hand's words: The one checker this unit edits is the engine's own test module, packages/spine/tests/test_landing_engine.py: it gains the gate's witnesses, their helpers and stand-ins, and a copy of the checkout's tools/landing modules in its fixture's base, and it loses no test and marks none to skip; the register of checker changes takes this unit's single entry at its end, after every earlier line, and its heading holds a provisional number, kept as written, while the landing note the merge appends after the entry numbers it.

Its basis: founder 2026-09-24 · ruling 64 (exchange/RULINGS_2026-09-24.md:78): the hand may alter one of its own instruments once a door other than the alteration's maker has set the old checks on those bytes beside the new ones and found no check weakened and none bypassed; the register of checker changes records the alteration, it can be undone, and the founder later sees it among what he reviews · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 8172's report, `DOOR-GATE-TO-CI-1-banner-r2-8172.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-GATE-TO-CI-1-banner-r2-8172.md`, the checker the Landing-Basis rests on; the final maker's, `M-GATE-TO-CI-1-prep-8139-report.md`, the claim that door read; and a generated README.md in evidence/doors/gate-to-ci-1-2026-11-11/ and in evidence/makers/gate-to-ci-1-2026-11-11/. The records lane (ruling 279) carries 6 reports, 4 door and 2 maker or investigator, of the 10 other reports the hand saved and this manifest names as of this commit, in 1 pull request after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 6 files (4 door, 2 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. 1 carried record had the account's home directory written as `<HOME>` at carry (3 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256. No carried report is a save with withheld spans. Not carried: `M-GATE-TO-CI-1-8086-report.md`, `DOOR-GATE-TO-CI-1-precheck-8093.md`, `M-GATE-TO-CI-1-8107-report.md` and `DOOR-GATE-TO-CI-1-precheck-r2-8120.md`, each named in the landing message with the hand's reason. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); it quotes in its writer's own words each carried report's refusal that holds a `**B<n>.` or `**B<n> — <words>.` heading, `DOOR-GATE-TO-CI-1-bypass-8102.md`.

## 2026-11-12 — product landing: `start_db()` builds the migrated test database once per process and clones it per class (SUITE-SPEED, ruling 64; register entry 55, no migration)

SUITE-SPEED lands as a merged state: main at this landing's base merged with `claude/suite-speed-prep-8080` at `005e4c2a2` (34 commits over `fe53f429b`; 9 files, +983 −26 over `fe53f429b`). Before: `start_db()` removed the worker's container, ran a new one. After: a process's first `start_db()` builds by that old protocol (`_fresh_container`), then freezes the database as a template (`_freeze`). A later `start_db()` of the same process reuses the container when the name's running container is the id this process recorded, the template's digest of the migration files' names and bytes is the current one, and the cluster fingerprint is unchanged. The checker moves, in the hand's words: `packages/spine/tests/test_migration_release.py`: its setup calls `remove_container()` where it called `stop_db()`; `packages/spine/tests/test_process_export.py`: its setup calls `remove_container()` before `start_db()`; `packages/spine/tests/test_suite_integrity.py`: a dated note in the docstring of the guard. No code changes; the guard's check is byte-identical; `packages/spine/tests/test_db_template.py`: a new module, sixteen witnesses; `tools/stranger_sources.json`: one digest, `db_util.py`'s.

Its basis: founder 2026-09-24 · ruling 64 (exchange/RULINGS_2026-09-24.md:78): an instrument the hand uses may be altered by the hand once a door other than its maker has compared the earlier checks with the altered ones and found none of those checks weakened or left open to bypass; the alteration is logged as a checker change in the hand's register, can be reversed, and reaches the founder in his later review · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 8181's report, `DOOR-SUITE-SPEED-banner-r3-8181.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-SUITE-SPEED-banner-r3-8181.md`, the checker the Landing-Basis rests on; the final maker's, `M-SUITE-SPEED-prep-8080-report.md`, the claim that door read; and a generated README.md in evidence/doors/suite-speed-2026-11-12/ and in evidence/makers/suite-speed-2026-11-12/. The records lane (ruling 279) carries 28 reports, 18 door and 10 maker or investigator, of the 31 other reports the hand saved and this manifest names as of this commit, in 4 pull requests after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 10 files (5 door, 5 maker or investigator); part 2, 8 files (6 door, 2 maker or investigator); part 3, 6 files (4 door, 2 maker or investigator); part 4, 4 files (3 door, 1 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. 4 carried records had the account's home directory written as `<HOME>` at carry (4 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256. No carried report is a save with withheld spans. Not carried: `M-SUITE-SPEED-7140-report.md`, `DOOR-SUITE-SPEED-bypass-r5-8013.md` and `M-SUITE-SPEED-8040-report.md`, each named in the landing message with the hand's reason. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); it quotes in its writer's own words each carried report's refusal that holds a `**B<n>.` or `**B<n> — <words>.` heading, `DOOR-SUITE-SPEED-ordinary-7227.md`, `DOOR-SUITE-SPEED-bypass-7228.md`, `DOOR-SUITE-SPEED-bypass-r2-7261.md`, `DOOR-SUITE-SPEED-bypass-r3-7277.md`, `DOOR-SUITE-SPEED-ordinary-r4-7293.md`, `DOOR-SUITE-SPEED-ordinary-r5-8012.md`, `DOOR-SUITE-SPEED-ordinary-r6-8047.md` and `DOOR-SUITE-SPEED-bypass-r6-8048.md`.

## 2026-11-12 — product landing: the founder's answers of one sitting, set down as numbered rulings (RULINGS-RECORD-A43, ruling 275; no migration)

RULINGS-RECORD-A43 lands as a merged state: main at this landing's base merged with `claude/rulings-record-a43-recut-8178` at `62e3edd80` (2 commits over `645ff2348`; 3 files, +246 −0 over `645ff2348`). A new file of rulings sets down the founder's answers of one sitting as numbered rulings, and one row appended to the T3 trail records the sitting; the file is the record as it was reviewed, but for its ruling numbers, one cite to lines of a checker that have since moved, and the sentence that says where its numbers came from.

Its basis: founder 2026-10-13 · ruling 275 (exchange/RULINGS_2026-10-13.md:49): a file of rulings goes to the repository by itself, in a separate landing resting on what he decided and when, and only after that may another unit cite what it holds; a later choice of his, of the sixteenth of October, makes that path a standing one for every later file of rulings, and this landing follows it for the file that sets down his later choices · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 8194's report, `DOOR-RULINGS-RECORD-A43-banner-8194.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-RULINGS-RECORD-A43-banner-8194.md`, the checker the Landing-Basis rests on; the final maker's, `M-RULINGS-RECORD-A43-recut-r3-8180-report.md`, the claim that door read; and a generated README.md in evidence/doors/rulings-record-a43-2026-11-12/ and in evidence/makers/rulings-record-a43-2026-11-12/. The records lane (ruling 279) carries 8 reports, 6 door and 2 maker or investigator, of the 16 other reports the hand saved and this manifest names as of this commit, in 2 pull requests after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 5 files (4 door, 1 maker or investigator); part 2, 3 files (2 door, 1 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. 1 carried record had the account's home directory written as `<HOME>` at carry (5 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256. No carried report is a save with withheld spans. Not carried: `M-RULINGS-RECORD-A43-7112-report.md`, `DOOR-RULINGS-RECORD-A43-precheck-7124.md`, `M-RULINGS-RECORD-A43-7143-report.md`, `DOOR-RULINGS-RECORD-A43-precheck-r2-7150.md`, `M-RULINGS-RECORD-A43-7161-report.md`, `DOOR-RULINGS-RECORD-A43-precheck-r3-7175.md`, `INV-RULINGS-RECORD-A43-8169.md` and `M-RULINGS-RECORD-A43-recut-8175-report.md`, each named in the landing message with the hand's reason. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); it quotes in its writer's own words each carried report's refusal that holds a `**B<n>.` or `**B<n> — <words>.` heading, `DOOR-RULINGS-RECORD-A43-ordinary-7135.md`, `DOOR-RULINGS-RECORD-A43-bypass-7136.md`, `DOOR-RULINGS-RECORD-A43-ordinary-r2-7154.md` and `DOOR-RULINGS-RECORD-A43-bypass-r2-7155.md`.

## 2026-11-12 — product landing: a new end-to-end test refuses journey three's forged approvals: each of two live sessions seals its own seat, and a confession with no session is refused and leaves the ordinary tables as they were (J3-STALE, unattended; no migration)

J3-STALE lands as a merged state: main at this landing's base merged with `claude/j3-stale-recut-7358` at `94f6e241b` (3 commits over `ee6dc5920`; 3 files, +399 −1 over `ee6dc5920`). A new test module, `packages/spine/tests/test_journey_3_failure_stale_approvals.py`, is the witness row G-J3-f of the capability ledger owes: it goes red under both sabotages an earlier door made of journey three, D1, where the approve route seals a fixed name as approver, and D2, where the confession route loses its session guard. It borrows the living loop's campus, sign-in, beat, local authority and skeptic. Leg A signs two seeded seats in and holds both sessions. It approves one card's draft with the earlier session after the other seat has signed in, and a second card's draft with the later session. Around the first approval a snapshot must see `spine.notices` change at an equal row count. Leg B sends a cookieless confession with a body the route accepts. The route must refuse it as unauthorized, and no table may differ between a snapshot just before and just after the call, each snapshot reading a row count and an md5 of the rows of every ordinary table of every non-system schema. The same body from the other seat must succeed. Leg C has one beat fold and anchor, checks that a cookieless export is refused as unauthorized, and has the published verifier, in its own process, verify both cards. From the verified events it compares each card's sealed approvers against the seat that acted, as sorted lists. `ARCHITECTURE_MAP.md` gains the module's row, as `tools/archmap.py` writes it. The checker moves, in the hand's words: None: no existing test, gate, checker or contract digest moves. The unit adds one witness, and the map gains that witness's row.

Its basis: unattended · the founder's directives this witness was built under are lettered rulings kept in his own campaign record, and the engine admits a founder basis only from a numbered ruling's heading in a rulings file, so none is typed · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 8196's report, `DOOR-J3-STALE-banner-r2-8196.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-J3-STALE-banner-r2-8196.md`, the checker the Landing-Basis rests on; the final maker's, `M-J3-STALE-recut-7358-report.md`, the claim that door read; and a generated README.md in evidence/doors/j3-stale-2026-11-12/ and in evidence/makers/j3-stale-2026-11-12/. The records lane (ruling 279) carries 6 reports, 3 door and 3 maker or investigator, of the 23 other reports the hand saved and this manifest names as of this commit, in 1 pull request after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 6 files (3 door, 3 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. 2 carried records had the account's home directory written as `<HOME>` at carry (7 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256. No carried report is a save with withheld spans. Not carried: `DOOR-J3-STALE-review-bypass-r2-6869.md`, `DOOR-J3-STALE-review-bypass-r4-6904.md`, `DOOR-J3-STALE-review-ordinary-r2-6868.md`, `DOOR-J3-STALE-review-precheck-r2-6861.md`, `DOOR-J3-STALE-review-precheck-r3-6887.md`, `DOOR-J3-STALE-review-precheck-r4-6896.md`, `DOOR-J3-STALE-witness-bypass-r2-6843.md`, `DOOR-J3-STALE-witness-ordinary-6812.md`, `DOOR-J3-STALE-witness-ordinary-r2-6842.md`, `DOOR-J3-STALE-witness-precheck-6811.md`, `DOOR-J3-STALE-witness-precheck-r2-6835.md`, `INV-J3-STALE-disposition-8167.md`, `M-J3-STALE-review-r2-6850-report.md`, `M-J3-STALE-review-r3-6877-report.md`, `M-J3-STALE-review-r4-6891-report.md`, `M-J3-STALE-witness-6803-report.md` and `M-J3-cure-7163-report.md`, each named in the landing message with the hand's reason. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); `DOOR-J3-STALE-witness-bypass-6813.md` ends REFUSED with no `**B<n>.` or `**B<n> — <words>.` heading, retold by heading and last line; `DOOR-J3-STALE-review-bypass-r2-6869.md`, `DOOR-J3-STALE-review-precheck-r3-6887.md` and `DOOR-J3-STALE-witness-bypass-r2-6843.md`, not carried, end REFUSED and are not quoted.

## 2026-11-12 — product landing: a standing worker whose database restarts under it takes a report filed after the restart to a GREEN export (J4-INTERRUPTED, unattended; no migration)

J4-INTERRUPTED lands as a merged state: main at this landing's base merged with `claude/j4-interrupted-recut-7370` at `1fe109a74` (4 commits over `ee6dc5920`; 3 files, +388 −1 over `ee6dc5920`). One new test module walks a database restart under a standing worker. One real worker process, started by its production entry, beats on the test class's own campus, and a report filed through the route is folded and anchored by that process. The class's own Postgres container is then restarted, and a second report is filed through the route. The same process reconnects, which the operator reads as the health route's last beat, and it folds and anchors the second report. With the worker gone, the route's export of that card is GREEN in the published command-line verifier's own process, with the certificate authority and the chain's head pinned, and that export's events hold both reports' received events. The architecture map gains the module's row and its count. The checker moves, in the hand's words: None: the unit adds one witness module and the map's row for it and its count, changes no existing test, gate or checker, and adds no register entry.

Its basis: unattended · the founder's directives this witness was built under are lettered rulings kept in his own campaign record, while the engine admits a founder basis only from a numbered ruling's heading in a rulings file · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 8206's report, `DOOR-J4-INTERRUPTED-banner-r2-8206.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-J4-INTERRUPTED-banner-r2-8206.md`, the checker the Landing-Basis rests on; the final maker's, `M-J4-INTERRUPTED-prep-r5-7370-report.md`, the claim that door read; and a generated README.md in evidence/doors/j4-interrupted-2026-11-12/ and in evidence/makers/j4-interrupted-2026-11-12/. The records lane (ruling 279) carries 9 reports, 4 door and 5 maker or investigator, of the 19 other reports the hand saved and this manifest names as of this commit, in 1 pull request after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 9 files (4 door, 5 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. 1 carried record had the account's home directory written as `<HOME>` at carry (7 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256. No carried report is a save with withheld spans. Not carried: `M-J4-INTERRUPTED-6805-report.md`, `DOOR-J4-INTERRUPTED-precheck-6817.md`, `DOOR-J4-INTERRUPTED-ordinary-6818.md`, `DOOR-J4-INTERRUPTED-bypass-6819.md`, `M-J4-INTERRUPTED-r2-6824-report.md`, `DOOR-J4-INTERRUPTED-precheck-r2-6829.md`, `DOOR-J4-INTERRUPTED-ordinary-r2-6830.md`, `DOOR-J4-INTERRUPTED-bypass-r2-6831.md`, `DOOR-J4-INTERRUPTED-precheck-r3-6970.md` and `M-J4-INTERRUPTED-prep-r4-7361-report.md`, each named in the landing message with the hand's reason. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); no carried report ends REFUSED; `DOOR-J4-INTERRUPTED-ordinary-6818.md` and `DOOR-J4-INTERRUPTED-bypass-6819.md`, not carried, end REFUSED and are not quoted.

## 2026-11-12 — product landing: the landing engine's gate verb polls the check-run names the base's workflows give and, after them, every other name the landing's own workflows give at the commit land.sh made (GATE-POLL-UNION, ruling 64; register entry 56, no migration)

GATE-POLL-UNION lands as a merged state: main at this landing's base merged with `claude/gate-poll-union-8179` at `ee997c888` (3 commits over `a7da1b34d`; 5 files, +175 −9 over `a7da1b34d`). The gate verb polls, on the commit land.sh made, the check-run names the base's workflow files give at the base commit, as that list stands, and after them every other name the landing's own workflow files give at the commit land.sh made. Every run of every name polled must read completed and success, and a name with no run refuses, so a pull-request job the landing adds is polled under its name, a job it renames under its new name and its old, and a job it drops is still polled. A landing that moves no workflow file is polled on exactly the base's list. The checker moves, in the hand's words: The one checker this unit edits is the engine's own test module, packages/spine/tests/test_landing_engine.py: it gains the poll's witnesses, two helpers and a rename variant of its gated fixture, one existing gate test's stubbed runs and assertion follow the added job it now polls, and it loses no test and marks none to skip; the register of checker changes takes this unit's single entry at its end, after every earlier line, and its heading holds a provisional number, kept as written, while the landing note the merge appends after the entry numbers it.

Its basis: founder 2026-09-24 · ruling 64 (exchange/RULINGS_2026-09-24.md:78): the hand may alter one of its own instruments once a door other than the alteration's maker has set the old checks on those bytes beside the new ones and found no check weakened and none bypassed; the register of checker changes records the alteration, it can be undone, and the founder later sees it among what he reviews · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 8220's report, `DOOR-GATE-POLL-UNION-banner-r2-8220.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-GATE-POLL-UNION-banner-r2-8220.md`, the checker the Landing-Basis rests on; the final maker's, `M-GATE-POLL-UNION-prep-8201-report.md`, the claim that door read; and a generated README.md in evidence/doors/gate-poll-union-2026-11-12/ and in evidence/makers/gate-poll-union-2026-11-12/. The records lane (ruling 279) carries 1 report, 1 door and 0 maker or investigator, of the 4 other reports the hand saved and this manifest names as of this commit, in 1 pull request after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 1 file (1 door, 0 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. 1 carried record had the account's home directory written as `<HOME>` at carry (7 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256. No carried report is a save with withheld spans. Not carried: `M-GATE-POLL-UNION-8179-report.md`, `DOOR-GATE-POLL-UNION-precheck-8185.md` and `DOOR-GATE-POLL-UNION-ordinary-8191.md`, each named in the landing message with the hand's reason. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); `DOOR-GATE-POLL-UNION-bypass-8192.md` ends REFUSED with no `**B<n>.` or `**B<n> — <words>.` heading, retold by heading and last line.

## 2026-11-13 — product landing: the founder's answers and typed messages of two days as numbered rulings, beside what he was shown and the text one answer rules on (RULINGS-RECORD-A59, ruling 275; no migration)

RULINGS-RECORD-A59 lands as a merged state: main at this landing's base merged with `claude/rulings-record-a59-headline-8246` at `9f4a3a792` (3 commits over `c6663adb0`; 7 files, +1,338 −0 over `c6663adb0`). Source documents hold what the founder was shown and what he selected, with the withheld spans marked in place, and their names keep them out of the rulings files the engine's wording test reads; new files of numbered rulings cite them by line for each answer and hold the messages he typed, as he sent them, as rulings of their own; the text one of his answers rules on is set down as its own file; and rows appended to the T3 trail record each day's rulings.

Its basis: founder 2026-10-13 · ruling 275 (exchange/RULINGS_2026-10-13.md:49): a file of rulings goes to the repository by itself, in a separate landing resting on what he decided and when, and only after that may another unit cite what it holds; a later choice of his, of the sixteenth of October, makes that path a standing one for every later file of rulings, and this landing follows it for the file that sets down his later choices · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 8253's report, `DOOR-RULINGS-RECORD-A59-banner-r2-8253.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-RULINGS-RECORD-A59-banner-r2-8253.md`, the checker the Landing-Basis rests on; the final maker's, `M-RULINGS-RECORD-A59-headline-8246-report.md`, the claim that door read; and a generated README.md in evidence/doors/rulings-record-a59-2026-11-13/ and in evidence/makers/rulings-record-a59-2026-11-13/. The records lane (ruling 279) carries the other 4 reports the hand saved and this manifest names as of this commit, 2 door and 2 maker or investigator, in 1 pull request after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 4 files (2 door, 2 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. No carried record contains the home path of the account. No carried report is a save with withheld spans. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); it quotes in its writer's own words each carried report's refusal that holds a `**B<n>.` or `**B<n> — <words>.` heading, `DOOR-RULINGS-RECORD-A59-banner-8238.md`.

## 2026-11-13 — product landing: a landing manifest may declare the Codex hand, and its landing message then carries Codex-Session and a co-author address the engine reads from history (ENGINE-ADMITS-CODEX, ruling 64; register entry 57, no migration)

ENGINE-ADMITS-CODEX lands as a merged state: main at this landing's base merged with `claude/engine-admits-codex-replay-8239` at `c8aea518c` (13 commits over `f12f9f05b`; 7 files, +533 −10 over `f12f9f05b`). A landing manifest may name the hand that lands it, as `[basis].hand`: `claude` or `codex`. A manifest that names none is a Claude manifest and meets `SESSION` and `CO_AUTHOR` with the same refusals as before. A Codex manifest's session is a Codex thread identifier, `codex://threads/` and a lowercase uuid or the bare uuid, matched whole, and its co-author is exactly `Codex`. For a Codex manifest the landing message ends with the Landing-Basis, `Codex-Session:` with its thread, and `Co-Authored-By: Codex` with the one address inside the Co-Authored-By trailers of every commit in the history of the clone's head whose trailers, as git parses them, hold a Codex-Session key; the engine reads it at each landing and at `check`, in the code lane, the records lane and a joint records part that a Codex unit leads. No such address, two, a value that is not one address, a shallow clone, a graft file and an unreadable head each refuse, naming no address; replace refs are ignored. The person-data guard reads a Codex landing message without its last line when that line is exactly the co-author line the engine wrote in that pass, and reads every other byte. The checker moves, in the hand's words: `packages/spine/tests/test_landing_engine.py` gains the tests of the hand's shapes, of the address read from history and its refusals, of a Claude manifest that never reads history, of the Codex trailers in each lane and a joint part, and of what the message guard reads; no test is removed, skipped or loosened; the register of checker changes gains this unit's entry, whose number the engine writes when the unit is merged.

Its basis: founder 2026-09-24 · ruling 64 (exchange/RULINGS_2026-09-24.md:78): the hand may alter one of its own instruments once a door other than the alteration's maker has set the old checks on those bytes beside the new ones and found no check weakened and none bypassed; the register of checker changes records the alteration, it can be undone, and the founder later sees it among what he reviews · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 8266's report, `DOOR-ENGINE-ADMITS-CODEX-banner-8266.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-ENGINE-ADMITS-CODEX-banner-8266.md`, the checker the Landing-Basis rests on; the final maker's, `M-ENGINE-ADMITS-CODEX-replay-8239-report.md`, the claim that door read; and a generated README.md in evidence/doors/engine-admits-codex-2026-11-13/ and in evidence/makers/engine-admits-codex-2026-11-13/. The records lane (ruling 279) carries 7 reports, 5 door and 2 maker or investigator, of the 13 other reports the hand saved and this manifest names as of this commit, in 2 pull requests after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 5 files (3 door, 2 maker or investigator); part 2, 2 files (2 door, 0 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. 4 carried records had the account's home directory written as `<HOME>` at carry (19 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256. No carried report is a save with withheld spans. Not carried: `M-ENGINE-ADMITS-CODEX-8160-report.md`, `M-ENGINE-ADMITS-CODEX-8174-report.md`, `DOOR-ENGINE-ADMITS-CODEX-bypass-8188.md`, `M-ENGINE-ADMITS-CODEX-recut-8186-report.md`, `INV-ENGINE-ADMITS-CODEX-walkers-8208.md` and `DOOR-ENGINE-ADMITS-CODEX-precheck-r3-8217.md`, each named in the landing message with the hand's reason. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); it quotes in its writer's own words each carried report's refusal that holds a `**B<n>.` or `**B<n> — <words>.` heading, `DOOR-ENGINE-ADMITS-CODEX-precheck-8166.md` and `DOOR-ENGINE-ADMITS-CODEX-ordinary-8187.md`; `DOOR-ENGINE-ADMITS-CODEX-bypass-8188.md`, not carried, ends REFUSED and is not quoted.

## 2026-11-13 — product landing: a text whose every word is HELP is held and paged as a text made only of reserved words is, and the HELP keyword keeps its reply (BARE-HELP-DANGER, ruling 127; register entry 58, no migration)

BARE-HELP-DANGER lands as a merged state: main at this landing's base merged with `claude/bare-help-danger-record-7421` at `73b591f38` (8 commits over `645ff2348`; 8 files, +453 −14 over `645ff2348`). `reserved_word_hit` in packages/spine/intake/tripwire.py also holds a text whose every word is HELP, and `RESERVED_WORD_VERSION` becomes `v1.15`. Such a text is held, filed in the emergency lane and paged as a text made only of reserved words is. The SMS route still returns `SMS_HELP_REPLY` for the HELP keyword, and that reply's `emergency_redirect` now reads `engages`. The checker moves, in the hand's words: Packages/spine/tests/test_sms_inbound.py gains witnesses of the clause through the webhook, the damper, the worker's beat and the quarantine's lane, and its texted `HELP` row of `_RESERVED_WORD_CASES` now expects a hold; packages/spine/tests/test_sms_help.py now expects the HELP reply's `emergency_redirect` to be true, in `test_HELP_files_a_marked_card_visible_to_human_intake` and in `test_queued_HELP_keeps_its_intent_until_the_real_drain_files_it`, the HELP card to be held, and a queued HELP to wait in the emergency lane; the register of checker changes gains this unit's entry, whose number the engine writes when the unit is merged.

Its basis: founder 2026-09-30 · ruling 127 (exchange/RULINGS_2026-09-30.md:43): a text made only of reserved words is held and pages the human on call, and the founder has placed a text whose every word is HELP in that same class · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 8275's report, `DOOR-BARE-HELP-DANGER-banner-8275.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-BARE-HELP-DANGER-banner-8275.md`, the checker the Landing-Basis rests on; the final maker's, `M-BARE-HELP-DANGER-record-7421-report.md`, the claim that door read; and a generated README.md in evidence/doors/bare-help-danger-2026-11-13/ and in evidence/makers/bare-help-danger-2026-11-13/. The records lane (ruling 279) carries 11 reports, 8 door and 3 maker or investigator, of the 19 other reports the hand saved and this manifest names as of this commit, in 3 pull requests after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 6 files (4 door, 2 maker or investigator); part 2, 4 files (3 door, 1 maker or investigator); part 3, 1 file (1 door, 0 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. 1 carried record had the account's home directory written as `<HOME>` at carry (1 substitution in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256. No carried report is a save with withheld spans. Not carried: `M-BARE-HELP-DANGER-6742-report.md`, `M-BARE-HELP-DANGER-r2-6748-report.md`, `M-BARE-HELP-DANGER-r3-6753-report.md`, `DOOR-BARE-HELP-DANGER-precheck-6755.md`, `DOOR-BARE-HELP-DANGER-precheck-6766.md`, `M-BARE-HELP-DANGER-b1-7408-report.md`, `DOOR-BARE-HELP-DANGER-precheck-7412.md` and `DOOR-BARE-HELP-DANGER-ordinary-7416.md`, each named in the landing message with the hand's reason. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); it quotes in its writer's own words each carried report's refusal that holds a `**B<n>.` or `**B<n> — <words>.` heading, `DOOR-BARE-HELP-DANGER-ordinary-7362.md` and `DOOR-BARE-HELP-DANGER-ordinary-7401.md`; `DOOR-BARE-HELP-DANGER-precheck-6755.md`, not carried, ends REFUSED and is not quoted.

## 2026-11-13 — product landing: an inbound SMS is threaded, in sealed provenance only, to this campus's SMS deliveries recently accepted to its sender's number (RP-1, unattended; register entry 59, no migration)

RP-1 lands as a merged state: main at this landing's base merged with `claude/rp-1-w4-7427` at `037e15c9c` (12 commits over `645ff2348`; 9 files, +887 −3 over `645ff2348`). An inbound SMS whose stripped, upper-cased body is neither a consent word nor INFO is threaded to this campus's SMS deliveries accepted to an endpoint byte-equal to the text's From, whose accept the database clock places within the provisional window when the read runs. `sms_inbound` asks a new module, `packages/spine/reply_thread.py`, for those deliveries and merges one `notice_thread` shape into the report's provenance, so the existing intake seal records it in `report.received`. Every thread says the sender is unverified, and a failure of the read leaves the report unthreaded and logs the exception's class alone. The window is a value the hand sets for now, registered as `PS-106` in its own section of `exchange/PROVISIONAL_SETTINGS.md`. Journey three's module docstring gains a dated correction of its sentence about the reply path, the stranger-source contract re-binds that file to its new digest, and the checker-change register gains the unit's entry for that re-binding. A new test module holds the unit's witnesses. The checker moves, in the hand's words: The stranger-source contract re-binds journey three's file to the digest of its corrected bytes, the one key the unit moves there; `packages/spine/tests/test_reply_thread.py` is new; the register of checker changes gains this unit's entry, whose number the engine writes when the unit is merged.

Its basis: unattended · the founder's word this unit builds on is a lettered ruling kept outside the rulings files, and the engine admits a founder basis only from a numbered ruling's heading in a rulings file · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 8276's report, `DOOR-RP-1-banner-8276.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-RP-1-banner-8276.md`, the checker the Landing-Basis rests on; the final maker's, `M-RP-1-w4-r7-7427-report.md`, the claim that door read; and a generated README.md in evidence/doors/rp-1-2026-11-13/ and in evidence/makers/rp-1-2026-11-13/. The records lane (ruling 279) carries 6 reports, 0 door and 6 maker or investigator, of the 24 other reports the hand saved and this manifest names as of this commit, in 2 pull requests after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 5 files (0 door, 5 maker or investigator); part 2, 1 file (0 door, 1 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. 3 carried records had the account's home directory written as `<HOME>` at carry (13 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256. No carried report is a save with withheld spans. Not carried: `INV-RP-1-design-6601-report.md`, `M-RP-1-6621-report.md`, `DOOR-RP-1-precheck-6626.md`, `M-RP-1-r2-6632-report.md`, `DOOR-RP-1-precheck-r2-6636.md`, `DOOR-RP-1-ordinary-r2-6638.md`, `DOOR-RP-1-bypass-r2-6639.md`, `M-RP-1-r3-6645-report.md`, `DOOR-RP-1-precheck-r3-6650.md`, `DOOR-RP-1-ordinary-r3-6654.md`, `DOOR-RP-1-bypass-r3-6655.md`, `DOOR-RP-1-precheck-r4-7371.md`, `DOOR-RP-1-ordinary-r4-7383.md`, `DOOR-RP-1-ordinary-r4-7399.md`, `DOOR-RP-1-bypass-r4-7400.md`, `DOOR-RP-1-precheck-r5-7411.md`, `DOOR-RP-1-bypass-r5-7415.md` and `DOOR-RP-1-ordinary-r5-7414.md`, each named in the landing message with the hand's reason. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); no carried report ends REFUSED; `DOOR-RP-1-precheck-6626.md`, `DOOR-RP-1-bypass-r2-6639.md`, `DOOR-RP-1-ordinary-r4-7399.md` and `DOOR-RP-1-bypass-r4-7400.md`, not carried, end REFUSED and are not quoted.

## 2026-11-13 — product landing: captured bootstrap and per-trigger tenant-key rechecks (F-B1, ruling 64; register entry 60, migration 0135)

F-B1 lands as a merged state: main at this landing's base merged with `codex/f-9007-bootstrap-ri` at `9e8743b1f` (6 commits over `ba43394a4`; 20 files, +2,054 −51 over `ba43394a4`). Capture original SQL and a separate bootstrap before connecting; require its committed receipt before continuing. Fixture, apply and release consumers share the capture. The hardener rechecks each pending tenant-key trigger. The checker moves, in the hand's words: Witnesses cover capture, committed receipts, interruption, restore/replica binding, template ACK and owned cleanup, isolated release behavior and actual timeout/termination. Prior laws and unrelated replay bindings stay; only the reviewed helper binding moves after its recorded refusal. The register retains source, failures, limits and reversal.

Its basis: founder 2026-09-24 · ruling 64 (exchange/RULINGS_2026-09-24.md:78): independently reviewed instrument changes retain a register entry, reversible correction and founder digest · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 9107's report, `DOOR-FB1-banner-r2-9107.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-FB1-banner-r2-9107.md`, the checker the Landing-Basis rests on; the final maker's, `M-F-B1-prbody-9007-report.md`, the claim that door read; and a generated README.md in evidence/doors/f-b1-2026-11-13/ and in evidence/makers/f-b1-2026-11-13/. The records lane (ruling 279) carries 81 reports, 61 door and 20 maker or investigator, of the 82 other reports the hand saved and this manifest names as of this commit, in 2 pull requests after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 59 files (43 door, 16 maker or investigator); part 2, 22 files (18 door, 4 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-11-11-codex/` in its checkout. 5 carried records had the account's home directory written as `<HOME>` at carry (12 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256. No carried report is a save with withheld spans. Not carried: `M-F-B1-9007-report.md`, named in the landing message with the hand's reason. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); no carried report ends REFUSED.

## 2026-11-14 — product landing: the member page holds the capability for its deflection-render callback (F-1, unattended; register entry 61, no migration)

F-1 lands as a merged state: main at this landing's base merged with `codex/f-9000-deflection-capability` at `cbaa00aef` (9 commits over `4f1b81572`; 18 files, +971 −47 over `4f1b81572`). Require the submitting page's purpose-specific capability before the public deflection-render callback accesses the store. The page receives the capability with admitted web intake and keeps it in state for that callback. A report identifier or status receipt alone cannot confirm rendering. The checker moves, in the hand's words: Existing positive fixtures carry their own render capability without dropping prior assertions. Dedicated witnesses cover absent, tampered, wrong-purpose, wrong-report and alternate credentials, denial before store access, mint failure and retry. The named journey binding follows its reviewed capability-bearing fixture. The register retains refusal history and independent readings.

Its basis: unattended · the founder's standing directive and the unit's authorization are in the campaign record; the engine's founder basis requires a numbered ruling in the repository · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 9107's report, `DOOR-F1-banner-r3-9107.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-F1-banner-r3-9107.md`, the checker the Landing-Basis rests on; the final maker's, `M-F-1-records-override-9000-report.md`, the claim that door read; and a generated README.md in evidence/doors/f-1-2026-11-14/ and in evidence/makers/f-1-2026-11-14/. The records lane (ruling 279) carries 105 reports, 57 door and 48 maker or investigator, of the 110 other reports the hand saved and this manifest names as of this commit, in 2 pull requests after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 47 files (47 door, 0 maker or investigator); part 2, 58 files (10 door, 48 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-11-11-codex/` in its checkout. 8 carried records had the account's home directory written as `<HOME>` at carry (16 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256. No carried report is a save with withheld spans. Not carried: `INV-F-1-landing-readiness-9015-report.md`, `M-F-1-prepush-e0d270a-9000-report.md`, `M-F-1-dependency-record-proposal-v2-9093-report.md`, `DOOR-F-1-actual-main-delivery-9107.md` and `DOOR-F-1-manifest-prep-9107.md`, each named in the landing message with the hand's reason. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); `DOOR-F1-banner-r2-9107.md` ends REFUSED with no `**B<n>.` or `**B<n> — <words>.` heading, retold by heading and last line.

## 2026-11-14 — product landing: a records part of the landing engine gets a run stamp that its gate binds as it binds a code run's, so a landed unit's records part passes the gate (RECORDS-GATE-ROUTE, ruling 64; register entry 62, no migration)

RECORDS-GATE-ROUTE lands as a merged state: main at this landing's base merged with `claude/records-gate-route-8282` at `73a5087fb` (7 commits over `4f1b81572`; 6 files, +428 −18 over `4f1b81572`). A records part now reaches the gate. The `records` and `records --joint` calls end, once the part is staged, by writing `RUN-STAMP.json` beside the part's message: what it is a stamp of (the unit and the part, or the units of a joint part in their order, with each manifest's digest and tip), the date, the base the part was staged on, the message's digest and the tree the landing script would commit. The hand then runs the gate with the options that named the part, `gate --part K` or `gate --joint` with the same manifests in the same order. The gate refuses a stamp of any other part, of a code run, or of another list or order of units, binds the rest as it binds a code run's stamp, and runs every step after the binding as for a code run: the origin, the basis reading, the disclosure scan, the landing script with its capture, the poll, and the closing reading of a landing's conditions, which requires the signing door of every unit the part names. The checker moves, in the hand's words: `packages/spine/tests/test_landing_engine.py` gains four tests and three helper methods, and no test is removed or skipped; the register of checker changes gains this unit's entry, whose number the engine writes when the unit is merged; the catalogue map gains a row for a records part's gate, and its gate row names the kind a code run's stamp carries.

Its basis: founder 2026-09-24 · ruling 64 (exchange/RULINGS_2026-09-24.md:78): the hand may alter one of its own instruments once a door other than the alteration's maker has set the old checks on those bytes beside the new ones and found no check weakened and none bypassed; the register of checker changes records the alteration, it can be undone, and the founder later sees it among what he reviews · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 8296's report, `DOOR-RECORDS-GATE-ROUTE-banner-8296.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-RECORDS-GATE-ROUTE-banner-8296.md`, the checker the Landing-Basis rests on; the final maker's, `M-RECORDS-GATE-ROUTE-r3-8282-report.md`, the claim that door read; and a generated README.md in evidence/doors/records-gate-route-2026-11-14/ and in evidence/makers/records-gate-route-2026-11-14/. The records lane (ruling 279) carries 3 reports, 2 door and 1 maker or investigator, of the 5 other reports the hand saved and this manifest names as of this commit, in 1 pull request after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 3 files (2 door, 1 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. 3 carried records had the account's home directory written as `<HOME>` at carry (4 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256. No carried report is a save with withheld spans. Not carried: `M-RECORDS-GATE-ROUTE-8282-report.md` and `DOOR-RECORDS-GATE-ROUTE-bypass-8292.md`, each named in the landing message with the hand's reason. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); no carried report ends REFUSED; `DOOR-RECORDS-GATE-ROUTE-bypass-8292.md`, not carried, ends REFUSED and is not quoted.

## 2026-11-14 — product landing: the backup page keeps its deadline and the manual obligation stays visible (F-2, unattended; register entry 63, migration 0136)

F-2 lands as a merged state: main at this landing's base merged with `codex/f-9001-page-escalation` at `e872676bd` (11 commits over `dd62f6483`; 27 files, +4,025 −88 over `dd62f6483`). Escalate an unanswered page to its roster-bound backup and expose the separate manual obligation at its original deadline. An eligible backup attempt may proceed until actual acknowledgement within the existing roster and attempt bounds. A witnessed operator can record the manual outcome through the signed hold and reread. The checker moves, in the hand's words: The witnesses retain deadline, acknowledgement, missed-beat readability, backup and manual-path behavior. The corrected provenance assertion states the actual fictional engineering choice and refuses the unsupported settlement claim. The discovery-wait apparatus requires genuine blocking, terminal threads, acknowledged locker completion and the actual stamp comparison. Existing assertions, failure histories and named source bindings remain joined to their reviewed inputs. The original flagged accountability comment is restored verbatim, with the manual form explanation kept separate. Rendered words, behavior, assertions and tests are unchanged. The earlier package signature did not identify the flagged-comment deletion; it and the actual records refusal remain immutable history.

Its basis: unattended · the founder's standing directive and the unit's authorization are in the campaign record; the engine's founder basis requires a numbered ruling in the repository · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 9107's report, `DOOR-F2-banner-r3-9107.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-F2-banner-r3-9107.md`, the checker the Landing-Basis rests on; the final maker's, `M-F-2-main402-final-9001-report.md`, the claim that door read; and a generated README.md in evidence/doors/f-2-2026-11-14/ and in evidence/makers/f-2-2026-11-14/. The records lane (ruling 279) carries 63 reports, 47 door and 16 maker or investigator, of the 65 other reports the hand saved and this manifest names as of this commit, in 2 pull requests after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 51 files (39 door, 12 maker or investigator); part 2, 12 files (8 door, 4 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-11-11-codex/` in its checkout. No carried record contains the home path of the account. No carried report is a save with withheld spans. Not carried: `M-F-2-g1-cure-9141-report.md` and `DOOR-F-2-g1-bypass-9135.md`, each named in the landing message with the hand's reason. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); no carried report ends REFUSED.

## 2026-11-14 — records landing: a joint records part, 74 reports of 1 unit after their code landings (F-1, ruling 279)

74 reports on F-1; each directory written gets its own generated README: evidence/doors/f-1-2026-11-14/README-records-joint-1.md and evidence/makers/f-1-2026-11-14/README-records-joint-1.md; this part is none of the numbered parts of any one unit's records lane, so from 2026-11-14 the count of records pull requests each unit's code landing gave no longer counts every one, as each README here says. 6 carried records had the account's home directory written as `<HOME>` at carry (10 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256. No carried report is a save with withheld spans.

Its basis: founder 2026-10-14 · ruling 279 (exchange/RULINGS_2026-10-14.md:9): the code pull request takes two reports, and every other report follows in a records pull request · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the suite green, a checker that wrote none of it signs at this pull request, and this basis in the commit.

## 2026-11-14 — product landing: the fictional campus names its active role holders (F-3, unattended; register entry 64, migrations 0137 and 0138)

F-3 lands as a merged state: main at this landing's base merged with `codex/f-9002-campus-roles` at `b4356c20e` (16 commits over `a6c4fe3b1`; 13 files, +1,423 −15 over `a6c4fe3b1`). A tenant-scoped fictional campus role registry and its single reader identify active operator seats holding approver, shield_officer, shield_backup or on_call. A campus-wide NULL-zone grant answers for any zone; a zoned grant answers only for that literal zone. The role schema includes a forward shared zone-name correction. The reader refuses unknown roles and a mismatched tenant session. The checker moves, in the hand's words: The complete role, schema, access and tenant witnesses retain seed, active-seat, tenant, unknown-role and literal-zone checks, positive/negative at-rest parity and actual candidate-body rollback probes. The forward-zone allowance remains the one named CHECK replacement, separate from inherited hardener and manual-path allowances. Preserve named-binding refusal/correction history, failed/incomplete guard/deadline routes, corrected preflights and the recorded runtime identities. Earlier ordinary/fullapply outcomes retain their recorded input scope and telemetry limitations. Actual joined-source correspondence and independent source dispositions govern applicability; no new run or future verdict is claimed here.

Its basis: unattended · the founder's standing directive and the unit's authorization are in the campaign record; the engine's founder basis requires a numbered ruling in the repository · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 9107's report, `DOOR-F3-banner-9107.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-F3-banner-9107.md`, the checker the Landing-Basis rests on; the final maker's, `M-F-3-maina6-ready-9000-report.md`, the claim that door read; and a generated README.md in evidence/doors/f-3-2026-11-14/ and in evidence/makers/f-3-2026-11-14/. The records lane (ruling 279) carries 85 reports, 57 door and 28 maker or investigator, of the 86 other reports the hand saved and this manifest names as of this commit, in 2 pull requests after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 59 files (43 door, 16 maker or investigator); part 2, 26 files (14 door, 12 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-11-11-codex/` in its checkout. 2 carried records had the account's home directory written as `<HOME>` at carry (5 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256. No carried report is a save with withheld spans. Not carried: `M-F-3-maina6-final-9000-report.md`, named in the landing message with the hand's reason. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); no carried report ends REFUSED.

## 2026-11-14 — product landing: the landing banner gives each door report's last line that is not a verdict word inside quotation marks, as the report gives it, and refuses one it cannot give unaltered (BANNER-COPIES-ENDINGS, ruling 64; register entry 65, no migration)

BANNER-COPIES-ENDINGS lands as a merged state: main at this landing's base merged with `claude/banner-copies-endings-recut-8290` at `55c3778cc` (12 commits over `dd62f6483`; 5 files, +311 −8 over `dd62f6483`). The landing banner's doors count gives each distinct last line of the door reports it counts that is not `SAFE` or `REFUSED` inside quotation marks, as the report gives it. The banner's wrap never alters a quotation, so the banner's lines, each with the blockquote mark that opens it taken off and joined by one space, hold that line character for character, and no count in it is spelled in words. A last line the banner cannot give so refuses the dry, naming the report: one holding a straight double quotation mark, an empty one, one holding an ASCII control character or whitespace other than single spaces between words, one holding a word longer than the room on a banner line, and one before which a quotation mark or a backtick in the banner stands unpaired. The checker moves, in the hand's words: `packages/spine/tests/test_landing_engine.py` gains seven tests, a helper method, the helper `ending_lane` and the constant `ENDING_399`, and no test is removed or skipped; the register of checker changes gains this unit's entry, whose number the engine writes when the unit is merged; the catalogue map's row `T13` says what the banner now does and names the seven tests.

Its basis: founder 2026-09-24 · ruling 64 (exchange/RULINGS_2026-09-24.md:78): the hand may alter one of its own instruments once a door other than the alteration's maker has set the old checks on those bytes beside the new ones and found no check weakened and none bypassed; the register of checker changes records the alteration, it can be undone, and the founder later sees it among what he reviews · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 8315's report, `DOOR-BANNER-COPIES-ENDINGS-banner-r3-8315.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-BANNER-COPIES-ENDINGS-banner-r3-8315.md`, the checker the Landing-Basis rests on; the final maker's, `M-BANNER-COPIES-ENDINGS-words-8290-report.md`, the claim that door read; and a generated README.md in evidence/doors/banner-copies-endings-2026-11-14/ and in evidence/makers/banner-copies-endings-2026-11-14/. The records lane (ruling 279) carries 5 reports, 3 door and 2 maker or investigator, of the 8 other reports the hand saved and this manifest names as of this commit, in 1 pull request after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 5 files (3 door, 2 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. 1 carried record had the account's home directory written as `<HOME>` at carry (4 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256. No carried report is a save with withheld spans. Not carried: `M-BANNER-COPIES-ENDINGS-8280-report.md`, `DOOR-BANNER-COPIES-ENDINGS-cure-8293.md` and `DOOR-BANNER-COPIES-ENDINGS-banner-8306.md`, each named in the landing message with the hand's reason. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); it quotes in its writer's own words each carried report's refusal that holds a `**B<n>.` or `**B<n> — <words>.` heading, `DOOR-BANNER-COPIES-ENDINGS-ordinary-8284.md` and `DOOR-BANNER-COPIES-ENDINGS-bypass-8285.md`; `DOOR-BANNER-COPIES-ENDINGS-banner-8306.md`, not carried, ends REFUSED and is not quoted.

## 2026-11-14 — records landing: a joint records part, 92 reports of 2 units after their code landings (F-1 and F-B1, ruling 279)

31 reports on F-1 and 61 reports on F-B1; each directory written gets its own generated README: evidence/doors/f-1-2026-11-14/README-records-joint-2.md, evidence/makers/f-1-2026-11-14/README-records-joint-2.md, evidence/doors/f-b1-2026-11-13/README-records-joint-1.md and evidence/makers/f-b1-2026-11-13/README-records-joint-1.md; this part is none of the numbered parts of any one unit's records lane, so from 2026-11-14 the count of records pull requests each unit's code landing gave no longer counts every one, as each README here says. 7 carried records had the account's home directory written as `<HOME>` at carry (18 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256. No carried report is a save with withheld spans.

Its basis: founder 2026-10-14 · ruling 279 (exchange/RULINGS_2026-10-14.md:9): the code pull request takes two reports, and every other report follows in a records pull request · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the suite green, a checker that wrote none of it signs at this pull request, and this basis in the commit.

## 2026-11-15 — product landing: the F2 evidence names identify a test group and a source revision (F-2, unattended; no migration)

F-2 lands as a merged state: main at this landing's base merged with `codex/f-9001-record-name-correction` at `1bed91739` (2 commits over `f11c73332`; 1 file, +356 −0 over `f11c73332`). Correct historical evidence locators so a race test group and a source revision are described truthfully. Preserve the exact saved report bytes and headers while replacing the ambiguous live names. The checker moves, in the hand's words: Compare each live locator change with its immutable original, saved hash, author and position in the historical lane. Verify exact original custody and truthful code-basis exclusions. A fresh package and actual signature concern this correction alone; no old signature is reused.

Its basis: unattended · the founder's standing directive and the unit's authorization are in the campaign record; the engine's founder basis requires a numbered ruling in the repository · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 9107's report, `DOOR-F2META-banner-9107.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-F2META-banner-9107.md`, the checker the Landing-Basis rests on; the final maker's, `M-F-2-record-name-cure-9000-report.md`, the claim that door read; and a generated README.md in evidence/doors/f-2-2026-11-15/ and in evidence/makers/f-2-2026-11-15/. The records lane (ruling 279) carries 66 reports, 49 door and 17 maker or investigator, of the 70 other reports the hand saved and this manifest names as of this commit, in 2 pull requests after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 51 files (39 door, 12 maker or investigator); part 2, 15 files (10 door, 5 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-11-11-codex/` in its checkout. No carried record contains the home path of the account. No carried report is a save with withheld spans. Not carried: `M-F-2-g1-cure-9141-report.md`, `DOOR-F-2-g1-bypass-9135.md`, `M-F-2-main402-final-9001-report.md` and `DOOR-F2-banner-r3-9107.md`, each named in the landing message with the hand's reason. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); no carried report ends REFUSED.

## 2026-11-15 — product landing: one record counts each person a confession harmed as told first or held under one named reason, the card's return reads that record, and a confession a named human recalled no longer stops its correction from being confessed again (HR2-TELL-FIRST, ruling 216; no migration)

HR2-TELL-FIRST lands as a merged state: main at this landing's base merged with `claude/hr2-tell-first-recut-8297` at `fb5261199` (3 commits over `96f87e85c`; 6 files, +2,845 −95 over `96f87e85c`). `confession_told_first` reads one confession's sealed harmed set and counts each person as told first, when the wire reads them reached or a last-inch task of theirs on that notice is resolved by a name, or under exactly one reason: `last_inch_open`, `no_last_inch`, `never_sent`, `unreached`, or `reach_unreadable` when the set cannot be read. It returns counts only, and `told_first` is true exactly when nothing is held. `correction_holds`, the card's return, reads that record in place of its own copy of the rule, so the return and the console's holds read one law. On a harm-correction notice that has ended, `derive_unreached` reads a leg left ambiguous, or withdrawn at the end after its resend was sealed, as a closed leg whose outcome is unknown, so the last-inch sweep weighs that person by the rules it applies to any closed leg. The guard that refuses a second confession of the same correction no longer counts a prior notice a named human recalled to `withdrawn`. A new test module holds the unit's witnesses, and the map gains its rows. The checker moves, in the hand's words: None: no existing test, gate, checker or contract digest moves. The unit adds one test module, `packages/spine/tests/test_confession_told_first.py`, and the map gains its rows.

Its basis: founder 2026-09-30 · ruling 216 (exchange/RULINGS_2026-09-30.md:508): for a notice that a correction replaced, the founder chose a page that puts the correction on top and lets the replaced text appear under it, labelled as taken back, only after each person the correction names as hurt has heard of it before anyone else · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 8323's report, `DOOR-HR2-TELL-FIRST-banner-r3-8323.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-HR2-TELL-FIRST-banner-r3-8323.md`, the checker the Landing-Basis rests on; the final maker's, `M-HR2-TELL-FIRST-prep-8297-report.md`, the claim that door read; and a generated README.md in evidence/doors/hr2-tell-first-2026-11-15/ and in evidence/makers/hr2-tell-first-2026-11-15/. The records lane (ruling 279) carries 13 reports, 3 door and 10 maker or investigator, of the 34 other reports the hand saved and this manifest names as of this commit, in 2 pull requests after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 7 files (3 door, 4 maker or investigator); part 2, 6 files (0 door, 6 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. 10 carried records had the account's home directory written as `<HOME>` at carry (25 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256. No carried report is a save with withheld spans. Not carried: `DOOR-HR2-TELL-FIRST-bypass-6793.md`, `DOOR-HR2-TELL-FIRST-bypass-r2-7333.md`, `DOOR-HR2-TELL-FIRST-bypass-r3-7341.md`, `DOOR-HR2-TELL-FIRST-bypass-r4-7345.md`, `DOOR-HR2-TELL-FIRST-bypass-r5-7360.md`, `DOOR-HR2-TELL-FIRST-bypass-r6-8287.md`, `DOOR-HR2-TELL-FIRST-ordinary-6792.md`, `DOOR-HR2-TELL-FIRST-ordinary-r2-7332.md`, `DOOR-HR2-TELL-FIRST-ordinary-r3-7340.md`, `DOOR-HR2-TELL-FIRST-ordinary-r4-7344.md`, `DOOR-HR2-TELL-FIRST-ordinary-r5-7359.md`, `DOOR-HR2-TELL-FIRST-ordinary-r6-7386.md`, `DOOR-HR2-TELL-FIRST-precheck-6770.md`, `DOOR-HR2-TELL-FIRST-precheck-r2-6784.md`, `DOOR-HR2-TELL-FIRST-precheck-r3-7330.md`, `DOOR-HR2-TELL-FIRST-precheck-r5-7338.md`, `DOOR-HR2-TELL-FIRST-precheck-r6-7339.md`, `DOOR-HR2-TELL-FIRST-precheck-r7-7343.md`, `M-HR2-TELL-FIRST-6744-report.md`, `M-HR2-TELL-FIRST-r7-7320-report.md` and `M-HR2-TELL-FIRST-r8-7328-report.md`, each named in the landing message with the hand's reason. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); `DOOR-HR2-TELL-FIRST-precheck-r4-7337.md` and `DOOR-HR2-TELL-FIRST-precheck-r9-7372.md` end REFUSED with no `**B<n>.` or `**B<n> — <words>.` heading, retold by heading and last line; `DOOR-HR2-TELL-FIRST-bypass-6793.md`, `DOOR-HR2-TELL-FIRST-bypass-r2-7333.md`, `DOOR-HR2-TELL-FIRST-bypass-r3-7341.md`, `DOOR-HR2-TELL-FIRST-bypass-r4-7345.md`, `DOOR-HR2-TELL-FIRST-bypass-r5-7360.md`, `DOOR-HR2-TELL-FIRST-ordinary-6792.md`, `DOOR-HR2-TELL-FIRST-ordinary-r2-7332.md`, `DOOR-HR2-TELL-FIRST-ordinary-r3-7340.md`, `DOOR-HR2-TELL-FIRST-ordinary-r4-7344.md`, `DOOR-HR2-TELL-FIRST-ordinary-r5-7359.md`, `DOOR-HR2-TELL-FIRST-ordinary-r6-7386.md` and `DOOR-HR2-TELL-FIRST-precheck-r5-7338.md`, not carried, end REFUSED and are not quoted.

## 2026-11-15 — records landing: a joint records part, 75 reports of 2 units after their code landings (F-B1 and F-2, ruling 279)

20 reports on F-B1 and 55 reports on F-2; each directory written gets its own generated README: evidence/doors/f-b1-2026-11-13/README-records-joint-2.md, evidence/makers/f-b1-2026-11-13/README-records-joint-2.md, evidence/doors/f-2-2026-11-15/README-records-joint-1.md and evidence/makers/f-2-2026-11-15/README-records-joint-1.md; this part is none of the numbered parts of any one unit's records lane, so from 2026-11-15 the count of records pull requests each unit's code landing gave no longer counts every one, as each README here says. No carried record contains the home path of the account. No carried report is a save with withheld spans.

Its basis: founder 2026-10-14 · ruling 279 (exchange/RULINGS_2026-10-14.md:9): the code pull request takes two reports, and every other report follows in a records pull request · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the suite green, a checker that wrote none of it signs at this pull request, and this basis in the commit.

## 2026-11-15 — records landing: a joint records part, 82 reports of 2 units after their code landings (F-2 and F-3, ruling 279)

11 reports on F-2 and 71 reports on F-3; each directory written gets its own generated README: evidence/doors/f-2-2026-11-15/README-records-joint-2.md, evidence/makers/f-2-2026-11-15/README-records-joint-2.md, evidence/doors/f-3-2026-11-14/README-records-joint-1.md and evidence/makers/f-3-2026-11-14/README-records-joint-1.md; this part is none of the numbered parts of any one unit's records lane, so from 2026-11-15 the count of records pull requests each unit's code landing gave no longer counts every one, as each README here says. No carried record contains the home path of the account. No carried report is a save with withheld spans.

Its basis: founder 2026-10-14 · ruling 279 (exchange/RULINGS_2026-10-14.md:9): the code pull request takes two reports, and every other report follows in a records pull request · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the suite green, a checker that wrote none of it signs at this pull request, and this basis in the commit.

## 2026-11-15 — records landing: a joint records part, 14 reports of 1 unit after their code landings (F-3, ruling 279)

14 reports on F-3; each directory written gets its own generated README: evidence/doors/f-3-2026-11-14/README-records-joint-2.md and evidence/makers/f-3-2026-11-14/README-records-joint-2.md; this part is none of the numbered parts of any one unit's records lane, so from 2026-11-15 the count of records pull requests each unit's code landing gave no longer counts every one, as each README here says. 2 carried records had the account's home directory written as `<HOME>` at carry (5 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256. No carried report is a save with withheld spans.

Its basis: founder 2026-10-14 · ruling 279 (exchange/RULINGS_2026-10-14.md:9): the code pull request takes two reports, and every other report follows in a records pull request · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the suite green, a checker that wrote none of it signs at this pull request, and this basis in the commit.

## 2026-11-15 — product landing: on each beat a standing notice's audience is compared by identity with the audience its approval bound, and a change beyond the guard parks for a named human while nothing is applied or sent (RA-1, ruling 164; migration 0139)

RA-1 lands as a merged state: main at this landing's base merged with `claude/ra-1-cure-8298` at `5cf08f148` (23 commits over `c6663adb0`; 11 files, +2,118 −25 over `c6663adb0`). `packages/spine/notify/living_audience.py` runs inside the worker's last-inch organ, in its own catch, before the restore-reach sweep. On a fictional campus it compares each standing notice's audience as the mirror now reaches it, by member identity, with the audience its approval bound and still owes, both read in one repeatable-read, read-only snapshot. A change beyond the guard of GROUNDWORK §7d row six, in either direction, opens one task of kind `living_audience_parked` on the card if none is open, and seals an observation that carries counts only; a change inside the guard is sealed and nothing goes out to it. The migration adds the snapshot's recorded seeds and the notice's last recorded delta and its handled bit. The beat's report carries the pass's counts and notice ids under `living_audience` when something was recorded, parked, unobservable, errored or enclosed. The checker moves, in the hand's words: `packages/spine/tests/test_living_audience.py` and `packages/spine/tests/test_living_audience_cure.py` are new; no existing test or instrument changes.

Its basis: founder 2026-09-30 · ruling 164 (exchange/RULINGS_2026-09-30.md:317): the living-audience comparison is planned afresh, and this unit is that plan built: each standing notice's audience is compared with the one its approval bound, and a change beyond the guard is parked for a named human · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 8326's report, `DOOR-RA-1-banner-r4-8326.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-RA-1-banner-r4-8326.md`, the checker the Landing-Basis rests on; the final maker's, `M-RA-1-cure-r4-8298-report.md`, the claim that door read; and a generated README.md in evidence/doors/ra-1-2026-11-15/ and in evidence/makers/ra-1-2026-11-15/. The records lane (ruling 279) carries 8 reports, 4 door and 4 maker or investigator, of the 26 other reports the hand saved and this manifest names as of this commit, in 2 pull requests after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 7 files (4 door, 3 maker or investigator); part 2, 1 file (0 door, 1 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. 3 carried records had the account's home directory written as `<HOME>` at carry (6 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256. No carried report is a save with withheld spans. Not carried: `M-RA-1-6449-report.md`, `M-RA-1-r2-6462-report.md`, `DOOR-RA-1-precheck-r2-6477.md`, `DOOR-RA-1-ordinary-r2-6482.md`, `DOOR-RA-1-bypass-r2-6483.md`, `DOOR-RA-1-precheck-r3-6492.md`, `DOOR-RA-1-bypass-r3-6496.md`, `M-RA-1-r3-6489-report.md`, `DOOR-RA-1-precheck-r4-7009.md`, `M-RA-1-recut-r2-7378-report.md`, `DOOR-RA-1-precheck-r5-7396.md`, `DOOR-RA-1-bypass-r5-7406.md`, `DOOR-RA-1-ordinary-r5-7405.md`, `M-RA-1-cure-7409-report.md`, `DOOR-RA-1-precheck-r6-7419.md`, `DOOR-RA-1-ordinary-r6-7422.md`, `DOOR-RA-1-bypass-r6-8288.md` and `DOOR-RA-1-bypass-r7-8288.md`, each named in the landing message with the hand's reason. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); it quotes in its writer's own words each carried report's refusal that holds a `**B<n>.` or `**B<n> — <words>.` heading, `DOOR-RA-1-precheck-6460.md`; `DOOR-RA-1-ordinary-r2-6482.md`, `DOOR-RA-1-bypass-r5-7406.md` and `DOOR-RA-1-bypass-r6-8288.md`, not carried, end REFUSED and are not quoted.

## 2026-11-15 — product landing: the db-apply leg sends its first migration only once the scratch database answers on the server that stays (DB-APPLY-READINESS-RACE, ruling 64; register entry 66, no migration)

DB-APPLY-READINESS-RACE lands as a merged state: main at this landing's base merged with `claude/db-apply-readiness-8322` at `8b04398b3` (3 commits over `4c3a9b289`; 4 files, +204 −22 over `4c3a9b289`). The db-apply leg waits for the scratch `spine` database before it sends its first migration. It now waits for two answers in the same attempt: a query on `spine` over the container's socket, as before, and the same query over TCP to the container's own loopback address. The image's entrypoint creates `spine` on a temporary server that listens on no TCP address and then stops it; only the server started after that answers over TCP, so the first migration goes to the server that stays. The wait is the function `wait_for_spine` in `db/apply_harness.py`, which `main()` calls where the loop stood; it makes at most ninety attempts a second apart and, when none succeeds, prints the line the loop printed and the leg exits 1. The checker moves, in the hand's words: `packages/spine/tests/test_migrations.py` gains the class `TestScratchReadinessWait`, four tests, and no test is removed or skipped; the register of checker changes gains this unit's entry, whose number the engine writes when the unit is merged.

Its basis: founder 2026-09-24 · ruling 64 (exchange/RULINGS_2026-09-24.md:78): the hand may alter one of its own instruments once a door other than the alteration's maker has set the old checks on those bytes beside the new ones and found no check weakened and none bypassed; the register of checker changes records the alteration, it can be undone, and the founder later sees it among what he reviews · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 8328's report, `DOOR-DB-APPLY-READINESS-RACE-banner-r02-8328.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-DB-APPLY-READINESS-RACE-banner-r02-8328.md`, the checker the Landing-Basis rests on; the final maker's, `M-DB-APPLY-READINESS-RACE-8322-report.md`, the claim that door read; and a generated README.md in evidence/doors/db-apply-readiness-race-2026-11-15/ and in evidence/makers/db-apply-readiness-race-2026-11-15/. The records lane (ruling 279) carries the other 0 reports the hand saved and this manifest names as of this commit, 0 door and 0 maker or investigator, in 0 pull requests after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): . Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. 1 carried record had the account's home directory written as `<HOME>` at carry (1 substitution in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256. No carried report is a save with withheld spans. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); no carried report ends REFUSED.

## 2026-11-15 — product landing: the landing engine's gate verb leaves the spine-statespec leg to CI's shard jobs for a landing whose only change under .github/ is a declared pin, proved by a program that reads the workflow's job, step and block from the base's copy alone (GATE-PIN-ONLY, ruling 64; register entry 67, no migration)

GATE-PIN-ONLY lands as a merged state: main at this landing's base merged with `claude/gate-pin-only-recut-8318` at `be6ed1ae2` (4 commits over `1afecee3e`; 5 files, +462 −10 over `1afecee3e`). The gate verb leaves the spine-statespec leg to CI's shard jobs for a landing whose only change under .github/ is a workflow file whose whole change is declared pins, and that moves none of evals/run_evals.py, evals/statespec_shards.py and tools/landing/delegate.py. A program admits such a file only when it is a regular, non-executable file at both ends under one name; both blobs decode as UTF-8, hold no carriage return, tab or NUL, and have as many lines; every changed line is a line of an install command it finds in the base's blob, a step's run: block scalar whose first line that is neither blank nor a comment begins python -m pip install, with that line's backslash continuations; each changed line keeps its indentation and its other words in order, with its pin tokens in one run at the same place and no backslash before the last; no two pins of the install lines share a name once each is lower-cased and each run of hyphens, underscores and dots is read as one hyphen; and the pins the file adds and removes equal exactly the exact-pin requirement strings packages/spine/pyproject.toml adds and removes in its dependencies and optional dependencies, a removal only as the old version of a name it adds. Every other change under .github/, every move of those three files, and any doubt or exception keep the leg on this host. The checker moves, in the hand's words: The one checker this unit edits is the engine's own test module, packages/spine/tests/test_landing_engine.py: it gains two tests, a pins variant of its gated fixture with its helpers and a stage argument of gate_on, and it loses no test, marks none to skip and changes no existing test's body; the register of checker changes takes this unit's single entry at its end, after every earlier line, and its heading holds a provisional number, kept as written, while the landing note the merge appends after the entry numbers it.

Its basis: founder 2026-09-24 · ruling 64 (exchange/RULINGS_2026-09-24.md:78): the hand may land a change to one of its own instruments when, among the other conditions the ruling sets, a door of a vantage different from the first two, charged to enumerate every check before and after and to say whether any weakens or gains a bypass, has given its one-word verdict, the change is entered in the register of checker changes with its revert path, and the founder sees it afterwards in his digest; for this unit that door found one check weakened by design for one class only, the gate's local run of the spine-statespec leg for a landing whose only change under .github/ is a workflow file whose whole change pin_only admits as declared pins and that moves none of the files that define what the shard jobs or the delegated oracle run, which is left to CI's shard jobs under the unchanged poll, and found no other check weakened and none bypassed; the founder's choice that CI on the pull request is the gate, in place of the local full gate, is the ruling under which that run is left to CI · meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the oracle's verdict in the gate's capture and in CI; a checker that wrote none of it signed, door 8331's report, `DOOR-GATE-PIN-ONLY-banner-r4-8331.md`, SAFE, in this commit; and the basis declared here. This commit carries 4 files under rule 38 (exchange/STANDING_AUTHORITY.md:158), ruling 279's two reports: the signing door's, `DOOR-GATE-PIN-ONLY-banner-r4-8331.md`, the checker the Landing-Basis rests on; the final maker's, `M-GATE-PIN-ONLY-basis-8329-report.md`, the claim that door read; and a generated README.md in evidence/doors/gate-pin-only-2026-11-15/ and in evidence/makers/gate-pin-only-2026-11-15/. The records lane (ruling 279) carries 6 reports, 4 door and 2 maker or investigator, of the 10 other reports the hand saved and this manifest names as of this commit, in 1 pull request after this one, each part under the hand's 400,000-byte threshold under ruling 290 unless it is one file over it alone (the CI door's cap is 800,000): part 1, 6 files (4 door, 2 maker or investigator). Each carried file is the hand's saved bytes but for the redaction its header line discloses, read from the file of the same name at `exchange/session-2026-10-11-claude/` in its checkout. 3 carried records had the account's home directory written as `<HOME>` at carry (8 substitutions in all; ruling 287, its one substitution), each saying so in a header line, its README pinning the original's sha256. No carried report is a save with withheld spans. Not carried: `INV-GATE-PIN-ONLY-8197.md`, `M-GATE-PIN-ONLY-recut-8318-report.md`, `DOOR-GATE-PIN-ONLY-banner-r2-8325.md` and `DOOR-CI-418-libration-door.md`, each named in the landing message with the hand's reason. The landing message lists, each with its line, every ruling its own words cite (one named only inside a quotation or a pasted heading is not listed); no carried report ends REFUSED.
