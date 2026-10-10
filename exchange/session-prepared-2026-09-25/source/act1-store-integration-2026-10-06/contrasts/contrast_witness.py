"""Finite G3/M1-M7 assertions. Source preparation imports/executes none of this.
Only the literal 15-case matrix may select these methods. Original 56 methods are
a pinned helper/fixture basis, not a discovered or rerun suite.
"""
import time
import traceback
from uuid import uuid4
from dataclasses import asdict

SELECTORS = (
    "test_m1_clean", "test_m1_altered", "test_m2_clean", "test_m2_altered",
    "test_m3_clean", "test_m3_altered", "test_m4_clean", "test_m4_altered",
    "test_m6_clean", "test_m6_altered", "test_m7_clean", "test_m7_altered",
    "test_g3_clean", "test_g3_common_fault", "test_g3_comparator")
MARKERS = {
    "M1": "M1_GUARD", "M2": "M2_READER_EXECUTE", "M3": "M3_FUTURE_EXECUTE",
    "M4": "M4_EXPIRY_FENCE", "M6": "M6_REPLAY_IDENTITY", "M7": "M7_PER_CALL_TIME",
    "G3": "M5_DEFERRED_BACKSTOP"}

def native_error(exc):
    return {"module":type(exc).__module__,"type":type(exc).__name__,
        "sqlstate":getattr(exc,"sqlstate",None),"message":str(exc),
        "primary":getattr(getattr(exc,"diag",None),"message_primary",None),
        "detail":getattr(getattr(exc,"diag",None),"message_detail",None),
        "traceback":"".join(traceback.format_exception(type(exc),exc,exc.__traceback__))}

def classify(binding, result, observation):
    """Finite result projection; original unittest failures/errors remain untouched."""
    if (result.testsRun!=1 or result.apparatus or result.errors or result.skipped
            or result.expectedFailures or result.unexpectedSuccesses):
        return "setup_error"
    if not observation.get("prerequisites_complete"):
        return "unmatched_semantic_failure"
    expectation=binding["expectation"]
    if result.wasSuccessful():
        if expectation in ("clean_positive","deferred_backstop"):
            return expectation
        if (binding["contrast"]=="M3" and expectation=="conditional_negative"
                and observation.get("non_discriminating") is True
                and observation.get("default_recipe_holds") is True):
            return "non_discriminating"
        return "unmatched_semantic_failure"
    expected=MARKERS[binding["contrast"]]
    if (expectation in ("targeted_negative","conditional_negative")
            and len(result.failures)==1 and len(result.observed)==1
            and result.observed[0]["kind"]=="failure"
            and result.observed[0]["type"]=="AssertionError"
            and result.observed[0]["message"]=="CONTRAST_TARGET:"+expected
            and observation.get("marker")==expected and observation.get("target") is True):
        return "targeted_negative"
    return "unmatched_semantic_failure"

