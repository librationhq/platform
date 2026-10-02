## L12 proposal — two finite records parts

**Prepare L12-A first: ordinary authority and disposition records only. Do not merge C wholesale.**

Source pin **S** = `23d27791ab7799f022867aeec127230a05d31e92`. Later pin **T** = `a19a962536cd8c28084c309820b42d10cd1e644a`; S is its verified local ancestor. Root reports T pushed. Remote freshness was not queried.

The inspected ordinary files are currently clean. The docket/handoff’s **3,402-byte append beyond S** is now committed at T; it must remain distinct from S’s snapshot.

### 1. Charge and precedent

- `exchange/DOCKET-2026-09-26.md:1148` establishes L12 before landings citing rulings above160.
- Prior records cut `85434a0e40a8baea4ca094a29e73f407a55e47ff` carried ordinary rulings, presumed rulings, docket/handoff records and retrievability metadata.
- The historical records14 brief supplies the relevant method: preserve main prefixes, disclose permitted redactions, provide exact retrievability and obtain a different records checker. Its old commands are not this assignment’s authority.
- C’s `THE_HANDOFF.md` differs from main: **exclude it**. Preserve main’s doctrine.

### 2. Exact L12-A source allowlist

**Destination equals source path** for every row. `P/` means `exchange/session-prepared-2026-09-25/`.

For the first two rows, preserve main’s bytes exactly and append only the source suffix. All remaining destinations are absent from cached main and are new ordinary record copies.

| Source ref/path | Source bytes | SHA256 | Reason |
|---|---:|---|---|
| S `exchange/RULINGS_2026-09-30.md` | 189381 | `d166ef12aead954e13e977318f7f67b63bf74a920291e91ad8a64ca9aa0d1986` | R161 onward and subsequent controlling founder words |
| S `exchange/PRESUMED_RULINGS.md` | 763583 | `fc1f6266407a89007346bb7a3ee5270c4d8c3cada04deef0eab98eefc1a76db5` | Current ordinary assignments, corrections and acceptance limits |
| S `exchange/PROVISIONAL_SETTINGS.md` | 40403 | `e99b6316f3fa7e25271ff7712699045e82dc6acae7ee508cc0e9e852b09c4e90` | Exact registered settings; registration is not runtime authority |
| S `exchange/SETTLEMENT-2026-10-01.md` | 35207 | `ad682ef82e4c0f3d21e317887605ef679f86b9aacb404f6627593b854507eecc` | Settlement duties, classes and dated corrections |
| S `exchange/SETTLEMENT-REGISTER-2026-10-01.md` | 102982 | `20b7dc20dfbcb22e072cd970d82f4b6ad8c673bfd53cae3eab98d3ebaf1e7a61` | Original membership/accounting record, without acceptance by count |
| S `exchange/QUESTIONS-RESERVED-2026-10-01.md` | 39567 | `dbc5aadc93253e25fa2542b6253dea534f25249ccfad487bb51849d978b8687f` | Literal question context behind reserved decisions |
| S `exchange/QUESTIONS-SETTLEMENT-2026-10-01.md` | 77965 | `6679a071784e9b76aa9feb7dc5468c6037cee05ee4223435c325f98300a6ef36` | Complete choices, answers and controlling Q22 correction |
| S `exchange/QUESTIONS-QG1-DELEGATED-RECORD-2026-10-02.md` | 3671 | `975a0f23652252d6827fd27271b9c25f32205ef5dbc4327da52276b482ffc94e` | Q34 answered under R234; historical pending text superseded |
| S `exchange/QUESTIONS-GS1-EXACT-BUILD-RETRY-2026-10-02.md` | 3189 | `c1c4a76bee5569042e39372fca17e493427396b98e90a360e1acb4282a94ed10` | Q35 remains unanswered at its exact hold |
| T `exchange/QUESTIONS-INTEGRATION-SYNCHRONIZATION-2026-10-02.md` | 3440 | `d4bcc59d60d86dc491d95b601cceb0efe673c3ec69dd2eb56febdec1abad045b` | Q36/R236 reserved and unanswered; no synchronization release |
| S `P/investigations/CODEX-AUDIT-DECISIONS-AND-REMAINING-ACTS-2026-10-02.md` | 57506 | `1e8f8bdcf6b3abd05daf8f4e63b6b327b6a9fb0ee373f5adbc5ddf4fcd750fb1` | Complete obligation index with controlling corrections |
| S `P/investigations/CODEX-AUDIT-CLOSURE-AFTER-R232-PROPOSAL-2026-10-02.md` | 17481 | `e9df96f11d19f139b4545becf8233153fa17c243638a28e3c1323f06e1da5608` | Qualified closure proposal |
| S `P/doors/CODEX-AUDIT-CLOSURE-AFTER-R232-INDEPENDENT-VERDICT-2026-10-02.md` | 4537 | `1613ae6b0843f9eaf4a272ab2756cfcee51e083c10a5d89fd12712ef140df969` | Different-checker disposition-scope PASS |
| S `P/doors/CODEX-AUDIT-CLOSURE-AFTER-R232-ROOT-ADJUDICATION-2026-10-02.md` | 4267 | `4d312bf59c32bf6831b0e713c44b782d58bd6cad15f501e17a3360351575f57f` | Actual PR271 adjudication and retained gates |
| S `P/doors/CODEX-C33-CLOSED-STATUS-RECONCILIATION-2026-10-02.md` | 2486 | `db6195758151af422601b82344a6de72feeed4081e5211dfbd1cda2a9888b705` | Prevents recommissioning already closed interpretation work |

