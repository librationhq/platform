# Pipeline ownership delta — independent source review

**Bounded source approval; no material finding in the reviewed delta.** T0/off-cliff, exchange-only. Root authored these new pipeline/propagation changes. I authored the recovery parent: this verdict expressly excludes approval of that unchanged recovery implementation.

Reviewed the design, all three complete patches, the four changed persistence bodies and their actual selected call/entry/lease contracts, selected `record_step` (355–480), typed tenancy and source-fence helpers, final README and bindings. This is not a full pipeline/prompt/provider implementation audit. The manifest's 18 file entries match their byte counts and SHA-256 values; a hash match is not a claim of full content review of every inherited dependency.

The public pipeline checks explicit nonblank DSN plus open/autocommit/IDLE legacy connection and its actual tenant before acquiring the card lease or entering the construction-failure catch. Each persistence unit checks again, opens a separate clean checkout, enters the actual tenant owner and shared source fence, then performs its original write. There is no fallback to legacy writes, inherited-context reset, ambient DSN discovery or shared-to-exclusive upgrade.

Start-state CAS, landing stage/CAS, step record/event and terminal stage/optional CAS retain their predicates and event meanings. The selected `record_step` reenters shared mode inside that owner; its own transaction is a savepoint. `model_for`, payload assembly, prompt-callback invocation, dispatch and explicit provider waits are outside these owned units. Deadline landing may run while an already-dispatched provider is still active; the owner does not enclose the subsequent re-await. Successful results/`landed` assignment follow owner exit and close; early return from the start CAS also unwinds both contexts.

The same required DSN reaches ordinary, spend-ceiling, deadline and best-effort failure paths. Existing failure suppression/original exception propagation are retained. Separate commits remain separate; a later failure cannot undo earlier seals, and close failure can follow commit. Walk and worker only propagate the required argument; their post-pipeline advance/route tail remains unowned and unusable under the selected guards, as the README states.

I mechanically reconstructed each exact patch. Pipeline remainder AST matches after excluding only the declared entry/persistence delta; every other function's source text matches, including lease/provider helpers. Walk and worker ASTs match their parents after removing only the new argument/keyword propagation. Original recovery and ratification query fragments remain unchanged. No modules were imported or executed; no tests, SQL, services or provider activity occurred.

Approval is limited to prospective source preparation. Actual ordinary-role owner/commit/cleanup and callback/wait schedules, current source/publication/pass identity, legacy-session lease loss, multiworker interleavings, fresh-connection/lock latency, complete callers/imports, and the post-pipeline coordinated tail remain unqualified. The required signature changes deliberately require direct callers/tests to adapt; this review establishes no repository-wide caller closure, timing promise, activation or landing approval.

Exact frozen subjects, relative to `machine-owner/pipeline-candidate01/`:

- `pipeline.py` — `d689c83f7755dfb2933287421a6637d8f34354df8b82d5d5fc648a3166c49f76`
- `pipeline.patch` — `8b8be37d4722aee53087d14a0930d45b6100bc87bcd6d01b739a0c9451e19c76`
- `walk.py` — `aff096d54e14a2eb79e8bed8d9a8c7e9566f68eee113b8822512a9820fca3593`
- `walk.patch` — `82ab10b06eacf99a659ecf6dfb1b47b3a91e79ba291ee47464ac27e95420419c`
- `worker.py` — `6b9fc41055bc5a12a2541ef4994083e7393b8f92e60cf5baeefa7e4df8114d73`
- `worker.patch` — `750e917aa3c737b8058ef10dcc8b085a4deaa504aa910895f504ae583d889554`
- `README.md` — `d37284430609410efe23aa6469662d1d6cdddd22e423ddc29668ccedae716057`
- `SOURCE-BINDINGS.json` — `ee689a8792df2f0975f26a445246136bf25fb1c8690f1e6008473afe0b4cdf36`

Exact parents: canonical pipeline `5737d224f79f50f9bf5ddafca119b462bef1f2b4d83d0616b4607ab21e3533e4`; canonical walk `ecf6b1ba00513ae23872e1643a050d59535a0ec074c8f5d9c39becf28d9aea24`; recovery worker `142679e395d8bf64ed143bb700d565f11c96df1872aa158d62d79922fe408473`. Selected tenancy `bbd3d8f5368626b7d20ee5de02abc9ff69fb04a671029183a6fe6183e251a6cc`, fence helper `b5da4162d3b919b36179aa8c47f6d72a5fba875977faaf79425e6b14f62a96a9`, record-step module `0832f30970b3b63b835f75863cbdaddc4e3e2b4e65452674a4bc986ad9c3c40a`.
