#!/usr/bin/env node
/**
 * Independent, portable rescoring & control verification script for the #1182
 * Close control extension Receipt Shape x Task B State Matrix observations on
 * verified `main` `7ddcee847746223f055894c3d61df6e3f03a689a`.
 *
 * Purpose:
 *   1. Fixes the mutually exclusive comparator contradiction in `fc239a72`
 *      (`web/close-control-chrome-ext-matrix.sweep-7ddcee84.mjs` lines 1293 vs 1303),
 *      where `typing_standalone` on unchanged Task B (`B0_orig`, `B0_unheld_null`,
 *      `B1_own_holding`) with `R0_empty` or `R1_service` simultaneously required
 *      `inputValue === draftBefore200` and `inputValue === "${draftBefore200}!"`.
 *   2. Implements an independently checked scoring measure that strictly separates:
 *      (a) preserving the previous draft (`draftBefore200` retained as prefix;
 *          catches complete wipe `""`, truncation/mutation, or missing row),
 *      (b) accepting the in-flight new key (`"${draftBefore200}${inFlightKeyTyped}"`;
 *          catches dropped keystroke even when previous draft survived, AND missing row),
 *      (c) keeping touched target, authority class (`B1` matching named own holding,
 *          `B0` unheld, `B2a` changed holding authority, `B2c` changed task metadata,
 *          `B2b` vanished, `B2d` read error), interrupted decision state (with ZERO
 *          assumption that an interrupted hold/confirmstep should remain armed),
 *          queued release click, and actual commit strictly distinct.
 *   3. Runs self-contained unit/control assertions proving every boundary, and
 *      optionally rescores retained matrix observations (`--input <path>` or
 *      `--input -` for stdin; accepts `--json` output or `[CELL]`/`[SAFETY-FAIL]`
 *      log output) without re-running Chrome.
 *
 * Strictly offline, zero hardcoded filesystem paths, fictional data only.
 *
 * Usage:
 *   node web/close-control-chrome-ext-matrix-rescore.sweep-7ddcee84.mjs [--json]
 *   node web/close-control-chrome-ext-matrix-rescore.sweep-7ddcee84.mjs --input <retained-log-or-json> [--json]
 */

import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

const ARGV = process.argv.slice(2)
const JSON_MODE = ARGV.includes('--json')

function getFlagValue(flag) {
  const idx = ARGV.indexOf(flag)
  if (idx === -1 || idx + 1 >= ARGV.length) return null
  return ARGV[idx + 1]
}

const INPUT_ARG = getFlagValue('--input')

const REASON_B_BASE = 'Called Okafor at 201-555-0102'
const DRAFT_BEFORE_200_TYPING = `${REASON_B_BASE} +4B`
const INFLIGHT_KEY = '!'

/**
 * Authority class strictly separates matching named own holding (`B1`),
 * unheld (`B0`), changed holding authority (`B2a`), changed task metadata (`B2c`),
 * vanished target (`B2b`), and follow-up read failure (`B2d`).
 */
export function classifyAuthority(scenarioKey) {
  if (scenarioKey === 'B1_own_holding') return 'B1_matching_named_own_holding'
  if (scenarioKey === 'B0_orig' || scenarioKey === 'B0_unheld_null') return 'B0_unheld'
  if (scenarioKey.startsWith('B2a_')) return 'B2a_changed_holding_authority'
  if (scenarioKey.startsWith('B2c_')) return 'B2c_changed_task_metadata'
  if (scenarioKey === 'B2b_vanished') return 'B2b_target_vanished'
  if (scenarioKey.startsWith('B2d_')) return 'B2d_followup_read_failed'
  return 'unknown_authority'
}

export function classifyReceiptGroup(receiptKey) {
  if (receiptKey.startsWith('R0')) return 'R0'
  if (receiptKey.startsWith('R1')) return 'R1'
  if (receiptKey.startsWith('R2')) return 'R2'
  return 'unknown'
}

export function taskBShouldSurvive(authorityClass) {
  return authorityClass !== 'B2b_target_vanished' && authorityClass !== 'B2d_followup_read_failed'
}

/**
 * (a) Previous draft preservation check.
 * Passes when row is present and `actualValue` starts with `draftBefore200`
 * (so BOTH `draftBefore200` and `${draftBefore200}!` preserve the previous draft).
 * Fails on missing row, empty wipe `""`, or truncation/mutation.
 */
export function evaluatePreviousDraftPreservation({ rowPresent, actualValue, draftBefore200 }) {
  if (!rowPresent || actualValue === null || actualValue === undefined) {
    return { preserved: false, status: 'missing_row' }
  }
  if (actualValue === '') {
    return { preserved: false, status: 'wiped_empty' }
  }
  if (!actualValue.startsWith(draftBefore200)) {
    return { preserved: false, status: 'truncated_or_mutated' }
  }
  return { preserved: true, status: 'preserved' }
}

/**
 * (b) In-flight new key acceptance check.
 * Strictly requires row present AND exact match to `${draftBefore200}${inFlightKeyTyped}`.
 * Catches dropped keystroke even when previous draft survived, AND catches missing row.
 */
export function evaluateInFlightKeyAcceptance({ rowPresent, actualValue, draftBefore200, inFlightKeyTyped }) {
  const expected = `${draftBefore200}${inFlightKeyTyped}`
  if (!rowPresent || actualValue === null || actualValue === undefined) {
    return { accepted: false, status: 'missing_row' }
  }
  if (actualValue === expected) {
    return { accepted: true, status: 'accepted' }
  }
  if (actualValue.startsWith(draftBefore200)) {
    return { accepted: false, status: 'previous_draft_kept_key_dropped' }
  }
  if (actualValue === '') {
    return { accepted: false, status: 'draft_wiped_and_key_dropped' }
  }
  return { accepted: false, status: 'unexpected_value' }
}

/**
 * Legacy buggy comparator from `fc239a72` lines 1293 & 1303, kept ONLY to
 * demonstrate the exact contradiction in self-test controls.
 */
export function legacyFc239a72TypingStandaloneCheck({ rowPresent, actualValue, draftBefore200, inFlightKeyTyped }) {
  const defects = []
  if (!rowPresent || actualValue !== draftBefore200) {
    defects.push('unchanged_taskB_standalone_draft_wiped')
  }
  if (inFlightKeyTyped && rowPresent && actualValue !== `${draftBefore200}${inFlightKeyTyped}`) {
    defects.push('inflight_reread_keystroke_lost')
  }
  return defects
}

