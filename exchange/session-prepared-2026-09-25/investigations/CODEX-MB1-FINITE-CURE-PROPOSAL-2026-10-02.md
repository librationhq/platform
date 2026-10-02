# MB1 finite cure preparation

**READY for different-checker review of the proposal below. No product or instrument acceptance is claimed.**

I acted as a T0/off-cliff read-only investigator. I authored this proposal; I authored neither the historical MB1 product nor its witnesses. Requested model/effort remains GPT-6.1 Sol High; serving telemetry was not observed.

## Verified state and findings

Historical checkout M was clean on `claude/mb1-receipt-door-build-4795`, at **c9d9b1cc26536a7b36501d8d67e0cf443e8c2131**.

I read the complete named plan, plan door, builder brief and report, and all three MB1 door reports. I also read the applicable Settlement V/VI obligations, THIRD STOP §C item 5, and governing law with Check/Why.

| File under M | Original bytes / SHA256 | Proposed scope; binding |
|---|---|---|
| `packages/spine/api/receipt_door.py` | 14130 / `7497e511de7e1dd99aabdaecc78427c252261ac493d2af4d5f1169cc7e106d02` | Comments/docstring at 29–34 and 64. Product source; outside the historical 14-file witness binding. |
| `packages/spine/tests/test_journey_1_member_reports.py` | 53764 / `ed6c17f0460381d31afd36a3d05f4f4e4752f0cd0f474e8b0e14060e5b86aa16` | Helper description 282–286; cross-client page 566–570; `shown` 724–732; returned-page loop 825–829. **Bound witness:** its old signature lapses on editing. |
| `packages/spine/tests/test_member_door.py` | 32617 / `569b18015793e30fa663f5cfaae4fae767abe425ab7fc7b0e864f42f20412b57` | Fixture registration 125–140; `_says` 176–184; descriptions 219–221/443; escaping supplement 520–525; manual second-campus receipt 549–553. Historically **unbound**, but still an instrument change requiring review. |

Three findings require the finite cure:

1. **False scope comments.** `TITLE`, `REFUSED` and `UNAVAILABLE` apply on any campus; `REENTERED_TRIAGE` applies only on a fictional campus’s status page. The executable source already makes that distinction. The current record dates the language decision to **2026-10-01**; fixed main lacks its numbered R187 record, so the proposal uses the date.
2. **Weakened journey assertion.** `shown` checks only paragraph/heading text. Its raw forbidden-content loop currently runs only after return to triage. Moving that loop into `shown`, retaining every original item and adding the fire report ID, checks all five existing state calls. The earlier cross-client receipt page also receives raw checks.
3. **Optional M5 exclusions.** `_says(..., absent=())` lets M5 omit raw exclusions. The proposal registers mandatory exclusions per receipt and unions them with every existing explicit supplement. It expressly registers M5’s manually constructed second-campus receipt, which bypasses `_file`.

These assertions cover known fixture data. They do not prove universal HTML noninterference.

## Exact proposed diff

This is an in-memory, zero-context diff against the authenticated historical bytes. **Nothing has been saved or applied.**

