"""Scratch sabotage: apply one named exact replacement to 0127 (restored by the caller)."""
import sys
path, name = sys.argv[1], sys.argv[2]
SAB = {
 'u3b_admission_confirm_only': ("AND (e.phase='human_confirmed' OR e.phase='manual_required' AND e.manual_reason NOT IN ('adapter_missing','backend_unavailable'))",
                                "AND (e.phase='human_confirmed')"),
 'u3c_no_recovery_pending': ("   NEW.recovery_pending:=EXISTS(SELECT 1 FROM spine.emergency_handoff_attempts aa JOIN spine.emergency_handoff_outbox oo USING(tenant_id,attempt_id)\n    WHERE aa.tenant_id=NEW.tenant_id AND aa.episode_id=NEW.episode_id AND oo.state IN ('claimed','reconcile'));\n   permitted_columns:=permitted_columns||ARRAY['recovery_pending'];\n   op:='manual_required';",
                             "   op:='manual_required';"),
 'u4a_mirror_cancels_adapter_missing': ("IF NEW.phase='manual_required' AND NEW.manual_reason NOT IN ('adapter_missing','backend_unavailable')\n  AND (OLD.phase IS DISTINCT FROM",
                                        "IF NEW.phase='manual_required' AND NEW.manual_reason NOT IN ('backend_unavailable')\n  AND (OLD.phase IS DISTINCT FROM"),
 'u4b_mirror_ignores_reason_change': ("  AND (OLD.phase IS DISTINCT FROM 'manual_required' OR OLD.manual_reason IS DISTINCT FROM NEW.manual_reason) THEN\n  FOR box IN",
                                      "  AND (OLD.phase IS DISTINCT FROM 'manual_required') THEN\n  FOR box IN"),
 'u4c_outbox_cancel_reproves_manual': ("  IF reason IS NOT NULL AND reason<>'human_confirmed' AND (e.phase<>'manual_required' OR e.manual_reason IS DISTINCT FROM reason) THEN",
                                       "  IF reason IS NOT NULL AND reason<>'human_confirmed' THEN"),
 'u4d_outbox_cancel_never_manualizes': ("  IF reason IS NOT NULL AND reason<>'human_confirmed' AND (e.phase<>'manual_required' OR e.manual_reason IS DISTINCT FROM reason) THEN",
                                        "  IF false THEN"),
}
old, new = SAB[name]
text = open(path, encoding='utf-8').read()
assert text.count(old) == 1, (name, text.count(old))
open(path, 'w', encoding='utf-8').write(text.replace(old, new))
print('SABOTAGE_APPLIED', name)
