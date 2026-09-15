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

## 2026-09-15T23:22:57+0530 · claude-code · landing

- **commit** `eb18e29` — `git rev-parse --short HEAD` at the moment this entry was
  written, on `main`.
- **tree** `clean at eb18e29 when this landing opened`
- **what was done** A model's paraphrase gets a home a shred can reach. `spine.ai_runs`
  is immutable at rest — `0007` R4 makes UPDATE and DELETE both RAISE — while
  `envelope.shred_envelope` scrubbed exactly `spine.reports.content_text`, so
  `understand/runs.py::record_step` withheld prose entirely rather than write bytes a
  member could never erase.
  `db/migrations/0124_a_shreddable_home_for_ai_prose.sql` adds `spine.ai_prose`, keyed on
  the run and carrying the ancestor report's `card_id` and `person_ref`, deliberately
  outside `0007` R4's immutable class and RLS-enabled, RLS-forced and tenant-isolated
  like every person-bearing sibling. `envelope._CONTENT_OF_CLASS` gains an `ai_prose`
  entry whose scrub is the same rule as `report_content`'s, and `shred_envelope` now
  erases the whole (tenant × person × card) slice rather than the single envelope it was
  handed — so the one act that erases a report erases the paraphrase of it, with no
  second call for a caller to remember. `record_step` writes the withheld prose to that
  store in
  the shape it was removed from, under a commitment computed by the salted house
  primitive `envelope.content_commitment` and sealed into the unerasable row; it
  withholds exactly as before whenever `source_refs` resolves to no report or to more
  than one (card × reporter) slice. `console.card_evidence` folds the prose back under
  `_prose`, with all four of `0030`'s withholding arms byte for byte unchanged. A third
  door drove one residual in that fold live, and it is disclosed rather than cured: when
  a run's `output` is a NON-OBJECT jsonb AND a prose row exists, `claim` becomes an
  ARRAY — `'[1,2]'` yields `[1, 2, {"_prose": …}]` — because the `WHEN p.run_id IS NULL
  THEN a.output` arm guards only the no-prose case, which is the hazard `0124:139-146`
  names in its own comment. It is NOT reachable through `record_step`, which always
  writes an object `output` (a pydantic `model_dump(mode="json")`) and only then inserts
  the prose row in the same transaction, and `queue.py:427` types `claim` as `object |
  None` and assumes no shape; but `0028`'s own `EvidenceRow` note (`queue.py:420-426`)
  says a non-object `output` HAS
  occurred in this system before, so the pairing is one hand-written row away. Closing
  it needs a third `WHEN jsonb_typeof(a.output) <> 'object' THEN a.output` arm in a
  later forward migration, or a CHECK on a table that is immutable at rest — both the
  founder's to rule, for the same reason this package refused to widen
  `ensure_envelope`.
  Both new set-computing readers call the one guard: the widened `shred_envelope`
  resolves the slice with a `fetchall` over `spine.dek_registry`, and
  `runs.py::_prose_slice` resolves the ancestor's (card × reporter) with a `fetchall`
  over `spine.reports`. Each calls `packages/spine/tenancy.py`'s comparing half first,
  because each seam is handed its tenant by its caller. Neither is EXEMPT: where RLS
  binds, a mismatched session makes each read EMPTY — a shred that erases nothing, a
  paraphrase silently withheld — and where it does not bind, each read succeeds against
  whatever campus it was handed.
  Two production defects the round-7 doors drove are cured here, neither a sentence
  defect. A SEALED CALLER'S ARITY: 0124's first cut widened `runs.py::_withhold_prose`
  from two values to three and updated the three callers inside that file, leaving the
  two outside it unpacking two — `understand/prompts.py:631`, the ratified renderer
  `prompts_for` reaches on every pass, and `tests/test_client.py:855`. Driven,
  `test_client` + `test_prompts` printed `Ran 70 tests` · `FAILED (errors=23)`, every
  one `ValueError: too many values to unpack (expected 2, got 3)`, against the same
  modules `OK` at base. `prompts.py` is SEALED (`tools/session.py:115`) and its header
  is the founder's ratification ruling, so the caller cannot be edited to meet a new
  arity — which means the arity was never the thing to change. `_withhold_prose` is
  restored to its `eb18e29` two-value contract and the prose-keeping shape lives beside
  it as `_withhold_and_keep_prose`, which `record_step` calls and to which
  `_withhold_prose` delegates — a third door measured that the word "only" was false
  there, the delegation itself being a call; the two-value seam
  DELEGATES to it rather than restating it, because `prompts.py:606`'s ratified law is
  that the prose is withheld "THROUGH `runs._withhold_prose` ITSELF … The same function
  the seal uses does it here, recursively, so the two can never disagree about what
  prose is" — a copy would have made that law false. The two modules now print
  `Ran 70 tests … OK`. A MEMBER'S ERASURE USED TO BREAK THAT CARD'S UNDERSTANDING PATH
  FOREVER: `shred_envelope` marks the whole slice shredded, `ensure_envelope` looks a
  slice up with `AND shredded_at IS NULL` and INSERTs when it finds none, and
  `dek_envelope_unique` does not exclude shredded rows. Both ingredients are
  pre-existing and byte-identical at `eb18e29` — the lookup and the constraint, the
  module's own docstring's wording; `shred_envelope`'s marking statement DID move,
  from `dek_id = %s` to `dek_id = ANY(%s::uuid[])`. 0124 adds the PATH, so after it the
  member's own erasure
  guarantees the `ai_prose` envelope is shredded and every later U-step on that card
  raises `UniqueViolation` permanently, failing closed to `triage_review` on a path with
  no human in it (`worker.py::_pending_cards` carries no shredded-card exclusion).
  Driven live, before and after. The cure is this module's own law — where there is no
  shreddable home, WITHHOLD — scoped to the `ai_prose` class on that card, which a
  third door measured and which is said here rather than letting "no shreddable home"
  read wider: an erasure landing before the first U-step marks no `ai_prose` envelope
  shredded, because none exists yet, so a later U-step mints one and stores — prose
  that stays erasable, since `shred_envelope`'s slice query carries no `shredded_at`
  filter and a re-shred of her report envelope reaches it, and which is not the P0's
  shape. Keying on ANY shredded envelope in the slice is a behaviour change to the
  withholding rule, the founder's to weigh, so the guard is NOT widened here. As
  shipped it is collapsed into the same `None` `_prose_slice` already answers an
  unresolvable ancestry with. `ensure_envelope` and the constraint are
  untouched, because `intake.py:155` shares that primitive and widening it is the
  founder's to rule.
  It has a witness now — the thing both round-8 doors refused over: `runs.py` gained 84
  lines including that branch while `test_understand.py` had not moved, so deleting the
  guard left every test green, and the repository's own law in a file this package edits
  is that "an anchor that lives only in prose is one nobody recomputes". The sixth
  witness sits beside the others in `test_understand.py::RunEnvelopeTest`, on their
  own fixture: shred, seal again on the same card, assert no raise, no second
  `spine.ai_prose` row, no `_prose_commitment` but `rationale` in `_prose_withheld`, and
  — the leg that catches a guard written too wide — that a different reporter's prose on
  that card still stores. Can-it-fail both ways: with the branch disabled it fails on
  `UniqueViolation` on `dek_envelope_unique`; with the guard widened past the
  (person × card) slice it fails on the last assertion instead. The re-drive set is DERIVED
  rather than chosen around the files
  this package changes — every importer of the one symbol whose shape it moves
  (`_withhold_prose`, whose shape an earlier cut moved and this one RESTORES, named by
  the round-7 banner door's refusal rather than by a sweep of mine — an AST comparison
  of every `def`/`class` in the four changed modules against `eb18e29` shows the
  shipped package reshapes no pre-existing symbol at all; `git grep -l` at base names
  `prompts.py`, `test_client.py`, `test_prompts.py`, `runs.py` and `fix_plan.md`), the TEN
  modules the round-7 code door's own
  `rglob`/DERIVED sweep returns — re-derived here, nine of which genuinely walk the
  tree while `test_suite_integrity` enters on a prose match — plus four more that came
  from that round's required list, the package's own four test modules, the one suite
  outside those three that imports `store.envelope` (`test_intake`), and
  `test_taxonomy`, `test_triage` and `test_session_tool` carried forward rather than
  pruned — both labels narrowed this round, because a label claiming every importer of
  a changed module covers eighteen suites and not one, and of the three carried only
  `test_taxonomy` is a caller (of `record_step`); `test_triage` and `test_session_tool`
  entered earlier rounds' sets on text matches they do not import — the last two
  groups stated because a round-9 door re-derived the set from the first three and
  reached twenty, not the twenty-two of the five groups, the set being wider than its
  stated rule and never
  narrower. The set is still not every importer, and that is said rather than implied:
  by AST, eighteen suites import one of the three changed production modules, ten are
  among the twenty-three and eight are not (`test_api`, `test_model_routing`,
  `test_pii`,
  `test_provider`, `test_provider_health`, `test_runs_domain_separation`, `test_spend`,
  `test_walk_front`), of which a round-10 door drove four green and four were not
  driven. That door counted ten outside by `git grep -l`; the two it adds name
  `understand.pipeline` in prose and import nothing this package changes.
  The gate found the one no derived set could: the whole oracle went RED on
  `packages/spine/tests/test_tenant_coherence.py`, a census over the live schema that
  imports nothing this package changes and walks no tree, `FAILED (failures=3)` in
  shard 5 of 6. The first failure was a real hole in this landing's own migration —
  0124's `ai_prose`→`ai_runs` edge was single-column into a tenant-scoped table, the
  shape `0004` was written to destroy, and RI checks bypass RLS — so 0124 now carries
  the composite `(tenant_id, run_id)` edge and the `ai_runs_tenant_run_key UNIQUE`
  the edge resolves against, with `run_id` still the primary key. The other two are
  that file's dated pins, extended in its own voice with 0124's edges and the reason,
  never by widening a tolerance: the governed foreign-key floor 33 → 35 and the
  internal RI trigger count 336 → 348, each derived by measuring which constraints
  the tests' own queries count. The module joins the package and the set as (f), which
  no rule above reaches — it enters because the gate found it; its whole
  shard was re-run — `Ran 355 tests … OK`, the same 355 the RED capture reported. And it
  is the SECOND time the whole oracle has found what a derived set did not reach: the
  first was round 7's `test_EVERY_SET_COMPUTING_READER_CALLS_THE_ONE_GUARD`, whose
  module `test_tenancy_guard` is in this set only through criterion (b), the round-7
  code door's sweep that finding produced.
  Seven tree-walkers are outside it, not one — by AST over `packages/spine/tests` for a
  module that resolves the repository root and globs or walks it — the inside-the-set
  total is left UNCOUNTED here, because three instruments implementing those same words
  returned three different totals, and they differ only INSIDE the twenty-three: on
  `test_suite_integrity`, which resolves the TESTS directory rather than the repository
  root, and on `test_session_tool`, which binds `_REPO` from three `dirname`s and
  `os.walk`s two subtrees, so a pattern keyed on a bare `REPO` misses it. EVERY ONE OF
  THEM RETURNS THE SAME SEVEN OUTSIDE, which is the half that governs coverage:
  `test_adapter_sources`, `test_console_design`,
  `test_console_freeze`, `test_console_lexicon`, `test_console_panel_sentences`,
  `test_fictional_register` and `test_readability_floor`. Four walk `web/src` only, over
  `.ts`/`.tsx`, which this package does not touch; `test_adapter_sources` globs
  `session/harness/*.md`; `test_fictional_register` walks every top-level directory and
  its subject includes this package's new `example.edu` fixtures; and
  `test_console_lexicon` globs `db/migrations/*.sql`, THE ONE DIRECTORY THIS LANDING
  GROWS — it reads every migration's `CHECK` verbs and every migration's string
  literals, and `0124` adds NEITHER — it carries no `CHECK` at all and seeds no
  `spine.event_literals` row, its only `INSERT` being the `schema_migrations` stamp, so
  BOTH derivations are unchanged by it; it is driven because it globs the directory this
  landing grows, not because it reads new words from it. A round-9 door drove
  `test_fictional_register` at `Ran
  12 … OK`; a round-13 banner door found `test_console_lexicon` and drove it at `Ran 17
  … OK`; a round-13 code door's report named six of the seven under "tree-walkers
  outside the set" and COVERED the seventh, `test_adapter_sources`, inside its shard-1
  run: that door derived `test_migrations` into shard 1 of 6, twenty modules, and
  `test_adapter_sources` sits in that same shard — a membership any reader can recompute
  from `evals/statespec_shards.py`'s own `partition()`, so THE STEP from that door's
  shard-1 run to this module's coverage rests on nothing the repository does not hold —
  while what that report itself named, and how it sharded, stand on that report, which
  is outside the tree. This clause's earlier form was that door's OWN loose wording,
  carried over unchanged from its round-14 report; the correcting came a round
  later, in round 15, at that door's own request — which is the order those two steps
  happened in. All seven
  are driven here,
  serially on one worker under `python3.14`: `test_adapter_sources` `Ran 17 … OK`,
  `test_console_design` `Ran 20 … OK`, `test_console_freeze` `Ran 15 … OK`,
  `test_console_lexicon` `Ran 17 … OK`, `test_console_panel_sentences` `Ran 16 … OK`,
  `test_fictional_register` `Ran 12 … OK`, `test_readability_floor` `Ran 4 … OK`. The
  earlier form of this sentence said ONE, and a closed count at the end of this
  landing's central disclosure is the count that most has to be right. Twenty-three
  in all, `Ran 749 tests in 561.656s … OK` under `python3.14`
  at `SPINE_TEST_WORKER=3020`. Four of the twenty-three import under `python3.12`, which
  carries neither `psycopg` nor `pydantic` here; two pass and two fail identically at
  `eb18e29` with no package applied, so those two are the missing dependency and not
  this landing.