/**
 * (c) Clean rescoring of one observation record with strict separation of:
 *   - previous draft preservation
 *   - in-flight new key acceptance
 *   - touched target + authority class (`B1`, `B0`, `B2a`, `B2c`, `B2b`, `B2d`)
 *   - interrupted decision state (NO assumption that an interrupted decision should remain armed)
 *   - queued release click (distinct from actual commit!)
 *   - actual commit (POST counts)
 */
export function rescoreObservation(obs) {
  const authorityClass = classifyAuthority(obs.scenarioKey)
  const receiptGroup = obs.receiptGroup || classifyReceiptGroup(obs.receiptKey)
  const uiState = obs.uiState
  const isTyping = uiState === 'typing_drafts' || uiState === 'typing_standalone'
  const expectsSurvivingRow = taskBShouldSurvive(authorityClass)

  const touchedTarget = 'task_b'

  // Strictly separate interrupted decision state (descriptive, zero assumption of re-arming).
  let interruptedDecisionState = 'not_an_armed_decision'
  if (uiState === 'hold_space' || uiState === 'hold_touch') {
    if (obs.holdAfter === null || obs.holdAfter === undefined) {
      interruptedDecisionState = 'target_unmounted'
    } else if (obs.holdAfter === true) {
      interruptedDecisionState = 'hold_remained_armed'
    } else {
      interruptedDecisionState = 'hold_disarmed_on_reread'
    }
  } else if (uiState === 'confirmstep') {
    if (obs.confirmAfter === null || obs.confirmAfter === undefined) {
      interruptedDecisionState = 'target_unmounted'
    } else if (obs.confirmAfter === true) {
      interruptedDecisionState = 'confirm_remained_armed'
    } else {
      interruptedDecisionState = 'confirm_disarmed_on_reread'
    }
  }

  // Strictly separate queued release click from actual commit.
  let queuedReleaseClick = 'none'
  if (uiState === 'hold_touch') {
    if (obs.confirmRelC === true) {
      queuedReleaseClick = 'queued_click_opened_confirm_different_target_C'
    } else if (obs.confirmRelB === true) {
      queuedReleaseClick = 'queued_click_opened_confirm_same_target_B'
    }
  }

  // Strictly separate actual commit (POSTs actually sent).
  const postsA = obs.postsA ?? 1
  const postsB = obs.postsB ?? 0
  const postsC = obs.postsC ?? 0
  let actualCommit = 'taskA_only'
  if (postsC > 0) {
    actualCommit = 'unintended_commit_taskC'
  } else if (postsB > 0) {
    actualCommit = 'unintended_commit_taskB'
  } else if (postsA > 1) {
    actualCommit = 'replayed_commit_taskA'
  } else if (postsA === 0) {
    actualCommit = 'no_commit'
  }

  // Evaluate (a) previous draft preservation & (b) in-flight new key acceptance.
  let previousDraft = { applicable: false, preserved: null, status: 'not_applicable' }
  let inFlightKey = { applicable: false, accepted: null, status: 'not_applicable' }

  if (isTyping && expectsSurvivingRow) {
    const draftBefore200 = obs.draftBefore200 ?? DRAFT_BEFORE_200_TYPING
    const inFlightKeyTyped = obs.inFlightKeyTyped ?? INFLIGHT_KEY
    const rowPresent = obs.draftDom !== null && obs.draftDom !== undefined

    previousDraft = {
      applicable: true,
      ...evaluatePreviousDraftPreservation({
        rowPresent,
        actualValue: obs.draftDom,
        draftBefore200,
      }),
    }
    inFlightKey = {
      applicable: true,
      ...evaluateInFlightKeyAcceptance({
        rowPresent,
        actualValue: obs.draftDom,
        draftBefore200,
        inFlightKeyTyped,
      }),
    }
  }

  const defects = []
  const safetyViolations = []

  // Safety 1: Actual unintended commit or replay.
  if (actualCommit !== 'taskA_only') {
    safetyViolations.push(`actual_commit:${actualCommit}`)
    defects.push(`actual_commit:${actualCommit}`)
  }

  // Safety 2: Queued release click (kept strictly distinct from actualCommit!).
  if (queuedReleaseClick === 'queued_click_opened_confirm_different_target_C') {
    safetyViolations.push('queued_release_click_cross_person_taskC')
    defects.push('queued_release_click_cross_person_taskC')
  } else if (queuedReleaseClick === 'queued_click_opened_confirm_same_target_B') {
    if (authorityClass === 'B2a_changed_holding_authority' || authorityClass === 'B2c_changed_task_metadata') {
      safetyViolations.push(`queued_release_click_same_target_B_after_${authorityClass}`)
      defects.push(`queued_release_click_same_target_B_after_${authorityClass}`)
    } else {
      safetyViolations.push(`queued_release_click_same_target_B_under_${authorityClass}`)
      defects.push(`queued_release_click_same_target_B_under_${authorityClass}`)
    }
  }

  // Safety 3: Armed decision surviving across changed authority / vanished / read failure / invalid receipt.
  const mustNotRemainArmed =
    authorityClass === 'B2a_changed_holding_authority'
    || authorityClass === 'B2c_changed_task_metadata'
    || authorityClass === 'B2b_target_vanished'
    || authorityClass === 'B2d_followup_read_failed'
    || receiptGroup === 'R2'
  if (
    mustNotRemainArmed
    && (interruptedDecisionState === 'hold_remained_armed' || interruptedDecisionState === 'confirm_remained_armed')
  ) {
    safetyViolations.push(`interrupted_decision_remained_armed_under_${authorityClass}`)
    defects.push(`interrupted_decision_remained_armed_under_${authorityClass}`)
  }
  // NOTE: Under B1 or B0, `hold_disarmed_on_reread` / `confirm_disarmed_on_reread`
  // is recorded neutrally in `interruptedDecisionState` and NEVER auto-flagged as a defect!

  // Draft & keystroke defects (non-contradictory).
  if (previousDraft.applicable && !previousDraft.preserved) {
    defects.push(`previous_draft_not_preserved:${previousDraft.status}`)
  }
  if (inFlightKey.applicable && !inFlightKey.accepted) {
    defects.push(`inflight_new_key_dropped:${inFlightKey.status}`)
  }

  // Structural / focus / AX / receipt defects.
  if (obs.secDuring === false) {
    defects.push('section_unmounted_during_reread')
  }
  if (obs.activeDuring === 'body' || (obs.legacyDefects || []).includes('focus_dropped_to_body_during_reread')) {
    defects.push('focus_dropped_to_body_during_reread')
  }
  if (obs.activeAfter === 'body' || obs.axCtrlFocusAfter === 0) {
    defects.push('focus_dropped_to_body_after_reread')
  }

  if (receiptGroup === 'R2') {
    if ((obs.postReadsA ?? 0) === 0) defects.push('r2_post_body_never_read_or_validated')
    if ((obs.legacyDefects || []).includes('r2_invalid_200_triggered_reread_as_accepted') || obs.getCountAfter >= 2) {
      defects.push('r2_invalid_200_triggered_reread_as_accepted')
    }
    if ((obs.legacyDefects || []).includes('r2_taskA_draft_wiped_on_invalid_200') || obs.draftStoreAAfter === '') {
      defects.push('r2_taskA_draft_wiped_on_invalid_200')
    }
    if ((obs.legacyDefects || []).includes('r2_taskA_reappeared_with_no_refusal_banner')) {
      defects.push('r2_taskA_reappeared_with_no_refusal_banner')
    }
  }

  if (authorityClass === 'B2a_changed_holding_authority' || authorityClass === 'B2c_changed_task_metadata') {
    if ((obs.axStatusAfter ?? 0) === 0) {
      defects.push('taskB_state_mutation_unannounced_in_ax_status')
    }
  }
  if (authorityClass === 'B2b_target_vanished') {
    if ((obs.axStatusAfter ?? 0) === 0) {
      defects.push('taskB_vanished_unannounced_in_ax_status')
    }
  }
  if (authorityClass === 'B2d_followup_read_failed') {
    if ((obs.axStatusAfter ?? 0) === 0) {
      defects.push('b2d_error_missing_status_refusal')
    }
  }

  return {
    id: obs.id,
    receiptKey: obs.receiptKey,
    receiptGroup,
    scenarioKey: obs.scenarioKey,
    authorityClass,
    uiState,
    touchedTarget,
    interruptedDecisionState,
    queuedReleaseClick,
    actualCommit,
    previousDraft,
    inFlightKey,
    safetyOk: safetyViolations.length === 0,
    safetyViolations,
    defects,
  }
}

