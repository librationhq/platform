import { useCallback, useContext, useEffect, useId, useRef, useState } from 'react'

import {
  createHoldToSignStore,
  HOLD_MS,
  type HoldToSignStore,
  useHoldToSignCeremony,
} from './holdToSign'
import { hasVisibleCharacter } from './reason'
import {
  authEpochOf, Drafts, tagAuthError, useAct, useActed, useConsoleRead, useDraft,
  useInFlight, useRefusal,
} from './session'
import { hasGenuinelyVisibleGlyph, visibleOrFallback } from './visibleText'

export { HOLD_MS }

// Wave P (issue 3748 Group 4) — Campus-Wide Stale Tasks panel.
// Mirrors `GET /api/console/stale` (`packages/spine/escalation.py::read_stale_tasks`)
// and paired `POST /api/console/stale/{task_id}/resolve` (`console_api.py`).
// Mounted collapsed so zero fetches and zero form controls appear until
// expanded. Surfaces HTTP 403 and 5xx/network/malformed JSON honestly inside
// the expanded card via `.escrefused` + Refresh while withholding operational
// rows and acts (DON'T 6, Ruling 140). Rows with `task_id === null` (e.g.
// `kind === "appeal_unanswered"`) render factual guidance pointing to the Open
// appeals panel with NO resolve form or hold button. Carries the single F5
// `DRAFT, not locked` mark while unseated.

export type Seat = { handle: string; display_name?: string }

export type StaleTaskRow = {
  task_id: string | null
  card_id: string | null
  kind: string
  opened_at: string | null
  age_minutes: number | null
  appeal_id?: string | null
  held_by?: string | null
}

type StaleListing = { tasks: StaleTaskRow[] }

type StaleState =
  | { kind: 'idle'; seat: string | null }
  | { kind: 'ready'; seat: string | null; openEpoch: number; acted: number; localFiltered?: boolean; data: StaleListing }
  | { kind: 'failed'; seat: string | null; openEpoch: number; message: string }

type StatusNotice = { seat: string | null; text: string }
type StoredActed = { seat: string | null; text: string; seq: number }
type StoredRefusal = { seat: string | null; taskId: string; message: string; seq: number }
type StoredBannerMap = {
  nextSeq: number
  acted: StoredActed | null
  refusals: Record<string, StoredRefusal>
}

const STALE_BANNER_KEY = 'stale:banners'

function emptyBannerMap(): StoredBannerMap {
  return { nextSeq: 0, acted: null, refusals: {} }
}

function parseStoredBannerMap(raw: string | null | undefined): StoredBannerMap {
  if (!raw) return emptyBannerMap()
  try {
    const parsed: unknown = JSON.parse(raw)
    if (parsed === null || typeof parsed !== 'object' || Array.isArray(parsed)) return emptyBannerMap()
    const o = parsed as Record<string, unknown>
    const nextSeq = typeof o.nextSeq === 'number' && Number.isFinite(o.nextSeq) && o.nextSeq >= 0
      ? Math.floor(o.nextSeq)
      : 0
    let acted: StoredActed | null = null
    if (o.acted !== null && typeof o.acted === 'object' && !Array.isArray(o.acted)) {
      const a = o.acted as Record<string, unknown>
      const seat = typeof a.seat === 'string' ? a.seat : a.seat === null ? null : undefined
      if (
        seat !== undefined
        && typeof a.text === 'string'
        && a.text.length > 0
        && typeof a.seq === 'number'
        && Number.isFinite(a.seq)
      ) {
        acted = { seat, text: a.text, seq: a.seq }
      }
    }
    const refusals: Record<string, StoredRefusal> = {}
    if (o.refusals !== null && typeof o.refusals === 'object' && !Array.isArray(o.refusals)) {
      for (const [k, v] of Object.entries(o.refusals as Record<string, unknown>)) {
        if (v === null || typeof v !== 'object' || Array.isArray(v)) continue
        const r = v as Record<string, unknown>
        const seat = typeof r.seat === 'string' ? r.seat : r.seat === null ? null : undefined
        if (
          seat !== undefined
          && typeof r.taskId === 'string'
          && r.taskId === k
          && r.taskId.length > 0
          && typeof r.message === 'string'
          && r.message.length > 0
          && typeof r.seq === 'number'
          && Number.isFinite(r.seq)
        ) {
          refusals[k] = { seat, taskId: r.taskId, message: r.message, seq: r.seq }
        }
      }
    }
    return { nextSeq, acted, refusals }
  } catch {
    // Ignore malformed banner payload.
  }
  return emptyBannerMap()
}

function serializeBannerMap(map: StoredBannerMap): string | null {
  if (map.acted === null && Object.keys(map.refusals).length === 0) return null
  return JSON.stringify(map)
}

function recordActedBanner(store: BannerStore, seat: string | null, text: string): void {
  const cur = parseStoredBannerMap(store.refusal(STALE_BANNER_KEY))
  const seq = cur.nextSeq + 1
  store.setRefusal(
    STALE_BANNER_KEY,
    serializeBannerMap({ nextSeq: seq, acted: { seat, text, seq }, refusals: cur.refusals }),
  )
}

