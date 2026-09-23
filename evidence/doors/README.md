# `evidence/doors/` — the independent verifications

## What these files are

Nothing in this campaign checks itself. Every artifact is made by one agent and
verified by a **different** agent that made none of it. That second agent is
called a *door*. **Who typed the bytes here is declared per file, not inferred**: of the 80 files, **52 were written by the door itself** — each dispatched with its output path and each having written its own report; **11 are the coordinator's record** of a door that reported by message, or an assembly around a read-only session that could not write here (`arch-cold-exam-codex-run1`, `arch-cold-exam-codex-run2`, `arch-door-pair-and-handoff`, `arch-door-round-trip`, `banner-door-cursor-rounds`, `banner-door-evidence-cures`, `records-door-119`, `records-door-120`, `records-door-121`, `records-door-137`, `records-door-165`); and **17 were landed by earlier landings, and this landing does not claim to know whose hand typed them**. **The coordinator is the hand that makes the landings**, so nothing in the second group is independent bytes, and nothing in the third is vouched for. The window refuses to run if any file here is undeclared, so the split is exhaustive by construction — but **each entry is the coordinator's claim about its own hand, and a door may check any of them by opening the file**. Three earlier drafts inferred this split instead — from a universal, then a line-one marker, then a list of phrases — and a records door refused each one, because every inference was drawn from what the coordinator remembered writing rather than from the directory.

A door is dispatched with a brief (its brief is in `../briefs/`), given only the
landing and the repository, and told to drive every claim against the tree rather
than believe the document. It returns a report in a fixed shape: the claims it
was asked to check, one at a time, each with the command it ran and the output it
got, then a verdict.

Six kinds are here:

