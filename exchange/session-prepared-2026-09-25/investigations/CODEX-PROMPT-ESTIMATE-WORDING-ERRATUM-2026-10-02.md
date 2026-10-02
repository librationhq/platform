# Prompt estimate wording erratum — precise dispatch-marker evidence

T0/off-cliff, records only. Root explicitly authorized this additional new artifact. Original report/patch remain byte-identical and preserved. B is the different checker. No implementation, runtime, provider/payment inference, source/sealed/schema/register edit, held/private access or fire.

## Corrected basis

At pinned origin/main f05c1bc6be77437b03643cf3e9b7aac83a8eb36b, pipeline319 sets `slot.dispatched` at `_run_step` entry. Prompt accounting follows at320; `call(step,prompt,on_progress)` follows at329. Thus319-before320-before329 is the exact ordering. The marker proves **the step worker reached that line**, not that prompt accounting completed, the injected/provider callable was invoked, a socket existed, a provider accepted a request, or payment occurred. A later independent callable spy can establish invocation; the marker cannot stand in for it.

My earlier “callable entry” and “marker proves entry” wording overstated the marker. The corrections below are mandatory for the composed proposal. Future source line numbers shift under the proposed diff;319/320/329 refer to the pinned original.

Preserved report:22736 bytes/SHA256 `651329b92d25ec7371c24626727b9621dfc359dadd10b2b5417c68cabdefc46f`. Preserved primary patch:5436 bytes/SHA256 `c9e1ecdc6611574ed00b5c5b9fef35da5baa2efb768ebf848f1d8d14a7c11ec9`. B supplement in the report:551 bytes/SHA256 `31099075b7ac3274bb6c8d7931d17eb05421cda5064972f6adaf9087b114e668`.

## Every inaccurate marker/entry assertion and exact correction

W1 and W3 correct both duplicated representations: the report's embedded A diff and its sibling primary patch. W2 also removes the adjacent implied callable-invocation premise. W4 corrects the prose source chain; W5 corrects PE13's marker interpretation while retaining an actually-invoked-callable control.

### W1 — report diff line53 and primary patch line15

Old:

```python
    #: `prompt_chars` counts the supplied turn text at callable entry,
    #: in Python str code points. Dispatch does not establish provider
```

Exact replacement:

```python
    #: `prompt_chars` counts supplied turn text in the step worker before
    #: call(...), in Python str code points. Dispatch does not establish
```
### W2 — report diff line104 and primary patch line66

Old:

```python
            # dispatched callable supplies no input usage, retain a flagged
```

Exact replacement:

```python
            # step has a dispatch marker but no input usage, retain a flagged
```
### W3 — report diff line108 and primary patch line70

Old:

```python
            # without usage. The dispatch marker proves callable entry,
            # not provider acceptance, billing or payment.
```

Exact replacement:

```python
            # without usage. The dispatch marker proves the step worker
            # reached that marker, not that the callable was invoked, or
            # provider acceptance, billing or payment.
```

### W4 — report line16 source-chain assertion

Old:

```text
- pipeline318–320 enters the callable path, sets dispatched, then currently measures `len(prompt)`. The Prompt's tuple length is2, so the dispatched/missing-input branch1819–1822 seals max(1,2//4)=**one input token**, regardless of text length.
```

Exact replacement:

```text
- At pipeline319, `_run_step` sets `slot.dispatched` before prompt accounting at320 and before `call(...)` at329. The marker proves only that the step worker reached319. Current `len(prompt)` counts the Prompt's two fields, causing a one-input-token fallback when usage is absent; it does not prove invocation of the injected/provider callable.
```

### W5 — report line190 PE13 control

Old:

```text
|PE13|Callable is entered, raises before progress/result|Actual _run_step catch/finally and pass seal|prompt_chars2000,dispatchedtrue,done set; failure/abstention retained; tin500,tout0,estimatedtrue. Marker proves entry only.|
```

Exact replacement:

```text
|PE13|An independent spy records actual callable invocation, then raises before progress/result|Actual _run_step catch/finally and pass seal|prompt_chars2000,dispatchedtrue,done set; failure/abstention retained; tin500,tout0,estimatedtrue. The spy proves invocation; the dispatch marker alone proves only that the worker reached its marker.|
```

The report line20 paragraph already says the marker precedes invoking the callable and infers no payment. Its exact evidence is clarified here as319-before320-before329; it is not evidence that invocation happened. Other prose describing the code's eventual call or a separately observed future callable stimulus does not infer that event from the marker.

## Exact composed code proposal: A + B + these comment corrections

Composition means A's type-aware size/annotations/honest heuristic comments, B's separately reviewed known-output guard where input usage is missing, then W1–W3. W4–W5 correct report/control prose. The combined proposed code behavior is **unchanged from A+B**; only evidence characterization changes. Original files are not rewritten and B remains a separately identified behavioral correction.

Exact unified diff against pinned original: **5926 bytes**, SHA256 `a46ed7ddd4e606bb754a72650058e037e460169d134d6596a09ad216cc546a3d`. It is an unimplemented proposed composition, not an applied product patch:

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
+    #: `prompt_chars` counts supplied turn text in the step worker before
+    #: call(...), in Python str code points. Dispatch does not establish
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
@@ -1784,41 +1786,30 @@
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
+            # step has a dispatch marker but no input usage, retain a flagged
+            # fallback: max(1, supplied-text code points // 4) for input,
+            # and received truncation-text code points // 4 for output.
+            # This also applies to bare-output fakes and completed calls
+            # without usage. The dispatch marker proves the step worker
+            # reached that marker, not that the callable was invoked, or
+            # provider acceptance, billing or payment.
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
             if slot is not None and slot.dispatched.is_set() and tin is None:
                 tin = max(1, slot.prompt_chars // 4)
-                tout = slot.out_chars // 4
+                if tout is None:
+                    tout = slot.out_chars // 4
                 testim = True
             runs[step], claims[step] = _seal(
                 conn, tenant_id, card_id, step, output, built, input_refs,
```

Stdlib verification reconstructed A, A+B and this composed diff in memory, matched every hunk/context, and confirmed all nonblank/non-comment code lines are identical between A+B and the composition. Original input bytes/hashes remain unchanged. No code was imported/executed, no git apply occurred and no marker/callable/runtime behavior was measured. Guards/refusals:none. Root/B independently checks this precise wording and composition; Q22 and Q33 holds remain unchanged.

## Lossless record presentation correction — 2026-10-02

The normal repository whitespace check rejected six context-only blank lines in this Markdown view. The complete original UTF-8 document, including all exact unified-diff bytes, is preserved losslessly in `CODEX-PROMPT-ESTIMATE-WORDING-ERRATUM-2026-10-02.md.raw.json`, field `content`. Restoring that string to UTF-8 reproduces 11818 bytes and SHA256 `1507adaf2279f6be763c40bbcb4115ed870c93f92e3953fe26d8362efcfaaf1e`. Earlier references and the independent review bind that restored original. This view removes only trailing spaces from original lines 122, 123, 127, 131, 132, 140; it is a reading view, not the authoritative patch byte source. No proposed source behavior or review verdict changed. The sibling A `.patch` is now an equivalent zero-context rendering; its original reviewed patch bytes are likewise in its `.raw.json` record.
