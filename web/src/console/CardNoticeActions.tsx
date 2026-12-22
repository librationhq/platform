import {
  useCallback, useContext, useEffect, useId, useLayoutEffect, useMemo, useRef, useState,
} from 'react'

import {
  type CardBannerEntry, type CardBannerKind, type CardBannerStore, type CardNoticeActKind,
  cardBannersStorageKey, clearCardBanners, dismissCardBanner, isPlainObject, makeCardBannerKey,
  parseCardNoticesWire, readCardBanners, recordCardBanner, selectApprovedNotices,
  selectEditableNotices,
} from './cardNoticeBanner'
import type { CardNotice } from './CaseRoom'
import {
  createHoldToSignStore, HOLD_MS, type HoldToSignStore, useHoldToSignCeremony,
} from './holdToSign'
import { hasVisibleCharacter } from './reason'
import {
  type DraftStore, authEpochOf, Drafts, tagAuthError, useAct, useActed, useConsoleRead,
  useDraft, useInFlight, useRefusal, useSeatMemory,
} from './session'
import { visibleOrFallback } from './visibleText'

// Wave J (issue 3747, PR B1 v2) — Quiet Cockpit Notice Action Controls
// (Founder Ruling B2 + Standing F5). Mounted below `<CaseRoom>` inside
// `<SessionRead>` when a card is open:
//   1. Withdraw approved notice   POST /api/console/notices/{notice_id}/withdraw
//   2. Draft instruction line     POST /api/console/notices/{notice_id}/instruction
// Routine operator labels only under Standing F5 (`DRAFT, not locked`), shared
// house 900ms `useHoldToSignCeremony` (`data-safety-motion` + Confirm/Cancel
// step + remount-persistent `HoldToSignStore`), `useDraft`/`useAct`/
// `useInFlight`/`useRefusal` (DON'T 6), strict payloads.

export { HOLD_MS }

const DRAFT_MARK = 'DRAFT, not locked'

export type Seat = { handle: string; display_name?: string }
type ReadOutcome<T> =
  | { kind: 'ok'; data: T }
  | { kind: 'forbidden' | 'not_found' | 'failed'; message: string }
type CardActionSnapshot = {
  cardId: string; seatHandle: string; openEpoch: number
  acted: number; caseRoomActed: number; holdsActed: number
  notices: ReadOutcome<CardNotice[]>
}
type PresentedUnmountedRefusal = { seq: number; url: string; text: string }
type HoldNamed = { act: string; name: string }
type NoticeActProps = {
  notice: CardNotice; seat: Seat
  seatSessionGen: number
  seatSessionGenRef: { current: number }
  holdToSignStore: HoldToSignStore
  onOutcome: (
    kind: CardBannerKind,
    act: CardNoticeActKind,
    targetId: string | null,
    message: string,
    expectedGen?: number,
    shouldRefresh?: boolean,
  ) => void
  onDismissBanner: (act: CardNoticeActKind, targetId?: string | null, expectedGen?: number) => void
}
type HoldToSignProps = {
  ready: boolean; sending: boolean; seatEpoch: number; draftKey: string
  ceremonyKey: string; holdToSignStore: HoldToSignStore
  label: string; small: string; weight: string; named?: HoldNamed
  onCommit: () => Promise<boolean>
}

const CONFIRM = (label: string) => `Confirm: ${label.replace(/^Hold to /, '')}`
const signerName = (seat: Seat): string => seat.display_name || seat.handle

const refusalBannerStore = (store: DraftStore): CardBannerStore => ({
  get: (key) => store.refusal(key) || '',
  set: (key, value) => { store.setRefusal(key, value ? value : null) },
})

function noticeActionUrl(act: CardNoticeActKind, targetId: string | null): string | null {
  if (!targetId) return null
  if (act === 'withdraw') return `/api/console/notices/${encodeURIComponent(targetId)}/withdraw`
  if (act === 'instruction') return `/api/console/notices/${encodeURIComponent(targetId)}/instruction`
  return null
}

