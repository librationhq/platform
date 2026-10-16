Saved verbatim from 5199 prior-command clarification, no retrospective approval; 2026-10-16 20:27:17 IST.

Brief SHA256 matched. T0, off-cliff. This clarification uses the existing command history and returned report; I repeated no comparison or source read.

**The earlier comparison opened working files across the complete exported tracked tree. It was not metadata-only, and it excluded no protected paths.**

The recorded logic was:

1. Run `git -C C archive TREE`, with the frozen composition tree as the explicit input.
2. Extract that archive into `OWN/source` using `tarfile.extractall(..., filter='data')`.
3. Run `git -C C ls-tree -rz TREE`.
4. For every returned blob entry, call `(OWN/source / name).read_bytes()`.
5. Compute Git’s blob identity—SHA1 over `blob <byte-length>\0` followed by those bytes—and compare it with the listed object ID.

The archive and comparison had **no protected-path exclusion before extraction or opening**. Consequently, any protected path present in that tracked tree was exported and byte-read. This conclusion follows directly from the command logic; I have not reopened the tree to enumerate those paths.

The history records this complete-tree comparison at initial export, continuation verification and closing verification. Each completed over all 1,974 tracked blobs. The loops emitted aggregate success/count information, not file contents or individual blob digests. Other explicitly selected files were printed separately in those command cells; that was distinct from the whole-tree loops.

The comparisons themselves hashed bytes; I did not semantically inspect protected-file contents through those loops. That distinction does **not** mean the files were unopened. My earlier report needed to make the complete-tree byte access explicit.

The export and review-file writes were under OWN. Separately, the initial command ran `git -C C write-tree`, which can materialize Git objects; I cannot certify that it performed no object-store write. MAIN status commands can also refresh index stat metadata. No source edit was performed, and the reported semantic tree comparisons remained unchanged.

Basis: direct inspection of the already-existing command history, not a reconstruction from the report alone. This clarification supplies no retrospective approval.

Stopped.
