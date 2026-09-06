# HARNESS DOORS — maker's report

*Maker: Claude Opus 5 (1M context), sub-agent of the campaign coordinator.
Started 2026-09-05. Written incrementally as work proceeded, per brief.*

**Status: COMPLETE.** Written incrementally; §§1-3 before the files, §§4-11 after.

## 0. What I was asked to make

Thin per-harness adapters (`harness/<name>.md` × 7 + `generic.md`), one canonical
harness-neutral door (`START_HERE.md`), a Cursor-format adapter
(`cursor-rules.mdc`), and a draft amendment for the founder's own hand
(`AGENTS_AMENDMENT_FOR_HIS_HAND.md`). All under
`/Users/deepankerseth/Work/libration-campaign/build/harness/`. Nothing written
into the repository.

## 1. Local probe — what is actually installed on this machine (2026-09-05)

| tool | probe | result |
|---|---|---|
| Codex CLI | `command -v codex; codex --version` | `/opt/homebrew/bin/codex`, `codex-cli 0.145.0` |
| Claude Code | `claude --version` | `2.1.261 (Claude Code)` at `~/.local/bin/claude` |
| Cursor | `command -v cursor` | **absent from PATH**; `~/.cursor/` exists (extensions, projects, `skills-cursor`, `hooks.json`, `agents/`) |
| Windsurf | `command -v windsurf` | absent |
| Aider | `command -v aider` | absent |
| Copilot CLI | `command -v copilot`; `gh extension list` | absent; no gh extensions installed |
| gh | `command -v gh` | `/opt/homebrew/bin/gh` |
| npm globals | `npm ls -g --depth=0` | `@openai/codex@0.145.0`, `npm@11.12.1`, `uipro-cli@2.2.3` |

Consequence: **only Codex and Claude Code are locally verifiable.** Everything
claimed about Cursor, Windsurf, Aider and Copilot in this package is from vendor
documentation fetched on 2026-09-05, and every such row is marked with its
source and date. Nothing about them was observed running.

## 2. Boot-file table — what each harness reads before you say anything

Every row was fetched or probed on **2026-09-05**. "Cap" = documented size or
truncation limit. Rows marked *(local)* were verified on this machine.

