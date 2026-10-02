# PR239 prompt-estimate correction proposal

## Disposition and bounded scope

**Proposal A fixes the confirmed tuple-length estimate defect. Separately named proposal B preserves known output usage when input usage is missing.** Neither is applied. A different checker must qualify each proposed change and its real-seam controls.

T0/off-cliff now; exchange-only text/AST/arithmetic. The future actual code tier/cliff declaration and landing ceremony remain the accountable hand's work under E2.1 before any source edit. This is a nontrivial accounting change and needs maker≠checker; T0 here does not classify a future implementation as T0. No product/sealed/schema/register edit, import/candidate execution/test/DB/provider/socket/paid work, install/commit/push or fire.

Read complete4088-byte brief/SHA256 `0846e65b64f17094ab85feff4d833ce37150577caf3c033a31d0215f8e91e2b2`, current PR239 at exchange/PRESUMED_RULINGS2296–2305, complete prior13563-byte request-seam report/SHA256 `7ccce36ce6b1e81765403d37a222c850032c6f14541bb71f8bb3f314e60e75ec`, and complete relevant admitted public spans. Main opening/closing `f05c1bc6be77437b03643cf3e9b7aac83a8eb36b`. Exact product inspection: pipeline1–100,260–400,1715–1840 and newly admitted _seal1883–1920; runs95–160,552–561,670–681,691–707; prompts690–713. No provider/router/config/account or held SQL source is reopened. An overbroad within-file keyword result was truncated; bounded PR239/report reads supplied the required complete content. No new directory/source sweep occurred.

Optional sibling primary patch: `CODEX-PROMPT-ESTIMATE-CORRECTION-PROPOSAL-2026-10-02.patch`, **5436 bytes**, SHA256 `c9e1ecdc6611574ed00b5c5b9fef35da5baa2efb768ebf848f1d8d14a7c11ec9`. It contains **only A** against pinned origin/main. B's exact supplemental diff against A is below, **551 bytes**, SHA256 `31099075b7ac3274bb6c8d7931d17eb05421cda5064972f6adaf9087b114e668`. B is separately scoped and reviewed; its hunk is not silently included in the primary patch.

## Confirmed actual chain

- runs95–130 defines `Prompt(NamedTuple)` with `system:str` and `user:str`; bare str means user-only. prompts712–713 constructs this Prompt in production.
- pipeline318–320 enters the callable path, sets dispatched, then currently measures `len(prompt)`. The Prompt's tuple length is2, so the dispatched/missing-input branch1819–1822 seals max(1,2//4)=**one input token**, regardless of text length.
- _run_step327–345 transfers CallResult usage into separate slot fields. accounting1816–1827 reads them and passes input/output/estimated to _seal.
- _seal1883–1920 passes the same usage values and flag directly to record_step1917–1918, with the original `built[step]` Prompt. runs670–681 passes prompt_hash(prompt), counts and flag to ai_runs INSERT; model/requested/served event fields at691–707 remain separate.

This is source evidence, not executed charge/payment evidence. The existing definitely-paid characterization exceeds the marker: `slot.dispatched.set()` occurs before invoking the arbitrary supplied callable. That callable can be a bare-output fake or raise immediately; no transport acceptance or payment follows from the marker alone.

## A — smallest complete type-aware text measurement

Affected future product path only: `packages/spine/understand/pipeline.py`. No new import: Prompt is already imported at67. _spawn/_run_step annotations explicitly reflect the two lawful types. The measured expression is:

```python
    # Count text without combining the structurally separate turns.
    slot.prompt_chars = (len(prompt.system) + len(prompt.user)
                         if isinstance(prompt, Prompt) else len(prompt))
```

**Unit:** Python str length in Unicode code points, adding system and user lengths for a Prompt. No byte encoding, grapheme counting, normalization, separator or provider-envelope overhead is introduced. Bare str remains its existing user-only length. The code adds two numbers; it never concatenates system/user text into a request. The original Prompt/string object still reaches `call(step,prompt,on_progress)`, `built[step]`, _seal and prompt_hash.

The heuristic remains `max(1,prompt_chars//4)` for missing input usage. It floors integer division and retains the existing minimum1. It is not a tokenizer result, a maximum token count, exact usage, guaranteed spend, acceptance or proof of payment. Unicode/provider-specific tokenization, request framing and unseen output/reasoning can differ. The proposed comments replace definitely-paid/billed assertions and retain explicit unobserved reasoning/abort-frame and non-atomic-slot limitations. No ratified prompt string, hash framing, model selection, request cap, dispatch event order, progress callback, output/error/timeout/abstention logic or seal arguments change.

