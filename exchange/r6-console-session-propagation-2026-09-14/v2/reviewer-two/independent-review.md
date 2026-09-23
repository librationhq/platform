# Independent reviewer two — global session propagation v2

15 September 2026. T0/off-cliff, report/test copies only. I authored none of this candidate. This review covers the original global propagation delta **and** the v2 public-refusal/focus cure, not merely the latter. No remaining material refusal is established within that boundary. The original reviewer-one v1 refusal and all earlier candidate evidence remain unchanged.

## Exact subject

| Subject | SHA-256 |
|---|---|
| v2 README | `5ae4163d9585c7f17229b21077d8ddbabddcd7c526b0df239673e1cd875e8d95` |
| v2 source manifest, all42 targets | `21436bd666f7f410caf6ef9d5abe0d94f6293751311fce54f330b9f0dc44fc6b` |
| Cumulative candidate.patch | `4a6d7e20cc6cab5374abd1db95bfccefee982bbd7822042e203317c97543d836` |
| v1→v2 public-refusal-only.patch | `b354df3133caa8ccc55f348c04e8a57179b9c7e172d5063ea3c85970f717d96b` |
| v1 global-only delta | `816efb4bf12d2e1f53c09c7c221f7f993c6b8c3f771cd5b7d12db518c868e8b8` |
| v1 source manifest | `44d1e67efdfb2e44d72291cca8baf99e725347d969286c196722ff8c30a5a31e` |
| Preserved v1 refusal report | `5f9adfbbea6d6f7bcb9765190013e2e4c4f6e19a640163b5f77a2e2810f201ca` |
| ConsoleShell.tsx | `fc0f9978e52408774eea5a80676a16fec7ef7f0cdb7312ee005f559771fc390c` |
| CampusSends.tsx | `58bcf70341e5a50ee54babe59122afc981c8f811c86de1710ddf1a213c818ae0` |
| consoleSession.ts | `e114ca4e6ae66f7605f91cfaa09f310bad49387981454226942f46e903460f77` |
| CaseRoom.tsx | `b909b91d5e7363b62aa347cacdb73cdc66973972a21d798936ec0a2f5ffa1565` |

Shared unchanged ReviewConfirm is `ea36ea82e30dc681d9ece82eee894f2640a28f2b00cdce1d7a0ee96ed5e272e1`; actionResponse is `f248f5ded7020663985728f51b8c0beda14b54635df64c200a9049f9a0a5653d`; console-shell.css is `f04a743e14ab2163ba16b7ee4e34e73fafbb64295b789cd11908c0b08f6dffe0`. The manifest names all remaining exact dependencies. Only Shell and CampusSends runtime change from v1; v2 also changes one maintained test expectation and adds PublicSessionRevocation.test.tsx. The global-only v1 source changes its seven existing runtime consumers/Shell and adds the lifetime helper. I read those changes and their callback/read/control paths before treating the cure's claims as established.

My independent preparation checks all42 frozen sources against their hashes, all41 predecessor/absence bindings, and the actual product baseline: **19 present files plus23 expected absences**. Both cumulative and narrow patches reconstruct all42 final sources at zero fuzz in distinct owned copies. All42 runtime copies, source candidates, predecessor copies and actual product bindings were checked again after execution. `source-verification.json` and `post-run-verification.json` preserve the checks. No source outside reviewer-two was written.

## Cause-and-cure assessment

The prior loop was real. A current public notice/posture401 could ask Shell to increment its generation even when Shell had no admitted identity. A new generation created another reader visit; a repeated401 could repeat that cycle. Campus revocation additionally moved focus to its admission without establishing that it owned a removed control.

V2's Shell callback first checks the **captured admitted state** and then its existing synchronous expected-generation guard. Including `seat.at` in callback dependencies is necessary: a loading→admitted transition can keep the same generation, so generation alone cannot identify its current admission state. A current admitted child's401 revokes once; a public failure during startup, signed-out or error does not manufacture a new authority generation. An old callback cannot revoke a later generation, even after the same exact actor is read again.