- **what this entry corrects** The interim cure's own stated cost — *"an operator in
  `triage_review` cannot yet be shown a step's rationale, because there is nowhere
  shreddable to put it"* — is paid back, and three clauses that justified a refusal by
  "this module has nowhere shreddable to keep them" (`understand/runs.py`'s invented-leaf
  refusal and its two citations in `understand/pipeline.py`) are struck rather than left
  to age: the home exists, and the refusals now stand on the reason that outlives the
  storage question. Two counting anchors moved and are re-pinned with their measurements
  rather than adjusted quietly: `ENABLE ROW LEVEL SECURITY` over the comment-stripped
  migration corpus goes 55 → 56 in `test_migrations.py`, and 52 of 66 `spine` tables
  carry RLS live with 52 FORCE; `test_access_matrix.py`'s surface count goes 75 → 76
  with the sentence the failure message asks for, dated 2026-09-15 — this landing's own
  commit date, which every dated stamp this package adds now carries: a banner door and
  a third door each measured the convention — for the twelve most recent `⟢` heads in
  `fix_plan.md`, 12 of 12 match their introducing commit's authored date — so the banner
  head, this file's move date and `test_migrations.py`'s `52 of 66` were levelled from
  2026-09-13, while the `ruling 25 of 2026-09-13` citations keep the RULING's own date.
  A third door's hedge is carried in its own words: the `52 of 66` stamp is "arguably a
  measurement date, which may lawfully precede the landing". It is levelled anyway, so
  one landing carries one date. The ALWAYS-trigger anchors do NOT move — 62
  in text, 57 live; the new table is outside the immutable class on purpose.
  `test_console.py`'s catalogue pin of the console owner's
  base-table columns gains `spine.ai_prose` as `{run_id, tenant_id, prose}` — that
  entry's comment placed `spine.dek_registry` four entries up where the dict, counted
  in place, puts it two, and the round-7 code door read it in place;
  `person_ref` and `card_id` are withheld from the DEFINER itself, on `0021`'s rule for
  reporter identity and `0028`'s for a ref that can name a card the viewer may not see.
  `0124` is FORWARD-ONLY and its header says so in those words: this repository has no
  down-migrations, and the honest undo is a later forward migration that drops the table
  and removes the class entry in the same change. One more clause was half-true
  when it was written and is now whole: the widened resolution query uses `IS NOT
  DISTINCT FROM` for the card, but both scrubs still match it with a plain `=`, so a
  card-less slice (S7-1's
  un-anchored appeal) is RESOLVED and then REFUSED at the rowcount rather than erased.
  `report_content`'s `=` is byte-identical at `eb18e29` — this landing neither caused
  it nor cures it — while `ai_prose`'s is NEW here, written to that same shape so the
  two stay one rule rather than two that can drift. It fails in the safe
  direction, and no path reaches it today, because both
  registry writers pass a real card and `spine.ai_prose.card_id` is NOT NULL by
  `0124`. The comment beside it stated only the first half, which would have read as
  end-to-end handling; it now states both.