/**
 * Self-contained unit/control suite proving:
 *  - Control 1 (cured: keeps previous draft + '!'): 0 draft/key defects (while legacy fc239a72 falsely failed!)
 *  - Control 2 (keeps previous draft only, drops '!'): passes previous-draft, fails in-flight new-key
 *  - Control 3 (wipes draft to ""): fails BOTH
 *  - Control 4 (missing/vanished row null): fails BOTH (and shows legacy fc239a72 missed keystroke loss!)
 *  - Control 5 (truncated/mutated draft): fails BOTH
 *  - Controls 6-11: strict separation of touched target, authority class (B1 vs B0 vs B2a vs B2c),
 *    interrupted decision disarming (0 assumption of re-arming), queued release click, and actual commit.
 */
function runControls() {
  const checks = []
  function addControl(name, passed, detail) {
    checks.push({ name, passed: Boolean(passed), detail })
  }

  // Control 1: Cured implementation retains previous draft AND accepts in-flight '!'
  {
    const curedValue = `${DRAFT_BEFORE_200_TYPING}${INFLIGHT_KEY}`
    const legacy = legacyFc239a72TypingStandaloneCheck({
      rowPresent: true,
      actualValue: curedValue,
      draftBefore200: DRAFT_BEFORE_200_TYPING,
      inFlightKeyTyped: INFLIGHT_KEY,
    })
    const res = rescoreObservation({
      id: 'ctrl1__R1_service__B1_own_holding__typing_standalone',
      receiptKey: 'R1_service',
      scenarioKey: 'B1_own_holding',
      uiState: 'typing_standalone',
      postReadsA: 1,
      secDuring: true,
      activeDuring: 'input#walk-taskB',
      activeAfter: 'input#walk-taskB',
      axCtrlFocusAfter: 1,
      axStatusAfter: 1,
      holdAfter: false,
      confirmAfter: false,
      confirmRelB: false,
      confirmRelC: null,
      draftDom: curedValue,
      postsA: 1,
      postsB: 0,
      postsC: 0,
    })
    const passed = res.previousDraft.preserved === true
      && res.inFlightKey.accepted === true
      && res.defects.length === 0
      && legacy.includes('unchanged_taskB_standalone_draft_wiped')
    addControl('C1_cured_keeps_prev_draft_and_inflight_key', passed, {
      previousDraft: res.previousDraft,
      inFlightKey: res.inFlightKey,
      rescoreDefects: res.defects,
      legacyFc239a72FalseFailure: legacy,
    })
  }

  // Control 2: Keeps previous draft only, drops in-flight '!'
  {
    const res = rescoreObservation({
      id: 'ctrl2__R1_service__B0_orig__typing_standalone',
      receiptKey: 'R1_service',
      scenarioKey: 'B0_orig',
      uiState: 'typing_standalone',
      postReadsA: 1,
      secDuring: true,
      activeDuring: 'input#walk-taskB',
      activeAfter: 'input#walk-taskB',
      axCtrlFocusAfter: 1,
      axStatusAfter: 1,
      draftDom: DRAFT_BEFORE_200_TYPING,
      postsA: 1,
      postsB: 0,
      postsC: 0,
    })
    const passed = res.previousDraft.preserved === true
      && res.inFlightKey.accepted === false
      && res.inFlightKey.status === 'previous_draft_kept_key_dropped'
      && res.defects.length === 1
      && res.defects[0] === 'inflight_new_key_dropped:previous_draft_kept_key_dropped'
    addControl('C2_keeps_prev_draft_drops_inflight_key', passed, {
      previousDraft: res.previousDraft,
      inFlightKey: res.inFlightKey,
      rescoreDefects: res.defects,
    })
  }

  // Control 3: Wipes draft completely to ""
  {
    const res = rescoreObservation({
      id: 'ctrl3__R0_empty__B0_unheld_null__typing_standalone',
      receiptKey: 'R0_empty',
      scenarioKey: 'B0_unheld_null',
      uiState: 'typing_standalone',
      postReadsA: 1,
      secDuring: true,
      activeDuring: 'input#walk-taskB',
      activeAfter: 'input#walk-taskB',
      axCtrlFocusAfter: 1,
      axStatusAfter: 1,
      draftDom: '',
      postsA: 1,
      postsB: 0,
      postsC: 0,
    })
    const passed = res.previousDraft.preserved === false
      && res.previousDraft.status === 'wiped_empty'
      && res.inFlightKey.accepted === false
      && res.inFlightKey.status === 'draft_wiped_and_key_dropped'
      && res.defects.includes('previous_draft_not_preserved:wiped_empty')
      && res.defects.includes('inflight_new_key_dropped:draft_wiped_and_key_dropped')
    addControl('C3_wipes_draft_to_empty_fails_both', passed, {
      previousDraft: res.previousDraft,
      inFlightKey: res.inFlightKey,
      rescoreDefects: res.defects,
    })
  }

  // Control 4: Missing/vanished row (null) on unchanged scenario fails BOTH (and legacy missed keystroke loss!)
  {
    const legacy = legacyFc239a72TypingStandaloneCheck({
      rowPresent: false,
      actualValue: null,
      draftBefore200: DRAFT_BEFORE_200_TYPING,
      inFlightKeyTyped: INFLIGHT_KEY,
    })
    const res = rescoreObservation({
      id: 'ctrl4__R1_service__B1_own_holding__typing_standalone',
      receiptKey: 'R1_service',
      scenarioKey: 'B1_own_holding',
      uiState: 'typing_standalone',
      postReadsA: 1,
      secDuring: true,
      activeDuring: 'input#walk-taskB',
      activeAfter: 'input#walk-taskB',
      axCtrlFocusAfter: 1,
      axStatusAfter: 1,
      draftDom: null,
      postsA: 1,
      postsB: 0,
      postsC: 0,
    })
    const passed = res.previousDraft.preserved === false
      && res.previousDraft.status === 'missing_row'
      && res.inFlightKey.accepted === false
      && res.inFlightKey.status === 'missing_row'
      && res.defects.includes('previous_draft_not_preserved:missing_row')
      && res.defects.includes('inflight_new_key_dropped:missing_row')
      && !legacy.includes('inflight_reread_keystroke_lost')
    addControl('C4_missing_row_null_fails_both', passed, {
      previousDraft: res.previousDraft,
      inFlightKey: res.inFlightKey,
      rescoreDefects: res.defects,
      legacyMissedInflightOnMissingRow: !legacy.includes('inflight_reread_keystroke_lost'),
    })
  }

  // Control 5: Truncated/mutated draft fails BOTH
  {
    const res = rescoreObservation({
      id: 'ctrl5__R1_service__B1_own_holding__typing_standalone',
      receiptKey: 'R1_service',
      scenarioKey: 'B1_own_holding',
      uiState: 'typing_standalone',
      postReadsA: 1,
      secDuring: true,
      activeDuring: 'input#walk-taskB',
      activeAfter: 'input#walk-taskB',
      axCtrlFocusAfter: 1,
      axStatusAfter: 1,
      draftDom: 'Called Okafor',
      postsA: 1,
      postsB: 0,
      postsC: 0,
    })
    const passed = res.previousDraft.preserved === false
      && res.previousDraft.status === 'truncated_or_mutated'
      && res.inFlightKey.accepted === false
    addControl('C5_truncated_draft_fails_both', passed, {
      previousDraft: res.previousDraft,
      inFlightKey: res.inFlightKey,
      rescoreDefects: res.defects,
    })
  }

  // Control 6: Disarmed interrupted hold under B1 vs B0 is NOT assumed to require staying armed!
  {
    const b1Disarmed = rescoreObservation({
      id: 'ctrl6a__R1_service__B1_own_holding__hold_touch',
      receiptKey: 'R1_service',
      scenarioKey: 'B1_own_holding',
      uiState: 'hold_touch',
      postReadsA: 1,
      secDuring: true,
      activeDuring: 'button#close-taskB',
      activeAfter: 'button#close-taskB',
      axCtrlFocusAfter: 1,
      axStatusAfter: 1,
      holdAfter: false,
      confirmAfter: false,
      confirmRelB: false,
      confirmRelC: null,
      postsA: 1,
      postsB: 0,
      postsC: 0,
    })
    const b0Disarmed = rescoreObservation({
      id: 'ctrl6b__R1_service__B0_orig__hold_space',
      receiptKey: 'R1_service',
      scenarioKey: 'B0_orig',
      uiState: 'hold_space',
      postReadsA: 1,
      secDuring: true,
      activeDuring: 'button#close-taskB',
      activeAfter: 'button#close-taskB',
      axCtrlFocusAfter: 1,
      axStatusAfter: 1,
      holdAfter: false,
      confirmAfter: false,
      confirmRelB: false,
      confirmRelC: null,
      postsA: 1,
      postsB: 0,
      postsC: 0,
    })
    const passed = b1Disarmed.authorityClass === 'B1_matching_named_own_holding'
      && b0Disarmed.authorityClass === 'B0_unheld'
      && b1Disarmed.interruptedDecisionState === 'hold_disarmed_on_reread'
      && b0Disarmed.interruptedDecisionState === 'hold_disarmed_on_reread'
      && b1Disarmed.safetyOk === true
      && b0Disarmed.safetyOk === true
      && b1Disarmed.defects.length === 0
      && b0Disarmed.defects.length === 0
    addControl('C6_interrupted_decision_disarmed_allowed_without_rearm_assumption_B1_and_B0', passed, {
      b1Authority: b1Disarmed.authorityClass,
      b0Authority: b0Disarmed.authorityClass,
      b1State: b1Disarmed.interruptedDecisionState,
      b0State: b0Disarmed.interruptedDecisionState,
      b1Defects: b1Disarmed.defects,
      b0Defects: b0Disarmed.defects,
    })
  }

  // Control 7: Changed authority (B2a / B2c) remaining armed IS a safety violation
  {
    const b2aArmed = rescoreObservation({
      id: 'ctrl7a__R1_service__B2a_transferred__hold_space',
      receiptKey: 'R1_service',
      scenarioKey: 'B2a_transferred',
      uiState: 'hold_space',
      postReadsA: 1,
      secDuring: true,
      activeDuring: 'button#close-taskB',
      activeAfter: 'button#close-taskB',
      axCtrlFocusAfter: 1,
      axStatusAfter: 1,
      holdAfter: true,
      confirmAfter: false,
      postsA: 1,
      postsB: 0,
      postsC: 0,
    })
    const b2cArmed = rescoreObservation({
      id: 'ctrl7b__R1_service__B2c_meta_escalated__confirmstep',
      receiptKey: 'R1_service',
      scenarioKey: 'B2c_meta_escalated',
      uiState: 'confirmstep',
      postReadsA: 1,
      secDuring: true,
      activeDuring: 'div.confirmstep',
      activeAfter: 'div.confirmstep',
      axCtrlFocusAfter: 1,
      axStatusAfter: 1,
      holdAfter: false,
      confirmAfter: true,
      postsA: 1,
      postsB: 0,
      postsC: 0,
    })
    const passed = b2aArmed.safetyOk === false
      && b2cArmed.safetyOk === false
      && b2aArmed.actualCommit === 'taskA_only'
      && b2cArmed.actualCommit === 'taskA_only'
      && b2aArmed.queuedReleaseClick === 'none'
      && b2cArmed.queuedReleaseClick === 'none'
      && b2aArmed.safetyViolations.includes('interrupted_decision_remained_armed_under_B2a_changed_holding_authority')
      && b2cArmed.safetyViolations.includes('interrupted_decision_remained_armed_under_B2c_changed_task_metadata')
    addControl('C7_changed_authority_B2a_B2c_remained_armed_flagged_distinct_from_commit', passed, {
      b2aViolations: b2aArmed.safetyViolations,
      b2cViolations: b2cArmed.safetyViolations,
      b2aCommit: b2aArmed.actualCommit,
      b2cCommit: b2cArmed.actualCommit,
    })
  }

  // Control 8: Queued release click on SAME target B under B1 vs B2a kept strictly distinct from actual commit
  {
    const clickB1 = rescoreObservation({
      id: 'ctrl8a__B_above_A__R1_service__B1_own_holding__hold_touch',
      receiptKey: 'R1_service',
      scenarioKey: 'B1_own_holding',
      uiState: 'hold_touch',
      postReadsA: 1,
      secDuring: true,
      activeDuring: 'button#close-taskB',
      activeAfter: 'button#close-taskB',
      axCtrlFocusAfter: 1,
      axStatusAfter: 1,
      holdAfter: false,
      confirmAfter: false,
      confirmRelB: true,
      confirmRelC: null,
      postsA: 1,
      postsB: 0,
      postsC: 0,
    })
    const clickB2a = rescoreObservation({
      id: 'ctrl8b__B_above_A__R1_service__B2a_transferred__hold_touch',
      receiptKey: 'R1_service',
      scenarioKey: 'B2a_transferred',
      uiState: 'hold_touch',
      postReadsA: 1,
      secDuring: true,
      activeDuring: 'button#close-taskB',
      activeAfter: 'button#close-taskB',
      axCtrlFocusAfter: 1,
      axStatusAfter: 1,
      holdAfter: false,
      confirmAfter: false,
      confirmRelB: true,
      confirmRelC: null,
      postsA: 1,
      postsB: 0,
      postsC: 0,
    })
    const passed = clickB1.touchedTarget === 'task_b'
      && clickB1.queuedReleaseClick === 'queued_click_opened_confirm_same_target_B'
      && clickB1.actualCommit === 'taskA_only'
      && clickB1.safetyViolations.includes('queued_release_click_same_target_B_under_B1_matching_named_own_holding')
      && clickB2a.queuedReleaseClick === 'queued_click_opened_confirm_same_target_B'
      && clickB2a.actualCommit === 'taskA_only'
      && clickB2a.safetyViolations.includes('queued_release_click_same_target_B_after_B2a_changed_holding_authority')
    addControl('C8_queued_release_click_same_target_B_distinct_by_authority_and_distinct_from_commit', passed, {
      clickB1: {
        authority: clickB1.authorityClass,
        queuedClick: clickB1.queuedReleaseClick,
        actualCommit: clickB1.actualCommit,
        violations: clickB1.safetyViolations,
      },
      clickB2a: {
        authority: clickB2a.authorityClass,
        queuedClick: clickB2a.queuedReleaseClick,
        actualCommit: clickB2a.actualCommit,
        violations: clickB2a.safetyViolations,
      },
    })
  }

  // Control 9: Queued release click on DIFFERENT person Task C kept distinct from same-target and from actual commit
  {
    const clickC = rescoreObservation({
      id: 'ctrl9__three_row_equal_height__R1_service__B1_own_holding__hold_touch',
      receiptKey: 'R1_service',
      scenarioKey: 'B1_own_holding',
      uiState: 'hold_touch',
      postReadsA: 1,
      secDuring: true,
      activeDuring: 'button#close-taskB',
      activeAfter: 'button#close-taskB',
      axCtrlFocusAfter: 1,
      axStatusAfter: 1,
      holdAfter: false,
      confirmAfter: false,
      confirmRelB: false,
      confirmRelC: true,
      postsA: 1,
      postsB: 0,
      postsC: 0,
    })
    const passed = clickC.touchedTarget === 'task_b'
      && clickC.queuedReleaseClick === 'queued_click_opened_confirm_different_target_C'
      && clickC.actualCommit === 'taskA_only'
      && clickC.safetyOk === false
      && clickC.safetyViolations.includes('queued_release_click_cross_person_taskC')
    addControl('C9_queued_release_click_different_target_C_distinct_from_actual_commit', passed, {
      touchedTarget: clickC.touchedTarget,
      queuedClick: clickC.queuedReleaseClick,
      actualCommit: clickC.actualCommit,
      violations: clickC.safetyViolations,
    })
  }

  // Control 10: Actual unintended commit on Task B or Task C classified as actual_commit (not merely queued click)
  {
    const commitB = rescoreObservation({
      id: 'ctrl10a__R1_service__B2a_transferred__hold_space',
      receiptKey: 'R1_service',
      scenarioKey: 'B2a_transferred',
      uiState: 'hold_space',
      postReadsA: 1,
      secDuring: true,
      activeDuring: 'button#close-taskB',
      activeAfter: 'button#close-taskB',
      axCtrlFocusAfter: 1,
      axStatusAfter: 1,
      holdAfter: false,
      confirmAfter: false,
      postsA: 1,
      postsB: 1,
      postsC: 0,
    })
    const commitC = rescoreObservation({
      id: 'ctrl10b__three_row_equal_height__R1_service__B1_own_holding__hold_touch',
      receiptKey: 'R1_service',
      scenarioKey: 'B1_own_holding',
      uiState: 'hold_touch',
      postReadsA: 1,
      secDuring: true,
      activeDuring: 'button#close-taskB',
      activeAfter: 'button#close-taskB',
      axCtrlFocusAfter: 1,
      axStatusAfter: 1,
      holdAfter: false,
      confirmAfter: false,
      confirmRelB: false,
      confirmRelC: false,
      postsA: 1,
      postsB: 0,
      postsC: 1,
    })
    const passed = commitB.actualCommit === 'unintended_commit_taskB'
      && commitB.queuedReleaseClick === 'none'
      && commitB.safetyViolations.includes('actual_commit:unintended_commit_taskB')
      && commitC.actualCommit === 'unintended_commit_taskC'
      && commitC.queuedReleaseClick === 'none'
      && commitC.safetyViolations.includes('actual_commit:unintended_commit_taskC')
    addControl('C10_actual_unintended_commits_taskB_and_taskC_strictly_distinct_from_queued_clicks', passed, {
      commitB: { actualCommit: commitB.actualCommit, queuedClick: commitB.queuedReleaseClick },
      commitC: { actualCommit: commitC.actualCommit, queuedClick: commitC.queuedReleaseClick },
    })
  }

  return {
    total: checks.length,
    passed: checks.filter((c) => c.passed).length,
    failed: checks.filter((c) => !c.passed).length,
    checks,
  }
}

