# SITTING ① RIDER — the on-call seed, staged (awaiting the founder's two facts)

**Status: PENDING — no live environment runs yet (verified 2026-08-29), so per
the rider's own fallback this is "noted for the first environment's seed act."
Do NOT run with placeholders.**

Evidence of the determination (read-only, 2026-08-29): no terraform state under
`infra/` (never applied) · `.env` defines only `FIREWORKS_API_KEY` (no
`DATABASE_URL`) · `DEPLOY_RUNBOOK.md` §II hands-list (domain, AWS account)
not yet begun · SITTING ③, which schedules the deploy, still ahead. The tests
mint their own rows; a live deploy holds no `spine.oncall_contacts` row until
this act.

## The seed act (first environment, after migrations apply through 0120+)

```sql
INSERT INTO spine.oncall_contacts (tenant_id, contact_ref)
VALUES ('<TENANT_ID>', '<ONCALL_REF>');
```

The two facts only the founder holds:

- `<TENANT_ID>` — the campus tenant's uuid (`spine.tenants.tenant_id`).
- `<ONCALL_REF>` — the on-call human's ref: **a NAME the record can carry,
  not a phone/email** — the channel stays the seam until the wire gate
  (the DDL in `db/migrations/0120_the_page_lane.sql` enforces
  `channel = 'seam'` by default and check).

One row per campus (`tenant_id` is the primary key). When the founder supplies
the two facts and the first environment stands, run the INSERT there and
delete this note.