| harness | reads automatically, in precedence order | cap | source |
|---|---|---|---|
| **Claude Code** | managed policy `/Library/Application Support/ClaudeCode/CLAUDE.md` (macOS) → `~/.claude/CLAUDE.md` → every `CLAUDE.md`/`CLAUDE.local.md` from the filesystem root **down** to cwd → `./CLAUDE.md` or `./.claude/CLAUDE.md` → `./CLAUDE.local.md`; plus `.claude/rules/*.md` (no `paths:` = every session) and `~/.claude/rules/`; plus auto memory `~/.claude/projects/<project>/memory/MEMORY.md`; subdirectory `CLAUDE.md` loads **on demand** when Claude reads files there. `@path` imports expand at launch, **max depth four hops**. | CLAUDE.md **"up to 4 MiB in full and skips a larger file"**; target under 200 lines. `MEMORY.md`: **first 200 lines or 25 KB, whichever comes first**. | code.claude.com/docs/en/memory, fetched 2026-09-05 |
| **Claude Code — AGENTS.md** | **Does not read it.** Verbatim: *"Claude Code reads `CLAUDE.md`, not `AGENTS.md`."* Remedy the doc itself gives: a `CLAUDE.md` containing `@AGENTS.md`, or a symlink. | — | same page, 2026-09-05 |
| **Codex CLI 0.145.0** *(local)* | `~/.codex/AGENTS.override.md` else `~/.codex/AGENTS.md` → project files from the **git root down to cwd**, at each level `AGENTS.override.md`, then `AGENTS.md`, then `project_doc_fallback_filenames`; **at most one file per directory**; concatenated root-first. Verbatim: *"Files closer to your current directory override earlier guidance because they appear later in the combined prompt."* | `project_doc_max_bytes`, **32 KiB default**; at the cap it stops adding files. | learn.chatgpt.com/docs/agent-configuration/agents-md, fetched 2026-09-05 (**no publication date on the page** — I looked) |
| **Cursor 3.18.9** *(app present locally; CLI absent from PATH)* | `.cursor/rules/*.mdc` (Project Rules, `.md` **ignored** — no frontmatter), `AGENTS.md` at project root **and in any subdirectory**, User Rules. Verbatim: *"Rules are applied in this order: Team Rules → Project Rules → User Rules."* Nested `AGENTS.md`: *"Instructions from nested `AGENTS.md` files are combined with parent directories, with more specific instructions taking precedence."* | Guidance only: *"Keep rules under 500 lines"*; **no hard truncation limit documented**. | cursor.com/docs/rules, fetched 2026-09-05 |
| **Windsurf → now Devin Desktop** | `.devin/rules/*.md` (**preferred**) or `.windsurf/rules/*.md` (**legacy fallback**); legacy `.windsurfrules` at workspace root; `AGENTS.md` in any directory; global `~/.codeium/windsurf/memories/global_rules.md`; enterprise `/Library/Application Support/Devin/rules/` (macOS). | Verbatim: *"Limited to 12,000 characters per file"* (workspace rule) and *"Limited to 6,000 characters"* (global rules). | docs.devin.ai/desktop/cascade/memories, fetched 2026-09-05 — `docs.windsurf.com` **307-redirects there**, which is itself the evidence of the rebrand |
| **Aider** | **Nothing instructional.** It auto-discovers only `.aider.conf.yml` — *"Your home directory. The root of your git repo. The current directory."* — and no convention/instruction markdown loads without a flag. | — | aider.chat/docs/config/aider_conf.html + /docs/usage/conventions.html, fetched 2026-09-05 |
| **GitHub Copilot CLI** | User-level `$HOME/.copilot/copilot-instructions.md` and `$HOME/.copilot/instructions/**/*.instructions.md`; repository `.github/copilot-instructions.md` and `.github/instructions/**/*.instructions.md`; agent files **`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`**. Verbatim: *"the repository root, the current working directory, intermediate directories between them, and any directories nested in the path of a file it is working on."* Also verbatim: *"does not define a general precedence order between these files."* | none documented | docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-custom-instructions, fetched 2026-09-05 |
| **Bare terminal** | Nothing. There is no boot file, no context, no memory. | — | by definition |

## 3. Capability table — present / absent / unverified

Legend: **Y** present · **N** absent · **?** could not verify. Every cell's
source and date is in the notes beneath.

| capability | Claude Code | Codex | Cursor | Devin Desktop (Windsurf) | Aider | Copilot CLI | bare terminal |
|---|---|---|---|---|---|---|---|
| sub-agents | **Y** | **Y** | **Y** | **?** | **N** | **Y** | N |
| → parent gets raw output or a summary | **summary** | **summary** | **summary** | ? | — | **summary** | — |
| blocking question to the human | **Y** in the main session, **N** in sub-agents | **N** headless (`exec` has no `-a`); Y interactively | ? | ? | **N** in `--message` mode | ? | N |
| background job + completion notification | **Y** | **?** | **Y** (background subagents) | ? | **N** | ? | N (`&` + poll by hand) |
| scheduler | **Y** (observed in this session) | **N** (zero `cron` strings in the binary) | ? | ? | **N** | ? | **Y** (`cron`, `launchd`) |
| persistent memory across sessions | **Y** (auto memory) | **present but OFF** (`memories stable false`) | **?** | legacy Cascade **Y**, Devin Local **N** | **N** | **Y** (Copilot Memory) | N |
| session resume with context | **Y** | **Y** | **Y** | ? | `--restore-chat-history` (default `False`) restores prior chat messages — a transcript, not context | **Y** | N |
| a posture that permits `gh` + `git commit` + long tests unattended | `--permission-mode bypassPermissions` | `-s danger-full-access -a never` | `--force` + `--sandbox disabled` (inferred from the two flag texts, not from one sentence) | ? | `--yes` | `--allow-all-tools` / `--allow-all` | native |

