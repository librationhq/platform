"""Concrete fictional source/clock and lifecycle adapters.

All database and owner calls are deferred to a separately authorized native run.
The fixture is not a real retention policy or a deployment restore adapter.
"""
from __future__ import annotations
import hashlib
import json
import os
import stat
from dataclasses import replace
from pathlib import Path
from uuid import uuid4
from .contracts import ApparatusFailure, FICTIONAL_POLICY
from .native_records import encoded, fixed_file, now

CLOCK_QUERY = (
    "SELECT c.expires_at,clock_timestamp(),c.policy_ref "
    "FROM spine.member_web_attempts a JOIN spine.retention_clocks c "
    "ON c.tenant_id=a.tenant_id AND c.clock_id=a.issued_clock_id "
    "WHERE a.tenant_id=%s AND a.attempt_id=%s"
)

class PolicyOwners:
    def __init__(self, api, tenant, profile, admin):
        self.api, self.tenant, self.profile, self.admin = api, tenant, profile, admin
        self.certified_generations = set()
        self.closed_sources = set()
        self.source_policy = "fictional-fd1c-source-v2"
        self.source_version = "1"

    def source(self, cur, tenant, report, overflow):
        if str(tenant) != self.tenant or (report is None) == (overflow is None):
            raise self.api.Unavailable()
        if report is not None:
            cur.execute("SELECT report_id FROM spine.reports WHERE tenant_id=%s AND report_id=%s",
                        (tenant, report))
        else:
            cur.execute("SELECT overflow_id FROM spine.intake_overflow WHERE tenant_id=%s AND overflow_id=%s",
                        (tenant, overflow))
        if cur.fetchone() is None:
            raise self.api.Unavailable()
        clock = str(uuid4())
        # A proposed fictional SOURCE purpose, not a session/burst timer and
        # never a selected real-campus duration.
        cur.execute(
            "INSERT INTO spine.retention_clocks "
            "(tenant_id,clock_id,subject_ref,data_class,policy_ref,expires_at) "
            "VALUES (%s,%s,%s,'fd1c-fictional-source',%s,"
            "clock_timestamp()+(%s * interval '1 second'))",
            (tenant, clock, str(report or overflow), self.source_policy,
             FICTIONAL_POLICY["metadata_seconds"]))
        return self.api.SourceAssociation(self.source_policy, self.source_version, clock)

    def read(self, cur, row, current_generation):
        generation = str(row["generation_id"])
        if generation != current_generation and generation not in self.certified_generations:
            raise self.api.Unavailable()
        if row["state"] != "COMMITTED":
            raise self.api.Unavailable()
        visible = True
        if row["current_report_id"]:
            cur.execute("SELECT shield_level,content_text FROM spine.reports "
                        "WHERE tenant_id=%s AND report_id=%s",
                        (self.tenant, row["current_report_id"]))
            report = cur.fetchone()
            visible = report is not None and report[0] == "default" and bool(report[1])
        if str(row["source_clock_id"]) in self.closed_sources:
            visible = False
        return self.api.ReadScope(self.tenant, str(row["attempt_id"]), generation,
            row["metadata_policy_ref"], row["metadata_policy_version"], True, visible)

    def cleanup(self, cur, profile):
        cur.execute("SELECT current_user,has_table_privilege(current_user,"
                    "'spine.member_web_attempts','DELETE')")
        result = cur.fetchone()
        return result is not None and result[0] == "spine_member_web_cleanup" and result[1] is True

    def ready(self, cur, tenant):
        # Version readiness includes actual installed schema, not a boolean
        # supplied by the constructor. Worker source identity is independently
        # pinned by the operation admission before this owner can be bound.
        cur.execute("SELECT relrowsecurity,relforcerowsecurity FROM pg_class "
                    "WHERE oid='spine.member_web_attempts'::regclass")
        table = cur.fetchone()
        cur.execute("SELECT count(*) FROM pg_attribute "
                    "WHERE attrelid='spine.member_web_attempts'::regclass "
                    "AND attname IN ('protocol_version','binding_version','state',"
                    "'origin_overflow_id','current_report_id') AND NOT attisdropped")
        columns = cur.fetchone()
        return tenant == self.tenant and table == (True, True) and columns == (5,)

