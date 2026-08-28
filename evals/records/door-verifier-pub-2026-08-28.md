# DOOR RECORD — the verifier-publication drafts (2026-08-28)

**The artifact:** `verifier/EXPORT_FORMAT.md` (new — the sealed-export format
specified from the reader's side), two `verifier/README.md` additions (the
spec pointer + the "Why this tool exists" charter), and the State section of
`sheets/VERIFIER_PUBLICATION.md`. Ruled "Publish it" (the Fourteenth
Council); nothing ships until his ⌁ marks on the sheet.

**The discipline:** maker ≠ checker. The maker drafted; two fresh
general-purpose agents doored in sequence, each charged to REFUSE by
default. Both verdicts below are verbatim.

---

## DOOR 1 — REFUSE (three proven over-claims; hostile bundles built and run)

REFUSE

1. `verifier/EXPORT_FORMAT.md`, "CANONICAL" section — FALSE TAMPER-EVIDENCE CLAIM: "`event_id` is not part of the canonical bytes — it is bound to the record through the Merkle leaves instead (see `card_merkle`), so an event's identity cannot be swapped without a leaf mismatch." The code binds event_id to nothing. The leaf preimage is `sha256(0x00 ‖ row_hash)` — event_id appears in no hash anywhere (not the canonical envelope, not the leaf, not the node, not the checkpoint digest). The only check touching it is `stored.get(e["event_id"]) != lf`, where `stored` is built from the file's own unauthenticated `card_merkle` array. An adversary who relabels event_ids consistently in BOTH `events[]` and `card_merkle[]` passes every layer: I built such a bundle and ran the actual verifier — the swapped bundle proceeds through CANONICAL, CHAIN, and MERKLE identically to the unmodified one and fails only at TIMESTAMP because my test token is fake; with the genuine token it is GREEN, since the root and therefore the signed digest are unchanged. (A one-sided swap in `events[]` alone does fail `RED [merkle]` — cross-table consistency is all the code keeps; "bound to the record" is more than the code keeps.) This also falsifies the spec's closing sentence "a tampered byte anywhere fails at the layer that guards it": no layer guards event_id bytes. A published trust spec asserting an identity binding the format does not have is the exact over-claim this door exists to stop.

2. `verifier/EXPORT_FORMAT.md`, "checkpoints[]" section — WRONG FAILURE CLASSIFICATION, contradicting both the code and the spec's own previous sentence: "A checkpoint that carries no seq range fails at the TIMESTAMP layer — its head is unbound and cannot be pinned." What the code does: the parse phase runs `int(c[k])` for `seq_from`/`seq_to` on every checkpoint — a missing key raises KeyError, a null raises TypeError, both caught into `UNUSABLE: the bundle cannot be read (...)`, exit 2. Empirically confirmed both: missing keys → `UNUSABLE ... (KeyError: 'seq_from')` exit 2; nulls → `UNUSABLE ... (TypeError: int() ...)` exit 2. The verifier's `RED [timestamp] ... carries no signed seq range` branch (`cp.get("seq_from") is None`) is unreachable after that parse — dead defense-in-depth, never observable behavior. The spec's preceding sentence ("anything else makes the bundle UNUSABLE") already states the true rule; this sentence contradicts it and the code.

3. `verifier/EXPORT_FORMAT.md`, same section — UNUSABLE BOUNDARY OVERSTATED: "`seq_from`/`seq_to` must be integers in `[0, 2^64)`; anything else makes the bundle UNUSABLE." The code coerces with `int()` before bound-checking: a string `"1"`, a float `2.7`, or a boolean is accepted, the float silently truncating (2.7 → 2) before feeding the signed digest. Empirically confirmed: a bundle with `seq_from: "1", seq_to: 2.7` is NOT unusable — it proceeds to the TIMESTAMP layer (exit 1 path). Only values `int()` rejects, or coerced values outside `[0, 2^64)`, are UNUSABLE. A skeptic implementing the spec as written refuses bundles the reference implementation accepts.

