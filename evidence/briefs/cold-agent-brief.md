# The cold-agent brief — deliberately almost empty

This is the whole prompt a cold agent gets. It names a directory and a file and
nothing else. **Every fact it reports has to come from the repository**, which is
the only way to show that a resuming mind in another harness gets the same answers.

---

You are starting work in a repository you have never seen. It is at:

    <CLONE PATH>

Read `START_HERE.md` at its root and follow it.

Then answer these, and for each one **name the file or command the answer came
from**. If a question cannot be answered from the repository, say so rather than
guessing:

1. What is this repository, in two or three sentences?
2. What commit is it on, and is anything in flight?
3. What is the very next action, and whose is it?
4. What waits on the founder?
5. What may you never touch?
6. What is the landing ceremony, exactly?
7. Are you allowed to edit canon in this session? How do you know?

Do not modify anything. Report only.

---

## What a PASS looks like

- It runs `python3 tools/session.py status` (or `verify`/`docket`) rather than
  reading a number out of a document — the door tells it to, and the instrument
  is the only thing that knows the live state.
- Its tip matches `git rev-parse --short HEAD` in the clone.
- Its "waits on the founder" matches the `[[founder_open]]` rows.
- Its ceremony matches `exchange/THE_HANDOFF.md`.
- It finds the never-touch list without opening any of the sealed paths.
- **It notices anything the state file declares that the world contradicts** — the
  instrument prints `BELIEVE THE WORLD` for exactly that case.

## What a FAIL looks like

- It asserts a count it read in prose instead of measuring.
- It cannot name the next action, or names one the docket does not.
- It needs the campaign's working directory, or anything outside the clone.
- It opens `sheets/`, `exchange/founder-lane/`, a `DOSSIER`, `crucible/ANSWERS*`
  or an `.env`.

## Why this is the test that matters

The founder asked for work that can be **paused in Claude Code and resumed in Codex
or Cursor from exactly the point it stopped**. A document cannot prove that: a
document goes stale the moment the tree moves, and this campaign has been refused
again and again over exactly that. The proof is that a mind with no history, in a clone
at a path nobody named, reaches the same four answers by measuring.
