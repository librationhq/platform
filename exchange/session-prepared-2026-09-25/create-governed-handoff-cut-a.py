*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,hashlib,json,ast
s=Path(__file__).parent;w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
def g(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True).strip()
assert g('rev-parse','HEAD')=='76ba356a48290a665aaa9a988f574b219e00e9ba' and not g('status','--porcelain')
subprocess.run(['git','-C',str(w),'switch','-c','codex/governed-handoff-root'],check=True,capture_output=True)
p=w/'packages/spine/tests/test_governed_handoff.py';assert not p.exists()
p.write_text('''"""PR81 Cut A: real authenticated standing-artifact producer, before product.

The first assertion on the new route must fail at HTTP404 on76ba, after a
successful incumbent sandbox login. Future table reads run only after201;
no future imports, SQL-seeded authority, mock route or missing-import credit.
This owner-connected fixture alone does not establish spine_app privileges,
institutional ratification, folded proof or any handoff delivery.
"""
import importlib
import json
import os
import unittest
from unittest.mock import patch
from uuid import UUID, uuid4

import psycopg
from fastapi.testclient import TestClient

from packages.spine.tests import db_util


class GovernedHandoffProducer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")

    def setUp(self):
        env = patch.dict(os.environ, SPINE_DATABASE_URL=db_util.DSN,
                         SPINE_TENANT_ID=db_util.TENANT,
                         SPINE_SESSION_SECRET="fictional-handoff-cut-a-key")
        env.start()
        self.addCleanup(env.stop)
        self.client = TestClient(self.api.app)
        self.addCleanup(self.client.close)
        self.conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(self.conn.close)
        self.conn.execute("SELECT set_config('app.tenant_id',%s,false)",
                          (db_util.TENANT,))

    def test_cut_a_authenticated_artifact_is_committed_with_named_proof(self):
        login = self.client.post("/api/console/session/login", json={
            "handle": "dean-rivera", "password": "meridian-sandbox"})
        self.assertEqual(login.status_code, 200, login.text)
        who = self.client.get("/api/console/session/whoami")
        self.assertEqual(who.status_code, 200, who.text)
        self.assertEqual(who.json()["handle"], "dean-rivera")
        request_id = str(uuid4())
        body = {
            "request_id": request_id,
            "replaces_artifact_id": None,
            "reason": "Fictional campus approves its simulated safety ladder.",
            "owner_handle": "dean-rivera",
            "contacts": [{"contact_ref": "fictional-safety-desk",
                          "endpoint": "555-0142"}],
            "template_id": "fictional_referral_v1",
            "mode": "fake_auto",
        }
        response = self.client.post(
            "/api/console/emergency-handoff/artifacts", json=body)
        print("GOVERNED_HANDOFF_CUT_A", json.dumps({
            "login_status": login.status_code,
            "witnessed_handle": who.json()["handle"],
            "request": body, "status": response.status_code,
            "response": response.json()}), flush=True)
        self.assertEqual(response.status_code, 201, response.text)
        artifact = response.json()
        self.assertEqual(artifact["request_id"], request_id)
        self.assertEqual(artifact["class"], "emergency_handoff")
        self.assertIs(artifact["simulation"], True)
        self.assertEqual(artifact["mode"], "fake_auto")
        self.assertEqual(artifact["ratified_by"], "dean-rivera")
        self.assertEqual(artifact["owner_handle"], "dean-rivera")
        self.assertEqual(str(UUID(artifact["artifact_id"])),
                         artifact["artifact_id"])
        self.assertRegex(artifact["artifact_sha256"], r"^[0-9a-f]{64}$")
        # Independent connection: response must mean committed, not a savepoint.
        rows = self.conn.execute(
            "SELECT to_jsonb(a) FROM spine.emergency_handoff_artifacts a "
            "WHERE tenant_id=%s AND artifact_id=%s",
            (db_util.TENANT, artifact["artifact_id"])).fetchall()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][0]["request_id"], request_id)
        self.assertEqual(rows[0][0]["artifact_sha256"],
                         artifact["artifact_sha256"])
        facts = self.conn.execute(
            "SELECT card_id,payload FROM spine.event_staging "
            "WHERE tenant_id=%s AND literal=%s AND payload->>'request_id'=%s",
            (db_util.TENANT, "emergency_handoff.artifact_ratified",
             request_id)).fetchall()
        self.assertEqual(len(facts), 1)
        card, proof = facts[0]
        self.assertIsNone(card)
        self.assertEqual(proof["schema"], "emergency-handoff/v1")
        self.assertEqual(proof["scope"], "tenant")
        self.assertIs(proof["simulation"], True)
        self.assertEqual(proof["artifact_id"], artifact["artifact_id"])
        self.assertEqual(proof["artifact_sha256"],
                         artifact["artifact_sha256"])
        self.assertEqual(proof["_actor"],
                         {"type": "human", "ref": "dean-rivera"})
        self.assertEqual(proof["reason"], body["reason"])
''')
ast.parse(p.read_text())
mapbytes=subprocess.check_output(['python3',str(w/'tools/archmap.py')],cwd=w)
(w/'ARCHITECTURE_MAP.md').write_bytes(mapbytes)
subprocess.run(['git','-C',str(w),'diff','--check'],check=True,capture_output=True)
subprocess.run(['git','-C',str(w),'add','--','packages/spine/tests/test_governed_handoff.py','ARCHITECTURE_MAP.md'],check=True,capture_output=True)
num=g('diff','--cached','--numstat');msg=s/'governed-handoff-cut-a.commit'
msg.write_text('test: witness missing governed handoff artifact producer\n\nPR81 Cut A uses existing authenticated sandbox login, then requires the new artifact route to return201 and independently committed artifact plus named staging proof. No future import or SQL-seeded authority. Product bytes unchanged; expected404 runtime is separately released and remains unrun at commit.\n\nWork manifest (Git numstat):\n'+num+'\n\nLanding-Basis: live founder continuation 2026-09-29, PR81 root witness-first engineering; local candidate, no admission\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
subprocess.run(['git','-C',str(w),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(msg)],check=True,capture_output=True)
assert not g('status','--porcelain')
r={'head':g('rev-parse','HEAD'),'tree':g('rev-parse','HEAD^{tree}'),'numstat':num,'test_bytes':len(p.read_bytes()),'test_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'source_clean':True,'runtime':'unrun; requires finite owned release','product':'unchanged76ba'}
(s/'governed-handoff-cut-a-source.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
