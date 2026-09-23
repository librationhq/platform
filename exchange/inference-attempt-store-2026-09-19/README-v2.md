# Owned live-probe admission correction

This source-only successor selects `schema-v2.sql` and the unchanged `helper.py` / `INTERFACE.md`. The complete basis and limits remain in `README.md`. Frozen `schema.sql` (`04a6ce19a58f123bc4878024f06fa9813488f87bd2c528a83843701768ca0767`) is preserved; no SQL has been run by this maker.

Root identified an ordering defect after that source freeze: settlement correctly preserved a replacement probe's tuple/acquisition clock, but an unrelated delayed successful sample could set `opened_at` to NULL. Admission tested that field first, permitting another ordinary call while the replacement probe was still live. The successor checks the existing live-probe lease before the rolling-window state. A live holder remains exclusive even when an honest delayed sample improves the window. The sample is retained; no threshold, duration, history, or acquisition clock is rewritten.

Only that branch ordering and its explanatory comment change. Existing receipt retries still return their own admission, and an expired/replaced holder still cannot recover a live authorization. Independent review and a real favorable-delayed-outcome schedule must establish the behavior; a static branch correction is not a runtime pass.