**Notes and sources, all fetched or probed 2026-09-05.**

- **Claude Code sub-agents return a summary.** Verbatim from code.claude.com/docs/en/sub-agents: *"the subagent does that work in its own context and returns only the summary."* A **fork** is the exception: *"A fork is a subagent that inherits the entire conversation so far instead of starting fresh."* Sub-agent startup loads the whole CLAUDE.md hierarchy but **not** the parent's auto memory: *"the main conversation's auto memory isn't loaded."*
- **Claude Code blocking question.** `AskUserQuestion` exists in the main session. It is **not available to sub-agents**: open issue anthropics/claude-code#34592, titled *"AskUserQuestion unavailable in all sub-agent contexts despite docs stating foreground pass-through"* (seen in search results 2026-09-05; I did not open the issue to confirm its current state). First-hand corroboration: this sub-agent session's own tool list contains no `AskUserQuestion`.
- **Claude Code background jobs.** First-hand: this session's own Bash tool contract reads *"`run_in_background` runs the command detached: it keeps running across turns and re-invokes you when it exits."*
- **Claude Code scheduler.** First-hand: this session's skill list carries `loop` (*"Run a prompt or slash command on a recurring interval"*) and `schedule` (*"scheduled cloud agents (routines) that execute on a cron schedule"*). Availability is per-install; treat as observed here, not as universal.
- **Claude Code permission modes.** `--permission-mode` accepts `default`, `acceptEdits`, `plan`, `auto`, `dontAsk`, `bypassPermissions` (code.claude.com/docs/en/cli-reference). **COULD NOT VERIFY** what `auto` and `dontAsk` do with a network command such as `gh`; only `bypassPermissions` is documented as skipping every prompt.
- **Codex.** All rows re-checked against the prior survey; `codex exec --help` was re-run locally today and confirms **no `-a`/`--ask-for-approval`** on `exec` while `codex --help` has it. Docs verbatim: *"in non-interactive flows, or whenever a run can't surface a fresh approval, an action that needs new approval fails."*
- **Cursor sub-agents.** cursor.com/docs/agent/subagents: invoked by `/name` or natural language; *"The subagent receives a prompt with all necessary context, works autonomously, and returns a final message with its results."* Foreground *"Blocks until the subagent completes"*; background *"Returns immediately."*
- **Cursor memories.** cursor.com/docs/agent/chat/memories returned **HTTP 404**. **COULD NOT VERIFY** whether Cursor has persistent cross-session memory.
- **Cursor CLI flags.** cursor.com/docs/cli/reference/parameters: `-p/--print`, `--output-format text|json|stream-json`, `--model`, `--resume [chatId]`, `--continue`, `--force` (*"Force allow commands unless explicitly denied"*, alias `--yolo`), `--sandbox enabled|disabled`, `--mode plan|ask`, `-w/--worktree`, `--workspace`.
- **Devin Desktop.** Nearly every capability row is **?**. `docs.windsurf.com/windsurf/cascade/memories` **307-redirects to `docs.devin.ai/desktop/cascade/memories`** — that redirect is my primary evidence of the rebrand; the docs themselves speak of *"pre-rebrand `windsurf` naming"*. Memories: *"Memories apply to the legacy Cascade agent only"* and Devin Local *"does not persist memories."* Secondary sources give the rebrand date as **2 June 2026** and say Devin Local supports subagents — **I found no first-party page stating either, so both are UNVERIFIED.** Corroboration that `.devin/rules/` is real: Anthropic's own memory doc says `/init` reads *"`AGENTS.md`, `.devin/rules/`, `.windsurf/rules/` or `.windsurfrules`, and `.clinerules`."*
- **Aider.** aider.chat/docs/scripting.html documents `--message/-m` (*"Specify a single message to send GPT, process reply then exit (disables chat mode)"*), `--message-file/-f`, `--yes`. The page **does not mention** sub-agents, background jobs, a scheduler, persistent memory, or session resume — absence of documentation, which I record as **N documented**, not as proof of absence.
- **Copilot CLI.** Custom agents live in `.github/agents`, in the `{org}/.github` repo, and in `~/.copilot/agents`; *"Work performed by a custom agent is carried out using a subagent."* `--resume` / `/resume` restore a session *"with the saved context."* Copilot Memory builds *"a persistent understanding of your repository by storing 'memories'."* Permission flags: `--allow-all-tools`, `--allow-tool`, `--deny-tool`, `--allow-all`/`--yolo`, `--allow-all-paths`, `--allow-all-urls`, `-p/--prompt`. Config at `~/.copilot/config.json`, overridable with `COPILOT_HOME`. GA date given by docs as **2026-02-25** (secondary phrasing in search results; not opened).

