*Saved verbatim by the orchestrating hand from worker 4984's SubagentHandback message (DOOR-QG1r-records-a, the ordinary door; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 15:34 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 4984: ordinary door over the QG-1r records round (`claude/qg1r-code-4883` at `b3d9bf33b`)

I worked read-only and finished at 15:24 IST by `date`. The worktree had 0 porcelain lines (`--ignored`) at the end and HEAD was still `b3d9bf33b`. Container count for 4984 is 0, and the scratch folder is deleted. Python 3.14.3, not CI's 3.12.

**(1) The re-bindings**
- **Digests.** I ran `shasum -a 256` on all 14 files at the tip. Each equals its register entry and the sha256 of its blob (14 of 14). Exactly two moved, journey 1 `56ab5b5e…` and journey 3 `82588d51…`, which are door 4902's figures. The key set, `reviewed_base` and the six `required_ids` are unchanged.
- **Byte checks.** `git diff --quiet b6b0eef4f b3d9bf33b -- <the two journeys>` exits 0. `cmp` against `REGISTER-POSTIMAGE.json` exits 0, and the file is `74d8b039…`, 2603 bytes.
- **The caller.** Red: the tip tree with `d466a9d4b`'s index (`5ad0f492…`) exits 1 with `packages.spine.tests.stranger_capture.Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`. Green: the tip prints `check_source OK; files bound: 14`, exit 0.
- **test_stranger:** exit 0, `Ran 34 tests in 4.909s` / `OK`.

**(2) The PROVISIONAL rows** (PS-104, PS-105, PS-106)
- `test_console_route_guard.py:203` reads `occurrence_limit, depth_limit = 10_000, 256`. The comment at `:199–201` says "provisional metadata limits". `git log -S` says `3953e142c` brought it in. The witnesses are at `:716` and `:735`.
- `session.py:208` reads `SESSION_TTL_SECONDS = 12 * 3600`. The witnesses are at `test_session.py:72–73` and `:593`.
- PS-88 and PS-89 match their values. Their own section, at `:150`, asks for the consumer to be bound. `9af00f684` is not on main (`--is-ancestor` exit 1). PS-21 carries `SESSION_TTL 12 h`.
- The rows follow ruling 209's shape and the file's four-column form, and they bind the fictional campus only. Main's last row is PS-103.
- One wording slip, A3.

**(3) The entry**
- **True, sentence by sentence:**
  - all ten numstats match;
  - ruling 213 at `:500` and ruling 147 at `:176` are quoted as offered;
  - the two refusals are quoted in their own headings (4895 B1 `:108` and B2 `:113`; 4907 B1 `:83`);
  - every cited control line resolves;
  - the before/after enumerations are 4901 `:31–47` and 4914 `:9`, `:20`; I confirmed the maker's AST-equality claim (True and True);
  - all five conditions;
  - every ceiling citation;
  - `:974`, `:1028`, `:1282–1285` and `:1289–1294` at `d466a9d4b`.
- **Doors lines:** the entry itself carries the path:line citations for all nine rounds. Each last line checks out.
- **OIDC note:** it is only in the maker's report, not in the entry. It is true: `session.py:218` is 600, no row registers it, and the unit has 0 diff lines touching it.
- **Revert, "never `e3d5fe508` alone":** TRUE. I simulated that revert in a scratch clone and it applies cleanly. The result is the tip plus main's register `5ad0f492…`, which is exactly the tree where the caller exits 1. The whole-unit range is correct by construction. The inverse diff applies (`--check` 0) and gives `5ad0f492…`.

**(4) Runs:** route_guard 21 OK, panel_sentences 16 OK, test_session 23 OK (24.1s), suite_integrity 6 OK, `archmap --check` byte-equal. Every exit was 0.

**(5) Disclosure:** `non_fictional_pii` over the 69 added lines found 0 hits. The three commit messages each hit once, on the attribution trailer. No account path. The only founder words are the two rulings' offered options, used as the basis.

## BLOCKING

**None.**

## Advisory

- **A1. The "No door on record" line leaves out two commits.**
  - `5ef842a64` (comments in the route guard, +6 −2) and `248571be4` (HANDOFF, +9) have no door either. 4907 says "I did not judge HEAD `5ef842a64`" (`:121`). Its re-check and door 4913 both started from `5ef842a64`.
  - Corrected line: "No door on record for `248571be4`, `5ef842a64`, `40a26aeed` and `d466a9d4b`…".
  - The "Cured since" line should add door 4900's A2 (route guard `:15` and `:143`) and door 4903's A1.
- **A2. The heading says more than the code.** "every console read requires" leaves out that the OIDC start and callback GETs stay public. That is door 4913's A1 class. Corrected: "every console **data** read".
- **A3. PS-106 says the setting is "read by `require_operator`".** It is actually read when the token is made (`:316`) and for the cookie's `max_age` (`:628`). `require_operator` checks the token's `exp` through `_verify_token` (`:351–352`). Corrected: "read by `mint_token` (`:316`) into `exp`, which `require_operator` (`:533`) enforces".
- **A4. Door 4914's revert of the docket row, as the entry quotes it, now conflicts.** `git revert c69bedcaa` onto the tip gives `CONFLICT (content)` in `test_console_panel_sentences.py`, because `40a26aeed` rewrote those lines. That fails safe. Add "with `40a26aeed` reverted first".
- **A5. The maker's report gives the revert as `e3d5fe508^..b3d9bf33b`.** That range takes the re-binding back without `1624cb220`, which is the red state the report's next sentence forbids. The entry's own line is correct. Do not use the report's.
- **A6.** `OIDC_FLOW_TTL_SECONDS` was never registered, which is a ruling-209 debt from before this unit. It is for the hand, not this unit.

## Could not verify

- CI on 3.12, the full oracle, or the web suite.
- Whether another branch also claims PS-104–106 or entry 32.
- The remote state.
- **Disclosed:** the scratch clone was filled by a local fetch from this branch, not from the network.

SAFE
