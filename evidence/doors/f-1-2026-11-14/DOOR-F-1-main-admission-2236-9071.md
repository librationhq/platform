*Saved verbatim from the report of door 9071 on F-1; nothing below this line is added or removed.*

# Main's Codex landing admission — independent observation

Checker9071; observed 2026-11-12 22:36–22:38 UTC (2026-11-13 IST). Requested Sol/high; served model identity is not exposed. This is source/remote observation, not an engine execution, acceptance test, landing or permission to bypass.

**The truthful Codex landing path remains unavailable on the refreshed main.** The four admission conditions in entry-addendum §10 are not met. This is an actual source incompatibility, not an attempt to reinstate the root-imposed counts/clocks withdrawn by §15/A64. The current assignment's landing hold remains; no engine verb, including `dry`, was run.

The only clone used was root-owned plain `scan-9007-current-main`, whose origin is `https://github.com/librationhq/platform.git`. The prescribed fetch initially failed under the network sandbox (`Could not resolve host: github.com`); its explicitly authorized network retry completed exit0. Exact command, with no checkout/reset, tags, pruning, automatic maintenance or FETCH_HEAD write:

```text
git --no-optional-locks -c gc.auto=0 -c maintenance.auto=false -C scan-9007-current-main fetch --no-auto-maintenance --no-prune --no-tags --no-write-fetch-head origin refs/heads/main:refs/remotes/origin/main
```

After the successful GitHub exchange, `origin/main` and unchanged local HEAD both resolve to **f12f9f05b9a7434fd88d871be35e5e61111ab777**, tree **79ed774c604ad4568667c911988059e149269a20**. The tip is GATE-POLL-UNION (#387), committed 2026-11-12 20:28:08+05:30. Its diff from the previously observed exact f12f9f05 commit is empty. All observations below read that immutable origin/main object, not merely local HEAD.

| §10 condition | Actual main source | Result |
|---|---|---|
| Codex session identifier admitted, other shapes refused | `tools/landing/manifest.py:21` fixes SESSION to the Claude HTTPS session shape; `:129–130` rejects a nonmatching `[basis].session`. A `codex://…` identifier cannot pass this predicate. | Not met |
| Codex-specific session and co-author trailers | `tools/landing/texts.py:347–350` unconditionally emits `Claude-Session:` and takes the first address from main's `_COMMIT_TRAILER`; there is no Codex branch in this trailer function. | Not met |
| Codex's own no-reply address admitted | `packages/spine/tests/test_fictional_register.py:221` contains only the Anthropic no-reply pair; `:1542–1548` asserts that exact singleton. | Not met |
| ENGINE-ADMITS-CODEX landed with two SAFE doors on main | Main's history search for ENGINE-ADMITS-CODEX has no match; neither main's checker register nor its complete tracked path inventory contains that normalized unit identifier. No corresponding landed evidence folder or pair of SAFE reports was established. Historical Codex commits do not establish this engine landing. | Not established |

The three decisive blobs have SHA256: manifest `e73dbcbd6d468f24b1cebf503b5ed947d2eb6bd81ea77b3b8020c4eb6a996b52`; texts `aa1cbe38cb80b0f8ff792e1eb3d6f6074465880c64f5b4439dc5b797dcb7fc40`; fictional register `4393a6e723a4b52a5a496c34bda4dc34253847d3c5a23e0db7f1b908393ddfbb`. Main's `exchange/THE_HANDOFF.md:1345–1347` still requires Codex's own attribution. Supplying Claude attribution would contradict that requirement; no impersonation route is inferred.

**F1 applicability:** no newly fetched main delta changes the previously assessed route, dependency, fixture or test-module inventory. Main still has exactly134 SQL migrations, ending at `db/migrations/0134_a_page_reaches_the_named_seat.sql`; no0135 exists in this observed main. Thus this refresh exposes no new ordinal collision, but cannot reserve0135 against a subsequent landing. F1's frozen product/runtime, current contract proposal, remaining359-per-interpreter evidence and final union/signatures are untouched; this observation supplies none of those acceptance results. Re-read main and ordinal at actual integration/landing preparation.

Authority identity: entry SHA256 `c7395c2dd016586f84a39f6bcf3b95d7c859df782d6b46d16f2b04f594cee151`; whole current addendum SHA256 `b46f7c9e4e6345f2100b3c68097a259749c80f034eac1a36cc732c0a843e9ab4`, including §§15–17. A64's withdrawal of root-only limits and the preserved founder laws/direct session boundaries remain distinguished. No branch, working file, index, engine, gate, PR, test, runtime resource or foreign session was operated; only the authorized origin/main fetch changed scan Git objects/ref as necessary. Remote movement after this bounded fetch remains unobserved.

Signed: **checker9071**, independent exact-main landing-admission observation.