## 4. Files written, with line counts

All under `/Users/deepankerseth/Work/libration-campaign/build/harness/`. **Nothing
was written, staged or committed in the repository.** `git status --porcelain` in
`Libration AI Platform` was empty when I checked and I ran no write there; tip at
the time of writing was `b677677`.

| file | lines | what it is |
|---|---|---|
| `START_HERE.md` | 79 | the one canonical door, harness-neutral |
| `claude-code.md` | 87 | adapter |
| `codex.md` | 94 | adapter |
| `cursor.md` | 91 | adapter |
| `windsurf.md` | 96 | adapter (Devin Desktop) |
| `aider.md` | 98 | adapter |
| `copilot.md` | 99 | adapter |
| `bare-terminal.md` | 96 | adapter |
| `generic.md` | 94 | adapter for any harness not listed |
| `cursor-rules.mdc` | 66 | the Cursor adapter in Cursor's own format |
| `MIRROR_SPEC.md` | 208 | ruling 4: the spec for the `CLAUDE.md`/`AGENTS.md` merge |
| `mirror_check.py` | 182 | ruling 4: the instrument that enforces the mirror |

Twelve files. **Deviation, declared:** the brief asked for adapters of ~40–70 lines
and mine are 87–99. I cut a first draft of 104–120 down to this and stopped. Going
below ~85 means dropping either a verbatim citation, a paste-ready command, or a
named compensation — all three of which the same brief requires. I judged the
citations and the compensations worth more than the line count and am reporting the
overrun rather than hiding it. `START_HERE.md` meets its hard limit: **79 < 80.**

Every adapter has the identical five-section order, so they diff cleanly:
1 what it loads at boot · 2 how you get the door in front of it · 3 what it cannot
do and the compensation · 4 the role it holds by default · 5 known traps.

## 5. Exact install paths

| artifact | install at | note |
|---|---|---|
| `START_HERE.md` | `<repo>/START_HERE.md` | repo root — both the Cursor rule and the `@START_HERE.md` import resolve from there |
| the eight adapters | `<repo>/session/harness/<name>.md` | `claude-code`, `codex`, `cursor`, `windsurf`, `aider`, `copilot`, `bare-terminal`, `generic` |
| `cursor-rules.mdc` | `<repo>/.cursor/rules/libration-campaign.mdc` | **must be `.mdc`** — *"A plain `.md` file in `.cursor/rules` is ignored"*. Keep a second copy at `session/harness/cursor-rules.mdc`, which is where `cursor.md` points |
| the Windsurf rule (text inline in `windsurf.md`) | `<repo>/.devin/rules/libration-campaign.md` **and** `<repo>/.windsurf/rules/libration-campaign.md` | both, because which one a build prefers is version-dependent |
| the Aider config (text inline in `aider.md`) | `<repo>/.aider.conf.yml` | carries `auto-commits: false` and `dirty-commits: false` — see §7 |
| `mirror_check.py` | `<repo>/tools/mirror_check.py` | `from mirror_check import verify_mirror` inside `tools/session.py verify` |
| `MIRROR_SPEC.md` | wherever drafted briefs land under `evidence/` | it is a spec for a maker, not canon |
| the `@START_HERE.md` line | the shared body of the mirrored `CLAUDE.md`/`AGENTS.md` | an import in Claude Code, an include in Copilot CLI, inert text elsewhere |