```diff
--- a/packages/spine/api/receipt_door.py
+++ b/packages/spine/api/receipt_door.py
@@ -30,5 +30,6 @@
-`UNAVAILABLE` and `REENTERED_TRIAGE` are the hand's words under ruling 100,
-shown on any campus, his to strike or amend. Every page carries "DRAFT, not
-locked" once, through `ride_back._html`, until his member design round
-(ruling 147). The page is English (`lang=en`): a member's language on the
-record (ruling 187) is another unit's.
+`UNAVAILABLE` are the hand's words under ruling 100, shown on any campus.
+`REENTERED_TRIAGE` is shown only on a fictional campus's status page. These
+words are his to strike or amend. Every page carries "DRAFT, not locked"
+once, through `ride_back._html`, until his member design round (ruling 147).
+The page is English (`lang=en`): a member's language on the record
+(his decision of 2026-10-01) is another unit's.
@@ -64 +65,2 @@
-# ── THE HAND'S WORDS, UNDER RULING 100 (any campus; his to strike or amend) ──
+# ── THE HAND'S WORDS, UNDER RULING 100 (his to strike or amend) ──
+# TITLE/REFUSED/UNAVAILABLE: any campus; REENTERED_TRIAGE: fictional status only.
--- a/packages/spine/tests/test_journey_1_member_reports.py
+++ b/packages/spine/tests/test_journey_1_member_reports.py
@@ -282,5 +282,5 @@
-    """What a person reads on a server-rendered page: the text of each `<p>`
-    and `<h1>`, in order, its whitespace joined and its entities unescaped
-    — the one reader this journey, `test_member_door` and the two teeth the
-    receipt's door rewrote share (MB-1; door 4740's A5). A JSON body or the
-    SPA shell reads as `[]`."""
+    """Extract paragraph/heading text for the positive wording assertions.
+    This includes only `<p>` and `<h1>` text, in order, with whitespace
+    joined and entities unescaped; it excludes other elements, attributes
+    and comments. It cannot establish raw HTML non-disclosure. A JSON body
+    or the SPA shell reads as `[]` (MB-1; door 4740's A5)."""
@@ -570,0 +571,4 @@
+        for kept in (OKAFOR, SEAT, HALL, "outlet", first,
+                     receipt["report_id"], receipt["receipt"]):
+            self.assertNotIn(kept, opened.text,
+                             "her receipt page discloses fixture data")
@@ -725,2 +729,2 @@
-            # her status page, opened with her receipt: what it says of her
-            # report at this step, whole, and nothing else
+            # Check exact paragraph/heading words and known raw exclusions
+            # at every step opened with this receipt.
@@ -731 +735,5 @@
-                             "report is, in its words and no others")
+                             "report is in its paragraph/heading words")
+            for kept in (OKAFOR, SEAT, "boiler", "smoke", fire, HALL,
+                         smoke["report_id"], smoke["receipt"]):
+                self.assertNotIn(kept, r.text,
+                                 f"her status page {when} discloses fixture data")
@@ -825,5 +833,2 @@
-        told = shown("once her card is back in triage",
-                     page(door.REENTERED_TRIAGE, private))
-        for kept in (OKAFOR, SEAT, "boiler", "smoke", fire):
-            self.assertNotIn(kept, told.text, "her read says more than that "
-                                              "her report is back")
+        shown("once her card is back in triage",
+              page(door.REENTERED_TRIAGE, private))
--- a/packages/spine/tests/test_member_door.py
+++ b/packages/spine/tests/test_member_door.py
@@ -127,0 +128 @@
+        self._page_absent = {}
@@ -139,0 +141,5 @@
+        # Bind mandatory raw exclusions to this exact TestClient POST.
+        reporter = json.loads(r.request.content)["reporter_ref"]
+        self._page_absent[body["receipt"]] = (
+            body["receipt"], body["card_id"], body["report_id"],
+            reporter, words, T1, living.SEAT, living.DESK, living.HALL)
@@ -180,2 +186,4 @@
-                         "report is, in its words and no others")
-        for word in absent:
+                         "report is in its paragraph/heading words")
+        self.assertIn(receipt, self._page_absent,
+                      "the page has no raw non-disclosure fixture")
+        for word in (*self._page_absent[receipt], *absent):
@@ -219,3 +227,3 @@
-        authority); at each step her page, read as `spine_app`, says where
-        it is — whole — writes nothing, and names no id, no person, no words
-        of hers and no node; the last page reads byte for byte the same
+        authority); at each step her page, read as `spine_app`, has the
+        expected paragraph/heading text, writes nothing, and excludes the
+        known raw fixture data; the last page reads byte for byte the same
@@ -443 +451,2 @@
-        audience, notice or overlay), then reads the whole page. The
+        audience, notice or overlay), then checks paragraph/heading text
+        and mandatory raw fixture exclusions on the page. The
@@ -523 +532,2 @@
-            "about a place whose label carries markup")
+            "about a place whose label carries markup",
+            absent=("space-loop-wing",))
@@ -548,0 +559,4 @@
+        second_receipt = door.token(t2, t2_report)
+        self._page_absent[second_receipt] = (
+            second_receipt, str(t2_card), t2_report, t2,
+            "A fictional second campus report.")
@@ -550 +564 @@
-            self._says(door.token(t2, t2_report),
+            self._says(second_receipt,
@@ -553 +567 @@
-                       "on its own campus (the second campus is real)")
+                       "on its own campus (the second campus fixture exists)")
```

