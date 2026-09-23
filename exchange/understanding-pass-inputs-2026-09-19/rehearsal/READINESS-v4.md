# Capture run02 preparation — independent launcher delta review

T0/off-cliff, static-only review. I authored neither launcher nor fixture correction. **No material delta defect found; ready for a reviewed enabling successor.** The frozen selection is still disabled. No execution occurred in this review.

| Artifact | SHA-256 |
|---|---|
| `run_db-v4.py` | `e1bdcb33927914d4dcb8727495f52cdf5fe1b4ec7ab66deceba4a48fdd87cb47` |
| `SELECTION-v4.json` | `6e0ab8d2c845c3a95a985b0615d44129dd4d0f894fbb558ece6728088515bc2e` |
| `instrument-v4.patch` | `37bb2b238df197278012d2f319fbb5f7d63318bbdf261c2c358d8eea8eb31440` |
| Preparation v3 | `6f55dab3f3b6cc2f6dc34b0e7feb6caaf4bb54c10027f1e70973d6850355d6a1` |

The actual source diff is only three globals: output becomes fresh `run02`, and selection path/hash identify v4. Every function/class AST equals the independently reviewed v2 instrument (`READINESS-v2.md`, `b479c8c2c3f787cf705030af5303dcae99d899677a741dab0a249882ecfb89b1`). The original full review `54d66f4d…` remains the unchanged lifecycle/runtime basis. Network/process denials, parent extraction, limits, cleanup, origin/CA/native checks and ten-test requirements are unchanged.

The selection changes only preparation, test-module binding and SQL inventory. It exactly materializes ten modules/three empty initializers, ten unchanged IDs and 134 SQL entries, with only fixture entry 132 replaced. Digest: `3d3cfc7a97f3635cdfc78aab26906017428ceb0fe8a2edbfab4cb8b7f89d9a0c`. I verified the bindings and unchanged port 9868/runtime/configuration; combined checks covered 330 reference occurrences and 173 files without mismatch. `run02/` was absent, and failed run01 remains preserved.

Root must bind and read the exact accepted v3 source review plus this review in its enabling-only successor, then use the existing pinned invocation and absent cache/output paths. A successful run must still execute all ten tests with no skipped or expected failures, complete the selected schema, preserve input/runtime integrity, reap the child and remove the exact owned container. This is finite instrument readiness, not a runtime, authority or landing verdict.
