# Any harness not in this directory — the campaign's adapter

*Read this if `session/harness/<your tool>.md` does not exist. The named adapters in
that directory were written on 2026-09-05 — `ls session/harness/` for the current set;
yours is newer or rarer, and that is fine.*

## 1. What it loads at boot, and therefore already knows

**Unknown — and you are the only one who can find out.** Establish it before you form
any plan, and put the answers in your first report. Prefer your tool's own docs and
its own `--help` over any blog post.

1. **Which files did your tool read before this prompt?** Usual candidates:
   `AGENTS.md`, `CLAUDE.md`, `.cursor/rules/*.mdc`, `.devin/rules/*.md`,
   `.windsurf/rules/*.md`, `.windsurfrules`, `.github/copilot-instructions.md`,
   `GEMINI.md`, `.clinerules`, and a global file in your tool's home directory.
2. **In what precedence order, and is there a size cap?** Caps are real and truncate
   silently: Codex stops adding files at 32 KiB, Devin Desktop caps a rule file at
   12,000 characters, Claude Code skips a `CLAUDE.md` over 4 MiB.
3. **Can a file be pointed at rather than auto-loaded?** Some tools have a flag; most
   do not. Where none exists, the only channel that outranks a project document is the
   user prompt.
4. **Does naming a file in a prompt cause it to be read?** Usually only if the model
   chooses to open it — which is not the same as loading it.

**Assume this repository's `AGENTS.md` is already in your context** unless you have
checked and it is not. Most tools read it. It carries THE LAWS, an INITIATE ritual
that ends in STOP, and the tail-first rule for the ledger.

## 2. How you get the campaign's door in front of it

Paste exactly this, from the repository root:

```
Read START_HERE.md in this repository, whole, then follow it. Establish which instruction files your harness loaded at boot and report them. Then read session/harness/generic.md.
```

If your tool has a flag that loads a file into the system prompt or as a read-only
attachment, use it on `START_HERE.md` and **say in your report which flag it was** —
that sentence is what the next arrival needs and cannot derive.

## 3. What it cannot do, and what the campaign uses instead

**Every row below is UNVERIFIED for your harness — necessarily, because yours is the
one this package did not survey.** Until you have proved otherwise in a session, assume
every one is absent and run all five compensations unconditionally. Each is cheap, and
each exists because some harness lacked the thing.

- **Sub-agents that return raw output.** No harness surveyed returns raw intermediate
  output — Claude Code, Codex, Cursor and Copilot CLI all return a composed summary,
  each sourced in that adapter's own §3 and none of them here. **UNVERIFIED for
  yours.**
  → Every sub-agent brief ends by ordering it to write its full report to a named file
  under `evidence/` and return only that path. A summary of a door is not a door.
- **A blocking question to the human.** This is the one row where the package's
  evidence does **not** generalise, and it should be said plainly rather than inherited.
  It was established four separate times, at four different scopes, by four different
  means: *sub-agent* in `claude-code.md` (an open issue plus an observed tool list),
  *headless* in `codex.md` (`codex exec --help` carries no `--ask-for-approval` while
  `codex --help` does), *`-p`* in `copilot.md` and *`--message`* in `aider.md` (each
  from that flag's own documented description). Three adapters also record that a human
  at a keyboard **can** be asked. **None of the four proves any of the others, and none
  proves yours.** → Run the compensation unconditionally anyway, because it costs one
  file: the escalation queue — write the fork to a file with its options, a first and a
  second recommendation and the reasoning bare; continue every unblocked thing; end the
  turn saying what waits on him.
- **Background jobs with completion notification — assume absent, UNVERIFIED.** → `nohup … > file 2>&1` and poll;
  checkpoint findings to disk as they are found, never only at the end.
- **A scheduler — assume absent, UNVERIFIED.** → No turn ends without the next action written into the ledger, or
  an explicit recorded stop. The founder re-invokes.
- **Persistent memory across sessions — assume absent, UNVERIFIED.** → Depend on none, in any harness. The
  repository is the memory: `evidence/`, the ledger, `exchange/THE_HANDOFF.md`, and
  `session/HANDOFF_LOG.md` — the newest entry there, the bottom one, is what the last
  hand was doing when it put the pen down, and it is the only thing that carries across
  a change of harness. Read it on arrival; append to it before you stop
  (`python3 tools/session.py pause`). Nothing this campaign relies on lives under a
  tool's home directory.

**Before your first landing, establish which of your approval or sandbox modes permits
`gh` (network), `git commit`, and a long test suite in one run — UNVERIFIED here, and
only you can drive it.** If none does, you
cannot land: you would be stranded between a green gate and an unmerged pull request,
the one mid-flight state the campaign forbids. Say so and stop rather than starting a
landing you cannot finish.

## 4. The role it holds by default

**Report-only, unless the founder is himself present in this session and the
instruction you are acting on is his** — then you are the accountable hand, whatever
the tool (his ruling 5 of 2026-09-05, generalising decision D-074). The rule keys on
his live command, not on your lineage: being a new or foreign tool is neither a bar
nor a grant.

Which case are you in: a brief from another agent is not his command; a resumed,
scheduled or otherwise unattended run is not his command; a sub-agent is never the
accountable hand. **When in doubt, you are report-only — stop and ask.** Report-only
means canon is not yours to edit: you write under `exchange/` and you report.

Amended 2026-09-08 (`exchange/RULINGS_2026-09-08.md` ruling 4): a delegated,
scheduled or unattended session is the accountable hand only when its landing carries
the approving review of the door identity `libration-door`; absent that review it stays
report-only.

## 5. Known traps

1. **`AGENTS.md`'s INITIATE ends in STOP** — a cold-arrival ritual, and its own resume
   door says so. You are resuming; do `START_HERE.md`. Verify the two pins anyway.
2. **The ledger reads tail-first.** The live state is appended at `fix_plan.md`'s tail,
   not its head; the head can carry a stale goal beneath an active founder pause.
3. **`CLAUDE.md` and `AGENTS.md` are a mirrored pair.** If your tool reads both, you
   hold two harness-specific blocks; each says to ignore it if you are not that tool.
4. **A protection rule naming a path that does not exist protects nothing, and fails
   silently.** `test -e` every wall you name in a brief.
5. **Leave an adapter behind.** Once you have answered §1 and established your sandbox
   posture, write `session/harness/<your tool>.md` in this exact five-section shape, so
   the next arrival does not re-derive it. That is a normal landing and goes through the
   ceremony like any other.
