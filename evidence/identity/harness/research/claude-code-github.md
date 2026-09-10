# Claude Code + GitHub as a subscription-billed door — research report

- Research door: Claude (model id `claude-fable-5-1`, "Fable 5.1"), reasoning effort: high.
- Date of fetches: 2026-09-10. Tools: WebFetch and WebSearch only.
- Method note: WebFetch returns the page converted to markdown and extracted by a small model. Where the extraction returned the page's own markdown (the code.claude.com docs pages did), quotes are verbatim from that. Every quote carries its URL. Anything not fetched is labelled COULD NOT VERIFY or MEMORY, UNVERIFIED.
- Current door (read on main, read-only): `.github/workflows/door.yml` runs `tools/door.py` with `ANTHROPIC_API_KEY`, `DOOR_MODEL` (default `claude-opus-4-8`), exit code 0/1/2 = SAFE/REFUSED/could-not-judge, then mints an App token (`actions/create-github-app-token@v1`, secrets `DOOR_APP_ID` + `DOOR_APP_PRIVATE_KEY`) and posts the verdict with `gh api .../pulls/N/reviews` as APPROVE / REQUEST_CHANGES / COMMENT. Judging and posting are already two separate steps.

---

## Q1. The official Action: version, auth inputs, subscription token

**VERIFIED — major version.** The docs' every example uses `uses: anthropics/claude-code-action@v1`, and the upgrade section says: "If your workflows still reference `anthropics/claude-code-action@beta`, update them to v1: 1. Change `@beta` to `@v1` in the `uses` line 2. Remove the `mode` input ... 3. Replace `direct_prompt` with `prompt` 4. Move CLI options such as `max_turns` and `model` into `claude_args`." — https://code.claude.com/docs/en/github-actions

**VERIFIED — auth inputs (Action parameters table, same page):**
- "`anthropic_api_key` | Claude API key | For the Claude API, unless you use `claude_code_oauth_token` or workload identity federation. Not used for Bedrock, Agent Platform, or Foundry"
- "`claude_code_oauth_token` | OAuth token for authenticating with a Claude subscription, generated with `claude setup-token` | No"
- "`github_token` | Token for GitHub operations. When omitted, the Claude Code GitHub Action authenticates as the Claude GitHub App | No"
- "`use_bedrock` | Use Amazon Bedrock instead of the Claude API"; "`use_vertex` | Use Google Cloud's Agent Platform instead of the Claude API"; "`use_foundry` | Use Microsoft Foundry instead of the Claude API"
- Workload identity federation inputs: "`anthropic_federation_rule_id`: the federation rule ID, `fdrl_...`", "`anthropic_organization_id`: your Anthropic organization ID", "`anthropic_service_account_id`: the service account ID, `svac_...`. Optional...", "`anthropic_workspace_id`: the workspace ID, `wrkspc_...`. Optional..." and "Grant the workflow the `id-token: write` permission, which the Claude Code GitHub Action needs for the federation exchange even when you pass your own `github_token`."
- https://code.claude.com/docs/en/github-actions

**VERIFIED — what the docs say about a Pro/Max subscription in the Action:**
- "`CLAUDE_CODE_OAUTH_TOKEN`: an OAuth token that authenticates with your Claude subscription, available on Pro, Max, Team, and Enterprise plans. Generate one by running `claude setup-token` locally. See Generate a long-lived token" — https://code.claude.com/docs/en/github-actions
- "In workflow files, pass the secret to the matching input: `anthropic_api_key` for an API key, or `claude_code_oauth_token` for an OAuth token." — same page
- Quick setup: "Otherwise, choose between creating a long-lived token with your Claude subscription and pasting in an API key" and "Claude Code saves the credential as a repository secret, named `ANTHROPIC_API_KEY` for an API key or `CLAUDE_CODE_OAUTH_TOKEN` for a subscription token." — same page
- "Quick setup works with the Claude API and Claude subscriptions." — same page
- Billing: "If you authenticate with an OAuth token, runs use your Claude subscription instead of API billing." — same page (Manage costs)
- Identity of the token: "For a secret shared across repositories, authenticate with an API key from the Claude Console rather than an OAuth token, since an OAuth token is tied to the subscription of the person who ran `claude setup-token`." — same page
- Deleting the secret does not revoke: "If you delete a secret, the credential it held stays valid. To retire an API key entirely, also delete the key in the Claude Console" — same page (the sentence names the API key path only; it says nothing about how to retire an OAuth token — see Q1 lifecycle below).

**VERIFIED — `claude setup-token` (CLI reference):** "`claude setup-token` | Generate a long-lived OAuth token for CI and scripts. Prints the token to the terminal without saving it. Requires a Claude subscription. See Generate a long-lived token" — https://code.claude.com/docs/en/cli-reference

**Token lifetime / creation flow / revocation / plans:** see checkpoint Q1b below (authentication page fetched next).

### Q1b. Token lifetime, creation, revocation, plans