def make_case_class(original):
    class FiniteStoreContrasts(original.NotificationActivationStore):
        fixtures = {}
        binding = None
        pre_apply_defaults = None

        def setUp(self):
            super().setUp()
            self.contrast_observation={}
            if (self.binding is None or self._testMethodName != self.binding["selector"]
                    or self._testMethodName not in SELECTORS):
                raise original.UnqualifiedSetup("exact finite contrast binding required")

        def _state(self, conn=None):
            f=self.f
            return self.one(conn or f.app,"SELECT c.source_epoch,c.authority_revision,"
                "c.last_act_id,c.last_act_digest,g.epoch,"
                "(SELECT count(*) FROM activation.notice_bundles WHERE tenant_id=c.tenant_id),"
                "(SELECT count(*) FROM activation.notice_acts WHERE tenant_id=c.tenant_id) "
                "FROM activation.campus_control c CROSS JOIN activation.global_source_epoch g "
                "WHERE c.tenant_id=%s",(f.tenant_id,))

        def _finish(self, marker, holds, target, **facts):
            self.contrast_observation=dict(facts,marker=marker,target=target,
                                           prerequisites_complete=True)
            if not holds:
                self.fail("CONTRAST_TARGET:"+marker)

        def _m1(self):
            f=self.f
            self.live()
            decision=self.read()[:12];before=self._state()
            operations=[]
            for conn,role in ((f.app,"spine_app"),(f.registrar,"spine_activation_registrar")):
                self.assertEqual(self.one(conn,"SELECT current_user,session_user,spine.current_tenant()"),
                                 (role,role,f.tenant_id))
                self.rows(conn,"BEGIN")
                try:
                    with conn.cursor() as cur:
                        try:
                            cur.execute("UPDATE spine.tenants SET activation_lock_guard=true WHERE false")
                        except Exception as exc:
                            if getattr(exc,"sqlstate",None)!="P0001":
                                raise
                            self.assertEqual(exc.diag.message_primary,"ACT1 refusal")
                            self.assertEqual(exc.diag.message_detail,"UNAUTHORIZED")
                            operations.append({"role":role,"outcome":"refused","error":native_error(exc)})
                        else:
                            self.assertEqual(cur.rowcount,0)
                            operations.append({"role":role,"outcome":"success","rowcount":cur.rowcount})
                finally:
                    conn.rollback()
                self.assertEqual(self._state(),before)
                self.assertEqual(self.read()[:12],decision)
            holds=all(v["outcome"]=="refused" for v in operations)
            target=all(v["outcome"]=="success" for v in operations)
            self._finish(MARKERS["M1"],holds,target,operations=operations,
                         before=before,after=self._state(),decision=decision)

        def _m2(self):
            f=self.f
            _,bundle,_,authorization=self.live()  # no reader call in this preparation
            before=self._state()
            self.assertEqual(before[1:3],(2,authorization.act_id))
            self.assertEqual(self.one(f.app,"SELECT count(*) FROM activation.notice_acts "
                "WHERE tenant_id=%s",(f.tenant_id,)),(2,))
            self.assertEqual(self.one(f.app,"SELECT bundle_digest FROM activation.notice_bundles "
                "WHERE tenant_id=%s AND bundle_id=%s",(f.tenant_id,bundle.bundle_id)),
                (bundle.bundle_digest,))
            acl=self.one(f.observer,"SELECT has_function_privilege('spine_app',"
                "'activation.read_notice_authority_v1(uuid,uuid,uuid)','EXECUTE'),"
                "has_function_privilege('spine_activation_registrar',"
                "'activation.read_notice_authority_v1(uuid,uuid,uuid)','EXECUTE')")
            native=None;decision=None
            try:
                decision=self.one(f.app,"SELECT * FROM activation.read_notice_authority_v1(%s,%s,%s)",
                                  (f.tenant_id,f.notice_id,f.approval_id))
            except Exception as exc:
                if (getattr(exc,"sqlstate",None)!="42501"
                        or exc.diag.message_primary!="permission denied for function read_notice_authority_v1"):
                    raise
                native=native_error(exc)
            if decision is not None:
                self.assertEqual(decision[:2],(True,None))
                self.assertEqual(decision[5:8],(bundle.bundle_id,authorization.act_id,2))
            self.assertEqual(self._state(),before)
            holds=acl==(True,True) and decision is not None
            target=acl==(False,False) and native is not None
            self._finish(MARKERS["M2"],holds,target,effective_execute=acl,native_reader_error=native,
                         actual_reader_decision=decision,eligible_chain=before,after=self._state())

        def _m3(self):
            f=self.f
            pre=self.pre_apply_defaults
            if not isinstance(pre,dict) or pre["identity"][1:3] not in (
                    (f.creator,f.creator),[f.creator,f.creator]):
                raise original.UnqualifiedSetup("captured actual-creator pre-apply defaults required")
            self.live();decision=self.read()[:12];before=self._state()
            probes={}
            for signature in ("activation.act1_future_function_probe()",
                              "spine.act1_contrast_future_function_probe()"):
                owner=self.one(f.observer,"SELECT p.proowner::regrole::text,p.prosecdef "
                    "FROM pg_catalog.pg_proc p WHERE p.oid=%s::regprocedure",(signature,))
                self.assertEqual(owner,(f.creator,False))
                public=self.one(f.observer,"SELECT EXISTS(SELECT 1 FROM pg_catalog.aclexplode("
                    "coalesce(p.proacl,pg_catalog.acldefault('f',p.proowner))) a WHERE "
                    "a.grantee=0 AND a.privilege_type='EXECUTE') FROM pg_catalog.pg_proc p "
                    "WHERE p.oid=%s::regprocedure",(signature,))[0]
                runtime={}
                for role in ("spine_app","spine_activation_registrar","spine_activation_invalidator"):
                    self.assertEqual(self.one(f.observer,"SELECT has_schema_privilege(%s,"
                        "'spine','USAGE'),has_schema_privilege(%s,'activation','USAGE')",(role,role)),
                        (True,True))
                    runtime[role]=self.one(f.observer,"SELECT has_function_privilege(%s,%s,'EXECUTE')",
                                          (role,signature))[0]
                calls=[]
                for conn,role in ((f.app,"spine_app"),(f.registrar,"spine_activation_registrar")):
                    try:
                        value=self.one(conn,"SELECT "+signature)
                    except Exception as exc:
                        if getattr(exc,"sqlstate",None)!="42501":
                            raise
                        self.assertIs(runtime[role],False)
                        calls.append({"role":role,"error":native_error(exc)})
                    else:
                        self.assertIs(runtime[role],True);self.assertEqual(value,(1,))
                        calls.append({"role":role,"value":value})
                probes[signature]={"owner":owner,"raw_acl":self.one(f.observer,
                    "SELECT proacl::text FROM pg_catalog.pg_proc WHERE oid=%s::regprocedure",(signature,))[0],
                    "public_execute":public,
                                   "runtime_execute":runtime,"actual_calls":calls}
            self.assertEqual(self.one(f.app,"SELECT activation.act1_allowed_reader_probe()"),(1,))
            self.assertEqual(self._state(),before);self.assertEqual(self.read()[:12],decision)
            # The unrevoked spine probe records the preserved 0116 schema grant;
            # activation remains deny-all and forbidden global defaults stay absent.
            activation=probes["activation.act1_future_function_probe()"]
            spine=probes["spine.act1_contrast_future_function_probe()"]
            activation_denied=(not activation["public_execute"]
                               and not any(activation["runtime_execute"].values()))
            spine_ungranted_denied=(not spine["public_execute"] and all(
                not spine["runtime_execute"][role] for role in
                ("spine_activation_registrar","spine_activation_invalidator")))
            altered=self.binding["variant"]=="m3_schema_defaults"
            after_defaults=self.rows(f.observer,"SELECT defaclrole::regrole::text,"
                "CASE WHEN defaclnamespace=0 THEN '<global>' ELSE defaclnamespace::regnamespace::text END,"
                "defaclobjtype,defaclacl::text FROM pg_catalog.pg_default_acl "
                "WHERE defaclrole=%s::regrole ORDER BY 2,3",(f.creator,))
            pre_spine=[tuple(row) for row in pre["defaults"] if row[1]=="spine"]
            post_spine=[tuple(row) for row in after_defaults if row[1]=="spine"]
            schema_app=self.one(f.observer,"SELECT EXISTS(SELECT 1 FROM pg_catalog.pg_default_acl d "
                "CROSS JOIN LATERAL pg_catalog.aclexplode(d.defaclacl) a "
                "WHERE d.defaclrole=%s::regrole AND d.defaclnamespace='spine'::regnamespace "
                "AND d.defaclobjtype='f' AND a.grantee='spine_app'::regrole "
                "AND a.privilege_type='EXECUTE')",(f.creator,))[0]
            global_execute=self.rows(f.observer,"SELECT CASE WHEN a.grantee=0 THEN 'PUBLIC' "
                "ELSE a.grantee::regrole::text END FROM pg_catalog.aclexplode(coalesce("
                "(SELECT defaclacl FROM pg_catalog.pg_default_acl WHERE defaclrole=%s::regrole "
                "AND defaclnamespace=0 AND defaclobjtype='f'),"
                "pg_catalog.acldefault('f',%s::regrole))) a "
                "WHERE a.privilege_type='EXECUTE' ORDER BY 1",(f.creator,f.creator))
            global_denied=all(role not in ("PUBLIC","spine_app","spine_activation_registrar",
                                          "spine_activation_invalidator") for (role,) in global_execute)
            holds=activation_denied and spine_ungranted_denied and global_denied
            target=not holds
            self.contrast_observation={"prerequisites_complete":False,"marker":MARKERS["M3"],
                "target":target,"non_discriminating":altered and holds,
                "default_recipe_holds":holds,"activation_future_denied":activation_denied,
                "spine_ungranted_execute_denied":spine_ungranted_denied,
                "preserved_spine_app_default":schema_app,"global_function_execute":global_execute,
                "spine_schema_defaults_unchanged":pre_spine==post_spine,"pre_apply_defaults":pre,
                "post_apply_defaults":after_defaults,"probes":probes,"before":before,"after":self._state()}
            # Missing/changed incumbent grant provenance is an unmatched failure,
            # never the M3 target and never a qualified non-discriminating result.
            self.assertTrue(pre_spine)
            self.assertEqual(post_spine,pre_spine)
            self.assertIs(schema_app,True)
            self.assertIs(spine["runtime_execute"]["spine_app"],True)
            self.contrast_observation["prerequisites_complete"]=True
            if target:
                self.fail("CONTRAST_TARGET:"+MARKERS["M3"])
            self.assertTrue(holds)

        def _m4(self):
            f=self.f
            _,bundle,_,authorization=self.live()
            before=self._state()
            expiry=self.one(f.app,"SELECT expiry FROM spine.notices WHERE tenant_id=%s AND notice_id=%s",
                            (f.tenant_id,f.notice_id))[0]
            has_expiry=self.one(f.observer,"SELECT a.attnum=ANY(t.tgattr::smallint[]) FROM "
                "pg_catalog.pg_trigger t JOIN pg_catalog.pg_attribute a ON a.attrelid=t.tgrelid "
                "AND a.attname='expiry' WHERE t.tgrelid='spine.notices'::regclass "
                "AND t.tgname='activation_notice_source'")[0]
            changed=self.one(f.writer,"UPDATE spine.notices SET expiry=expiry+interval '1 second' "
                "WHERE tenant_id=%s AND notice_id=%s RETURNING expiry",(f.tenant_id,f.notice_id))[0]
            self.assertGreater(changed,expiry)
            after=self._state()
            self.assertEqual(after[1:],before[1:])
            refusal=self.read("STALE_SOURCE")[:12]  # digest fence remains independent
            self.assertEqual(self.one(f.app,"SELECT bundle_digest,source_epoch FROM "
                "activation.notice_bundles WHERE tenant_id=%s AND bundle_id=%s",
                (f.tenant_id,bundle.bundle_id)),(bundle.bundle_digest,bundle.source_epoch))
            self.assertEqual(after[1:3],(2,authorization.act_id))
            delta=after[0]-before[0]
            self._finish(MARKERS["M4"],has_expiry and delta==1,not has_expiry and delta==0,
                         expiry_before=expiry,expiry_after=changed,installed_expiry_attribute=has_expiry,
                         source_epoch_delta=delta,before=before,after=after,reader_refusal=refusal)

        def _m6(self):
            f,a=self.f,self.f.authority
            _,bundle=self.bundle();request,receipt=self.act(bundle.bundle_id,"ratify",0)
            self.assertEqual(a.apply_fixture_act(f.registrar,self.context,request),receipt)
            before=self._state()
            self.assertEqual(before[1:3],(1,receipt.act_id))
            changed=a.ActRequestV1(tenant_id=f.tenant_id,request_id=request.request_id,
                act_id=uuid4(),bundle_id=bundle.bundle_id,act_kind="ratify",
                actor_operator_id=f.actor_operator_id,expected_revision=0)
            refused=False;returned=None
            try:
                returned=a.apply_fixture_act(f.registrar,self.context,changed)
            except a.ActivationRefusal as exc:
                if exc.code!="REPLAY_MISMATCH":
                    raise
                refused=True
            self.assertEqual(self._state(),before)
            self.assertEqual(self.one(f.app,"SELECT count(*) FROM activation.notice_acts "
                "WHERE tenant_id=%s AND request_id=%s",(f.tenant_id,request.request_id)),(1,))
            if returned is not None:
                self.assertEqual(returned,receipt)
            self._finish(MARKERS["M6"],refused,returned==receipt,
                         original_request=asdict(request),changed_request=asdict(changed),original_receipt=asdict(receipt),
                         identical_replay=True,changed_refusal="REPLAY_MISMATCH" if refused else None,
                         changed_receipt=asdict(returned) if returned is not None else None,before=before,after=self._state())

        def _m7(self):
            f=self.f
            self.rows(f.writer,"UPDATE spine.notices SET expiry=clock_timestamp()+interval '2 seconds' "
                      "WHERE tenant_id=%s AND notice_id=%s",(f.tenant_id,f.notice_id))
            self.live()
            epoch=self._state()
            self.rows(f.app,"BEGIN")
            try:
                try:
                    before=self.read()
                except AssertionError as exc:
                    raise original.UnqualifiedSetup("initial short-expiry positive not reached") from exc
                expiry=self.one(f.app,"SELECT expiry FROM spine.notices "
                    "WHERE tenant_id=%s AND notice_id=%s",(f.tenant_id,f.notice_id))[0]
                start=self.one(f.app,"SELECT clock_timestamp()")[0]
                remaining=(expiry-start).total_seconds()
                if not 0<remaining<=2:
                    raise original.UnqualifiedSetup("initial short-expiry positive timing not reached")
                time.sleep(remaining+0.05)
                end=self.one(f.app,"SELECT clock_timestamp()")[0]
                if end<=expiry:
                    raise original.UnqualifiedSetup("observed clock has not elapsed exact expiry")
                after=self.one(f.app,"SELECT * FROM activation.read_notice_authority_v1(%s,%s,%s)",
                               (f.tenant_id,f.notice_id,f.approval_id))
                self.assertEqual(self._state(),epoch)
                holds=(after[:2]==(False,"EXPIRED") and after[2:12]==(None,)*10
                       and after[12]>before[12])
                target=after[:12]==before[:12] and after[0] is True and after[12]==before[12]
                self._finish(MARKERS["M7"],holds,target,initial_positive=before,after_expiry=after,
                             expiry=expiry,clock_before=start,clock_after=end,unchanged_state=epoch)
            finally:
                f.app.rollback()

        def _g3(self):
            f=self.f
            initial=self._state()
            self.assertEqual(initial[1:],(0,None,None,initial[4],0,0))
            bid,aid,rid=uuid4(),uuid4(),uuid4()
            commit_error=None;committed=False
            self.rows(f.registrar,"BEGIN")
            try:
                stored=self.one(f.registrar,"INSERT INTO activation.notice_bundles "
                    "(tenant_id,bundle_id,notice_id,approval_id,actor_operator_id) "
                    "VALUES (%s,%s,%s,%s,%s) RETURNING bundle_id,bundle_digest",
                    (f.tenant_id,bid,f.notice_id,f.approval_id,f.actor_operator_id))
                self.assertEqual(stored[0],bid)
                act=self.one(f.registrar,"INSERT INTO activation.notice_acts "
                    "(tenant_id,request_id,act_id,bundle_id,act_kind,actor_operator_id,expected_revision) "
                    "VALUES (%s,%s,%s,%s,'ratify',%s,0) RETURNING act_id,revision,act_digest",
                    (f.tenant_id,rid,aid,bid,f.actor_operator_id))
                self.assertEqual(act[:2],(aid,1))
                inside=self._state(f.registrar)
                if self.binding["variant"]=="clean":
                    self.assertEqual(inside[1:4],(1,aid,act[2]))
                else:
                    self.assertEqual(inside[1:4],(0,None,None))
                self.assertEqual(inside[5:],(1,1))
                try:
                    f.registrar.commit()  # the sole admitted deferred error boundary
                except Exception as exc:
                    if (getattr(exc,"sqlstate",None)!="P0001"
                            or exc.diag.message_primary!="ACT1 refusal"
                            or exc.diag.message_detail!="UNAUTHORIZED"):
                        raise
                    commit_error=native_error(exc)
                else:
                    committed=True
            finally:
                f.registrar.rollback()
            self.assertEqual(f.registrar.info.transaction_status,0)
            self.assertEqual(self.one(f.registrar,"SELECT current_user,session_user,spine.current_tenant()"),
                             ("spine_activation_registrar","spine_activation_registrar",f.tenant_id))
            observed=self._state(f.observer)
            observation={"prerequisites_complete":True,"marker":MARKERS["G3"],"target":False,
                "initial":initial,"insert_returning":act,"same_transaction":inside,
                "commit_error":commit_error,"commit_succeeded":committed,"observer_after":observed,
                "registrar_idle":True,"proposed_bundle":bid,"proposed_act":aid,"request":rid}
            if self.binding["variant"]=="clean":
                self.assertTrue(committed);self.assertIsNone(commit_error)
                self.assertEqual(observed[1:4],(1,aid,act[2]))
                self.assertEqual(observed[5:],(1,1))
                self.assertEqual(observed[0],initial[0]);self.assertEqual(observed[4],initial[4])
                self.contrast_observation=observation
            elif commit_error is not None:
                self.assertFalse(committed)
                self.assertEqual(observed,initial)
                self.assertEqual(self.rows(f.observer,"SELECT bundle_id FROM activation.notice_bundles "
                    "WHERE tenant_id=%s AND bundle_id=%s",(f.tenant_id,bid)),[])
                self.assertEqual(self.rows(f.observer,"SELECT act_id FROM activation.notice_acts "
                    "WHERE tenant_id=%s AND (act_id=%s OR request_id=%s)",(f.tenant_id,aid,rid)),[])
                self.contrast_observation=observation
            else:
                self.assertTrue(committed)
                self.assertEqual(observed[1:4],(0,None,None))
                self.assertEqual(observed[5:],(1,1))
                self.assertEqual(observed[0],initial[0]);self.assertEqual(observed[4],initial[4])
                self.contrast_observation=dict(observation,target=True)
                self.fail("CONTRAST_TARGET:"+MARKERS["G3"])

        def test_m1_clean(self): self._m1()
        def test_m1_altered(self): self._m1()
        def test_m2_clean(self): self._m2()
        def test_m2_altered(self): self._m2()
        def test_m3_clean(self): self._m3()
        def test_m3_altered(self): self._m3()
        def test_m4_clean(self): self._m4()
        def test_m4_altered(self): self._m4()
        def test_m6_clean(self): self._m6()
        def test_m6_altered(self): self._m6()
        def test_m7_clean(self): self._m7()
        def test_m7_altered(self): self._m7()
        def test_g3_clean(self): self._g3()
        def test_g3_common_fault(self): self._g3()
        def test_g3_comparator(self): self._g3()
    return FiniteStoreContrasts
