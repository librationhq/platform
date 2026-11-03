# START HERE

*The one door to this campaign. Every harness's adapter points at this file, and
this file points at everything else. It deliberately carries no counts, no commit
shas and no state — a door that goes stale is worse than no door.*

## What this repository is

**Libration** runs the loop its covenant names — *"Report, understand, route,
fix, guide, prove"* (`1_Vision.md` §II): someone says something is wrong, the
system understands it, routes it to the named human who owns it, tells the people
in harm's way what to do, and proves afterward that it was handled. This
repository is the platform build — a walking skeleton of that loop on a fictional
campus, run as a long autonomous engineering campaign under the founder's written
charter (`CAMPAIGN_CONTRACT.md`).

**Never describe what is built from a banner or a merged pull-request title.** The
honest account, with the exclusions the code names about itself, is in the
docstrings of `packages/spine/tests/test_walk_join.py` and `packages/spine/walk.py`.
Quote those, not us.

## Do these three things, in this order

1. **Run the instrument, then read the last hand's note.** The instrument prints the
   live state, what is in flight, and the next action; nothing in this file duplicates
   it. The note says what the hand before you was actually doing when it stopped, which
   no measurement of the tree can tell you.

   ```bash
   python3 tools/session.py status
   awk '/^## /{e=""} {e = e $0 ORS} END{printf "%s", e}' session/HANDOFF_LOG.md
   ```

   That `awk` prints the newest entry **whole, with its header**: it starts a fresh
   buffer at each `## ` line and prints the last one at end of file, so it cannot rot as
   entries grow. A fixed `tail -N` does rot, and did — it stood here until the log
   outgrew it and began landing *inside* the newest entry, showing a fragment with no
   timestamp and no commit.

   `session/HANDOFF_LOG.md` is append-only and **newest at the bottom** — one entry per
   pause, landing or resume, carrying the commit, the tree, what was done, what is next
   and what is unfinished. It is the one artefact that survives a change of harness, and
   reading it is the whole of resuming. Append to it before you stop; `python3
   tools/session.py pause` writes the entry for you.

2. **Read `exchange/THE_HANDOFF.md`, whole.** It is this campaign's doctrine,
   ceremony and judgment: the walls you may never touch (§2), the laws with the
   landing each one cost (§3), the exact commands of a landing (§4), the worked
   adjudications (§5), and the errors ledger in the first person (§8). Read it
   before you form any plan.

3. **Read your own harness's adapter** at `session/harness/<yours>.md` — one of
   `claude-code`, `codex`, `cursor`, `windsurf` (also filed as `devin`, the tool's
   current name), `aider`, `copilot`, `bare-terminal`, or `generic` if yours is not
   among them. `ls session/harness/` if you are unsure. It tells you what your tool
   loaded before you arrived, the one command for it, what it cannot do, what this
   campaign uses instead, and where the state is.

## On a new machine

```bash
git clone https://github.com/librationhq/platform.git && cd platform
python3 tools/session.py resume --harness claude-code   # or codex, or cursor
```

Two commands orient any of the three harnesses — no vault, nothing global.
`resume` **appends an entry to `session/HANDOFF_LOG.md`**; use it when you are
taking the work. `status` (step 1) measures the same tree and writes nothing.

No vault means **TRAVELING mode** — the `SessionStart` hook's own words: *"vault
unreachable, the law travels with this repo"*. Read `./1_Vision.md`, then
`./3_Engineering.md` (§0, the Card, first), then its GOAL-DIGEST block — *"a
complete lawful basis for the work; what is held close does not travel and is
not needed"* (`.claude/hooks/libration-initiate.sh`).

**Orienting needs none of this; the GATE does.** `scripts/land.sh` needs `gh` on
PATH, and it installs the web dependencies itself — `npm --prefix web ci`, from
the tracked `web/package-lock.json` — before running `npm --prefix web test`,
`npm --prefix web run build` and `python3 evals/run_evals.py`. **That install
line is what makes a fresh clone able to gate at all.** A clone has no
`web/node_modules`, and the web tests run from it; the control installs the
locked set in the real gate rather than trusting whatever is on disk — it is the `else` of `land.sh`'s
`LAND_VERIFY` branch, so a run with `LAND_VERIFY` set installs nothing. You need **node** and **npm** on PATH for it.

`db-apply` drives real PostgreSQL over Docker; a daemon-down machine reads an
honest RED from `evals/run_evals.py`. CI installs Python 3.14
(`.github/workflows/ai-code-gates.yml`), the interpreter the image ships;
`land.sh` prints the one it actually ran — **not the same oracle**.

