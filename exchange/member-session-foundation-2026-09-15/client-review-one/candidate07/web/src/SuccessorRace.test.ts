import { expect, it, vi } from 'vitest'
import { createMemberReporting } from './memberReporting'

const tenant = '81000000-0000-4000-8000-000000000001'
const member = { tenant_id: tenant, member_id: '82000000-0000-4000-8000-000000000001',
  session_id: '83000000-0000-4000-8000-000000000001', display_name: 'Fictional Successor Member' }
const answer = (body: unknown) => new Response(JSON.stringify(body), { status: 200 })

it.each(['login', 'logout'] as const)('a newer auth action remains owned while an older %s context check is canceled', async firstKind => {
  const secondKind = firstKind === 'login' ? 'logout' : 'login'
  const actionAnswer = (kind: string) => kind === 'login' ? member : { logged_out: true }
  const contextAnswer = (kind: string) => ({ tenant_id: tenant, member: kind === 'login' ? member : null })
  let contextStarted!: () => void
  let lateContext!: (value: Response) => void
  let finishNewAction!: (value: Response) => void
  const started = new Promise<void>(resolve => { contextStarted = resolve })
  const fetcher = vi.fn<typeof fetch>()
    .mockResolvedValueOnce(answer(actionAnswer(firstKind)))
    .mockImplementationOnce(() => { contextStarted(); return new Promise(resolve => { lateContext = resolve }) })
    .mockImplementationOnce(() => new Promise(resolve => { finishNewAction = resolve }))
    .mockResolvedValue(answer(contextAnswer(secondKind)))
  const owner = createMemberReporting(fetcher)
  const perform = (kind: string) => kind === 'login' ? owner.login('fictional', 'fictional-password') : owner.logout()
  try {
    const old = perform(firstKind)
    await started
    const current = perform(secondKind)
    await old
    expect(owner.getSnapshot()).toMatchObject({ status: 'checking', action: secondKind, submission: null })
    expect(fetcher.mock.calls[1][1]?.signal?.aborted).toBe(true)
    lateContext(answer(contextAnswer(firstKind)))
    await Promise.resolve(); await Promise.resolve()
    expect(owner.getSnapshot()).toMatchObject({ status: 'checking', action: secondKind, submission: null })
    finishNewAction(answer(actionAnswer(secondKind)))
    await current
    expect(owner.getSnapshot()).toMatchObject({ status: 'ready', action: null, context: contextAnswer(secondKind) })
    expect(fetcher.mock.calls.map(([url]) => url)).toEqual([
      `/api/member/session/${firstKind}`, '/api/member/session/context',
      `/api/member/session/${secondKind}`, '/api/member/session/context',
    ])
  } finally { owner.dispose() }
})
