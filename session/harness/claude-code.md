# Claude Code — the campaign's adapter

*From `code.claude.com/docs`, fetched 2026-09-05, against `claude --version` →
`2.1.261 (Claude Code)` on this machine.*

## 1. What it loads at boot, and therefore already knows

In order, broadest first: the managed-policy `CLAUDE.md`
(`/Library/Application Support/ClaudeCode/CLAUDE.md` on macOS) → `~/.claude/CLAUDE.md`
→ every `CLAUDE.md` and `CLAUDE.local.md` from the filesystem root **down** to the
working directory → `./CLAUDE.md` (or `./.claude/CLAUDE.md`) → `./CLAUDE.local.md`.
Also `.claude/rules/*.md` without `paths:` frontmatter, and the first 200 lines or
25 KB of `~/.claude/projects/<project>/memory/MEMORY.md`. `@path` imports expand at
launch, four hops deep. A `CLAUDE.md` loads whole up to 4 MiB and is skipped above.

**So it already holds this repo's `CLAUDE.md`** — the constitution pointer and
D-074 — and this repo's `SessionStart` hook has already told it to perform the full
Libration initiation. **It has not read `AGENTS.md`.** Verbatim: *"Claude Code reads
`CLAUDE.md`, not `AGENTS.md`."* Once the mirrored pair lands that stops mattering.

## 2. How you get the campaign's door in front of it

Durable, one line in `CLAUDE.md`'s shared body — it expands before your first prompt:

```
@START_HERE.md
```

For one session, touching no file, paste both lines. The `cd` is the boot command, run
before you are anywhere, so it names an absolute path — substitute your own checkout.
It is the only absolute path in this file; the second line is relative because the
first has already put you there:

```bash
cd "/Users/deepankerseth/Work/Libration AI Platform"
claude --append-system-prompt-file START_HERE.md
```

Inside a running session, whose working directory is already the repository, paste
exactly:

```
Read START_HERE.md in this repository, whole, then follow it, then read session/harness/claude-code.md.
```

## 3. What it cannot do, and what the campaign uses instead

- **A sub-agent returns a summary, not raw output** — *"the subagent does that work
  in its own context and returns only the summary."* → Every sub-agent brief ends by
  ordering it to write its full report to a named file under `evidence/` and return
  only that path. Not a Codex-only rule; it binds here too.
- **A sub-agent cannot ask the human.** `AskUserQuestion` is unavailable in sub-agent
  contexts (open issue anthropics/claude-code#34592; corroborated by a sub-agent's own
  tool list not containing it). → The escalation queue: write the fork to a file with
  its options, a first and a second recommendation and the reasoning bare, continue
  every unblocked thing, end the turn saying what waits on him.
- **A sub-agent does not inherit the parent's auto memory** — *"the main
  conversation's auto memory isn't loaded."* → Every brief carries its own law: the
  tip it was scoped against, the walls by name, its worker id, its file to write to.
- **Auto memory is machine-local and truncated.** Truncated to the figure in §1 above
  — *"the first 200 lines or 25 KB"* — and machine-local because it is under `~/`, one
  file per project: `ls ~/.claude/projects/*/memory/MEMORY.md` on this machine listed
  four, none of them in any repository. → Nothing this campaign depends on lives under
  `~/.claude/`. The repository is the memory.

**Background jobs and session resume exist**, observed in `claude --help` on this
machine today (`2.1.261`): `--bg, --background`, the subcommands `agents` (*"Manage
background agents"*), `attach`, `logs`, `respawn`, `stop|kill`, `rm`; and `-c,
--continue`, `-r, --resume [value]`. **A scheduler is UNVERIFIED here.** An earlier
draft of this file asserted one. What I checked: `claude --help` lists **18**
subcommands and none schedules anything, and `claude --help | grep -icE 'schedul|cron'`
→ `0`. That is absence from one surface, not proof of absence — so plan as though there
is none, which is what the compensation above already does. The posture that runs `gh`,
`git commit` and a long suite unattended is `--permission-mode bypassPermissions`.
**COULD NOT VERIFY** what `auto` and `dontAsk` do with network. **A resumed session restores your transcript, not the campaign's state.** For that, read the newest entry — the bottom one — in `session/HANDOFF_LOG.md`, where the last hand recorded what it was doing when it put the pen down; `python3 tools/session.py resume` is the other half of the same answer. That is also how you pick up work paused in a *different* harness, which no resume flag can do.

## 4. The role it holds by default

**Report-only, unless the founder is himself present in this session and the
instruction you are acting on is his** — then you are the accountable hand, whatever
the tool (his ruling 5 of 2026-09-05, generalising D-074). Being Claude Code grants
nothing on its own.

Which case are you in: a brief from another agent is not his command; a `--continue`,
`--resume` or scheduled run with no human in it is not his command; a sub-agent is
never the accountable hand. **When in doubt, you are report-only — stop and ask.**

Amended 2026-09-08 (`exchange/RULINGS_2026-09-08.md` ruling 4): a delegated,
scheduled or unattended session is the accountable hand only when its landing carries
the approving review of the door identity `libration-door`; absent that review it stays
report-only.

## 5. Known traps

1. **The `SessionStart` hook demands a cold-arrival ritual** — *"LIBRATION INITIATION
   REQUIRED (mode: FULL)"*, pointing at the vault's `1_Truth/5_Initiation.md`. You are
   resuming. Verify the pins anyway, then do `START_HERE.md`.
2. **`~/.claude/CLAUDE.md` is in your context and is not this campaign's law.**
3. **HTML comments in a `CLAUDE.md` are invisible to you** — *"stripped before the
   content is injected into Claude's context."* Never put a rule or a fence in one.
4. **`/compact` reloads the project-root `CLAUDE.md`, not everything.** Nested files
   and `paths:`-scoped rules return only when a matching file is next read.
5. **The per-session scratchpad does not survive a session boundary.** It has
   destroyed campaign work three times. Write to `evidence/`.
6. **A provider limit kills agents mid-turn.** Order every agent to checkpoint
   findings to its file as it finds them, not at the end.
