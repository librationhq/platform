# OpenAI Codex CLI — the campaign's adapter

*Probed locally 2026-09-05 against `codex --version` → `codex-cli 0.145.0`, and
fetched from `learn.chatgpt.com/docs/agent-configuration/agents-md` the same day
(that page carries no publication date — I looked).*

## 1. What it loads at boot, and therefore already knows

`~/.codex/AGENTS.override.md` if present, else `~/.codex/AGENTS.md` (here: **0
bytes**); then project files from the **git root down to the working directory**, at
each level `AGENTS.override.md`, then `AGENTS.md`, then
`project_doc_fallback_filenames` — **at most one file per directory**, concatenated
root-first. Verbatim: *"Files closer to your current directory override earlier
guidance because they appear later in the combined prompt."* Cap:
`project_doc_max_bytes`, **32 KiB default**; at the cap it stops adding files.

**So it has already read this repository's `AGENTS.md` whole** — THE LAWS, an
INITIATE ritual that ends in STOP, the tail-first ledger rule. **There is no CLI
flag that passes an instructions file**, and a file merely *named* in a prompt is
read only if the model opens it — so **no document in the tree can outrank
`AGENTS.md`. Only the user prompt can.**

## 2. How you get the campaign's door in front of it

A boot command is run before you are anywhere, so it must name an absolute path. Name
it once, in the shell you will launch from — both commands below use it, and it is the
only absolute path in this file:

```bash
REPO="/Users/deepankerseth/Work/Libration AI Platform"   # substitute your own checkout
```

When the founder is driving, from his own shell:

```bash
codex --cd "$REPO" -m gpt-5.6-sol -c model_reasoning_effort="xhigh" -s danger-full-access -a never "$(cat "$REPO/START_HERE.md")"
```

The `$(cat …)` is the point: it puts the door in the **user prompt**, the one channel
that outranks a project document. `-s danger-full-access -a never` is his ruling 2 of
2026-09-05 — `gh` needs network and every weaker posture strands a hand between a
green gate and a merge. Reasoning effort has **no flag**; `-c model_reasoning_effort=`
is the only way to set it.

For an unattended or delegated run, which is report-only, drop the autonomy flags and
let it write only where it may:

```bash
codex --cd "$REPO" -m gpt-5.6-sol -c model_reasoning_effort="xhigh" -s workspace-write "$(cat "$REPO/START_HERE.md")"
```

## 3. What it cannot do, and what the campaign uses instead

