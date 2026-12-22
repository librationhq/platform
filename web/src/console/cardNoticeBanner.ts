import type { CardNotice } from './CaseRoom'
import type { LedgerEntry } from './Ledger'
import { hasVisibleCharacter } from './reason'
import type { DraftStore } from './session'
import { hasGenuinelyVisibleGlyph } from './visibleText'

// Multi-entry per-act card banner store and strict fail-closed wire validators
// for CardNoticeActions (issue 3747, curing R3-F1).
//
// Each card's banner list is persisted in seat-scoped in-memory `DraftStore`
// under `cna:banners:${cardId}` so:
//   - Concurrent settlements for distinct acts or notices (for example Notice A
//     returning 409 and Notice B returning 200) coexist without overwriting one
//     another; only a subsequent entry with the exact same `key` replaces its
//     own prior entry.
//   - Unmounted settlements survive route switches under `<SeatMemoryScope>`
//     for the same seat, while seat switches drop prior seat state cleanly.
//   - Refusals always sort ahead of confirmations (`seq` descending within each
//     kind, tie-broken by `key` ascending), and burst capping evicts the oldest
//     `confirmed` entry before ever evicting an unacknowledged `refused` entry.

export const MAX_CARD_BANNERS = 32
export const MAX_HARMED_RECIPIENTS = 500
export const MAX_INSTRUCTION_LEN = 512

export const CARD_NOTICE_ACT_KINDS = [
  'withdraw',
  'reopen',
  'correction',
  'confession',
  'instruction',
] as const

export type CardNoticeActKind = (typeof CARD_NOTICE_ACT_KINDS)[number]

export type CardBannerKind = 'confirmed' | 'refused'

export type CardBannerEntry = {
  key: string
  kind: CardBannerKind
  act: CardNoticeActKind
  targetId: string | null
  text: string
  seq: number
}

export type CardBannerInput = {
  kind: CardBannerKind
  act: CardNoticeActKind
  targetId?: string | null
  text: string
}

export type CardBannerStore = Pick<DraftStore, 'get' | 'set'>

export type ParsedHarmedRefs = {
  refs: string[]
  invalid: string[]
  blankOnlyPunctuation: boolean
  tooMany: boolean
}

export type ApprovedNoticeRow = CardNotice & { state: 'approved' }
export type NoticeCorrectionRow = LedgerEntry & { literal: 'correction.issued' }

export type CardNoticesWire = {
  notices: CardNotice[]
}

export type CardLedgerWire = {
  entries: LedgerEntry[]
}

export type WithdrawNoticeResponse = {
  notice_id: string
  state: 'withdrawn'
  held_rows_withdrawn: number
  superseded_approval_id?: string | null
}

export type NoticeInstructionResponse = {
  notice_id: string
  instruction: string | null
  typed_by: string
}

export type RecordCorrectionResponse = {
  staged: boolean
  harm_correction: boolean
  issued_by: string
  event_id?: string | null
}

export type OpenConfessionResponse = {
  notice_id: string
  state: 'approved'
  approved_by: string
  authorized_by: string
}

export type ReopenCardResponse = {
  card_id: string
  base: 'reopened_for_correction'
  prior_terminal: string
  reopened_by: string
}

export const EDITABLE_NOTICE_STATES: ReadonlySet<string> = new Set([
  'draft',
  'pending_approval',
])

export const REOPENABLE_CARD_STATES: ReadonlySet<string> = new Set([
  'resolved',
  'resolved_pending_proof',
  'closed_unverified',
  'closed_not_campus',
])

const ACT_KIND_SET: ReadonlySet<string> = new Set(CARD_NOTICE_ACT_KINDS)
const BANNER_KIND_SET: ReadonlySet<string> = new Set(['confirmed', 'refused'])
const BANNER_ENTRY_KEYS: ReadonlySet<string> = new Set([
  'key',
  'kind',
  'act',
  'targetId',
  'text',
  'seq',
])
const FORBIDDEN_PROTO_KEYS = ['__proto__', 'constructor', 'prototype'] as const

