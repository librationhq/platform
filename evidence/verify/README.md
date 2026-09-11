# `evidence/verify/` — the verification campaign, whole

## What these files are

On 2026-09-10 the founder ordered the architecture verified by trying to break it
rather than by re-reading the report. What that order produced is here: the
register of what the canon promises, the matrix that tried those promises at
their edges, the two independent doors that refused parts of it, the two cold
examinations of a stranger arriving at the repository, the runtime edge cases,
and every file those documents were written against.

They land under the **founder's ruling 3 of 2026-09-05**, the same ruling the
rest of `evidence/` lands under: the campaign's evidence belongs in the
repository, because a harness on another machine or a fresh clone had none of it.

**This directory is not classified by the window script that writes
`../doors/README.md`.** That script assigns a kind by filename prefix and refuses
a name it cannot place; nothing here answers to it, so these names are free and a
file added here does not have to be shaped like a door report.

## Who wrote each one — declared per file, not inferred

Every row below is read from the file's own head. Where a file declares no
author, this README says so and **does not guess**; the campaign's law is that a
coordinator's memory of its own hand is a claim, not a measurement.

| file | what it is | what it declares about its own hand |
|---|---|---|
| `PROMISES.md` | the register: 105 promises across 11 themes, each with its sentence, its `file:line` at `2961a1f`, and the hedge the canon states elsewhere. It extracts and cites; **it tests nothing and judges nothing** | *"Cartographer: Claude Opus 4.8, maximum effort (read-only)"* |
| `MATRIX.md` | the verification matrix: every promise tried, each verdict naming the artifact that produced it. A promise with no test is `NOT VERIFIED`, never `PASS` | *"Coordinator: Claude Fable 5.1"* |
| `READINESS.md` | the answer to *are we ready for the buildout*, per harness, and what its writer asks the founder for | **no author line.** Written in the first person and addressed to the founder. This landing does not claim to know whose hand typed it |
| `ENFORCEMENT-AUDIT.md` | what the code enforces versus what the prose states, verdict by verdict (`ENFORCED-IN-CODE` / `PARTIAL` / `STATED-ONLY`) | *"Auditor model: Claude Opus 4.8 (`claude-opus-4-8`)"*, *"Effort: high (max)"* |
| `DOOR-enforcement.md` | the independent refutation of that audit — it refused three of the audit's six findings as overstated | *"Door model: Claude Opus 5 (1M context)"*, *"Effort: maximum"*, *"I made none of this and I took the auditor's word for nothing"* |
| `DOOR-continuity.md` | the door on the continuity claim: does a pause travel to another machine? | *"Model: Claude Opus 5 (1M context)"*, *"Reasoning effort: highest"*, *"Role: independent door. I made none of this"* |
| `edge-cases.md` | four runtime edge cases, executed: the oracle gap between two Python versions, a manifest rename, clocks, and the placeholder guard | *"Model: Claude Opus 5 (1M context)"*, *"Effort: highest"*, run under `SPINE_TEST_WORKER=751` |
| `cold-exam-claude.md` | a cold boarding exam: an agent spawned with no history, given only the repository, asked ten questions and told to name what it cannot answer | *"Examinee: Claude Code (Opus), spawned as an unattended sub-agent, no human in the loop"* |
| `resume-exam.md` | can a fresh session resume *from the exact point*? Examined on a fresh clone of the remote | *"Examiner: unattended `claude-code` sub-session, no human present"* |

**A model name in a file's own head is that file's claim about itself.** No door
re-derived any of them, and this README does not either. `DOOR-enforcement.md`
and `DOOR-continuity.md` say in their own words that they made none of what they
judge; that is their claim too, and it is checkable only by reading them.

## `artifacts/` — what the documents were written against

25 files. They are raw: command output, probe scripts, diffs, transcripts. None
was edited after it was captured, and the one that is an excerpt says so.

- **`edge-t1-*`** (7) — the oracle gap: two probe scripts, the per-character and
  per-line diffs between a Python 3.12 / Unicode 15 reading of the tree and a
  3.14 / Unicode 16 one, the two probe digests, and the suite matrix.
  `unicode-table-3.12-vs-3.14.txt` is the two-line version banner behind it.
- **`edge-t2-*`** (3) — the manifest-rename arms: a door's exit-2 report, a
  header, and a brief, each from a synthetic arm built on top of `2961a1f`.
- **`edge-t3-clock-audit.py` / `.txt`** — the clock audit: every UTC ISO stamp in
  the landed tree paired with every bare date within ±3 lines, and every
  disagreement. This is the artifact behind the correction appended to
  `evals/records/door-d132-2026-08-26.md` by this landing.
