# Terminal-meter test and compatibility review

T0/off-cliff, source-only independent review of prospective T2 fictional qualification. **No material test, fixture or selection defect found in these frozen inputs.** They are ready for a separately reviewed bounded instrument; no target was imported or executed, and no SQL or network operation occurred in this review.

I authored none of the terminal source changes, these five new test families, the three compatibility successors, their SQL fixture or the forthcoming launcher. I previously authored unchanged retained-pass/helper and fixture ancestry used by this composition. This report reviews the new tests and their use of that ancestry; it is not an independent re-approval of my earlier subjects. The separate source review remains the source disposition.

## Exact reviewed inputs

Paths below are relative to this packet. SHA-256 values were independently read from actual bytes.

| Input | SHA-256 |
| --- | --- |
| `tests/PREPARATION.json` | `fc995b433ef3d526de00717e20c86103b7560dbf670bed1fd12e52549dac4466` |
| `tests/BINDINGS.json` | `e7c54d689b42c4e4e37daa30c93ba1fa49cae9acde804726155315ac9e7e2edc` |
| `tests/test_terminal.py` | `86bbdf08cc8657be8e195a59295b77004c53fbb9c694a8164bcb175afe246cd7` |
| `tests/test_composition_regression.py` | `d589caff740e757c075b40353e506ca18c0b801c0d6954c47d90c87c1463d38e` |
| `tests/test_acceptance_regression.py` | `fee52edf4687df9e5f817ad447b8874f735040de159b83c9e9a26bcfd1d4b347` |
| `tests/wire_fixture.py` | `a637b32d1df93953bd080e0ac83ec4210d75630c32e27cc9ac51d156aae4d76d` |
| `tests/fixture.sql` | `9e0d1da81d0c8c26679c8d05db442825ee086c609e73bdd650b9153a4ffb3c46` |
| `tests/README.md` | `8222de81ffe895eced584d18afdfa1afa7219c79c33281da754d46c92268b0cb` |
| Source `BINDINGS.json` | `214b207a46c8d45dfd884df8b3e584061e38d2b94d6009118a317aa091bc1939` |
| Source `SOURCE-REVIEW.md` | `51a7a6dbbab8b5213191d978b5ce90c581c185a9510742cdee5bd9db7599abba` |

The three compatibility patch bodies exactly reproduce their predecessor-to-successor diffs: composition `3b4f1ebb469bd73326d7b5312eaf894c774a6f7af6bab8a82460967a88ca16f7`, acceptance `3c93a923efa4783c589eacd953e23f6f6b1ede961be98240481ae8ee6a70a373`, and relay `00d85ae0cb9dffe932d16d757e0a0c3b2cfa4ba15b996ad9c0f4eec2caa43f60`.

## Selection and preserved behavior

Independent static checks verified 247 structured reference occurrences across 226 resolved paths with zero byte/hash mismatches; 42 whole-module aliases, four actual empty package files, 146 ordered SQL inputs and exactly 22 selected method identities. The complete prior 144-SQL prefix is unchanged. All 188 selected repository `from`-import symbols resolve statically. There are no target AST extractions. These are static closure checks, not successful import claims.

All nine composition and eight acceptance test-method ASTs are unchanged from the actually passed acceptance-v4 composition. The five new methods contain 131 assertion calls. `load_tests` explicitly selects 9 + 8 + 5, so inherited older helper suites do not silently enlarge or replace the selected inventory. The actual predecessor outcome `c2f4d9044349a6db50db84ed2c0ca63c0b695b9d8f662623dbbbc90a4a4ffff3` is bound as ancestry, not as a pass of these changed sources.

The compatibility helpers now retain the actual dispatch receipt, use its reserved projection IDs and reconcile its exact terminal snapshot through the real terminal writer. They assert the supplied settlement/facts match that receipt. Direct positive SQL fixtures obtain the actual retained logical timestamp. The original deliberate wrong-ID mutations remain explicit fresh UUIDs; the ID helper does not neutralize them. The fixture does not replace a product callable, parser, clock or SQL result.

## Causal coverage assessed

- Meter and settlement insert/commit faults use real SQL exceptions with exact SQLSTATE checks, absent-row/unchanged-health assertions and a succeeding retry after removing the selected fault. The same-snapshot race observes an actual blocker while the first owner holds its transaction and checks uncommitted invisibility, then one settled result/sample. Changed reservation IDs must refuse.
- The relay observes the real 13-parameter terminal call and retains its six exact IDs. For nonpositive projection it also matches the actual 21-parameter run INSERT and six-parameter event INSERT against the configured result/run/event tuple and exact attempt. ACK intervention follows the server's actual `COMMIT` completion and idle `ReadyForQuery`; it does not synthesize success. Original acceptance ACK correlation remains intact.
- Restart projection uses a fresh ordinary connection and the retained terminal basis after fixture source changes, pass supersession, card-state change and DEK shred. It checks original IDs, metadata, counts, immutable history, no additional health sample/request and no card mutation. A subsequent raw-event deletion is an explicit fixture cleanup, not a publisher/seal claim. The projector's input is the retained record, even though the test fixture still owns other in-memory objects.
- Real frames discriminate reported zero, asymmetric missing fields, both missing fields, int64 counts, invalid/overflow flags and observed empty answer. A real pre-connect acknowledgment loss separately exercises no transport and `not_called` NULLs. Deliberately discarded observation/prompt inputs exercise the actual value producer and SQL with real retained facts; their provenance is explicitly different from a naturally occurring coordinator crash.
- Process-control, ordinary local/source changes and pass supersession do not acquire an invented nonpositive cause. Qualification withdrawal, actual expiry, source-owner order and global NOWAIT failures are tested separately. The NOWAIT case requires the owner to unwind before a fresh writer succeeds. Wrong-role permission failure is not relabeled as qualification loss.
- Ordinary SQL negatives check real pair, shape, identity, count and privilege constraints; wrong positive reservation refuses before a trio, while the exact reservation succeeds. Discovery/projection are tested as history, and the current positive reader must reject nonpositive history.

The SQL fault table is inaccessible to the ordinary roles. Its definer trigger is restricted to the named fictional runner and synthetic capture tenants; it injects only the selected insert/deferred-commit exception. Fixture SELECT/EXECUTE grants are real capabilities, not production authorization. Existing role membership, FORCE RLS and owner/bypass controls remain in the selected ancestry; new assertions additionally deny direct terminal mutation/truncation and cross-tenant visibility.

## Limits and next gate

Timestamp equality and UTC-month equality under another session timezone test attribution to the original terminal transaction. They do **not** test an elapsed calendar-month boundary. Missing-input cases do not reproduce natural total observation loss. No pre-installation legacy-settlement upgrade fixture is selected. The peer/relay bounds and explicit cleanup remain necessary; the estimated total duration is not measured performance. A 240-second child/360-second parent instrument must fail honestly if this larger suite exceeds its bounds.

The candidate does not yet qualify complete priced spend, late adjustments, spending-window/cap consumers, production identities/TLS, worker recovery, queue/late-safety handling, activation, a landing or the full platform. Direct SQL fixtures establish structural guards, not authenticity against a hostile privileged writer. Exact instrument readiness, an explicitly bound enabling successor, actual execution and independent saved-outcome audit remain required.
