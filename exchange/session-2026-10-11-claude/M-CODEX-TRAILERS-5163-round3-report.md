*Saved verbatim by the Codex hand from the worker report at 2026-10-16 04:22:56 IST; private preparation/investigation only.*

Round 3 draft clarification completed in WORK.

Preserved both prior files under `WORK/snapshots/round2-before/`. The draft now states precisely:

- `.fullmatch` rejects the final LF formerly tolerated by the author/session `.match` checks.
- Claude URLs newly reject Codex-prefixed versioned names. Exact unversioned `Codex` was already refused.
- Truthy non-string values now produce explicit refusal instead of `TypeError`; falsey values retain the missing-field check.

It distinguishes unchanged output for ordinary supported Claude pairs from preservation of every formerly accepted input.

The draft now requires adaptation and independent recheck against the finalized corrected engine. The source-email allowance remains explicitly unapproved under ruling 236.

Current digests:

- `WORK/proposed-register.md`: `54177a48e32741309504e94722124c433e463075ce18e53b469c4521eb1855a8`
- `WORK/preparation-manifest.json`: `dabd19d57c86f75a06c4040871b8ce1db363efef0bc2a90dfb887a937b17b41b`

Both frozen code/test diffs remain byte-identical. This round changed only the draft and inventory, adding the two prior-file snapshots and one preserved intermediate draft. No project execution, network or publication occurred this round. Runtime remains forbidden.

PREPARED
