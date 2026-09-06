# Records door — pull request #120, the evidence migration's second attempt

*Transcribed from the door's returned message on 2026-09-05. It was dispatched
with `../briefs/records-door-120-prompt.md`, made none of the work it reviewed,
ran read-only, and returned its report as a message rather than a file. Its
verdict closed the pull request unmerged. Both defects it found were in authored
navigation files, neither in the 156 the manifest pins, and both are cured in the
third attempt.*

---

**DO NOT LAND**

Two defects, both in authored navigation files, both un-cured, both the same class the previous door refused.

## D1 — `evidence/MANIFEST.md` declares a landed population that is not the landed population

It read *"Re-swept after staging, over the 161 files that actually land (the 156 evidence files plus the five `README.md` this migration wrote)."* **163 files actually land** — `git ls-tree -r --name-only HEAD -- evidence/ | wc -l` → 163. The two it omits are `MANIFEST.md` itself and `manifest.tsv`, which the *same file* names as landing in three other places. Three counts stood under that false label.

> My method reproduces its own numbers exactly on the population it measured, which is what calibrates the finding: **the arithmetic is right, the label is wrong.** This is a header declaring one population while the counts beneath are true of another, sitting in the one file that *is* the record of the founder's ruling-3 requirement that the hand grep every file before the landing. Worse, the banner gets it right and the manifest does not, so a reader who reconciles the two finds the manifest false. The manifest's own cure doctrine, two paragraphs later, is the fix it did not apply to itself — it correctly refuses to state the vault count over the 163 *"because this manifest is one of the 163 and describes this sweep: stating the count would change the count."* **The same author saw the trap for the vault count and walked into it for the sweep table.**

## D2 — `evidence/doors/README.md` misclassifies a records door as a code door

`head -1 evidence/doors/door-manifest-rows-report.md` → `# Records door — PR #113`; its second line reads *"read-only records door"*; the diff it checks is two records files and no code. It was filed under **code doors** in both the prose and the counted table, and simultaneously omitted from the records-doors row.

> The headline **14** is correct and `5+4+3+2` still sums to it, **which is exactly why this survives a reader who checks only the total — a headline count whose split is wrong.** Its name says `report` where every other records door says `records-door-`, and that is the whole reason it was misfiled.

## What it drove and found sound

The banner's every other figure, stripped wrap-safe and joined before matching: 163 / 156 / 7 with the seven identified by set difference; 14 door reports; 44 + 15 + 1 = 60 not landed and 216 − 60 = 156; `handoff-sections/` exactly redundant by sha256; the counting rule at 43 / 42 / 7 / 6; 3,176,619 bytes summed from the manifest; 692 → 855 tracked; the largest landing file at 79,292; `fix_plan.md` at 1,285,736 in the parent; the gzip estimate correctly hedged; the seven navigation files under the stated 80 KB bound with 986 bytes of headroom.

**Append-only proved structurally, not only from the diff**: the insertion is at line 19 rather than at end of file, so a prefix comparison fails; deleting the inserted block from the HEAD version reproduces the parent's sha256 byte for byte.

**No secret, key, token or real person-data**, swept over the 163 with the vendor-token, private-key, JWT, assignment-shaped-secret and connection-string patterns: nothing. **Zero telephone numbers of any shape.** Exactly one distinct e-mail string, the commit-trailer address, and exactly two IP addresses on one line of one capture, both disclosed in the manifest with their reasoning. Nothing of the founder's moved; the four hold-close lane names appear only as wall clauses and doors' attestations.

**The PII pin narrows and cannot be widened silently**, driven by runtime substitution over the module's nine named mutations — every one reds at least one pin leg, none survives, and a fourth row added to any of the three exemption tables reds the table-pinning test.

**The manifest tells the truth**: `shasum -c` over all 156 rows, 156 OK and 0 failed; every per-directory subtotal exact; the tracked-bytes-before figure exact to the byte.

## Its own errors, four, in its words

A mutation driver whose reset restored three tables but not one function, leaking into the next run's own reset check — *"my harness leaking, not the module"*; a captures population counted with a `grep -v '^README'` that silently excluded a second file, *"the same 'my own script is a claim' failure the ledger records"*; a GNU-only `grep` pattern that this host's `grep` refused on complexity; and a `grep -oc` combination that is not valid here and emitted seven shell errors.