const WITHDRAW_KEYS: ReadonlySet<string> = new Set([
  'notice_id',
  'state',
  'held_rows_withdrawn',
  'superseded_approval_id',
])
const INSTRUCTION_KEYS: ReadonlySet<string> = new Set([
  'notice_id',
  'instruction',
  'typed_by',
])
const CORRECTION_KEYS: ReadonlySet<string> = new Set([
  'staged',
  'harm_correction',
  'issued_by',
  'event_id',
])
const CONFESSION_KEYS: ReadonlySet<string> = new Set([
  'notice_id',
  'state',
  'approved_by',
  'authorized_by',
])
const REOPEN_KEYS: ReadonlySet<string> = new Set([
  'card_id',
  'base',
  'prior_terminal',
  'reopened_by',
])

const UUID_RE = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i
const MEMBER_REF_RE = /^[!-~]{1,64}$/
const TZ_AWARE_ISO_RE = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})(?::(\d{2})(?:\.(\d{1,6}))?)?(Z|([+-])(\d{2}):(\d{2}))$/i

function hasOwn(obj: Record<string, unknown>, prop: string): boolean {
  return Object.prototype.hasOwnProperty.call(obj, prop)
}

function hasForbiddenProtoKey(obj: Record<string, unknown>): boolean {
  for (const forbidden of FORBIDDEN_PROTO_KEYS) {
    if (hasOwn(obj, forbidden)) return true
  }
  return false
}

function hasOnlyAllowedKeys(
  obj: Record<string, unknown>,
  allowed: ReadonlySet<string>,
): boolean {
  if (hasForbiddenProtoKey(obj)) return false
  for (const key of Object.keys(obj)) {
    if (!allowed.has(key)) return false
  }
  return true
}

export function isPlainObject(v: unknown): v is Record<string, unknown> {
  if (v === null || typeof v !== 'object' || Array.isArray(v)) return false
  return !hasForbiddenProtoKey(v as Record<string, unknown>)
}

export function isNonEmptyVisible(v: unknown): v is string {
  return typeof v === 'string' && hasGenuinelyVisibleGlyph(v)
}

export function isUuid(v: unknown): v is string {
  return typeof v === 'string' && UUID_RE.test(v)
}

export function isTzAwareIso(raw: string): boolean {
  const trimmed = raw.trim()
  const match = TZ_AWARE_ISO_RE.exec(trimmed)
  if (!match) return false
  const year = Number(match[1])
  const month = Number(match[2])
  const day = Number(match[3])
  const hour = Number(match[4])
  const minute = Number(match[5])
  const second = match[6] !== undefined ? Number(match[6]) : 0
  if (month < 1 || month > 12) return false
  if (day < 1 || day > 31) return false
  if (hour > 23 || minute > 59 || second > 59) return false
  if (match[8].toUpperCase() !== 'Z') {
    const offHour = Number(match[10])
    const offMin = Number(match[11])
    if (offHour > 23 || offMin > 59) return false
  }
  const utcCheck = new Date(Date.UTC(year, month - 1, day, hour, minute, second))
  if (
    utcCheck.getUTCFullYear() !== year
    || utcCheck.getUTCMonth() !== month - 1
    || utcCheck.getUTCDate() !== day
    || utcCheck.getUTCHours() !== hour
    || utcCheck.getUTCMinutes() !== minute
    || utcCheck.getUTCSeconds() !== second
  ) {
    return false
  }
  return Number.isFinite(Date.parse(trimmed))
}

export function parseHarmedRefs(raw: string): ParsedHarmedRefs {
  const parts = raw
    .split(/[\s,]+/)
    .map((part) => part.trim())
    .filter((part) => part.length > 0)
  const invalid = parts.filter((part) => !MEMBER_REF_RE.test(part))
  const blankOnlyPunctuation = hasVisibleCharacter(raw) && parts.length === 0
  const tooMany = parts.length > MAX_HARMED_RECIPIENTS
  return { refs: parts, invalid, blankOnlyPunctuation, tooMany }
}

// ── Multi-entry per-act card banner store ───────────────────────────────────

function isCardNoticeActKind(v: unknown): v is CardNoticeActKind {
  return typeof v === 'string' && ACT_KIND_SET.has(v)
}

function isCardBannerKind(v: unknown): v is CardBannerKind {
  return typeof v === 'string' && BANNER_KIND_SET.has(v)
}

