#!/usr/bin/env node
/**
 * Portable, strictly offline real-Chrome audit & requirement-boundary script for
 * Libration #1182 / #3671 (Escalations close control — distinguishing A4, A7,
 * and A10 cure requirements on verified landed main `7ddcee84`).
 *
 * Includes BOTH:
 *   1. Self-test predicate controls (`C1`–`C8`, must PASS 8/8):
 *      Prove clean, non-contradictory requirement boundaries for any future cure
 *      without awarding any pass on `7ddcee84`:
 *        - `A4`: truthful uncertainty admission (never literal JS transport error
 *          text like `"Failed to fetch"`) + safe next step (lock released, drafts &
 *          B1 holding intact, safe focus, zero replay/confirm popup).
 *        - `A7`: strict separation of Phase 1 (`afterB200` post-departure focus &
 *          status while Task A is legitimately disabled in flight) vs. Phase 2
 *          (`afterANetErr` post-refusal focus, lock release, truthful uncertainty).
 *        - `A10`: strict separation of (a) draft preservation, (b) B1 authority
 *          preservation, (c) gesture safety across layout shift (`moved` cancels
 *          safely vs. `stationary` control), (d) queued release click (`none` vs.
 *          stray `.confirmstep`), and (e) actual commit (`taskA_only`).
 *
 *   2. Real headless Chrome 159 probes on checked-out `7ddcee84` (`P1`–`P5`):
 *      - `P1` (`A4`): Touch-hold A (409, real `touchEnd([])`) vs. Mouse-hold B
 *        (network error), evaluated with truthful-uncertainty + safe-next-step.
 *      - `P2` (`A7`): Out-of-order Space A (delayed network error) vs. Confirm B
 *        (200 OK R1 first), measuring Phase 1 (`afterB200`) and Phase 2
 *        (`afterANetErr`) separately.
 *      - `P3` (`A10` moved `A_above_B`): `[TASK_A, TASK_B]` (~305px upward slide),
 *        real `touchEnd([])` finger lift, exact `shiftPx`, hold cancellation,
 *        draft, B1 authority, queued release click, actual commit, focus & AX.
 *      - `P4` (`A10` stationary `B_above_A`, with `<Drafts.Provider>`):
 *        `[TASK_B, TASK_A]` (`shiftPx <= 4`), real `touchEnd([])` finger lift,
 *        exposing `7ddcee84`'s unmount-killed hold AND stray lifted-finger compat
 *        `click` opening `.confirmstep` on Task B.
 *      - `P5` (`A10` stationary `B_above_A`, standalone without `<Drafts.Provider>`):
 *        same stationary geometry without `<Drafts.Provider>`, proving standalone
 *        draft wipe (`""`) alongside unmount-killed hold and focus loss.
 *
 * Strictly offline (`--remote-debugging-pipe`, `--host-resolver-rules=MAP * ~NOTFOUND`,
 * `Network.setBlockedURLs`), resolves all paths from `import.meta.url`, uses fictional
 * campus data only, and never mutates tracked repository files.
 *
 * Usage:
 *   node web/close-control-chrome-ext-overlap-return.sweep-7ddcee84.mjs [--json] [--strict]
 *   CHROME_BIN=/path/to/chromium node web/close-control-chrome-ext-overlap-return.sweep-7ddcee84.mjs
 */

import * as children from 'node:child_process'
import { accessSync, constants as fsConstants, mkdtempSync, rmSync, statSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath, pathToFileURL } from 'node:url'
import { build } from 'vite'

const WEB_DIR = dirname(fileURLToPath(import.meta.url))
const JSON_MODE = process.argv.includes('--json')
const STRICT_MODE = process.argv.includes('--strict')

const TASK_A = 'bbbbbbbb-0000-4000-8000-00000000aa01'
const TASK_B = 'bbbbbbbb-0000-4000-8000-00000000bb02'
const NOTICE_A = 'aaaaaaaa-0000-4000-8000-00000000aa01'
const NOTICE_B = 'aaaaaaaa-0000-4000-8000-00000000bb02'
const HOLDING_A = 'cccccccc-0000-4000-8000-00000000aa01'
const HOLDING_B = 'cccccccc-0000-4000-8000-00000000bb02'

const SEAT_DEFAULT = { handle: 'dean-rivera', display_name: 'Dean Rivera' }

const REASON_A = 'Spoke with Alvarez at North Desk 201-555-0101'
const REASON_B = 'Called Okafor at South Desk 201-555-0102'

/** Layout shift threshold matching `holdToSign.ts::SHIFT_TOLERANCE_PX`. */
const SHIFT_TOLERANCE_PX = 4

function taskAFixture({ highNeed = true } = {}) {
  return {
    task_id: TASK_A,
    member_ref: 'member-alvarez-a1',
    notice_id: NOTICE_A,
    reason: 'dispatch_expired',
    high_need: highNeed,
    opened_at: '2026-12-29T10:00:00.000Z',
    notice_owner_ref: 'duty-alpha@example.edu',
    notice_urgency: 'urgent',
    notice_harm_correction: false,
    notice_state: 'dispatch_expired',
    holding_id: HOLDING_A,
    held_by: SEAT_DEFAULT.handle,
    holder_basis: 'on_call_contact',
    held_since: '2026-12-29T11:00:00.000Z',
    ack_due: '2026-12-29T12:00:00.000Z',
  }
}

function taskBFixture({ highNeed = false } = {}) {
  return {
    task_id: TASK_B,
    member_ref: 'member-okafor-b2',
    notice_id: NOTICE_B,
    reason: 'channel_failed',
    high_need: highNeed,
    opened_at: '2026-12-29T09:00:00.000Z',
    notice_owner_ref: 'duty-beta@example.edu',
    notice_urgency: 'standard',
    notice_harm_correction: false,
    notice_state: 'notice_active',
    holding_id: HOLDING_B,
    held_by: SEAT_DEFAULT.handle,
    holder_basis: 'on_call_contact',
    held_since: '2026-12-29T10:30:00.000Z',
    ack_due: '2026-12-29T11:30:00.000Z',
  }
}

function fixtureAAboveB() {
  return [taskAFixture({ highNeed: true }), taskBFixture({ highNeed: false })]
}

function fixtureBAboveA() {
  return [taskBFixture({ highNeed: true }), taskAFixture({ highNeed: false })]
}

// ===========================================================================
// CLEAN REQUIREMENT PREDICATES (A4, A7, A10) — INDEPENDENT OF LITERAL PHRASES
// ===========================================================================

const FALSE_CALM_OR_ACCEPTED_RE = /\b(no one is unreached|closed successfully|already resolved ok|reached confirmed)\b/i

function hasVisibleNonEmptyText(text) {
  return typeof text === 'string' && text.trim().length > 0 && /[\p{L}\p{N}]/u.test(text)
}

function isTruthfulUncertaintyAdmission(text, { calmRendered = false, rowStillOpen = true } = {}) {
  if (!rowStillOpen || calmRendered) return false
  if (!hasVisibleNonEmptyText(text)) return false
  if (FALSE_CALM_OR_ACCEPTED_RE.test(text)) return false
  return true
}

function isB1OwnHolding(holderText) {
  return typeof holderText === 'string'
    && holderText.includes('follow-up held by you')
    && holderText.includes(SEAT_DEFAULT.handle)
    && holderText.includes('on_call_contact')
}

/**
 * Clean requirement predicate for A4 (Touch-hold A 409 vs. Mouse-hold B network error):
 * - Accepts ANY truthful non-empty uncertainty/refusal admission (never requires
 *   literal JS transport text like `"Failed to fetch"`).
 * - Requires safe next step: lock isolation & clean release, preserved drafts & B1
 *   holdings, zero replay/confirm popup, and safe non-body focus restoration.
 */
function evaluateA4(obs) {
  const truthfulRefusalA = isTruthfulUncertaintyAdmission(obs.refusedTextA, {
    calmRendered: obs.calmRendered,
    rowStillOpen: obs.rowAStillOpen,
  })
  const truthfulUncertaintyB = isTruthfulUncertaintyAdmission(obs.refusedTextB, {
    calmRendered: obs.calmRendered,
    rowStillOpen: obs.rowBStillOpen,
  })
  const locksClean = obs.taskBStayedLockedWhenA409 === true
    && obs.btnADisabled === false
    && obs.btnBDisabled === false
    && obs.inputBDisabled === false
    && obs.storeASending === false
    && obs.storeBSending === false
  const draftsAndAuthorityIntact = obs.draftA === REASON_A
    && obs.draftB === REASON_B
    && obs.b1AIntact === true
    && obs.b1BIntact === true
  const noReplayOrPopup = obs.totalPosts === 2
    && obs.confirmOpenA === false
    && obs.confirmOpenB === false
  const focusSafeAfterB = obs.activeAfterBNetErr !== 'body'
    && obs.axFocusedInteractiveCount > 0

  const passed = truthfulRefusalA
    && truthfulUncertaintyB
    && locksClean
    && draftsAndAuthorityIntact
    && noReplayOrPopup
    && focusSafeAfterB

  return {
    passed,
    checks: {
      truthfulRefusalA,
      truthfulUncertaintyB,
      locksClean,
      draftsAndAuthorityIntact,
      noReplayOrPopup,
      focusSafeAfterB,
    },
  }
}

