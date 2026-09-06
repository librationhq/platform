# `evidence/doors/` — the independent verifications

## What these files are

Nothing in this campaign checks itself. Every artifact is made by one agent and
verified by a **different** agent that made none of it. That second agent is
called a *door*, and the files here are what the doors wrote.

A door is dispatched with a brief (its brief is in `../briefs/`), given only the
landing and the repository, and told to drive every claim against the tree rather
than believe the document. It returns a report in a fixed shape: the claims it
was asked to check, one at a time, each with the command it ran and the output it
got, then a verdict.

Five kinds are here:

- **records doors** (`records-door-115.md` … `-118.md`,
  `freeze-remainder-records-door-114.md`, `door-manifest-rows-report.md`) — check a
  landing against the pull request it opened: every added line, every count, every
  cited path. **The kind is the method, not the landing**: of the **six** that came
  with the evidence migration, **five** door a landing whose diff contains source
  files (three more arrived with the architecture landing, making **nine** in the
  table below — the criterion below is a dated derivation over the original six) — every one except the
  door on pull request #113, whose diff is two records files and nothing else —
  and they are records doors because of how they check, not because of what the
  landing touched. *(Criterion, so the number can be re-derived rather than
  believed: `git show --name-only --format= <sha> | grep -cE '\.(py|sh|ts|tsx|sql)$'`
  over `b1084c1 ec5fb3d e5291be c1e30c2 d176d10 b677677` — the five merge commits
  and the branch head of #117, which closed unmerged and has no merge commit —
  returning 0, 2, 3, 1, 1, 1 in that order. An earlier draft said **two**: two
  examples a door had named without labelling them a sample, which this hand then
  wrote down as a count of the population, in the sentence that establishes how
  the population is classified. **An example offered without its population is an
  invitation to miscount, and the hand that copies it inherits the error.** The
  door found it when asked to drive the cure rather than accept it.)*
- **banner doors** (`banner-door-*.md`, `freeze-remainder-banner-door-report.md`)
  — check only the `fix_plan.md` banner: does every sentence in it survive being
  driven against the repository? A banner door refuses sentences, not landings.
- **code doors** (`freeze-remainder-door-report.md`, `-round2.md`) — check the code
  a landing changed.
- **cold exams** (`cold-exam-run1.md`, `-run2.md`) — an agent given nothing but the
  boot command and the file it names, asked to answer a fixed set of questions and
  say which it cannot. These are how the boot package was tested on minds with no
  history.
- **architecture doors** (`arch-door-*.md`) — check a landing's *design* rather
  than its records or its code: whether the door file carries state it should not,
  whether the instrument measures where a document would have remembered, whether a
  claim about one harness survives being read on another. They are the kind this
  landing added, and the reason the list above says five and not four.

## How to read one

1. **Find the verdict.** `grep -in 'verdict' <file>` — **case-insensitively**, because `records-door-115.md` writes `**Verdict: SAFE.**` and the case-sensitive form returns nothing for it. Read what it returns rather than counting it. **Both cold exams render no verdict of their own** — a cold exam answers questions. There are **two** case-sensitive forms and they behave differently, which an earlier draft of this paragraph ran together: `grep -n 'verdict'` misses **four** files (`door-manifest-rows-report.md`, `freeze-remainder-door-report-round2.md`, `freeze-remainder-records-door-114.md`, `records-door-115.md`) and misses **neither** cold exam; `grep -n 'VERDICT'` misses exactly **two**, `cold-exam-run2.md` and `records-door-115.md`. It is the **uppercase** form under which one cold exam misses and the other matches — `cold-exam-run1.md` matches because it **quotes another door's verdict verbatim** inside a blockquote, in that uppercase form. **A records door refused the earlier draft for telling that story against the lowercase form, which does not produce it: the claims were true of a command this file never gave.** Either way `records-door-115.md` is missed by both, because it writes `**Verdict: SAFE.**`, and the case-insensitive form matches every file in the directory, including prose about the word. **Neither count is the answer; the lines are** — and an earlier draft of this very paragraph said *one* file renders no verdict, a count taken from the grep's miss list rather than from reading what it returned. Both facts were found by running this recipe over every file and reading the output, which is the only way either would have been. The vocabulary is
   `SAFE` / `DO NOT LAND` / `BANNER REFUSED` for the landing-level call, and per
   item `VERIFIED`, `REFUTED`, `FLAGGED`, `CONFIRMED`, `COULD NOT VERIFY`,
   `NOT ANSWERABLE`.
