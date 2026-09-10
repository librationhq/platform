# Aider — the campaign's adapter

*From `aider.chat/docs`, fetched 2026-09-05. **Not installed here**
(`command -v aider` → absent); nothing below was observed running.*

## 1. What it loads at boot, and therefore already knows

**Nothing instructional. It arrives knowing only what you hand it.** The one file it
discovers on its own is its config: *"Aider will look for a this file in these
locations: Your home directory. The root of your git repo. The current directory"* —
`.aider.conf.yml`, later files taking priority. It does not read `AGENTS.md`,
`CLAUDE.md`, `CONVENTIONS.md` or any rules directory unless told to. It builds a repo
map from the git tree, which is not instruction.

**So a bare Aider session knows none of this campaign's law** — not THE LAWS, not the
sealed set, not the ceremony. That is the one respect in which it is safer than the
others: nothing stale is already in its head. It is also why it is the most dangerous:
nothing stops it either.

## 2. How you get the campaign's door in front of it

Durable — `.aider.conf.yml` at the git root, which is auto-discovered:

```yaml
read: [START_HERE.md, exchange/THE_HANDOFF.md, session/harness/aider.md]
auto-commits: false
dirty-commits: false
```

`--read` marks a file *"read-only"* and cached, so the door cannot be edited by
accident. The two `false` lines are not optional — trap 1.

One shot, from the repository root, with no config file:

```bash
aider --read START_HERE.md --read session/harness/aider.md --no-auto-commits --no-dirty-commits
```

Fully scripted, one turn, no human:

```bash
aider --read START_HERE.md --no-auto-commits --no-dirty-commits --yes-always --message "Read START_HERE.md whole and follow it. You are report-only: write only under exchange/ and stop."
```

`--message`/`-m` *"process[es] reply then exit (disables chat mode)"*;
`--message-file`/`-f` does the same from a file.

## 3. What it cannot do, and what the campaign uses instead

Aider's documentation describes none of the following. That is **absent from the
documentation**, not proven absent — but it is what you must plan against.

- **Sub-agents: none documented.** → maker ≠ checker still binds, so run the maker
  and the door as **two separate `aider` invocations** with different briefs, the door
  invoked with `--read` only and no editable files, each writing its full report to a
  named file under `evidence/`. Two processes isolate harder than any sub-agent does.
- **A blocking question: none, under `--message`**, which is documented as
  *"process[es] reply then exit (disables chat mode)"* — a run that has exited cannot
  be asked anything. **Interactively, COULD NOT VERIFY**: a human is at the keyboard,
  but nothing I read says an agent can block on a question. → The escalation queue: fork to a
  file with options, a first and a second recommendation, reasoning bare; continue
  every unblocked thing; end the turn saying what waits on him.
- **Background jobs and completion notification: none documented.** → `nohup … >
  file 2>&1` and poll; never let a test suite live only in a chat.
- **A scheduler: none documented.** → No turn ends without the next action written
  into the ledger, or an explicit recorded stop.
- **Persistent memory: none documented.** `--restore-chat-history` (default `False`)
  restores previous chat messages — a transcript, not memory, and per-directory. →
  The repository is the memory: `evidence/`, the ledger, `exchange/THE_HANDOFF.md`, and
  `session/HANDOFF_LOG.md` for what the last hand was doing.

**The posture that permits `gh`, `git commit` and long suites unattended** is
`--yes-always` (*"Always say yes to every confirmation"*). There is no sandbox to
disable, because there is no sandbox — worth saying out loud.

## 4. The role it holds by default

**Report-only, unless the founder is himself present in this session and the
instruction you are acting on is his** — then you are the accountable hand, whatever
the tool (his ruling 5 of 2026-09-05, generalising D-074).

Which case are you in: a brief from another agent is not his command; a `--message`
run launched by a script is not his command. Because Aider is most often driven from
a script, **the default here is report-only more often than in any other harness.**
When in doubt, you are report-only — stop and ask.

Amended 2026-09-08 (`exchange/RULINGS_2026-09-08.md` ruling 4): a delegated,
scheduled or unattended session is the accountable hand only when its landing carries
the approving review of the door identity `libration-door`; absent that review it stays
report-only.

## 5. Known traps

1. **Aider commits by default, and this campaign forbids that.** `--auto-commits`
   default is **`True`** and `--dirty-commits` default is **`True`**. The ceremony
   requires that **a maker never commits**: it leaves the change in the working tree,
   the door reads that tree, and the free-tree window is the only thing that touches
   history. An unguarded run breaks that on its first edit — and `fix_plan.md` is
   append-only, so a stray commit there is a wound. **Always pass
   `--no-auto-commits --no-dirty-commits`, or set both `false` in the config.**
2. **It knows no walls.** Name every wall explicitly in every brief, and `test -e`
   each protected path you name — a rule naming a path that does not exist protects
   nothing and fails silently.
3. **`--read` is the only thing keeping the door read-only.** A file added to the chat
   normally is editable, and Aider will happily rewrite `START_HERE.md`.
4. **Config is layered and the last one wins — so the hazard is the directory you
   launched from, not your home directory.** §1's discovery order is home, then the git
   root, then the current directory, with later files taking priority. `~/.aider.conf.yml`
   loads **first** and therefore **loses** to the repo root's — it is the harmless one. A
   stray `.aider.conf.yml` in the current working directory loads **last** and **wins**,
   and can put `auto-commits` back to `True` without saying so. Launch from the git root,
   `ls -a .aider.conf.yml` where you are launching from, and check which values actually
   took effect before trusting `auto-commits: false`.
5. **A pause here leaves no trace unless you write one.** Aider documents no session
   resume and no memory. The campaign's resume path is the repository: append your entry
   to `session/HANDOFF_LOG.md` before you stop — `python3 tools/session.py pause` writes
   it — or the next hand, in this harness or another, starts from nothing.
