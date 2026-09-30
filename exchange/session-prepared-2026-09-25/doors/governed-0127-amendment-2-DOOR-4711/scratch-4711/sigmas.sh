#!/bin/bash
# door 4711: each of the maker's sabotage diffs applied uncommitted on the tip in MY scratch worktree,
# its witnesses run on container spine-intake-test-pg-4711, then reversed. Strictly sequential.
S=/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad
T=$S/4711/wt
R=packages.spine.tests.test_governed_handoff_races.GovernedHandoffCutCPerformerCure
G=packages.spine.tests.test_governed_handoff
RACES="$R.test_AM2_W1_a_refused_contact_then_a_seamless_advance_resumes_at_the_current_contact_on_a_new_store \
$R.test_AM2_W2_an_episode_pinned_before_its_head_is_replaced_stays_bound_and_goes_manual \
$R.test_AM2_W3_an_episode_pinned_to_a_pending_head_binds_to_that_same_head_once_it_seals \
$R.test_AM2_W4_a_known_refused_current_attempt_is_restored_to_awaiting_human_on_its_pinned_cadence \
$R.test_E_W6b_restoration_with_no_attempt_still_restores_and_dispatches"
NULLART="$G.GovernedHandoffCutCDiscoveryAndLadder.test_C_W4_a_callback_before_the_fold_is_bound_on_the_next_beat \
$G.GovernedHandoffCutBRemaining.test_awaiting_fold_then_actual_source_and_ambiguous_wrong_link_refusals"
[ "$(git -C $T rev-parse HEAD)" = ca85a7dfaf1ba5b64058f19e5306095fda300622 ] || { echo "scratch tree not at tip"; exit 3; }
for n in "$@"; do
  git -C $T diff --quiet || { echo "scratch tree dirty before $n"; exit 3; }
  src=$S/4706/sigma_$n.diff
  cp "$src" $S/4711/sigma_$n.maker.diff
  git -C $T apply --check "$src" || { echo "does not apply: $n"; exit 2; }
  git -C $T apply "$src"
  git -C $T diff > $S/4711/sigma_$n.applied.diff
  cmp -s $S/4711/sigma_$n.applied.diff "$src"; echo "$n applied-equals-maker-diff cmp=$?" >> $S/4711/sigmas_summary.txt
  case $n in
    am2w2_*|am2w3_*|a1_*|a2_*) targets="$RACES $NULLART" ;;
    *) targets="$RACES" ;;
  esac
  $S/4711/run.sh $S/4711/sigma_$n.log $T $targets
  rc=$?
  echo "$n exit=$rc $(grep -E '^(Ran|OK|FAILED)' $S/4711/sigma_$n.log | tr '\n' ' ')" >> $S/4711/sigmas_summary.txt
  git -C $T apply -R "$src"
  git -C $T diff --quiet || { echo "scratch tree not restored after $n" >> $S/4711/sigmas_summary.txt; exit 3; }
done
echo SIGMAS_DONE >> $S/4711/sigmas_summary.txt