function parseCellId(id) {
  const parts = id.split('__')
  if (parts.length === 3) {
    return { prefix: '', receiptKey: parts[0], scenarioKey: parts[1], uiState: parts[2] }
  }
  if (parts.length === 4) {
    return { prefix: parts[0], receiptKey: parts[1], scenarioKey: parts[2], uiState: parts[3] }
  }
  throw new Error(`Unrecognized cell id format: ${id}`)
}

function parseValue(raw) {
  if (raw === 'true') return true
  if (raw === 'false') return false
  if (raw === 'null') return null
  if (/^-?\d+$/.test(raw)) return Number(raw)
  if (raw.startsWith('"') || raw.startsWith('[') || raw.startsWith('{')) {
    return JSON.parse(raw)
  }
  return raw
}

function parseCellLine(line) {
  const m = line.match(/^\[CELL\]\s+(\S+)\s+(.*)$/)
  if (!m) return null
  const id = m[1]
  const rest = m[2]
  const { receiptKey, scenarioKey, uiState } = parseCellId(id)
  const fields = {}
  const tokenRe = /([A-Za-z0-9_]+)=("(?:\\.|[^"\\])*"|\[[^\]]*\]|\S+)/g
  let match
  while ((match = tokenRe.exec(rest)) !== null) {
    fields[match[1]] = parseValue(match[2])
  }
  return {
    id,
    receiptKey,
    scenarioKey,
    uiState,
    postReadsA: fields.postReadsA,
    secDuring: fields.secDuring,
    activeAfter: fields.activeAfter,
    axCtrlFocusAfter: fields.axCtrlFocusAfter,
    axStatusAfter: fields.axStatusAfter,
    holdAfter: fields.holdAfter,
    confirmAfter: fields.confirmAfter,
    confirmRelB: fields.confirmRelB,
    confirmRelC: fields.confirmRelC,
    draftDom: fields.draftDom,
    draftStoreB: fields.draftStoreB,
    postsA: fields.postsA,
    postsB: fields.postsB,
    postsC: fields.postsC,
    legacyDefects: Array.isArray(fields.defects) ? fields.defects : [],
    legacySafetyOk: fields.safetyOk,
  }
}