**Prefix receipts:**

- Rulings: main **57391 bytes**, SHA256 `89b225a1b88407889b047dada3bd0825b9ec3356f72bb7777a074cf909c02b07`, is an exact raw prefix. Append **131990 bytes** before any required disclosed sanitization.
- Presumed rulings: main **533149 bytes**, SHA256 `b357b7f2246492cc4d7065d28ecb73fcc82bb61dca539cff6bd9512764df559e`, is an exact raw prefix. Append **230434 bytes**.

The listed additions/new files total **755125 raw bytes**. That leaves **44875 bytes** beneath the historical800000-byte review cap before provenance, disclosures, patch framing or ceremony records. **Measure the actual candidate; this is not a cap-pass receipt.** Do not trim required obligations to fit.

Add only a compact derived `exchange/RETRIEVABLE-2026-10-02-L12-A.md`: source commits, source/destination hashes, copy/redaction disclosures, prefix receipts, carried/omitted distinctions and exact public GitHub paths. Any separately armed normal handoff-log ceremony appends one line to main’s existing log; never copy C’s log body.

### 3. Independent prerequisites

Before landing, a checker that made none of the record composition must verify:

1. Exactly this allowlist and ordinary provenance/ceremony additions.
2. Both main prefixes preserved byte-for-byte.
3. Every new/tail copy matches its pinned source after only explicitly disclosed lawful sanitization.
4. Complete nested founder conditions and controlling corrections survive; no sealed enactment or product acceptance is inferred.
5. Exact cited public evidence is retrievable, and actual required records checks/CI fit the candidate.

This investigation did **not** run copying, person-data guards, gates or CI. Source hashes are not permission to publish raw contact/session metadata. Any newly discovered private/held content stops its exact copy; do not widen the allowlist.

### 4. Missing evidence count and finite L12-B

For the **five carried audit/index/closure/status reports**, missing proposed-main copies after L12-A: **zero**.

Four specifically named historical supporting reports remain absent from main and are **not carried in A**:

| S source under `P/doors/` | Bytes | SHA256 |
|---|---:|---|
| `CODEX-SETTLEMENT-CLOSURE-STAGE8-DOOR-2026-10-01.md` | 26374 | `8f5f60e2d064f8fb468f77767bd5b22c4a851ad95d6f428230a9d8d907c07f26` |
| `CODEX-COMPOSITE-SEMANTIC-PART01-DOOR-2026-10-01.md` | 23319 | `bdcea4df4734468ef229077890cd57de438ba1d64e4bb3022228c815574a9e41` |
| `CODEX-COMPOSITE-SEMANTIC-PART02-DOOR-2026-10-01.md` | 39153 | `278e1dfc408fb4c7d5ce153d56068ee10453e928d7098fa452a64732ed83ecaa` |
| `CODEX-COMPOSITE-SEMANTIC-PART03-DOOR-2026-10-01.md` | 39920 | `929a8ee9254dbb304dedc645de66ea14a9a9135e71450bab5c14045e6698527c` |

Thus **four missing main-tree supporting copies in this finite set**, not a count of all historical citations. A stranger cannot read them from proposed main’s tree. Provenance can supply exact public URLs using `https://github.com/librationhq/platform/blob/<S>/<path>`; root reports the descendant pushed, but this assignment did not independently verify HTTP/API retrieval. Carry these four in L12-B rather than claiming tree self-containment in A.

**L12-B additionally carries the current docket continuation, current ordinary handoff and bounded integration inventory:**

- T docket: **1135550 bytes**, SHA256 `1f11780f6bffbddefd3338b535ffabe79ec30a5d145489de10640948a7bcea22`.
- T `HANDOFF-2026-10-01-usage-limit-stop.md`: **173416 bytes**, SHA256 `f68ef91d02b3792aeaea3bbec0c0af7d70c0846d65e9c799ac0e8b293875c5ab`.
- T bounded integration inventory: **9831 bytes**, SHA256 `6732ea7368cdbecfd4f3da878c1b00aae40e8839e23ee6fb2a6c506a79e242d4`.

**Concrete docket composition:** preserve main’s entire **835473-byte** docket. Its final nonempty927-byte line occurs uniquely in S, ending at raw offset **834658**. Append only the source continuation after that boundary, with disclosed lawful sanitization. S’s continuation is **297490 bytes**, SHA256 `da4cca4bb13a38d1ec1ecf5e279884eee2d6ee974415d8e42bf9a224a88222a5`; T adds the separately identified3402-byte update. This avoids replacing main’s divergent historical/redaction bytes. The records checker must confirm the complete overlap and boundary before accepting the composition.

### 5. Controlling limits and omissions

Carry these states literally: **PR271 closes disposition/authority/complete-obligation assignment only; R232 parks cost; R233 removes founder spending ceilings while retaining paid approval; Q22 is retired; Q34/R234 is complete; Q33/Q35/Q36 remain unanswered exact boundaries.**

Exclude product/canon, sealed governance, THE_HANDOFF replacement, ledger/proof/status promotion, private lanes, held artifacts, prototypes and recursive P import. Other unit plans/witnesses/results travel with their own reviewed integration cuts; A does not claim their completion.

One display deviation occurred: the historical records14 brief’s session-reference metadata was displayed before filtering. No identifier is reproduced here, no underlying private pointer was followed, and no guard refusal occurred. Subsequent projections withheld whole metadata/contact lines.

**No writes, runtime, network, commit or integration occurred. STOP; root remains sole C writer.**