# A bare terminal, no agent harness — the campaign's adapter

*For two readers with opposite strengths and the same blind spot: a human at a shell
with no coding agent running, and a script or `cron` job driving the repository
unattended.*

*This adapter has no vendor documentation to cite, because it has no vendor. Its §1 is
definitional — a shell reads no instruction file because nothing in it reads files —
and every capability claim in §3 is an observation on **this machine**, macOS, 2026-09-05,
with the command that made it written beside it. Nothing here is a claim about your
machine; run the same commands on yours.*

## 1. What it loads at boot, and therefore already knows

**Nothing. No boot file, no context, no memory, no prior session.** `CLAUDE.md`,
`AGENTS.md`, `.cursor/rules/` and every other instruction file are inert text on
disk. Nothing has been read and nothing will be until someone reads it.

This is the honest baseline the whole package is written against: every other adapter
exists because its harness arrives already holding something. Here you hold nothing —
which means **nothing stale is in your head**, the one advantage this row has.

## 2. How you get the campaign's door in front of it

Both fences below open with a `cd` to an absolute path, because a boot command is run
before you are anywhere. That path is the founder's own checkout — **substitute yours.**
Each fence is self-contained on purpose: the second is meant to be pasted into a
`crontab` or a launchd plist, where nothing set in the first would survive.

For a human:

```bash
cd "/Users/deepankerseth/Work/Libration AI Platform"
python3 tools/session.py status
less START_HERE.md
```

Read `START_HERE.md` whole, then the **newest entry — the bottom one** — in
`session/HANDOFF_LOG.md`, which is where the last hand recorded what it was doing when
it put the pen down. Then `exchange/THE_HANDOFF.md` §0 and §9 before touching anything,
and §2, §3 and §4 before a landing.

For a script, the door is the instrument, not the prose — a script cannot read a
document:

```bash
cd "/Users/deepankerseth/Work/Libration AI Platform"
python3 tools/session.py status > "evidence/status-$(date +%Y%m%dT%H%M%S).txt" 2>&1
```

A script's whole lawful job here is to **measure and report**. It may not decide and
it may not land.

## 3. What it cannot do, and what the campaign uses instead

**Every absence below is definitional, not researched.** A shell has no sub-agent, no
memory and no judgment because there is no agent in it — there is nothing here to have
a capability. That is why this section cites no documentation: there is no vendor to
cite. The two rows that are *not* definitional say so and name the command that
produced them.

- **No sub-agents — definitional.** There is no agent here to spawn one. Nothing
  can be delegated, so **maker ≠ checker has no mechanism
  here at all** — and it is absolute, so it must come from outside. → A change made in
  a bare terminal is doored by a different agent in some harness, or by a second
  person, before it lands. A human who makes a change and then reviews it has doored
  nothing.
- **No blocking question, for a script — definitional.** A script has no channel to
  ask on. A human at the same shell can simply ask. → For the script
  case, the escalation queue: fork to a file with options, a first and a second
  recommendation, reasoning bare — and stop.
- **No completion notification — definitional.** Nothing is watching. → Capture every long run with `> file 2>&1` into
  `evidence/` and poll the file. Never let a run's only record be terminal scrollback,
  which nothing can re-read.
- **A scheduler exists here** — `command -v crontab launchctl` on this machine →
  `/usr/bin/crontab`, `/bin/launchctl`. **This says nothing about the other harnesses.**
  An earlier draft of this file said *"and nowhere else"*, which turned three sibling
  adapters' honest COULD NOT VERIFY into a proven absence it had not earned. What is
  true is narrower and enough: **whatever else can schedule, a shell certainly can** —
  and that is a hazard, not a capability, because **an unattended schedule is the
  definition of report-only** under §4. Schedule measurement, never a landing.
  Amended 2026-09-08 (`exchange/RULINGS_2026-09-08.md` ruling 4): a scheduled or
  unattended session is the accountable hand only when its landing carries the
  approving review of the door identity `libration-door` — so it is a definition no
  longer, but a schedule that cannot reach that review is still report-only, and a
  shell has no way to post it.
- **No memory — definitional.** A shell keeps a history file, not a session. → The
  repository is the memory: `evidence/`, the ledger, `exchange/THE_HANDOFF.md`, and
  `session/HANDOFF_LOG.md` for what the last hand was doing.
- **No judgment, in the script case — definitional.** A shell script cannot tell a finding from a
  fork and will not notice that a count it printed does not sum. → A script reports
  numbers with their definitions or reports no number; adjudication is a person's or
  an agent's, never a job's.

Everything the machine can do, this harness can do: `gh`, `git commit`, a full test
suite, a container. **That there is no sandbox and no approval prompt is definitional**
— a sandbox is something a harness wraps around you, and there is no harness. **The campaign's own
refusals are the only boundary that exists here** — permanently and by construction,
not as a posture someone chose.

## 4. The role it holds by default

**The founder himself, at his own terminal, is the accountable hand** — ruling 5 of
2026-09-05 keys the role on his live command, and there is no more direct command
than his own hands on the keys.

**Anything else here is report-only.** A `cron` job is not his command. A script
another agent wrote and left running is not his command. A resumed pipeline is not his
command. Another person at the terminal is not him. **When in doubt, you are
report-only — stop and ask.**

Amended 2026-09-08 (`exchange/RULINGS_2026-09-08.md` ruling 4): a delegated,
scheduled or unattended session is the accountable hand only when its landing carries
the approving review of the door identity `libration-door`; absent that review it stays
report-only.

## 5. Known traps

1. **The ledger reads tail-first.** `fix_plan.md`'s `## Now` head carries the top open
   goal, but the live state — the newest banners, pauses, councils — is appended at the
   **tail**. Obeying the head alone can open a stale goal beneath an active founder
   pause. `head fix_plan.md` is the wrong instinct here.
2. **A terminal has no undo.** Every other harness shows a diff before it writes; here
   there is nothing between an intention and the filesystem.
3. **Never `pkill`; never remove a container another worker owns.** Test containers are
   named by `SPINE_TEST_WORKER`; an unset variable means the bare container name, and
   two runs that both leave it unset destroy each other's database mid-test. Set your
   own worker id. Never touch `spine-the62`.
4. **No compound `&` chains**, and capture whole runs with `> file 2>&1`.
5. **The per-session scratchpad does not survive.** It has destroyed campaign work
   three times. Write into the repository or accept that it is gone.
6. **A script that "passes" proves nothing on its own.** A check that cannot fail is
   not a check; falsify it once against a case you know is bad before you trust a green.
