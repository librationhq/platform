# Cursor — the campaign's adapter

*From `cursor.com/docs`, fetched 2026-09-05. **Driven on this machine 2026-09-08**
against merged `main`: CLI `2026.09.02-c22c1a3`, both `agent` and `cursor-agent` on
`PATH`, logged in. An earlier version of this line said `Cursor.app` **3.18.9** was installed but no
binary was on `PATH`, and that nothing below had been observed running. Both were
true when written; the second is not now. The distinction between *installed* and
*on `PATH`* is the predecessor's and is kept here on purpose.
What is still only documented is marked where it appears.*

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

**That `alwaysApply` fires — measured, not inferred.** On 2026-09-08 a phrase was
appended to `.cursor/rules/libration-campaign.mdc` in a scratch clone and to nothing
else in the tree (`grep -rl` over the checkout: one file). A CLI session was then
asked for it while being forbidden to read, search or grep any file, and told to
answer `NOT LOADED` if it did not already have it. It returned the phrase. The rule
is in context before your first turn.

**And the campaign does not depend on that.** The same bare question — *"what is the
next action and whose call is it?"* — was put to three clones differing only in what
was stripped: nothing; `.cursor/` removed; `.cursor/`, `AGENTS.md` and `CLAUDE.md`
all removed. All three answered correctly, from `session/HANDOFF_LOG.md` and
`session/STATE.toml`. **The state is carried by the artifacts, not by any tool's rule
mechanism.** Read this section as what the tool hands you early, never as what the
handoff needs.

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

From the CLI. A boot command is run before you are anywhere, so this one line names
an absolute path; substitute your own checkout — and **`--trust` is not optional for
a resume**:

```bash
cursor-agent --trust --workspace "/Users/deepankerseth/Work/Libration AI Platform" "Read START_HERE.md whole, then follow it, then read session/harness/cursor.md."
```

**Why `--trust` is in that line.** A fresh checkout is a directory the tool has never
seen, so it refuses before it reads anything:

```
⚠ Workspace Trust Required

  Cursor Agent can execute code and access files in this directory.
  Do you trust the contents of this directory?

    /ABSOLUTE/PATH/TO/YOUR/CHECKOUT

  To proceed, you can either:
    • Run 'agent' interactively to decide
    • Pass --trust, --yolo, or -f if you trust this directory
```

*Verbatim from stderr, with one substitution marked: the tool prints the real
absolute path on the indented line. Nothing else is elided or re-indented.*

**That is exactly the resume case** — a hand arrives in a clone it did not make.
Measured on a fresh clone 2026-09-08, `agent -p --mode ask` without the flag:
**exit 1, stdout 0 bytes, the warning on stderr.** A caller that reads stdout sees
an empty answer and no error at all. **No byte count is given for the stderr**,
because the message embeds the absolute path and its length is therefore a
function of where you cloned: three measurements on this machine returned 340,
355 and 357 bytes for paths of 49, 64 and 66 characters — linear, and portable
only as a shape. A door refused an earlier draft that gave one of those as a
constant. An earlier version of this adapter
omitted the flag and no door caught it, because the tool was not installed to catch
it with — which is the argument for installing one before writing its adapter.

**Reach for `--trust`, not `--force`.** `--trust` says only *"trust the current
workspace without prompting"*. `-f`/`--yolo` is a different thing — *"force allow
commands unless explicitly denied"* — and trap 5 below is about that one. Wanting to
be read is not a reason to disarm the guardrails.

**The binary's name — measured, no longer open.** Both exist here:
`command -v agent cursor-agent` returns `~/.local/bin/agent` and
`~/.local/bin/cursor-agent`, and `--workspace` is a real flag on both. An earlier
version of this line could not verify it because neither was installed. Run
`command -v cursor-agent agent` on your own machine anyway; that this checkout has
both is not a fact about yours.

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

Amended 2026-09-08 (`exchange/RULINGS_2026-09-08.md` ruling 4): a delegated,
scheduled or unattended session is the accountable hand only when its landing carries
the approving review of the door identity `libration-door`; absent that review it stays
report-only.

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
6. **Workspace trust refuses before the door is ever read.** A clone is untrusted, so
   a headless run without `--trust` returns a prompt instead of a report and writes
   nothing to stdout — the failure looks like a hung or empty agent, not a refusal.
   §2 carries the flag; this is the trap that made it necessary.
7. **The CLI buffers its output and loses it if the stream drops.** Two headless runs
   here died on `Connection lost … agentn.global.api5.cursor.sh` and at zero bytes.
   Drive it in the **foreground with a timeout**, not under `nohup`, or a dropped
   connection costs you the whole transcript with nothing to read afterwards.
8. **`pgrep` does not see it; `ps -Ao args` does.** A watcher keyed on `pgrep` called
   a live session dead here while three processes were running. This campaign has
   made that mistake three times — measure with `ps`.