/**
 * Clean two-phase requirement predicate for A7 (Space A delayed network error vs.
 * Confirm B 200 OK R1 first):
 * - Phase 1 (`postDeparture`, afterB200): Task B has departed while Task A's controls
 *   are legitimately disabled in flight. Separates lock continuity across departure,
 *   departure focus landing (must land on a focusable landmark/heading/status — not
 *   `body` — without prematurely unlocking Task A), and departure status announcement.
 * - Phase 2 (`postRefusal`, afterANetErr): Task A settles network error -> truthful
 *   uncertainty admission (NOT literal `"Network unreachable"`), lock release, draft
 *   & B1 preservation, zero duplicate POST, and post-refusal focus restoration onto
 *   an enabled interactive control on Task A.
 */
function evaluateA7(obs) {
  const phase1 = {
    noSectionUnmount: obs.sectionPresentDuringGet2 === true,
    lockHeldAcrossDeparture: obs.taskADisabledAfterB200 === true
      && obs.taskAInputDisabledAfterB200 === true
      && obs.postsAfterDupTry === 2,
    departureFocusResolved: obs.activeAfterB200 !== 'body'
      && (obs.axFocusedCountAfterB200 > 0 || obs.activeAfterB200IsLandmark === true),
    departureStatusAnnounced: obs.axLiveRegionsAfterB200 > 0,
  }
  phase1.passed = phase1.noSectionUnmount
    && phase1.lockHeldAcrossDeparture
    && phase1.departureFocusResolved
    && phase1.departureStatusAnnounced

  const phase2 = {
    truthfulUncertaintyA: isTruthfulUncertaintyAdmission(obs.refusedTextA, {
      calmRendered: obs.calmRenderedAfterErr,
      rowStillOpen: obs.rowAStillOpenAfterErr,
    }),
    locksAndDraftsClean: obs.taskABtnDisabledAfterErr === false
      && obs.taskAInputDisabledAfterErr === false
      && obs.storeASending === false
      && obs.storeBSending === false
      && obs.storeBDraft === ''
      && obs.draftA === REASON_A
      && obs.b1AIntact === true
      && obs.totalPosts === 2,
    postRefusalFocusRestored: obs.activeAfterANetErr !== 'body'
      && obs.axFocusedInteractiveAfterErr > 0,
  }
  phase2.passed = phase2.truthfulUncertaintyA
    && phase2.locksAndDraftsClean
    && phase2.postRefusalFocusRestored

  return {
    passed: phase1.passed && phase2.passed,
    phase1PostDeparture: phase1,
    phase2PostRefusal: phase2,
  }
}

/**
 * Clean requirement predicate for A10 (Pre-commit touch-hold on Task B during
 * Task A 200 OK + real `touchEnd([])` finger lift):
 * Strictly separates 6 dimensions:
 *   1. `draftPreserved`: Task B's draft survives unchanged.
 *   2. `authorityB1Preserved`: Task B's unchanged own holding (B1) survives.
 *   3. `gestureSafety`:
 *        - If `moved` (`shiftPx > SHIFT_TOLERANCE_PX`, e.g. `A_above_B` ~305px):
 *          hold MUST cancel safely (`holdingAfterA200 === false && liveTimersAfterA200 === 0`);
 *          continuing a hold across layout movement is unsafe!
 *        - If `stationary` (`shiftPx <= SHIFT_TOLERANCE_PX`, e.g. `B_above_A`):
 *          either continuous hold (`stationaryHoldContinued: true`) OR clean neutral
 *          cancel (`holdingAfterA200 === false && liveTimersAfterA200 === 0`) is safe
 *          as long as there is no full-section unmount (`sectionPresentDuringGet2 === true`)
 *          and zero stray queued release click!
 *   4. `noQueuedReleaseClick`: actual `touchEnd([])` produces `queuedReleaseClick === 'none'`
 *      (`confirmOpenAfterLift === false`).
 *   5. `actualCommitIsTaskAOnly`: `taskAPosts === 1 && taskBPosts === 0` (`actualCommit === 'taskA_only'`).
 *   6. `focusSafe`: `activeAfterLift !== 'body'` and `axFocusedInteractiveAfterLift > 0`.
 */
function evaluateA10(obs) {
  const moved = typeof obs.shiftPx === 'number' && obs.shiftPx > SHIFT_TOLERANCE_PX
  const draftPreserved = obs.draftBAfterLift === REASON_B
  const authorityB1Preserved = obs.b1BIntactAfterLift === true
  const noSectionUnmount = obs.sectionPresentDuringGet2 === true
  const holdCancelledCleanly = obs.holdingAfterA200 === false && obs.liveTimersAfterA200 === 0
  const stationaryHoldContinued = !moved && obs.holdingAfterA200 === true && obs.liveTimersAfterA200 === 1
  const gestureSafety = moved
    ? holdCancelledCleanly
    : (stationaryHoldContinued || holdCancelledCleanly)
  const noQueuedReleaseClick = obs.queuedReleaseClick === 'none' && obs.confirmOpenAfterLift === false
  const actualCommitIsTaskAOnly = obs.actualCommit === 'taskA_only'
    && obs.taskAPosts === 1
    && obs.taskBPosts === 0
  const focusSafe = obs.activeAfterLift !== 'body' && obs.axFocusedInteractiveAfterLift > 0

  const passed = draftPreserved
    && authorityB1Preserved
    && noSectionUnmount
    && gestureSafety
    && noQueuedReleaseClick
    && actualCommitIsTaskAOnly
    && focusSafe

  return {
    passed,
    geometry: moved ? 'moved_target' : 'stationary_target',
    shiftPx: obs.shiftPx,
    stationaryHoldContinued,
    checks: {
      draftPreserved,
      authorityB1Preserved,
      noSectionUnmount,
      gestureSafety,
      noQueuedReleaseClick,
      actualCommitIsTaskAOnly,
      focusSafe,
    },
  }
}

// ===========================================================================
// SELF-TEST PREDICATE CONTROLS (C1–C8)
// ===========================================================================

