# FD1 product checkpoint — qualified local evidence

B made the six product files on witness checkpoint 0fcd9c76b3089f2af98f404f7aeb41b1280fc66f (parent f05c1bc6be77437b03643cf3e9b7aac83a8eb36b). F independently made the witnesses and captures; D and root separately reviewed actual source/results. This is a local checkpoint, not landing or overall unit completion.

The accepted baseline selected 34 tests: 22 passed and 12 failed. First-product results selected the same 34: 27 passed and 7 failed; eight failure messages concerned the telephone href literal. B corrected exactly one href in index.html and one in SafetyLine.tsx, preserving every other source byte and every witness. Historical baseline and first-product evidence remain unchanged.

## Actual r2 result

SOURCE-MANIFEST.json: 18524 bytes, SHA256 faa1bd799c06f399f4545afa4acb851ff2288ed0832cf09d12ebcfbbff36d8ff.
SOURCE-DIFF.patch: 23997 bytes, SHA256 e68ca2f369a02d6d11d8b05769cadd4371ba9193af98a5d092788441c9bc991d.

| Raw RESULT.json | Passed / selected | Exit | SHA256 |
|---|---:|---:|---|
| run-production-mount/RESULT.json | 1 / 1 | 0 | 0d830e3e5b79e510b1829a8728a799b8a93ea6abb4aa5a59d3d904ed659961c0 |
| run-production-error/RESULT.json | 1 / 1 | 0 | 39c14a3a91fbcaefacf6114e750168a182c9b3811ceb40697e58b9f81abef420 |
| run-components/RESULT.json | 31 / 31 | 0 | 7c55a9077c20150f7cc03bbac61bf41806f185aa98ed7ec8b6a10cb7c8d53f55 |
| run-incumbent-replacement/RESULT.json | 1 / 1 | 0 | bd9a739416554ca8e525971aac2da84fcacf670b8a5fbb8a132598095753fd9c |

All 34 selected tests passed, with exact inventories, no timeout and null reporter errors. The incumbent's 28 unselected skips are outside this denominator. The four RESULTs bind sixteen raw outputs; all 27 frozen inputs and exact source diff were reproduced before this checkpoint. D's whole handback is CODEX-FD1-R2-PRODUCT-RUNTIME-HANDBACK-2026-10-02.md, 2579 bytes, SHA256 88af454e31436c9aaf013d607c9d3209afa41bd3e58f4f1d3f893a2d14a1a85d. Root separately verified those results and explicitly activated the 4353-byte local-checkpoint brief, SHA256 eec5d61bb0d43588422f1249fa7361715b92fecf45844624bbd34d1ba33b3621.

These are jsdom selections. Axe color-contrast remains incomplete; jsdom scrollTo diagnostics and the controlled route-error warning remain in raw outputs. Full cache/socket containment remains unconfirmed. Browser, assistive-technology, layout, color-contrast, full-web, queue, floor, CI, clone and landing acceptance remain separate. No canonical ledger/register/binding/gate is changed. All holds remain.

The exact checkpoint preserves 48 original evidence files and six frozen product files, plus this summary. Only three owned zero-byte capture locks and the exact untracked dependency symlink are removed; ignored tmp/cache and the link's target remain untouched. An initial preflight assertion incorrectly required run directories to contain only the five evidence files; the observed additional tmp directories are expressly preserved by the brief. That assertion stopped before any write, and no guard refusal occurred.
