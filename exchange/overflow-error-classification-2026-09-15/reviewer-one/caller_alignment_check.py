"""One finite no-DB caller-validation challenge, supplementing run01's actual HTTP witness."""
import json,sys
from datetime import datetime
sys.argv += ['--candidate','--child']
import run_env as env
from packages.spine.console import quarantine_review
from packages.spine.intake import damper
payload={'source_channel':'member_sms','verification_tier':'unverified','reporter_ref':{'private':'fictional-private-reporter@example.edu'},'content_text':'Fictional quarantined report.','provenance':{'source':'member_sms','chain':'direct'}}
prepared=quarantine_review.effective_payload(payload,datetime.fromisoformat('2026-09-15T00:00:00+00:00'))
try:
    damper._validate(**prepared)
except damper.InvalidIntakePayload as exc:
    detail=str(exc)
else:
    raise AssertionError('Expected submission-validator refusal was absent')
r={'expected':'Preparation applies the same deterministic input contract before offering review.','observed':'effective_payload returned unchanged malformed reporter_ref; the same shared validator rejected those prepared fields.','field_malformed_before_preparation':True,'field_changed_after_preparation':False,'preparation_returned':True,'shared_validator_exception':'InvalidIntakePayload','detail':detail,'aligned':False,'scope':'No database started by this check. run01 independently measured actual review HTTP200 then final HTTP409 with identical input and no persistence change.','source_bindings':{n:{'path':str(env.sources[n].relative_to(env.ROOT)),'sha256':env.sha(env.sources[n])} for n in ('packages/spine/intake/damper.py','packages/spine/console/quarantine_review.py')}}
(env.HERE/'caller-alignment.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r))
raise SystemExit(1)
