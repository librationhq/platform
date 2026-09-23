import {useCallback, useEffect, useRef, useState} from 'react'
import {actorKey, validSeat} from './freezeReview'
import type {Seat} from './freezeReview'
export type {Seat} from './freezeReview'

// The Shell owns the generation and revocation decision. The callback belongs
// to the originating generation; it is not permission to act or a fresh login.
export type SessionBoundary = {sessionVersion?: number; onUnauthorized?: () => void}
export const GUARDED_ADMISSION = 'a verified operator identity is required to read this record'
export {validSeat}

type Visit = {identity: string; version: number; target: string; revoked: boolean}
// The three legacy guarded readers need the same read/callback lifetime. Their
// action protocols are unchanged and are not qualified by this read boundary.
export function useGuardedSession(supplied: Seat | null, version: number, onUnauthorized?: () => void, target = '') {
  const seat = validSeat(supplied) ? supplied : null
  const identity = actorKey(seat)
  const ref = useRef<Visit>({identity, version, target, revoked:false})
  if (ref.current.identity !== identity || ref.current.version !== version || ref.current.target !== target) {
    ref.current = {identity, version, target, revoked:false}
  }
  const visit = ref.current
  const mounted = useRef(true)
  const [, redraw] = useState(0)
  useEffect(() => {mounted.current = true; return () => {mounted.current = false}}, [])
  const current = useCallback(() => mounted.current && ref.current === visit && !visit.revoked && seat !== null, [visit, seat])
  const revoke = useCallback(() => {
    if (!current()) return
    visit.revoked = true
    redraw(n => n + 1)
    onUnauthorized?.()
  }, [visit, current, onUnauthorized])
  return {seat:visit.revoked ? null : seat, visit, current, revoke}
}
