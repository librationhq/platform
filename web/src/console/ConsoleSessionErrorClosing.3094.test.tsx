// Issue 3094: `createDraftStore.sessionEnded()` and `useSeatSession` on
// `state === 'error'` must set `closingGen` / `closingSeq` and clear
// `pendingSessionCheck`, `recheckInFlight`, and `deferredRefreshConfirmSeq`
// before invoking `onPendingError()`, matching `finishRecheckEnded`'s invariants:
//   (a) pre-commit unmount still re-latches `pendingSessionCheck` so Mount #3
//       enforces the Ruling-213 `role="alert"` ended banner;
//   (b) stale in-flight `finishRecheckSwitched` sees `isRecheckLive(...) === false`
//       and cannot switch seat after `onPendingError()`.
import { act, cleanup, render, screen, waitFor } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import {
  type DraftStore,
  type SeatLifecycleState,
  SeatMemoryScope,
  useSeatSession,
} from './session'

const DEAN = {
  operator_id: '00000000-0000-4000-8000-0000000000aa',
  handle: 'dean-rivera',
  display_name: 'Dean Rivera',
  tenant_id: '00000000-0000-4000-8000-000000000001',
  seat: 'Meridian Ridge University (synthetic) · Dean Rivera',
}
const LEAD = {
  operator_id: '00000000-0000-4000-8000-0000000000bb',
  handle: 'ops-lead',
  display_name: 'Ops Lead',
  tenant_id: '00000000-0000-4000-8000-000000000001',
  seat: 'Meridian Ridge University (synthetic) · Ops Lead',
}
const DEAN_KEY = JSON.stringify([DEAN.tenant_id, DEAN.operator_id, DEAN.handle])

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
})

type ProbeApi = ReturnType<typeof useSeatSession<typeof DEAN>>

function makeHarness() {
  let latestApi!: ProbeApi
  const onSessionEnd = vi.fn()
  const onPendingError = vi.fn()
  const onForceEnd = vi.fn()
  const onSeatSwitch = vi.fn()

  function Probe({
    seatKey,
    state,
    refreshSeq = 0,
    endedBanner = false,
  }: {
    seatKey: string | null
    state: SeatLifecycleState
    refreshSeq?: number
    endedBanner?: boolean
  }) {
    latestApi = useSeatSession<typeof DEAN>(
      seatKey,
      state,
      onSessionEnd,
      onPendingError,
      onForceEnd,
      onSeatSwitch,
      refreshSeq,
    )
    return endedBanner ? <div role="alert">Your session ended.</div> : null
  }

  function Host({
    show,
    seatKey,
    state,
    refreshSeq = 0,
    endedBanner = false,
  }: {
    show: boolean
    seatKey: string | null
    state: SeatLifecycleState
    refreshSeq?: number
    endedBanner?: boolean
  }) {
    return (
      <SeatMemoryScope>
        {show ? (
          <Probe
            seatKey={seatKey}
            state={state}
            refreshSeq={refreshSeq}
            endedBanner={endedBanner}
          />
        ) : null}
      </SeatMemoryScope>
    )
  }

  return {
    Host,
    getApi: () => latestApi,
    onSessionEnd,
    onPendingError,
    onForceEnd,
    onSeatSwitch,
  }
}

