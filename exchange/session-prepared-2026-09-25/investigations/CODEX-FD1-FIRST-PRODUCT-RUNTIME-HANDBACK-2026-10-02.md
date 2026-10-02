# FD1 frozen product — actual runtime handback

**34 selected tests executed: 27 passed, 7 failed.** All failures identify the same literal href mismatch. The frozen candidate has not earned acceptance.

The four authorized selections ran **once each, sequentially**, using the fixed Python interpreter, `-S`, frozen capture and unchanged native Vitest commands. All completed with **exit 1, correct inventory, no timeout and no reporter error**. No retries or source changes occurred.

| Selection | Passed | Failed | Capture elapsed |
|---|---:|---:|---:|
| production-mount | 0 | 1 | 1.624 s |
| production-error | 0 | 1 | 1.275 s |
| components | 27 | 4 | 1.490 s |
| incumbent-replacement | 0 | 1 | 1.225 s |

The incumbent’s **28 unselected skips** are outside the 34-test inventory.

## Concrete finding

The frozen witness requires:

```text
["tel:911", "tel:555-0199", "/emergency-help"]
```

The product renders:

```text
["tel:911", "tel:5550199", "/emergency-help"]
```

The exact assertion is `web/src/FrontDoor.fixture.tsx:105`. Product locations are `web/index.html:12` and `web/src/SafetyLine.tsx:29`.

Affected tests:

- Production mount: caller line 29.
- Production error: caller line 19.
- Three component ownership cases: caller line 13.
- Standalone default error: caller line 28.
- Incumbent replacement: callers `a11y.test.tsx:362` and `368`, producing two collected messages within one failed test.

This establishes a **literal product/witness contract mismatch**. It does not establish an observed telephone-routing failure. The mismatch requires a separately authorized maker correction or explicit contract adjudication; neither source was changed here.

**Correction to my source verdict:** the earlier READY review missed this exact literal mismatch. Its verified input identities remain valid, but it did not establish complete literal contract agreement.

## What actually executed

Production tests collect this mismatch softly, so their later branches executed:

- **PM:** actual main/StrictMode startup, permanent-node identity and focus checks, committed help navigation, console/not-found/report routing, ready-state modified-click controls, fulfillment-without-render control, supersession, native pending retry, rejection and teardown/late-callback controls. No additional assertion failure was reported.
- **PE:** actual controlled root-render failure and Stranded rendering, permanent protection, and native help/no-router-navigation control. No additional assertion failure was reported.
- **Components:** the 27 passing cases cover returned-true guidance and repeated completion focus, late-false protection, explicit-value discrimination, focused guidance retention, departed replies/client abort, once/zero deflection sealing, initial uncertainty and the StrictMode retired-false control.
- **Incumbent:** both named failure surfaces executed; both collected the same href mismatch.

PM recorded 20 closed fixture requests; PE and incumbent recorded empty request ledgers. Component fixture ledgers completed. PM reported axe **color-contrast incomplete**, explicitly not a pass. Retained diagnostics were ten jsdom `scrollTo` messages in PM, 31 in components, and the controlled route-match warning in PE.

## Evidence identities

All files below are under:

`/Users/deepankerseth/.codex/worktrees/ed40/Libration AI Platform/exchange/fd1-web-product-verification-2026-10-02/`

| Selection / file | Bytes | SHA256 |
|---|---:|---|
| production-mount / RESULT.json | 3,670 | `b75c948793cdbbee713c800f8beca7f84dcd18977a48c69513a9d6b3926dd285` |
| production-mount / invocation.json | 1,234 | `794c621da7c63d28cd66d753e522c24c5fa21be2a90b209a966bf4b857f0e903` |
| production-mount / stdout.log | 4,421 | `9daa492a4b3c231064bf75b0b10f978b10dd32598fbee31649a49509a2f96fe4` |
| production-mount / stderr.log | 1,417 | `d71784a3b8bdf5fba1715a530e9b76cf6a89e605d7278bca22c70f04ffed0a8f` |
| production-mount / vitest.json | 2,435 | `37f7b4a735ce583651af9a7d678492b2abe20cc68e1f18c8090d9667a98d1d4e` |
| production-error / RESULT.json | 2,789 | `d0cf80e785efd9577474ef69be5f87fdad042b1baabf5c5928f9a297a0db446d` |
| production-error / invocation.json | 1,234 | `15fd4c3738b0edb029b823d17ad61fb3e99f5652c05c0ea994306121552852df` |
| production-error / stdout.log | 797 | `3d43753cb82cfb674db1fdd94e376e50cbc9fe08a8fba65d06fe7693c2a91369` |
| production-error / stderr.log | 1,126 | `d759864172b96f4d2656b2f12e352fb7c5abbd180dd83582dc41a9650920e4e5` |
| production-error / vitest.json | 1,582 | `a8aea54a68ddb5ae472debe118f6cc6d8832a22f0c2d51286920a5785ddbfff0` |
| components / RESULT.json | 19,058 | `74e012592ae37618a9fab2c6471093ffc3c8dc8de935698cea09a6a82c47556b` |
| components / invocation.json | 1,200 | `40ecc9eae10ca3a1765fba037c43ba6c75da67af32ef03deac0c1dc30d6128b5` |
| components / stdout.log | 18,327 | `28ec8b358b475ad61b4dca23accc286d43a99b628177bea56cfe9980e23af768` |
| components / stderr.log | 3,334 | `684d33feda440e8b39689ffae3d147f9eb576fd7f09c6feef9028a94d8b6e46c` |
| components / vitest.json | 11,423 | `250b53f3dd0932ac3e04363ec374cd26941977b55edca9d29a76a37b268862fc` |
| incumbent-replacement / RESULT.json | 13,707 | `62e1a240f241bc8492641d872e9e3be158fdf05f5aee3810aa4a6806b4ca881a` |
| incumbent-replacement / invocation.json | 1,333 | `b008f2274ed1758fb948648f80608a27505d803b12b33d04cf51297ce5eab9fe` |
| incumbent-replacement / stdout.log | 4,573 | `e38c9f26e8ace6c7bbbf043bda8ecbc1007f9f3de1f0aacfdbb1e3de1df43cf9` |
| incumbent-replacement / stderr.log | 1,909 | `74bf3f538b02039ae6a3ec77b7a4ec3225b00e2d7e94fad01782a5420cfbbd18` |
| incumbent-replacement / vitest.json | 10,679 | `a24bed45bc06e6f5bd8de9b127700ee12ab4fb056599715964c9b55273610f14` |

## Preservation and limits

Post-run checks found **zero mismatches across all 27 frozen inputs**. HEAD remains `0fcd9c76b3089f2af98f404f7aeb41b1280fc66f`; the index is empty; the cache link is unchanged. The actual product diff still hashes to `632da3d7509f582e79c41cdac01fbe85f79a587447864fffe0c0550b7ec994db`. Original baseline evidence remains unchanged.

All four captures returned after waiting for their child completion; no timeout kill occurred. This provides no global process/socket audit, browser/layout/assistive-technology proof, complete cache attestation, queue/floor acceptance or full oracle/CI/landing result.

Only capture-owned fresh outputs were created. **No edit, install, retry, commit, push or merge occurred. Runtime slot released; stopped for root preservation and adjudication. All holds remain.**