The request-content expression refers to the existing fictional TestClient POST, not host configuration. It is proposed source awaiting checker review and eventual lawful runtime verification.

### Static checks performed

Safe text/hash/AST checks established:

- All three proposed files parse.
- All three **module first docstring lines remain unchanged**.
- `receipt_door.py`’s executable AST, including every outward wording constant, remains unchanged.
- `_page_texts`’ executable body remains unchanged.
- Positive page-text comparisons remain; the original forbidden tuple moves into the helper rather than disappearing.
- Existing explicit `absent` supplements remain and are combined with mandatory defaults.
- Existing label-escaping assertions and cross-campus refusal comparison remain.

## Evidence and runtime boundary

**Historical positive evidence:** ordinary door 4818 records 25 tests green at the historical tip, both without and with `web/dist`, plus 375 Vitest tests green. Its P10 probe distinguishes fictional-campus return-to-triage display from flag-off refusal. Design door 4820 records SAFE for the historical design scope.

**Historical negative evidence:** bypass door 4819’s σ3 and σ3b expose a card ID in a raw `<span>` on reopened/not-campus pages while all four receipt-reading modules remain green. σ3c on the routed page goes red under existing raw assertions. Those findings establish the present witness gap.

The next bounded witness should retain positive wording cases and independently verify that σ3/σ3b—and a report-ID leakage variant—fail through the restored raw assertions. M5 should also reject omitted per-receipt fixture registration, including its second-campus case. **None of those changed-byte results exists yet.**

Normal execution remains held:

- Journey 1’s setup starts the DB and imports the held application; its later leg also runs the stranger/export/verifier sequence.
- `test_member_door` starts the DB, imports the held application in setup, and imports journey 1’s helper.
- M6’s DB-free method description does not authorize importing the module through that closure.

I did not import, run, fabricate a DB, copy a renderer/parser into another runner, or follow those dependencies. Historical command instructions do not renew permission.

## Obligations retained

The cure does not discharge:

- **U1–U4:** MAC domain known vector, role-type filtering, schema exposure, mint-exception coverage.
- Receipt expiry, dedicated key/rotation, custody and access-log treatment before real use.
- MB-family sequencing, R214 status/translation work, R201 wording seating and the weekly design strike list; browser/AT evidence remains separate.
- Fresh signature for changed bound journey bytes, required bypass NO, all applicable ruling-123/register conditions, truthful maps/ledger/copy/word entries and later lawful binding work.
- Current-base integration, exact composed-byte checking, two independent landing checkers, full required runtime/CI/clone evidence and landing.

Historical ordinary and design reports’ “any campus” restatements should receive append-only qualifications pointing to this correction. Their original bytes remain history.

**Next ready action:** B/root can review this exact proposal and freeze a bounded maker activation. A subsequent runtime dispatch must explicitly address the existing normal import/DB/verifier boundaries. No new founder policy question is required for these comment corrections and instrument strengthening.

One incidental admitted historical line displayed scratch/session-reference metadata before filtering was applied. I did not follow it or access its private source; its pointer is omitted here. It is not a product finding or prerequisite.

**No files or Git state were changed; no runtime occurred. Q33/Q35 and every other specific hold remain intact. Stopped for preservation and different-checker review.**