**Every one of these paths is outside `exchange/`.** Under ruling 5 only a session
under the founder's live command may land them. That is the coordinator's call, not
mine.

**Landing-order dependency:** `START_HERE.md` step 1 runs `python3 tools/session.py
status`. If the door lands before the sibling's tool, the first instruction a fresh
agent follows fails. Land the tool first, or land them in one change.
## 6. What supersedes `THE_HANDOFF.md` §6 — and two defects I found in it

§6 is titled *"THE TRANSLATION — what changes now that the harness is Codex"*. Its
whole frame is Claude-Code-as-baseline, Codex-as-the-new-thing. **That frame is what
I replaced.** In its place: one door (`START_HERE.md`), one adapter per harness in an
identical five-section shape, and a capability matrix in which Claude Code is one row
of seven rather than the reference point. §6's Codex facts survive intact inside
`session/harness/codex.md`; what does not survive is the idea that the campaign has a
home harness.

Three substantive changes:

- **The role rule.** §6/§0 required the founder's charter in the boot command.
  Ruling 5 of 2026-09-05 keys the role on his live command whatever the tool, so every
  adapter now says that and no adapter asks for a charter.
- **The evidence paths.** §6 and §7 point at `~/Work/libration-campaign`, outside
  version control. Ruling 3 moves that into `evidence/`, and every file I wrote points
  at the repo-relative path.
- **"A handoff document at the repo root cannot outrank `AGENTS.md`."** True of Codex,
  and I confirmed it. It **does not generalise**: Claude Code has
  `--append-system-prompt-file`, Aider has `--read`, and Copilot CLI resolves an
  `@path` include *"immediately"*. Three of seven harnesses can be pointed at a file.

**Defect 1 — §10 says Claude Code sub-agents return their full text. Current Claude
Code documentation says the opposite.** §10, verbatim: *"Sub-agents return their full
text, not a summary."* `code.claude.com/docs/en/sub-agents`, fetched 2026-09-05,
verbatim: *"the subagent does that work in its own context and returns only the
summary."* So §6.2's contrast — Codex *"survives, weakened"* against a Claude baseline
of full text — is not a real difference: **no harness surveyed returns raw
intermediate output; all four that have sub-agents return a composed final message.**
Hedge carried exactly: this is one first-party document against another, both quoted,
**not an experiment I ran** — a competing reading is that "summary" names the
sub-agent's own final message, which can be as long as the sub-agent writes, in which
case the two docs describe the same thing in different words. Either way the
practice §10 prescribes is right and its stated reason is not. **Consequence for the
campaign: "write your full report to a named file and return only the path" is not a
Codex-only rule. It binds in Claude Code too, and every adapter says so.**

**Defect 2 — §10 says `AskUserQuestion` "exists again; use it for forks rather than
parking them." That is false for the sessions this campaign actually uses.** It is
unavailable in sub-agent contexts: open issue `anthropics/claude-code#34592`, titled
*"AskUserQuestion unavailable in all sub-agent contexts despite docs stating
foreground pass-through"* — **seen only as a search-result title on 2026-09-05; I did
not open the issue and cannot speak to its current state.** First-hand corroboration
that does not depend on the issue: this sub-agent session's own tool list contains no
`AskUserQuestion`. Since this campaign runs its makers and doors as sub-agents, **the
escalation queue is the mechanism in Claude Code too**, and the adapters say so.

