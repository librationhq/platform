# ACT cached-image OS source R4 — preparation only

T2 ordinary source qualification; off activation. N is the source maker. D/root independently check the frozen source and literal, then root owns any separate dispatch and actual result judgment. This record supplies no OS, executable, transport or ACT behavioral acceptance.

## Actual cause and permitted source facts

Original R3 stopped at CONFIG_DIGEST_MISMATCH before config decode, layer processing or OS selection. The once-only diagnostic exited 2 with UNRESOLVED_VERIFIED_IMAGE_INDEX_NO_TRAVERSAL. Root accepted that identity-only outcome: the captured ACT image identity sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a names a verified OCI index of 1609 bytes, not the config. Its sole observed linux/arm64 descriptor names manifest sha256:46481fb03d04f9160a2373d305f769eb34040fc866e7bd74b8f5b84a50cc2952, 3149 bytes. The legacy-selected config is 11270 bytes, sha256:47231bed2c870708cfdc3a6961fbe16ec9d830eb1850772f6c0de72143ee9e9b. Original sources, diagnostic and failed evidence remain intact.

Root separately admitted a source-only read of that exact manifest and selected archive headers. Complete archive hash/custody checks preceded reads (97e825/5eb87e); the exact manifest config descriptor matches the retained config hash and size. All fifteen legacy layer references match the ordered OCI compressed blobs. Every layer descriptor declares application/vnd.oci.image.layer.v1.tar+gzip, and each selected outer header is regular, nonsparse and the declared size. No compressed layer payload was decoded or OS body read. These facts expose a second R3 assumption: saved compressed bytes cannot simply be treated as the uncompressed RootFS diffIDs or opened directly as uncompressed tar. No corruption is inferred. R4-SOURCE-COMPATIBILITY.json preserves this observation (2109 bytes, SHA256 3562dec9475a94045b841906ad3091bbfd3915b055a333405e4a1895e70368cd).

## Coherent frozen correction

R4 binds fixed archive index.json to the exact captured index, its unique exact arm64 descriptor, the concrete manifest and config descriptor/hash/size. Other platforms and attestations are not followed. The original config platform, ordered fifteen RootFS identities and entrypoint checks remain necessary; Config.Env and history are not interpreted or projected.

Each layer must satisfy its compressed manifest hash and size. Bounded cached zlib decompression uses wbits=31 for one gzip member, requiring complete framing, CRC/ISIZE, EOF and no concatenated member, padding or trailing bytes. Its full decoded hash must equal the selected uncompressed RootFS diffID before tar interpretation. There is no gzip.GzipFile permissive concatenation road, compression fallback, extraction or new controller. The in-memory decoded carrier retains the original fixed-path overlay, ancestor, whiteout, sparse/link refusal and selected OS size rules, with an additional complete zero tar terminator check. All fifteen layer joins precede an OS result.

Proposed applicability is 120 seconds for the one native reader, 1 MiB per JSON object, 64 KiB for selected OS bytes, 512 MiB per decoded pass and 2 GiB across all passes including the final target-layer reread. Root must register the decoded caps before dispatch. A single decoded layer is retained in memory at a time; Python/header overhead is not an asserted exact RSS cap. Clock checks occur between bounded chunks and cannot interrupt an in-progress native library call. Original-handle observation/quarantine remains; no forced kill, automatic retry or new resource query.

Positive source reasoning requires the full authenticated chain, validated compressed and decoded identities and complete original overlay/path checks. Missing or ambiguous descriptors; wrong hashes, sizes, platform or media type; gzip corruption, truncation, concatenation or trailing bytes; decoded/time overruns; malformed tar termination; and original selected-path refusals stop honestly. These are reviewed source conditions, not executed positive/negative tests.

## Frozen identity and verification

Exclusive owner-private save/readback 9412f1 exited 0. The full declared inverse reproduces original R3 bytes. AST parse, compile-only and shell argv/environment round-trip passed; the inspector itself was not imported or executed.

- SOURCE-INSPECTOR-R4.py: 22342 bytes, SHA256 0e17af10b79e880f39db3a93b41ccdc8f9b101f7cc8a82f55ec9770912f4422f.
- INVOCATION-R4.json: 13097 bytes, SHA256 9e38ea52122310393186a7b3ceebf4d8d11b010675686d15e10bdafc9c01a7b2.
- 04-SOURCE-INSPECTION-R4.command: 610 bytes, SHA256 ed9bc96223b6eb308f0a127750116eff94945d859d9f256e7e2fa1b52c0a1fa1.
- STATIC-CHECKS-R4.json: 1489 bytes, SHA256 f171be4b6302b51de767a74803387c2db3adcb57a19dfc9507353dff4359b1ca.
- SOURCE-R3-TO-R4.diff: 15383 bytes, SHA256 c7316c7aeadbfb2a65147da5689222cc955f6f4e49acd90a6d86da5eeab3fc34.

The fixed interpreter and existing 299 supplier pins are reused. Selected io, zlib and tarfile bytes matched their admitted pins at 68cc62. Cached gzip source was read to understand its permissive road; it is not imported by R4. A read-only assumed io cache basename was absent (ba8e4c); no scan, fallback or mutation followed. The earlier incorrect archive metadata basename likewise remains recorded; the actual named receipt was subsequently verified. No claim depends on either absent file.

## Next boundary

D/root must review complete source, command, supplier use and proposed caps, then inspect a fresh exclusive intent and original input/capture custody before any once-only reader dispatch. Existing per-command native receipt mechanics remain unchanged except the new capture stem. No image inspect/save/diagnostic repeats, package database, executable, network, provider, acquisition or relay step is armed. RET's different-image facts do not transfer. A later OS fact may nominate a separately qualified source path; it cannot prove byte/EOF/exit semantics or host reachability.
