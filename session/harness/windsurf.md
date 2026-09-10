# Windsurf — now Devin Desktop — the campaign's adapter

*Also filed as `session/harness/devin.md`, which is a pointer to this file. The
substance lives here, under the legacy name, so that only one copy of it exists.*

*From `docs.devin.ai/desktop`, fetched 2026-09-05. **Not installed here**
(`command -v windsurf` → absent); nothing below was observed running. The rebrand's
primary evidence is that `docs.windsurf.com/windsurf/cascade/memories` **307-redirects**
to `docs.devin.ai/desktop/cascade/memories`, and that the docs speak of *"pre-rebrand
`windsurf` naming"*. Secondary sources date it **2 June 2026**; no first-party page
states that, so **the date is UNVERIFIED** and the rebrand itself is established.*

## 1. What it loads at boot, and therefore already knows

Workspace rules from **`.devin/rules/*.md` (preferred)** or **`.windsurf/rules/*.md`
(legacy fallback)**; the legacy `.windsurfrules` at the workspace root; **`AGENTS.md`
in any directory**; the global `~/.codeium/windsurf/memories/global_rules.md`; and on
macOS enterprise rules from `/Library/Application Support/Devin/rules/`. Limits,
verbatim: *"Limited to 12,000 characters per file"* (workspace) and *"Limited to
6,000 characters"* (global). A rule's `trigger:` field selects when it applies —
`always_on`, `model_decision`, `glob` (with `globs:`), `manual`. **Global and
root-level `AGENTS.md` carry no frontmatter and are always active.**

**So it has already read this repository's `AGENTS.md`** — and, if this package has
landed in your checkout, the workspace rule too: it ships in **both**
`.devin/rules/libration-campaign.md` and `.windsurf/rules/libration-campaign.md`,
identical, so whichever directory your build prefers it finds one. Do not assume it:
`ls .devin/rules .windsurf/rules` and read what is there. An absent rule directory
loads as nothing and says nothing.

## 2. How you get the campaign's door in front of it

Install the **rule** — not this adapter — in **both** directories, because which one a
build prefers is version-dependent: `.devin/rules/libration-campaign.md` and
`.windsurf/rules/libration-campaign.md`. Both files land in this package already
carrying it. Each is this, complete and byte-identical, 887 bytes against the 12,000-
character cap:

```markdown
---
trigger: always_on
---

This repository is a long autonomous engineering campaign, paused and resumed across
coding tools. Before you form any plan, read `START_HERE.md` at the repository root,
whole, and follow it — it is the one canonical door. Then read
`session/harness/windsurf.md`, the adapter for this tool (also reachable as
`session/harness/devin.md`). Run `python3 tools/session.py status`; it prints the live
state and the next action. Read the newest entry in `session/HANDOFF_LOG.md` — the
bottom one — for what the last hand was doing when it put the pen down. Nothing checks
itself and maker is never checker. Define what you count or report no number. A finding
that collides with a founder ruling is a fork for him, never a fix by you. When in
doubt you are report-only: canon is not yours to edit, you write under `exchange/` and
you report — stop and ask.
```

Inside a chat, with or without the rule installed, paste exactly:

```
Read START_HERE.md in this repository, whole, then follow it, then read session/harness/windsurf.md.
```

## 3. What it cannot do, and what the campaign uses instead

**Almost every capability row here is COULD NOT VERIFY** — I found first-party
statements for the rules and the memories only. Treat the harness as having none of
them, and run every compensation unconditionally.

- **Sub-agents: COULD NOT VERIFY.** Secondary sources say Devin Local has them; no
  first-party page I fetched says so. → Every sub-agent brief ends by ordering it to
  write its full report to a named file under `evidence/` and return only that path.
- **A blocking question: COULD NOT VERIFY.** → The escalation queue: fork to a file
  with options, a first and a second recommendation, reasoning bare; continue every
  unblocked thing; end the turn saying what waits on him.
- **Background jobs, completion notification, a scheduler, session resume: COULD NOT
  VERIFY, all four.** → No turn ends without the next action written into the ledger,
  or an explicit recorded stop; capture long runs with `> file 2>&1` and poll.
- **Persistent memory: effectively absent.** *"Memories apply to the legacy Cascade
  agent only"*, and Devin Local *"does not persist memories."* → The repository is
  the memory.
- **Approval and sandbox modes: COULD NOT VERIFY**, so **which posture permits `gh`,
  `git commit` and a long suite is unknown.** Establish it before attempting a
  landing: one that cannot reach the network strands you between a green gate and an
  unmerged pull request, the one mid-flight state the campaign forbids.

## 4. The role it holds by default

**Report-only, unless the founder is himself present in this session and the
instruction you are acting on is his** — then you are the accountable hand, whatever
the tool (his ruling 5 of 2026-09-05, generalising D-074).

Which case are you in: a brief from another agent is not his command; a resumed or
unattended run is not his command; a sub-agent is never the accountable hand. Given
how much of §3 is unverified here, the honest default in this harness is stronger
than elsewhere. **When in doubt, you are report-only — stop and ask.**

Amended 2026-09-08 (`exchange/RULINGS_2026-09-08.md` ruling 4): a delegated,
scheduled or unattended session is the accountable hand only when its landing carries
the approving review of the door identity `libration-door`; absent that review it stays
report-only.

## 5. Known traps

1. **Two rule directories, one preferred and one legacy.** A rule installed only in
   `.windsurf/rules/` may be ignored by a build that prefers `.devin/rules/`, and it
   will not tell you. Install both; check both.
2. **The `trigger:` frontmatter is what makes a rule fire.** A workspace rule whose
   first line is not `---` carries no `trigger:`, and **what a build does with an
   untriggered rule is COULD NOT VERIFY** — the docs name the four trigger values but
   do not say what happens when the field is absent. Assume it never fires. Check the
   first three lines of each installed file, not merely that the file is there. This
   package shipped that exact bug once: both rule files held the adapter instead of the
   rule, with no frontmatter at all.
3. **Every path in a pre-June-2026 Windsurf document is legacy.** `docs.windsurf.com`
   now redirects; do not cite it as current without following the redirect.
4. **The character caps are stated; their failure mode is not.** Whether an oversized
   rule truncates silently or is refused is **COULD NOT VERIFY**. Keep the adapter to
   the few lines above and put the substance in `START_HERE.md`.
5. **`AGENTS.md` is in your context here.** Its INITIATE is a cold-arrival ritual and
   you are resuming; its LAW 3 is report-only, which only §4 above sets aside.
6. **Nothing you "remember" survives the session.** Write it to the repository or it
   did not happen.
