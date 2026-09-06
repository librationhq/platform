# Cursor — the campaign's adapter

*From `cursor.com/docs`, fetched 2026-09-05. Locally: `Cursor.app` **3.18.9** is
installed and `~/.cursor/` exists, but no `cursor` or `cursor-agent` binary is on
`PATH` — **nothing below was observed running.***

## 1. What it loads at boot, and therefore already knows

Project Rules — `.cursor/rules/*.mdc`, and only `.mdc` (*"A plain `.md` file in
`.cursor/rules` is ignored"*) — plus **`AGENTS.md` at the project root and in any
subdirectory**, plus your User Rules. Verbatim: *"Rules are applied in this order:
Team Rules → Project Rules → User Rules"*, and on nesting: *"Instructions from nested
`AGENTS.md` files are combined with parent directories, with more specific
instructions taking precedence."* Size guidance only — *"Keep rules under 500
lines"*; **no hard truncation limit documented**, and the docs **do not say where
`AGENTS.md` sits in that order**.

**So it has already read this repository's `AGENTS.md`** — THE LAWS, the INITIATE
that ends in STOP, the tail-first rule. It has also read
`.cursor/rules/libration-campaign.mdc` if this package has landed in your checkout —
that rule is `alwaysApply: true` and ships here. Do not assume it: `ls .cursor/rules`
and read what is there. An absent rule directory loads as nothing and says nothing.

## 2. How you get the campaign's door in front of it

The rule is already installed, at `.cursor/rules/libration-campaign.mdc`. **That file
is its own source** — there is no second copy of it anywhere in this package, on
purpose. Its frontmatter is `alwaysApply: true`, so it is *"included in every chat
session"*. If it is missing from your checkout, `ls .cursor/rules` will say so; a rule
naming a path that does not exist protects nothing, and fails silently.

Inside a chat, with or without the rule installed, paste exactly:

```
Read START_HERE.md in this repository, whole, then follow it, then read session/harness/cursor.md.
```

From the CLI, if installed. A boot command is run before you are anywhere, so this one
line names an absolute path; substitute your own checkout:

```bash
cursor-agent --workspace "/Users/deepankerseth/Work/Libration AI Platform" "Read START_HERE.md whole, then follow it, then read session/harness/cursor.md."
```

**COULD NOT VERIFY the binary's name.** The docs write the command as `agent`; the
published installer is described as installing `cursor-agent`. It is not installed
here. Run `command -v cursor-agent agent` before relying on either.

## 3. What it cannot do, and what the campaign uses instead

- **A sub-agent's parent gets a summary.** Sub-agents exist — `/name …` or natural
  language — and *"the subagent … returns a final message with its results."* → Every
  sub-agent brief ends by ordering it to write its full report to a named file under
  `evidence/` and return only that path.
- **A blocking question: COULD NOT VERIFY, in every mode.** A human at the keyboard can
  be typed at, which is not the same as an agent being able to *block* on a question;
  I found no documented tool for it, and **nothing that establishes its absence under
  `-p` or a background run either** — absent from the docs is not proven absent. → Run
  the compensation unconditionally: the escalation queue — fork to a file with options,
  a first and a second recommendation, reasoning bare; continue every unblocked thing;
  end the turn saying what waits on him.
- **A scheduler: COULD NOT VERIFY** — none in the CLI parameter reference. → No turn
  ends without the next action written into the ledger, or an explicit recorded stop.
- **Persistent memory: COULD NOT VERIFY.** `cursor.com/docs/agent/chat/memories`
  returned **HTTP 404** on 2026-09-05. → Depend on none. The repository is the memory.

Background sub-agents survive (*"Returns immediately. The subagent works
independently."*), and so does resume: `--resume [chatId]`, `--continue`, `agent ls`,
`agent resume`. **A resumed session restores your transcript, not the campaign's state.** For that, read the newest entry — the bottom one — in `session/HANDOFF_LOG.md`, where the last hand recorded what it was doing when it put the pen down; `python3 tools/session.py resume` is the other half of the same answer. That is also how you pick up work paused in a *different* harness, which no resume flag can do. **The posture that permits `gh`, `git commit` and long suites
unattended** is `--force` (*"Force allow commands unless explicitly denied"*, alias
`--yolo`) with `--sandbox disabled` — **inferred from the two flag descriptions, not
from a sentence saying so.** Verify before relying on it.

## 4. The role it holds by default

**Report-only, unless the founder is himself present in this session and the
instruction you are acting on is his** — then you are the accountable hand, whatever
the tool (his ruling 5 of 2026-09-05, generalising D-074). Being Cursor is neither a
bar nor a grant.

Which case are you in: a brief from another agent is not his command; a `--resume`,
`--continue` or background-agent run with no human in it is not his command; a
sub-agent is never the accountable hand. **When in doubt, you are report-only — stop
and ask.**

## 5. Known traps

1. **`.md` in `.cursor/rules` is silently ignored.** The adapter must be `.mdc` with
   frontmatter, or it does nothing and never says so — the same failure shape as a
   protection rule naming a path that does not exist.
2. **`AGENTS.md` is in your context here.** Its INITIATE is a cold-arrival ritual and
   you are resuming; its LAW 3 is report-only, which only §4 above sets aside.
3. **A nested `AGENTS.md` outranks the root one** — *"more specific instructions
   taking precedence."* One added deeper in this tree would quietly override THE LAWS
   for work in that subtree. There is exactly one today.
4. **Where `AGENTS.md` sits against Team/Project/User rules is undocumented.** Do not
   build a precedence argument on it.
5. **`--force`/`--yolo` removes every guardrail but the campaign's own refusals.**
   Read `THE_HANDOFF.md` §2 twice before using it.