function recordRefusalBanner(
  store: BannerStore,
  seat: string | null,
  taskId: string,
  message: string,
  epoch?: number,
): void {
  const cur = parseStoredBannerMap(store.refusal(STALE_BANNER_KEY))
  const seq = cur.nextSeq + 1
  const nextRefusals: Record<string, StoredRefusal> = { ...cur.refusals }
  nextRefusals[taskId] = { seat, taskId, message, seq }
  store.setRefusal(
    STALE_BANNER_KEY,
    serializeBannerMap({ nextSeq: seq, acted: cur.acted, refusals: nextRefusals }),
    epoch,
  )
}

function clearRefusalBanner(store: BannerStore, taskId: string): void {
  const cur = parseStoredBannerMap(store.refusal(STALE_BANNER_KEY))
  if (!Object.prototype.hasOwnProperty.call(cur.refusals, taskId)) return
  const nextRefusals = { ...cur.refusals }
  delete nextRefusals[taskId]
  store.setRefusal(
    STALE_BANNER_KEY,
    serializeBannerMap({ nextSeq: cur.nextSeq, acted: cur.acted, refusals: nextRefusals }),
  )
}

function clearPresentedBanners(
  store: BannerStore,
  presented: { actedSeq: number | null; refusalSeqs: Map<string, number> },
): void {
  if (presented.actedSeq === null && presented.refusalSeqs.size === 0) return
  const cur = parseStoredBannerMap(store.refusal(STALE_BANNER_KEY))
  let changed = false
  let nextActed = cur.acted
  if (presented.actedSeq !== null && nextActed !== null && nextActed.seq === presented.actedSeq) {
    nextActed = null
    changed = true
  }
  const nextRefusals = { ...cur.refusals }
  for (const [taskId, seq] of presented.refusalSeqs.entries()) {
    const existing = nextRefusals[taskId]
    if (existing && existing.seq === seq) {
      delete nextRefusals[taskId]
      changed = true
    }
  }
  if (changed) {
    store.setRefusal(
      STALE_BANNER_KEY,
      serializeBannerMap({ nextSeq: cur.nextSeq, acted: nextActed, refusals: nextRefusals }),
    )
  }
}

type BannerStore = {
  refusal: (key: string) => string | null | undefined
  setRefusal: (key: string, value: string | null, epoch?: number) => void
  subscribe: (fn: () => void) => () => void
  clear?: () => void
}

function makeLocalBannerStore(): BannerStore & { clear: () => void } {
  const map = new Map<string, string>()
  const subs = new Set<() => void>()
  const notify = () => { for (const fn of subs) fn() }
  return {
    refusal: (k) => map.get(k),
    setRefusal: (k, v) => {
      if (v === null) map.delete(k)
      else map.set(k, v)
      notify()
    },
    subscribe: (fn) => {
      subs.add(fn)
      return () => { subs.delete(fn) }
    },
    clear: () => {
      map.clear()
      notify()
    },
  }
}

type MutationToken = { seat: string | null; gen: number }

const LABEL_RESOLVE = 'Hold to answer this clock'
const CONFIRM = (label: string) => `Confirm: ${label.replace(/^Hold to /, '')}`
const CANCEL = 'Cancel'
const WEIGHT_RESOLVE = 'Closes this open stale clock and seals your reason under your name.'

const by = (seat: Seat) => seat.display_name || seat.handle

function safeId(v: unknown): v is string {
  return typeof v === 'string'
    && v.length > 0
    && !/\s/.test(v)
    && v !== '.'
    && v !== '..'
    && hasGenuinelyVisibleGlyph(v)
}

function isStaleTaskRow(v: unknown): v is StaleTaskRow {
  if (v === null || typeof v !== 'object' || Array.isArray(v)) return false
  const o = v as Record<string, unknown>
  if (
    !Object.hasOwn(o, 'task_id')
    || !Object.hasOwn(o, 'card_id')
    || !Object.hasOwn(o, 'kind')
    || !Object.hasOwn(o, 'opened_at')
    || !Object.hasOwn(o, 'age_minutes')
  ) {
    return false
  }
  if (o.task_id !== null && !safeId(o.task_id)) return false
  if (o.card_id !== null && !safeId(o.card_id)) return false
  if (typeof o.kind !== 'string' || !hasGenuinelyVisibleGlyph(o.kind)) return false
  if (
    o.opened_at !== null
    && (typeof o.opened_at !== 'string' || o.opened_at.trim().length === 0 || Number.isNaN(Date.parse(o.opened_at)))
  ) {
    return false
  }
  if (
    o.age_minutes !== null
    && (typeof o.age_minutes !== 'number' || !Number.isInteger(o.age_minutes))
  ) {
    return false
  }
  if (o.appeal_id !== undefined && o.appeal_id !== null && !safeId(o.appeal_id)) return false
  if (
    o.held_by !== undefined
    && o.held_by !== null
    && (typeof o.held_by !== 'string' || !hasGenuinelyVisibleGlyph(o.held_by))
  ) {
    return false
  }
  return true
}