function normalizeTargetId(targetId?: string | null): string | null {
  if (typeof targetId !== 'string') return null
  const trimmed = targetId.trim()
  return hasGenuinelyVisibleGlyph(trimmed) ? trimmed : null
}

export function cardBannersStorageKey(cardId: string): string {
  return `cna:banners:${cardId}`
}

export function makeCardBannerKey(
  act: CardNoticeActKind,
  targetId?: string | null,
): string {
  const normalized = normalizeTargetId(targetId)
  return `${act}:${normalized ?? 'card'}`
}

/** Deterministic ordering: all `refused` entries first (`seq` desc), then all
 *  `confirmed` entries (`seq` desc), tie-broken by `key` asc. Returns a new
 *  array without mutating `entries`. */
export function sortCardBanners(
  entries: readonly CardBannerEntry[],
): CardBannerEntry[] {
  return [...entries].sort((a, b) => {
    if (a.kind !== b.kind) {
      return a.kind === 'refused' ? -1 : 1
    }
    if (a.seq !== b.seq) {
      return b.seq - a.seq
    }
    if (a.key < b.key) return -1
    if (a.key > b.key) return 1
    return 0
  })
}

function capCardBanners(entries: readonly CardBannerEntry[]): CardBannerEntry[] {
  const kept = [...entries]
  while (kept.length > MAX_CARD_BANNERS) {
    let evictIndex = -1
    let evictSeq = Number.POSITIVE_INFINITY
    // First pass: always evict the oldest confirmed entry before ever touching a refusal.
    for (let i = 0; i < kept.length; i += 1) {
      const candidate = kept[i]
      if (candidate.kind === 'confirmed' && candidate.seq < evictSeq) {
        evictSeq = candidate.seq
        evictIndex = i
      }
    }
    // Only when every single slot is occupied by a refusal, evict the oldest refusal.
    if (evictIndex === -1) {
      for (let i = 0; i < kept.length; i += 1) {
        const candidate = kept[i]
        if (candidate.seq < evictSeq) {
          evictSeq = candidate.seq
          evictIndex = i
        }
      }
    }
    kept.splice(evictIndex, 1)
  }
  return sortCardBanners(kept)
}

function parseSingleBannerEntry(raw: unknown): CardBannerEntry | null {
  if (!isPlainObject(raw) || !hasOnlyAllowedKeys(raw, BANNER_ENTRY_KEYS)) {
    return null
  }
  const { key, kind, act, targetId, text, seq } = raw
  if (!isCardBannerKind(kind) || !isCardNoticeActKind(act)) return null
  if (!isNonEmptyVisible(text)) return null
  if (typeof seq !== 'number' || !Number.isSafeInteger(seq) || seq < 1) return null

  let validTargetId: string | null
  if (targetId === null) {
    validTargetId = null
  } else if (isNonEmptyVisible(targetId) && targetId === targetId.trim()) {
    validTargetId = targetId
  } else {
    return null
  }

  const expectedKey = makeCardBannerKey(act, validTargetId)
  if (typeof key !== 'string' || key !== expectedKey) return null

  return {
    key: expectedKey,
    kind,
    act,
    targetId: validTargetId,
    text,
    seq,
  }
}

export function parseCardBanners(
  raw: string | null | undefined,
): CardBannerEntry[] {
  if (!raw) return []
  let parsed: unknown
  try {
    parsed = JSON.parse(raw)
  } catch {
    return []
  }
  if (!Array.isArray(parsed)) return []

  const deduped = new Map<string, CardBannerEntry>()
  for (const item of parsed) {
    const entry = parseSingleBannerEntry(item)
    if (!entry) continue
    const prior = deduped.get(entry.key)
    if (!prior || entry.seq >= prior.seq) {
      deduped.set(entry.key, entry)
    }
  }
  return capCardBanners([...deduped.values()])
}

export function readCardBanners(
  store: Pick<DraftStore, 'get'>,
  cardId: string,
): CardBannerEntry[] {
  return parseCardBanners(store.get(cardBannersStorageKey(cardId)))
}