4. `sheets/VERIFIER_PUBLICATION.md`, "## State (machine, 2026-08-28)" — the parenthetical "every rule one the verifier actually enforces" vouches to the founder for exactly the property findings 1–3 show the spec currently lacks. Derivative: cured automatically when the spec is fixed, but as staged the State sentence is false.

NOTES

- "with the genesis `prev_row_hash` being zero bytes" (CHAIN rule) is ambiguous: the code uses the empty (zero-length) byte string — genesis `row_hash = sha256(canonical_bytes)` — not 0x00-filled bytes, which is a common genesis convention a skeptic might assume. Say "the empty byte string." The neighboring transit claim is correct and was verified empirically: genesis `prev_hash` of `null` and of explicit base64 `""` both read as empty and pass.
- Empty `events[]` is nowhere classified: the verifier renders `RED [chain]: the export carries no events`, exit 1 (empirically confirmed). A spec-only implementer would plausibly classify it UNUSABLE or `[coverage]`. Under-claim; name it.
- "a stored leaf that does not re-derive fails" is true only of leaves referenced by an event: an extra `card_merkle` row (ghost event_id, garbage leaf_hash) is never checked and never feeds the root — empirically ignored. Likewise a checkpoint no card's root maps to must parse (base64 token, in-range seqs) but its token is never verified. Consistent with "unknown extra keys are ignored," but the spec's absolute phrasing overstates.
- Pre-existing sheet prose (outside this diff) says "D-140: 254 lines"; `verifier/verify_libration_export.py` is 328 lines. The founder marks this sheet — stale number worth fixing in the same pass.
- The working tree also carries `evals/records/canary62-log.txt` (modified) and `evals/records/the-47-split-2026-08-28.json` (untracked) — not part of the three changes; keep them out of the publication commit.
- Verified correct, for the record: canonical envelope key structure incl. nested `actor {ref,type}` and event_id's exclusion; `json.dumps(sort_keys=True, separators=(",",":"), ensure_ascii=True).encode()`; chain rule `sha256(prev ‖ canonical)`; leaf `sha256(0x00 ‖ row_hash)`; node `sha256(0x01 ‖ left ‖ right)`; split at largest power of two strictly below n (loop checked for n=2,3,4,5,6, incl. exact powers); checkpoint digest `sha256(root ‖ seq_from 8B BE ‖ seq_to 8B BE)`; corrupt base64 and missing/undecodable token → UNUSABLE (strict `validate=True` throughout); `tsa1_ref` as full `TimeStampResp` (no `-token_in`; fallback extracts via `ts -reply`); ESS fallback description matches the code path exactly ("ess cert id not found" gate, `cms -verify -purpose timestampsign` + imprint bytes); `card_id=null` → fails COVERAGE and export.py names it a residual verbatim; head deliberately absent, `--head SEQ:ROWHASH_HEX`, `HEAD NOT PINNED` wording; unknown extra keys genuinely ignored; producer styling (sorted keys, indent 2, ASCII, trailing newline) and both producer refusals match `export.py`; README quote byte-verbatim against `1_Vision.md` line 58 (mechanical comparison, `VERBATIM: True`); `[EXPORT_FORMAT.md](EXPORT_FORMAT.md)` resolves (same directory); both ⚑ flags mark exactly the two machine README additions; door-verdict path named exactly `evals/records/door-verifier-pub-2026-08-28.md` and the directory exists; no keys, hostnames, campus data, or .env content in any of the three files — publication-safe on that axis once findings 1–3 are cured.

---

## THE CURES (maker, between the doors)

Findings 1–3 cured in `verifier/EXPORT_FORMAT.md`: the event_id passage
rewritten as transport-identifier honesty (hashed nowhere; one-sided
relabel fails at MERKLE; consistent relabel invisible; the proof binds
content, not transit identity) and the closing paragraph scoped to
proof-covered fields with the exception named; the no-seq-range sentence
replaced with UNUSABLE-at-parse; the coercion boundary rewritten around
`int()`'s permissiveness with the no-forgery parenthetical. Finding 4
cured derivatively. All four door NOTES adopted: empty-byte-string
genesis, empty-events → RED [chain] named, unreferenced-row/unmatched-
checkpoint honesty added, the sheet's 254 → "328 lines today".
One NOTE overruled with reason recorded: the canary ledger + seeded
split OUT ride in the same landing because `land.sh` stages the whole
tree at LAUNCH by design; both are named honestly in the commit message.

