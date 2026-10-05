# ACT cached-image OS source R4 — independent door

2026-10-05. T2 source/operation review under the existing ACT R244 programme, off activation. N authored the successor; D independently checks it; root registers bounds and dispatches. R4 remains UNRUN.

## Frozen identity and verdict

READY for fresh preparation after root registers decoded caps and R4 applicability. Private source records are identified by basename only:

- SOURCE-INSPECTOR-R4.py: 22342 bytes / SHA256 0e17af10b79e880f39db3a93b41ccdc8f9b101f7cc8a82f55ec9770912f4422f.
- INVOCATION-R4.json: 13097 / 9e38ea52122310393186a7b3ceebf4d8d11b010675686d15e10bdafc9c01a7b2.
- 04-SOURCE-INSPECTION-R4.command: 610 / ed9bc96223b6eb308f0a127750116eff94945d859d9f256e7e2fa1b52c0a1fa1.
- SOURCE-R3-TO-R4.diff: 15383 / c7316c7aeadbfb2a65147da5689222cc955f6f4e49acd90a6d86da5eeab3fc34.
- STATIC-CHECKS-R4.json: 1489 / f171be4b6302b51de767a74803387c2db3adcb57a19dfc9507353dff4359b1ca.

The preserved R3 reader is 13834 / 089e5fb8f6d643d220857cb846815cf66cf7e06ddf7422e5cc32bf245b479e52. Original 00/01 native 0, R3 native 1 CONFIG_DIGEST_MISMATCH and 03 native 2 verified-index/no-traversal results remain unchanged. They establish neither OS nor executable/transport behavior.

## Actual review

Whole source, proposal and command were read at 8a404d. The fixed chain binds the exact captured image index, its sole exact linux/arm64 descriptor, selected manifest/config hashes and sizes, ordered fifteen compressed descriptors, and the original platform/RootFS/Entrypoint checks. No other platform or attestation is followed. Config fields outside the admitted platform/rootfs/entrypoint checks are not projected as facts.

Single-member gzip uses the pinned zlib supplier with wbits 31. Every compressed chunk is counted and hashed. Bounded decompression drains unconsumed input, accounts for every returned decoded byte before storage, and refuses framing/CRC/ISIZE errors, unused or trailing bytes, concatenation, incomplete EOF and nonempty tails. Complete compressed size/hash and decoded RootFS diffID joins precede tar interpretation. There is no permissive gzip fallback.

The admitted tarfile.next source (3117e8, lines 2817–2879) leaves layer.offset at the first terminating header. The additional terminator check requires aligned decoded length, at least two zero blocks from that offset and only zero remainder. Original fixed-path ancestor, whiteout, ambiguity, link, sparse and size rules remain. No archive extraction or payload execution is introduced.

A selected target/ancestor refusal can arise in an intermediate layer before complete overlay resolution. It establishes only that observed header, not the final filesystem target. No automatic link-follow, alternate path or new content admission follows. A successful SOURCE_FACT_ONLY would still be selected source evidence only.

Inert d8566e verified compilation without execution, the exact 2332-byte receipt code pin 1f553ce86e41a9533c146d882302844df1cdf690a6274946c4c5ef70b8d8a35a, actual final LF codepoint 10 and shell/code equality. Independent 9eea80 authenticated all five frozen pins, owner-private 0700/0600 custody, source preservation, exact shell argv/environment and seven prospective R4 output absences. Selected io, zlib and tarfile bytes match the inherited 299-supplier inventory. No imports, decompression, archive parsing, synthetic positive/negative execution or resource action occurred.

## Remaining qualification and limits

Proposed caps are 512 MiB per decoded pass and 2 GiB across all passes, including final selected-layer rereading. Existing 120-second observation, JSON 1 MiB and OS body 64 KiB limits remain. Root must complete their ordinary registration before fresh preparation. Chunk clock guards do not interrupt a native library call; memory bounds are decoded-carrier limits, not an exact process RSS claim.

Fresh exact source/runtime/299-supplier checks, retained archive and complete 00–03 custody joins, absent destinations and successfully saved/inspected command plus intent precede separate dispatch. Each actual terminal is preserved; unknown times remain null. No automatic retry, acquisition, forced cleanup, global process proof, provider action, package database, executable, transport or behavioral acceptance is granted.

No concrete source defect was found in this finite review. Root's registration/prelaunch/dispatch and actual result adjudication remain separate. This report changes no source and replays no prior stage.

Signed: D/Codex, different source/operation checker.