function clearPresentedRefusal(store: DraftStore, ref: PresentedUnmountedRefusal): void {
  if (!store.sending(ref.url) && store.refusal(ref.url) === ref.text) store.setRefusal(ref.url, null)
}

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

async function readErrorSentence(r: Response, fallback: string): Promise<string> {
  try {
    await throwRefusal(r, fallback)
    return `${fallback} (${r.status})`
  } catch (err) {
    return visibleOrFallback((err as Error).message, `${fallback} (${r.status})`)
  }
}

async function postAction({
  url,
  payload,
  fallback,
  answer,
  onStatus,
}: {
  url: string
  payload: Record<string, unknown>
  fallback: string
  answer: (r: Response) => Response
  onStatus?: (status: number) => void
}): Promise<Record<string, unknown> | null> {
  let raw: Response
  try {
    raw = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    })
  } catch (err) {
    throw new Error(visibleOrFallback((err as Error)?.message, fallback))
  }
  const r = answer(raw)
  if (!r.ok) {
    onStatus?.(r.status)
    try {
      await throwRefusal(r, fallback)
    } catch (err) {
      const next = new Error(visibleOrFallback((err as Error)?.message, `${fallback} (${r.status})`))
      tagAuthError(next, r)
      throw next
    }
  }
  const body: unknown = await r.json().catch(() => null)
  return isPlainObject(body) ? body : null
}

// ── Shared Hold-to-Sign + accessible Confirm/Cancel ceremony shell ──────────

function HoldToSign({
  ready, sending, seatEpoch, draftKey, ceremonyKey, holdToSignStore, label, small, weight, named, onCommit,
}: HoldToSignProps) {
  const weightId = useId()
  const ceremony = useHoldToSignCeremony({
    ready,
    busy: sending,
    draftKey,
    seatEpoch,
    ceremonyKey,
    store: holdToSignStore,
    onCommit,
  })
  const confirmId = named ? `${named.act}-confirm` : undefined
  const cancelId = named ? `${named.act}-cancel` : undefined

  return (
    <div className="actrow">
      <button
        type="button"
        id={named ? named.act : undefined}
        className={`fill signhold${ceremony.holding ? ' holding' : ''}`}
        aria-labelledby={named ? `${named.name} ${named.act}` : undefined}
        aria-describedby={weightId}
        {...ceremony.holdButtonProps}
      >
        {label}
        <small>{small}</small>
        <span className="holdring" data-safety-motion aria-hidden="true" />
      </button>
      <p className="wnote" id={weightId}>{weight}</p>
      {ceremony.confirming && (
        <div
          role="group"
          aria-label={named ? undefined : CONFIRM(label)}
          aria-labelledby={named && confirmId ? `${named.name} ${confirmId}` : undefined}
          aria-describedby={weightId}
          className="confirmstep"
          {...ceremony.confirmStepProps}
        >
          <small>{small}</small>{' '}
          <button
            type="button"
            className="fill"
            id={confirmId}
            aria-labelledby={named && confirmId ? `${named.name} ${confirmId}` : undefined}
            aria-describedby={weightId}
            {...ceremony.confirmButtonProps}
          >
            {CONFIRM(label)}
          </button>{' '}
          <button
            type="button"
            className="quiet"
            id={cancelId}
            aria-labelledby={named && cancelId ? `${named.name} ${cancelId}` : undefined}
            {...ceremony.cancelButtonProps}
          >
            Cancel
          </button>
        </div>
      )}
    </div>
  )
}

// ── Control 1: Withdraw approved notice ─────────────────────────────────────