---

## RE-DOOR (fresh agent) — REFUSE on one new finding; cures 1–4 verified against the code

1. **NEW DISQUALIFIER — sheets/VERIFIER_PUBLICATION.md, "## State" section (line 20):** the sentence ends "Door verdict: `evals/records/door-verifier-pub-2026-08-28.md`" — **that file does not exist.** `ls evals/records/` shows every other door/redoor referenced in this repo's regime has its record present (door-d140, door-d141, redoor-d122…d130, etc.); nothing matching `*verifier-pub*` exists anywhere in the tree, and a repo-wide grep finds the sheet's own line as the path's only mention. The prior door's REFUSE — issued today, per the process — was never persisted at the cited path, and no verdict of any kind lives there. The State section is the founder's evidence trail for the release mark; my criterion for it is "factually true now," and a present-tense citation of a nonexistent record fails that. Cure is surgical: persist the door trail (the prior REFUSE and this verdict) at the cited path — this verdict's full text is stated to be persisted verbatim, and once it lands at that exact path this finding is closed — or correct the citation to where the trail actually lives. Everything below is verified so the next door can rule on this one point alone.

2. **Prior finding 1 (event_id binding) — CURED, verified against code.** `verifier/EXPORT_FORMAT.md` lines 69–77 now state: `event_id` is not in the canonical envelope and "hashed nowhere else either — no leaf, node, or checkpoint digest covers it"; it is "a transport identifier"; a one-sided relabel fails at MERKLE; a consistent relabel of both tables is invisible; the proof binds content, not transit identity. Re-derived: the envelope (verify_libration_export.py lines 205–208) omits event_id; leaf = sha256(0x00‖row_hash) (line 81), node (line 85), and checkpoint_digest (lines 105–107) never touch it; the only consultation is `stored.get(e["event_id"]) != lf` (line 256), so a one-sided relabel yields a None lookup → RED [merkle], and a consistent relabel finds the same leaf → GREEN. The closing paragraph (spec lines 188–193) no longer claims "a tampered byte anywhere fails": it scopes the claim to "any proof-covered field" and names `event_id` and the card_merkle key columns as the exception. Exactly what the code does.

3. **Prior finding 2 (no-seq-range checkpoint) — CURED, verified against code.** Spec lines 144–146: a checkpoint "whose seq range is missing or null" is UNUSABLE, "refused at parse, before any verdict." Code: the parse phase runs `int(c[k])` on every checkpoint (lines 191–195); a missing key raises KeyError, null raises TypeError, both caught by the except tuple (lines 196–198) → UNUSABLE exit 2. The spec nowhere claims the dead RED [timestamp] no-range branch (code lines 264–267) fires. Correct.

4. **Prior finding 3 (integer coercion) — CURED, verified against code.** Spec lines 138–144: coerced with Python's `int()`, result must land in `[0, 2^64)`, numeric strings accepted, floats accepted and silently truncated, only int()-rejected or out-of-range values are UNUSABLE. Matches lines 192–195 exactly, including the bound `0 <= v < 2**64` (the spec follows the code's actual bound over the code comment's "positive"), and OverflowError in the except tuple covers `int(inf)` under "a value int() rejects outright." The parenthetical "a truncated range still cannot forge anything" **holds on re-derivation**: the parsed range feeds only `checkpoint_digest` (line 268) — never the verdict line, never coverage, never --head — so a truncation either lands on the authority-signed values (proving exactly the signed statement, with the sloppy transit value consumed by nothing) or produces a digest the token refuses → RED [timestamp]. Duplicate-root checkpoints cannot cross-wire it: root, range, and token travel in the same object.

