-- Disposable fictional role only. PostgreSQL row locks require UPDATE on
-- at least one column. The immutable identity trigger forbids changing this
-- key; the role gains no UPDATE permission on active, handle or password.
BEGIN;
GRANT UPDATE (member_id) ON spine.members TO member_candidate;
COMMIT;