Exact primary diff (also the sibling .patch):

```diff
--- a/packages/spine/understand/pipeline.py
+++ b/packages/spine/understand/pipeline.py
@@ -291,19 +291,19 @@
     #: fake and for a provider that echoed nothing — which seals NULL, never
     #: the requested id copied across.
     model_served: str | None = None
-    #: H5 (Movement 4): the raw material for a TERMINATED call's estimate.
-    #: `prompt_chars` is stamped at dispatch (the input we certainly paid
-    #: for); `out_chars` is what the wire delivered before a truncation
-    #: (counted by `provider.chars_in_events`, which owns frame shapes).
-    #: The seal loop materializes these into flagged token estimates ONLY
-    #: when the provider reported no usage — a vendor-actual count always
-    #: wins.
+    #: H5 (Movement 4): raw material for a flagged character heuristic.
+    #: `prompt_chars` counts the supplied turn text at callable entry,
+    #: in Python str code points. Dispatch does not establish provider
+    #: acceptance, token usage or payment. `out_chars` counts text carried
+    #: by truncation events through `provider.chars_in_events`.
+    #: The seal fallback uses these lengths when input usage is absent;
+    #: the resulting estimates do not establish complete billed usage.
     prompt_chars: int = 0
     out_chars: int = 0
     exc: BaseException | None = None


-def _spawn(call, step: str, prompt: str, slot: _Slot) -> None:
+def _spawn(call, step: str, prompt: str | Prompt, slot: _Slot) -> None:
     """Start the step. **DAEMON — the interpreter never joins it.**

     Its own function so the daemon flag has a seam a test can reach: a
@@ -315,9 +315,11 @@
                      name=f"u-step-{step}", daemon=True).start()


-def _run_step(call, step: str, prompt: str, slot: _Slot) -> None:
+def _run_step(call, step: str, prompt: str | Prompt, slot: _Slot) -> None:
     slot.dispatched.set()
-    slot.prompt_chars = len(prompt)  # H5: the input we certainly paid for
+    # Count text without combining the structurally separate turns.
+    slot.prompt_chars = (len(prompt.system) + len(prompt.user)
+                         if isinstance(prompt, Prompt) else len(prompt))

     def on_progress() -> None:
         now = time.monotonic()
@@ -1784,35 +1786,22 @@
             # read out reaches `ai_runs` here.
             slot = pending.get(step)
             served = slot.model_served if slot else None
-            # H5 (ruling ②: ONE METER, ESTIMATES FLAGGED). A dispatched
-            # step whose provider reported no usage was TERMINATED — by
-            # our budget, a truncation, or a provider error — and the
-            # vendor billed its input plus whatever crossed the wire.
-            # Sealing NULL priced that traffic at $0.00, so the ceiling
-            # undercounted in exactly the storm hours it exists for. The
-            # estimate: chars/4 for the input we certainly sent, chars/4
-            # for the ANSWER text that reached us — which is counted ONLY
-            # on a truncation (StreamTruncated carries its frames). TWO
-            # residuals, both under-counts, both named: the server-side
-            # reasoning a cut call generated unseen (0117's header), and
-            # the frames a hard-timeout ABORT saw but the client discards
-            # at the raise (CallAborted carries no events — fire2's u2
-            # had deltas flowing at 18.4s and they are not in this
-            # estimate). A vendor-actual count always wins; only its
-            # absence estimates.
+            # H5 (ruling ②: ONE METER, ESTIMATES FLAGGED). When a
+            # dispatched callable supplies no input usage, retain a flagged
+            # fallback: max(1, supplied-text code points // 4) for input,
+            # and received truncation-text code points // 4 for output.
+            # This also applies to bare-output fakes and completed calls
+            # without usage. The dispatch marker proves callable entry,
+            # not provider acceptance, billing or payment.
             #
-            # AND THE BRANCH IS WIDER THAN "TERMINATED", disclosed (the
-            # door's #4): a bare-output FAKE call and a completed real
-            # call whose stream carried no usage frames also land here —
-            # witness ledgers gain flagged noise-scale estimates
-            # (~prompt/4 tokens), filterable by the flag, priced honestly
-            # rather than $0.00.
+            # This is a heuristic, not a tokenizer result or spend bound.
+            # It omits unobserved reasoning and abort frames unavailable
+            # here; it does not resolve retries, billing categories or
+            # outstanding exposure. Reported input usage bypasses it.
             #
-            # A nanosecond sliver (the door's #7): an expired-but-alive
-            # thread completing between these two attribute reads can
-            # tear actual-in/NULL-out sealing unflagged — disclosed
-            # rather than locked; the flag stays true of the sealed
-            # values and no money direction survives the window.
+            # Slot usage fields are read separately; a late daemon may
+            # update them during sealing. This branch does not establish
+            # an atomic final usage snapshot or billing finality.
             tin = slot.tokens_in if slot else None
             tout = slot.tokens_out if slot else None
             testim = False
```