## 7. The ruling-4 deliverables

`MIRROR_SPEC.md` and `mirror_check.py`, replacing the amendment draft the original
brief asked for. **`AGENTS.md` is in the `3_Engineering.md` §22 sealed set** — I
re-tested it today: it exists, 8,042 bytes. **Only ruling 4 of 2026-09-05 admits this
change**, in the same shape as ruling 6 of 2026-09-03 admitted one change to the
sealed workflow: one written permission, for one change, named in the commit. It is
not a precedent. **I did not edit it, and no agent should read this package as
permission to.**

**The marker: a markdown heading, not an HTML comment.** The deciding fact is
first-party and load-bearing — `code.claude.com/docs/en/memory`, fetched 2026-09-05:
*"Block-level HTML comments (`<!-- maintainer notes -->`) in CLAUDE.md files are
stripped before the content is injected into Claude's context."* A comment fence would
be **invisible to exactly one of the two harnesses the mirror exists for**: the block
content would still arrive, unbounded, with nothing marking where it began or ended.
That is this campaign's own known silent-failure shape. The exact fence:

```
## HARNESS BLOCK: CLAUDE CODE ONLY
*If you are not CLAUDE CODE, ignore this block: it is not addressed to you.*
…
## END HARNESS BLOCK
```

ASCII only, so `grep` and a diff treat it identically. The guard line is mandatory and
checked, because **Copilot CLI reads both `AGENTS.md` and `CLAUDE.md`** and its
deduplication only removes *identical* copies — a Copilot session will hold two
harness blocks, neither addressed to it, and the guard line is the only thing that
says so.

`mirror_check.py` exposes `check_mirror(claude_text, agents_text)` and
`verify_mirror(repo_root)`, both returning a list of failure strings where `[]` is a
pass. It fails on a missing file, not exactly one start marker, not exactly one end
marker, an end before its start, a wrong guard line, the same label in both files, a
block at a different line offset, and any byte difference in the stripped body —
reporting how many lines differ and the first one from both files. Its own tests run
with `python3 mirror_check.py` and print **10 of 10 — 1 clean-pass case, 8
falsification cases each required to turn red for a named reason, 1 missing-file
case** (1 + 8 + 1 = 10). One falsification mutates a single byte of a body that has
just passed, because a check that cannot fail is not a check.

**Two collisions the merge maker will hit, which are forks and not fixes**, both
named in the spec: (a) `CLAUDE.md` says *"Until the founder's §8b lock word is spoken,
the next act on this repo is his"* while `AGENTS.md` says *"The build OPENED on the
founder's §8b lock word, 2026-07-31"* — both cannot be shared and one is stale, and
which is his call; (b) every *"this file"* self-reference must be rewritten to name
the file, because in a mirrored pair identical text resolves to different files and
the checker cannot see it.
## 8. Every COULD NOT VERIFY

Mine, in this survey. The prior Codex survey's seven are separate and still stand
(§9).

1. **Cursor persistent memory.** `cursor.com/docs/agent/chat/memories` returned
   **HTTP 404** (2026-09-05). Tried: that URL, plus a keyword search that returned only
   third-party memory plugins. No first-party statement found either way.
2. **The Cursor CLI's binary name.** The docs page writes the command as `agent`; the
   published installer is described as installing `cursor-agent`. Not installed here
   (`command -v cursor` → absent), so I could not settle it. Tried:
   `cursor.com/docs/cli/overview`, `cursor.com/docs/cli/reference/parameters`,
   `command -v`, and `ls /Applications/Cursor.app/Contents/Resources/app/bin/` — which
   holds `cursor` and `code`, both VS-Code-style launchers, not the agent.
3. **Whether `--force` plus `--sandbox disabled` is what lets Cursor run `gh`,
   `git commit` and a long suite unattended.** Inferred from the two flag descriptions;
   no single sentence says it.