- **`edge-t4-repo-guard-inventory.txt`** — every occurrence of the fill-marker
  regex in the landed tree, with what consumes each one.
- **`defect-A-selftest-green-over-red.txt`, `defect-B-state-reads-through-never-open-wall.txt`**
  — the two gravest defects, reproduced by the coordinator itself rather than
  taken on an auditor's word.
- **`continuity-pause-does-not-travel.txt`** — the measurement behind the
  continuity door.
- **`instrument-fresh-clone-empty-HOME.txt`, `instrument-fresh-clone-normal-env.txt`**
  — the instrument run on a fresh clone, once with `HOME` emptied and once not.
- **`codex-coldboot-prompt.txt`** and **three `codex-0.145.0-attempt*.txt`** — the
  cold-boot prompt, and three Codex CLI attempts of 2026-09-10 on three model
  names, **all three of which failed**. **Read the section below before you read
  these three as boots.**
- **`codex-coldboot-gpt-6-astra-answer.txt`, `codex-coldboot-gpt-5.6-sol-answer.txt`**
  — the two Codex cold boots that did complete, each the model's **final answer
  only**, ANSI-stripped, under a header saying so. Each runs whole, from its first
  line to its own `COLD BOOT COMPLETE`. The full transcripts are machine-local and
  are **not** landed.

## How to read one

1. **Find the verdict word, and read the line rather than the label.** The
   vocabulary is not a closed set: `PASS`, `FAIL`, `NOT VERIFIED`, `CONFIRMED`,
   `OVERSTATED`, `REFUTED`, `PARTIAL`, `CONFIRMED, one live defect` are all in
   use, and a document coins the word that fits what it found. To see the words
   actually here, and their counts today:

   ```sh
   grep -ohE '\*\*[A-Z][A-Z ,-]{2,}\*\*' evidence/verify/*.md \
     | LC_ALL=C sort | uniq -c | sort -rn
   ```

   `LC_ALL=C` is not decoration; this campaign lost a count once to a locale that
   collated distinct marks as equal. And that recipe finds only the **bolded**
   form: `REFUTED` is written inside sentences in these files rather than alone, so
   it appears **zero** times in that output. Drop the asterisks from the pattern
   to catch those too.
2. **Read the refusals first.** `DOOR-enforcement.md` and `DOOR-continuity.md`
   exist because somebody refused a finding, and that is where their value is:
   `grep -n 'REFUTED\|OVERSTATED\|COULD NOT VERIFY' evidence/verify/DOOR-*.md`.
3. **Follow the artifact.** Every verdict in `MATRIX.md` names the file that
   produced it. Open that file; do not take the row's word for it.
4. **`READINESS.md` last.** It is the shortest and the most compressed, and it is
   an answer to a question the founder asked — it is not the working.

## What a reader may conclude — and may not

**May:** that on 2026-09-10, against `main` at `2961a1f`, the agent each file
declares ran the commands each file shows and got the output each file records.
That a `FAIL` row in `MATRIX.md` is a promise the canon makes and something in
this set knocked down. That `DOOR-enforcement.md` disagrees with
`ENFORCEMENT-AUDIT.md` on three findings, and that the disagreement is left
standing rather than reconciled — the disagreement is the record.

**May not:** that `PASS` means the promise is true. A promise is `PASS` here when
one test tried it and the test held; a defect nobody thought to try passes
untouched, and `MATRIX.md`'s own rule — *a promise with no test is NOT VERIFIED,
never PASS* — is the honest half of the same sentence.

**Nor that a verdict here is final.** A finding that collides with a founder
ruling is a fork for the founder, never a fix by the hand that found it.

**Nor that any of this was verified on another machine or another harness.**
`READINESS.md` says the opposite in its first line and the limitation is the
largest hole in the matrix.

**Nor that a hedge is a conclusion.** These documents distinguish *consistent
with* from *caused by* on purpose. Carry a hedge verbatim if you quote one.

### The two `MATRIX.md` citations, and what each glob actually matches

`MATRIX.md`'s witness table names two Codex cold boots and cites them as
`artifacts/codex-*out5*` (the `gpt-6-astra` row) and `artifacts/codex-*sol*` (the
`gpt-5.6-sol` row). **Both witnesses are here; one glob resolves and one does
not.** Drive it rather than believe this paragraph:

```sh
find evidence/verify/artifacts -name 'codex-*out5*' | wc -l   # 0
find evidence/verify/artifacts -name 'codex-*sol*'  | wc -l   # 1
ls evidence/verify/artifacts/codex-*
```

- **`codex-*sol*` matches exactly one file** — `codex-coldboot-gpt-5.6-sol-answer.txt`.
- **`codex-*out5*` matches nothing.** The `gpt-6-astra` witness lands as
  `codex-coldboot-gpt-6-astra-answer.txt`, which that glob cannot see.

