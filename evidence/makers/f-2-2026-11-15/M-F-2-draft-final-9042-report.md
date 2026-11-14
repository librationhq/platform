*Saved verbatim from the report of maker 9042 on F-2; nothing below this line is added or removed.*

# F-2 reversible DRAFT continuation: maker 9042

Maker: 9042, a new bounded continuation of existing F-2/unit 9001, never the original maker or independent checker. Requested Sol/high; this runtime did not expose an observed model or effort setting. Starting clone `platform-f-9001-integration`, branch `codex/f-9001-page-escalation`, clean HEAD `b925f6448f5ba57d4ed92c0037bd6219c030d84e`. Tier T2, fictional page-send path adjacent to a person-send cliff. Root owns integration, independent reviews, scans, Git actions and landing.

## Exact bounded source

Three modified tracked paths, and no others:

| Path | Current SHA-256 | Change |
| --- | --- | --- |
| `packages/spine/page_delivery.py` | `e5ff601af7a313bdd4a4d6fa11f93ceaddfec504ca9253dbb33153c6e07773e8` | Three backup-only predicates admit `backup` or `manual_required` for a bound first try or eligible unknown retry; DRAFT comments and accurate provisional description. |
| `packages/spine/tests/test_page_delivery.py` | `ebcba600e4384669014e200e51d00ccd1e94f087abc637db8a334433f04c32fc` | W36c/W38 deliberately updated; W37b–f/W38b added for freeze, deadline, manual `attempted`/`reached`, ACK, retry bounds and both admission orders. |
| `web/src/console/Dispatch.tsx` | `ca0670f736dad62fcf220dadae25a6cc92b942a0a206cef5c63cbddd0dd8aa36` | Manual hold's pre-action sublabel now says `Record as ${seat.display_name}`; shared accountability comment says it identifies the acting account without proving completion. No interaction or other form label changed. |

The fixed backup deadline and one manual obligation remain. A manual claim is not page ACK; an unrecorded manual obligation remains visible after late backup. ACK stops new admission, while a prior committed intent may finish its wire call. Page-first locks, both freeze checks, roster binding, one first try/one eligible unknown retry, the primary guards, and committed intent before wire are unchanged. Only fictional fake-wire data was used. `git diff --check` and Python AST checks passed during preparation.

## Functional evidence

The immutable original-predicate RED R2 input used starting production SHA-256 `1b925e4f59f763a369d01681511274e46e3e2e7b7dcb7a6bcc36ad78ebf1872d` with the final test file. On Python 3.12, nine targeted cases ran: five behavioral failures at W36c, W37b, W37d, W37f and W38; four controls W37c, W37e, W38b and W39 passed. Exit 1 was the expected behavioral RED, not a setup error. Raw stderr SHA-256 `42c2e1a234220787f797d86cba67a86d1862ce0b2c8a3fea3bf7c0f6ed227ffc`; `red-9043/run.json` records matching pre/post pins for all 2,184 tracked files and clean owned worker cleanup. The original prepared RED archive was not run; R2 manifest SHA-256 `65dbe088d23471a51cb2097078d43af00df6e237da35a05481a178a022310722` and archive SHA-256 `c627e0bc0c3b2d0d7cb88ef3fccf046b26d71b687d62f70065c56abf67a1a2bd` identify the actual input.

After restoring the exact saved DRAFT candidate, the **whole** `test_page_delivery` module passed 72/72 on Python 3.12 (child PID 99525; stderr SHA-256 `427edbb50c96ef61c2dd9bd695d512d0e34b218a0d310e8b81e52bafdf57a24a`) and 72/72 on Python 3.14 (child PID 23902; stderr SHA-256 `737c0f5c8e8940d3852963369e423b5df782bd1d1767c495e2849f7f1a15ba70`). Both include all nine former RED cases. The 3.14 test child exited 0, but its driver exited 1 because the immediate postrun bind probe reported `EADDRINUSE`; the driver preserved that cleanup flag. Root independently confirmed the exact worker container absent and the port bindable later, without asserting the cause of the earlier failure. This is a qualification on the driver, not a silent PASS. GREEN source archive SHA-256 `1ac9fb62551a714a443761725bc9f6dfda3f17b5959885d84908cbfd40d9e26b`; 3.12/3.14 manifests SHA-256 `fd68ae550757874bda63a34cdda7ceae5d0895515c71e6101104662be3345bdb` and `1e07f187862e0466b1fbb5162c8ae9bcad0f4c9ba7638e23b1be46f91a00c6a4`.

The later UI-only source snapshot differs from that GREEN archive in exactly `web/src/console/Dispatch.tsx`. UI R2 manifest SHA-256 `b0c983cf9884e319d82ad0f4b3cec749a663e9a063f19b239cb378049da668cc`; its 2,184-file archive SHA-256 `20f230d4ee0b317c5180409299c8bf7f9126d8c1d591ec849a172c6f96a13879`. The original UI manifest was prepared but not run. The released serial R2 driver (SHA-256 `99c8e4fb56a6ab1b22a4a0f96c19da0f2d5ac1d5c66144c3d72e27b2949a020d`) ran four checks in order and exited 0:

| Check | Result | Child PID | Raw output SHA-256 |
| --- | --- | ---: | --- |
| Whole Dispatch Vitest module | 32/32 passed; jsdom canvas advisory on stderr | 85062 | stdout `2e682033fad2ca277cfb2a8e0c9bf75f6d0a66be1df49145831617b63539897a`; stderr `ad9ef12f2f19d2532fbd05b9772e28e31d4b97c1b0de43e902d3b8edc87fcee5` |
| `tsc -b && vite build` | PASS; Vite built | 86930 | stdout `f990f4f3c033132f2fcf4657968aa5404c7997ffa07292ac44f99122578d5a0a`; stderr empty |
| Whole `test_console_dispatch` + `test_page_delivery_journeys`, Python 3.12 | 28/28 passed | 89827 | stderr `64ad781fcbc9c770316d064617fb223c3c920aa7eb379102aef6ad2c72c67b99` |
| Same two whole modules, Python 3.14 | 28/28 passed | 10116 | stderr `647b552a13cd658d1a202d6fba8a296d38ad316f2c18d96849810118cb739ca3` |

Each UI R2 leg's `run.json` records exact UTC start/end, child exit 0, all 2,184 pre/post source pins matching, and no postpin or cleanup error. Both Python workers' exact containers were absent and their ports free on the first postflight check; no explicit cleanup was needed. Unified exec session 58714 is terminal, so maker 9042 releases live-process ownership with no child running. No additional test, Docker action, source mutation, commit, push or PR followed.

## Limits and handback

This is **fictional reversible DRAFT engineering**, authorized by main ruling 339. The four founder policy choices remain unanswered; there is no founder or substitute adoption, member-word seating, deployment, final SAFE/READY verdict, acceptance on main or live carrier evidence. The provisional 0136 migration after 0134 remains a complete migration-gate and landing-sequence debt. The passing targeted tests do not replace the complete gate, independent final reviews or the normal landing engine. Root will verify this report, obtain 9045's narrow UI reread, resolve migration/integration, append the truthful checker-register status, run scans and own any commit/push. Earlier security and journey findings and the W/7308 refusal remain preserved, with only the explicitly tested points advanced here.