class Lifecycle:
    def __init__(self, fixture, api, authority, owners, cleanup, envelope,
                 server, database_image):
        self.f, self.api, self.authority, self.owners = fixture, api, authority, owners
        self.cleanup_connection, self.envelope = cleanup, envelope
        self.server, self.database_image = server, database_image
        self.snapshot_token = None
        self.saved_profile = owners.profile

    def _start(self):
        if getattr(self.f.runtime,"process_transfer",False):
            raise ApparatusFailure("parent lifecycle is unbound after actual process transfer")
        return len(self.f.records.events), []

    def _step(self, steps, phase, connection=None, **values):
        index = connection.last_event if connection is not None else values.pop("event_index")
        steps.append({"phase": phase, **values, "absolute_native_record_index": index})

    def _receipt(self, name, start, steps):
        return self.f.records.receipt(name, start, steps, self.f.owner.info.backend_pid)

    def _row(self, attempt):
        cur = self.f.owner.execute("SELECT * FROM spine.member_web_attempts "
            "WHERE tenant_id=%s AND attempt_id=%s FOR UPDATE", (self.f.tenant_id, attempt))
        fact = cur.fetchone()
        if fact is None:
            raise ApparatusFailure("lifecycle exact existing row absent")
        return dict(zip((c.name for c in cur.description), fact))

    def expire_unswept(self, attempt):
        start, steps = self._start()
        with self.f.owner.transaction():
            row = self._row(attempt)
            self.f.owner.execute("UPDATE spine.retention_clocks SET expires_at=clock_timestamp()-interval '1 second' "
                "WHERE tenant_id=%s AND clock_id=%s RETURNING expires_at,clock_timestamp()",
                (self.f.tenant_id, row["issued_clock_id"]))
            expired = self.f.owner.execute(CLOCK_QUERY, (self.f.tenant_id, attempt)).fetchone()
            if not expired or not expired[0] <= expired[1]:
                raise ApparatusFailure("actual expiration setup not earned")
            self._step(steps, "expired-unswept", self.f.owner,
                       deadline=expired[0].isoformat(), observed_clock=expired[1].isoformat())
        return self._receipt("expire_unswept", start, steps)

    def erase(self, attempt, *, source):
        start, steps = self._start()
        with self.f.owner.transaction():
            row = self._row(attempt)
            if source:
                report = row["current_report_id"]
                if not report:
                    raise ApparatusFailure("source erasure needs actual admitted report")
                native = self.f.owner.execute("SELECT card_id,reporter_ref FROM spine.reports "
                    "WHERE tenant_id=%s AND report_id=%s", (self.f.tenant_id, report)).fetchone()
                if native is None or native[0] is None:
                    raise ApparatusFailure("actual report/card association absent")
                # The admitted scrub's exact anonymous sentinel matches a NULL
                # reporter; never manufacture or rewrite report person fields.
                person="anonymous" if native[1] is None else native[1]
                dek,salt=self.envelope.ensure_envelope(self.f.owner,
                    tenant_id=self.f.tenant_id,person_ref=person,
                    data_class="report_content",card_id=str(native[0]))
                registry=self.f.owner.execute(
                    "SELECT dek_id,wrapped_dek,salt_commitment FROM spine.dek_registry "
                    "WHERE tenant_id=%s AND person_ref=%s AND card_id=%s "
                    "AND data_class='report_content' AND shredded_at IS NULL FOR UPDATE",
                    (self.f.tenant_id,person,native[0])).fetchall()
                if (len(registry)!=1 or str(registry[0][0])!=dek
                        or bytes(registry[0][1])!=salt
                        or bytes(registry[0][2])!=hashlib.sha256(salt).digest()):
                    raise ApparatusFailure("native report-content envelope/commitment join differs")
                self._step(steps,"actual-report-content-envelope",self.f.owner,
                    report_id=str(report),card_id=str(native[0]),dek_id=dek,
                    person_binding="anonymous-sentinel" if native[1] is None else "actual-reporter",
                    wrap_mode="dev-identity-not-KMS")
                self.envelope.shred_envelope(self.f.owner,tenant_id=self.f.tenant_id,dek_id=dek)
                with self.f.owner.cursor() as cur:
                    self.api.close_source_mapping(cur,tenant_id=self.f.tenant_id,report_id=report)
                destroyed=self.f.owner.execute(
                    "SELECT wrapped_dek,shredded_at FROM spine.dek_registry "
                    "WHERE tenant_id=%s AND dek_id=%s",(self.f.tenant_id,dek)).fetchone()
                if destroyed is None or bytes(destroyed[0])!=b"" or destroyed[1] is None:
                    raise ApparatusFailure("native salt/key-material destruction not earned")
                self._step(steps,"actual-envelope-destroyed",self.f.owner,dek_id=dek)
                self._step(steps, "source-scrub-and-close", self.f.owner, report_id=str(report))
                actual = self.f.owner.execute("SELECT content_text FROM spine.reports "
                    "WHERE tenant_id=%s AND report_id=%s", (self.f.tenant_id, report)).fetchone()
                if actual != ("",):
                    raise ApparatusFailure("actual source content scrub not earned")
                self._step(steps, "report-row-preserved-content-empty", self.f.owner)
            else:
                self.f.owner.execute("DELETE FROM spine.member_web_attempts "
                    "WHERE tenant_id=%s AND attempt_id=%s", (self.f.tenant_id, attempt))
                if self.f.owner.last_event is None:
                    raise ApparatusFailure("actual metadata deletion absent")
                self._step(steps, "metadata-erased", self.f.owner)
        if source:
            self.owners.closed_sources.add(str(row["source_clock_id"]))
        return self._receipt("erase", start, steps)

    def _policy(self, operation, sql, params):
        start, steps = self._start()
        with self.f.owner.transaction():
            self.f.owner.execute(sql, params)
            self._step(steps, operation, self.f.owner)
        return self._receipt(operation, start, steps)

    def pause(self):
        return self._policy("pause", "UPDATE spine.retention_clocks SET state='paused' "
            "WHERE tenant_id=%s AND clock_id IN (%s,%s)",
            (self.f.tenant_id, self.saved_profile.issued_clock_id, self.saved_profile.metadata_clock_id))

    def resume(self):
        return self._policy("resume", "UPDATE spine.retention_clocks SET state='running' "
            "WHERE tenant_id=%s AND clock_id IN (%s,%s)",
            (self.f.tenant_id, self.saved_profile.issued_clock_id, self.saved_profile.metadata_clock_id))

    def close_policy(self):
        start, steps = self._start()
        self.authority.rollback_and_wait()
        index = self.f.records.actual("Authority.rollback_and_wait", {},
                                     {"completed": True, "serving_generation": self.f.generation()})
        self._step(steps, "admission-closed-inflight-finished", event_index=index)
        return self._receipt("close_policy", start, steps)

    def unset_policy(self):
        start, steps = self._start()
        self.authority.stop_and_wait()
        # Explicit missing-configuration fixture fault after real quiescence;
        # this is not a deployment way to reseat policy.
        self.authority._profile = None
        index = self.f.records.actual("qualified-missing-profile-cut", {},
                                     {"profile_present": self.authority._profile is not None})
        self._step(steps, "profile-unavailable", event_index=index)
        return self._receipt("unset_policy", start, steps)

    def sweep(self):
        start, steps = self._start()
        self.authority.cleanup(self.cleanup_connection)
        self._step(steps, "actual-cleanup-owner", self.cleanup_connection)
        return self._receipt("sweep", start, steps)

    def protected_lane_and_quiet_cleanup(self):
        # This exercises the actual scheduler entry without any member traffic.
        receipt = self.sweep()
        return replace(receipt, operation="protected_lane_and_quiet_cleanup",
                       actual_pin=self._rename_record(receipt, "protected_lane_and_quiet_cleanup"))

    def _rename_record(self, receipt, operation):
        payload = json.loads(receipt.actual_pin.path.read_bytes())
        payload["record"]["operation"] = operation
        return fixed_file(self.f.records.home / ("renamed-" + uuid4().hex + ".json"), encoded(payload))

    def fill_admission_window(self):
        start, steps = self._start()
        for number in range(self.f.damper.ADMISSION["unverified_per_window"]):
            out = self.f.damper.submit_report(self.f.drainer, tenant_id=self.f.tenant_id,
                source_channel="member_web", reporter_ref=None, verification_tier="unverified",
                content_text="Fictional window sample at example.edu number %03d." % number,
                provenance={"source": "member_web", "chain": ["member_web"]})
            if out.get("status") != "admitted":
                raise ApparatusFailure("real admission window setup failed")
            self._step(steps, "real-producer-window-entry", self.f.drainer, report_id=out["report_id"])
        landed, _ = self.f.damper.window_counts(self.f.drainer, tenant_id=self.f.tenant_id,
                                               source_channel="member_web")
        if landed != self.f.damper.ADMISSION["unverified_per_window"]:
            raise ApparatusFailure("actual window capacity not earned")
        self._step(steps, "actual-window-count", self.f.drainer, landed=landed)
        return self._receipt("fill_admission_window", start, steps)

    def age_admission_window(self):
        return self._policy("age_admission_window", "UPDATE spine.reports SET received_at="
            "clock_timestamp()-(%s * interval '1 second') WHERE tenant_id=%s",
            (self.f.damper.ADMISSION["window_seconds"] + 1, self.f.tenant_id))

    def snapshot(self):
        start, steps = self._start()
        self.server.quiesce_workers()
        # Preserve the current generation. The actual owner Condition prevents
        # new participation while the native image is captured, after all known
        # actors join. No occupied generation is rebound or silently reset.
        with self.authority._condition:
            if self.authority._active or self.authority._drain_cuts:
                raise ApparatusFailure("snapshot owner is not quiescent")
            self.snapshot_token, native_event = self.database_image.capture(self.f.records)
            self._step(steps, "actual-owned-database-image", event_index=native_event,
                       image_pin=self.snapshot_token)
        return self._receipt("snapshot", start, steps)

    def restore_under_new_generation(self):
        if self.snapshot_token is None:
            raise ApparatusFailure("actual pre-erasure database image absent")
        start, steps = self._start()
        self.server.quiesce_workers()
        self.authority.stop_and_wait()
        event = self.f.records.actual("owned-quiescence-complete", {}, {"joined_workers": self.server.joined_workers()})
        self._step(steps, "quiesced", event_index=event)
        self._step(steps, "inflight-zero", event_index=event)
        old = self.f.generation()
        new = str(uuid4())
        self.f.write_generation(new)
        if old == new:
            raise ApparatusFailure("outside-store generation did not change")
        event = self.f.records.actual("outside-store-generation", {"prior": old}, {"current": new})
        self._step(steps, "generation-advanced", event_index=event)
        event = self.database_image.restore(self.snapshot_token, self.f.records)
        self._step(steps, "restore-complete", event_index=event)
        self.f.rebind(new)
        self.server.resume_workers()
        event = self.f.records.actual("serving-resumed", {}, {"generation": self.f.generation()})
        self._step(steps, "serving-resumed", event_index=event)
        return self._receipt("restore_under_new_generation", start, steps)

    def restart(self):
        start, steps = self._start()
        original = self.f.generation()
        event = self.server.restart_same_source_and_generation(self.f.records)
        if self.f.generation() != original:
            raise ApparatusFailure("ordinary restart changed generation")
        self._step(steps, "actual-server-restarted", event_index=event, generation=original)
        return self._receipt("restart", start, steps)

    def rotate_key(self, *, revoke_old):
        start, steps = self._start()
        old = self.authority._key_id
        new = "fictional-" + uuid4().hex
        key = os.urandom(32)
        if revoke_old:
            self.authority.stop_and_wait()
            self.authority.retire_key(old)
            generation = str(uuid4())
            self.f.write_generation(generation)
            self.f.rebind(generation, key_id=new, signing_key=key)
        else:
            self.authority.rotate_key(key_id=new, signing_key=key)
        self.f.signing_keys[new] = key
        index = self.f.records.actual("Authority.key-lifecycle", {"revoke_old": revoke_old},
                                     {"old_key_retained": old in self.authority._keys,
                                      "new_key_id": self.authority._key_id})
        self._step(steps, "actual-key-owner", event_index=index)
        return self._receipt("rotate_key", start, steps)

    def certify_old_generation_read_only(self):
        start, steps = self._start()
        generations = self.f.owner.execute("SELECT DISTINCT generation_id FROM spine.member_web_attempts "
            "WHERE tenant_id=%s AND state='COMMITTED'", (self.f.tenant_id,)).fetchall()
        self.owners.certified_generations.update(str(row[0]) for row in generations)
        self._step(steps, "explicit-fictional-minimum-read-certification", self.f.owner,
                   generations=[str(row[0]) for row in generations])
        return self._receipt("certify_old_generation_read_only", start, steps)

    def shield_current_report(self, report):
        return self._policy("shield_current_report", "UPDATE spine.reports SET shield_level='elevated' "
            "WHERE tenant_id=%s AND report_id=%s", (self.f.tenant_id, report))

    def replace_issued_nonce(self, attempt):
        # Actual immutability trigger must refuse a manufactured replacement.
        # The caller must capture that native failure; it cannot claim lawful
        # nonce replacement from a disabled trigger or forged signed context.
        raise ApparatusFailure("nonce replacement is not a lawful product lifecycle; use an authentic stale challenge control")

    def activate_conservative_posture(self):
        # No admitted real posture owner exists at this stage.
        raise ApparatusFailure("actual governed conservative-posture adapter is unbound")