2. **Read the refutations first.** A door's value is in what it refused, not what
   it passed. `grep -n 'REFUTED\|COULD NOT VERIFY\|NOT ANSWERABLE' <file>`.
3. **Follow the drivers.** Each item names the command that produced its answer.
   Re-run it against the tree; that is the point of the format.

## What a reader may conclude — and may not

**May:** that on the date of the report, that agent ran those commands against
that tree and got that output. That a `REFUTED` item is a claim the campaign made
and a door knocked down — several of this campaign's corrections exist only
because a door refused a sentence.

**May not:** that `SAFE` means correct. A door verifies the items in its brief; a
defect nobody thought to ask about passes untouched, and the reports say so in
their own words. **Nor that a door's finding is final** — a finding that collides
with a founder ruling is a fork for the founder, never a fix by the door, and
some items here were later overruled. The `COULD NOT VERIFY` and `NOT ANSWERABLE`
lines are load-bearing: they mark where the record genuinely stops.

**Nor that a door's hedge is a conclusion.** These reports distinguish
"consistent with" from "caused by" deliberately. Carry the hedge verbatim if you
quote one; this campaign has already lost a fact to a hedge that did not survive
two relays.

## Counted here, with the definitions

**24 files, measured 2026-09-06.** *Definition: every `.md` in this directory except
this README; one file per door run.* **Re-derive rather than believe this line** —
`ls evidence/doors/*.md | grep -vc README` — because a count of a directory that
grows is a lie waiting for the next landing. The kinds below are assigned by
filename prefix, and the window script that writes this section refuses to run if
it meets a name it cannot place, so the table cannot silently omit a file.

| kind | count | files |
|---|---|---|
| records doors | 9 | `door-manifest-rows-report`, `freeze-remainder-records-door-114`, `records-door-115`, `records-door-116`, `records-door-117`, `records-door-118`, `records-door-119`, `records-door-120`, `records-door-121` |
| banner doors | 6 | `banner-door-evidence-cures`, `banner-door-evidence`, `banner-door-handoff-cure`, `banner-door-handoff`, `banner-door-letter-records`, `freeze-remainder-banner-door-report` |
| code doors | 2 | `freeze-remainder-door-report-round2`, `freeze-remainder-door-report` |
| cold exams | 4 | `arch-cold-exam-codex-run1`, `arch-cold-exam-codex-run2`, `cold-exam-run1`, `cold-exam-run2` |
| architecture doors | 3 | `arch-door-cures`, `arch-door-pair-and-handoff`, `arch-door-round-trip` |

**9 + 6 + 2 + 4 + 3 = 24.**

**A split that sums is not a check.** The misfiling recorded below was read by
every door that came near this file and by the hand that wrote it, and none of us
opened the file, because 5 + 4 + 3 + 2 came to 14 and 14 was right. **An assertion
whose verification touches no artifact is a decoy, however true it is** — the
arithmetic consumed the attention a check would have needed and returned "fine".
So this paragraph does not tell you the files were opened. It gives you the
command, and the command is stronger than anyone's word for it. Re-run it
rather than trust this paragraph, and note that a first line is evidence and not
proof — the misfiling below was also caught by reading the diff the report
examines, which was two records files and no code:

```sh
for f in *.md; do [ "$f" = README.md ] || printf '%-40s %s\n' "$f" "$(head -1 "$f")"; done
```

One line per file, against the rows above — **twenty-four** at this landing, and a
number that grows every time a door writes; count the table rather than trusting
this sentence. Excluding this README is the point, since a recipe that counts itself is how the population errors on this
landing began.

*`door-manifest-rows-report` was filed as a code door until the records door of
this landing's second pull request opened it: its own first line reads
`# Records door — PR #113` and its **third** line — the second is blank — says
"read-only records door", and the
diff it checks is two records files and no code. The headline 14 was right and the
split was wrong, which is how it survived — a reader who checks only the total
finds nothing. Its name says `report` where every other records door says
`records-door-`, and that is the whole reason it was misfiled.*

This directory does **not** hold a door for every landing. Where a landing has no
door report here, that is a gap in the record, not a verdict.