## B — separate adjacent known-output overwrite

**Independent material defect at pipeline1819–1823:** the fallback condition tests only missing input usage, then unconditionally replaces output usage with `out_chars//4`. With `tokens_in=None,tokens_out=29,out_chars=0`, it seals output0 instead of the reported29. That loss is independent of the tuple-size defect: corrected prompt_chars alone cannot preserve output usage. Root independently confirmed this source consequence and authorized it as a separately named minimal supplemental proposal. No provider read or schema change is needed to describe it.

B guards only that overwrite. Known output usage remains the observed value; missing output is estimated as before when input is missing. Input-reported/output-missing behavior remains unchanged (known input, NULL output,flagfalse); this bounded supplemental proposal does not silently add a new output-only estimator or field-level schema.

Exact supplemental diff **relative to A**, not included in the sibling primary patch:

```diff
--- a/packages/spine/understand/pipeline.py
+++ b/packages/spine/understand/pipeline.py
@@ -1807,7 +1807,8 @@
             testim = False
             if slot is not None and slot.dispatched.is_set() and tin is None:
                 tin = max(1, slot.prompt_chars // 4)
-                tout = slot.out_chars // 4
+                if tout is None:
+                    tout = slot.out_chars // 4
                 testim = True
             runs[step], claims[step] = _seal(
                 conn, tenant_id, card_id, step, output, built, input_refs,
```

### Observed usage precedence and the single flag

|Input usage|Output usage|A+B sealed values|estimated flag|
|---|---|---|---|
|Missing|Missing|Input heuristic, output heuristic|true|
|Missing|Known, including0|Input heuristic, unchanged observed output|true|
|Known, including0|Known, including0|Both unchanged|false|
|Known|Missing|Known input, outputNULL|false|
|Not dispatched/no slot|Absent|NULL/NULL|false|

True means at least one value was estimated; it does not mean every column is estimated. False means this branch created no heuristic value; it does not assert both usage values exist, are coherent/final or represent all billable categories. The current single flag cannot preserve per-field provenance in a mixed row. This report supplies no sealed schema edit. Field-level usage provenance and complete billable-category/attempt accounting remain separate measured-cost work.

Slot reads are separate and may race a late daemon; no atomic snapshot or final billing settlement is established. Output character estimates still omit unseen reasoning and abort frames unavailable here. A bare-output fake still receives flagged estimates, and those estimates must not be described as actual provider charges. A+B retain known supplied counts but do not accept an arbitrary supplied count as an invoice/payment receipt.

## Meaningful future independent controls

Controls execute the actual `_run_step` and real pipeline accounting/_seal→record_step seam when independently authorized. They must not test a copied standalone size function as proof of this module. A deterministic fake callable/connection/recording seam can capture exact arguments and outcomes without a provider socket; this brief does not authorize even that execution now. The source maker and independent checker must be distinct, and a missing module/import/runtime is setupERROR, not behavioralRED.