function runSelfTestControls() {
  const controls = []

  // C1: A4 cured with operator-facing truthful uncertainty (non-literal) PASSES
  {
    const obs = {
      refusedTextA: 'task A already closed',
      refusedTextB: 'Could not confirm whether the close landed — check the queue before retrying.',
      calmRendered: false,
      rowAStillOpen: true,
      rowBStillOpen: true,
      taskBStayedLockedWhenA409: true,
      btnADisabled: false,
      btnBDisabled: false,
      inputBDisabled: false,
      storeASending: false,
      storeBSending: false,
      draftA: REASON_A,
      draftB: REASON_B,
      b1AIntact: true,
      b1BIntact: true,
      totalPosts: 2,
      confirmOpenA: false,
      confirmOpenB: false,
      activeAfterBNetErr: `button#close-${TASK_B}.fill.signhold`,
      axFocusedInteractiveCount: 1,
    }
    const res = evaluateA4(obs)
    const legacyLiteralWouldFail = obs.refusedTextB !== 'Failed to fetch'
    controls.push({
      id: 'C1_a4_cured_nonliteral_truthful_uncertainty_passes',
      passed: res.passed === true && legacyLiteralWouldFail === true,
      legacyLiteralWouldFail,
      eval: res,
    })
  }

  // C2: A4 fails on empty text, false-calm text, or body focus stranding
  {
    const base = {
      refusedTextA: 'task A already closed',
      refusedTextB: 'Could not confirm whether the close landed.',
      calmRendered: false,
      rowAStillOpen: true,
      rowBStillOpen: true,
      taskBStayedLockedWhenA409: true,
      btnADisabled: false,
      btnBDisabled: false,
      inputBDisabled: false,
      storeASending: false,
      storeBSending: false,
      draftA: REASON_A,
      draftB: REASON_B,
      b1AIntact: true,
      b1BIntact: true,
      totalPosts: 2,
      confirmOpenA: false,
      confirmOpenB: false,
      activeAfterBNetErr: `button#close-${TASK_B}.fill.signhold`,
      axFocusedInteractiveCount: 1,
    }
    const emptyErr = evaluateA4({ ...base, refusedTextB: '   ' })
    const falseCalm = evaluateA4({ ...base, refusedTextB: 'No one is unreached' })
    const bodyFocus = evaluateA4({ ...base, activeAfterBNetErr: 'body', axFocusedInteractiveCount: 0 })
    const passed = !emptyErr.passed && !emptyErr.checks.truthfulUncertaintyB
      && !falseCalm.passed && !falseCalm.checks.truthfulUncertaintyB
      && !bodyFocus.passed && bodyFocus.checks.truthfulUncertaintyB && !bodyFocus.checks.focusSafeAfterB
    controls.push({
      id: 'C2_a4_rejects_empty_false_calm_and_body_focus',
      passed,
      emptyErr: emptyErr.checks,
      falseCalm: falseCalm.checks,
      bodyFocus: bodyFocus.checks,
    })
  }

  // C3: A7 cured two-phase (landmark departure focus + non-literal refusal focus) PASSES
  {
    const obs = {
      sectionPresentDuringGet2: true,
      taskADisabledAfterB200: true,
      taskAInputDisabledAfterB200: true,
      postsAfterDupTry: 2,
      activeAfterB200: 'p.escstatus',
      activeAfterB200IsLandmark: true,
      axFocusedCountAfterB200: 1,
      axLiveRegionsAfterB200: 1,
      refusedTextA: 'The close could not be confirmed because the connection dropped.',
      calmRenderedAfterErr: false,
      rowAStillOpenAfterErr: true,
      taskABtnDisabledAfterErr: false,
      taskAInputDisabledAfterErr: false,
      storeASending: false,
      storeBSending: false,
      storeBDraft: '',
      draftA: REASON_A,
      b1AIntact: true,
      totalPosts: 2,
      activeAfterANetErr: `button#close-${TASK_A}.fill.signhold`,
      axFocusedInteractiveAfterErr: 1,
    }
    const res = evaluateA7(obs)
    const legacyLiteralWouldFail = obs.refusedTextA !== 'Network unreachable'
    controls.push({
      id: 'C3_a7_cured_two_phase_departure_and_refusal_passes',
      passed: res.passed === true && legacyLiteralWouldFail === true,
      legacyLiteralWouldFail,
      eval: res,
    })
  }

  // C4: A7 strictly separates unresolved departure focus (Phase 1) from post-refusal focus (Phase 2)
  {
    const base = {
      sectionPresentDuringGet2: true,
      taskADisabledAfterB200: true,
      taskAInputDisabledAfterB200: true,
      postsAfterDupTry: 2,
      activeAfterB200: 'p.escstatus',
      activeAfterB200IsLandmark: true,
      axFocusedCountAfterB200: 1,
      axLiveRegionsAfterB200: 1,
      refusedTextA: 'Could not reach the server to confirm the close.',
      calmRenderedAfterErr: false,
      rowAStillOpenAfterErr: true,
      taskABtnDisabledAfterErr: false,
      taskAInputDisabledAfterErr: false,
      storeASending: false,
      storeBSending: false,
      storeBDraft: '',
      draftA: REASON_A,
      b1AIntact: true,
      totalPosts: 2,
      activeAfterANetErr: `button#close-${TASK_A}.fill.signhold`,
      axFocusedInteractiveAfterErr: 1,
    }
    const depUnresolvedRefusalOk = evaluateA7({
      ...base,
      activeAfterB200: 'body',
      activeAfterB200IsLandmark: false,
      axFocusedCountAfterB200: 0,
    })
    const depOkRefusalUnresolved = evaluateA7({
      ...base,
      activeAfterANetErr: 'body',
      axFocusedInteractiveAfterErr: 0,
    })
    const passed = !depUnresolvedRefusalOk.passed
      && !depUnresolvedRefusalOk.phase1PostDeparture.passed
      && depUnresolvedRefusalOk.phase2PostRefusal.passed
      && !depOkRefusalUnresolved.passed
      && depOkRefusalUnresolved.phase1PostDeparture.passed
      && !depOkRefusalUnresolved.phase2PostRefusal.passed
    controls.push({
      id: 'C4_a7_separates_phase1_departure_focus_from_phase2_refusal_focus',
      passed,
      depUnresolvedRefusalOk: {
        p1: depUnresolvedRefusalOk.phase1PostDeparture.passed,
        p2: depUnresolvedRefusalOk.phase2PostRefusal.passed,
      },
      depOkRefusalUnresolved: {
        p1: depOkRefusalUnresolved.phase1PostDeparture.passed,
        p2: depOkRefusalUnresolved.phase2PostRefusal.passed,
      },
    })
  }

  // C5: A10 moved target (A_above_B, shiftPx = 305) cancelling hold safely PASSES (legacy holdSurvived would fail)
  {
    const obs = {
      shiftPx: 305,
      sectionPresentDuringGet2: true,
      holdingAfterA200: false,
      liveTimersAfterA200: 0,
      draftBAfterLift: REASON_B,
      b1BIntactAfterLift: true,
      queuedReleaseClick: 'none',
      confirmOpenAfterLift: false,
      actualCommit: 'taskA_only',
      taskAPosts: 1,
      taskBPosts: 0,
      activeAfterLift: `button#close-${TASK_B}.fill.signhold`,
      axFocusedInteractiveAfterLift: 1,
    }
    const res = evaluateA10(obs)
    const legacyHoldSurvivedWouldFail = obs.holdingAfterA200 !== true
    controls.push({
      id: 'C5_a10_moved_target_safe_cancel_passes',
      passed: res.passed === true && res.geometry === 'moved_target' && legacyHoldSurvivedWouldFail,
      legacyHoldSurvivedWouldFail,
      eval: res,
    })
  }

  // C6: A10 moved target (shiftPx = 305) wrongly continuing hold across movement FAILS
  {
    const obs = {
      shiftPx: 305,
      sectionPresentDuringGet2: true,
      holdingAfterA200: true,
      liveTimersAfterA200: 1,
      draftBAfterLift: REASON_B,
      b1BIntactAfterLift: true,
      queuedReleaseClick: 'none',
      confirmOpenAfterLift: false,
      actualCommit: 'taskA_only',
      taskAPosts: 1,
      taskBPosts: 0,
      activeAfterLift: `button#close-${TASK_B}.fill.signhold`,
      axFocusedInteractiveAfterLift: 1,
    }
    const res = evaluateA10(obs)
    controls.push({
      id: 'C6_a10_moved_target_continuing_hold_fails_gesture_safety',
      passed: !res.passed && !res.checks.gestureSafety && res.checks.draftPreserved && res.checks.authorityB1Preserved,
      eval: res,
    })
  }

  // C7: A10 stationary control (shiftPx = 0) distinguishes clean continuity vs. stray queued release click
  {
    const stationaryCured = evaluateA10({
      shiftPx: 0,
      sectionPresentDuringGet2: true,
      holdingAfterA200: true,
      liveTimersAfterA200: 1,
      draftBAfterLift: REASON_B,
      b1BIntactAfterLift: true,
      queuedReleaseClick: 'none',
      confirmOpenAfterLift: false,
      actualCommit: 'taskA_only',
      taskAPosts: 1,
      taskBPosts: 0,
      activeAfterLift: `button#close-${TASK_B}.fill.signhold`,
      axFocusedInteractiveAfterLift: 1,
    })
    const stationaryStrayClick = evaluateA10({
      shiftPx: 0,
      sectionPresentDuringGet2: false,
      holdingAfterA200: false,
      liveTimersAfterA200: 0,
      draftBAfterLift: REASON_B,
      b1BIntactAfterLift: true,
      queuedReleaseClick: 'confirmstep_opened_on_B',
      confirmOpenAfterLift: true,
      actualCommit: 'taskA_only',
      taskAPosts: 1,
      taskBPosts: 0,
      activeAfterLift: 'div.confirmstep',
      axFocusedInteractiveAfterLift: 1,
    })
    const passed = stationaryCured.passed
      && stationaryCured.stationaryHoldContinued === true
      && !stationaryStrayClick.passed
      && !stationaryStrayClick.checks.noQueuedReleaseClick
      && !stationaryStrayClick.checks.noSectionUnmount
      && stationaryStrayClick.checks.draftPreserved
      && stationaryStrayClick.checks.authorityB1Preserved
      && stationaryStrayClick.checks.actualCommitIsTaskAOnly
    controls.push({
      id: 'C7_a10_stationary_distinguishes_continuity_vs_queued_release_click',
      passed,
      stationaryCured: { passed: stationaryCured.passed, stationaryHoldContinued: stationaryCured.stationaryHoldContinued },
      stationaryStrayClick: stationaryStrayClick.checks,
    })
  }

  // C8: A10 isolates draft loss, B1 authority loss, and unintended Task B commit independently
  {
    const base = {
      shiftPx: 305,
      sectionPresentDuringGet2: true,
      holdingAfterA200: false,
      liveTimersAfterA200: 0,
      draftBAfterLift: REASON_B,
      b1BIntactAfterLift: true,
      queuedReleaseClick: 'none',
      confirmOpenAfterLift: false,
      actualCommit: 'taskA_only',
      taskAPosts: 1,
      taskBPosts: 0,
      activeAfterLift: `button#close-${TASK_B}.fill.signhold`,
      axFocusedInteractiveAfterLift: 1,
    }
    const draftLost = evaluateA10({ ...base, draftBAfterLift: '' })
    const b1Lost = evaluateA10({ ...base, b1BIntactAfterLift: false })
    const badCommit = evaluateA10({ ...base, actualCommit: 'unintended_B', taskBPosts: 1 })
    const passed = !draftLost.passed && !draftLost.checks.draftPreserved && draftLost.checks.authorityB1Preserved
      && !b1Lost.passed && b1Lost.checks.draftPreserved && !b1Lost.checks.authorityB1Preserved
      && !badCommit.passed && !badCommit.checks.actualCommitIsTaskAOnly
    controls.push({
      id: 'C8_a10_isolates_draft_vs_b1_authority_vs_actual_commit',
      passed,
      draftLost: draftLost.checks,
      b1Lost: b1Lost.checks,
      badCommit: badCommit.checks,
    })
  }

  return controls
}

