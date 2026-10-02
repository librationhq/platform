# QG-1 independent ordinary-record review

**Verdict: record geometry, preservation and evidence bindings pass static review. One finite P2 authority-attribution correction remains. This is not full-unit, runtime or landing acceptance.**

I reviewed B’s exact commit **`438f7f13c766b9c214bfa8f14881817ae1b16a06`**, whose parent is **`9af00f68464b22a6a066f31b8e5426199b9acdbc`**. The worktree was clean at the final check, with the local branch one commit ahead of its tracking ref. No fetch or remote-state assertion occurred.

The complete controlling brief matched **9,681 bytes**, SHA256 `d61f624aeb429a0a30dcf7bea75164d73268fbc4e1525a725107467304240214`. B’s whole handback matched **4,972 bytes**, SHA256 `85b73641fd301a40568879013356337e076a507449dd46d8d812d8f8a5990897`.

No source-review repeat, execution, import, mutation or file write occurred.

## 1. Finding

### P2 — entry32 omits the indispensable R234 authorization

At **`exchange/CHECKER_CHANGES.md:705`**, the new Basis says:

> founder232/233 and PR271/272 authorize ordinary records.

That attribution omits **R234**, which explicitly authorized the delegated canon write after the earlier automatic approval rejection.

The actual commit is authorized: its `Landing-Basis` includes R234, and `exchange/qg1-records-2026-10-02/MAKER.md:36–57` preserves the refusal, subsequent founder answer and newly authorized retry. The defect is confined to entry32’s attribution.

A reader relying on that entry alone could mistake the earlier basis for sufficient delegated canon authority. An append-only clarification should identify R234 as the exact write/commit grant while retaining the earlier refusal. Root has agreed to bundle this correction with the next finite cure and refresh its evidence bindings.

## 2. Verified invariants

The actual commit changes exactly **nine allowed files: 685 insertions and three deletions**. I read every authored hunk, the complete evidence map, JSON manifest and candidate maker record.

- `ARCHITECTURE.md`, `CHECKER_CHANGES.md` and the ID register preserve their complete parent prefixes.
- Every previous ledger row, state and prose byte is preserved. The only replacements are the three expressly allotted derived count cells.
- Exactly one **RED `J-QG-1`** row and one matching ID were added.
- There are **213 unique rows and 213 unique IDs**, in identical order.
- The first212 LF-joined/no-final-LF digest remains:

```text
d32f7bb4d2efb0062f62e213ef049fc209bc3b00779599c5311bb213d2801ed4
```

Independent inert arithmetic matches both Counts and the JSON manifest:

- Classes: loop16, ac72, journey26, integration19, refusal63, scope17.
- States: GREEN59, AMBER60, RED64, WAITS-FOUNDER12, SCOPE-PHASE-2 12, SCOPE-PHASE-4 2, SCOPE-PHASE-5 3, SUPERSEDED1.

The inherited SUPERSEDED arrow is normalized for counting; its row remains unchanged. These counts do not accept inherited GREEN claims or substitute for the unrun product checker.

Both complete imported prefixes match C commit `69a91476789f517a95165dcb28f51f0280577e85` exactly:

| Prefix | Bytes | SHA256 |
|---|---:|---|
| `exchange/PROVISIONAL_SETTINGS.md` | 32,626 | `83e5cb83ccfb96ee8c3eef0e08681e2a7612f395f281394833db645c614d1323` |
| `exchange/WORDS-TO-SEAT-2026-10-01.md` | 14,083 | `329ff3cb0b367a72623397b23c7889cff09e82055bbc3794c930336b6f87a01d` |

PS-88/89 remain **UNMEASURED**, registered after the historical runs, without duplicate registration or retroactive adequacy claims. Word seating remains UNKNOWN; DRAFT status and existing wording are preserved.

## 3. Evidence accuracy and scope

All listed source/witness hashes and historical evidence sizes/hashes match committed bytes and remain unchanged from `9af`. The binding manifest’s Git blob is unchanged; I did not reopen its contents.

The [evidence map](</Users/deepankerseth/.codex/worktrees/qg1-session-guard/Libration AI Platform/evidence/doors/qg-1/ORDINARY-RECORDS.md>) correctly preserves:

- Historical maker85 Python methods and corrected76 browser passes.
- The initial75-pass/one-failure UI capture and its earlier shell digest.
- Independent final red UI76 =18 failures +58 controls.
- Final census21 =10 failures +11 controls, distinguished from the earlier20-test capture.
- Stale JourneyOne/JourneyThree bindings and the separate binding error.
- The outer-wrapper/private-rail coverage limit.
- Historical resource observations without current Docker or volume-absence claims.

The records preserve map-generation, complete E* membership, sabotage/restoration, bypass, design/private-rail composition, physical binding, full oracle/CI/shard timing, clone and final landing-checker debts. They invent no signature, seating, floor, GREEN promotion or full acceptance.

The earlier inherited malformed-cookie source finding remains open and separate. This records commit neither changes nor cures it.

## 4. Exact artifact identities

All nine sizes and SHA256 values match B’s manifest and external handback:

| Path | Bytes | SHA256 |
|---|---:|---|
| `ARCHITECTURE.md` | 162,060 | `08cc58983be5017b6ac20c1d43bf9d03484328a6a2213db7a7cf26d0b74d46ed` |
| `exchange/CAPABILITY_LEDGER.md` | 126,207 | `cc4f471eefb77a28a656956d3857630d8520b5804bad1ea01dd6ed0a1b23810e` |
| `exchange/CAPABILITY_LEDGER_IDS.txt` | 2,119 | `23571904065d26a2967131091964cea990fac4ecbe788ffff2f5cda6e27c7d11` |
| `exchange/CHECKER_CHANGES.md` | 188,286 | `4d13f5f5a898843a6e4a7707e409e7d9ee1f1f00620ab9ec65d8278fdc3ed24d` |
| `exchange/PROVISIONAL_SETTINGS.md` | 33,755 | `1707a32a549738d8d9b6b0a5464248f80561a9a7144a303d3eace5b727af1d8e` |
| `exchange/WORDS-TO-SEAT-2026-10-01.md` | 16,022 | `795eea2fd2c4ac1f738933fc5703a8b18ed77f94befccda8d61d88429b34b51e` |
| `evidence/doors/qg-1/ORDINARY-RECORDS.md` | 6,176 | `352f91d745ad454e3d63d74fc7cb4a11421ec727432e503baef2889664bfa29e` |
| `evidence/doors/qg-1/record-manifest.json` | 11,260 | `cb0964453b888d4e7cec3c86bec3c5b2064137faeb24c13b92bb021e116b36b5` |
| `exchange/qg1-records-2026-10-02/MAKER.md` | 7,645 | `68dca898a396142d0de53a98f0097b9a46d75cf3633ef1becb1071dddc9dfc66` |

Manifest exclusions avoid circular self-hashing; the external handback supplies those artifact identities. `git diff --check` returned0.

**Bounded record checks pass, subject to the entry32 attribution clarification. Full QG acceptance remains owed. Cost stays paused; Q33 and all unrelated holds remain. STOP for preservation and root adjudication.**