function isStaleListing(v: unknown): v is StaleListing {
  if (v === null || typeof v !== 'object' || Array.isArray(v)) return false
  const o = v as Record<string, unknown>
  if (!Array.isArray(o.tasks) || !o.tasks.every(isStaleTaskRow)) return false
  const seen = new Set<string>()
  const seenAppeals = new Set<string>()
  for (const row of o.tasks) {
    if (row.task_id !== null) {
      if (seen.has(row.task_id)) return false
      seen.add(row.task_id)
    } else if (row.appeal_id) {
      if (seenAppeals.has(row.appeal_id)) return false
      seenAppeals.add(row.appeal_id)
    }
  }
  return true
}

function formatAgeMinutes(minutes: number): string {
  const mins = Math.max(0, minutes)
  if (mins < 60) return `${mins}m`
  const hours = Math.floor(mins / 60)
  if (hours < 24) return `${hours}h`
  return `${Math.floor(hours / 24)}d`
}

type StaleRowIds = {
  who: string
  id: string
  meta: string
  input: string
  label: string
  act: string
  confirm: string
  cancel: string
}

const staleRowIds = (rowUid: string, taskId: string): StaleRowIds => ({
  who: `stale-task-who-${rowUid}-${taskId}`,
  id: `stale-task-id-${rowUid}-${taskId}`,
  meta: `stale-task-meta-${rowUid}-${taskId}`,
  input: `stale-task-reason-${rowUid}-${taskId}`,
  label: `stale-task-reason-label-${rowUid}-${taskId}`,
  act: `stale-task-act-${rowUid}-${taskId}`,
  confirm: `stale-task-act-${rowUid}-${taskId}-confirm`,
  cancel: `stale-task-act-${rowUid}-${taskId}-cancel`,
})

async function throwRefusal(r: Response, fallback: string): Promise<never> {
  const parsed = await r.json().catch(() => null)
  const detail = typeof parsed?.detail === 'string'
    ? parsed.detail
    : parsed?.detail !== null
      && typeof parsed?.detail === 'object'
      && !Array.isArray(parsed.detail)
      && typeof (parsed.detail as { message?: unknown }).message === 'string'
      ? (parsed.detail as { message: string }).message
      : null
  throw new Error(detail || `${fallback} (${r.status})`)
}

async function assertResolveOk(
  r: Response,
  fallback: string,
  onStatus?: (status: number) => void,
): Promise<void> {
  if (!r.ok) {
    onStatus?.(r.status)
    try {
      await throwRefusal(r, fallback)
    } catch (err) {
      const raw = err instanceof Error ? err.message : ''
      const next = new Error(visibleOrFallback(raw, `${fallback} (${r.status})`))
      tagAuthError(next, r)
      throw next
    }
  }
}

