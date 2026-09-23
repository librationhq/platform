import type { ReportSubmission } from './reportSubmission'

export type MemberContext = Readonly<{
  tenant_id: string
  member: Readonly<{ tenant_id: string; member_id: string; session_id: string; display_name: string }> | null
}>
type View = Readonly<{
  status: 'checking' | 'ready' | 'unavailable' | 'closed'
  context: MemberContext | null
  submission: ReportSubmission | null
}>
const uuid = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i
function identity(value: unknown): string {
  if (typeof value !== 'string' || !uuid.test(value)) throw new Error('Invalid session scope')
  return value.toLowerCase()
}
export function readContext(value: unknown): MemberContext {
  if (!value || typeof value !== 'object') throw new Error('Invalid context')
  const v = value as Record<string, unknown>
  const tenant_id = identity(v.tenant_id)
  if (v.member === null) return Object.freeze({ tenant_id, member: null })
  if (!v.member || typeof v.member !== 'object') throw new Error('Invalid member')
  const member = v.member as Record<string, unknown>
  if (identity(member.tenant_id) !== tenant_id || typeof member.display_name !== 'string'
      || !member.display_name.replace(/^ +| +$/g, '') || [...member.display_name].length > 200) throw new Error('Invalid member')
  return Object.freeze({ tenant_id, member: Object.freeze({ tenant_id,
    member_id: identity(member.member_id), session_id: identity(member.session_id),
    display_name: member.display_name }) })
}
function scope(context: MemberContext): string {
  return context.member
    ? `${context.tenant_id}/${context.member.member_id}/${context.member.session_id}`
    : `${context.tenant_id}/unverified`
}

/** Coordinate already server-verified contexts; this is not authentication.
 * The host must display a report only from the ready view. No browser storage.
 */
export function createReportSession(
  loadContext: (signal: AbortSignal) => Promise<unknown>,
  makeSubmission: (context: MemberContext) => ReportSubmission,
) {
  let view: View = { status: 'checking', context: null, submission: null }
  let held: { key: string; submission: ReportSubmission } | null = null
  let generation = 0
  let closed = false
  let cancelPending: (() => void) | undefined
  const listeners = new Set<() => void>()
  function publish(next: View) { view = next; listeners.forEach((listener) => listener()) }
  function discard() {
    ++generation
    cancelPending?.()
    held?.submission.dispose()
    held = null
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
      const mine = ++generation
      cancelPending?.()
      held?.submission.suspend()
      publish({ status: 'checking', context: null, submission: null })
      const controller = new AbortController()
      let timer: ReturnType<typeof setTimeout> | undefined
      let cancel: (() => void) | undefined
      try {
        const raw = await Promise.race([
          loadContext(controller.signal),
          new Promise<never>((_, reject) => {
            cancel = () => { reject(new Error('Session check ended')); controller.abort() }
            cancelPending = cancel
            timer = setTimeout(cancel, 10000)
          }),
        ])
        if (closed || mine !== generation) return
        const context = readContext(raw)
        const key = scope(context)
        if (held?.key !== key) {
          held?.submission.dispose()
          held = null
          held = { key, submission: makeSubmission(context) }
        }
        held.submission.resume()
        publish({ status: 'ready', context, submission: held.submission })
      } catch {
        if (!closed && mine === generation) publish({ status: 'unavailable', context: null, submission: null })
      } finally {
        clearTimeout(timer)
        if (cancelPending === cancel) cancelPending = undefined
      }
    },
    pause() {
      if (closed) return
      ++generation
      cancelPending?.()
      held?.submission.suspend()
      publish({ status: 'checking', context: null, submission: null })
    },
    clear() {
      if (closed) return
      discard()
      publish({ status: 'checking', context: null, submission: null })
    },
    dispose() {
      if (closed) return
      closed = true
      discard()
      publish({ status: 'closed', context: null, submission: null })
      listeners.clear()
    },
  }
}
