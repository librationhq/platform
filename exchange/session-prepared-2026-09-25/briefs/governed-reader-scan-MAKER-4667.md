*Landed copy: 6 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

# MAKER 4667 — the template-store reader scan meets Cut B's three governed console routes: `req`, not `request` (PR-120)

You are MAKER 4667 for the Libration AI Platform (Claude Opus 5.5; your definition pins xhigh effort — the founder asked for high; run as defined and note it). You spawn no agents. Read this whole brief before any command.

## Tier, cliff, role
T0 product respelling with no behaviour change; no cliff; fictional data only. Sub-agent of the accountable hand: one unit, committed locally on your own branch, reported. **No push, no pull request.**

## Basis — pin the tip, refuse if it moved
W2 = `~/.codex/worktrees/platform-landing/Libration AI Platform`. First command: `git -C "~/.codex/worktrees/platform-landing/Libration AI Platform" rev-parse HEAD` must print `f5c4a84db8a5d7e285c543225e583c67eb68f730`; otherwise STOP and write the refusal. Never edit W2. Create your worktree and work ONLY there:
`git -C "~/.codex/worktrees/platform-landing/Libration AI Platform" worktree add "~/Work/.libration-platform-worktrees/gh-reader-scan-4667" -b claude/gh-reader-scan-4667 f5c4a84db8a5d7e285c543225e583c67eb68f730`
Call it WT. Every git command names it; every test runs from WT's root (`env -C "<WT>" …`; no `cd` in chains; no `&` chains). Other makers work in parallel in their own worktrees on other files; never read or touch theirs.

## Walls (narrowed, never widened)
- Sealed, never edited: `.github/workflows/ai-code-gates.yml`, `.gitignore`, `evals/run_evals.py`, `evals/statespec_shards.py`, `loop.sh`, `evals/check_pins.py`, `packages/spine/understand/prompts.py`, `PROMPTS_RATIFICATION.md`, `AGENTS.md`, `CLAUDE.md`, `Dockerfile`, `packages/spine/pyproject.toml`, `3_Engineering.md`, `1_Vision.md`, `CAMPAIGN_CONTRACT.md`.
- Never open `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*`, any `.env`, or `~/Work/Libration Docs`.
- **You do not touch `packages/spine/tests/test_notice_templates.py` or any test.** The checker is not yours; its predicate stays exactly as it is.
- Containers: exactly `spine-intake-test-pg-4667` (worker id 4667; port 5501+4667 — compute it). Never touch any other container; never `pkill`.
- Scratch: only `/private/tmp/claude-501/-Users-<user>-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4667/`.

## The finding, and the cure
`packages/spine/tests/test_notice_templates.py::OnlyReader.test_ONE_production_module_reads_a_template_BODY` (read it and its class docstring first, :1750–1796) holds that exactly one production module reads a notice template body, by a TEXT scan: `"t.body" in p.read_text() or "SELECT body" in p.read_text()`. At f5c4a84d it fails: `['console_api.py', 'templates.py'] != ['templates.py']`. The cause is Cut B's three governed console routes in `packages/spine/api/console_api.py` — `console_handoff_ratify` (:3500), `console_handoff_revoke` (:3525), `console_handoff_claim` (:3563) — each reading the raw HTTP body with `governed_handoff.parse_body(await request.body())`: the substring `t.body` inside `request.body`. They read the HTTP request, not a template; the scan's claim about the tree is true and the scan is crude.

**Cure — exactly this, in `packages/spine/api/console_api.py` only:** in those three functions, the parameter annotated `Request` is named `req` (FastAPI injects by annotation, so the name is free), and every use of it inside those three functions follows (`await req.body()`, and any other `request.` reference inside them — list each). No other function, import, route, decorator or line changes. Confirm afterwards with `grep -n 't\.body\|SELECT body' packages/spine/api/console_api.py` → nothing. The scan's predicate is the checker's owner's to sharpen through `exchange/CHECKER_CHANGES.md`'s ceremony; you leave it and say so.

## Method — red first, then green
1. Pre-state: your container filter prints nothing; per-volume owners recorded by id.
2. Red: `env -C "<WT>" SPINE_TEST_WORKER=4667 python3 -B -m unittest -v packages.spine.tests.test_notice_templates.OnlyReader` on the untouched worktree → paste the FAIL line and the list diff.
3. Edit. Paste the exact hunks (`git -C "<WT>" diff`).
4. Green: the same selector → OK; then the routes' own witnesses: `env -C "<WT>" SPINE_TEST_WORKER=4667 python3 -B -m unittest -v packages.spine.tests.test_governed_handoff.GovernedHandoffCutBProducer` → OK (paste the summary; every `ok` line counted), and `packages.spine.tests.test_console` and `packages.spine.tests.test_api` → OK; `python3 -B -m py_compile packages/spine/api/console_api.py` → exit 0; `python3 -B -m unittest packages.spine.tests.test_suite_integrity` → OK; `python3 -B tools/archmap.py --check` → 0 (the map lists routes by decorator path, not parameter names — confirm it did not move).
5. Closure: container absent; per-volume listing shows none of yours (by id).
6. Commit locally, no push. Subject `fix: the governed console routes read the request as req, so the template-store reader scan keeps its one reader`; body: the finding, the three functions, the scan's predicate quoted, that no behaviour changed, that the checker was not touched and why, and yourself (maker 4667, Claude Opus 5.5); `Work manifest:` numstat; ONE final trailer paragraph, no blank line inside:
```
Landing-Basis: founder 2026-09-29 · PR120 reader-scan respelling under live continuation
Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1
Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
```

## Report
`/private/tmp/claude-501/-Users-<user>-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4667/REPORT.md`: tip; WT/branch/commit/tree; numstat; sha256 (16 hex) before/after; the red pasted; the hunks; every run's summary line and exit code; what you did not do; what you could not verify; the revert command; closure. Read `exchange/THE_HANDOFF.md` §3.14–§3.18, §8 and §8.8 in WT first. If the harness refuses the report file, return the whole report as your final message text — never route around the refusal. Otherwise return ONLY the path.