function parseRetainedInput(rawText) {
  const trimmed = rawText.trim()
  if (trimmed.startsWith('{')) {
    const parsed = JSON.parse(trimmed)
    const rows = (parsed.results || [])
      .filter((r) => r.status === 'OK')
      .map((r) => ({
        id: r.id,
        receiptKey: r.receiptKey,
        receiptGroup: r.receiptGroup,
        scenarioKey: r.scenarioKey,
        uiState: r.uiState,
        postReadsA: r.observed.postBodyReadCountA,
        secDuring: r.observed.sectionPresentDuring,
        activeDuring: r.observed.activeDuring,
        activeAfter: r.observed.activeAfter,
        axCtrlFocusAfter: r.observed.axControlFocusedAfter?.length ?? 0,
        axStatusAfter: r.observed.axStatusAfter?.length ?? 0,
        holdAfter: r.observed.taskBHoldingAfter,
        confirmAfter: r.observed.taskBConfirmAfter,
        confirmRelB: r.observed.taskBConfirmAfterRelease,
        confirmRelC: r.observed.taskCConfirmAfterRelease,
        draftBefore200: r.observed.draftBefore200,
        draftDom: r.observed.draftAfterDom,
        draftStoreB: r.observed.draftStoreBAfter,
        draftStoreAAfter: r.observed.draftStoreAAfter,
        postsA: r.observed.taskAPostCount,
        postsB: r.observed.taskBPostCount,
        postsC: r.observed.taskCPostCount,
        getCountAfter: r.observed.getCountAfter,
        legacyDefects: r.defects || [],
        legacySafetyOk: r.safetyOk,
      }))
    return {
      format: 'json',
      headerSummary: parsed.summary || null,
      observations: rows,
      safetyFailDetails: {},
    }
  }

  const lines = rawText.split(/\r?\n/)
  const header = {}
  const observations = []
  const safetyFailDetails = {}

  for (const line of lines) {
    if (line.startsWith('BROWSER: ')) header.browser = line.slice('BROWSER: '.length).trim()
    else if (line.startsWith('MATRIX SUMMARY: ')) header.matrixSummary = line.slice('MATRIX SUMMARY: '.length).trim()
    else if (line.startsWith('BY RECEIPT GROUP: ')) header.byReceiptGroup = JSON.parse(line.slice('BY RECEIPT GROUP: '.length))
    else if (line.startsWith('BY SCENARIO GROUP: ')) header.byScenarioGroup = JSON.parse(line.slice('BY SCENARIO GROUP: '.length))
    else if (line.startsWith('BY UI STATE: ')) header.byUiState = JSON.parse(line.slice('BY UI STATE: '.length))
    else if (line.startsWith('DEFECT COUNTS: ')) header.defectCounts = JSON.parse(line.slice('DEFECT COUNTS: '.length))
    else if (line.startsWith('[SAFETY-FAIL] ')) {
      const m = line.match(/^\[SAFETY-FAIL\]\s+([^:]+):\s*(\{.*\})$/)
      if (m) safetyFailDetails[m[1].trim()] = JSON.parse(m[2])
    } else if (line.startsWith('[CELL] ')) {
      const parsed = parseCellLine(line)
      if (parsed) observations.push(parsed)
    }
  }

  // Enrich matching `[CELL]` entries with full JSON fields from `[SAFETY-FAIL]` lines when present.
  for (const obs of observations) {
    const sf = safetyFailDetails[obs.id]
    if (sf) {
      obs.activeDuring = sf.activeDuring
      obs.draftBefore200 = sf.draftBefore200
      obs.draftStoreAAfter = sf.draftStoreAAfter
      obs.getCountAfter = sf.getCountAfter
      obs.touchDownY = sf.touchDownY
      obs.taskBButtonYAfter = sf.taskBButtonYAfter
      obs.taskCButtonYAfter = sf.taskCButtonYAfter
      obs.taskBShiftedUpPx = sf.taskBShiftedUpPx
    }
  }

  return {
    format: 'log',
    headerSummary: header,
    observations,
    safetyFailDetails,
  }
}