CampusSends captures actual focus inside its own surface at revocation. It recovers only when that exact node was removed and focus is still BODY. A surviving outside field or Reload control keeps focus. Its explicit public reread uses same-visit/latest-read identity rather than the action-permission predicate: posture may be shown after revocation, while actions and private attempt context remain unavailable. Removing the automatic effect's early revoked return does not itself rerun the effect on an in-place revoke; its dependencies remain visit/tick. Out-of-order reads cannot restore stale posture or cause a second revocation.

The original global boundary is also coherent within the reviewed scope. Five guarded readers require a complete witnessed seat before fetching or painting their guarded record. All five identity fields plus generation participate in visit identity; Holds/Ledger also bind card visits. Every current guarded/modern preparation/final401 propagates before response JSON finishes. Revocation invalidates current reads and hides sibling private context/controls without keying away modern parent attempts. Current/later callback checks prevent old results from replacing a later actor, clearing their draft, issuing a reread or stealing focus. Pending/unknown latches remain parent-owned and survive a same-actor explicit session reload. Public notice/posture/queue data is never an identity grant; queue gains no revocation callback in this change.

The Shell's removed-owner fallback remains necessary when a child cannot recover focus after the parent simultaneously removes its identity. This review does not promise equivalent focus behavior for arbitrary alternate parents. Nor does a lifecycle guard validate a response's served target: the legacy wrong-card Holds/Ledger limitation remains below.

## Actual independent executions

Existing Node22.23.2, Vitest4.1.10, jsdom, finite fictional HTTP fixtures; no services, browser/API/PG fixture or provider calls. I did not repeat the full705-case maker suite.

| Execution | Result | Evidence |
|---|---|---|
| Exact unchanged two reviewer-one probe files on v2 | **8 passed**, exit0, 1.24s | `exact-prior-probes.txt` |
| Those same byte-identical probes on my frozen v1 runtime copy | **7 failed /1 passed**, exit1, 1.20s | `exact-prior-probes-on-v1.txt` |
| Selected maintained global matrix, initial propagation witness and new PublicSessionRevocation suite | **72 passed**, exit0, 9.39s | `selected-global-tests.txt` |
| Five newly authored global-race probes | **5 passed**, exit0, 1.76s | `independent-global-races.txt` |
| Strict TypeScript over finite source, maintained tests and own/copied probes | exit0, zero diagnostics | `strict-types.txt` |

The exact old probe files remain `7aacdd718a4733e8ecba7b094560075171763a43317f2987acdf8f7bc2359480` and `0a2c0c5cd1ff40ae32fc428575d593137f72f4cc9398ff09b04d6c05e650811a` in both my v1 and v2 runs. Their results establish that the old refusal conditions discriminate these candidates; they are not new tests authored by me. Their finite caps prevent a buggy read loop from generating unlimited test requests.

The72 selected maintained cases cover current guarded reads, modern review/final401, legacy final propagation, null/incomplete identities, old same-actor generations, A→B→A, card visits, public successful rereads, owned/outside focus, startup/unsigned/error/admitted public401, explicit recovery, and retained campus pending/unknown attempts. They do not qualify the legacy final protocols merely because those protocols now forward401.

My five new cases add these specific races:

1. A public refusal occurs while startup WhoAmI has returned200 but its **JSON body** is still pending. It cannot discard that eventual verified identity or steal outside focus.
2. Contact and Dispatch guarded401s arrive in the same scheduling turn while a campus editor owns focus. The Shell redacts once, recovers focus, stops automatic activity, and admits the same actor only after explicit operator reload.
3. An old page-preparation401 arrives while a later explicit recovery's WhoAmI200 body is pending. It cannot defeat that recovery or submit a final act.
4. A page final200's body arrives only after global revocation and same-actor recovery. It cannot clear the retained target latch, reread the later visit or steal its outside focus.
5. After a campus visit is revoked, a newer explicit public posture reread succeeds; a superseded older explicit reread then returns401. The newest posture stays visible, private action permission stays revoked, the callback count stays one, and outside focus remains.

My new file copies the maintained fictional wire-building helpers to construct the full Shell, then adds these distinct race assertions. This reuse is disclosed; no source is mocked out. The standalone campus case uses its own focused transport. The prior reviewer one's conclusions are not a substitute for these executions. Full real-browser/assistive-technology, network and database evidence remains separate.

## Test-premise review and D10 classification