- **what is next** The docket entry this closes named the ceiling it was landing under —
  *"it must land before the pipeline meets real content, which costs nothing today
  because nothing runs"* — and that ceiling still holds: there is no production caller of
  `shred_envelope`, so the erasure act this landing widens is exercised by the suite and
  by nothing else yet. Ruling 25 of 2026-09-13 — recorded in
  `exchange/STANDING_AUTHORITY.md` among the session rulings the hand wrote down,
  not among the six he was asked closed questions on — put this ahead of docket item
  1; item 1 is F-010 (A), routing seals the leaf, and its briefs are
  `evidence/briefs/arc-f010a-dispatch-prompt.md` and
  `evidence/briefs/door-f010a-prompt.md`, both scrubbed against an older main and needing
  re-derivation against HEAD before dispatch. Three things this landing deliberately did
  not do, each left to a hand that can rule on it: `session/STATE.toml` gains no row,
  because the docket rows there are the founder's numbered order and this item is not one
  of them; the card-less scrub is not built, because moving those two
  statements to `IS NOT DISTINCT FROM` is a behaviour change to a destructive
  primitive; and `db/apply_harness.py`'s new §4c probes were written but not RUN, because
  the harness names a fixed scratch container (`db/apply_harness.py:107`,
  `CONTAINER = "spine-scratch-pg"`) that a concurrent hand would collide with — every
  assertion in them was instead witnessed live against a worker-isolated database built
  from migration zero. The landing's basis is UNATTENDED, RULING 19 — the trailer reads
  `unattended · ruling 19 · exchange/STANDING_AUTHORITY.md at eb18e29 · banner door and
  code door, both SAFE TO LAND on earlier bytes, carried verbatim into evidence/doors/`,
  and UNATTENDED is NOT ruling 19's word — ruling 19 in `exchange/STANDING_AUTHORITY.md`
  reads "The hand lands without asking when all three hold" — it is the basis vocabulary
  of restraint's deterministic checker for a landing the hand makes under ruling 19
  without the founder's dated live word, and the trailer token itself stands: that
  checker takes `founder
  <YYYY-MM-DD>` or `unattended` and nothing else, and it refused an earlier form of this
  trailer that began `ruling 19 ·`. Ruling 19 is recorded in
  `exchange/STANDING_AUTHORITY.md` at this landing's base: two checkers
  that built none of this each signed SAFE TO LAND, and both reports land with it
  verbatim and unedited at `evidence/doors/banner-door-p0-prose.md` and
  `evidence/doors/code-door-p0-prose.md`, with `evidence/doors/README.md` re-derived
  over them by the campaign's shared generator. Each carried report states a model and
  an effort as bare fact — `Model: claude-opus-5 · Effort: maximum`, at line 3 of each —
  without saying whether the model was read back from the harness's own answer or taken
  from the request, which is the distinction §4.7(7) asks for. Nothing retrievable at
  this commit establishes either, so those two lines are carried as THE REPORTS' OWN
  WORDS and not as an established fact about what judged; they are not amended to say
  so, because amending them would falsify the verbatim-and-unedited claim above. The
  same holds for the hand that built this, and the hand is the SESSION rather than any
  one model in it: this landing is gated from Claude Code session
  `session_01RBrvKWgA736kcFfRnNATCt`, with Fable 5.1 orchestrating and its maker and its
  doors Opus 5 subagents at requested effort, which is why the attribution trailer reads
  `Co-Authored-By: Claude Fable 5.1`. Model and effort are REQUESTED, NOT MEASURED for
  every one of them.
  Those two paths are COUNTED,
  never digested, which is the round-7 code door's second refusal: the window pinned
  all eleven package files of that day by digest, and a digest is the wrong instrument
  for those
  two — it would have to be computed before the bytes exist wherever a carried report
  is ever replaced, and a table signing a report beside it would need its own digest
  inside that report, which does not terminate. The window now pins TEN and
  checks the two carried paths for presence and for a verdict — the last non-empty line,
  `*`/`_` and whitespace stripped, ending `SAFE TO LAND`, with `NOT SAFE TO LAND`
  excluded first, which is the campaign's `build/coordinator/post-door-reports.sh` —
  outside this repository, like the window itself — copied character for character. The
  five-statement shred log and the 176 → 189 / 603 → 618 line citations
  this entry carried last round described a report that no longer lands and are struck
  rather than re-pointed. And the docket close is an APPEND, not a tick:
  `exchange/THE_HANDOFF.md` §4.7(1) makes `fix_plan.md` append-only ("zero deletions,
  every base line present in order") and all eight prior landings carry −0, while the
  window rewrote `- [ ]` to `- [x]` in place — `+169 −1` as the round-7 banner door
  measured it. The base entry is now left byte-for-byte and the close is a new line
  above it; driven at base, §2c produced −0 with all 22,137 base lines present in order.
  Neither door signed these exact bytes:
  the banner door signed the round-2 texts, round 3 cured the four non-refusing
  findings it left, the code door signed the round-3 bytes, and the rebase from
  `0358020` onto `eb18e29` moved them a third time (`6d36d0a2dfcbd5a6`, the bytes both
  doors judged in round 4), and the H-1, H-2 and H-3 cures moved them a fourth,
  this tenancy-guard cure a fifth, the round-7 doors' two refusals a sixth, and the
  round-8 doors' a seventh. Both
  reports still measure against
  `0358020`, the base each actually read, and say so in their own headers — a maker
  does not restate a checker's measurement against a tree the checker never saw. The
  verdicts on these exact bytes are the doors' own later reports, which are not
  in this repository and cannot be: carrying a door report in changes the package that
  report describes, so a carried report necessarily predates the package containing it
  and the regress has no fixed point. The gap is stated with its digests rather than
  closed, and no door has judged it a reason to hold, and those verdicts live outside this
  repository — neither
  carried report judges it, which the round-7 banner door measured and this
  sentence no longer claims.
