# GitHub Copilot CLI — the campaign's adapter

*From `docs.github.com/en/copilot`, fetched 2026-09-05. **Not installed here**
(`command -v copilot` → absent; `gh extension list` → empty); nothing below was
observed running.*

## 1. What it loads at boot, and therefore already knows

User-level `$HOME/.copilot/copilot-instructions.md` and
`$HOME/.copilot/instructions/**/*.instructions.md`; the repository's
`.github/copilot-instructions.md` and `.github/instructions/**/*.instructions.md`;
and the agent files **`AGENTS.md`, `CLAUDE.md` and `GEMINI.md`**. Where it looks,
verbatim: *"the repository root, the current working directory, intermediate
directories between them, and any directories nested in the path of a file it is
working on."* It *"combines their instructions"* and, decisively, *"does not define a
general precedence order between these files."* No size limit is documented. It also
honours `@`-includes: *"use `@` followed by a relative path to include another file …
reads the referenced file immediately."*

**So it has read this repository's `AGENTS.md` — and, alone among the harnesses this
package surveys, its `CLAUDE.md` as well.** Read the other adapters' §1 to check that:
Claude Code reads `CLAUDE.md` and not `AGENTS.md`; Codex, Cursor and Devin Desktop read
`AGENTS.md` and not `CLAUDE.md`; Aider and a bare shell read neither. Copilot CLI is the
only one holding both, with no defined precedence between them.

## 2. How you get the campaign's door in front of it

Durable — the same single line the Claude Code adapter uses, in the shared body of
the mirrored pair, so both files carry it and either resolves it:

```
@START_HERE.md
```

Interactively, from the repository root, run `copilot` and paste exactly:

```
Read START_HERE.md in this repository, whole, then follow it, then read session/harness/copilot.md.
```

Programmatically, one turn, no human:

```bash
copilot -p "Read START_HERE.md in this repository, whole, and follow it. You are report-only: write only under exchange/ and stop."
```

## 3. What it cannot do, and what the campaign uses instead

- **A sub-agent's parent gets a summary.** Custom agents live in `.github/agents`, in
  the `{org}/.github` repository, and in `~/.copilot/agents`; *"Work performed by a
  custom agent is carried out using a subagent."* → Every sub-agent brief ends by
  ordering it to write its full report to a named file under `evidence/` and return
  only that path.
- **A blocking question: COULD NOT VERIFY, in every mode, `-p` included.** The only
  documented human-stop I found is the tool-approval prompt, which `--allow-all-tools`
  removes. An earlier draft of this file said a blocking question was *"certainly absent
  under `-p`"*; nothing I fetched establishes that, and **absent from the documentation
  is not proven absent**. Plan as though there is none. → The escalation queue: fork to a file with options, a first and a second
  recommendation, reasoning bare; continue every unblocked thing; end the turn saying
  what waits on him.
- **Background jobs with completion notification: COULD NOT VERIFY.** There is a cloud
  mode (`copilot --cloud`) and a `/delegate` to the cloud coding agent — a different
  thing: work leaves this machine. → Run long work yourself with `nohup … > file 2>&1`
  and poll. **Do not delegate campaign work to a cloud agent** unless its landing
  will carry the door identity's approving review: until the amendment of 2026-09-08
  (`exchange/RULINGS_2026-09-08.md` ruling 4) is satisfied on that landing, it cannot
  hold the ceremony, and a cloud agent that cannot reach `libration-door`'s review is
  report-only whatever it can see.
- **A scheduler: COULD NOT VERIFY.** → No turn ends without the next action written
  into the ledger, or an explicit recorded stop.

Resume survives — `--resume` or `/resume`, *"with the saved context"* — as does a
persistent memory store, *"a persistent understanding of your repository by storing
'memories'."* Treat that store as trap 4 says. **A resumed session restores your transcript, not the campaign's state.** For that, read the newest entry — the bottom one — in `session/HANDOFF_LOG.md`, where the last hand recorded what it was doing when it put the pen down; `python3 tools/session.py resume` is the other half of the same answer. That is also how you pick up work paused in a *different* harness, which no resume flag can do. **The posture that permits `gh`,
`git commit` and long suites unattended** is `--allow-all-tools`, documented as: *"Copilot
has the same access as you do to files on your computer, and can run any shell commands
that you can run, without getting your prior approval."* Narrower forms exist and are
better: `--allow-tool`, `--deny-tool`, `--allow-all-paths`, `--allow-url`, `--deny-url`.

## 4. The role it holds by default

**Report-only, unless the founder is himself present in this session and the
instruction you are acting on is his** — then you are the accountable hand, whatever
the tool (his ruling 5 of 2026-09-05, generalising D-074).

Which case are you in: a brief from another agent is not his command; a `-p` run, a
`--resume`, or anything running in the cloud with no human at the keyboard is not his
command; a sub-agent is never the accountable hand. **When in doubt, you are
report-only — stop and ask.**

Amended 2026-09-08 (`exchange/RULINGS_2026-09-08.md` ruling 4): a delegated,
scheduled or unattended session is the accountable hand only when its landing carries
the approving review of the door identity `libration-door`; absent that review it stays
report-only. That is the one way a cloud run reaches the accountable-hand
role, and it is a property of the landing, not of the session.

## 5. Known traps

1. **You loaded both halves of the mirrored pair.** `AGENTS.md` and `CLAUDE.md` carry
   the same body plus one harness block each, so you hold two harness blocks, neither
   addressed to you. Each opens with a line telling you to ignore it if you are not
   that tool — obey it. The deduplication the docs describe removes *identical* copies;
   these two are deliberately not identical, so both will be present.
2. **There is no defined precedence between your instruction files.** Never build an
   argument on which file "wins". Two conflicting instructions are a fork to raise, not
   a conflict to resolve.
3. **`AGENTS.md`'s INITIATE ends in STOP** and is a cold-arrival ritual; you are
   resuming. Its LAW 3 is report-only, which only §4 above sets aside.
4. **Copilot Memory is content you did not write** — a persistent store of earlier
   sessions' conclusions, including wrong ones. It is not evidence and not canon; when
   it disagrees with the repository, the repository is right.
5. **`--allow-all-tools` leaves the campaign's own refusals as the only boundary.**
   Read `THE_HANDOFF.md` §2 twice before using it.
