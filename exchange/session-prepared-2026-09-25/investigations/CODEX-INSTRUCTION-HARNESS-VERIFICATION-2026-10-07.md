# Instruction redesign: harness evidence

Observed record clock: 2026-10-06 21:40:32 UTC.
Author: accountable orchestrator. T2 inactive preparation; no active sealed change.
This records observations for the instruction proposal. It grants no authority.

## Installed versions: actual output

`codex --version`, exit 0, tool chunk 16d21f:

```text
WARNING: proceeding, even though we could not create PATH aliases: Operation not permitted (os error 1)
codex-cli 0.154.0
```

The PATH-alias creation failed. That filesystem step remains stopped; no retry,
alternative alias creation, or permission-mode change was attempted. The version
line was returned despite the warning. This was not an automatic approval-review
rejection and proves no successful alias installation.

`claude --version`, exit 0, tool chunk b15ba1:

```text
2.1.286 (Claude Code)
```

No model inference, provider run, global/private setting read, or account
availability probe was performed.

## Supported loading, and its limits

[Official Codex instruction guide](https://learn.chatgpt.com/docs/agent-configuration/agents-md),
read in this investigation: Codex assembles instructions at session startup,
including global guidance and a project-root-to-working-directory chain. It
selects at most one candidate per directory, preferring AGENTS.override.md,
then AGENTS.md, then configured fallback names. Later directory guidance takes
precedence. The documented cumulative project default is 32 KiB. Actual global
overrides, fallback configuration and effective byte limit were not inspected.

[Official Claude memory guide](https://code.claude.com/docs/en/memory),
read in this investigation: native AGENTS support is documented from 2.1.277.
Default discovery depends on existing CLAUDE files; the supported one-line
`@AGENTS.md` import preserves a single policy source and is deduplicated.
Direct native loading differs in hook and additional-directory behavior.
The observed installed version exceeds that documented introduction. This is
version compatibility, not observed candidate loading. Disabled plugins,
managed settings and other instruction files can affect actual discovery.

The proposed canonical entry budget is 10 KiB, below the documented Codex
default with room for other instructions. That comparison is not proof against
unknown cumulative content or a lower configured limit. The entry's actual
size and complete candidate identity belong in the maker's manifest.

A named repository filename inventory found only the root AGENTS/CLAUDE pair
at pinned main. A root-pair check alone cannot detect newly added shadow
instruction files. The proposal therefore needs a bounded repository-source
check and negative witnesses. Global, ancestor and untracked configuration
remain outside that repository guarantee.

## Model roles: request, support and observation

The founder requests Claude Fable-class/Max for the orchestrator and
Opus-class/High for other roles; Codex Astra-class/Max and Sol-class/High.

[Official Claude model configuration](https://code.claude.com/docs/en/model-config)
lists `claude-fable-5-1` and `claude-opus-5-5`; the observed Claude version
meets the documented minimums. Max is supported through CLI/session/environment
effort selection, but is not an accepted persisted `effortLevel` or
`modelSettings` value. Subagent effort configuration exists. Organization
limits and per-run overrides may alter an effective request. These facts do
not establish account availability or actual settings.

The tools available to this session list `gpt-6-astra` with Max and
`gpt-6.1-sol` with High. Official model pages also document the relevant
effort support:
[GPT-6 Astra](https://developers.openai.com/api/docs/models/gpt-6-astra) and
[GPT-6.1 Sol](https://developers.openai.com/api/docs/models/gpt-6.1-sol).
Neither a tool's model menu nor API documentation is effective-session telemetry.

Existing workers were requested as Sol/High. Four shared concurrency slots,
including root, are available. The available tool inventory supplies no current
model/effort telemetry getter. Root's effective model/effort, worker effective
telemetry, account availability and actual configuration remain unverified.
No repository instruction configures those values or authorizes a paid probe.
Report a confirmed supported alternative if a required setting is unavailable;
do not silently substitute or claim a configured setting was observed.

## What remains unproved

- A cold Claude or Codex session loading the final candidate under its actual
  configuration.
- Enforcement of the final migration by actual required full gates and CI.
- Active sealed enactment, main landing, and remote-clone reproduction.
- Any product capability, acceptance floor, or real-world authority.

Official compatibility, pure structural tests, semantic review, actual harness
loading and integrated acceptance must remain separate claims.

## Scope clarification — CLI internals

The recorded absence of configuration inspection means no explicit agent read of
global/private settings. Internal I/O by either version command was not examined.
The version observations do not prove that the programs performed no internal
configuration access. No such internal-I/O claim supports the migration.