- **A sub-agent's parent gets a summary.** Native multi-agent is on (`multi_agent
  stable true`), spawned by natural language, but the parent *"receiv[es] summaries
  from subagents instead of raw intermediate output."* → Every sub-agent brief ends
  by ordering it to write its full report to a named file under `evidence/` and
  return only that path.
- **No blocking question, headless.** `codex exec` has **no `-a`/`--ask-for-approval`
  at all** — re-verified against `codex exec --help` today, while `codex --help` has
  it. Docs: *"in non-interactive flows … an action that needs new approval fails."*
  → The escalation queue: fork to a file with options, a first and a second
  recommendation, reasoning bare; continue every unblocked thing; end the turn saying
  what waits on him. Run plain `codex`, not `codex exec`, if he should answer live.
- **No scheduler.** Two probes on this machine today, `codex-cli 0.145.0`: `codex
  --help` lists **25** subcommands (`help` counted) and none of them schedules
  anything; `codex features list` prints **92** feature flags and **0** of them match
  `schedul` or `cron` —
  `codex features list | grep -icE 'schedul|cron'` → `0`. Both are the tool's own
  account of itself, which is the strongest thing available short of reading its
  source. → No turn ends without the next action written into the ledger, or an
  explicit recorded stop.
- **No memory.** `codex features list | grep '^memories'` on this machine →
  `memories  stable  false`, and `ls -la ~/.codex/memories/` → empty. → The repository
  is the memory: `evidence/`, the ledger, `exchange/THE_HANDOFF.md`, and
  `session/HANDOFF_LOG.md` for what the last hand was doing.
- **Background jobs: COULD NOT VERIFY a first-class API.** → `nohup … > file 2>&1`,
  poll, and checkpoint to the file.

Resume survives (`codex resume`, `codex exec resume --last`, `codex fork`). Whether a
run **killed mid-turn by a rate limit** resumes with full context is **unverified** —
assume it does not. **A resumed session restores your transcript, not the campaign's state.** For that, read the newest entry — the bottom one — in `session/HANDOFF_LOG.md`, where the last hand recorded what it was doing when it put the pen down; `python3 tools/session.py resume` is the other half of the same answer. That is also how you pick up work paused in a *different* harness, which no resume flag can do.

## 4. The role it holds by default

**Report-only, unless the founder is himself present in this session and the
instruction you are acting on is his** — then you are the accountable hand, whatever
the tool (his ruling 5 of 2026-09-05, which generalises D-074 and **removes the need
for the per-harness charter** ruling 1 required — his word is *"per-harness"*,
`exchange/RULINGS_2026-09-05.md` ruling 5). Being Codex is neither a bar nor a
grant.

The accountable-hand role sets aside `AGENTS.md`'s LAW 3 and **only** that. Every
other law of that file binds unchanged. **When in doubt, you are report-only — stop
and ask.**

Amended 2026-09-08 (`exchange/RULINGS_2026-09-08.md` ruling 4): a delegated,
scheduled or unattended session is the accountable hand only when its landing carries
the approving review of the door identity `libration-door`; absent that review it stays
report-only.

## 5. Known traps

1. **`AGENTS.md`'s INITIATE ends in STOP** — a cold-arrival ritual, and its own resume
   door says so. You are resuming. Verify the two pins anyway.
2. **`/handoff` fires a retired mandate.** `~/.codex/prompts/handoff.md` still holds
   the old EXCHANGE mandate. It is the founder's file; no agent overwrites it.
3. **`crucible/boot.sh` act 5 cannot run** — it passes `--reasoning`, which is not a
   flag on any subcommand; it dies at argument parsing. Do not fix it casually: that
   file is doored and near a stamp, and an edit forces a re-freeze.
4. **`-s danger-full-access -a never` leaves the campaign's own refusals as the only
   boundary.** Codex's own help calls the equivalent switch *"EXTREMELY DANGEROUS…
   Intended solely for … environments that are externally sandboxed"*, and this is his
   own machine, which is not one. Read `THE_HANDOFF.md` §2 twice first.
5. **`codex` on `PATH` is not the program that runs.** `file $(command -v codex)` →
   *"a /usr/bin/env node script"*; it resolves platform and arch and spawns a 271 MB
   Mach-O binary under `node_modules/@openai/codex-<platform>/vendor/`. Any `strings`,
   `nm` or size claim taken from the shim is a claim about a launcher. This file
   carried one: it once read *"Zero `cron` strings in the binary"* — true of the shim.
   The native binary has **17** case-insensitive `cron` matches, and all 17 are
   incidental: **5** HTML tag-name regexes containing `acronym`, **6** strings of the
   embedded Sentry SDK's crontab-monitor schema (`Crontab`, `crontab`, `cron.d`,
   `source.crontab`, `cron_illegal_punctuation`, and the monitor-config blob carrying
   `checkin_margin`/`max_runtime`/`timezone`; `strings … | grep -ic sentry` → **39**,
   including `sentry-core-`), **2** `ACRONYMS` source lines, **2** of `Omicron`/
   `omicron`, **1** English sentence containing the word *acronyms*, and **1** unit
   name `micron` inside a romanisation blob. 5+6+2+2+1+1 = 17. Neither number was ever
   evidence about a subcommand.
6. **The 32 KiB cap is shared across every `AGENTS.md` in the path.** Add nested ones
   and the deepest can silently fall off the end.