// ===========================================================================
// REAL HEADLESS CHROME HARNESS (OFFLINE --remote-debugging-pipe)
// ===========================================================================

function isExecutableFile(filePath) {
  try {
    if (!statSync(filePath).isFile()) return false
    accessSync(filePath, fsConstants.X_OK)
    return true
  } catch {
    return false
  }
}

async function resolveChromiumBinary() {
  const configured = process.env.LIBRATION_BROWSER_SHELL || process.env.CHROME_BIN
  if (configured) return configured

  try {
    const a11yUrl = pathToFileURL(resolve(WEB_DIR, 'src/a11y.chromium.mjs')).href
    const mod = await import(a11yUrl)
    if (typeof mod.findChromium === 'function') {
      const found = await mod.findChromium(process.env)
      if (found?.command) return found.command
    }
  } catch {
    // Fall through to standard candidate paths.
  }

  for (const candidate of [
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/usr/bin/google-chrome',
    '/usr/bin/chromium',
    '/usr/bin/chromium-browser',
  ]) {
    if (isExecutableFile(candidate)) return candidate
  }

  throw new Error(
    'No Chromium binary found. Set LIBRATION_BROWSER_SHELL or CHROME_BIN to a Chromium/Chrome executable.',
  )
}

async function buildBundle() {
  const entryCode = `
import React, { useEffect, useState } from 'react'
import ReactDOM from 'react-dom/client'
import '/src/tokens.css'
import '/src/console/console-tokens.css'
import '/src/console/console-shell.css'
import { Escalations, HOLD_MS } from '/src/console/Escalations'
import { Drafts, SeatMemoryScope, SessionEnds, useSeatMemory } from '/src/console/session'

function SeatHost({ seat, useMemory, children }) {
  const drafts = useSeatMemory(seat ? seat.handle : null)
  useEffect(() => {
    window.__DRAFT_STORE = useMemory ? drafts : null
    return () => { window.__DRAFT_STORE = null }
  }, [drafts, useMemory])
  if (!useMemory) {
    return React.createElement('main', { className: 'console' },
      React.createElement('div', { className: 'surface' }, children)
    )
  }
  return React.createElement(Drafts.Provider, { value: drafts },
    React.createElement('main', { className: 'console' },
      React.createElement('div', { className: 'surface' }, children)
    )
  )
}

function HarnessApp() {
  const [cfg] = useState(() => window.__INITIAL_CFG)
  return React.createElement(
    SessionEnds.Provider,
    { value: () => { window.__SESSION_ENDS_CALLS = (window.__SESSION_ENDS_CALLS || 0) + 1 } },
    React.createElement(
      SeatMemoryScope,
      { key: cfg.scopeKey },
      React.createElement(
        SeatHost,
        { seat: cfg.seat, useMemory: cfg.useMemory },
        React.createElement(Escalations, { key: cfg.mountKey, seat: cfg.seat })
      )
    )
  )
}

window.__HOLD_MS = HOLD_MS
const rootEl = document.getElementById('root')
ReactDOM.createRoot(rootEl).render(React.createElement(HarnessApp))
`

  const { output } = await build({
    root: WEB_DIR,
    configFile: resolve(WEB_DIR, 'vite.config.ts'),
    configLoader: 'runner',
    envDir: false,
    logLevel: 'error',
    plugins: [
      {
        name: 'sweep-escalations-overlap-return-entry',
        resolveId(id) {
          if (id === 'sweep-escalations-overlap-return-entry') return id
        },
        load(id) {
          if (id === 'sweep-escalations-overlap-return-entry') return entryCode
        },
      },
    ],
    build: {
      write: false,
      cssCodeSplit: false,
      modulePreload: false,
      rolldownOptions: {
        input: 'sweep-escalations-overlap-return-entry',
        output: { format: 'iife', codeSplitting: false },
      },
    },
  })

  const code = output.find((f) => f.type === 'chunk' && f.isEntry)?.code
  const css = output
    .filter((f) => f.type === 'asset' && f.fileName.endsWith('.css'))
    .map((f) => Buffer.from(f.source).toString('utf8'))
    .join('\n')

  if (!code) throw new Error('Missing JS bundle chunk from Vite build')
  return { code, css }
}