**VERIFIED — the "Generate a long-lived token" section, https://code.claude.com/docs/en/authentication (fetched in full):**
- "For CI pipelines, scripts, or other environments where interactive browser login isn't available, generate a one-year OAuth token with `claude setup-token`:"
- "The command opens the same browser authorization flow as `/login`, and the token prints to the terminal after you approve access in the browser. It does not save the token anywhere; copy it and set it as the `CLAUDE_CODE_OAUTH_TOKEN` environment variable wherever you want to authenticate:"
- "This token authenticates with your Claude subscription and requires a Pro, Max, Team, or Enterprise plan. It can only make model requests, so it can't establish Remote Control sessions or fetch claude.ai connectors. MCP servers you configure locally still work."
- "Bare mode does not read `CLAUDE_CODE_OAUTH_TOKEN`. If your script passes `--bare`, authenticate with `ANTHROPIC_API_KEY` or an `apiKeyHelper` instead."
- Precedence, item 5: "`CLAUDE_CODE_OAUTH_TOKEN` environment variable. A long-lived OAuth token generated by `claude setup-token`. Use this for CI pipelines and scripts where browser login isn't available."
- Precedence, item 3: "`ANTHROPIC_API_KEY` environment variable ... In non-interactive mode (`-p`), the key is always used when present." (So an `ANTHROPIC_API_KEY` left in the runner env outranks the subscription token.)
- On `setup-token` and org pinning: "`claude setup-token` and `/install-github-app`: enforce only `forceLoginMethod`, so they can mint a token in a different organization"

