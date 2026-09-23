# Independent session-recovery focus design check — 15 September 2026

**Accept the local retention-and-owned-transfer direction for implementation preparation, with the boundaries below.** No implementation candidate exists in this review and no runtime approval is given. T0/off-cliff report-only; no source edits, tests, browser, service or full-oracle execution.

## Verified source basis

Only these three finite public files were read:

| Source | SHA-256 | Relevant lines |
|---|---|---|
| `exchange/r6-holds-client-2026-09-14/v3/candidate/web/src/console/ConsoleShell.tsx` | fc0f9978e52408774eea5a80676a16fec7ef7f0cdb7312ee005f559771fc390c | 53–100, 120–214, 246–263, 298–300, 422–424, 430–474 |
| `exchange/r6-console-session-propagation-2026-09-14/v2/reviewer-one/probes/successor-boundaries.test.tsx` | cb87442bebfe18fc69f483bfee556e2f6e00abe236ae392364159c31de4a47dc | 78–94, 141–154 |
| `exchange/wording-enactment-2026-09-14/evidence-candidate/files/A43_PANEL_SENTENCES.md` | 967dcde79ea274c7eca472f5ff2a526e4820c5e7b8b5687768d951abd4227d9b | 598–642 |

The prior diagnostic proves two BODY transitions: explicit reload→WhoAmI401 removes the reload button; successful login→verified WhoAmI removes the sign-in form. Source explains both: refresh immediately sets loading at76–77; only out/error render the initiating form/button at423–424. Startup has no focus intent and should retain that behavior.

## Smallest coherent boundary

Keep this within useSeat, SignIn and Shell. Retain only the initiating recovery button or SignIn subtree during its own explicit loading epoch. This is presentation retention: seat remains loading, guarded child props remain null, and only a validated current200 WhoAmI body may supply identity. Login success only starts that read. Do not keep the former signed-in actor or private guarded panels visible to preserve focus.

One explicit recovery intent plus the existing request generation is enough. A local SignIn in-flight/attempt token is also needed; no generalized focus manager, retry framework or new global identity store is warranted. Startup/background reads receive no intent. The login intent spans its originating signed-out generation and the specific successor WhoAmI read it starts; ordinary unrelated generation changes invalidate it. Do not accidentally invalidate the owned form merely because its own refresh advanced the generation.

Retaining DOM while natively disabling the focused control is insufficient: browsers may still drop focus to BODY. First preference: keep the busy native button focusable with aria-disabled and a synchronous handler latch, and keep login fields readOnly while busy. Preserve existing native form/keyboard semantics and non-pending invalid-input disabling. Aria-disabled alone must never be the duplicate-request guard. If actual disabled is retained instead, move already-owned focus to an existing persistent heading/status before disabling, and track that intermediate owner explicitly.

At completion, before replacing the initiating UI, sample its actual focused node. It must still belong to the specific retained recovery UI for this current intent. For login, Tab within that retained form remains within its ownership; focus anywhere outside does not. Consume a one-shot transfer in layout after the current terminal DOM exists, only if that sampled node was removed and focus remains BODY. An old start-time node plus a later BODY observation is insufficient: the user may have moved elsewhere and that unrelated element may have disappeared. No deferred timer or recurring seat-state autofocus.

Use the existing SignIn heading for an out result, the existing Reload operator session button for a read error, and the existing server-derived masthead identity label for a validated in result. Non-action headings/labels may gain tabIndex=-1. If a login refusal leaves its initiating form/control present, preserve focus there and let its existing status announce the refusal; no forced transfer is needed. A410 transition removes the form and must follow the same owned-removal rule to the retained heading/retirement information, without changing the SSO route or copy.

## Material implementation cautions

- SignIn currently has no synchronous pending guard or mounted/attempt/generation check at128–156. A stale success can call the unqualified refresh and disturb a newer session. Check the originating login attempt after each wait, including410 decoding and failure paths; parent must reject stale expected generations before starting WhoAmI. Client rejection of a stale callback is not cancellation of the already-sent login request or its browser cookie effects.
- A late WhoAmI body, stale login, later child401, another explicit intent or unmount must invalidate the older focus claim. Current child401 recovery retains precedence and its existing immediate redaction/generation semantics. Never suppress a current401 to finish a focus transition.
- Do not key/remount Shell or its consequential children by this loading intent: that could discard pending/unknown latches and retained outcomes. Keep sign-in fields local to their own form; do not move credentials into shared state or preserve them across unrelated identity lifetimes. No forced remount of a focused form merely to reset its pending state.

## Discriminating acceptance checks

1. Slow explicit reload from a focused button retains meaningful focus throughout; terminal valid200/401/error/malformed200 reaches only the appropriate existing target. Startup equivalents never autofocus.
2. Login by button and Enter from each field: slow login plus slow WhoAmI does not lose focus, duplicate activations issue one login, and login200 alone never admits an actor. WhoAmI401/error remains honest and permits the existing recovery.
3. Move focus outside during either phase; preserve that field, its text and focus. Also remove that outside node before settlement: BODY must not revive a relinquished recovery claim. Tab within the retained form should not create a new focus-loss hole.
4. Late login200/401/410 and410 decoding after unmount/supersession; out→other-generation→out and same-identity new generation; stale WhoAmI completion. None refreshes or focuses a newer recovery context.
5. Current child401 after successful readmission redacts immediately and keeps its existing local/Shell fallback ownership; old401 remains ignored. Existing pending/unknown consequential records remain locked through recovery and reread, without automatic retry.
6. Successful readmission focuses the existing verified identity text only when owned. Native browser verification is necessary for disabled-control and Enter behavior; jsdom alone is insufficient.

## D10 and scope

Exact proposed text **“Reading operator session”** is routine factual loading copy under the selected D10 boundary when rendered only while the corresponding WhoAmI read is pending. It asserts neither authenticated identity nor restored authority. It need not alter startup's intentionally blank masthead. This design classification does not approve unprovided variants or enact the reserved wording/guard mechanism. Existing sign-in/retirement consequences and SSO wording need no change for this cure.

Recorded stop: design findings delivered for root-owned implementation. No candidate, landing, served-model or complete recovery qualification is approved here.