function WithdrawNoticeAct({
  notice, seat, seatSessionGen, seatSessionGenRef, holdToSignStore, onOutcome, onDismissBanner,
}: NoticeActProps) {
  const url = `/api/console/notices/${encodeURIComponent(notice.notice_id)}/withdraw`
  const [reason, setReason] = useDraft(`cna:withdraw:${notice.notice_id}`)
  const answer = useAct(setReason)
  const [sending, once] = useInFlight(url)
  const [refused, setRefused] = useRefusal(url)
  const ready = hasVisibleCharacter(reason) && !sending

  const inputId = `cna-withdraw-reason-${notice.notice_id}`
  const labelId = `cna-withdraw-reason-label-${notice.notice_id}`
  const whoId = `cna-withdraw-who-${notice.notice_id}`
  const actId = `cna-withdraw-act-${notice.notice_id}`

  async function commit(): Promise<boolean> {
    const capturedGen = seatSessionGenRef.current
    let accepted = false
    await once(async () => {
      if (seatSessionGenRef.current !== capturedGen) return
      setRefused(null)
      onDismissBanner('withdraw', notice.notice_id, capturedGen)
      let status = 0
      try {
        await postAction({
          url, payload: { reason }, fallback: 'the withdrawal was refused',
          answer: (r) => {
            if (seatSessionGenRef.current === capturedGen) return answer(r)
            if (r.ok) setReason('')
            return r
          },
          onStatus: (s) => { status = s },
        })
        if (seatSessionGenRef.current !== capturedGen) return
        accepted = true
        onOutcome(
          'confirmed', 'withdraw', notice.notice_id,
          `Notice withdrawn (${notice.notice_id}) by ${signerName(seat)}.`,
          capturedGen,
          true,
        )
      } catch (err) {
        if (seatSessionGenRef.current !== capturedGen) return
        const msg = visibleOrFallback((err as Error)?.message, 'the withdrawal was refused')
        const authEpoch = authEpochOf(err)
        setRefused(msg, authEpoch)
        if (authEpoch === undefined) {
          onOutcome('refused', 'withdraw', notice.notice_id, msg, capturedGen, status === 404 || status === 409)
        }
      }
    })
    return accepted
  }

  return (
    <article className="esc" data-notice-id={notice.notice_id}>
      <div className="esckick">approved notice</div>
      <div className="escwho" id={whoId}>{notice.notice_id}</div>
      <div className="escmeta">
        {notice.approval
          ? `Approved by ${notice.approval.approver_ref} · owner ${notice.owner_ref}`
          : `Owner ${notice.owner_ref}`}
      </div>
      <div className="escact">
        <label className="reasonlabel" htmlFor={inputId} id={labelId}>
          Why this approved notice is withdrawn
        </label>
        <input
          id={inputId}
          className="reasonin"
          value={reason}
          disabled={sending}
          aria-labelledby={`${whoId} ${labelId}`}
          onChange={(ev) => {
            setRefused(null)
            onDismissBanner('withdraw', notice.notice_id, seatSessionGenRef.current)
            setReason(ev.target.value)
          }}
        />
        <HoldToSign
          ready={ready}
          sending={sending}
          seatEpoch={seatSessionGen}
          draftKey={`${notice.notice_id}\u0000${reason}`}
          ceremonyKey={actId}
          holdToSignStore={holdToSignStore}
          label="Hold to withdraw notice"
          small={`withdrawn by ${signerName(seat)} · reason required · sealed`}
          weight="Recalls this approved notice before dispatch and supersedes its prior approval on the record."
          named={{ act: actId, name: whoId }}
          onCommit={commit}
        />
        {refused && <p className="refused" role="status">{refused}</p>}
      </div>
    </article>
  )
}

// ── Control 2: Draft instruction line ───────────────────────────────────────