**Why the spelling misses.** Both globs were written against the names the two
runs had **on the machine that made them** — the answers' own headers record the
transcripts as `codex-coldboot-out5.txt` and `codex-coldboot-sol.txt`, so
`*out5*` and `*sol*` were exact there. What lands is named for the model instead,
and `sol` survives that rename while `out5` does not. **`MATRIX.md` is not
edited** — it is a campaign record this hand did not write, and a record amended
after the fact stops being a record. The correspondence is stated here.

Use `find`, not a `grep` for `out5|sol`: `edge-t1-isolate.py` carries `sol` inside
its own name and returns a false extra hit. That is the shape of the error this
whole section is about, and it caught the hand that wrote the section.

**WHAT THE TWO ANSWER FILES ARE, AND ARE NOT.** Each is the model's **final
answer only** — the last assistant message of a `codex exec` cold-boot run,
ANSI-stripped, ending at its own `COLD BOOT COMPLETE` line. Each carries a header
naming its model, sandbox, reasoning effort and session id, and stating that
**the full run transcript is machine-local and is not landed** (846,134 and
619,286 bytes). A reader may conclude what the model *answered*; a reader may
**not** reconstruct what it read, ran, or reasoned on the way — that is in the
transcript, and the transcript is not here.

**Both are whole.** Each begins at its answer's own first line and ends at its
own `COLD BOOT COMPLETE`, and each header says so. Neither is an excerpt, and
nothing in either was edited after it was captured.

**Separately, and not to be confused with these two:** `artifacts/` also holds
the cold-boot prompt and three Codex CLI 0.145.0 attempts of 2026-09-10 on
`gpt-6-astra`, `gpt-5-codex` and `gpt-5`. **All three end in a vendor HTTP 400
and none completed a boot** — the transcripts carry the errors verbatim. Those
three are failures, not witnesses, and no `MATRIX.md` row rests on them.

### One artifact no document names

`instrument-fresh-clone-normal-env.txt` is cited by no file here in any form; its
twin `instrument-fresh-clone-empty-HOME.txt` is the one `MATRIX.md` names. The
file is kept because it is the control the twin is read against, and a control
dropped for being uncited is how a measurement loses its baseline. Re-derive
which artifacts are named and which are not:

```sh
cd evidence/verify && for a in artifacts/*; do
  grep -qF "$(basename "$a")" $(ls *.md | grep -v '^README.md$') \
    || echo "not named by exact filename: $a"
done
```

**This README is excluded on purpose** — it names every artifact it discusses, so
including it turns the check into a check of itself. Driven in `zsh` and in
`bash`; both return the same ten.

That command reports **ten**, not one, and they sum: three
(`edge-t1-probe.py`, `edge-t1-isolate.py`, `edge-t1-probe-py314-unicode16.json`)
are named in `edge-cases.md` under another form — the first two under the names
they carried in the throwaway clone, the third by its suffix — and all thirteen
`edge-t*` files are claimed collectively by that file's own *"Artifacts:
…/artifacts/edge-t\*"* line. **Six** are the `codex-*` set of the section above:
the prompt, the three failed attempts, and the two answer files, which no
document names because `MATRIX.md` cites them by the globs that section drives.
The remaining one is `instrument-fresh-clone-normal-env.txt`. **3 + 6 + 1 = 10.**

## Nothing here was withheld, and one file carries a marked redaction

**No file was withheld from this directory.** The repository's person-data guard
(`packages/spine/tests/test_fictional_register.py`) was run against these bytes
before this landing opened and refused none of them.

The redaction this landing did have to make is **not in this directory**: it is in
the section appended to `../identity/harness/research/probe-best-after-ci.md`,
where one ten-digit GitHub review id is written with a middle dot after its fifth
digit because the guard reads a bare ten-digit run as a telephone number. That
file says so under the appended heading, in the form the same file already used
when it landed. **A record is not edited to make a test pass** — where the guard
forces a change, the change is marked in the record itself and named here.

## Counted here, with the definitions

**34 files besides this README, measured 2026-09-10** — 9 documents and 25
artifacts. *Definition: every file in this directory and its `artifacts/`
subdirectory except this README.* **Re-derive rather than believe this line**,
because a count of a directory that can grow is a lie waiting for the next
landing:

```sh
find evidence/verify -type f ! -name README.md | wc -l    # 34
ls evidence/verify/*.md | grep -vc README                 # 9
ls evidence/verify/artifacts | wc -l                      # 25
```

**9 + 25 = 34.** A split that sums is not a check — the whole of the section
above exists because two globs were driven against the directory and one of them
still misses. Run the commands.