4. **Devin Desktop: sub-agents, blocking question, background jobs, scheduler, session
   resume, approval and sandbox modes — six rows.** Tried:
   `docs.devin.ai/desktop`, `docs.devin.ai/desktop/getting-started/overview` (**404**),
   `docs.devin.ai/desktop/cascade/memories`, and a keyword search. The memories page is
   the only capability statement I found.
5. **The Windsurf→Devin Desktop rebrand date.** Secondary sources say **2 June 2026**;
   no first-party page states it. What I *can* evidence is the rebrand itself:
   `docs.windsurf.com/...` **307-redirects** to `docs.devin.ai/desktop/...`, and the
   docs speak of *"pre-rebrand `windsurf` naming"*.
6. **What happens to a Devin Desktop rule over its stated 12,000-character cap** —
   silent truncation or refusal. The cap is stated; its failure mode is not.
7. **Claude Code's `auto` and `dontAsk` permission modes on a network command.** The
   CLI reference names them; only `bypassPermissions` is documented as skipping every
   prompt.
8. **The current state of `anthropics/claude-code#34592`** (AskUserQuestion in
   sub-agents). I have its title from a search result and first-hand corroboration from
   my own tool list; I did not open the issue.
9. **Copilot CLI: a blocking question, background jobs with notification, and a
   scheduler.** Tried:
   `docs.github.com/copilot/concepts/agents/about-copilot-cli`,
   `.../set-up-copilot-cli/configure-copilot-cli`,
   `.../customize-copilot/add-custom-instructions`, and
   `.../use-copilot-cli/customize-copilot-cli` (**404**).
10. **Aider's sub-agents, background jobs, scheduler and persistent memory.** Absent
    from `aider.chat/docs/scripting.html` and `.../config/options.html`. **Absence from
    the documentation is not proof of absence**, and I record it as the former.
11. **Whether Copilot CLI or Cursor imposes any size limit on instruction files.** None
    documented on the pages I fetched.
12. **Nothing about Cursor, Windsurf, Aider or Copilot was observed running.** None of
    the four is installed on this machine. Only Codex 0.145.0 and Claude Code 2.1.261
    were probed directly.

## 9. Where I checked the prior Codex survey

`/Users/deepankerseth/Work/libration-campaign/CODEX_FACTS.md`, read in full alongside
`CODEX_HELP_VERBATIM.txt`. I re-tested four of its load-bearing claims rather than
repeating them:

| claim | how I re-tested it | result |
|---|---|---|
| C6 — the AGENTS.md discovery order, the one-file-per-directory rule, `project_doc_max_bytes` at 32 KiB | re-fetched `learn.chatgpt.com/docs/agent-configuration/agents-md` today | **confirmed**, including that the page still carries **no publication date** |
| B4 — `-a/--ask-for-approval` present on `codex` but **absent from `codex exec`** | ran `codex exec --help` and `codex --help` today and grepped both | **confirmed** — `exec` has `-s` and no `-a`; the top-level command has `-a` at line 105 of its help |
| C8 — this repo's `AGENTS.md` is 8,042 bytes, under the cap, so it loads whole every invocation | `ls -la` on the repo root | **confirmed** |
| B3 — `codex-cli 0.145.0` at `/opt/homebrew/bin/codex` | `command -v codex; codex --version` | **confirmed** |

**I found nothing wrong in it.** Its seven declared COULD NOT VERIFYs still read as
honest, and its hedges are carried into `session/harness/codex.md` verbatim. Two
claims I did **not** re-test and am therefore relaying rather than confirming: D13's
*"zero `cron` strings in the binary"* (I did not run `strings` over the 271 MB binary)
and D10's `codex features list` output. Both are relayed with the survey named.