function ResolveStaleAct({
  taskId,
  seat,
  seatEpoch,
  holdStore,
  ids,
  nameIds,
  metaId,
  fallbackRefusal,
  onEdit,
  onMutationStart,
  onMutationEnd,
  onResolved,
  onForbidden,
  onStaleConflict,
}: {
  taskId: string
  seat: Seat
  seatEpoch: number
  holdStore: HoldToSignStore
  ids: StaleRowIds
  nameIds: string
  metaId: string
  fallbackRefusal: string | null
  onEdit: (taskId: string) => void
  onMutationStart: () => MutationToken
  onMutationEnd: (token: MutationToken) => void
  onResolved: (token: MutationToken, taskId: string, message: string) => void
  onForbidden: (token: MutationToken, taskId: string, message: string, epoch?: number) => void
  onStaleConflict: (
    token: MutationToken,
    taskId: string,
    message: string,
    epoch?: number,
    triggerRefresh?: boolean,
  ) => void
}) {
  const route = `/api/console/stale/${encodeURIComponent(taskId)}/resolve`
  const [reason, setReason] = useDraft(`stale:resolve:${taskId}`)
  const answer = useAct(setReason)
  const [sending, once] = useInFlight(route)
  const [refused, setRefused] = useRefusal(route)
  const ready = hasVisibleCharacter(reason)
  const weightId = useId()
  const shownRefusal = refused || fallbackRefusal

  async function submit(): Promise<boolean> {
    setRefused(null)
    onEdit(taskId)
    const token = onMutationStart()
    let status = 0
    try {
      const r = answer(await fetch(
        `/api/console/stale/${encodeURIComponent(taskId)}/resolve`,
        {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ reason }),
        },
      ))
      await assertResolveOk(
        r,
        'the stale task resolution was refused',
        (s) => { status = s },
      )
      onResolved(token, taskId, `Stale clock ${taskId} resolved.`)
      return true
    } catch (err) {
      const raw = err instanceof Error ? err.message : ''
      const msg = visibleOrFallback(raw, 'the stale task resolution was refused')
      const epoch = authEpochOf(err)
      setRefused(msg, epoch)
      if (status === 403) {
        onForbidden(token, taskId, msg, epoch)
      } else if (epoch === undefined) {
        onStaleConflict(token, taskId, msg, epoch, status === 409 || status === 404)
      }
      return false
    } finally {
      onMutationEnd(token)
    }
  }

  async function commitOnce(): Promise<boolean> {
    let accepted = false
    await once(async () => {
      accepted = await submit()
    })
    return accepted
  }

  const ceremony = useHoldToSignCeremony({
    holdMs: HOLD_MS,
    ready,
    busy: sending,
    draftKey: `${taskId}\u0000${reason}`,
    seatEpoch,
    ceremonyKey: `stale:resolve:${taskId}`,
    store: holdStore,
    restoreFocusOnRefusal: true,
    onCommit: commitOnce,
  })

  const small = `answered by ${by(seat)} · reason required · sealed`

  return (
    <div className="escact">
      <label className="reasonlabel" htmlFor={ids.input} id={ids.label}>
        What you did to answer this clock, in your words
      </label>
      <input
        id={ids.input}
        className="reasonin"
        value={reason}
        disabled={sending || ceremony.localSending}
        aria-labelledby={`${nameIds} ${ids.label}`}
        aria-describedby={metaId}
        onChange={(ev) => { setRefused(null); onEdit(taskId); setReason(ev.target.value) }}
      />
      <div className="actrow">
        <button
          type="button"
          id={ids.act}
          className={`fill signhold${ceremony.holding ? ' holding' : ''}`}
          aria-labelledby={`${nameIds} ${ids.act}`}
          aria-describedby={`${metaId} ${weightId}`}
          {...ceremony.holdButtonProps}
        >
          {LABEL_RESOLVE}
          <small>{small}</small>
          <span className="holdring" data-safety-motion aria-hidden="true" />
        </button>
        <p className="wnote" id={weightId}>{WEIGHT_RESOLVE}</p>
        {ceremony.confirming && (
          <div
            role="group"
            aria-labelledby={`${nameIds} ${ids.confirm}`}
            aria-describedby={`${metaId} ${weightId}`}
            className="confirmstep"
            {...ceremony.confirmStepProps}
          >
            <small>{small}</small>{' '}
            <button
              type="button"
              className="fill"
              id={ids.confirm}
              aria-labelledby={`${nameIds} ${ids.confirm}`}
              aria-describedby={`${metaId} ${weightId}`}
              {...ceremony.confirmButtonProps}
            >
              {CONFIRM(LABEL_RESOLVE)}
            </button>{' '}
            <button
              type="button"
              className="quiet"
              id={ids.cancel}
              aria-labelledby={`${nameIds} ${ids.cancel}`}
              {...ceremony.cancelButtonProps}
            >
              {CANCEL}
            </button>
          </div>
        )}
      </div>
      {shownRefusal && (
        <p className="refused" role="status">
          {shownRefusal}
        </p>
      )}
    </div>
  )
}

function NonResolvableStaleRow({ row }: { row: StaleTaskRow }) {
  const isAppeal = row.kind === 'appeal_unanswered'
  return (
    <article className="esc">
      <div className="esckick">
        {isAppeal
          ? 'open appeal escalation · handle in Open appeals'
          : 'open clock · cannot be resolved here'}
      </div>
      <div className="escwho">{row.kind}</div>
      <div className="escmeta">
        {row.appeal_id && (
          <>
            appeal <span className="mono">{row.appeal_id}</span>
            {' · '}
          </>
        )}
        {row.card_id !== null
          ? <>card <span className="mono">{row.card_id}</span></>
          : 'no card'}
        {' · '}
        {row.held_by
          ? <>held by <span className="mono">{row.held_by}</span></>
          : 'unheld'}
        {' · '}
        {row.age_minutes !== null
          ? <>open <span className="mono">{formatAgeMinutes(row.age_minutes)}</span></>
          : 'age unknown'}
      </div>
      <p className="unsigned">
        {isAppeal
          ? 'This escalated appeal has no stale task to resolve here. Answer or take it over in the Open appeals panel.'
          : 'This entry has no stale task identifier and cannot be resolved through stale-task resolution.'}
      </p>
    </article>
  )
}