|Control|Fixed stimulus|Actual seam|Independent required observation|
|---|---|---|---|
|PE01|Real `Prompt(system="S"×1200,user="u"×800)`, no usage|_run_step → real pass accounting → _seal/record_step|prompt_chars2000; tin500,tout0,estimatedtrue. Current tuple count predicts1 and fails.|
|PE02|System3000,user800; then hold system fixed and independently change user|Same seam, exact callable argument spy|3800 chars/tin950 in first case; both fields contribute. Same Prompt object/fields reach call; no tuple-to-string conversion.|
|PE03|Bare str900 and bare empty str|Same seam|900→225; empty→1. No system turn added; existing user-only/hash/dispatch semantics preserved.|
|PE04|Prompt systemé×8,user😀×12|Same seam plus byte-length observation|20 code points,64 UTF-8 bytes; estimate5. Byte-based16 is wrong for this proposed heuristic. No normalization.|
|PE05|Prompt system(e+combining acute)×6,userempty|Same seam|12 code points,18 UTF-8 bytes, six displayed graphemes; estimate3. Grapheme-counting or normalization is not the declared unit.|
|PE06|Both Prompt halves empty, no usage|Same seam|0 chars; min input estimate1 remains; no provider acceptance/payment inferred.|
|PE07|Provider CallResult reports tin317,tout29 on long Prompt|Actual result-to-slot → seal → record_step bindings|317/29 preserved,estimatedfalse. Counts must not become500/0.|
|PE08|Provider CallResult reports tin0,tout0|Same seam|0/0 preserved,estimatedfalse; known zero differs from missing.|
|PE09|CallResult reports tinNone,tout29; no truncation chars|Same accounting/seal seam; separately tests B|Primary A alone loses29 and FAILS. A+B seals tin500,tout29,estimatedtrue. Single flag marks the mixed row; it cannot identify which column is estimated.|
|PE10|CallResult reports tinNone,tout29; retained out_chars28|Same supplemental-B control|A+B preserves29, not7; tin500,estimatedtrue. A reported count wins over contradictory heuristic text length.|
|PE11|CallResult reports tin317,toutNone|Same accounting/seal seam|317/NULL,estimatedfalse under this bounded proposal. Output remains unknown, not exact zero; false flag means no value was estimated here, not both usage fields are complete.|
|PE12|Health refuses before spawning, then _spawn raises RuntimeError before entry|Real _run_pass admission/thread-failure paths|No dispatched slot or marker: NULL/NULL,estimatedfalse; truthful early refusal/not_dispatched retained; no latency/paid claim inferred.|
|PE13|Callable is entered, raises before progress/result|Actual _run_step catch/finally and pass seal|prompt_chars2000,dispatchedtrue,done set; failure/abstention retained; tin500,tout0,estimatedtrue. Marker proves entry only.|
|PE14|Actual admitted StreamTruncated event fixture yields out_chars28; no usage|Actual exception path and accounting/seal|tin500,tout7,estimatedtrue; original error/partial output/served echo semantics retained. Frames must be bound to the real existing exception shape before testing.|
|PE15|Dispatched step interrupted/deadline reached with no usage|Actual existing deadline/abstention and seal|Character estimate and estimated flag retained; failed step remains failed. No cancellation, billing finality or completed operation claimed.|
|PE16|Same legal Prompt text on success, refusal and error paths, real supplied counts|Actual seal and record_step spy|The same input Prompt reaches prompt_hash path; tokens/flag/latency/provider/served-model data propagate without rewriting prompt text or outcome.|
|PE17|Late daemon updates independently read token fields during seal|Existing slot-read race, qualification control|Preserve exact observed slot/sealed values and uncertainty. Proposal supplies no atomic snapshot; do not accept full-cost finality from this row.|

PE01 distinguishes current tuple-length1 from required500. PE02 distinguishes a user-only workaround from inclusion of both turns. PE04/05 distinguish code points from bytes/graphemes. PE07/08 protect supplied counts and zero. PE09/10 independently expose B and must fail A alone; do not close partial-usage coverage from A's type arithmetic. PE11 and17 retain the visible incomplete/snapshot limitations. Failed/early/non-dispatched/error outcomes never become successful or paid merely because a character estimate exists.

For each control retain literal input/source/control digests, actual callable and seal arguments, reported versus missing usage, prompt character/byte sizes, dispatched/progress/error state, expected/observed values and flag, source setup errors versus meaningful behavioral failure, and a different checker's verdict/evidence. Real DB insertion/immutability proof remains separately authorized work; a recording spy establishes forwarding only. No fabricated provider response or test PASS is written here.

## Finite remaining accounting/cost work