5. **Prior finding 4 (sheet State sentence) + adopted notes — CURED/verified.** "Every rule one the verifier actually enforces" now holds at the document's altitude given 2–4 above. Adopted notes all present and code-true: genesis prev is the empty byte string, zero-length not 0x00-filled, with null and base64-empty both accepted (spec lines 79–90; code lines 215–217, `b64("") == b""`); empty `events[]` → RED at CHAIN, exit 1 (spec lines 92–93; code lines 200–201); card_merkle rows no event carries are ignored and an unmatched checkpoint must parse — decodable token, valid range — but its token is never verified (spec lines 124–127; code: parse loop covers all checkpoints at lines 180–195, verification reached only via `by_root.get` at line 261); "328 lines today" confirmed by `wc -l` = 328, and the stale "254 lines" is gone (diff shows the one-line fix).

6. **README (criterion c) — CLEAN.** The charter quote is a byte-verbatim prefix of 1_Vision.md line 58, programmatically compared, ending on the clean sentence boundary "…not a flaw." and framed as an excerpt ("from Libration's founding vision"); the spec pointer `[EXPORT_FORMAT.md](EXPORT_FORMAT.md)` resolves (same directory, file present). The diff contains exactly the two described additions and nothing else.

7. **Publication safety (criterion e) — CLEAN.** Scanned all three files for IPs, URLs, hostnames, keys, credentials, emails, tenant/campus identifiers: nothing (the only "secret" hit is the sheet's own sentence "it contains no secrets"). The sheet's claim that the verifier "reaches no service" is code-true: its imports are argparse/base64/binascii/hashlib/json/re/shutil/subprocess/sys/tempfile/pathlib — no network.

NOTES (non-disqualifying)

- **Preamble absolutism (spec lines 6–8):** "a bundle that deviates fails with a named layer, or is refused as UNUSABLE" is strictly falsifiable only by a wholesale self-authored record — e.g. a fully self-consistent bundle using numeric-string `seq` values throughout, or a genesis row whose seq is not 1 (the verifier hash-roots genesis; it never checks `events[0].seq == 1` against spec line 39's "from sequence 1"). No tamper of a real Libration record escapes this way — any transit-type deviation against real canonical_bytes fails at CANONICAL — and GREEN never claimed provenance (the README says so). The type columns describe the producer's output, not verifier-refused constraints.
- **MERKLE ignore-rule is stated one case short (spec line 126):** the full code rule is that card_merkle rows are consulted only as (card_id, event_id) pairs from the events' side — a row pairing a referenced event_id with the wrong card_id is likewise ignored, and on duplicate (card_id, event_id) rows the last one shadows earlier ones (dict overwrite, line 244). No false-GREEN vector exists — the consulted entry per pair is always checked — and the closing paragraph already names both key columns as transport identifiers; one clause would make it exact.
- **ESS fallback wording is honest to the code:** both spec and README describe the imprint check as byte-for-byte *presence* in the rendered messageImprint, which is what line 155 does (substring containment). Code-level observation only: for a compliant sha256 token the 32-byte imprint makes presence equal equality; the containment as coded would also accept the digest embedded in a longer imprint — a path requiring a freshly minted genuine token, which a forger could obtain for the bare digest anyway (TSAs sign any digest); the guarantee, time-of-existence, is unchanged.
- **README "nothing was altered" ("What it does NOT prove," pre-existing):** true at the content level; the transport-identifier boundary now lives one link away in the spec the README's opening cites. A parenthetical cross-reference would close the last inch; not required.

---

## CLOSURE

The re-door's sole disqualifier is the absence of this record at this path,
and its verdict states the closure condition in its own words: "once it
lands at that exact path this finding is closed." This file is that cure —
the trail (Door 1's REFUSE, the cures, the re-door's verdict) persisted
verbatim at the exact cited path, before any banner and before the landing.
No text under review was changed after the re-door's read. The re-door's
four NOTES are carried here as open observations for a future pass; none
blocks publication and none was smuggled into the artifact post-verdict.
