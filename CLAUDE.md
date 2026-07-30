# CLAUDE.md — the Claude-side door to the Libration AI Platform repo

**The constitution binds first.** Load `3_Engineering.md` (this repo's
traveling copy; §0 — the Card — FIRST) before any work; verify the pins
exactly as `AGENTS.md` INITIATE step 1 does (paste the output, never assert);
declare every task's cliff status and tier (E2.1) before editing. `AGENTS.md`
carries the repo's STANDING BUILD ORIENTATION and THE LAWS — read it on
arrival regardless of which tool you are.

**Which law-role you hold** (the threshold pass found this undefined; defined
2026-07-30, D-074): a session working under the founder's direct, in-session
command is **the accountable hand** — it may edit canon under his word, every
edit disclosed in a work manifest. Any DELEGATED or spawned agent, any session
without his live command, and any foreign-lineage tool is **report-only under
THE LAWS** (`AGENTS.md`): canon is not yours to edit; write under `exchange/`
and report. When in doubt, you are report-only — stop and ask.

**Until the founder's §8b lock word is spoken, the next act on this repo is
his** — orient, verify, and stop.

## gstack (REQUIRED — global install)

**Before doing ANY work, verify gstack is installed:**

```bash
test -d ~/.claude/skills/gstack/bin && echo "GSTACK_OK" || echo "GSTACK_MISSING"
```

If GSTACK_MISSING: STOP. Do not proceed. Tell the user:

> gstack is required for all AI-assisted work in this repo.
> Install it:
> ```bash
> git clone --depth 1 https://github.com/garrytan/gstack.git ~/.claude/skills/gstack
> cd ~/.claude/skills/gstack && ./setup --team
> ```
> Then restart your AI coding tool.

Do not skip skills, ignore gstack errors, or work around missing gstack.

Using gstack skills: After install, skills like /qa, /ship, /review, /investigate,
and /browse are available. Use /browse for all web browsing.
Use ~/.claude/skills/gstack/... for gstack file paths (the global path).
