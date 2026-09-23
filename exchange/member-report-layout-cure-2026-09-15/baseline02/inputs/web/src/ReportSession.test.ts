import { afterEach, expect, it, vi } from 'vitest'
import { createReportSession } from './reportSession'
import { createReportSubmission } from './reportSubmission'
const tenant = '10000000-0000-4000-8000-000000000001'
const member = '20000000-0000-4000-8000-000000000001'
const session = '30000000-0000-4000-8000-000000000001'
const context = (name = 'Fictional Member', sid = session, mid = member, tid = tenant) => ({
  tenant_id: tid, member: { tenant_id: tid, member_id: mid, session_id: sid, display_name: name },
})
const make = () => vi.fn(() => createReportSubmission(vi.fn<typeof fetch>()))
afterEach(() => vi.useRealTimers())

it('keeps one report across revalidation and display rename within the same scope', async () => {
  const loader = vi.fn().mockResolvedValueOnce(context()).mockResolvedValueOnce(context('Fictional Renamed Member'))
  const factory = make()
  const owner = createReportSession(loader, factory)
  await owner.refresh()
  const submission = owner.getSnapshot().submission!
  submission.edit('Fictional retained draft', true)
  await owner.refresh()
  expect(owner.getSnapshot().submission).toBe(submission)
  expect(submission.getSnapshot().text).toBe('Fictional retained draft')
  expect(owner.getSnapshot().context?.member?.display_name).toBe('Fictional Renamed Member')
  expect(factory).toHaveBeenCalledTimes(1)
})

it.each(['session', 'member', 'tenant'])('disposes an old draft when confirmed %s changes', async (field) => {
  const other = '40000000-0000-4000-8000-000000000001'
  const changed = context('Fictional Member', field === 'session' ? other : session,
    field === 'member' ? other : member, field === 'tenant' ? other : tenant)
  const owner = createReportSession(vi.fn().mockResolvedValueOnce(context()).mockResolvedValueOnce(changed), make())
  await owner.refresh()
  const previous = owner.getSnapshot().submission!
  previous.edit('Fictional old private draft', true)
  await owner.refresh()
  expect(owner.getSnapshot().submission).not.toBe(previous)
  expect(previous.getSnapshot()).toMatchObject({ text: '', request: null, receipt: null, affirmative: false })
  previous.edit('A stale reference cannot reopen', false)
  expect(previous.getSnapshot().text).toBe('')
})

it('hides and suspends during uncertainty, then resumes only the same confirmed scope', async () => {
  const loader = vi.fn().mockResolvedValueOnce(context()).mockRejectedValueOnce(new Error('Fictional outage')).mockResolvedValue(context())
  const owner = createReportSession(loader, make())
  await owner.refresh()
  const submission = owner.getSnapshot().submission!
  submission.edit('Fictional kept while hidden', true)
  const pending = owner.refresh()
  expect(owner.getSnapshot()).toMatchObject({ status: 'checking', context: null, submission: null })
  submission.edit('Must not edit while uncertain', false)
  await pending
  expect(owner.getSnapshot()).toMatchObject({ status: 'unavailable', context: null, submission: null })
  await owner.refresh()
  expect(owner.getSnapshot().submission).toBe(submission)
  expect(submission.getSnapshot().text).toBe('Fictional kept while hidden')
})

it('requires explicit null member context and rejects cross-tenant or malformed claims', async () => {
  const factory = make()
  const bad = [null, {}, { tenant_id: tenant }, { tenant_id: tenant, member: false },
    { ...context(), member: { ...context().member, tenant_id: member } },
    { ...context(), member: { ...context().member, session_id: false } }]
  for (const value of bad) {
    const owner = createReportSession(async () => value, factory)
    await owner.refresh()
    expect(owner.getSnapshot().status).toBe('unavailable')
  }
  expect(factory).not.toHaveBeenCalled()
  const owner = createReportSession(async () => ({ tenant_id: tenant, member: null }), factory)
  await owner.refresh()
  expect(owner.getSnapshot().status).toBe('ready')
  expect(owner.getSnapshot().context?.member).toBeNull()
})

it('does not publish stale context after clear or a newer successful check', async () => {
  let stale!: (context: unknown) => void
  const loader = vi.fn().mockImplementationOnce(() => new Promise((resolve) => { stale = resolve }))
    .mockResolvedValue({ tenant_id: tenant, member: null })
  const owner = createReportSession(loader, make())
  const oldCheck = owner.refresh()
  owner.clear()
  await oldCheck
  await owner.refresh()
  const current = owner.getSnapshot().submission
  stale(context())
  await Promise.resolve()
  expect(owner.getSnapshot().submission).toBe(current)
  expect(owner.getSnapshot().context?.member).toBeNull()
})

it('bounds an unanswered context check and settles disposal even if the loader ignores abort', async () => {
  vi.useFakeTimers()
  const loader = vi.fn((_signal: AbortSignal) => new Promise<unknown>(() => {}))
  const owner = createReportSession(loader, make())
  const first = owner.refresh()
  await vi.advanceTimersByTimeAsync(10000)
  await first
  expect(owner.getSnapshot().status).toBe('unavailable')
  expect(loader.mock.calls[0][0].aborted).toBe(true)
  const second = owner.refresh()
  owner.dispose()
  await second
  expect(owner.getSnapshot().status).toBe('closed')
  expect(loader.mock.calls[1][0].aborted).toBe(true)
  await owner.refresh()
  expect(loader).toHaveBeenCalledTimes(2)
})

it('accepts a display name at the database code-point limit, including astral characters', async () => {
  const owner = createReportSession(async () => context('🙂'.repeat(200)), make())
  await owner.refresh()
  expect(owner.getSnapshot().status).toBe('ready')
  expect(owner.getSnapshot().context?.member?.display_name).toBe('🙂'.repeat(200))
  owner.dispose()
})