One thing the survey is right about that is easy to over-read: its C7 sentence
*"There is no CLI flag that passes an instructions file"* is scoped to Codex and is
correct there. `THE_HANDOFF.md` §6.1 generalises it into a claim about handoff
documents as such; §6 of this report shows that generalisation does not hold for three
of the seven harnesses.

## 10. The accounting

**What I got wrong and corrected.**

1. **I was about to recommend an HTML comment as the mirror marker**, which is the
   conventional choice and would have been wrong here. Claude Code's own documentation
   falsified it: block-level HTML comments are stripped from `CLAUDE.md` before the
   content reaches the model, so the fence would have been invisible to one of the two
   harnesses the mirror exists for. Recommended a heading instead, with the reason on
   the record so the next reader can attack it.
2. **I recorded Aider as having no session resume at all**, from an absence in
   `scripting.html`. `options.html` shows `--restore-chat-history` (default `False`).
   Corrected in the adapter and in the capability table — and it is a transcript, not
   context, which the table now says.
3. **My first draft of the adapters ran 104–120 lines against a brief asking for
   ~40–70.** I cut them to 87–99 and stopped, and declared the residual overrun in §4
   with the reason rather than trimming a citation or a compensation to hit a number.
4. **I fetched two Cursor and Claude documentation URLs that no longer exist**
   (`docs.cursor.com/context/rules` → 308, `docs.claude.com/en/docs/claude-code/memory`
   → 301) and followed both redirects rather than citing the stale paths. Two other
   URLs I tried returned 404 and are named in §8 as tried-and-failed, not as absent
   features.
5. **I nearly reported Windsurf as a separate live product.** It is Devin Desktop; the
   redirect is the evidence. I have kept the file named `windsurf.md` because that is
   the name a resuming agent will look for, and said so in its first line.

**What I did not do.** I did not run a session in any harness, including Codex — the
brief forbade starting one, and Cursor, Windsurf, Aider and Copilot are not installed.
I did not edit, stage or commit anything in the repository, did not run `land.sh`,
`crucible/boot.sh --freeze` or a container, and opened no `sheets/*`,
`exchange/founder-lane/*`, `DOSSIER`, `crucible/ANSWERS*` or `.env`. I read `AGENTS.md`
and did not edit it.

**One thing for the founder, not for us.** Ruling 5 generalises the accountable-hand
role to any harness under his live command. Every adapter now carries that, and every
adapter also carries the sentence that decides the hard cases: *a brief from another
agent is not his command; a resumed, scheduled or unattended run is not his command; a
sub-agent is never the accountable hand.* **That last clause is my reading of ruling 5
applied to this campaign's own working shape, not a sentence he uttered.** If he means
something narrower or wider by "delegated", it is a one-line correction and eight
files carry it.
## 11. Appendix — the absence claims, tested

Several adapters assert that a rules directory is not present in the repository, and
a rule naming a path that does not exist protects nothing. Each was `test -e`'d on
2026-09-05 at tip `b677677`:

| path | result |
|---|---|
| `.cursor/` | absent |
| `.devin/` | absent |
| `.windsurf/` | absent |
| `.windsurfrules` | absent |
| `.aider.conf.yml` | absent |
| `.github/copilot-instructions.md` | absent |
| `.github/agents/` | absent |
| `CLAUDE.local.md` | absent |
| `.claude/rules/` | absent |
| `tools/` | absent — the sibling's `tools/session.py` does not exist yet |
| `AGENTS.md` | present, 8,042 bytes (sealed) |
| `CLAUDE.md` | present, 1,941 bytes |
| `.claude/settings.json` + `.claude/hooks/libration-initiate.sh` | present — the `SessionStart` hook named in `claude-code.md` trap 1 |

So today **`AGENTS.md` is the only instruction file any of these seven harnesses
loads from this repository, except in Claude Code, which loads only `CLAUDE.md`.**
That asymmetry is exactly what ruling 4's mirror closes.

*End of report. Tip unchanged at `b677677`; `git status --porcelain` empty.*