export function recordCardBanner(
  store: CardBannerStore,
  cardId: string,
  input: CardBannerInput,
): CardBannerEntry[] {
  const storageKey = cardBannersStorageKey(cardId)
  const existing = parseCardBanners(store.get(storageKey))
  if (
    !isCardBannerKind(input.kind)
    || !isCardNoticeActKind(input.act)
    || !isNonEmptyVisible(input.text)
  ) {
    return existing
  }

  const targetId = normalizeTargetId(input.targetId)
  const entryKey = makeCardBannerKey(input.act, targetId)
  const retained = existing.filter((entry) => entry.key !== entryKey)

  let maxSeq = 0
  for (const entry of existing) {
    if (entry.seq > maxSeq) maxSeq = entry.seq
  }

  let normalizedRetained = retained
  let nextSeq = maxSeq + 1
  if (maxSeq >= Number.MAX_SAFE_INTEGER) {
    const chronological = [...retained].sort((a, b) => a.seq - b.seq)
    normalizedRetained = chronological.map((entry, idx) => ({
      ...entry,
      seq: idx + 1,
    }))
    nextSeq = normalizedRetained.length + 1
  }

  const next = capCardBanners([
    ...normalizedRetained,
    {
      key: entryKey,
      kind: input.kind,
      act: input.act,
      targetId,
      text: input.text,
      seq: nextSeq,
    },
  ])
  store.set(storageKey, JSON.stringify(next))
  return next
}

export function dismissCardBanner(
  store: CardBannerStore,
  cardId: string,
  key: string,
): CardBannerEntry[] {
  const storageKey = cardBannersStorageKey(cardId)
  const existing = parseCardBanners(store.get(storageKey))
  const next = existing.filter((entry) => entry.key !== key)
  if (next.length === existing.length) return existing
  store.set(storageKey, next.length > 0 ? JSON.stringify(next) : '')
  return next
}

export function clearCardBanners(
  store: Pick<DraftStore, 'set'>,
  cardId: string,
): void {
  store.set(cardBannersStorageKey(cardId), '')
}

// ── Strict fail-closed read wire validators ─────────────────────────────────

export function isValidCardNotice(v: unknown): v is CardNotice {
  if (!isPlainObject(v)) return false
  if (!isNonEmptyVisible(v.notice_id)) return false
  if (!isNonEmptyVisible(v.state)) return false
  if (!isNonEmptyVisible(v.owner_ref)) return false
  if (!isPlainObject(v.words)) return false
  if (v.words.instruction !== null && typeof v.words.instruction !== 'string') {
    return false
  }
  if (v.approval !== undefined && v.approval !== null) {
    if (!isPlainObject(v.approval)) return false
    if (!isNonEmptyVisible(v.approval.approver_ref)) return false
    if (typeof v.approval.reason !== 'string') return false
    if (typeof v.approval.approved_at !== 'string') return false
  }
  return true
}

export function isValidLedgerEntry(v: unknown): v is LedgerEntry {
  if (!isPlainObject(v)) return false
  return isNonEmptyVisible(v.event_id)
    && typeof v.seq === 'number'
    && Number.isSafeInteger(v.seq)
    && v.seq >= 0
    && isNonEmptyVisible(v.literal)
    && isNonEmptyVisible(v.recorded_at)
}

export function parseCardNoticesWire(body: unknown): CardNoticesWire | null {
  if (!isPlainObject(body)) return null
  if (!Array.isArray(body.notices)) return null
  if (!body.notices.every(isValidCardNotice)) return null
  return { notices: body.notices }
}

export function parseCardLedgerWire(body: unknown): CardLedgerWire | null {
  if (!isPlainObject(body)) return null
  if (!Array.isArray(body.entries)) return null
  if (!body.entries.every(isValidLedgerEntry)) return null
  return { entries: body.entries }
}

export function parseCardBase(body: unknown): string | null {
  if (!isPlainObject(body)) return null
  return isNonEmptyVisible(body.base) ? body.base : null
}

export function selectApprovedNotices(
  notices: readonly CardNotice[],
): ApprovedNoticeRow[] {
  return notices.filter((n): n is ApprovedNoticeRow => n.state === 'approved')
}

export function selectEditableNotices(
  notices: readonly CardNotice[],
): CardNotice[] {
  return notices.filter((n) => EDITABLE_NOTICE_STATES.has(n.state))
}