The v1 test changes replace inappropriate anonymous guarded-read expectations with complete seated positive fixtures and explicit zero-read/null-context negative checks. Valid UUID substitutions still exercise genuine identity changes. Reduced GET counts reflect omitted unauthorized reads, not skipped authenticated work. Notice background401 with no focused removed owner no longer demands unsolicited focus. The v2 CampusSends adjustment likewise changes only the public read case that began with BODY focused: expecting BODY is correct; preparation/final still recover their removed control. The old sources/captures are preserved, and owned-focus controls remain. No acceptance selector, oracle or gate is changed by those fixture/assertion corrections.

D10's selected boundary at `/Users/deepankerseth/Work/libration-campaign/BUILDOUT-WORDING-DECISION-2026-09-14.md:38–48`, SHA `2ec9dda0a3a1a5e6c3e52f0b84558a6fdf78e1ed9ba7547acb6973dc8ce8bff9`, permits truthful explanations of existing reader admission. I independently classify **the exact reused suffix** `a verified operator identity is required to read this record` as delegated routine wording in all five contexts:

| Consumer/lead | Exact source hash |
|---|---|
| Dispatch: `the dispatch lane could not be read` | `031726ff957e883b569133cfb63c1f903652ddd723af84c188a864e2260250fa` |
| Contact: `the last inch could not be read from this seat` | `a63298d2e7d99eba0f42467edc2f471ba5aaced65c7a4977f5de8972d414f40e` |
| Quarantine: `what the machine destroyed could not be read from this seat` | `7356529d5b7255ab3ccb14d314d5e1024a10c3446c0bca72f688905aff9a7542` |
| Holds: `what holds this card open could not be read` | `7e8911e21f4480d2a43de0babac53cbd7dd7313a1496fee656c31cd5326a8f52` |
| Ledger: `✕ no ledger` | `ad873edf3bd61d7a856d67cc8f7f1f88dfb6ff3d9ea16e49655cc5e44701f5a3` |

Each describes the existing guarded-reader requirement; it does not assert that a cookie is absent, change who may read, or promise successful action, privacy, safety or cancellation. I extracted actual route signatures from the finite public console_api.py, hash `bf25e61fff33a614443d194f0e06a13506a3f69133b2df0de255e21e0b2183fe`: Dispatch2647, Contact577, Quarantine646, Holds1282 and Ledger850 use `Depends(require_operator)`. Notices888 and posture346 remain public. `route-signatures.json` records these facts. Historical public-Ledger comments do not override the operative guard.

The declaration and five new uses are classified, not a file-wide exemption. The existing leads keep their prior attribution; no founder authorship is invented for delegated copy. V2 adds no new product string. Campus C1–C4 remain reserved/unratified approval-consequence candidates; this review does not admit those or enact the initial authority/copy guard. Existing temporal presentation, general result copy and consequences outside the changed session boundary are not newly qualified by this verdict.

## Explicit limits and stop

- Modern mounted-parent latches are not durable reconciliation across navigation/unmount. Hiding private context cancels neither a request nor an obligation.
- The legacy Holds version bound here is **not** the separately prepared three-Holds consumer. Its existing wrong-card200 acceptance and legacy confirmation/performer protocol remain unqualified. Ledger's current wrong-card200 acceptance and broad payload trust remain required separate work; callback lifetime alone cannot cure them.
- Legacy Quarantine re-admission, historical outer-review proof, correction-under-freeze, R3 handoff, and direct export navigation's unobserved401 remain open. The complete platform's terminal enforcement obligations are not settled here.
- The separate Holds temporal-copy refusal remains controlling for that other candidate. This report does not transfer its pending cure, nor requalify all inherited CampusSends retained-review presentation. A later composition must use the exact reviewed successors and keep Shell-owned removed-focus recovery.
- No full oracle, formal door identity, enactment, landing, deployment, activation, comprehensive adversarial pass or full R6/platform completion is claimed.

All evidence, runtime copies and reports are confined to this reviewer-two directory. Both previously failing public-refusal causes are cured on the exact v2 bytes, and original global-session propagation boundaries passed the focused checks above. Recorded stop: source and evidence frozen; no further action or landing is armed by this report.

Bounded global-session technical review: SAFE TO LAND