function DraftInstructionAct({
  notice, seat, seatSessionGen, seatSessionGenRef, holdToSignStore, onOutcome, onDismissBanner,
}: NoticeActProps) {
  const url = `/api/console/notices/${encodeURIComponent(notice.notice_id)}/instruction`
  const [line, setLine] = useDraft(`cna:instruction:${notice.notice_id}`)
  const answer = useAct(setLine)
  const [sending, once] = useInFlight(url)
  const [refused, setRefused] = useRefusal(url)

  const saveReady = hasVisibleCharacter(line) && !sending
  const clearReady = !sending
  const inputId = `cna-inst-line-${notice.notice_id}`
  const labelId = `cna-inst-line-label-${notice.notice_id}`
  const whoId = `cna-inst-who-${notice.notice_id}`
  const saveActId = `cna-inst-save-${notice.notice_id}`
  const clearActId = `cna-inst-clear-${notice.notice_id}`

  async function submitInstruction(
    nextLine: string | null,
    fallback: string,
    verb: 'saved' | 'cleared',
  ): Promise<boolean> {
    const capturedGen = seatSessionGenRef.current
    let accepted = false
    await once(async () => {
      if (seatSessionGenRef.current !== capturedGen) return
      setRefused(null)
      onDismissBanner('instruction', notice.notice_id, capturedGen)
      let status = 0
      try {
        const res = await postAction({
          url, payload: { line: nextLine }, fallback,
          answer: (r) => {
            if (seatSessionGenRef.current === capturedGen) return answer(r)
            if (r.ok) setLine('')
            return r
          },
          onStatus: (s) => { status = s },
        })
        if (seatSessionGenRef.current !== capturedGen) return
        accepted = true
        const typedBy = res && typeof res.typed_by === 'string'
          ? visibleOrFallback(res.typed_by, signerName(seat))
          : signerName(seat)
        onOutcome(
          'confirmed', 'instruction', notice.notice_id,
          `Instruction line ${verb} for ${notice.notice_id} by ${typedBy}.`,
          capturedGen,
          true,
        )
      } catch (err) {
        if (seatSessionGenRef.current !== capturedGen) return
        const msg = visibleOrFallback((err as Error)?.message, fallback)
        const authEpoch = authEpochOf(err)
        setRefused(msg, authEpoch)
        if (authEpoch === undefined) {
          onOutcome('refused', 'instruction', notice.notice_id, msg, capturedGen, status === 404 || status === 409)
        }
      }
    })
    return accepted
  }

  return (
    <article className="esc" data-notice-id={notice.notice_id}>
      <div className="esckick">{notice.state}</div>
      <div className="escwho" id={whoId}>{notice.notice_id}</div>
      <div className="escmeta">
        {notice.words.instruction !== null
          ? `Current instruction: ${notice.words.instruction}`
          : 'No instruction line recorded yet.'}
      </div>
      <div className="escact">
        <label className="reasonlabel" htmlFor={inputId} id={labelId}>
          Operator instruction line (editable before approval)
        </label>
        <input
          id={inputId}
          className="reasonin"
          value={line}
          disabled={sending}
          aria-labelledby={`${whoId} ${labelId}`}
          onChange={(ev) => {
            setRefused(null)
            onDismissBanner('instruction', notice.notice_id, seatSessionGenRef.current)
            setLine(ev.target.value)
          }}
        />
        <HoldToSign
          ready={saveReady}
          sending={sending}
          seatEpoch={seatSessionGen}
          draftKey={`save\u0000${notice.notice_id}\u0000${line}`}
          ceremonyKey={saveActId}
          holdToSignStore={holdToSignStore}
          label="Hold to save instruction"
          small={`typed by ${signerName(seat)} · editable until signed`}
          weight="Writes this operator-typed instruction line into the notice draft before approval."
          named={{ act: saveActId, name: whoId }}
          onCommit={() => submitInstruction(line, 'the instruction update was refused', 'saved')}
        />
        <HoldToSign
          ready={clearReady}
          sending={sending}
          seatEpoch={seatSessionGen}
          draftKey={`clear\u0000${notice.notice_id}\u0000${line}`}
          ceremonyKey={clearActId}
          holdToSignStore={holdToSignStore}
          label="Hold to clear instruction"
          small={`cleared by ${signerName(seat)} · sets line to null`}
          weight="Clears the operator instruction slot on this draft so it renders empty."
          named={{ act: clearActId, name: whoId }}
          onCommit={() => submitInstruction(null, 'clearing the instruction was refused', 'cleared')}
        />
        {refused && <p className="refused" role="status">{refused}</p>}
      </div>
    </article>
  )
}

// ── Panel root ──────────────────────────────────────────────────────────────

type CardNoticeActionsProps = {
  cardId: string
  seat?: Seat | null
  collapsed?: boolean
  holdToSignStore?: HoldToSignStore
}