export function selectCorrectionEntries(
  entries: readonly LedgerEntry[],
): NoticeCorrectionRow[] {
  return entries.filter(
    (e): e is NoticeCorrectionRow => e.literal === 'correction.issued',
  )
}

// ── Strict fail-closed POST action response validators ──────────────────────

export function parseWithdrawResponse(
  body: unknown,
): WithdrawNoticeResponse | null {
  if (!isPlainObject(body) || !hasOnlyAllowedKeys(body, WITHDRAW_KEYS)) {
    return null
  }
  if (!isNonEmptyVisible(body.notice_id)) return null
  if (body.state !== 'withdrawn') return null
  if (
    typeof body.held_rows_withdrawn !== 'number'
    || !Number.isSafeInteger(body.held_rows_withdrawn)
    || body.held_rows_withdrawn < 0
  ) {
    return null
  }
  if (hasOwn(body, 'superseded_approval_id')) {
    const superseded = body.superseded_approval_id
    if (superseded !== null && !isNonEmptyVisible(superseded)) return null
    return {
      notice_id: body.notice_id,
      state: 'withdrawn',
      held_rows_withdrawn: body.held_rows_withdrawn,
      superseded_approval_id: superseded,
    }
  }
  return {
    notice_id: body.notice_id,
    state: 'withdrawn',
    held_rows_withdrawn: body.held_rows_withdrawn,
  }
}

export function parseInstructionResponse(
  body: unknown,
): NoticeInstructionResponse | null {
  if (!isPlainObject(body) || !hasOnlyAllowedKeys(body, INSTRUCTION_KEYS)) {
    return null
  }
  if (!isNonEmptyVisible(body.notice_id)) return null
  if (!isNonEmptyVisible(body.typed_by)) return null
  if (body.instruction !== null && !isNonEmptyVisible(body.instruction)) {
    return null
  }
  return {
    notice_id: body.notice_id,
    instruction: body.instruction,
    typed_by: body.typed_by,
  }
}

export function parseCorrectionResponse(
  body: unknown,
): RecordCorrectionResponse | null {
  if (!isPlainObject(body) || !hasOnlyAllowedKeys(body, CORRECTION_KEYS)) {
    return null
  }
  if (typeof body.staged !== 'boolean') return null
  if (typeof body.harm_correction !== 'boolean') return null
  if (!isNonEmptyVisible(body.issued_by)) return null
  if (hasOwn(body, 'event_id')) {
    const eventId = body.event_id
    if (eventId !== null && !isNonEmptyVisible(eventId)) return null
    return {
      staged: body.staged,
      harm_correction: body.harm_correction,
      issued_by: body.issued_by,
      event_id: eventId,
    }
  }
  return {
    staged: body.staged,
    harm_correction: body.harm_correction,
    issued_by: body.issued_by,
  }
}

export function parseConfessionResponse(
  body: unknown,
): OpenConfessionResponse | null {
  if (!isPlainObject(body) || !hasOnlyAllowedKeys(body, CONFESSION_KEYS)) {
    return null
  }
  if (!isNonEmptyVisible(body.notice_id)) return null
  if (body.state !== 'approved') return null
  if (!isNonEmptyVisible(body.approved_by)) return null
  if (!isNonEmptyVisible(body.authorized_by)) return null
  return {
    notice_id: body.notice_id,
    state: 'approved',
    approved_by: body.approved_by,
    authorized_by: body.authorized_by,
  }
}

export function parseReopenResponse(body: unknown): ReopenCardResponse | null {
  if (!isPlainObject(body) || !hasOnlyAllowedKeys(body, REOPEN_KEYS)) {
    return null
  }
  if (!isNonEmptyVisible(body.card_id)) return null
  if (body.base !== 'reopened_for_correction') return null
  if (
    !isNonEmptyVisible(body.prior_terminal)
    || !REOPENABLE_CARD_STATES.has(body.prior_terminal)
  ) {
    return null
  }
  if (!isNonEmptyVisible(body.reopened_by)) return null
  return {
    card_id: body.card_id,
    base: 'reopened_for_correction',
    prior_terminal: body.prior_terminal,
    reopened_by: body.reopened_by,
  }
}