function ResolvableStaleRow({
  row,
  taskId,
  seat,
  seatEpoch,
  holdStore,
  fallbackRefusal,
  onEdit,
  onMutationStart,
  onMutationEnd,
  onResolved,
  onForbidden,
  onStaleConflict,
}: {
  row: StaleTaskRow
  taskId: string
  seat: Seat | null
  seatEpoch: number
  holdStore: HoldToSignStore
  fallbackRefusal: string | null
  onEdit: (taskId: string) => void
  onMutationStart: () => MutationToken
  onMutationEnd: (token: MutationToken) => void
  onResolved: (token: MutationToken, taskId: string, message: string) => void
  onForbidden: (token: MutationToken, taskId: string, message: string, epoch?: number) => void
  onStaleConflict: (
    token: MutationToken,
    taskId: string,
    message: string,
    epoch?: number,
    triggerRefresh?: boolean,
  ) => void
}) {
  const rowUid = useId()
  const ids = staleRowIds(rowUid, taskId)
  const nameIds = `${ids.who} ${ids.id}`

  return (
    <article className="esc">
      <div className="esckick">
        {row.kind === 'handoff_unconfirmed'
          ? 'open clock · handoff went unconfirmed past cadence'
          : 'open clock · stale task'}
      </div>
      <div className="escwho" id={ids.who}>{row.kind}</div>
      <div className="escmeta" id={ids.meta}>
        <span className="mono" id={ids.id}>{taskId}</span>
        {' · '}
        {row.card_id !== null
          ? <>card <span className="mono">{row.card_id}</span></>
          : 'no card'}
        {' · '}
        {row.age_minutes !== null
          ? <>open <span className="mono">{formatAgeMinutes(row.age_minutes)}</span></>
          : 'age unknown'}
      </div>
      {seat ? (
        <ResolveStaleAct
          taskId={taskId}
          seat={seat}
          seatEpoch={seatEpoch}
          holdStore={holdStore}
          ids={ids}
          nameIds={nameIds}
          metaId={ids.meta}
          fallbackRefusal={fallbackRefusal}
          onEdit={onEdit}
          onMutationStart={onMutationStart}
          onMutationEnd={onMutationEnd}
          onResolved={onResolved}
          onForbidden={onForbidden}
          onStaleConflict={onStaleConflict}
        />
      ) : (
        <p className="unsigned">Sign in to answer this clock.</p>
      )}
    </article>
  )
}