**A landing must also declare its basis**, or the gate refuses before it starts:
the message's last paragraph carries `Landing-Basis: founder <YYYY-MM-DD> · …`
or `Landing-Basis: unattended · …`, contiguous with the session and attribution
trailers and with no blank line between them. `exchange/THE_HANDOFF.md` §4.9 has
the shape; `evals/check_landing.py` is the checker that reads it in CI.

## The three laws, held from the first minute

1. **Nothing checks itself, and maker ≠ checker is absolute.** Every artifact is
   made by one agent and verified by a different one that made none of it. That
   includes you: you do not door your own work, and you do not door your own cure.
2. **Define what you count, or report no number.** Every count carries its
   definition and its split. Headline numbers whose parts do not sum have cost
   this campaign landings.
3. **A finding that collides with a founder ruling is a fork for him, never a fix
   by you.** Write it up with its options, a first and a second recommendation,
   and the reasoning bare. Then stop and say what waits on him.

## Which role you hold

**A session under the founder's direct, live command is the accountable hand,
whatever the tool** — it may edit canon under his word and land changes through
the ceremony in `exchange/THE_HANDOFF.md` §4. **Anything delegated, scheduled, resumed
unattended, or spawned by another agent is report-only** — canon is not yours to
edit; you write under `exchange/` and you report. That is the founder's ruling 5
of 2026-09-05, which generalises decision D-074 and removes the need for a
per-harness charter.

**What lets an unattended session land, since 2026-09-12.** Ruling 4 of
2026-09-08 made the door identity `libration-door`'s approving review the
substitute for his presence. **That mechanism is retired.** Ruling 12 of
2026-09-12 set `required_approving_review_count` on `main` from 1 to 0 — the
approval requirement is gone and the reader stays. What a refusal is instead is
ruling 28 of 2026-09-13, recorded at `exchange/STANDING_AUTHORITY.md`: a checker
that judges and refuses "always blocks, with no override below him", while one
that cannot judge "is recorded as could-not-judge and does not block, provided
the oracle is green and at least two checkers that built none of it signed".
That binds the hands that merge; it says nothing about what GitHub enforces at
the merge.
Ruling 13 of 2026-09-12 named the
replacement: *"A landing merges when the suite is green, a checker that did not
build it has signed, and the landing declares its basis in its own commit."*
His ruling 19 of 2026-09-13 grants the hand standing authority to land
corrections, cures and mechanical fixes on exactly those three conditions. The
principle of the 2026-09-08 amendment is not reversed; only its mechanism is.
So a delegated or unattended session declares `Landing-Basis: unattended · …`
and names the checker that signed. A door's APPROVE is not a gate; a door's
REFUSAL binds the hand that merges.

How you tell which case you are in: you are the accountable hand only if the
founder himself is present in this session and the instruction you are acting on
is his. A brief written by another agent is not his command. A scheduled or
auto-resumed run with no human in it is not his command. **When in doubt, you are
report-only — stop and ask.**

## Where the evidence is, and what this file will not tell you

The gate captures, the door reports and the drafted briefs **belong** in the repository
under `evidence/` — the founder's ruling 3 of 2026-09-05, because a fresh clone or a
harness on another machine had none of them and this campaign's own checker was
asserting against files it could not see.

**Whether that landing has happened is a question with an oracle, and this file
deliberately does not answer it.** Ask `main`, which is what a fresh clone gets; the
working tree is the wrong frame here and has already answered it wrongly once:

```bash
git ls-tree -r --name-only main -- evidence/ | head
```

Nothing printed means the landing is still ahead of you — read the paragraph above as a
ruling, not a description, and expect `evidence/` in the working tree and not in your
clone. Paths printed means it landed and the ruling is the description.

`evidence/makers/` is the one you need not ask about: it is created by the same window
run that puts *this file* in the tree, so the two arrive in one commit or neither does.
It holds what the agent that **did** a piece of work wrote as it went. Once `evidence/`
itself is there, the directory beside it — `evidence/doors/` — holds what an agent that
**verified** work wrote. A door is a check, a maker's report is a claim, which is law 1
above showing up in the filing. Each of those directories carries its own `README.md`
saying what its files are and what a reader may conclude from them.

This file will not tell you **state**. For the tip, the open pull requests, the
docket, what is in flight and what waits on him, run the instrument in step 1. If
this file and the repository ever disagree, **the repository is right and this file
is stale** — say so in your first report instead of working from it.
