export type ReportRequest = Readonly<{
  request_id: string
  reporter_ref: string | null
  content_text: string
  affirmative_emergency_request: boolean
}>

export type ReportReceipt = {
  receipt_id: string
  receipt_generation: 'r3-intake-receipt/v1'
  disposition: 'admitted' | 'queued'
  admission_state: 'admitted' | 'overflowed' | 'pending' | 'unavailable'
  card_id: string | null
  report_id: string | null
  emergency_redirect: boolean
}

type Snapshot = {
  phase: 'editing' | 'preparation_failed' | 'sending' | 'uncertain' | 'received'
  text: string
  affirmative: boolean
  request: ReportRequest | null
  receipt: ReportReceipt | null
  earlierUnconfirmed: boolean
  inputRejected: boolean
}

const uuid = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i

/** Match the API's Unicode code-point limit without truncating the draft. */
export function reportTextTooLong(text: string): boolean {
  let count = 0
  for (const _ of text) {
    if (++count > 20000) return true
  }
  return false
}

function readReceipt(value: unknown, requestId: string): ReportReceipt {
  if (!value || typeof value !== 'object') throw new Error('Invalid receipt')
  const v = value as Record<string, unknown>
  const admitted = v.admission_state === 'admitted'
  if (v.receipt_generation !== 'r3-intake-receipt/v1'
      || typeof v.receipt_id !== 'string' || !uuid.test(v.receipt_id)
      || typeof v.emergency_redirect !== 'boolean'
      || typeof v.admission_state !== 'string'
      || !['admitted', 'overflowed', 'pending', 'unavailable'].includes(v.admission_state)
      || v.disposition !== (admitted ? 'admitted' : 'queued')
      || (v.request_id !== undefined && v.request_id !== requestId)
      || (admitted
        ? typeof v.card_id !== 'string' || !uuid.test(v.card_id)
          || typeof v.report_id !== 'string' || !uuid.test(v.report_id)
        : v.card_id !== null || v.report_id !== null)) throw new Error('Invalid receipt')
  return {
    receipt_id: v.receipt_id,
    receipt_generation: 'r3-intake-receipt/v1',
    disposition: admitted ? 'admitted' : 'queued',
    admission_state: v.admission_state as ReportReceipt['admission_state'],
    card_id: v.card_id as string | null,
    report_id: v.report_id as string | null,
    emergency_redirect: v.emergency_redirect,
  }
}

/** One in-memory submission survives route remounts, not a reload or tab close.
 * No narrative, contact, request digest or receipt is written to browser storage.
 * Its frozen external input survives an uncertain response without re-enrichment.
 */
export function createReportSubmission(
  transport: typeof fetch = (...args) => fetch(...args),
  newId: () => string = () => crypto.randomUUID(),
  context?: Readonly<{ reporterRef: string | null; expectedScope: string }>,
) {
  const reporterRef = context ? context.reporterRef : 'member-demo@example.edu'
  const expectedScope = context?.expectedScope
  let state: Snapshot = {
    phase: 'editing', text: '', affirmative: false, request: null,
    receipt: null, earlierUnconfirmed: false, inputRejected: false,
  }
  const listeners = new Set<() => void>()
  let active = true
  let disposed = false
  let cancelPending: (() => void) | undefined
  function publish(next: Snapshot) {
    state = next
    listeners.forEach((listener) => listener())
  }
  return {
    getSnapshot: () => state,
    subscribe(listener: () => void) {
      if (disposed) return () => {}
      listeners.add(listener)
      return () => { listeners.delete(listener) }
    },
    suspend() { active = false },
    resume() { if (!disposed) active = true },
    dispose() {
      if (disposed) return
      disposed = true
      active = false
      cancelPending?.()
      publish({ phase: 'editing', text: '', affirmative: false, request: null,
        receipt: null, earlierUnconfirmed: false, inputRejected: false })
      listeners.clear()
    },
    edit(text: string, affirmative: boolean) {
      if (!active || disposed) return
      if (state.phase !== 'editing' && state.phase !== 'preparation_failed') return
      publish({ ...state, phase: 'editing', text, affirmative })
    },
    startAnother() {
      if (!active || disposed) return
      if (state.phase !== 'received' && state.phase !== 'uncertain') return
      const keepDraft = state.phase === 'uncertain' && state.inputRejected
      publish({ phase: 'editing', text: keepDraft ? state.text : '',
        affirmative: keepDraft && state.affirmative, request: null, receipt: null,
        earlierUnconfirmed: state.earlierUnconfirmed || state.phase === 'uncertain',
        inputRejected: false })
    },
    async send() {
      if (!active || disposed) return
      if (state.phase === 'sending' || state.phase === 'received') return
      if (reportTextTooLong(state.text) || (!state.text.trim() && !state.affirmative)) return
      let request = state.request
      if (!request) {
        try {
          const request_id = newId()
          if (!uuid.test(request_id)) throw new Error('Invalid request identity')
          request = Object.freeze({ request_id, reporter_ref: reporterRef,
            content_text: state.affirmative && !state.text.trim() ? '' : state.text,
            affirmative_emergency_request: state.affirmative })
        } catch {
          publish({ ...state, phase: 'preparation_failed' })
          return
        }
      }
      publish({ ...state, phase: 'sending', request })
      let timer: ReturnType<typeof setTimeout> | undefined
      let cancel: (() => void) | undefined
      let inputRejected = state.inputRejected
      try {
        const controller = new AbortController()
        const receipt = await Promise.race([
          (async () => {
            const response = await transport('/api/reports', {
              method: 'POST', credentials: 'same-origin', redirect: 'error',
              headers: { 'Content-Type': 'application/json',
                ...(expectedScope ? { 'X-Libration-Report-Scope': expectedScope } : {}) },
              body: JSON.stringify(request), signal: controller.signal,
            })
            if (!response.ok) {
              if (response.status === 422) inputRejected = true
              throw new Error('No acceptance confirmation')
            }
            return readReceipt(await response.json(), request.request_id)
          })(),
          new Promise<never>((_, reject) => {
            cancel = () => {
              clearTimeout(timer)
              reject(new Error('Submission scope ended'))
              controller.abort()
            }
            cancelPending = cancel
            timer = setTimeout(() => {
              reject(new Error('No acceptance confirmation'))
              controller.abort()
            }, 30000)
          }),
        ])
        if (state.request === request) publish({ ...state, phase: 'received', receipt,
          text: '', request: null, inputRejected: false })
      } catch {
        if (state.request === request) publish({ ...state, phase: 'uncertain', inputRejected })
      } finally {
        clearTimeout(timer)
        if (cancelPending === cancel) cancelPending = undefined
      }
    },
  }
}

export type ReportSubmission = ReturnType<typeof createReportSubmission>
export const reportSubmission = createReportSubmission()