So: lifetime = one year (VERIFIED); creation = interactive browser authorization only, same flow as `/login` (VERIFIED); plans = Pro, Max, Team, Enterprise (VERIFIED; the Action's own setup.md says "Pro and Max users can generate this by running `claude setup-token` locally" — https://github.com/anthropics/claude-code-action/blob/main/docs/setup.md).

**Revocation / rotation: COULD NOT VERIFY from the authentication page.** It states how `/logout` revokes a Console keyless sign-in ("run `/logout`, which removes and revokes the credential this sign-in wrote") but says nothing about revoking a `setup-token` token. The github-actions page says only: "If you delete a secret, the credential it held stays valid." A targeted search follows (Q1c below).

### Q1c. Revocation / rotation — what could be found

**COULD NOT VERIFY from Anthropic docs.** Neither https://code.claude.com/docs/en/authentication nor https://code.claude.com/docs/en/cli-reference nor https://code.claude.com/docs/en/github-actions names a command or page for revoking a `setup-token` token. The errors reference lists an error titled "OAuth token revoked / OAuth token has expired" (https://code.claude.com/docs/en/errors), which proves a revoked state exists, not how to reach it.
**WebSearch (not docs; user-filed issues in anthropics/claude-code, treat as claims):** issue #57400 "[FEATURE] Revoke Oauth token generated using `claude setup-token`" (https://github.com/anthropics/claude-code/issues/57400) and #48373 "Feature request: claude setup-token --list and --revoke <id> subcommands" (https://github.com/anthropics/claude-code/issues/48373) exist; the search digest says the workaround is to revoke tokens one by one at claude.ai/settings/claude-code. I did not fetch those issues' bodies; the claude.ai settings page is behind login and was not fetched. Label: UNVERIFIED (search digest only).
**Rotation (VERIFIED by construction):** the documented way to get a new token is to run `claude setup-token` again (one-year token, browser flow) and replace the `CLAUDE_CODE_OAUTH_TOKEN` secret. Nothing documented rotates it unattended.

---

## Q2. Terms on using a subscription (OAuth) token in CI / automation / third-party harnesses

**VERIFIED — https://code.claude.com/docs/en/legal-and-compliance (fetched in full):**
- "Your use of Claude Code is subject to: Commercial Terms of Service - for Team, Enterprise, and Claude API users; Consumer Terms of Service - for Free, Pro, and Max users"
- "Claude Code usage is subject to the Anthropic Usage Policy. Advertised usage limits for Pro and Max plans assume ordinary, individual usage of Claude Code and the Agent SDK."
- "**OAuth authentication** is intended exclusively for purchasers of Claude Free, Pro, Max, Team, and Enterprise subscription plans and is designed to support ordinary use of Claude Code and other native Anthropic applications."
- "**Developers** building products or services that interact with Claude's capabilities, including those using the Agent SDK, should use API key authentication through Claude Console or a supported cloud provider. Anthropic does not permit third-party developers to offer Claude.ai login into their own applications, or to route requests through Free, Pro, or Max plan credentials on behalf of their users. Moreover, developers may not collect, store, or intermediate Claude.ai credentials or session tokens — sign-in to a Claude account must complete through Anthropic's own flow."
- "Nor does it prevent an end user from signing in to the unmodified Claude Code binary with their own Claude subscription, including where a platform hosts Claude Code as described under *Can customers offer Claude Code in their products?* above."
- "The Claude Code binary must not be modified. Claude Code must be installed and run as published by Anthropic, and customers may not remove, disable, or restrict any authentication method built into it"
- "Anthropic reserves the right to take measures to enforce these restrictions and may do so without prior notice."

**VERIFIED — permitted in the official Action and in `claude -p`:** the Action docs describe the subscription token as a first-class input ("`claude_code_oauth_token` | OAuth token for authenticating with a Claude subscription, generated with `claude setup-token`") and say "If you authenticate with an OAuth token, runs use your Claude subscription instead of API billing." — https://code.claude.com/docs/en/github-actions. The authentication page says the token is "For CI pipelines, scripts, or other environments where interactive browser login isn't available" — https://code.claude.com/docs/en/authentication. The CLI reference: "Generate a long-lived OAuth token for CI and scripts." — https://code.claude.com/docs/en/cli-reference.

**Third-party harnesses:** the legal page above does not use the phrase "third-party harness"; it says OAuth is "designed to support ordinary use of Claude Code and other native Anthropic applications" and that developers "should use API key authentication". WebSearch surfaced press coverage of a Feb 2026 clarification (The Register, "Anthropic clarifies ban on third-party tool access to Claude", https://www.theregister.com/2026/02/20/anthropic_clarifies_ban_third_party_claude_access/) — fetched below (Q2b) for its quoted sentence; press, not terms.

**The hedge, carried:** the live legal page permits the subscription token inside the unmodified Claude Code binary (the Action installs and runs that binary) and says usage limits "assume ordinary, individual usage". It does not say whether a PR-triggered CI judge is "ordinary, individual usage". That is the open question; no fetched page answers it either way. A harness that calls the API with the OAuth token from the door's own Python (`tools/door.py` today) would be a harness other than Claude Code, which the legal page steers to API keys.

---

## Q3. The Claude GitHub App, posting identity, and running the Action without posting

**VERIFIED — what `/install-github-app` installs and why:** "Install the Claude GitHub App to your repository. The Claude Code GitHub Action relies on three of the app's permissions: Contents: read and write ... Issues: read and write ... Pull requests: read and write" and "The Claude GitHub App is shared by every Claude feature that integrates with GitHub, including the Claude Code GitHub Action, Code Review, and auto-fix for pull requests on Claude Code on the web. ... When you install the app, you accept its full permission set. GitHub doesn't let you accept a subset." Its full permission table includes Actions R/W, Checks R/W, Contents R/W, Discussions R/W, Issues R/W, Members R, Metadata R, Pull requests R/W, Repository hooks R/W, Statuses R, Workflows R/W. — https://code.claude.com/docs/en/github-actions
- "`github_token` | Token for GitHub operations. When omitted, the Claude Code GitHub Action authenticates as the Claude GitHub App" — same page.
- "`id-token: write`: required for the Claude Code GitHub Action's default GitHub App authentication" — same page.

**VERIFIED — identity comments are posted under (Action FAQ, https://github.com/anthropics/claude-code-action/blob/main/docs/faq.md):** "Why aren't comments posted as claude[bot]? Comments appear as claude[bot] when the action uses its built-in authentication. However, if you provide a `github_token` in your workflow, the action will use that token's authentication instead, causing comments to appear under a different username." and "Note: The `use_sticky_comment` feature only works with claude[bot] authentication. If you're using a custom `github_token`, sticky comments won't update properly since they expect the claude[bot] username." Defaults in usage.md: "`bot_id` ... defaults to Claude's bot ID | `41898282`" and "`bot_name` ... | `claude[bot]`" — https://github.com/anthropics/claude-code-action/blob/main/docs/usage.md

**VERIFIED — automation mode and whether it posts:** "**Automation mode**: when the workflow provides a `prompt` input, Claude runs without waiting for a mention, subject only to the checks on who can trigger runs. By default, results appear in the workflow run log rather than a comment. Claude can post to the issue or pull request when the prompt directs it to and it has a tool that can post, as in the code-review example." — https://code.claude.com/docs/en/github-actions. And on the code-review example: "**`--comment`**: Claude posts its review on the pull request ... Without it, Claude posts nothing, and you read the findings in the workflow run log." — same page. And: "For a plain-text prompt, Claude has no shell or GitHub API access until you grant the tools the prompt needs, with `--allowedTools` in `claude_args` or a `permissions.allow` rule in the `settings` input." — same page.
- Contradicting sentence in the Action's own usage.md as returned by the fetch tool's digest: "When using automation workflows with a `prompt` input, Claude automatically posts comments to PRs/issues with results unless configured otherwise." That is the digest's paraphrase, not a quoted line; the exact wording is re-fetched in Q3b below. Carry both until then.

**VERIFIED — inputs (usage.md, https://github.com/anthropics/claude-code-action/blob/main/docs/usage.md):**
- "`prompt` | Instructions for Claude. Can be a direct prompt or custom template for automation workflows | No | -"
- "`track_progress` | Force tag mode with tracking comments. Only works with specific PR/issue events. Preserves GitHub context | No | `false`"
- "`use_sticky_comment` | Use just one comment to deliver PR comments (only applies for pull_request event workflows) | No | `false`"
- "`claude_args` | Additional arguments to pass directly to Claude CLI (e.g., `--max-turns 10 --model claude-4-0-sonnet-20250805`) | No | \"\""
- "`github_token` | GitHub token for Claude to operate with. **Only include this if you're connecting a custom GitHub app of your own!** | No | -"
- "`settings` | Claude Code settings as JSON string or path to settings JSON file | No | \"\""
- "`show_full_output`" (action.yml): "Show full JSON output from Claude Code" with a warning; security.md: "The `show_full_output` option is **disabled by default** for security reasons. When enabled, it outputs ALL Claude Code messages including ... API responses that may contain tokens or credentials ... **These logs are publicly visible in GitHub Actions for public repositories!**" — https://github.com/anthropics/claude-code-action/blob/main/docs/security.md

**VERIFIED — getting the model's final text out (action.yml, https://raw.githubusercontent.com/anthropics/claude-code-action/main/action.yml, `outputs:` block):**
- "conclusion: Execution status of Claude Code ('success' or 'failure')"
- "execution_file: Path to the Claude Code execution output file"
- "branch_name: The branch created by Claude Code for this execution"
- "github_token: The GitHub token used by the action (Claude App token if available)"
- "structured_output: JSON string containing all structured output fields when --json-schema is provided in claude_args. Use fromJSON() to parse"
- "session_id: The Claude Code session ID that can be used with --resume"
- `runs: using: "composite"`.
- usage.md example of consuming it: `if: fromJSON(steps.analyze.outputs.structured_output).is_flaky == true` and `OUTPUT='${{ steps.analyze.outputs.structured_output }}'` then `jq -r '.is_flaky'`.
- Docs description: "📊 **Structured Outputs**: Get validated JSON results that automatically become GitHub Action outputs for complex automations" — https://github.com/anthropics/claude-code-action

So a verdict can leave the Action as `steps.<id>.outputs.structured_output` (with `--json-schema` in `claude_args`) or be read from the file at `steps.<id>.outputs.execution_file`, and a later step can post it under any token. The exact JSON layout of `execution_file` was not fetched: COULD NOT VERIFY.

### Q2b. Consumer Terms and the press clarification

**VERIFIED — Consumer Terms of Service, https://www.anthropic.com/legal/consumer-terms (section numbers as returned by the fetch):**
- §3.7: "Except when you are accessing our Services via an Anthropic API Key or where we otherwise explicitly permit it, to access the Services through automated or non-human means, whether through a bot, script, or otherwise." (listed among prohibited uses)
- §3.2: "You may not share your Account login information, Anthropic API key, or Account credentials with anyone else. You also may not make your Account available to anyone else."
- The fetch found no sentence in the Terms naming OAuth, Claude Code, or "harness".
- Reading, hedged: `claude setup-token` for "CI pipelines and scripts" is documented by Anthropic itself (Q1b), which is the "where we otherwise explicitly permit it" carve-out on its face; no fetched page says so in those words.

**Press, not terms — https://www.theregister.com/2026/02/20/anthropic_clarifies_ban_third_party_claude_access/:** the article attributes to Anthropic's legal page the sentence "Using OAuth tokens obtained through Claude Free, Pro, or Max accounts in any other product, tool, or service — including the Agent SDK — is not permitted and constitutes a violation of the Consumer Terms of Service." **That sentence is NOT on the legal page as fetched today** (https://code.claude.com/docs/en/legal-and-compliance, fetched in full above); today's wording is the "intended exclusively ... ordinary use of Claude Code and other native Anthropic applications" paragraph quoted in Q2. Treat the Register sentence as historical.

### Q3b. Re-fetch of usage.md and the execution file

- Re-fetching https://github.com/anthropics/claude-code-action/blob/main/docs/usage.md for exact sentences returned nothing saying automation mode posts a comment by default; the only verbatim lines about output were: "Get validated JSON results from Claude that automatically become GitHub Action outputs.", "Provide a JSON schema via `--json-schema` flag in `claude_args`", "All fields are returned in a single `structured_output` JSON string", "Due to GitHub Actions limitations, composite actions cannot expose dynamic outputs." So the earlier digest line ("automatically posts comments ... unless configured otherwise") was the fetch tool's paraphrase and is withdrawn; the docs page's "By default, results appear in the workflow run log rather than a comment" stands (VERIFIED, https://code.claude.com/docs/en/github-actions).
- **VERIFIED — execution_file (base action README, https://github.com/anthropics/claude-code-base-action):** "Path to the JSON file containing Claude Code execution log"; "The SDK writes top-level events with `type`; assistant text is nested under `message.content`."; "Prefer the final result event when it is available" with the check `if (entry?.type === 'result' && typeof entry.result === 'string')`; "Fallback to the last assistant text block if no result event was written." Also: "This action is a thin wrapper that installs and runs Claude Code with the inputs you provide. It does **not** enforce any trust boundaries on its own." and "**The caller is responsible for ensuring the working directory and prompt are trusted.**" The base action takes `prompt` or `prompt_file` ("Either `prompt` or `prompt_file` must be provided, but not both.") and `claude_code_oauth_token` ("Claude Code OAuth token as an alternative to an Anthropic API key"). The README says it "is an automated mirror of the `base-action` directory from anthropics/claude-code-action."

---

## Q4. Headless `claude -p` on a runner with `CLAUDE_CODE_OAUTH_TOKEN`

**VERIFIED — supported, and the env var (https://code.claude.com/docs/en/authentication):** precedence item 5, "`CLAUDE_CODE_OAUTH_TOKEN` environment variable. A long-lived OAuth token generated by `claude setup-token`. Use this for CI pipelines and scripts where browser login isn't available." Two traps on the same page:
- "`ANTHROPIC_API_KEY` environment variable ... In non-interactive mode (`-p`), the key is always used when present." — item 3 outranks item 5, so the runner env must not carry `ANTHROPIC_API_KEY` if the subscription is to be billed. (Also in https://code.claude.com/docs/en/env-vars: "When set, this key is used instead of your Claude Pro, Max, Team, or Enterprise subscription even if you are logged in. In non-interactive mode (`-p`), the key is always used when present.")
- "Bare mode does not read `CLAUDE_CODE_OAUTH_TOKEN`. If your script passes `--bare`, authenticate with `ANTHROPIC_API_KEY` or an `apiKeyHelper` instead." And https://code.claude.com/docs/en/headless: "`--bare` is the recommended mode for scripted and SDK calls, and will become the default for `-p` in a future release." and "In bare mode, Claude Code never reads OAuth credentials or the system keychain." — so the door cannot use `--bare` on a subscription token, and a future default flip would silently break it (the docs say a future release, no date).
- The `CLAUDE_CODE_OAUTH_TOKEN` row was not found in the env-vars reference excerpt the fetch returned (https://code.claude.com/docs/en/env-vars); its definition is on the authentication page. COULD NOT VERIFY it in the env-vars table itself.

**VERIFIED — running and exit codes (https://code.claude.com/docs/en/headless):**
- "To run Claude Code in non-interactive mode, pass `-p` with your prompt and the CLI options you need"
- "Claude Code exits with code 0 on success and a non-zero code when the run fails, so your scripts can branch on the exit status. If you pass an invalid flag, Claude Code reports the error to stderr before the run starts. When a failure happens inside the run, such as missing authentication, Claude Code prints the failure as the result on stdout."
- "`json`: structured JSON with result, session ID, and metadata" — "with the text result in the `result` field"; "use `--output-format json` with `--json-schema` ... with the structured output in the `structured_output` field."
- "Piped stdin is capped at 10MB. If you exceed the cap, Claude Code exits with a clear error and a non-zero status."
- "If you stop a `claude -p` run with SIGTERM ... Claude Code exits with code 143."
- Retry event error categories (stream-json `system/api_retry`): "`authentication_failed`, `oauth_org_not_allowed`, `account_on_hold`, `billing_error`, `rate_limit`, `overloaded`, `invalid_request`, `model_not_found`, `server_error`, `max_output_tokens`, `cloud_credential_error`, or `unknown`"
- Permissions for CI: "For `-p`, the built-in starting permission mode is Manual on every plan"; "`dontAsk`: Claude Code denies anything not in your `permissions.allow` rules or the read-only command set, which is useful for locked-down CI runs"; "Pass `--permission-prompts none` when nobody is available to answer permission prompts ... The `--permission-prompts` flag requires Claude Code v2.1.259 or later."
- "Without `--bare`, a `-p` session runs the hooks in a project's `.claude/settings.json` and connects the servers in its `.mcp.json`, even in a folder you've never trusted." — a pull request can therefore ship hooks/MCP config that a non-bare door session would execute. (Relevant to Q7.)

**VERIFIED — rate limit / auth failure surfacing (https://code.claude.com/docs/en/errors):**
- Usage limit messages: "You've hit your session limit · Please run /login", "You've hit your weekly limit · Please run /login", "You've hit your Opus limit · Please run /login", "You've hit your Sonnet limit · Please run /login". "For non-interactive use with the `-p` option, Claude Code exits with status code 4 when you hit a usage limit, so scripts can detect the condition and retry later."
- "Request rejected (429) ... Claude Code has exhausted its retry budget on a rate-limit error (HTTP 429). ... For unattended sessions like CI jobs, set `CLAUDE_CODE_RETRY_WATCHDOG=1` to retry rate limits indefinitely instead of failing after the default retry budget"
- "Server is temporarily limiting requests ... This is a temporary throttle, not a spend limit or quota issue."
- "OAuth token revoked" / "OAuth token has expired": "Your OAuth token from Claude.ai is no longer valid. This can happen if you revoked it, logged out on claude.ai, or if it expired after a long period without use." (Note "logged out on claude.ai" as a revocation path — the founder logging out of claude.ai may kill the CI token; the sentence is the only documented statement of it.)
- "Login expired · Please run /login": "Your authentication token has expired. This can happen after a long period of inactivity or if your session was revoked."
- "Your organization has disabled Claude subscription access" exists as a policy error.

**VERIFIED — flags (https://code.claude.com/docs/en/cli-reference):**
- "`--model` | Sets the model for the current session with a model alias such as `sonnet`, `opus`, `haiku`, or `fable`, or a model's full name. Overrides the `model` setting and `ANTHROPIC_MODEL`"
- "`--effort` | Set the effort level for the current session. Options: `low`, `medium`, `high`, `xhigh`, `max`, or `ultracode`. Available levels depend on the model. ... Overrides the `modelSettings` and `effortLevel` settings for this session and does not persist"
- "`--max-turns` | Limit the number of agentic turns (print mode only). Exits with an error when the limit is reached. No limit by default."
- "`--allowedTools`, `--allowed-tools` | Tools that execute without prompting for permission. ... To restrict which tools are available, use `--tools` instead."
- "`--disallowedTools`, `--disallowed-tools` | Deny rules. A bare tool name removes the matching tools from Claude's context: `\"Edit\"` removes Edit, `\"*\"` removes every tool, and `\"mcp__*\"` removes every MCP tool."
- "`--permission-mode` | Begin in a specified permission mode. Accepts `default`, `acceptEdits`, `plan`, `auto`, `dontAsk`, `bypassPermissions`, or `manual` as an alias for `default`."
- "`--output-format` | Specify output format for print mode (options: `text`, `json`, `stream-json`)"
- "`--json-schema` | Get validated JSON output matching a JSON Schema after the agent completes its workflow (print mode only)."
- "`--fallback-model` | Enable automatic fallback to the specified model(s) when the primary model is overloaded or not available, for example a retired model. Accepts a comma-separated list tried in order." (Nothing fetched says it triggers on a usage-limit exit 4: COULD NOT VERIFY.)
- "`--bare` | Minimal mode ... Sets `CLAUDE_CODE_SIMPLE`."

**VERIFIED — effort by env var and settings (https://code.claude.com/docs/en/model-config):** "1. An explicit choice: the `CLAUDE_CODE_EFFORT_LEVEL` environment variable, launching with `--effort`, or `/effort` in the session"; "**Environment variable**: set `CLAUDE_CODE_EFFORT_LEVEL` to a level name or `auto`"; "`max` is the deepest reasoning level. Unless you set it through the `CLAUDE_CODE_EFFORT_LEVEL` environment variable, Claude Code applies `max` to the current session only."; "**Settings**: set a per-model level in `modelSettings`, or set `effortLevel` to `low`, `medium`, `high`, or `xhigh` as the default for models without one. `max` isn't accepted as a level in either key". Settings reference confirms keys `effortLevel`, `modelSettings`, `maxEffortLevel`, `model`, `fallbackModel` exist (https://code.claude.com/docs/en/settings-reference). The env-vars page names `ANTHROPIC_MODEL` ("Name of the model setting to use") and `CLAUDE_CODE_EFFORT_LEVEL` (https://code.claude.com/docs/en/env-vars).

---

## Q5. Models on a Max subscription in Claude Code; effort levels exposed

**VERIFIED — model aliases and IDs (https://code.claude.com/docs/en/model-config):**
- "**`best`** | Uses the model the `fable` alias resolves to where Fable is available to you, otherwise the same model as `opus`"; "**`fable`** | Uses the Fable model for your provider for your hardest and longest-running tasks"; "**`opus`** | Uses the latest Opus model for complex reasoning tasks".
- "Unless you set `ANTHROPIC_DEFAULT_FABLE_MODEL`, the `fable` alias resolves to Fable 5.1, except in Claude apps gateway sessions, where `fable` and `best` resolve to Fable 5. Before v2.1.257, `fable` resolved to Fable 5 on every provider."
- "A gateway that isn't configured to serve `claude-fable-5-1` rejects requests for that model. To use Fable 5.1 through a gateway that serves it, select it with `/model claude-fable-5-1`." (so `claude-fable-5-1` is the full model name)
- Provider table: "Anthropic API | Opus 5 | Sonnet 5" for `opus` / `sonnet`.
- "On the Anthropic API, the `/model` picker lists a Fable model only after the server reports it available for your organization."
- Model IDs the fetch digest listed from the page: `claude-fable-5-1`, `claude-fable-5`, `claude-opus-5`, `claude-opus-4-8`, `claude-opus-4-7`, `claude-opus-4-6`, `claude-sonnet-5`, `claude-sonnet-4-6`, `claude-sonnet-4-5`, `claude-haiku-4-5` (digest list; only `claude-fable-5-1` is quoted in a sentence above).

**VERIFIED — Fable on subscription plans (https://support.claude.com/en/articles/15424964-claude-fable-models-on-your-plan):**
- "Claude Fable 5 and Claude Fable 5.1 are available on all paid plans (Pro, Max, Team, and Enterprise)."
- Max: "You can use up to 50% of your weekly usage limits on Fable models at no extra cost."
- Pro: "Fable 5 and Fable 5.1 aren't included in your plan's usage limits. You can use them with usage credits."
- "Fable 5 requires version 2.1.170 or later and Fable 5.1 requires version 2.1.255 or later."
- "Once you use up to 50% of your weekly usage limits on Fable models, you can continue in one of two ways: keep using Fable models with usage credits, or switch to another Claude model."
- Pricing page (https://claude.com/pricing) as digested: Pro row "Fable" = "Usage credits", Max rows "Fable" = "50% of weekly limits", "Opus" = Yes on both; "Includes Claude Code" on Pro and Max.

**VERIFIED — effort levels (https://code.claude.com/docs/en/model-config):** "Fable 5.1 and Fable 5 | `low`, `medium`, `high`, `xhigh`, `max`"; "Opus 5, Sonnet 5, Opus 4.8, and Opus 4.7 | `low`, `medium`, `high`, `xhigh`, `max`"; "Opus 4.6 and Sonnet 4.6 | `low`, `medium`, `high`, `max`". Default: "`high` on every model that supports effort, except that Opus 4.7 defaults to `xhigh`". On `max`: "Can improve performance on demanding tasks but may show diminishing returns and is prone to overthinking. Test before adopting broadly". `ultracode` is a Claude Code workflow setting ("`ultracode` starts the session at `xhigh` effort with ultracode turned on, and requires Claude Code v2.1.203 or later" — https://code.claude.com/docs/en/cli-reference), not a reasoning level above `max`.

So, for the founder's rule: highest = `max`, second-highest = `xhigh`; both exist on Fable 5.1 and Opus 5. "Most capable model available for the harness" = `fable` → Fable 5.1 on a Max subscription (subject to the 50%-of-weekly Fable cap), else `opus` → Opus 5.

---

## Q6. Subscription rate limits and what a cap does to a job

**VERIFIED — the windows (support.claude.com):**
- Max: "**Max 5x**: $100 per month" and "**Max 20x**: $200 per month"; "five times more usage per session than the Pro plan"; "20 times more usage per session than the Pro plan"; "Your session-based usage limit will reset every five hours."; "a weekly usage limit that applies across all models. The weekly limit resets at a fixed time each week"; "to manage capacity and ensure fair access to all users, we may limit your usage in other ways" — https://support.claude.com/en/articles/11049741-what-is-the-max-plan
- Pro: "The Pro plan is available for $20 per month (US)"; "Your session-based usage limit will reset every five hours."; "Pro plans also have a weekly usage limit that applies across all models."; "Pro subscribers can also enable usage credits to continue working with Claude beyond the plan's included usage limits." — https://support.claude.com/en/articles/8325606-what-is-the-pro-plan
- Pricing page digest: limits reset on "a rolling five-hour session window" with paid plans adding weekly caps; "No specific messages-per-window figures are provided for Claude Code." — https://claude.com/pricing. **COULD NOT VERIFY any published hours-per-week or messages-per-window number** for Pro / Max 5x / Max 20x on a live Anthropic page.
- Reset-time discrepancy, carried: the errors reference says "weekly limits reset on Monday UTC; model-specific limits reset weekly" (https://code.claude.com/docs/en/errors) while the Max article says "The weekly limit resets at a fixed time each week" (and the search digest of it adds "that is assigned to your account"). Both are live; they disagree.
- Legal page: "Advertised usage limits for Pro and Max plans assume ordinary, individual usage of Claude Code and the Agent SDK." — https://code.claude.com/docs/en/legal-and-compliance
- Search digest (support.claude.com, not a quoted page): "Usage across all Claude product surfaces (claude.ai, Claude Code, Claude Desktop) counts towards the same usage limit." — UNVERIFIED as a quote; consistent with the Max article's "applies across all models".

**VERIFIED — what happens at the cap:** CLI: "You've hit your session limit · Please run /login" (and weekly / Opus / Sonnet variants); "For non-interactive use with the `-p` option, Claude Code exits with status code 4 when you hit a usage limit, so scripts can detect the condition and retry later." — https://code.claude.com/docs/en/errors. Fable sub-cap: "Once you use up to 50% of your weekly usage limits on Fable models, you can continue in one of two ways: keep using Fable models with usage credits, or switch to another Claude model." — https://support.claude.com/en/articles/15424964-claude-fable-models-on-your-plan

**VERIFIED — extra usage:** "Usage credits allow individuals subscribed to paid Claude plans (Pro, Max 5x, and Max 20x) to continue using Claude seamlessly after reaching their included usage limits."; "Usage credits are billed at standard API rates"; "Usage credits apply to both Claude conversations and Claude Code terminal usage." Enabled in Settings > Usage ("Enable", payment method, "Add funds" prepaid), with a monthly cap and auto-reload (digest: daily auto-reload limit $2000). Digest paraphrase, not a quote: without credits enabled, access stops until the five-hour window resets. — https://support.claude.com/en/articles/12429409-manage-usage-credits-for-paid-claude-plans. Also: "Usage will be billed at standard API rates (distinct from Pro/Max Plan pricing)." and "If auto-reload is enabled in your Console account, additional credits will be automatically added when your balance runs low." — https://support.claude.com/en/articles/11145838-using-claude-code-with-your-pro-or-max-plan

**What this decides:** yes, a landing can stall on the founder's own usage — the door's token is his token (Q1: "tied to the subscription of the person who ran `claude setup-token`"), the caps are per account across all surfaces, and a cap is exit 4 (could-not-judge in door terms, never a verdict). Usage credits at API rates are the documented overflow, which is per-token billing after the cap — the founder's "no per-token billing" holds only while the cap is not hit.

---

## Q7. Security: forks, secrets, `pull_request_target`, protecting the token

**VERIFIED — GitHub:**
- "With the exception of `GITHUB_TOKEN`, secrets are not passed to the runner when a workflow is triggered from a forked repository." — https://docs.github.com/en/actions/security-for-github-actions/security-guides/using-secrets-in-github-actions
- "The `GITHUB_TOKEN` has read-only permissions in pull requests from forked repositories." — https://docs.github.com/en/actions/writing-workflows/choosing-when-your-workflow-runs/events-that-trigger-workflows
- `pull_request_target`: "This event runs in the context of the default branch of the base repository, rather than in the context of the merge commit, as the `pull_request` event does."; "Running untrusted code on the `pull_request_target` trigger may lead to security vulnerabilities. These vulnerabilities include cache poisoning and granting unintended access to write privileges or secrets."; "Avoid using this event if you need to build or run code from the pull request." — same page
- "The `pull_request_target` and `workflow_run` workflow triggers, when used with the checkout of an untrusted pull request, expose the repository to security compromises."; "Workflows that use these triggers must not explicitly check out untrusted code, including from pull request forks or from repositories that are not under your control."; "Avoid using the `pull_request_target` workflow trigger if it's not necessary." — https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions

**VERIFIED — the Action's guidance (https://github.com/anthropics/claude-code-action/blob/main/docs/security.md):**
- "`pull_request_target` and `workflow_run` execute with the **base repository's secrets**."; "**Do not check out an untrusted ref into the workspace root before this action.**"
- "**CRITICAL: Never hardcode your Anthropic API key or OAuth token in workflow files!** Your authentication credentials must always be stored in GitHub secrets"
- "The `show_full_output` option is **disabled by default** for security reasons. When enabled, it outputs ALL Claude Code messages including ... API responses that may contain tokens or credentials ... **These logs are publicly visible in GitHub Actions for public repositories!**"
- "**Beware of potential hidden markdown when tagging Claude on untrusted content.** ... The action sanitizes content by stripping HTML comments, invisible characters, markdown image alt text, hidden HTML attributes, and HTML entities, but new bypass techniques may emerge."
- On static tokens (said of `github_token`): "**Do not use a personal access token** — a static token does not rotate between runs and could be partially or fully recovered over time via prompt injection." (My inference, labelled: a one-year OAuth token in the same process is a static token of the same kind; nothing fetched says Anthropic redacts it from tool output.)
- Docs page: "On public repositories, GitHub withholds secrets from runs triggered by fork pull requests, so the review runs only on pull requests from branches in the same repository." and "Never commit API keys or OAuth tokens directly to your repository. Always store them as GitHub Secrets" and trigger checks: "the triggering user must have write access to the repository" and "rejects a bot actor unless you list it in `allowed_bots`" — https://code.claude.com/docs/en/github-actions
- Headless page (Q4): a non-bare `-p` session "runs the hooks in a project's `.claude/settings.json` and connects the servers in its `.mcp.json`, even in a folder you've never trusted" — and `--bare`, the cure, does not read the OAuth token. So on a `pull_request` checkout of the PR head, the judged branch can install hooks/MCP servers into the judge's own session. Mitigation documented: `--disallowedTools`/`--tools`, `--permission-mode dontAsk`, `--max-turns`; no fetched page documents a flag that skips project hooks while keeping OAuth auth. COULD NOT VERIFY such a flag exists.

---

## Q8. Running as the repository's own GitHub App identity (`libration-door`)

**VERIFIED — the Action can operate under a custom App token (https://github.com/anthropics/claude-code-action/blob/main/docs/setup.md):** "If you prefer not to install the official Claude app, you can create your own GitHub App to use with this action."; secrets "`APP_ID`: Your GitHub App's ID" and "`APP_PRIVATE_KEY`: The contents of the downloaded `.pem` file"; step `uses: actions/create-github-app-token@v1` with `app-id: ${{ secrets.APP_ID }}` / `private-key: ${{ secrets.APP_PRIVATE_KEY }}`; then `uses: anthropics/claude-code-action@v1` with `github_token: ${{ steps.app-token.outputs.token }}`. Reasons listed: "You need more restrictive permissions than the official app", "Organization policies prevent installing third-party apps".
**VERIFIED — identity follows the token (https://github.com/anthropics/claude-code-action/blob/main/docs/faq.md):** "if you provide a `github_token` in your workflow, the action will use that token's authentication instead, causing comments to appear under a different username." And usage.md: "`github_token` | GitHub token for Claude to operate with. **Only include this if you're connecting a custom GitHub app of your own!**" — https://github.com/anthropics/claude-code-action/blob/main/docs/usage.md
**So:** judging and posting can be one Action step under `libration-door` (pass its App token as `github_token`; anything the model posts via a granted GitHub tool lands as `libration-door`). But nothing fetched names a tool that files a pull-request *review* with an APPROVE / REQUEST_CHANGES event — the documented posting tools are `mcp__github_inline_comment__create_inline_comment` and `mcp__github__*` (https://code.claude.com/docs/en/github-actions). COULD NOT VERIFY an approve-review tool. Posting separately is also fully documented: run the Action with no posting tools (automation mode writes to the log), read `structured_output` / `execution_file`, and post the review in a later step under the App token exactly as `door.yml` does today. The separate route keeps the verdict→event mapping deterministic and the model unable to approve by itself; it is the stronger of the two.

---

## WHAT THIS MEANS FOR THE DOOR

Achievable today — WITH CONDITIONS. An independent, subscription-billed judge in GitHub Actions via Claude Code is documented end to end (Q1: `claude_code_oauth_token` input, "runs use your Claude subscription instead of API billing"; Q4: `CLAUDE_CODE_OAUTH_TOKEN` "for CI pipelines and scripts"). The conditions:
1. Token: the founder runs `claude setup-token` (browser flow, one-year token, Pro/Max/Team/Enterprise) and stores it as `CLAUDE_CODE_OAUTH_TOKEN`; it is his personal token, re-minted by hand yearly, revocation undocumented (Q1b, Q1c).
2. Billing route: the runner must NOT export `ANTHROPIC_API_KEY` (it outranks the OAuth token in `-p`, Q4) and must NOT pass `--bare` (bare mode ignores the OAuth token, Q4); a future `-p` default flip to bare is announced without a date (Q4).
3. Model/effort: `--model fable` → Fable 5.1 (`claude-fable-5-1`), `--effort max` or `xhigh` via `claude_args` or `CLAUDE_CODE_EFFORT_LEVEL` (Q4, Q5); Fable on Max is capped at 50% of weekly usage, then usage credits at API rates or `opus` (Opus 5) (Q5, Q6).
4. Stalls: a session/weekly/Fable cap is exit status 4 in `-p` (Q6) — the door must map that to could-not-judge (exit 2, COMMENT), never REFUSED; the caps are the founder's own, shared with his interactive use (Q6). "No per-token billing" holds only while no cap is hit; usage credits are per-token (Q6).
5. Terms: the live legal page permits the subscription token inside unmodified Claude Code and documents CI use; it also says limits "assume ordinary, individual usage" — whether a PR-triggered judge is that is not answered by any fetched page (Q2). Using the OAuth token from `tools/door.py`'s own HTTP path is a harness other than Claude Code and is steered to API keys (Q2) — the judge must be `claude -p` / the Action, not the spine's provider seam.
6. Output: use `--output-format json` (+ optional `--json-schema`) and read `result` / `structured_output`, or the Action's `structured_output` / `execution_file` outputs (Q3, Q4); keep automation mode (a `prompt` input) with no posting tools so the Action posts nothing (Q3).
7. Posting: keep the existing separate step under `libration-door`'s App token (Q8); do not hand the model a posting tool.
8. Security: stay on `pull_request` (fork PRs get no secrets; Q7); the checked-out PR head can plant hooks/MCP config that a non-bare judge session runs (Q4/Q7) — mitigate with `--permission-mode dontAsk`, `--disallowedTools`/`--tools`, `--max-turns`, and `show_full_output` off; treat the one-year token as a static secret exposed to prompt injection (Q7).
9. Version pin: Fable 5.1 needs Claude Code ≥ 2.1.255; `--permission-prompts none` needs ≥ 2.1.259 (Q4, Q5).

RESEARCH COMPLETE
