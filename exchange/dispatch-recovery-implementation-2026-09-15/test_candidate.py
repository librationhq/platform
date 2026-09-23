"""Finite owned PostgreSQL tests, no gate or provider."""
import sys,json,time,unittest
from pathlib import Path
import run_env as env
from packages.spine.tests import test_dispatch_recovery, test_notify_dispatch, test_send_worker
HERE=Path(__file__).resolve().parent
output=Path(sys.argv[sys.argv.index('--output')+1]);assert not output.exists();output.mkdir(parents=True)
selected=[]
for name in sorted(n for n in test_dispatch_recovery.DispatchRecovery.__dict__ if n.startswith('test_')):
 selected.append(test_dispatch_recovery.DispatchRecovery(name))
for name in ['test_A_REVOKED_AUTHORIZATION_BETWEEN_CLAIM_AND_WIRE_FAILS_CLOSED',
 'test_AN_UNCHANGED_EPOCH_PROCEEDS','test_THE_COMPARE_IS_INSIDE_THE_CLAIM_NOT_BEFORE_IT',
 'test_A_NOTICE_WITHDRAWN_AFTER_THE_COMPARISON_NEVER_REACHES_THE_WIRE',
 'test_A_NEW_AUDIENCE_UNDER_THE_SAME_RELEASE_NEVER_REACHES_THE_WIRE',
 'test_AN_EXPIRED_CLAIM_NEVER_REACHES_THE_WIRE','test_A_COMMITTED_SEND_IS_NEVER_UN_EXECUTED',
 'test_THE_CONTRACT_REFUSES_AN_OPEN_TRANSACTION_NOT_JUST_A_MODE',
 'test_A_FOREIGN_CLAIMANT_CANNOT_PROCEED']:
 selected.append(test_notify_dispatch.AuthorizationEpoch(name))
for name in ['test_the_HAPPY_path_dispatches_and_DLRs_confirm',
 'test_a_TRANSPORT_DEATH_is_outcome_ambiguous']:
 selected.append(test_send_worker.SendWorker(name))
if '--compat' in sys.argv:
    from packages.spine.tests import test_stop_during_hold, test_revoked_during_hold, test_confession
    for name in ('test_an_EMAIL_ACCEPT_lands_at_DISPATCHED_and_SMS_IS_UNMOVED',
                 'test_NO_ENDPOINT_or_opt_out_is_SUPPRESSED_and_sealed',
                 'test_a_REVOKED_declaration_is_WITHHELD_and_recorded',
                 'test_the_WIRE_carries_the_SIGNED_body_plus_each_PERSONAL_link',
                 'test_a_TAMPERED_artifact_fails_the_hash_AT_THE_WIRE',
                 'test_a_RE_POINTED_approval_is_refused_by_the_WIRE_BELT'):
        selected.append(test_send_worker.SendWorker(name))
    for name in ('test_a_STOP_recorded_DURING_the_hold_STOPS_the_send_at_RELEASE',
                 'test_an_EMERGENCY_still_REACHES_a_STOPped_endpoint_at_the_drive',
                 'test_a_HARM_CORRECTION_is_WITHHELD_and_the_LAST_INCH_opens'):
        selected.append(test_stop_during_hold.StopDuringHold(name))
    for name in ('test_an_URGENT_resume_withholds_a_REVOKED_member_as_the_MINT_does',
                 'test_a_HARM_CORRECTION_to_a_REVOKED_member_opens_NO_last_inch_task'):
        selected.append(test_revoked_during_hold.RevokedDuringHold(name))
    for name in ('test_the_confession_dispatches_ANCHORED_TO_ITS_OWN_signed_world',
                 'test_two_sibling_confessions_DISPATCH_INDEPENDENTLY'):
        selected.append(test_confession.Confession(name))
if '--liveness-only' in sys.argv:
    wanted={'test_completed_dispatch_continues_under_later_freeze_idempotently',
            'test_sending_is_not_completed_or_reset_by_continuation',
            'test_ack_requires_exact_fold_and_late_callback_still_lands',
            'test_sealed_queued_sending_and_ambiguous_work_are_not_acknowledged',
            'test_actual_quarantine_cannot_acknowledge_or_remint',
            'test_same_context_sibling_event_cannot_acknowledge_this_outbox',
            'test_legacy_or_malformed_binding_is_not_zero_effect_or_new_authority'}
    selected=[t for t in selected if t._testMethodName in wanted]
if '--entry-only' in sys.argv:
    wanted={'test_stop_that_wins_during_row_wait_is_withheld',
            'test_declaration_withdrawal_that_wins_during_wait_is_withheld',
            'test_case_token_revocation_during_row_wait_refuses_entry',
            'test_expiry_passing_during_row_wait_refuses_entry',
            'test_supported_freeze_that_wins_during_row_wait_refuses_entry'}
    selected=[t for t in selected if t._testMethodName in wanted]
if '--only' in sys.argv:
    wanted=sys.argv[sys.argv.index('--only')+1]
    selected=[t for t in selected if t._testMethodName==wanted]
    assert selected,wanted
hashes=dict(env.hashes)
for module in tuple(sys.modules.values()):
 filename=getattr(module,'__file__',None)
 if filename:
  p=Path(filename).resolve()
  if p.is_relative_to(env.ROOT) and p.suffix=='.py':hashes[str(p.relative_to(env.ROOT))]=env.sha(p)
(output/'inputs.json').write_text(json.dumps(hashes,indent=2)+'\n')
for target,path in env.sources.items():
 if path.is_relative_to(env.HERE/'files'):
  dest=output/'files'/target;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(path.read_bytes())
(output/Path(__file__).name).write_bytes(Path(__file__).read_bytes())
result=None;start=time.monotonic()
try:
 print(f'Fictional PG18; {len(env.db_util.MIGRATIONS)} migrations; Python '+sys.version,flush=True)
 print(json.dumps([t.id() for t in selected],indent=2),flush=True)
 result=unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(selected))
finally:
 env.remove();assert not env.present()
 changed=[n for n,h in hashes.items() if env.sha(env.ROOT/n)!=h];assert not changed,changed
 record={'run':result.testsRun if result else 0,'success':result.wasSuccessful() if result else False,
 'selected':[t.id() for t in selected],'seconds':time.monotonic()-start,
 'failures':[(t.id(),detail) for t,detail in result.failures] if result else [],
 'errors':[(t.id(),detail) for t,detail in result.errors] if result else [],
 'skips':result.skipped if result else [],'cleanup':env.events,'owned_worker_absent':True,
 'input_count':len(hashes),'post_run_inputs_unchanged':True,'image':env.IMAGE,'python':sys.version}
 (output/'results.json').write_text(json.dumps(record,indent=2)+'\n')
 print(json.dumps({k:record[k] for k in ['run','success','owned_worker_absent']}),flush=True)
raise SystemExit(0 if result and result.wasSuccessful() else 1)
