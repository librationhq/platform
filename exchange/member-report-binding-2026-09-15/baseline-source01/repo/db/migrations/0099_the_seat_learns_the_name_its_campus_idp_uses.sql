-- 0099 — THE SEAT LEARNS THE NAME ITS CAMPUS IdP USES.
--
-- **THE AUTHORITY IS THE FOUNDER'S RULING C3-1c (THE THIRD COUNCIL,
-- 2026-08-13), verbatim:** *"T1 CROSSING GO — REAL IdP. His explicit tick IS
-- the liability go for THIS crossing: real SSO for operators, the sandbox
-- password retires. My shape (disclosed, his to redirect): OIDC
-- authorization-code, the IdP replaces only the password check — the operator
-- DIRECTORY stays the authority and the witnessed-seat architecture stands
-- unchanged."*
--
-- ── WHAT THIS COLUMN IS, IN ONE SENTENCE ─────────────────────────────────
-- It is the join between an identity the campus's IdP ASSERTS and a seat this
-- campus GRANTED. The IdP answers *who is this person*; this column is how
-- the directory answers the only question that can let anybody act here —
-- *does that person hold a seat* — and the directory's answer is still the
-- one that decides (0092's whole reason for existing).
--
-- ── WHY A COLUMN AND NOT A TABLE ─────────────────────────────────────────
-- The fact is one opaque string per seat. `spine.operators` is the row that
-- already exists for every seat, already tenant-scoped, already FORCE-RLS'd,
-- already the authority `packages/spine/api/session.py` resolves every
-- request against. A side table would add an FK into `spine.operators` and
-- its internal RI triggers — moving `test_tenant_coherence.py`'s governed-edge
-- and RI censuses (32 and 322 at this tip) to hold a fact with no row of its
-- own — and would let a seat and its identity drift apart, which is the one
-- thing this join may never do. **The censuses were pre-measured and do not
-- move: no table, no FK, no trigger.** (The 0098 precedent, one arc old.)
--
-- ── NULLABLE, UNIQUE PER CAMPUS, AND SEEDED WITH NOTHING ─────────────────
-- **NULLABLE:** every seat that exists today has no IdP identity, and until
-- the founder's provider is registered none can. A NOT NULL here would
-- demand that a machine invent a subject for three fictional seats — the
-- exact fabrication the crossing exists to end.
--
-- **UNIQUE (tenant_id, oidc_subject):** one IdP identity may hold at most one
-- seat on a campus. PostgreSQL's default `NULLS DISTINCT` means the many
-- seats with no subject do not collide with each other, so "unique where set"
-- needs no partial index — the plain constraint is the whole law. Without it,
-- two rows could claim the same subject and the sign-in's single-row lookup
-- would resolve a person to whichever seat the planner reached first.
--
-- **SEEDED WITH NOTHING, and this is the load-bearing half.** A row here is a
-- FOUNDER/INSTITUTIONAL ACT: a real person, at a real campus, granted a real
-- seat. `packages/spine/api/session.py` never writes this column — an IdP
-- subject with no seat is refused flatly and NOTHING is created, because a
-- machine that provisions its own operators has quietly repealed *"a named
-- human always in the loop"*. The witness for that is
-- `test_session_oidc.py::test_an_IdP_SUBJECT_WITH_NO_SEAT_IS_REFUSED_AND_
-- NOTHING_IS_CREATED`, which counts the directory before and after.
--
-- ── WHY THE ISSUER IS NOT STORED BESIDE IT ───────────────────────────────
-- An OIDC `sub` is unique only WITHIN an issuer. This deployment has exactly
-- one issuer — `SPINE_OIDC_ISSUER`, the founder's, in the environment — and
-- the callback refuses any ID token whose `iss` is not that exact string
-- before it ever reaches this column, so the (issuer, subject) pair is
-- enforced with the issuer held in the environment rather than duplicated on
-- every row. **THE COST OF THAT CHOICE, SAID PLAINLY:** a campus that ever
-- MIGRATES to a second identity provider must clear these subjects in the
-- same act, because a stale row would otherwise be honoured for whatever the
-- new issuer happens to spell the same way. That is a migration's job on the
-- day it happens, and it is named here so that day cannot claim surprise.
--
-- ── THE PASSWORD COLUMN STAYS AS IT IS, DELIBERATELY ─────────────────────
-- `password_hash` remains NOT NULL. When an IdP is configured the password
-- path REFUSES (410, naming the crossing), so the column is inert rather than
-- dangerous — and `DROP NOT NULL` is an enumerated WEAKENING under
-- `test_migrations.py`'s L6, which is a review this arc has no need to spend.
-- The day a seat is provisioned for an SSO-only person, whoever writes that
-- provisioning path decides what that column holds — flagged as §11-A41, his.

BEGIN;

ALTER TABLE spine.operators
    ADD COLUMN oidc_subject text,
    ADD CONSTRAINT operators_one_idp_subject_per_tenant
        UNIQUE (tenant_id, oidc_subject),
    -- An OIDC subject is *"a locally unique and never reassigned identifier
    -- … It MUST NOT exceed 255 ASCII characters in length"* (OpenID Connect
    -- Core §2). Printable-ASCII-and-bounded is the `handle` idiom one column
    -- up, and it forbids the empty string a token could otherwise carry.
    ADD CONSTRAINT operators_idp_subject_is_a_subject
        CHECK (oidc_subject IS NULL OR oidc_subject ~ '^[!-~]{1,255}$');

COMMENT ON COLUMN spine.operators.oidc_subject IS
    'THE CAMPUS IdP''S OPAQUE NAME FOR THE PERSON IN THIS SEAT (0099, '
    'founder ruling C3-1c / §11-A41, 2026-08-13) — the `sub` claim of a '
    'validated ID token, and the ONLY thing an authenticated IdP identity is '
    'looked up by. NULL means this seat has no IdP identity yet, which is '
    'every seat until a real provider is registered. A VALUE HERE IS AN '
    'INSTITUTIONAL ACT: no PRODUCTION code writes this column — only the '
    'arc test witness does, by hand, to prove a seating — and an IdP subject '
    'with no row is refused flatly and provisions nothing, '
    'because a machine that seats its own operators has repealed the covenant '
    'this directory exists to keep. Unique per campus (NULLS DISTINCT, so the '
    'unseated seats do not collide). The ISSUER is not stored beside it: the '
    'deployment has one (SPINE_OIDC_ISSUER) and a token from any other is '
    'refused before this column is read — so a campus that changes providers '
    'must clear these subjects in that same act.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0099', '(computed by the apply harness at apply time)');

COMMIT;