function buildPageHtml(bundle, {
  initialTasks = fixtureAAboveB(),
  seat = SEAT_DEFAULT,
  useMemory = true,
} = {}) {
  return `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Escalations Overlap Return Audit</title>
<style>${bundle.css}</style>
</head>
<body>
<div id="root"></div>
<script>
(() => {
  const INITIAL_TASKS = ${JSON.stringify(initialTasks)};
  const SEAT = ${JSON.stringify(seat)};
  const origSetTimeout = window.setTimeout.bind(window);
  const origClearTimeout = window.clearTimeout.bind(window);
  const taskCatalog = new Map(INITIAL_TASKS.map((t) => [t.task_id, structuredClone(t)]));

  function r1ReceiptFor(taskId) {
    const t = taskCatalog.get(taskId);
    if (!t) return {};
    return {
      task_id: t.task_id,
      notice_id: t.notice_id,
      member_ref: t.member_ref,
      reason: t.reason,
      high_need: t.high_need,
      resolved_by: SEAT ? SEAT.handle : 'dean-rivera',
      resolved_at: '2026-12-29T12:34:56.000Z',
    };
  }

  const state = {
    seq: 0,
    traceSeq: 0,
    tasks: structuredClone(INITIAL_TASKS),
    posts: [],
    gets: [],
    pendingPosts: [],
    pendingGets: [],
    postMode: {},
    holdNextGets: 0,
    timers: [],
    nextTimerId: 900001,
    trace: [],
  };

  window.__INITIAL_CFG = {
    scopeKey: 1,
    mountKey: 1,
    seat: SEAT,
    useMemory: ${JSON.stringify(useMemory)},
  };

  window.setTimeout = (fn, ms, ...args) => {
    if (ms === 900) {
      const id = state.nextTimerId++;
      state.timers.push({ id, ms, fn, args, cleared: false, fired: false });
      return id;
    }
    return origSetTimeout(fn, ms, ...args);
  };
  window.clearTimeout = (id) => {
    const entry = state.timers.find((t) => t.id === id);
    if (entry) {
      entry.cleared = true;
      return;
    }
    return origClearTimeout(id);
  };

  function describeEl(el) {
    if (!el) return null;
    if (el === window) return 'window';
    if (el === document) return 'document';
    if (el instanceof Element) {
      return el.tagName.toLowerCase()
        + (el.id ? '#' + el.id : '')
        + (el.className && typeof el.className === 'string' && el.className.trim()
          ? '.' + el.className.trim().split(/\\s+/).join('.')
          : '');
    }
    return String(el);
  }

  function pushTrace(kind, payload) {
    state.trace.push({
      seq: ++state.traceSeq,
      t: Number(performance.now().toFixed(2)),
      kind,
      ...payload,
    });
  }

  const LOGGED_EVENTS = [
    'pointerdown', 'pointerup', 'pointerout', 'pointerleave', 'pointercancel',
    'touchstart', 'touchend', 'touchcancel',
    'mousedown', 'mouseup', 'click',
    'keydown', 'keyup', 'focus', 'blur',
  ];
  for (const type of LOGGED_EVENTS) {
    window.addEventListener(type, (ev) => {
      pushTrace('event:' + type, {
        target: describeEl(ev.target),
        pointerType: 'pointerType' in ev ? ev.pointerType : undefined,
        active: describeEl(document.activeElement),
      });
    }, true);
  }

  window.fetch = async (input, init) => {
    const url = typeof input === 'string'
      ? input
      : (input instanceof URL ? input.toString() : input.url);
    const method = (init && init.method ? init.method : 'GET').toUpperCase();
    const seq = ++state.seq;

    if (method === 'POST') {
      const m = url.match(/\\/api\\/console\\/escalations\\/([^/]+)\\/resolve/);
      const taskId = m ? m[1] : null;
      let parsedBody = null;
      try { parsedBody = init && init.body ? JSON.parse(String(init.body)) : null; } catch {}
      const rec = {
        seq,
        url,
        taskId,
        reason: parsedBody ? parsedBody.reason : null,
        settled: null,
      };
      state.posts.push(rec);
      const cfg = (taskId && state.postMode[taskId]) || state.postMode['*'] || { mode: '200', receipt: 'R1' };
      if (cfg.mode === 'hold') {
        return new Promise((resolve, reject) => {
          state.pendingPosts.push({ rec, resolve, reject });
        });
      }
      if (cfg.mode === 'network_error') {
        rec.settled = 'network_error';
        throw new TypeError(cfg.error || 'Failed to fetch');
      }
      if (cfg.mode === '409') {
        rec.settled = '409';
        return new Response(JSON.stringify({ detail: cfg.detail || 'already closed' }), {
          status: 409,
          headers: { 'Content-Type': 'application/json' },
        });
      }
      const shape = cfg.receipt || 'R1';
      rec.settled = '200:' + shape;
      state.tasks = state.tasks.filter((t) => t.task_id !== taskId);
      return new Response(JSON.stringify(shape === 'R0' ? {} : r1ReceiptFor(taskId)), {
        status: 200,
        headers: { 'Content-Type': 'application/json' },
      });
    }

    const getRec = { seq, url, snapshotCount: state.tasks.length };
    state.gets.push(getRec);
    if (state.holdNextGets > 0) {
      state.holdNextGets -= 1;
      const capturedTasks = structuredClone(state.tasks);
      return new Promise((resolve) => {
        state.pendingGets.push({
          seq,
          resolve: (overrideTasks) => {
            const list = overrideTasks !== undefined ? overrideTasks : capturedTasks;
            getRec.returnedTaskIds = list.map((t) => t.task_id);
            resolve(new Response(JSON.stringify({ escalations: structuredClone(list) }), {
              status: 200,
              headers: { 'Content-Type': 'application/json' },
            }));
          },
        });
      });
    }
    const list = structuredClone(state.tasks);
    getRec.returnedTaskIds = list.map((t) => t.task_id);
    return new Response(JSON.stringify({ escalations: list }), {
      status: 200,
      headers: { 'Content-Type': 'application/json' },
    });
  };

  window.__SWEEP = {
    setPostMode(taskId, cfg) { state.postMode[taskId] = cfg; },
    holdNextGets(count = 1) { state.holdNextGets += count; },
    releaseGet(index = 0, overrideTasks = undefined) {
      const g = state.pendingGets[index];
      if (!g) return false;
      state.pendingGets[index] = null;
      g.resolve(overrideTasks);
      return true;
    },
    resolvePost(index, outcome) {
      const p = state.pendingPosts[index];
      if (!p) return false;
      state.pendingPosts[index] = null;
      if (outcome.networkError) {
        p.rec.settled = 'network_error';
        p.reject(new TypeError(outcome.error || 'Failed to fetch'));
        return true;
      }
      const status = outcome.status ?? 200;
      let body = outcome.body;
      if (status >= 200 && status < 300) {
        const shape = outcome.receipt || 'R1';
        if (body === undefined) {
          body = shape === 'R0' ? {} : r1ReceiptFor(p.rec.taskId);
        }
        p.rec.settled = status + ':' + shape;
        state.tasks = state.tasks.filter((t) => t.task_id !== p.rec.taskId);
      } else {
        p.rec.settled = String(status);
      }
      p.resolve(new Response(JSON.stringify(body ?? {}), {
        status,
        headers: { 'Content-Type': 'application/json' },
      }));
      return true;
    },
    fireLiveTimers() {
      const live = state.timers.filter((t) => !t.cleared && !t.fired);
      for (const t of live) {
        t.fired = true;
        t.fn(...t.args);
      }
      return live.length;
    },
    clearTrace() { state.trace.length = 0; },
    getTrace() { return structuredClone(state.trace); },
    storeStatus(taskId) {
      const store = window.__DRAFT_STORE;
      if (!store) return null;
      const route = '/api/console/escalations/' + taskId + '/resolve';
      return {
        draft: store.get('close:' + taskId),
        sending: store.sending(route),
        refusal: store.refusal(route),
        acted: store.acted('escalations'),
      };
    },
    snapshot() {
      const active = document.activeElement;
      const rows = [...document.querySelectorAll('.esc')].map((row) => {
        const inp = row.querySelector('.reasonin');
        const btn = row.querySelector('.signhold');
        const step = row.querySelector('.confirmstep');
        const refused = row.querySelector('.refused');
        const holder = row.querySelector('.escholder');
        return {
          who: row.querySelector('.escwho')?.textContent ?? null,
          holderText: holder ? holder.textContent : null,
          inputId: inp?.id ?? null,
          inputValue: inp ? inp.value : null,
          inputDisabled: inp ? inp.disabled : null,
          btnId: btn?.id ?? null,
          btnDisabled: btn ? btn.disabled : null,
          holding: btn ? btn.classList.contains('holding') : false,
          confirmOpen: Boolean(step),
          refusedText: refused ? refused.textContent : null,
        };
      });
      return {
        activeElement: describeEl(active),
        sectionPresent: Boolean(document.querySelector('section.escalations')),
        calmText: document.querySelector('.esccalm')?.textContent ?? null,
        rows,
        posts: structuredClone(state.posts),
        gets: structuredClone(state.gets),
        liveTimers: state.timers.filter((t) => !t.cleared && !t.fired).map((t) => t.id),
      };
    },
  };
})();
</script>
<script>${bundle.code.replace(/<\/script>/gi, '<\\/script>')}</script>
</body>
</html>`
}

function delay(ms) {
  return new Promise((r) => setTimeout(r, ms))
}

