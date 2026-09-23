# Expiration owner — independent bounded source review

**Disposition: approve the frozen expiration delta for source preparation.** No
concrete blocking defect found within this finite review. This is not runtime,
whole-worker, authority, production or landing approval. The reviewer authored
neither the expiration delta nor its future tests; the reviewer did author the
predecessor worker's unrelated, preserved machine-tail change.

Exact SHA-256 subjects:

| Input | SHA-256 |
| --- | --- |
| candidate01/worker.py | `72ef5060afe3b9e369b179813cd2e5c05df42307102f0c89ae856348b3f8d96d` |
| candidate01/lifecycle.py | `6d809ff7ae55704abdd3246155a247839b51e54780b02137e60b9ddcb7aa4326` |
| candidate01/SOURCE-BINDINGS.json | `cc078499aebebb0d8ca3f007e16ff34498986d48603d45c789faf8ba28eb4fb8` |
| candidate01/worker.patch | `3e24ad571e0dc0c192872ce5ff2a4eb3c804a619cee69558be416da1c7d7ff91` |
| candidate01/lifecycle.patch | `a4e87264dbe00e52aaf15c3ada0383319f38d5e0d17d1cf9917bfdaa154dd291` |
| candidate01/README.md | `d4054f8083af5b6b7c6685716d7467618d89b38b2871d04119486dcac006f05f` |

The manifest's six named inputs and five artifacts all match independently
recomputed hashes. Stdlib AST/text comparison establishes exact unified patches:
worker changes only `_expire`/`beat` among function bodies, preserving 26 others;
lifecycle changes `expire_due_notices`, adds two helpers and preserves six other
functions byte-for-byte, including `_end_notice` and all human endings. Complete
patches, changed functions, existing ending logic and the named actual owner/fence
contracts were read. No module imports, test execution or SQL occurred.

The worker refuses missing configuration or an unsuitable legacy checkout
before creating work; it checks the actual tenant and never reseats that checkout.
One aware process-clock cutoff is captured. The dedicated clean connection fits
`tenant_transaction`'s required idle/autocommit/no-inherited-context contract.
Enumeration has a short actual owner, no source lock and no authority-bearing
expiry cache. Existing `run_forever` supplies its explicit DSN through `beat`.

Each candidate gets a separate owner. `expire_due_notice` enters actual source S
before its notice `FOR UPDATE`; the selected fence validates owner/tenant and
issues the real row lock on every call. The SQL projection evaluates the due
comparison, and only `notice_active`, non-NULL expiry and strict true permit the
ending. The locked current expiry supplies the unchanged reason. Missing, ended,
NULL or no-longer-due candidates return None without staging. Reentrant S in the
unchanged ending introduces no mode upgrade. The notice lock lasts through the
outer owner, including the ending's released savepoint.

The unchanged ending retains notice/queued-delivery/audience/staging atomicity,
actor vocabulary and clock policy. Worker results append after the individual
owner exits and return only after connection close. Later errors propagate;
previous commits remain, and the existing beat records an error without a
successful lifecycle count. The direct convenience function is explicitly
caller-atomic, including empty-sweep owner admission; it does not inherit the
worker's per-notice durability. README corrects the frozen investigation's
source-fenced enumeration suggestion and discloses the stale-candidate refinement.

Actual evidence still owed: observed source-X and notice-row waits; post-wait
state/expiry changes causing no-op; unchanged queued/sending/discharged behavior;
late and deferred-COMMIT failures rolling back one ending while a previous one
persists; same cutoff, no count for no-op or failed commit, and connection/context
cleanup. In particular, PostgreSQL post-wait projection behavior is source-reasoned,
not measured here. Unlimited enumeration, equal-expiry fairness, all delivery
writer lock order, complete import/privilege closure, caller adaptation, deadlines
and uncertain commit/close outcomes remain outside this approval. Shared source
mode does not establish source completeness. Staging establishes no fold or proof.