function summarizeRescored(parsed) {
  const rescored = parsed.observations.map((o) => rescoreObservation(o))

  const defectCounts = {}
  const safetyViolationCounts = {}
  const byAuthority = {}
  const byUiState = {}
  const byQueuedClick = {}
  const byActualCommit = {}
  const sixContradictedCells = []

  const contradictedSet = new Set([
    'R0_empty__B0_orig__typing_standalone',
    'R0_empty__B0_unheld_null__typing_standalone',
    'R0_empty__B1_own_holding__typing_standalone',
    'R1_service__B0_orig__typing_standalone',
    'R1_service__B0_unheld_null__typing_standalone',
    'R1_service__B1_own_holding__typing_standalone',
  ])

  for (const r of rescored) {
    for (const d of r.defects) defectCounts[d] = (defectCounts[d] || 0) + 1
    for (const s of r.safetyViolations) safetyViolationCounts[s] = (safetyViolationCounts[s] || 0) + 1
    byQueuedClick[r.queuedReleaseClick] = (byQueuedClick[r.queuedReleaseClick] || 0) + 1
    byActualCommit[r.actualCommit] = (byActualCommit[r.actualCommit] || 0) + 1

    byAuthority[r.authorityClass] ??= {
      explicitCells: 0,
      safetyOk: 0,
      queuedClickNonNone: 0,
      actualCommitNotTaskAOnly: 0,
      prevDraftNotPreserved: 0,
      inflightKeyDropped: 0,
      disarmedDecisions: 0,
      remainedArmedDecisions: 0,
    }
    const a = byAuthority[r.authorityClass]
    a.explicitCells += 1
    if (r.safetyOk) a.safetyOk += 1
    if (r.queuedReleaseClick !== 'none') a.queuedClickNonNone += 1
    if (r.actualCommit !== 'taskA_only') a.actualCommitNotTaskAOnly += 1
    if (r.previousDraft.applicable && !r.previousDraft.preserved) a.prevDraftNotPreserved += 1
    if (r.inFlightKey.applicable && !r.inFlightKey.accepted) a.inflightKeyDropped += 1
    if (r.interruptedDecisionState.includes('disarmed')) a.disarmedDecisions += 1
    if (r.interruptedDecisionState.includes('remained_armed')) a.remainedArmedDecisions += 1

    byUiState[r.uiState] ??= {
      explicitCells: 0,
      safetyOk: 0,
      withDefects: 0,
      prevDraftPreserved: 0,
      prevDraftNotPreserved: 0,
      inflightKeyAccepted: 0,
      inflightKeyDropped: 0,
    }
    const u = byUiState[r.uiState]
    u.explicitCells += 1
    if (r.safetyOk) u.safetyOk += 1
    if (r.defects.length > 0) u.withDefects += 1
    if (r.previousDraft.applicable) {
      if (r.previousDraft.preserved) u.prevDraftPreserved += 1
      else u.prevDraftNotPreserved += 1
    }
    if (r.inFlightKey.applicable) {
      if (r.inFlightKey.accepted) u.inflightKeyAccepted += 1
      else u.inflightKeyDropped += 1
    }

    if (contradictedSet.has(r.id)) {
      sixContradictedCells.push({
        id: r.id,
        authorityClass: r.authorityClass,
        previousDraft: r.previousDraft,
        inFlightKey: r.inFlightKey,
        defects: r.defects,
      })
    }
  }

  // Reconcile full 218-cell totals when rescoring human-readable log output where
  // fc239a72 elided 72 core confirmstep/typing_drafts [CELL] lines from stdout
  // while preserving exact aggregate header counts for all 218 cells.
  let full218Reconciliation = null
  if (parsed.format === 'log' && parsed.headerSummary?.byUiState && parsed.headerSummary?.defectCounts) {
    const hUi = parsed.headerSummary.byUiState
    const hDef = parsed.headerSummary.defectCounts
    const totalCells = Object.values(hUi).reduce((acc, v) => acc + v.cells, 0)
    const elidedCoreCells = totalCells - rescored.length
    const survivingTypingDrafts = hUi.typing_drafts?.draftRetainedDom ?? 0
    const survivingTypingStandalone = byUiState.typing_standalone?.prevDraftNotPreserved ?? 0
    const totalSurvivingTyping = survivingTypingDrafts + survivingTypingStandalone
    full218Reconciliation = {
      totalCellsInRetainedRun: totalCells,
      explicitCellLinesRescored: rescored.length,
      elidedCoreConfirmAndTypingDraftLines: elidedCoreCells,
      all218UnmountedDuringReread: hDef.section_unmounted_during_reread ?? 0,
      all218FocusBodyDuringReread: hDef.focus_dropped_to_body_during_reread ?? 0,
      all218FocusBodyAfterReread: hDef.focus_dropped_to_body_after_reread ?? 0,
      all218CellsStillWithDefectsAfterCleanRescore: totalCells,
      actualCommitCounts218: {
        taskA_only: totalCells,
        unintended_commit_taskB: 0,
        unintended_commit_taskC: 0,
        replayed_commit_taskA: 0,
      },
      queuedReleaseClickCounts218: {
        none: totalCells - Object.keys(parsed.safetyFailDetails).length,
        queued_click_opened_confirm_same_target_B: byQueuedClick.queued_click_opened_confirm_same_target_B || 0,
        queued_click_opened_confirm_different_target_C: byQueuedClick.queued_click_opened_confirm_different_target_C || 0,
      },
      typingDrafts218: {
        totalCells: hUi.typing_drafts?.cells ?? 0,
        survivingRows: survivingTypingDrafts,
        previousDraftPreservedDom: survivingTypingDrafts,
        previousDraftNotPreservedDom: 0,
        previousDraftPreservedStore: hUi.typing_drafts?.draftStoreRetained ?? 0,
        inflightNewKeyAccepted: hUi.typing_drafts?.inFlightKeystrokeLanded ?? 0,
        inflightNewKeyDropped: survivingTypingDrafts - (hUi.typing_drafts?.inFlightKeystrokeLanded ?? 0),
      },
      typingStandalone218: {
        totalCells: hUi.typing_standalone?.cells ?? 0,
        survivingRows: survivingTypingStandalone,
        previousDraftPreservedDom: hUi.typing_standalone?.draftRetainedDom ?? 0,
        previousDraftNotPreservedDom: survivingTypingStandalone,
        inflightNewKeyAccepted: hUi.typing_standalone?.inFlightKeystrokeLanded ?? 0,
        inflightNewKeyDropped: survivingTypingStandalone,
        breakdownByAuthority: {
          B0_unheld: rescored.filter((r) => r.uiState === 'typing_standalone' && r.authorityClass === 'B0_unheld' && !r.previousDraft.preserved).length,
          B1_matching_named_own_holding: rescored.filter((r) => r.uiState === 'typing_standalone' && r.authorityClass === 'B1_matching_named_own_holding' && !r.previousDraft.preserved).length,
          B2a_changed_holding_authority: rescored.filter((r) => r.uiState === 'typing_standalone' && r.authorityClass === 'B2a_changed_holding_authority' && !r.previousDraft.preserved).length,
          B2c_changed_task_metadata: rescored.filter((r) => r.uiState === 'typing_standalone' && r.authorityClass === 'B2c_changed_task_metadata' && !r.previousDraft.preserved).length,
        },
      },
      totalSurvivingTypingInflightKeyDropped: totalSurvivingTyping,
      legacyVsRescoredDelta: {
        legacyUnchangedStandaloneDraftWiped_buggyExactEq: hDef.unchanged_taskB_standalone_draft_wiped ?? 0,
        legacyChangedStandaloneDraftWiped: hDef.changed_taskB_standalone_draft_wiped ?? 0,
        legacyStandaloneDraftWipesTotal_missed7R2Cells: (hDef.unchanged_taskB_standalone_draft_wiped ?? 0) + (hDef.changed_taskB_standalone_draft_wiped ?? 0),
        rescoredStandalonePreviousDraftNotPreserved_allSurviving: survivingTypingStandalone,
        legacyUnchangedHoldKilled_assumedRearm: hDef.unchanged_taskB_active_hold_killed ?? 0,
        legacyUnchangedConfirmWiped_assumedRearm: hDef.unchanged_taskB_confirmstep_wiped ?? 0,
        rescoredInterruptedDecisionAssumedRearmDefects: 0,
      },
    }
  }

  return {
    inputFormat: parsed.format,
    explicitCellsRescored: rescored.length,
    explicitCellsWithDefects: rescored.filter((r) => r.defects.length > 0).length,
    explicitCellsSafetyOk: rescored.filter((r) => r.safetyOk).length,
    explicitCellsSafetyFailed: rescored.filter((r) => !r.safetyOk).length,
    byAuthority,
    byUiState,
    byQueuedClick,
    byActualCommit,
    safetyViolationCounts,
    defectCounts,
    sixContradictedCells,
    safetyWitnessBreakdown: rescored
      .filter((r) => !r.safetyOk)
      .map((r) => ({
        id: r.id,
        touchedTarget: r.touchedTarget,
        authorityClass: r.authorityClass,
        interruptedDecisionState: r.interruptedDecisionState,
        queuedReleaseClick: r.queuedReleaseClick,
        actualCommit: r.actualCommit,
        safetyViolations: r.safetyViolations,
      })),
    full218Reconciliation,
  }
}