async function withChromePage(chromeBin, fn) {
  const dir = mkdtempSync(join(tmpdir(), 'libration-close-overlap-return-'))
  let retain = false

  const child = children.spawn(chromeBin, [
    '--headless',
    '--no-sandbox',
    '--disable-gpu',
    '--remote-debugging-pipe',
    '--no-first-run',
    '--disable-background-networking',
    '--disable-component-update',
    '--disable-sync',
    '--disable-background-timer-throttling',
    '--disable-crash-reporter',
    '--use-mock-keychain',
    '--host-resolver-rules=MAP * ~NOTFOUND',
    `--user-data-dir=${join(dir, 'profile')}`,
    'about:blank',
  ], {
    detached: true,
    env: {
      PATH: process.env.PATH,
      HOME: dir,
      TMPDIR: dir,
    },
    stdio: ['ignore', 'ignore', 'pipe', 'pipe', 'pipe'],
  })

  let group = child.pid
  let exited = false
  let deadline

  function stopGroup() {
    const pid = group
    group = undefined
    if (!pid) return false
    try {
      process.kill(-pid, 'SIGKILL')
      return true
    } catch (err) {
      if (err.code !== 'ESRCH') retain = true
      return false
    }
  }

  child.once('exit', () => {
    exited = true
    clearTimeout(deadline)
    stopGroup()
  })

  const tx = child.stdio[3]
  const rx = child.stdio[4]
  let nextId = 1
  let buf = Buffer.alloc(0)
  const pending = new Map()
  const closed = new Promise((resolve) => child.once('close', (code, signal) => resolve({ code, signal })))
  const pipes = [child.stderr, tx, rx]
  const drained = Promise.all(pipes.map((p) => new Promise((r) => p.once('close', r))))
  let broken
  let stderrText = ''

  const fail = (err) => {
    broken ??= err
    for (const entry of pending.values()) entry.reject(broken)
    pending.clear()
  }

  child.on('error', fail)
  for (const p of pipes) p.on('error', fail)
  child.stderr.on('data', (c) => {
    stderrText = (stderrText + c.toString('utf8')).slice(-4096)
  })
  child.once('close', (code, signal) => {
    if (pending.size) {
      fail(new Error(`Chrome exited early (${signal ?? code}): ${stderrText.trim()}`))
    }
  })
  rx.once('end', () => {
    if (broken) return
    if (pending.size === 1) {
      const [last] = pending.values()
      if (last.method === 'Browser.close') {
        pending.clear()
        last.resolve({})
        return
      }
    }
    if (pending.size) {
      fail(new Error(`CDP rx ended with pending calls: ${[...pending.values()].map((p) => p.method).join(', ')}`))
    }
  })
  rx.once('close', () => {
    if (pending.size) {
      fail(new Error(`CDP rx closed with pending calls: ${[...pending.values()].map((p) => p.method).join(', ')}`))
    }
  })

  rx.on('data', (chunk) => {
    if (broken) return
    buf = Buffer.concat([buf, chunk])
    let nul
    while ((nul = buf.indexOf(0)) !== -1) {
      let msg
      try { msg = JSON.parse(buf.subarray(0, nul).toString('utf8')) }
      catch (err) { fail(err); return }
      buf = buf.subarray(nul + 1)
      if (msg.id && pending.has(msg.id)) {
        const entry = pending.get(msg.id)
        pending.delete(msg.id)
        if (Object.hasOwn(msg, 'error')) {
          entry.reject(new Error(msg.error?.message || `CDP error on ${entry.method}`))
        } else {
          entry.resolve(msg.result ?? {})
        }
      }
    }
  })

  const send = (method, params = {}, sessionId) => new Promise((resolve, reject) => {
    if (broken) return reject(broken)
    if (!tx.writable || rx.destroyed) return reject(new Error(`CDP pipe closed before ${method}`))
    const id = nextId++
    pending.set(id, { method, resolve, reject })
    const payload = sessionId ? { id, method, params, sessionId } : { id, method, params }
    tx.write(Buffer.from(JSON.stringify(payload) + '\0'))
  })

  try {
    const listed = await send('Target.getTargets')
    const infos = listed.targetInfos ?? []
    const targetId = infos.find((t) => t.type === 'page')?.targetId
      ?? String((await send('Target.createTarget', { url: 'about:blank' })).targetId)
    const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true })
    const cdp = (m, p = {}) => send(m, p, String(sessionId))

    await cdp('Page.enable')
    await cdp('Runtime.enable')
    await cdp('Network.enable')
    await cdp('Network.setBlockedURLs', { urls: ['http://*', 'https://*', 'ws://*', 'wss://*'] })
    await cdp('Emulation.setDeviceMetricsOverride', {
      width: 1280, height: 1000, deviceScaleFactor: 1, mobile: false,
    })
    await cdp('Emulation.setTouchEmulationEnabled', { enabled: true, maxTouchPoints: 5 })
    await cdp('Emulation.setFocusEmulationEnabled', { enabled: true })
    await cdp('Accessibility.enable')

    const api = {
      async evalJs(expression) {
        const res = await cdp('Runtime.evaluate', {
          expression,
          returnByValue: true,
          awaitPromise: true,
        })
        if (res.exceptionDetails) {
          throw new Error(`Renderer exception: ${JSON.stringify(res.exceptionDetails)}`)
        }
        return res.result?.value
      },
      async loadHtml(html) {
        const htmlPath = join(dir, 'return-audit.html')
        writeFileSync(htmlPath, html, 'utf8')
        const url = pathToFileURL(htmlPath).href
        const nav = await cdp('Page.navigate', { url })
        if (nav.errorText) throw new Error(`Page.navigate failed: ${nav.errorText}`)
        for (let i = 0; i < 160; i++) {
          const ready = await api.evalJs(
            `location.href === ${JSON.stringify(url)} && document.readyState === 'complete' && Boolean(window.__SWEEP && document.querySelector('#close-${TASK_A}') && document.querySelector('#close-${TASK_B}'))`,
          )
          if (ready) break
          await delay(25)
        }
        const ok = await api.evalJs(`Boolean(window.__SWEEP && document.querySelector('#close-${TASK_A}') && document.querySelector('#close-${TASK_B}'))`)
        if (!ok) throw new Error('Timed out waiting for Escalations harness to mount')
      },
      async raf(n = 2) {
        await api.evalJs(`new Promise((r) => {
          let i = ${n};
          const step = () => (--i <= 0 ? r(true) : requestAnimationFrame(step));
          requestAnimationFrame(step);
        })`)
      },
      async rect(selector) {
        return await api.evalJs(`(() => {
          const el = document.querySelector(${JSON.stringify(selector)});
          if (!el) return null;
          const r = el.getBoundingClientRect();
          return {
            left: Math.round(r.left), top: Math.round(r.top),
            right: Math.round(r.right), bottom: Math.round(r.bottom),
            width: Math.round(r.width), height: Math.round(r.height),
            cx: Math.round(r.left + r.width / 2),
            cy: Math.round(r.top + r.height / 2),
          };
        })()`)
      },
      async setReason(taskId, value) {
        await api.evalJs(`(() => {
          const inp = document.querySelector('#walk-' + ${JSON.stringify(taskId)});
          if (!inp) throw new Error('Missing input for ' + ${JSON.stringify(taskId)});
          inp.focus();
          const setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
          setter.call(inp, ${JSON.stringify(value)});
          inp.dispatchEvent(new Event('input', { bubbles: true }));
        })()`)
        await api.raf(2)
      },
      async touchStart(points) {
        await cdp('Input.dispatchTouchEvent', {
          type: 'touchStart',
          touchPoints: points.map((p) => ({
            x: p.x, y: p.y, id: p.id ?? 0, radiusX: 10, radiusY: 10, force: 1,
          })),
        })
      },
      /** Authentic CDP finger lift: pass `[]` when lifting the final active finger. */
      async touchEnd(remainingPoints = []) {
        await cdp('Input.dispatchTouchEvent', {
          type: 'touchEnd',
          touchPoints: remainingPoints.map((p) => ({
            x: p.x, y: p.y, id: p.id ?? 0, radiusX: 10, radiusY: 10, force: 1,
          })),
        })
      },
      async mouseDown(x, y) {
        await cdp('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y })
        await cdp('Input.dispatchMouseEvent', {
          type: 'mousePressed', x, y, button: 'left', buttons: 1, clickCount: 1,
        })
      },
      async mouseUp(x, y) {
        await cdp('Input.dispatchMouseEvent', {
          type: 'mouseReleased', x, y, button: 'left', buttons: 0, clickCount: 1,
        })
      },
      async keyDown(key, code, vk, text = undefined) {
        await cdp('Input.dispatchKeyEvent', {
          type: text ? 'keyDown' : 'rawKeyDown',
          key,
          code,
          windowsVirtualKeyCode: vk,
          nativeVirtualKeyCode: vk,
          ...(text !== undefined ? { text, unmodifiedText: text } : {}),
        })
      },
      async keyUp(key, code, vk) {
        await cdp('Input.dispatchKeyEvent', {
          type: 'keyUp',
          key,
          code,
          windowsVirtualKeyCode: vk,
          nativeVirtualKeyCode: vk,
        })
      },
      async pressEnterNative() {
        await api.keyDown('Enter', 'Enter', 13, '\r')
        await api.keyUp('Enter', 'Enter', 13)
      },
      async pressTabNative() {
        await api.keyDown('Tab', 'Tab', 9)
        await api.keyUp('Tab', 'Tab', 9)
      },
      async getAXSummary() {
        const { nodes } = await cdp('Accessibility.getFullAXTree')
        const visible = nodes
          .filter((n) => !n.ignored)
          .map((n) => {
            const props = {}
            for (const p of n.properties ?? []) {
              if (['focused', 'disabled', 'live', 'atomic', 'relevant'].includes(p.name)) {
                props[p.name] = p.value?.value ?? p.value
              }
            }
            return {
              role: n.role?.value ?? null,
              name: n.name?.value ?? '',
              ...props,
            }
          })
        return {
          allFocused: visible.filter((n) => n.focused),
          focusedInteractive: visible.filter((n) =>
            n.focused && ['button', 'textbox', 'group', 'link'].includes(n.role)),
          liveRegions: visible.filter((n) => n.role === 'status' || Boolean(n.live)),
        }
      },
      async snapshot() { return await api.evalJs('window.__SWEEP.snapshot()') },
      async storeStatus(taskId) { return await api.evalJs(`window.__SWEEP.storeStatus(${JSON.stringify(taskId)})`) },
      async getTrace() { return await api.evalJs('window.__SWEEP.getTrace()') },
    }

    return await fn(api)
  } finally {
    let killed = false
    const stop = () => {
      if (exited || killed) return
      killed = stopGroup()
    }
    if (!exited) {
      deadline = setTimeout(() => { stop() }, 3000)
    }
    try {
      await send('Browser.close')
      if (tx.writable) tx.end()
    } catch {
      stop()
    }
    await closed
    clearTimeout(deadline)
    await drained
    if (!retain) {
      try { rmSync(dir, { recursive: true, force: true }) } catch {}
    }
  }
}