1. Different checker reviews A and separately B, then the accountable hand declares the actual code cliff/tier/landing basis and obtains meaningful production-seam controls before any landing.
2. Bind a finite closed fictional card/report producer and full natural prompts/prior claims. Context data remains unratified/unrun; source bytes do not establish DB cardinality, full snapshot or complete requests.
3. Enforce actual provider requests, attempts, retry/fallback/re-execution and cumulative reservation/unresolved liability across the whole graded-fire battery. A seven-call pipeline seam bound is not every billable request inside an injected/held callable; the existing monthly meter is retrospective rather than advance reservation.
4. Establish applicable Kimi K3/Fireworks requested-medium request/settings/usage/billing categories and actual configured/served facts under D094/D137. No Anthropic mix/categories are adopted or inferred; paid/provider/account/held paths remain closed.
5. Measure actual full graded-fire expected cost, uncertainty, billed/unknown usage, rounding and fresh allocation/authority before Q22. Neither patch nor characters/4 can supply that number or authorize a fire. Q22 remains unasked/full-cost gated; LED1 Q33 save remains stopped.

## Static maker verification and provenance

Performed stdlib exact-source text replacement/unified-diff construction and syntax/AST parsing only of the admitted _run_step excerpt. No function/module/proposed code ran. AST shows the same single `call(step,prompt,on_progress)` before/after A; the new measurement is a conditional numeric addition, not a turn concat. The supplemental difference is exactly the guard around output estimation. Independent arithmetic above was checked as literal data:2000→500,3800→950,900→225,20codepoints/64bytes→5,12combining-codepoints/18bytes→3,0→1. These checks are not future runtime test results.

|Exact origin/main source|Blob bytes|SHA256|
|---|---:|---|
| `packages/spine/understand/pipeline.py` | 116075 | `cd2045df7ef0b831c20ea4651ed35927bf3f1d9a1cad854e4932bbc1ac633ef2` |
| `packages/spine/understand/runs.py` | 38195 | `1f8f4f7a8801cc39ecd810e757a30d49d2c0b05f4e7758237876836520bc51ac` |
| `packages/spine/understand/prompts.py` | 41007 | `de38ef49874c030eaa9e2b06afea13a3e9e30d39bba72d82a106d26f922a2a4e` |

The source hashes cover whole blobs; content inspection stayed within the admitted spans. Primary patch syntax/context and saved-byte checks are recorded below. Only the two permitted proposal outputs are created; old artifacts/product remain unchanged. Guard refusals:none. Recorded stop:root preservation and different review.

## Final maker saved-byte and in-memory patch verification

Primary patch reread:5436 bytes/SHA256 `c9e1ecdc6611574ed00b5c5b9fef35da5baa2efb768ebf848f1d8d14a7c11ec9`; its exact bytes equal the report's A diff. The B diff is551 bytes/SHA256 `31099075b7ac3274bb6c8d7931d17eb05421cda5064972f6adaf9087b114e668`. A strict stdlib unified-diff parser matched every original context/deletion and reconstructed A and A+B in memory. It checked hunk lengths, the exact B guard delta, unchanged _seal and following source bytes, and the single unchanged call(step,prompt,on_progress) AST. No git apply, product edit or candidate execution occurred. Exact origin/main pipeline and prior request-report hashes remain unchanged.

PE02's second fixed stimulus is specified here explicitly: systemS×3000,useru×1200 gives4200 code points and input estimate1050; it pairs with system3000,user800→3800/950. Both independently changed halves must be detected. These are future real-seam expectations, not observed tests.

One stdlib construction NameError (missing re import) occurred before any write; it was corrected and all recorded text/AST/arithmetic checks passed. Guard refusals:none. This maker verification does not sign independent acceptance. Runtime, schema changes, provider/payment evidence and Q22 remain unproved. Recorded stop:root preservation and different review.

## Lossless record presentation correction — 2026-10-02

The normal repository whitespace check rejected six context-only blank lines in this Markdown view. The complete original UTF-8 document, including all exact unified-diff bytes, is preserved losslessly in `CODEX-PROMPT-ESTIMATE-CORRECTION-PROPOSAL-2026-10-02.md.raw.json`, field `content`. Restoring that string to UTF-8 reproduces 22736 bytes and SHA256 `651329b92d25ec7371c24626727b9621dfc359dadd10b2b5417c68cabdefc46f`. Earlier references and the independent review bind that restored original. This view removes only trailing spaces from original lines 62, 63, 67, 71, 72, 80; it is a reading view, not the authoritative patch byte source. No proposed source behavior or review verdict changed. The sibling A `.patch` is now an equivalent zero-context rendering; its original reviewed patch bytes are likewise in its `.raw.json` record.