export function StaleTasks({ seat = null }: { seat?: Seat | null }) {
  const read = useConsoleRead()
  const outerDrafts = useContext(Drafts)
  const [fallbackDrafts] = useState(makeLocalBannerStore)
  const bannerStore: BannerStore = outerDrafts || fallbackDrafts
  const bannerStoreRef = useRef(bannerStore)
  bannerStoreRef.current = bannerStore
  const [, setBannerTick] = useState(0)
  const shownBanner = bannerStore.refusal(STALE_BANNER_KEY)
  const shownBannerRef = useRef(shownBanner)
  shownBannerRef.current = shownBanner
  const seatKey = seat ? seat.handle : null
  const seatEpochRef = useRef<{ seat: string | null; epoch: number }>({ seat: seatKey, epoch: 0 })
  if (seatEpochRef.current.seat !== seatKey) {
    seatEpochRef.current = { seat: seatKey, epoch: seatEpochRef.current.epoch + 1 }
  }
  const seatEpoch = seatEpochRef.current.epoch
  const [holdStore, setHoldStore] = useState<HoldToSignStore>(() => createHoldToSignStore())
  const holdStoreDisposedRef = useRef(false)
  const [acted, markActed] = useActed('stale-tasks')
  const [open, setOpen] = useState(false)
  const [openEpoch, setOpenEpoch] = useState(0)
  const [state, setState] = useState<StaleState>({ kind: 'idle', seat: seatKey })
  const [loading, setLoading] = useState(false)
  const [reReadPending, setReReadPending] = useState(false)
  const [refreshSeq, setRefreshSeq] = useState(0)
  const [refreshNotice, setRefreshNotice] = useState<StatusNotice | null>(null)
  const [activeMutations, setActiveMutations] = useState(0)
  const reqSeq = useRef(0)
  const unmounted = useRef(false)
  const openRef = useRef(open)
  openRef.current = open
  const openEpochRef = useRef(openEpoch)
  openEpochRef.current = openEpoch
  const prevSeatRef = useRef<string | null>(seatKey)
  const activeSeatRef = useRef<string | null>(seatKey)
  activeSeatRef.current = seatKey
  const sessionGenRef = useRef(0)
  const actedRef = useRef(acted)
  actedRef.current = acted
  const localExpectedActedRef = useRef<number | null>(null)
  const activeMutationsRef = useRef(0)
  const pendingReReadRef = useRef(false)
  const pendingConflictRefreshRef = useRef(false)
  const pendingForbiddenClearRef = useRef(false)
  const presentedBannerRef = useRef<{ actedSeq: number | null; refusalSeqs: Map<string, number> }>({
    actedSeq: null,
    refusalSeqs: new Map(),
  })
  const focusTargetRef = useRef<'none' | 'status' | 'refresh' | 'refusal'>('none')
  const statusRef = useRef<HTMLParagraphElement | null>(null)
  const failedRef = useRef<HTMLParagraphElement | null>(null)
  const panelRefusalRef = useRef<HTMLParagraphElement | null>(null)
  const refreshBtnRef = useRef<HTMLButtonElement | null>(null)

  // The store tells its subscribers of every keystroke in every console box: draw the
  // rows again only when the one value this panel reads from it has changed.
  useEffect(() => {
    const follow = () => {
      if (bannerStore.refusal(STALE_BANNER_KEY) !== shownBannerRef.current) setBannerTick((n) => n + 1)
    }
    follow()
    return bannerStore.subscribe(follow)
  }, [bannerStore])

  useEffect(() => {
    if (holdStoreDisposedRef.current) {
      holdStoreDisposedRef.current = false
      setHoldStore(createHoldToSignStore())
      return
    }
    return () => {
      holdStoreDisposedRef.current = true
      holdStore.dispose()
    }
  }, [holdStore])

  useEffect(() => {
    unmounted.current = false
    return () => {
      unmounted.current = true
      reqSeq.current += 1
      clearPresentedBanners(bannerStoreRef.current, presentedBannerRef.current)
      presentedBannerRef.current = { actedSeq: null, refusalSeqs: new Map() }
    }
  }, [])

  useEffect(() => {
    if (prevSeatRef.current !== seatKey) {
      prevSeatRef.current = seatKey
      sessionGenRef.current += 1
      reqSeq.current += 1
      activeMutationsRef.current = 0
      localExpectedActedRef.current = null
      pendingReReadRef.current = false
      pendingConflictRefreshRef.current = false
      pendingForbiddenClearRef.current = false
      presentedBannerRef.current = { actedSeq: null, refusalSeqs: new Map() }
      focusTargetRef.current = 'none'
      if (!outerDrafts) fallbackDrafts.clear()
      setActiveMutations(0)
      setRefreshNotice(null)
      setReReadPending(false)
      setState({ kind: 'idle', seat: seatKey })
      setLoading(false)
    }
    if (!open) {
      reqSeq.current += 1
      setLoading(false)
      return
    }
    const forSeat = seatKey
    const forGen = sessionGenRef.current
    const forOpenEpoch = openEpoch
    const forActed = acted
    const seq = ++reqSeq.current
    setLoading(true)
    read('/api/console/stale')
      .then(async (r) => {
        if (
          unmounted.current
          || !openRef.current
          || openEpochRef.current !== forOpenEpoch
          || seq !== reqSeq.current
          || activeSeatRef.current !== forSeat
          || sessionGenRef.current !== forGen
        ) {
          return
        }
        if (!r.ok) {
          try {
            await throwRefusal(r, 'the stale tasks read failed')
          } catch (err) {
            const raw = err instanceof Error ? err.message : ''
            throw new Error(visibleOrFallback(raw, `the stale tasks read failed (${r.status})`))
          }
        }
        const body: unknown = await r.json().catch(() => null)
        if (
          unmounted.current
          || !openRef.current
          || openEpochRef.current !== forOpenEpoch
          || seq !== reqSeq.current
          || activeSeatRef.current !== forSeat
          || sessionGenRef.current !== forGen
        ) {
          return
        }
        if (!isStaleListing(body)) {
          setState({
            kind: 'failed',
            seat: forSeat,
            openEpoch: forOpenEpoch,
            message: 'the stale tasks read answered with an incomplete record',
          })
          setReReadPending(false)
          setLoading(false)
          return
        }
        if (focusTargetRef.current === 'refresh') {
          setRefreshNotice({ seat: forSeat, text: 'Stale tasks refreshed.' })
        }
        if (localExpectedActedRef.current === forActed) {
          localExpectedActedRef.current = null
        }
        setState({ kind: 'ready', seat: forSeat, openEpoch: forOpenEpoch, acted: forActed, data: body })
        setReReadPending(false)
        setLoading(false)
      })
      .catch((err: unknown) => {
        if (
          unmounted.current
          || !openRef.current
          || openEpochRef.current !== forOpenEpoch
          || seq !== reqSeq.current
          || activeSeatRef.current !== forSeat
          || sessionGenRef.current !== forGen
        ) {
          return
        }
        const raw = err instanceof Error ? err.message : ''
        setState({
          kind: 'failed',
          seat: forSeat,
          openEpoch: forOpenEpoch,
          message: visibleOrFallback(raw, 'the stale tasks read failed'),
        })
        setReReadPending(false)
        setLoading(false)
      })
    return () => {
      if (reqSeq.current === seq) reqSeq.current += 1
    }
  }, [open, openEpoch, seatKey, acted, refreshSeq, read, outerDrafts, fallbackDrafts])

  const matchedState: StaleState = state.seat === seatKey
    ? state
    : { kind: 'idle', seat: seatKey }

  const bannerMap = parseStoredBannerMap(shownBanner)
  const matchedActed = bannerMap.acted !== null && bannerMap.acted.seat === seatKey
    ? bannerMap.acted
    : null
  const matchedRefusals = Object.values(bannerMap.refusals).filter((r) => r.seat === seatKey)

  const isSettledForActed = matchedState.kind === 'ready'
    && matchedState.openEpoch === openEpoch
    && matchedState.acted === acted
  const isLocalFilteredTransition = matchedState.kind === 'ready'
    && matchedState.openEpoch === openEpoch
    && matchedState.localFiltered === true
    && (reReadPending || activeMutations > 0 || localExpectedActedRef.current === acted)
  const isFailedForOpen = matchedState.kind === 'failed' && matchedState.openEpoch === openEpoch

  useEffect(() => {
    if (matchedActed === null && matchedRefusals.length === 0) {
      presentedBannerRef.current = { actedSeq: null, refusalSeqs: new Map() }
      return
    }
    if (open && !loading && !reReadPending && isSettledForActed) {
      const nextRefusalSeqs = new Map<string, number>()
      for (const r of matchedRefusals) nextRefusalSeqs.set(r.taskId, r.seq)
      presentedBannerRef.current = {
        actedSeq: matchedActed ? matchedActed.seq : null,
        refusalSeqs: nextRefusalSeqs,
      }
    }
  }, [open, loading, reReadPending, isSettledForActed, matchedActed, matchedRefusals])

  useEffect(() => {
    const target = focusTargetRef.current
    if (target === 'none' || loading || reReadPending) return
    if (!isSettledForActed && !isFailedForOpen) return
    focusTargetRef.current = 'none'
    const at = document.activeElement
    const canMoveFocus = !at || at === document.body || at === refreshBtnRef.current
    if (!canMoveFocus) return
    if (target === 'refusal') {
      if (panelRefusalRef.current) panelRefusalRef.current.focus()
      else if (failedRef.current) failedRef.current.focus()
      else refreshBtnRef.current?.focus()
    } else if (isFailedForOpen) {
      if (failedRef.current) failedRef.current.focus()
      else refreshBtnRef.current?.focus()
    } else if (statusRef.current && hasGenuinelyVisibleGlyph(statusRef.current.textContent || '')) {
      statusRef.current.focus()
    } else {
      refreshBtnRef.current?.focus()
    }
  }, [matchedState, isSettledForActed, isFailedForOpen, loading, reReadPending])

  const handleMutationStart = useCallback((): MutationToken => {
    const token: MutationToken = { seat: activeSeatRef.current, gen: sessionGenRef.current }
    activeMutationsRef.current += 1
    setActiveMutations(activeMutationsRef.current)
    return token
  }, [])

  const handleMutationEnd = useCallback((token: MutationToken) => {
    if (token.seat !== activeSeatRef.current || token.gen !== sessionGenRef.current) {
      return
    }
    if (unmounted.current) {
      activeMutationsRef.current = Math.max(0, activeMutationsRef.current - 1)
      if (pendingReReadRef.current || pendingConflictRefreshRef.current) {
        pendingReReadRef.current = false
        pendingConflictRefreshRef.current = false
        pendingForbiddenClearRef.current = false
        markActed()
      }
      return
    }
    activeMutationsRef.current = Math.max(0, activeMutationsRef.current - 1)
    setActiveMutations(activeMutationsRef.current)
    if (activeMutationsRef.current === 0) {
      const wasForbiddenClear = pendingForbiddenClearRef.current
      if (pendingForbiddenClearRef.current) {
        pendingForbiddenClearRef.current = false
        setState({ kind: 'idle', seat: token.seat })
      }
      if (pendingReReadRef.current || pendingConflictRefreshRef.current) {
        pendingReReadRef.current = false
        pendingConflictRefreshRef.current = false
        if (!wasForbiddenClear) {
          localExpectedActedRef.current = actedRef.current + 1
        }
        markActed()
      }
    }
  }, [markActed])

  const handleResolved = useCallback((token: MutationToken, taskId: string, message: string) => {
    if (token.seat !== activeSeatRef.current || token.gen !== sessionGenRef.current) {
      return
    }
    recordActedBanner(bannerStoreRef.current, token.seat, message)
    if (unmounted.current) {
      markActed()
      return
    }
    pendingForbiddenClearRef.current = false
    setRefreshNotice(null)
    setReReadPending(true)
    setState((prev) => {
      if (prev.kind !== 'ready' || prev.seat !== token.seat) return prev
      return {
        kind: 'ready',
        seat: prev.seat,
        openEpoch: prev.openEpoch,
        acted: prev.acted,
        localFiltered: true,
        data: { tasks: prev.data.tasks.filter((row) => row.task_id !== taskId) },
      }
    })
    focusTargetRef.current = 'status'
    pendingReReadRef.current = true
  }, [markActed])

  const handleForbidden = useCallback((
    token: MutationToken,
    taskId: string,
    message: string,
    epoch?: number,
  ) => {
    if (token.seat !== activeSeatRef.current || token.gen !== sessionGenRef.current) {
      return
    }
    recordRefusalBanner(bannerStoreRef.current, token.seat, taskId, message, epoch)
    if (unmounted.current) {
      markActed()
      return
    }
    setRefreshNotice(null)
    setReReadPending(true)
    focusTargetRef.current = 'refusal'
    pendingReReadRef.current = true
    pendingForbiddenClearRef.current = true
  }, [markActed])

  const handleStaleConflict = useCallback((
    token: MutationToken,
    taskId: string,
    message: string,
    epoch?: number,
    triggerRefresh = true,
  ) => {
    if (token.seat !== activeSeatRef.current || token.gen !== sessionGenRef.current) {
      return
    }
    recordRefusalBanner(bannerStoreRef.current, token.seat, taskId, message, epoch)
    if (unmounted.current) {
      markActed()
      return
    }
    if (!triggerRefresh) return
    setRefreshNotice(null)
    setReReadPending(true)
    setState((prev) => {
      if (prev.kind !== 'ready' || prev.seat !== token.seat) return prev
      return { ...prev, localFiltered: true }
    })
    focusTargetRef.current = 'refusal'
    pendingConflictRefreshRef.current = true
  }, [markActed])

  const handleRowEdit = useCallback((taskId: string) => {
    clearRefusalBanner(bannerStoreRef.current, taskId)
  }, [])

  const handleRefresh = useCallback(() => {
    if (activeMutationsRef.current > 0) return
    setRefreshNotice(null)
    bannerStoreRef.current.setRefusal(STALE_BANNER_KEY, null)
    presentedBannerRef.current = { actedSeq: null, refusalSeqs: new Map() }
    focusTargetRef.current = 'refresh'
    setRefreshSeq((n) => n + 1)
  }, [])

  const tasks = isSettledForActed || isLocalFilteredTransition ? matchedState.data.tasks : null
  const shownStatusNotice = (matchedActed ? matchedActed.text : '')
    || (refreshNotice !== null && refreshNotice.seat === seatKey ? refreshNotice.text : '')
  const unmountedPanelRefusals = matchedRefusals.filter(
    (r) => !(tasks !== null && tasks.some((row) => row.task_id === r.taskId))
      && (!isFailedForOpen || !matchedState.message.includes(r.message)),
  )

  return (
    <section className="holds" aria-label="Campus-wide stale tasks">
      <details
        className="card esccard"
        open={open}
        onToggle={(ev) => {
          const nextOpen = ev.currentTarget.open
          if (nextOpen === openRef.current) return
          openRef.current = nextOpen
          reqSeq.current += 1
          setReReadPending(false)
          pendingForbiddenClearRef.current = false
          localExpectedActedRef.current = null
          setState({ kind: 'idle', seat: seatKey })
          if (!nextOpen) {
            setRefreshNotice(null)
            if (
              presentedBannerRef.current.actedSeq !== null
              || presentedBannerRef.current.refusalSeqs.size > 0
            ) {
              clearPresentedBanners(bannerStoreRef.current, presentedBannerRef.current)
            }
            presentedBannerRef.current = { actedSeq: null, refusalSeqs: new Map() }
            focusTargetRef.current = 'none'
            setLoading(false)
          } else {
            const nextEpoch = openEpochRef.current + 1
            openEpochRef.current = nextEpoch
            setOpenEpoch(nextEpoch)
            setLoading(true)
          }
          setOpen(nextOpen)
        }}
      >
        <summary>Stale tasks</summary>
        {open && (
          <>
            <p className="exportnote">DRAFT, not locked</p>
            <div className="actrow">
              <button
                type="button"
                className="quiet"
                ref={refreshBtnRef}
                disabled={loading || activeMutations > 0 || reReadPending}
                onClick={handleRefresh}
              >
                Refresh
              </button>
            </div>
            <p role="status" aria-live="polite" tabIndex={-1} ref={statusRef}>
              {shownStatusNotice}
            </p>
            {unmountedPanelRefusals.map((refusal, idx) => (
              <p
                key={`stale-refusal:${refusal.taskId}`}
                className="escrefused"
                role="status"
                tabIndex={-1}
                ref={idx === 0 ? panelRefusalRef : undefined}
              >
                {refusal.message}
              </p>
            ))}
            {isFailedForOpen && (
              <p className="escrefused" role="status" tabIndex={-1} ref={failedRef}>
                <b>Stale tasks could not be read</b>
                {` — ${matchedState.message}`}
              </p>
            )}
            {!loading && !reReadPending && isSettledForActed && matchedState.data.tasks.length === 0 && (
              <p className="esccalm">No open stale tasks across the campus.</p>
            )}
            {tasks !== null && tasks.length > 0 && (
              <div>
                <div className="escwhat">
                  {`${tasks.length} open stale ${tasks.length === 1 ? 'clock' : 'clocks'}`}
                </div>
                {tasks.map((row, idx) => (
                  row.task_id !== null ? (
                    <ResolvableStaleRow
                      key={`task:${row.task_id}`}
                      row={row}
                      taskId={row.task_id}
                      seat={seat}
                      seatEpoch={seatEpoch}
                      holdStore={holdStore}
                      fallbackRefusal={
                        bannerMap.refusals[row.task_id] && bannerMap.refusals[row.task_id].seat === seatKey
                          ? bannerMap.refusals[row.task_id].message
                          : null
                      }
                      onEdit={handleRowEdit}
                      onMutationStart={handleMutationStart}
                      onMutationEnd={handleMutationEnd}
                      onResolved={handleResolved}
                      onForbidden={handleForbidden}
                      onStaleConflict={handleStaleConflict}
                    />
                  ) : (
                    <NonResolvableStaleRow
                      key={row.appeal_id ? `appeal:${row.appeal_id}` : `unresolvable:${idx}`}
                      row={row}
                    />
                  )
                ))}
              </div>
            )}
          </>
        )}
      </details>
    </section>
  )
}