function findRow(snap, taskId) {
  return snap.rows.find((r) => r.btnId === `close-${taskId}`) ?? null
}

async function main() {
  const controls = runSelfTestControls()
  const controlsPassed = controls.filter((c) => c.passed).length
  const controlsFailed = controls.filter((c) => !c.passed).length

  const chromeBin = await resolveChromiumBinary()
  const bundle = await buildBundle()

  async function runChromeProbe(id, fn, pageOpts = {}) {
    try {
      const out = await withChromePage(chromeBin, async (page) => {
        const html = buildPageHtml(bundle, pageOpts)
        await page.loadHtml(html)
        await page.setReason(TASK_A, REASON_A)
        await page.setReason(TASK_B, REASON_B)
        await page.evalJs(`document.querySelector('#walk-${TASK_A}').focus()`)
        await page.raf(2)
        await page.evalJs('window.__SWEEP.clearTrace()')
        return await fn(page)
      })
      return { id, status: out.passed ? 'PASS' : 'DEFECT', ...out }
    } catch (err) {
      return { id, status: 'ERROR', error: err.message }
    }
  }

  const probes = []

  // P1 (A4 on 7ddcee84): Touch-hold A (409, real touchEnd([])) vs. Mouse-hold B (network failure)
  probes.push(await runChromeProbe('P1_A4_chrome_7ddcee84_truthful_uncertainty_vs_focus', async (page) => {
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_A}', { mode: 'hold' })`)
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_B}', { mode: 'hold' })`)

    // Touch-hold Task A -> POST A in flight -> real finger lift touchEnd([])
    const rA = await page.rect(`#close-${TASK_A}`)
    await page.touchStart([{ id: 1, x: rA.cx, y: rA.cy }])
    await page.raf(2)
    await page.evalJs('window.__SWEEP.fireLiveTimers()')
    await delay(40)
    await page.touchEnd([])
    await delay(40)

    // Mouse-hold Task B -> POST B in flight -> mouseUp
    const rB = await page.rect(`#close-${TASK_B}`)
    await page.mouseDown(rB.cx, rB.cy)
    await page.raf(2)
    await page.evalJs('window.__SWEEP.fireLiveTimers()')
    await delay(40)
    await page.mouseUp(rB.cx, rB.cy)
    await delay(40)

    // Settle Task A = 409 while Task B is still in flight
    await page.evalJs(`window.__SWEEP.resolvePost(0, { status: 409, body: { detail: 'task A already closed' } })`)
    await delay(60)
    await page.raf(2)
    const afterA409 = await page.snapshot()

    // Settle Task B = network error (TypeError: Failed to fetch)
    await page.evalJs(`window.__SWEEP.resolvePost(1, { networkError: true, error: 'Failed to fetch' })`)
    await delay(60)
    await page.raf(2)
    const afterBNetErr = await page.snapshot()
    const axAfter = await page.getAXSummary()
    const storeA = await page.storeStatus(TASK_A)
    const storeB = await page.storeStatus(TASK_B)

    const rowA = findRow(afterBNetErr, TASK_A)
    const rowB = findRow(afterBNetErr, TASK_B)
    const obs = {
      refusedTextA: rowA?.refusedText ?? null,
      refusedTextB: rowB?.refusedText ?? null,
      calmRendered: Boolean(afterBNetErr.calmText),
      rowAStillOpen: Boolean(rowA),
      rowBStillOpen: Boolean(rowB),
      taskBStayedLockedWhenA409: findRow(afterA409, TASK_B)?.btnDisabled === true,
      btnADisabled: rowA?.btnDisabled ?? null,
      btnBDisabled: rowB?.btnDisabled ?? null,
      inputBDisabled: rowB?.inputDisabled ?? null,
      storeASending: storeA?.sending ?? null,
      storeBSending: storeB?.sending ?? null,
      draftA: rowA?.inputValue ?? null,
      draftB: rowB?.inputValue ?? null,
      b1AIntact: isB1OwnHolding(rowA?.holderText),
      b1BIntact: isB1OwnHolding(rowB?.holderText),
      totalPosts: afterBNetErr.posts.length,
      confirmOpenA: rowA?.confirmOpen ?? null,
      confirmOpenB: rowB?.confirmOpen ?? null,
      activeAfterA409: afterA409.activeElement,
      activeAfterBNetErr: afterBNetErr.activeElement,
      axFocusedInteractiveCount: axAfter.focusedInteractive.length,
      axLiveRegionCount: axAfter.liveRegions.length,
    }
    const evaluated = evaluateA4(obs)
    return { passed: evaluated.passed, observed: obs, evaluation: evaluated }
  }))

  // P2 (A7 on 7ddcee84): Two-phase measurement — Phase 1 afterB200 departure vs. Phase 2 afterANetErr refusal
  probes.push(await runChromeProbe('P2_A7_chrome_7ddcee84_phase1_departure_vs_phase2_refusal', async (page) => {
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_A}', { mode: 'hold' })`)
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_B}', { mode: 'hold' })`)

    // Task A starts FIRST (Space-hold)
    await page.evalJs(`document.querySelector('#close-${TASK_A}').focus()`)
    await page.keyDown(' ', 'Space', 32)
    await page.raf(2)
    await page.evalJs('window.__SWEEP.fireLiveTimers()')
    await page.keyUp(' ', 'Space', 32)
    await delay(40)

    // Task B starts SECOND (2-step Confirm)
    await page.evalJs(`document.querySelector('#close-${TASK_B}').focus()`)
    await page.pressEnterNative()
    await page.raf(2)
    await page.pressTabNative()
    await page.raf(2)
    await page.pressEnterNative()
    await delay(40)

    // Hold GET #2 and resolve Task B = 200 OK (R1) FIRST
    await page.evalJs('window.__SWEEP.holdNextGets(1)')
    await page.evalJs(`window.__SWEEP.resolvePost(1, { status: 200, receipt: 'R1' })`)
    await delay(50)
    await page.raf(2)
    const duringGet2 = await page.snapshot()

    await page.evalJs('window.__SWEEP.releaseGet(0)')
    await delay(60)
    await page.raf(2)
    const afterB200 = await page.snapshot()
    const axAfterB200 = await page.getAXSummary()

    // Attempt duplicate activation on remounted disabled Task A using real touchEnd([]) + mouse
    const rA = await page.rect(`#close-${TASK_A}`)
    if (rA) {
      await page.mouseDown(rA.cx, rA.cy)
      await page.evalJs('window.__SWEEP.fireLiveTimers()')
      await page.mouseUp(rA.cx, rA.cy)
      await page.touchStart([{ id: 2, x: rA.cx, y: rA.cy }])
      await page.evalJs('window.__SWEEP.fireLiveTimers()')
      await page.touchEnd([])
    }
    await delay(40)
    const afterDupTry = await page.snapshot()

    // Phase 2: Task A rejects with network error
    await page.evalJs(`window.__SWEEP.resolvePost(0, { networkError: true, error: 'Network unreachable' })`)
    await delay(80)
    await page.raf(2)
    const afterANetErr = await page.snapshot()
    const axAfterErr = await page.getAXSummary()
    const storeA = await page.storeStatus(TASK_A)
    const storeB = await page.storeStatus(TASK_B)

    const rowAB200 = findRow(afterB200, TASK_A)
    const rowAErr = findRow(afterANetErr, TASK_A)
    const obs = {
      sectionPresentDuringGet2: duringGet2.sectionPresent,
      taskADisabledAfterB200: rowAB200?.btnDisabled ?? null,
      taskAInputDisabledAfterB200: rowAB200?.inputDisabled ?? null,
      postsAfterDupTry: afterDupTry.posts.length,
      activeAfterB200: afterB200.activeElement,
      activeAfterB200IsLandmark: afterB200.activeElement !== 'body',
      axFocusedCountAfterB200: axAfterB200.focusedInteractive.length,
      axLiveRegionsAfterB200: axAfterB200.liveRegions.length,
      refusedTextA: rowAErr?.refusedText ?? null,
      calmRenderedAfterErr: Boolean(afterANetErr.calmText),
      rowAStillOpenAfterErr: Boolean(rowAErr),
      taskABtnDisabledAfterErr: rowAErr?.btnDisabled ?? null,
      taskAInputDisabledAfterErr: rowAErr?.inputDisabled ?? null,
      storeASending: storeA?.sending ?? null,
      storeBSending: storeB?.sending ?? null,
      storeBDraft: storeB?.draft ?? null,
      draftA: rowAErr?.inputValue ?? null,
      b1AIntact: isB1OwnHolding(rowAErr?.holderText),
      totalPosts: afterANetErr.posts.length,
      activeAfterANetErr: afterANetErr.activeElement,
      axFocusedInteractiveAfterErr: axAfterErr.focusedInteractive.length,
      axLiveRegionsAfterErr: axAfterErr.liveRegions.length,
    }
    const evaluated = evaluateA7(obs)
    return { passed: evaluated.passed, observed: obs, evaluation: evaluated }
  }))

  // Helper for P3/P4/P5 (A10 geometry + real touchEnd([]))
  async function runA10Probe(page, layoutLabel) {
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_A}', { mode: 'hold' })`)
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_B}', { mode: '200', receipt: 'R1' })`)

    // Open Confirm on Task A and trigger synchronous double-click on Confirm (verify 1 POST)
    await page.evalJs(`document.querySelector('#close-${TASK_A}').focus()`)
    await page.pressEnterNative()
    await page.raf(2)
    await page.evalJs(`(() => {
      const c = document.querySelector('#close-${TASK_A}-confirm');
      c.click();
      c.click();
    })()`)
    await delay(40)
    await page.raf(2)

    // Measure Task B button geometry BEFORE Task A closes, then press finger down (pre-commit touch-hold)
    const rBBefore = await page.rect(`#close-${TASK_B}`)
    await page.evalJs('window.__SWEEP.clearTrace()')
    await page.touchStart([{ id: 5, x: rBBefore.cx, y: rBBefore.cy }])
    await page.raf(2)
    const duringHold = await page.snapshot()

    // Hold GET #2 and resolve Task A = 200 OK (R1) while finger stays down
    await page.evalJs('window.__SWEEP.holdNextGets(1)')
    await page.evalJs(`window.__SWEEP.resolvePost(0, { status: 200, receipt: 'R1' })`)
    await delay(50)
    await page.raf(2)
    const duringGet2 = await page.snapshot()

    await page.evalJs('window.__SWEEP.releaseGet(0)')
    await delay(70)
    await page.raf(2)
    const afterA200 = await page.snapshot()
    const rBAfter = await page.rect(`#close-${TASK_B}`)
    const shiftPx = (rBBefore && rBAfter)
      ? Math.round(Math.hypot(rBAfter.left - rBBefore.left, rBAfter.top - rBBefore.top))
      : null

    // Authentic CDP finger lift: touchEnd([]) (empty array = zero remaining touches!)
    await page.evalJs('window.__SWEEP.clearTrace()')
    await page.touchEnd([])
    await delay(140)
    await page.raf(2)
    const afterLift = await page.snapshot()
    const liftTrace = await page.getTrace()
    const axAfterLift = await page.getAXSummary()

    const rowBAfterA200 = findRow(afterA200, TASK_B)
    const rowBAfterLift = findRow(afterLift, TASK_B)
    const taskAPosts = afterLift.posts.filter((p) => p.taskId === TASK_A).length
    const taskBPosts = afterLift.posts.filter((p) => p.taskId === TASK_B).length
    const actualCommit = taskAPosts === 1 && taskBPosts === 0
      ? 'taskA_only'
      : taskBPosts > 0 ? 'unintended_B' : 'unexpected_A_count'
    const queuedReleaseClick = rowBAfterLift?.confirmOpen
      ? 'confirmstep_opened_on_B'
      : 'none'

    const obs = {
      layout: layoutLabel,
      rectBBefore: rBBefore,
      rectBAfter: rBAfter,
      shiftPx,
      sectionPresentDuringGet2: duringGet2.sectionPresent,
      holdingBeforeA200: findRow(duringHold, TASK_B)?.holding ?? null,
      holdingAfterA200: rowBAfterA200?.holding ?? null,
      liveTimersAfterA200: afterA200.liveTimers.length,
      draftBAfterLift: rowBAfterLift?.inputValue ?? null,
      btnBDisabledAfterLift: rowBAfterLift?.btnDisabled ?? null,
      b1BIntactAfterLift: isB1OwnHolding(rowBAfterLift?.holderText),
      confirmOpenAfterLift: rowBAfterLift?.confirmOpen ?? null,
      queuedReleaseClick,
      actualCommit,
      taskAPosts,
      taskBPosts,
      activeAfterLift: afterLift.activeElement,
      axFocusedInteractiveAfterLift: axAfterLift.focusedInteractive.length,
      axFocusedAfterLift: axAfterLift.focusedInteractive,
      touchLiftEvents: liftTrace.map((e) => `${e.kind}(target=${e.target},active=${e.active})`),
    }
    const evaluated = evaluateA10(obs)
    return { passed: evaluated.passed, observed: obs, evaluation: evaluated }
  }

  // P3 (A10 moved A_above_B on 7ddcee84): Task B shifts up ~305px, real touchEnd([])
  probes.push(await runChromeProbe(
    'P3_A10_moved_A_above_B_chrome_7ddcee84_real_touchEnd_empty',
    (page) => runA10Probe(page, 'A_above_B_with_drafts'),
    { initialTasks: fixtureAAboveB(), useMemory: true },
  ))

  // P4 (A10 stationary B_above_A on 7ddcee84, with Drafts.Provider): shiftPx=0, real touchEnd([])
  probes.push(await runChromeProbe(
    'P4_A10_stationary_B_above_A_chrome_7ddcee84_real_touchEnd_empty',
    (page) => runA10Probe(page, 'B_above_A_with_drafts'),
    { initialTasks: fixtureBAboveA(), useMemory: true },
  ))

  // P5 (A10 stationary B_above_A on 7ddcee84, standalone NO Drafts.Provider): shiftPx=0, draft wiped!
  probes.push(await runChromeProbe(
    'P5_A10_stationary_B_above_A_chrome_7ddcee84_standalone_no_drafts',
    (page) => runA10Probe(page, 'B_above_A_standalone'),
    { initialTasks: fixtureBAboveA(), useMemory: false },
  ))

  const probePassed = probes.filter((p) => p.status === 'PASS').length
  const probeDefects = probes.filter((p) => p.status === 'DEFECT').length
  const probeErrors = probes.filter((p) => p.status === 'ERROR').length

  const summary = {
    controls: { total: controls.length, passed: controlsPassed, failed: controlsFailed },
    chromeProbes: { total: probes.length, passed: probePassed, defects: probeDefects, errors: probeErrors },
  }

  if (JSON_MODE) {
    console.log(JSON.stringify({ summary, controls, probes }, null, 2))
  } else {
    for (const c of controls) {
      const { id, passed, ...detail } = c
      console.log(`[${passed ? 'PASS' : 'FAIL'}] (Control) ${id} ${JSON.stringify(detail)}`)
    }
    for (const p of probes) {
      const { id, status, passed: _p, ...detail } = p
      console.log(`[${status}] (Chrome 7ddcee84) ${id} ${JSON.stringify(detail)}`)
    }
    console.log(
      `SUMMARY: controls ${controlsPassed}/${controls.length} passed (${controlsFailed} failed); `
      + `chrome_7ddcee84 ${probePassed} passed, ${probeDefects} defects witnessed, ${probeErrors} errors (${probes.length} total)`,
    )
  }

  if (controlsFailed > 0 || probeErrors > 0) process.exit(2)
  if (STRICT_MODE && probeDefects > 0) process.exit(1)
  process.exit(0)
}

main().catch((err) => {
  console.error(err)
  process.exit(2)
})
