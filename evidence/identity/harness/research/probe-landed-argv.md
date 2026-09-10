# The landed argv, derived from the staged `tools/door.py` and run on a one-word prompt

*Run by the hand on 2026-09-10T01:07:32Z on the founder's machine, keychain login, from an empty*
*temporary directory (`/var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/probe-landed-k2_1yxxc`), with `ANTHROPIC_API_KEY`, `CLAUDECODE` and*
*`CLAUDE_CODE_OAUTH_TOKEN` absent from the environment (the keychain supplied the login).*

## How the argv was derived

`tools/door.py` (staged; sha256 `f542308b28521235f93a30019579427e7261909fcb7f0e49a8d0ea23834a8a88`) was imported and its `call_harness` called with
`model=MODEL_DEFAULT` (`best`), `effort=EFFORT_DEFAULT` (`max`) and a fake
`subprocess.run` that recorded what it would have executed. In that capture the child's
cwd was `/var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/door-bcxkjnka` (not the repository), the child env carried the token: True,
and lacked ['ANTHROPIC_API_KEY', 'CLAUDECODE']; the user turn arrived on stdin: True.
The recorded argv was then executed for real with only the system turn replaced by the
one-word instruction:

```
claude -p --model best --effort max --tools "" --max-turns 1 --output-format json --no-session-persistence --setting-sources user --strict-mcp-config --system-prompt <the system turn>
```

## The harness's own JSON

- exit code: 0; duration: 5.8 s
- `is_error`: False; `subtype`: success; `num_turns`: 1
- `result`: 'PONG'
- `total_cost_usd` (notional, not billed per token on the subscription route): 0.11424999999999999
- MODEL SERVED: `claude-fable-5-1`

The JSON records what served; it does not echo the effort or the argv — those are the
recorded command above, derived from the program that will run in CI.