function CardNoticeActionsInner({
  cardId, seat = null, collapsed = false, holdToSignStore: externalHoldStore,
}: CardNoticeActionsProps) {
  const [open, setOpen] = useState(!collapsed)
  const openRef = useRef(open)
  openRef.current = open
  const [openEpoch, setOpenEpoch] = useState(0)
  const [snapshot, setSnapshot] = useState<CardActionSnapshot | null>(null)
  const [acted, markActed] = useActed(`card-actions:${cardId}`)
  const [caseRoomActed, markCaseRoomActed] = useActed(`caseroom:${cardId}`)
  const [holdsActed, markHoldsActed] = useActed(`holds:${cardId}`)
  const read = useConsoleRead()
  const reqSeq = useRef(0)
  const unmounted = useRef(false)
  const [ownedHoldStore, setOwnedHoldStore] = useState<HoldToSignStore | null>(
    () => (externalHoldStore ? null : createHoldToSignStore()),
  )
  const ownedHoldStoreRef = useRef<HoldToSignStore | null>(ownedHoldStore)
  useEffect(() => {
    if (externalHoldStore) {
      if (ownedHoldStoreRef.current !== null) {
        ownedHoldStoreRef.current.dispose()
        ownedHoldStoreRef.current = null
        setOwnedHoldStore(null)
      }
      return
    }
    if (ownedHoldStoreRef.current === null) {
      const fresh = createHoldToSignStore()
      ownedHoldStoreRef.current = fresh
      setOwnedHoldStore(fresh)
    }
    return () => {
      if (ownedHoldStoreRef.current !== null) {
        ownedHoldStoreRef.current.dispose()
        ownedHoldStoreRef.current = null
      }
    }
  }, [externalHoldStore])
  if (!externalHoldStore && ownedHoldStoreRef.current === null) {
    ownedHoldStoreRef.current = createHoldToSignStore()
  }
  const activeHoldStore: HoldToSignStore = externalHoldStore
    ? externalHoldStore
    : (ownedHoldStore !== null && ownedHoldStore === ownedHoldStoreRef.current
      ? ownedHoldStore
      : (ownedHoldStoreRef.current as HoldToSignStore))

  const seatHandle = seat ? seat.handle : null
  const store = useContext(Drafts)
  const seatSessionGenRef = useRef(1)
  const prevSeatRef = useRef(seatHandle)
  const prevStoreRef = useRef(store)
  if (prevSeatRef.current !== seatHandle || prevStoreRef.current !== store) {
    prevSeatRef.current = seatHandle
    prevStoreRef.current = store
    seatSessionGenRef.current += 1
  }
  const seatSessionGen = seatSessionGenRef.current
  const [bannerState, setBannerState] = useState<{
    cardId: string; seatHandle: string; entries: CardBannerEntry[]
  }>(() => ({
    cardId, seatHandle: seatHandle || '',
    entries: store && seatHandle ? readCardBanners(refusalBannerStore(store), cardId) : [],
  }))
  const presentedSeqsRef = useRef<{
    storageKey: string; seqs: Map<string, number>; unmountedRefusals: Map<string, PresentedUnmountedRefusal>
  }>({ storageKey: cardBannersStorageKey(cardId), seqs: new Map(), unmountedRefusals: new Map() })

  const prevReadActedRef = useRef({ store, cardId, seatHandle, acted, caseRoomActed, holdsActed })

  const dismissPresentedBanners = useCallback(() => {
    const storageKey = cardBannersStorageKey(cardId)
    const presented = presentedSeqsRef.current
    presentedSeqsRef.current = { storageKey, seqs: new Map(), unmountedRefusals: new Map() }
    if (presented.storageKey !== storageKey || presented.seqs.size === 0) return
    if (store) {
      const bannerStore = refusalBannerStore(store)
      for (const entry of readCardBanners(bannerStore, cardId)) {
        if (presented.seqs.get(entry.key) === entry.seq) {
          dismissCardBanner(bannerStore, cardId, entry.key)
          const presentedRefusal = presented.unmountedRefusals.get(entry.key)
          if (presentedRefusal && presentedRefusal.seq === entry.seq) {
            clearPresentedRefusal(store, presentedRefusal)
          }
        }
      }
    } else if (!unmounted.current) {
      setBannerState((prev) => ({
        ...prev,
        entries: prev.entries.filter((entry) => presented.seqs.get(entry.key) !== entry.seq),
      }))
    }
  }, [store, cardId])

  useEffect(() => {
    unmounted.current = false
    return () => {
      unmounted.current = true
      reqSeq.current += 1
    }
  }, [])

  // Hydrate unseen status/stale banners that settled while unmounted across
  // issue 941 route transitions, and on unmount (or card/seat change) clear
  // only banner keys whose stored seq still matches what was presented on a
  // healthy settled read (never wiping a newly arrived concurrent settlement).
  useEffect(() => {
    const storageKey = cardBannersStorageKey(cardId)
    presentedSeqsRef.current = { storageKey, seqs: new Map(), unmountedRefusals: new Map() }
    if (!store || !seatHandle) {
      setBannerState({ cardId, seatHandle: seatHandle || '', entries: [] })
      return
    }
    const bannerStore = refusalBannerStore(store)
    const follow = () => {
      setBannerState({ cardId, seatHandle, entries: readCardBanners(bannerStore, cardId) })
    }
    follow()
    const unsub = store.subscribe(follow)
    return () => {
      unsub()
      dismissPresentedBanners()
    }
  }, [store, cardId, seatHandle, dismissPresentedBanners])

  useEffect(() => { setSnapshot(null) }, [cardId, seatHandle])

  useEffect(() => {
    const prev = prevReadActedRef.current
    const sameScope = prev.store === store && prev.cardId === cardId && prev.seatHandle === seatHandle
    const actedChanged = sameScope && (
      prev.acted !== acted || prev.caseRoomActed !== caseRoomActed || prev.holdsActed !== holdsActed
    )
    prevReadActedRef.current = { store, cardId, seatHandle, acted, caseRoomActed, holdsActed }
    if (!open || !seatHandle) return
    if (actedChanged) dismissPresentedBanners()
    const seq = ++reqSeq.current
    const url = `/api/console/cards/${encodeURIComponent(cardId)}/notices`
    void (async (): Promise<ReadOutcome<CardNotice[]>> => {
      try {
        const r = await read(url)
        if (r.ok) {
          const parsed = parseCardNoticesWire(await r.json().catch(() => null))
          return parsed
            ? { kind: 'ok', data: parsed.notices }
            : { kind: 'failed', message: 'Card notices response was incomplete.' }
        }
        const message = await readErrorSentence(r, 'the notices read was refused')
        return r.status === 403
          ? { kind: 'forbidden', message }
          : r.status === 404 ? { kind: 'not_found', message } : { kind: 'failed', message }
      } catch {
        return { kind: 'failed', message: 'Card notices could not be loaded.' }
      }
    })().then((notices) => {
      if (unmounted.current || seq !== reqSeq.current) return
      setSnapshot({ cardId, seatHandle, openEpoch, acted, caseRoomActed, holdsActed, notices })
    })
    return () => { if (reqSeq.current === seq) reqSeq.current += 1 }
  }, [open, openEpoch, store, cardId, seatHandle, acted, caseRoomActed, holdsActed, read, dismissPresentedBanners])

  const handleDismissBanner = useCallback((
    act: CardNoticeActKind,
    targetId?: string | null,
    expectedGen?: number,
  ) => {
    if (expectedGen !== undefined && expectedGen !== seatSessionGenRef.current) return
    const entryKey = makeCardBannerKey(act, targetId)
    presentedSeqsRef.current.seqs.delete(entryKey)
    presentedSeqsRef.current.unmountedRefusals.delete(entryKey)
    if (store) {
      dismissCardBanner(refusalBannerStore(store), cardId, entryKey)
    } else if (!unmounted.current) {
      setBannerState((prev) => ({
        ...prev,
        entries: prev.entries.filter((entry) => entry.key !== entryKey),
      }))
    }
  }, [store, cardId])

  const handleOutcome = useCallback((
    kind: CardBannerKind,
    act: CardNoticeActKind,
    targetId: string | null,
    message: string,
    expectedGen?: number,
    shouldRefresh = true,
  ) => {
    if (expectedGen !== undefined && expectedGen !== seatSessionGenRef.current) return
    const entryKey = makeCardBannerKey(act, targetId)
    presentedSeqsRef.current.seqs.delete(entryKey)
    presentedSeqsRef.current.unmountedRefusals.delete(entryKey)
    if (store) {
      recordCardBanner(refusalBannerStore(store), cardId, { kind, act, targetId, text: message })
    }
    if (shouldRefresh || unmounted.current) {
      markActed()
      markCaseRoomActed()
      markHoldsActed()
    }
  }, [store, cardId, markActed, markCaseRoomActed, markHoldsActed])

  const handleRefresh = useCallback(() => {
    if (store) {
      for (const ref of presentedSeqsRef.current.unmountedRefusals.values()) {
        clearPresentedRefusal(store, ref)
      }
      clearCardBanners(refusalBannerStore(store), cardId)
    } else if (!unmounted.current) {
      setBannerState({ cardId, seatHandle: seatHandle || '', entries: [] })
    }
    presentedSeqsRef.current.seqs.clear()
    presentedSeqsRef.current.unmountedRefusals.clear()
    markActed()
  }, [store, cardId, seatHandle, markActed])

  const activeBanners = useMemo<CardBannerEntry[]>(
    () => (
      seatHandle !== null && bannerState.cardId === cardId && bannerState.seatHandle === seatHandle
        ? bannerState.entries
        : []
    ),
    [seatHandle, bannerState, cardId],
  )

  const settled = seatHandle !== null && snapshot !== null
    && snapshot.cardId === cardId && snapshot.seatHandle === seatHandle
    && snapshot.openEpoch === openEpoch && snapshot.acted === acted
    && snapshot.caseRoomActed === caseRoomActed && snapshot.holdsActed === holdsActed
  const current = settled ? snapshot : null

  useLayoutEffect(() => {
    if (!seatHandle || !open || current === null) return
    const approvedIds = current.notices.kind === 'ok'
      ? new Set(selectApprovedNotices(current.notices.data).map((n) => n.notice_id))
      : null
    const editableIds = current.notices.kind === 'ok'
      ? new Set(selectEditableNotices(current.notices.data).map((n) => n.notice_id))
      : null
    const storageKey = cardBannersStorageKey(cardId)
    const nextSeqs = new Map<string, number>()
    const nextUnmountedRefusals = new Map<string, PresentedUnmountedRefusal>()
    for (const entry of activeBanners) {
      nextSeqs.set(entry.key, entry.seq)
      if (entry.kind === 'refused' && entry.targetId !== null) {
        const isUnmounted =
          approvedIds === null || editableIds === null
          || (entry.act === 'withdraw' && !approvedIds.has(entry.targetId))
          || (entry.act === 'instruction' && !editableIds.has(entry.targetId))
        if (isUnmounted) {
          const actionUrl = noticeActionUrl(entry.act, entry.targetId)
          if (actionUrl) {
            nextUnmountedRefusals.set(entry.key, { seq: entry.seq, url: actionUrl, text: entry.text })
          }
        }
      }
    }
    presentedSeqsRef.current = { storageKey, seqs: nextSeqs, unmountedRefusals: nextUnmountedRefusals }
  }, [seatHandle, cardId, open, current, activeBanners])

  const renderBannerList = (entries: CardBannerEntry[], kind: CardBannerKind) =>
    entries.map((b) => (
      kind === 'refused'
        ? <p key={b.key} className="escrefused" role="status">{b.text}</p>
        : <p key={b.key} className="esccalm" role="status" aria-live="polite">{b.text}</p>
    ))

  const renderBody = () => {
    if (!seat || !seatHandle) {
      return (
        <div className="card esccard">
          <p className="unsigned">
            Asking is free; acting signs your name. Sign in to act on this card.
          </p>
        </div>
      )
    }

    const refusedBanners = activeBanners.filter((b) => b.kind === 'refused')
    const confirmedBanners = activeBanners.filter((b) => b.kind === 'confirmed')
    const statusBanners = (
      <>
        {renderBannerList(refusedBanners, 'refused')}
        {renderBannerList(confirmedBanners, 'confirmed')}
      </>
    )

    if (current === null) return activeBanners.length === 0 ? null : statusBanners
    if (current.notices.kind !== 'ok') {
      return (
        <>
          {statusBanners}
          <p className="escrefused" role="status">{current.notices.message}</p>
          {current.notices.kind === 'failed' && (
            <div className="actrow">
              <button type="button" className="quiet" onClick={handleRefresh}>Refresh</button>
            </div>
          )}
        </>
      )
    }

    const notices = current.notices.data
    const approvedNotices = selectApprovedNotices(notices)
    const editableNotices = selectEditableNotices(notices)
    const unmountedWithdrawRefusals = refusedBanners.filter(
      (b) => b.act === 'withdraw' && (b.targetId === null || !approvedNotices.some((n) => n.notice_id === b.targetId)),
    )
    const unmountedInstRefusals = refusedBanners.filter(
      (b) => b.act === 'instruction' && (b.targetId === null || !editableNotices.some((n) => n.notice_id === b.targetId)),
    )

    return (
      <>
        <div className="actrow">
          <p className="exportnote">{DRAFT_MARK}</p>
          <button type="button" className="quiet" onClick={handleRefresh}>Refresh</button>
        </div>
        {renderBannerList(confirmedBanners, 'confirmed')}

        <section className="card esccard" aria-label="Withdraw approved notice">
          <div className="escwhat">Withdraw approved notice</div>
          {renderBannerList(unmountedWithdrawRefusals, 'refused')}
          {approvedNotices.length === 0 ? (
            <p className="esccalm">No approved notices on this card to withdraw.</p>
          ) : (
            approvedNotices.map((n) => (
              <WithdrawNoticeAct
                key={`${seatSessionGen}:${n.notice_id}`} notice={n} seat={seat}
                seatSessionGen={seatSessionGen}
                seatSessionGenRef={seatSessionGenRef}
                holdToSignStore={activeHoldStore}
                onOutcome={handleOutcome} onDismissBanner={handleDismissBanner}
              />
            ))
          )}
        </section>

        <section className="card esccard" aria-label="Draft instruction line">
          <div className="escwhat">Draft instruction line</div>
          {renderBannerList(unmountedInstRefusals, 'refused')}
          {editableNotices.length === 0 ? (
            <p className="esccalm">No draft or pending-approval notices on this card.</p>
          ) : (
            editableNotices.map((n) => (
              <DraftInstructionAct
                key={`${seatSessionGen}:${n.notice_id}`} notice={n} seat={seat}
                seatSessionGen={seatSessionGen}
                seatSessionGenRef={seatSessionGenRef}
                holdToSignStore={activeHoldStore}
                onOutcome={handleOutcome} onDismissBanner={handleDismissBanner}
              />
            ))
          )}
        </section>
      </>
    )
  }

  return collapsed ? (
    <section className="holds" aria-label="Card and notice actions">
      <details
        className="card esccard"
        open={open}
        onToggle={(ev) => {
          const nextOpen = ev.currentTarget.open
          if (nextOpen === openRef.current) return
          openRef.current = nextOpen
          if (!nextOpen) dismissPresentedBanners()
          setSnapshot(null)
          setOpen(nextOpen)
          if (nextOpen) setOpenEpoch((n) => n + 1)
        }}
      >
        <summary>Card and notice actions</summary>
        {open && renderBody()}
      </details>
    </section>
  ) : (
    <section className="holds" aria-label="Card and notice actions">
      {renderBody()}
    </section>
  )
}

export function CardNoticeActions(props: CardNoticeActionsProps) {
  const seatHandle = props.seat ? props.seat.handle : null
  const outerDrafts = useContext(Drafts)
  const fallbackDrafts = useSeatMemory(outerDrafts ? null : seatHandle)
  const effectiveDrafts = outerDrafts || fallbackDrafts
  return (
    <Drafts.Provider value={effectiveDrafts}>
      <CardNoticeActionsInner {...props} />
    </Drafts.Provider>
  )
}