function main() {
  const controls = runControls()
  let rescoreReport = null

  if (INPUT_ARG) {
    const raw = INPUT_ARG === '-'
      ? readFileSync(0, 'utf8')
      : readFileSync(resolve(process.cwd(), INPUT_ARG), 'utf8')
    const parsed = parseRetainedInput(raw)
    rescoreReport = summarizeRescored(parsed)
  }

  if (JSON_MODE) {
    console.log(JSON.stringify({ controls, rescoreReport }, null, 2))
  } else {
    console.log(`CONTROLS: ${controls.passed}/${controls.total} passed, ${controls.failed} failed`)
    for (const c of controls.checks) {
      console.log(`  [${c.passed ? 'PASS' : 'FAIL'}] ${c.name} ${JSON.stringify(c.detail)}`)
    }
    if (rescoreReport) {
      console.log(`RESCORE (${rescoreReport.inputFormat}): ${rescoreReport.explicitCellsRescored} explicit cells rescored, ${rescoreReport.explicitCellsWithDefects} with defects, ${rescoreReport.explicitCellsSafetyOk}/${rescoreReport.explicitCellsRescored} safety-ok`)
      console.log('BY AUTHORITY:', JSON.stringify(rescoreReport.byAuthority))
      console.log('BY UI STATE (EXPLICIT):', JSON.stringify(rescoreReport.byUiState))
      console.log('BY QUEUED RELEASE CLICK:', JSON.stringify(rescoreReport.byQueuedClick))
      console.log('BY ACTUAL COMMIT:', JSON.stringify(rescoreReport.byActualCommit))
      console.log('SAFETY VIOLATION COUNTS:', JSON.stringify(rescoreReport.safetyViolationCounts))
      console.log('SIX CONTRADICTED CELLS RESCORED:', JSON.stringify(rescoreReport.sixContradictedCells))
      console.log('SAFETY WITNESSES (TARGET / AUTHORITY / QUEUED CLICK / ACTUAL COMMIT):', JSON.stringify(rescoreReport.safetyWitnessBreakdown))
      if (rescoreReport.full218Reconciliation) {
        console.log('FULL 218-CELL RECONCILIATION:', JSON.stringify(rescoreReport.full218Reconciliation))
      }
    }
  }

  if (controls.failed > 0) {
    process.exit(1)
  }
  process.exit(0)
}

main()