describe('issue 3094 — sessionEnded() & useSeatSession error closingGen invariants', () => {
  it('sessionEnded() on liveState=error sets closingGen/closingSeq so pre-commit unmount re-latches pendingSessionCheck for Mount #3', async () => {
    const h = makeHarness()
    const view = render(<h.Host show seatKey={DEAN_KEY} state="in" />)
    const mount1Drafts: DraftStore = h.getApi().drafts!
    expect(mount1Drafts).toBeTruthy()

    // Mount #1 unmounts; Mount #2 enters state='error' (/whoami 500)
    view.rerender(<h.Host show={false} seatKey={null} state="loading" />)
    view.rerender(<h.Host show seatKey={null} state="error" />)
    expect(h.onPendingError).toHaveBeenCalledTimes(0)

    // Mount #1's in-flight act settles 401 while Mount #2 is in error -> calls onPendingError
    act(() => {
      mount1Drafts.sessionEnded()
    })
    expect(h.onPendingError).toHaveBeenCalledTimes(1)

    // Mount #2 unmounts BEFORE React commits state='out' (pre-commit unmount race)
    view.rerender(<h.Host show={false} seatKey={null} state="loading" />)

    // Mount #3 returns and hits state='error' -> MUST re-fire onPendingError to enforce Ruling-213 ended alert!
    let promotedOnMount3 = false
    h.onPendingError.mockImplementation(() => {
      promotedOnMount3 = true
    })
    view.rerender(<h.Host show seatKey={null} state="error" />)
    expect(
      h.onPendingError,
      'pre-commit unmount after sessionEnded() on liveState=error dropped pendingSessionCheck instead of re-latching for Mount #3',
    ).toHaveBeenCalledTimes(2)
    expect(promotedOnMount3).toBe(true)

    // Confirm rendering the Ruling-213 ended alert once promoted
    view.rerender(<h.Host show seatKey={null} state="out" endedBanner={promotedOnMount3} />)
    await waitFor(() => expect(screen.getByRole('alert')).toBeTruthy())
  })

  it('sessionEnded() on liveState=error sets closingGen so stale in-flight finishRecheckSwitched cannot switch seat before commit', () => {
    const h = makeHarness()
    const view = render(<h.Host show seatKey={DEAN_KEY} state="in" />)
    const api1 = h.getApi()
    const drafts1: DraftStore = api1.drafts!
    const g1 = api1.sessionGen
    const lookSeq = api1.beginRecheck(DEAN_KEY, g1, false)!
    expect(lookSeq).toBeGreaterThan(0)

    view.rerender(<h.Host show={false} seatKey={null} state="loading" />)
    view.rerender(<h.Host show seatKey={null} state="error" />)
    expect(h.onPendingError).toHaveBeenCalledTimes(0)

    // 401 act settles on liveState='error' -> calls onPendingError (stubbed: pre-commit window)
    act(() => {
      drafts1.sessionEnded()
    })
    expect(h.onPendingError).toHaveBeenCalledTimes(1)

    // Before React commits state='out', stale focus look() resolves LEAD -> MUST NOT switch seat!
    act(() => {
      api1.finishRecheckSwitched(DEAN_KEY, g1, lookSeq, LEAD, false)
    })
    expect(
      h.onSeatSwitch,
      'stale finishRecheckSwitched switched seat after sessionEnded() already triggered onPendingError() on liveState=error',
    ).not.toHaveBeenCalled()
  })

  it('useSeatSession effect on state=error sets closingGen/closingSeq so pre-commit unmount re-latches pendingSessionCheck for Mount #3', () => {
    const h = makeHarness()
    const view = render(<h.Host show seatKey={DEAN_KEY} state="in" />)
    const drafts1: DraftStore = h.getApi().drafts!

    // Mount #1 unmounts, then its in-flight act settles 401 -> latches pendingSessionCheck
    view.rerender(<h.Host show={false} seatKey={null} state="loading" />)
    act(() => {
      drafts1.sessionEnded()
    })

    // Mount #2 enters state='error' -> effect consumes pendingSessionCheck and calls onPendingError
    view.rerender(<h.Host show seatKey={null} state="error" />)
    expect(h.onPendingError).toHaveBeenCalledTimes(1)

    // Mount #2 unmounts BEFORE React commits state='out'
    view.rerender(<h.Host show={false} seatKey={null} state="loading" />)

    // Mount #3 enters state='error' -> MUST still receive onPendingError (re-latched by closingGen cleanup!)
    view.rerender(<h.Host show seatKey={null} state="error" />)
    expect(
      h.onPendingError,
      'pre-commit unmount after useSeatSession error effect dropped pendingSessionCheck instead of re-latching for Mount #3',
    ).toHaveBeenCalledTimes(2)
  })

  it('useSeatSession effect on state=error sets closingGen so stale in-flight finishRecheckSwitched cannot switch seat before commit', () => {
    const h = makeHarness()
    const view = render(<h.Host show seatKey={DEAN_KEY} state="in" />)
    const api1 = h.getApi()
    const drafts1: DraftStore = api1.drafts!
    const g1 = api1.sessionGen

    // Start focus look() (refused=false) on Mount #1
    const lookSeq = api1.beginRecheck(DEAN_KEY, g1, false)!

    // Mount #1 unmounts, then its in-flight act settles 401 -> latches pendingSessionCheck
    view.rerender(<h.Host show={false} seatKey={null} state="loading" />)
    act(() => {
      drafts1.sessionEnded()
    })

    // Mount #2 enters state='error' -> effect calls onPendingError (stubbed: pre-commit window)
    view.rerender(<h.Host show seatKey={null} state="error" />)
    expect(h.onPendingError).toHaveBeenCalledTimes(1)

    // Before React commits state='out', stale focus look() resolves LEAD -> MUST NOT switch seat!
    act(() => {
      api1.finishRecheckSwitched(DEAN_KEY, g1, lookSeq, LEAD, false)
    })
    expect(
      h.onSeatSwitch,
      'stale finishRecheckSwitched switched seat after useSeatSession error effect already called onPendingError()',
    ).not.toHaveBeenCalled()
  })
})
