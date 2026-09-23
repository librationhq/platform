import { createReportSession, readContext } from './reportSession'
import { createReportSubmission } from './reportSubmission'

/** Same-origin HTTP composition. A scope header binds intent; the server must
 * authenticate the cookie and compare scope inside its acceptance transaction.
 */
export function createMemberReporting(transport: typeof fetch = (...args) => fetch(...args)) {
  const session = createReportSession(async (signal) => {
    const response = await transport('/api/member/session/context', {
      credentials: 'same-origin', cache: 'no-store', redirect: 'error', signal,
    })
    if (!response.ok) throw new Error('Context unavailable')
    return response.json()
  }, (context) => createReportSubmission(transport, undefined, {
    reporterRef: null,
    expectedScope: `${context.tenant_id}/${context.member?.session_id ?? 'unverified'}`,
  }))
  let action: 'login' | 'logout' | null = null
  let error: string | null = null
  let closed = false
  let paused = false
  let cancelAction: (() => void) | undefined
  let view = { ...session.getSnapshot(), action, error } as ReturnType<typeof session.getSnapshot> & {
    action: 'login' | 'logout' | null; error: string | null
  }
  const listeners = new Set<() => void>()
  function publish() {
    view = { ...session.getSnapshot(), action, error }
    listeners.forEach((listener) => listener())
  }
  const unsubscribe = session.subscribe(publish)
  async function change(kind: 'login' | 'logout', body?: { handle: string; password: string }) {
    if (closed || action) return
    action = kind
    error = null
    // A user-requested sign-in/out is a new scope boundary even if the server
    // is unavailable. Local clearing is not proof of server-side revocation.
    session.clear()
    const controller = new AbortController()
    let timer: ReturnType<typeof setTimeout> | undefined
    let completed = false
    try {
      await Promise.race([
        (async () => {
          const response = await transport(`/api/member/session/${kind}`, {
            method: 'POST', credentials: 'same-origin', cache: 'no-store', redirect: 'error',
            headers: { 'Content-Type': 'application/json' },
            body: body ? JSON.stringify(body) : undefined, signal: controller.signal,
          })
          if (!response.ok) throw new Error('Session action unconfirmed')
          const value = await response.json()
          if (kind === 'login') readContext({ tenant_id: value?.tenant_id, member: value })
          else if (value?.logged_out !== true) throw new Error('Logout unconfirmed')
        })(),
        new Promise<never>((_, reject) => {
          cancelAction = () => { reject(new Error('Session action ended')); controller.abort() }
          timer = setTimeout(cancelAction, 10000)
        }),
      ])
      completed = true
    } catch {
      if (!closed) error = kind === 'login'
        ? 'Sign-in was not confirmed. Check your session before continuing.'
        : 'Sign-out was not confirmed. Check your session before continuing.'
    } finally {
      clearTimeout(timer)
      cancelAction = undefined
      action = null
      if (!closed) publish()
    }
    // The auth mutation has finished; a visibility return may supersede this
    // context read without waiting behind stale auth-action bookkeeping.
    if (completed && !closed && !paused) await session.refresh()
  }
  return {
    getSnapshot: () => view,
    subscribe(listener: () => void) {
      if (closed) return () => {}
      listeners.add(listener)
      return () => { listeners.delete(listener) }
    },
    async refresh() {
      if (closed) return
      paused = false
      if (action) return
      error = null
      await session.refresh()
    },
    pause() { if (!closed) { paused = true; session.pause() } },
    login: (handle: string, password: string) => change('login', { handle, password }),
    logout: () => change('logout'),
    dispose() {
      if (closed) return
      closed = true
      action = null
      error = null
      cancelAction?.()
      session.dispose()
      unsubscribe()
      listeners.clear()
    },
  }
}

export type MemberReporting = ReturnType<typeof createMemberReporting>
export const memberReporting = createMemberReporting()