- **records doors** (`records-door-*.md`,
  `freeze-remainder-records-door-114.md`, `door-manifest-rows-report.md`) — check a
  landing against the pull request it opened: every added line, every count, every
  cited path. **The kind is the method, not the landing**: **five of the six doors this
  criterion covers** door a landing whose diff contains source files — every
  one except the door on pull request #113, whose diff is two records files
  and nothing else —
  and they are records doors because of how they check, not because of what the
  landing touched. *(Criterion, so the number can be re-derived rather than
  believed: `git show --name-only --format= <sha> | grep -cE '\.(py|sh|ts|tsx|sql)$'`
  over `b1084c1 ec5fb3d e5291be c1e30c2 d176d10 b677677` — five squash
  commits on `main` (#113, #114, #115, #116 and #118) and, **fifth in that
  list**, `d176d10`, the branch head of #117, which closed unmerged.
  **This repository has no merge commits at all**: it squash-merges, so
  `git log --merges main` returns nothing. An earlier draft called these six
  *the five merge commits and the branch head of #117* and placed #117's sha
  last, where #118's sits —
  returning 0, 2, 3, 1, 1, 1 in that order. An earlier draft said **two**: two
  examples a door had named without labelling them a sample, which this hand then
  wrote down as a count of the population, in the sentence that establishes how
  the population is classified. **An example offered without its population is an
  invitation to miscount, and the hand that copies it inherits the error.** The
  door found it when asked to drive the cure rather than accept it.)*
- **banner doors** (`banner-door-*.md`, `freeze-remainder-banner-door-report.md`)
  — check only the `fix_plan.md` banner: does every sentence in it survive being
  driven against the repository? A banner door refuses sentences, not landings.
- **code doors** (`code-door-*.md`, `freeze-remainder-door-report*.md`) — check the code
  a landing changed.
- **scripts doors** (`scripts-door-*.md`) — check the campaign's own scripts — a
  proof, a flip, a landing's fill and window — and what they stage, rather than
  code the landing changes; in rounds, each ending `SCRIPTS SAFE` or
  `SCRIPTS REFUSED`.
- **cold exams** (`cold-exam-*.md`, `arch-cold-exam-*.md`) — an agent given nothing but the
  boot command and the file it names, asked to answer a fixed set of questions and
  say which it cannot. These are how the boot package was tested on minds with no
  history.

- **architecture doors** (`arch-door-*.md`) — check a landing's *design* rather
  than its records or its code: whether the door file carries state it should
  not, whether the instrument measures where a document would have remembered,
  whether a claim about one harness survives being read on another. They are the
  kind this landing added.

## How to read one

1. **Find the verdict.** `grep -in 'verdict' <file>` — **case-insensitively**,
   because `records-door-115.md` writes `**Verdict: SAFE.**`, which neither
   case-sensitive form returns. **Read what it returns; do not count what it
   misses.** Earlier drafts of this line did the opposite and were refused for it
   more than once — for a miss count taken as a claim about the files, for
   telling a true story against a command this file never gave, and for replacing
   a stale count with the word *every*. **A universal is a count over the whole
   population**, and a count of a directory that grows is a lie waiting for the
   next landing, so this paragraph states none. Derive the miss lists against
   today's directory rather than believe a sentence about them:
   `for f in evidence/doors/*.md; do grep -qi verdict "$f" || echo "$f"; done`.
   **Cold exams** answer differently from the other kinds: a cold exam answers
   questions rather than rendering a verdict of its own, so this grep may return
   nothing for one — or may return only another door's verdict quoted verbatim
   inside a blockquote, as `cold-exam-run1.md` does.
   The vocabulary is **not a closed set**, and this sentence no longer pretends
   to be a definition. `SAFE`, `DO NOT LAND` and `BANNER SAFE` / `BANNER
   REFUSED` are landing-level calls; per item you will meet `VERIFIED`,
   `REFUTED`, `PASS`, `CONFIRMED`, `FLAGGED`, `PARTIAL`, `COULD NOT VERIFY`
   and `NOT ANSWERABLE` among others, because a door coins the word that fits
   what it found. **Read the line, not the label.** An earlier draft gave this
   as a closed list and a records door refuted it with `PASS`, which the list
   had never held — the list having been checked against the two words a
   previous door happened to name, which is a sample and not a population. To
   see the words actually in use, and their counts today:

   ```sh
   grep -ohE '[*][*][A-Z][A-Z ]{2,}[*][*]' evidence/doors/*.md \
     | LC_ALL=C sort | uniq -c | sort -rn
   ```

   `LC_ALL=C` is not decoration: this campaign lost a count once because the
   default locale collated distinct marks as equal and `sort -u` kept one. And
   that recipe finds only the **bolded** form: a door that writes its verdict
   bare in a heading tail — `## 8. NOTHING OF HIS — PASS` — will not appear in
   its output, which is why `PASS` and `FLAGGED` are named above but absent
   below. Drop the asterisks from the pattern to catch those too.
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

**80 files, measured 2026-09-24.** *Definition: every `.md` in this directory except
this README; one file per door run.* **Re-derive rather than believe this line** —
`ls evidence/doors/*.md | grep -vc README` — because a count of a directory that
grows is a lie waiting for the next landing. The kinds below are assigned by
filename prefix, and the window script that writes this section refuses to run if
it meets a name it cannot place, so the table cannot silently omit a file.

| kind | count | files |
|---|---|---|
| records doors | 25 | `door-manifest-rows-report`, `freeze-remainder-records-door-114`, `records-door-115`, `records-door-116`, `records-door-117`, `records-door-118`, `records-door-119`, `records-door-120`, `records-door-121`, `records-door-137`, `records-door-139`, `records-door-140`, `records-door-141`, `records-door-142`, `records-door-143`, `records-door-144`, `records-door-145`, `records-door-146`, `records-door-147`, `records-door-148`, `records-door-149`, `records-door-151`, `records-door-152`, `records-door-165`, `records-door-p0-0124` |
| banner doors | 27 | `banner-door-arch-cures`, `banner-door-arch-round3`, `banner-door-arch-round4`, `banner-door-arch-round5`, `banner-door-arch`, `banner-door-ceremony`, `banner-door-cure`, `banner-door-cursor-rounds`, `banner-door-cursor`, `banner-door-door-identity`, `banner-door-evidence-cures`, `banner-door-evidence`, `banner-door-evidence2`, `banner-door-evidence3`, `banner-door-evidence4`, `banner-door-evidence5`, `banner-door-handoff-cure`, `banner-door-handoff`, `banner-door-letter-records`, `banner-door-manifest`, `banner-door-manifest2`, `banner-door-model`, `banner-door-p0-0124`, `banner-door-proof`, `banner-door-ruling`, `banner-door-vault`, `freeze-remainder-banner-door-report` |
| code doors | 13 | `code-door-cure`, `code-door-cursor-adapter`, `code-door-door-identity`, `code-door-evidence2`, `code-door-evidence4`, `code-door-harness`, `code-door-manifest`, `code-door-manifest2`, `code-door-model`, `code-door-p0-0124`, `code-door-ruling`, `freeze-remainder-door-report-round2`, `freeze-remainder-door-report` |
| scripts doors | 8 | `scripts-door-cure`, `scripts-door-evidence2`, `scripts-door-evidence3`, `scripts-door-evidence4`, `scripts-door-evidence5`, `scripts-door-manifest2`, `scripts-door-phase2`, `scripts-door-proof` |
| cold exams | 4 | `arch-cold-exam-codex-run1`, `arch-cold-exam-codex-run2`, `cold-exam-run1`, `cold-exam-run2` |
| architecture doors | 3 | `arch-door-cures`, `arch-door-pair-and-handoff`, `arch-door-round-trip` |

**25 + 27 + 13 + 8 + 4 + 3 = 80.**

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

**80** lines, one per door file — the same 80 the table above names across
its 6 kinds, and a number that grows every time a door writes, so count the
table rather than trust this sentence; excluding this README is the
point, since a recipe that counts itself is how the population errors on this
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
