# STORE synthetic ledger fixture — exact JSON row correction

Witness author/repair maker: law07_current_r3_result_review_oct8. T2 fictional-only ordinary witness repair/local checkpoint under Q84/R284, explicitly assigned by root after independent actual-result diagnosis. I cannot accept my own witness or this repair. Product/helper author is store_normal_delivery_owner_oct8; independent correction checker is store_r5_independent_review_oct8. Root holds fresh operation and final result acceptance.

## Original adverse attempt retained

Original source aeafa0ce79782fc13fcbe83e66ed1dcd855dd99d/tree de70a29889c31746142b0bd5a8513939a4d6bf6c; witness60407/81d4ea7609f6c192457ad251ad246986a3acc069bdfa71f9abc7e2d029e57809. Exact original private COMMAND133345/c38c68ad285996c58c0dea22fd87261b0e55af746160b6da5026a0a76503738a; literal559/21e0c4aa0d6981969e84611c16dfd42834ea29f43fc09845ec1a20e5c8267e90. Root's sole launchf58951/session44254 and sole empty original pollc29518 ended exit1. Root/checker metadata: stdout0/emptySHA; stderr50081/56ae19b5dabed734a43ee218ee5336185fb7b0976e5562c27c59ce679cc2b6ec; actual TOOL-RECEIPT4490/91ebb9b34fc8181012cdeb726f833d05131d4f46afce992a5886504e953a2303. I did not read any raw private capture or reconstruct its request/return.

Independent STORE-PURE43-RESULT-INDEPENDENT-REVIEW.r1.md11601/d6f0ac6c1443b8496bd7d23163c5faf20daad452754d07347519459f2a960345 was authenticated/read completely in0d43ef. It reports43 collected outer methods,36 assertion failures across9 methods, zero errors/skips, and7.090 unittest seconds. This is actual failed evidence, never native/whole-shard timing. No repaired or native success follows. The34 ok entries are limited actual evidence, not34 accepted STORE capabilities.

## Exact source cause and correction

_structural_result line205 used list(ledger.items()), yielding tuple pair rows in the synthetic payload. _model_envelope retained the pre-JSON payload at139 while serialization encoded those tuples as JSON arrays. The product's unchanged saved-byte predicate json.loads(result_bytes)==payload correctly refused PERSISTENCE before the intended downstream checks. The real dispatcher sets payload=json.loads(result_bytes) at639 and returns that decoded object at686. The witness fixture must use the same JSON-native representation.

Only the single synthetic construction changes:

    list(ledger.items())

becomes:

    [[version, digest] for version, digest in ledger.items()]

Versions, digests and insertion order are preserved. The successor witness is60444/SHA256ce700a92c33f6df20d957bb15f9335181d820a4cdb3622d26beaa6ce78179c31. The exact inverse substitution reproduces all60407 original bytes. Inert AST comparison proves all43 method bodies/assertions and the56 original selector vector unchanged. No general payload normalization or changed expectation is introduced. Product/helper/controller/caller/data/constructor/catalogue/15-comparison meanings are unchanged; helper42574/a46935b8 remains byte-equal. Original source and T proposals remain in their original Git/evidence history.

Every downstream code-expectation failure previously hit the earlier PERSISTENCE guard; those contexts earn no intended refusal discrimination. In particular the two ok inner-capture methods (five missing/changed rows and three digest/duplicate/sequence contexts) were also masked and earn no intended inner-capture credit. Preserved standalone diagnostic/cadence/finalizer observations do not replace full43 acceptance. Setup/errors/not-found never earn product failure credit. The designated dropped postcapture in-memory row assertion and original private capture meaning remain unchanged.

## Actual repair scope and checkpoint limit

The write operation rechecks expected HEAD, source/helper pins, owned nonsymlink parents, absent record and empty index; it replaces only the reviewed source expression and exclusively creates this0600 regular single-link record, fsyncs/fullreads both, and verifies complete inverse/AST preservation. Exactly two paths belong to the authorized local checkpoint: packages/spine/tests/test_notification_activation_store_support.py and this JSON-LEDGER-FIXTURE-CORRECTION.r1.md. Root transfers Git ownership only for this two-path normal commit, with generic Codex Agent attribution and truthful witness authorship/Q84-R284 basis. No stage-all, hook/config change, unrelated untracked gate file or publication is authorized. The commit/tree/parent must be checked by the different checker/root before any fresh run; this record invents no future commit hash.

Successor controls remain UNRUN. No candidate import/test/helper/process, DB/container/native resource, acquisition/network, private-source/capture export, catalogue install, sealed/gate/workflow edit or automatic retry occurred. A new exact source/runtime/command/capture qualification and explicit root once-only dispatch are required. Full43 zero-failure/error/skip result and independent review remain owed; native56/fault/restoration, separate affected15, Linux/whole-shard deadline, live catalogue, gates/main/landing/publication remain separate.

IN_PROGRESS / Runtime UNRUN / Publication HOLD. This record is ordinary repair provenance, not independent acceptance.
