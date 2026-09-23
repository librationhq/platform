"""A separate process gives C1c a real, independent in-process lock."""
import json
import sys
from unittest.mock import patch
from candidate_overlay import install
install()
import psycopg
from packages.spine.notify import confession
from packages.spine.tests import db_util
from datetime import datetime, timedelta, timezone

card,event=sys.argv[1:]
with psycopg.connect(db_util.DSN,autocommit=True) as conn:
    conn.execute("SELECT set_config('app.tenant_id',%s,false)",(db_util.TENANT,))
    conn.execute("SET statement_timeout='10s'")
    print(json.dumps({'pid':conn.info.backend_pid}),flush=True)
    original=confession.mint_correction_audience
    def paused(*args,**kwargs):
        print(json.dumps({'past_double_arm_guard':True}),flush=True)
        if sys.stdin.readline().strip()!='continue':
            raise RuntimeError('bounded fixture continuation missing')
        return original(*args,**kwargs)
    try:
        with patch.object(confession,'mint_correction_audience',paused):
            notice=confession.authorize_confession_send(conn,tenant_id=db_util.TENANT,
                card_id=card,correction_event_id=event,
                expiry=datetime.now(timezone.utc)+timedelta(hours=1))
        print(json.dumps({'notice_id':notice}),flush=True)
    except Exception as error:
        print(json.dumps({'error':type(error).__name__,'message':str(error)}),flush=True)
