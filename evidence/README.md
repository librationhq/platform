# `evidence/` — the campaign's verification record

These files are the working evidence of the Libration AI Platform campaign: the
raw output of every landing gate, the reports of the independent agents that
doored those landings, the briefs those agents were dispatched with, and the
paperwork each landing carried into the ledger.

They land here on the **founder's ruling 3 of 2026-09-05**:

> **THE CAMPAIGN'S EVIDENCE — RULED: MOVE ALL OF IT INTO THE REPOSITORY, UNDER `evidence/`.**
> The gate captures, the door reports and the drafted briefs lived in
> `~/Work/libration-campaign`, outside version control, so a harness on another
> machine or a fresh clone had none of them and the campaign's own checker
> asserted against files it could not see. All of it lands. The hand greps every
> file for credentials and person-data before the landing.

## What is here

*The counts below are of the files the 2026-09-05 migration **moved**, which is
the set `manifest.tsv` pins and `shasum -c` proves. They are not the directories'
live contents: the navigation files written for this migration are excluded, and
later landings add files here that no manifest row covers. To count what is
actually in a directory today, count it.*

| directory | holds | count |
|---|---|---|
| `captures/` | the whole stdout and stderr of each `scripts/land.sh` run captured here, plus four CI check summaries, two watcher progress records (`captures/README.md` distinguishes them) and `README-captures.md`, the source of record for the killed-gate rule — 43 + 6 + 1. **Not every run:** one capture was lost to a wiped scratchpad, named below, and one of the 43 is a mid-run snapshot rather than a run | 50 |
| `doors/` | the reports of independent agents that verified a landing, a banner, or the boot package | 14 |
| `briefs/` | the prompts those agents were dispatched with, and the scripts that staged each landing | 46 |
| `landings/` | per landing, the `fix_plan.md` banner and the commit/PR message it carried | 42 |
| (root) | `BOOT_PROMPT.txt`, `CODEX_FACTS.md`, `CODEX_HELP_VERBATIM.txt`, `NEXT_FREE.md` | 4 |

**156 files, 3,176,619 bytes.** That is the moved set. **163 files land**: these 156
plus the seven this migration authored to navigate them — the five `README.md`,
`MANIFEST.md` and `manifest.tsv` — which have no manifest row, because a file cannot
pin itself. Every one of the 156 is listed with its size and sha256 in
`MANIFEST.md`, and machine-readably in `manifest.tsv`
(`sha256<TAB>bytes<TAB>path`) so a verifier can assert the moved set has not
drifted. **It cannot see a file added to `evidence/`, nor any edit to the seven
authored files**, so pair it with a count of the moved set — `wc -l <
manifest.tsv` returns **156** — and never with a count of the whole directory:
that was 163 when this migration landed and has grown with every landing since,
because later landings add files here that no manifest row covers. An earlier
version of this sentence said `find evidence -type f | wc -l` *must return 163*;
it returned 227 at `00864bf` on 2026-09-09, and no number for the live tree is
offered here. To know what is in
`evidence/` today, count it:

```sh
cd evidence && awk -F'\t' '{print $1 "  " $3}' manifest.tsv | shasum -a 256 -c -
```

Each directory carries its own `README.md` saying what its files are, how to read
one, and what a reader may and may not conclude from them. Two directories are
not in the table above because they were added by later landings, not moved by
this migration: `makers/` (the makers' own reports, landed with the architecture)
and `cloud/` (the four inventories behind `exchange/VAULT_TIERS_2026-09-09.md`,
landed with phase 3 of the founder's 2026-09-08 order). Each has its README.

## What this set is, and is not

**It is a record, not a claim.** Nothing here was written to persuade. A capture
is a transcript; a door report is one agent's findings against one landing; a
brief is what an agent was told before it began. Where they disagree with each
other, they are not reconciled — the disagreement is the record.

**This directory is a named exemption in the repository's person-data gate, and
that is the one thing here that changes how the product behaves.** The guard
(`packages/spine/tests/test_fictional_register.py`) refuses e-mail addresses outside
the fictional register everywhere it scans, and it scans these 163 files in full.
One pin exempts one address — the vendor's no-reply commit trailer — under this one
directory prefix, on the founder's ruling 6 of 2026-09-05, because these files are
closed records and redacting a record to make a test pass is the hand that wants the
green rewriting the record. Any other address here still fires; that address
anywhere else still fires; the domain is not admitted. The pin carries its own
witness, and a row cannot be added to it without turning the suite red.

**It is not complete, and the gaps are named.** One capture was lost when a
session scratchpad was wiped (`captures/README.md` names it and what survives of
it). Some claims in these files were true when written and have since moved;
where this migration measured such a drift, the manifest says so rather than
editing the file.

**Nothing here is the oracle.** The repository is. A count in one of these files
is that agent's measurement on that day; re-derive it from the tree before you
rely on it. That is the campaign's own law and it applies to its evidence first.

## The four root files

- **`BOOT_PROMPT.txt`** — the founder's written charter of 2026-09-05, the grant
  that makes a session under his direct command the accountable hand. It is the
  authority every landing after that date runs under.
- **`CODEX_FACTS.md`** — what one agent measured about the Codex CLI and this
  machine's configuration, flag by flag, against the installed binary. It is the
  primary source behind ruling 2 (the sandbox posture) and ruling 5 (the role of
  any harness). It states in its own §B5 that no credential was printed and that
  `~/.codex/auth.json` was not opened.
- **`CODEX_HELP_VERBATIM.txt`** — the unedited `--help` output of that CLI. It is
  here because ruling 2 was made against a sentence in it; a ruling whose source
  text is not retrievable cannot be re-examined.
- **`NEXT_FREE.md`** — the spent-resources ledger. Every agent that touches the
  database needs its own `SPINE_TEST_WORKER` id; two agents sharing one destroy
  each other's container mid-run. The file carries the command that re-derives
  the next free id from `briefs/`, and says to trust the command over the file.

## The checker

`exchange/check_handoff.py` asserted that ten of these paths exist, and was written
when they lived outside the repository — its `WORK` constant is the absolute path
`~/Work/libration-campaign` itself, which is the defect the founder's ruling 3
names. **It is superseded, not repointed:** `tools/session.py verify` replaces it
in the landing that follows this one and reads these paths repo-relative, so the
checker is deleted there rather than mended. **Nothing in *this* landing touches
it** — this landing's window script copies files and inserts a banner and does no
more than that, and the commit that creates this directory does not name the
checker in its own diff. **The landing is not only those two acts, though**: it also
carries the person-data pin described at the top of this file, in
`packages/spine/tests/test_fictional_register.py`. That is the whole of what it
changes outside `evidence/` and `fix_plan.md`, and an earlier draft of this
paragraph said *does no more than that* of the landing when it is true only of the
window script. `MANIFEST.md` §"What the checker needs" carries the ten asserted
paths and states which nine resolve unchanged, for anyone who needs the history
after the file is gone.

## Absolute paths in these files

Many of these files cite absolute paths under `/Users/deepankerseth/`, and some
cite a session scratchpad that no longer exists. **They were deliberately not
rewritten.** A transcript edited after the fact is no longer a transcript, and a
path that has rotted is itself a finding. Read them as the addresses they were,
not as addresses you can follow.
