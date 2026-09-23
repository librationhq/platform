# Intake and listener successor readiness

2026-09-19 · runtime_preflight_review · T0/off-cliff finite delta review.

**READY for one root-owned run03 of these exact bytes.** No material defect found in the combined delta. This authorizes the bounded rehearsal, not a successful result, product landing or platform acceptance. No target, Docker, SQL or network operation was executed in this review.

| Artifact | SHA-256 |
| --- | --- |
| `run_db-v4.py` | `5a3080283bae1346104f986e16d6fef1dca7c9a08af538cbbc901a05f6a1aed6` |
| `SELECTION-v4.json` | `5bbcb49935b8e6121322e8fe3c46b68a17dd420d7206966febc823ffbb41d143` |
| `intake-listener-v4.patch` | `600e36ae20e54f0bd2c1a47d3878d807706d1efdf23f6ee52601c07f8283f639` |

I authored neither this successor nor the new app cure. I previously prepared parts of the retained LivingLoop test adaptation; this is independent review of the new source/launcher delta, not a fresh independent authorship review of those unchanged tests. Their prior independent source and instrument reviews remain applicable.

I read and reproduced the complete v3-to-v4 patch, read the changed binding logic and listener registration in context, and compared the two selections. Launcher changes are confined to the new output/selection path and hash, two explicit module substitutions, and the listener check. All other function bodies, loader, audit, parent reuse and outcome/cleanup rules are unchanged. The two assignments bind the exact app `34c86dd6...` and admitted intake `9bca11e3...` already assessed in `exchange/intake-api-source-owner-2026-09-19/SOURCE-REVIEW.md` (`0ce3274c5e00be6dc0f55c54cef942c6f09fab442370988d6acd929a03010a39`).

I independently materialized and hashed all 94 selected modules. Exactly those two product entries differ from actual run02. The resulting map digest is `c9aa772220bd464bb594f72019e1f3186294d3ae24d97e5475aae92f7753dc67`. The original eighteen IDs and whole test file are unchanged, as are all 137 ordered SQL entries compared with run02's actual applied list. I verified 269 reference occurrences across the composition manifests, module map, SQL list and review inputs. The saved patch equals the actual text diff. `run03/` was absent at review.

The listener successor exactly implements the reviewed direction (`LISTENER-CURE-REVIEW.md`, `4d46eb34f75bf62c97513ea3271e527e17f1d48a28a308d4a072d4883246561d`). The same observed socket must satisfy AF_INET, Python and kernel stream type, exact loopback address, positive assigned port, database-port exclusion and endpoint-count limit. It must then successfully perform `listen(8)` before endpoint registration. The fixture already performs that operation and starts its accept thread afterward. A failure is not swallowed; constructor cleanup closes the socket. The unsupported inspection is removed without adding a probe connection, socket replacement, arbitrary endpoint allowance or new destination class. Retaining a registered endpoint after close preserves the intentional dead-wire leg.

The app owns the current legacy admission transaction and enters shared source-write KEY SHARE before damper/domain locks. It does not enter security admission X or change breaker, request, tier, queue or response policy. Its independent source review covers the real owner commit/rollback behavior; the four new focused tests remain a separate qualification. This change does not combine or preempt R3's separate acceptance/admission design.

The previously reviewed qualified runtime, actual source paths, OIDC cure and passing prerequisites, cached image, fixed database port 9856, registered endpoint/DNS restrictions, 150-second child and 360-second parent work bounds, process-group termination/reaping, owned-container checks/removal, thread/listener closure, final drift/cache requirements and host/native/public-CA trust limits remain intact. Earlier RED results remain preserved. Only actual execution can establish whether the eighteen unchanged methods now pass and cleanup completes.

No static-asset or UI qualification follows: the real off-tree app still computes `CONSOLE_DIST` at the disclosed off-tree location. Ordinary role/case authorization, remaining ratification/verification integration, external services, retention, activation and comprehensive adversarial examination retain their existing separate boundaries.
