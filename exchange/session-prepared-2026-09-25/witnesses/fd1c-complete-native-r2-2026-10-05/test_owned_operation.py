"""Independent F2 participation and true outer-exit discrimination, all UNRUN."""
from __future__ import annotations
import threading
from uuid import uuid4
from .contracts import ApparatusFailure, WAIT, JOIN
from .test_fd1c_native import NativeCase, STORY

BARRIER_SCHEDULES = tuple(
    phase + "-" + caller + "-" + state + "-" + transition
    for phase in ("pre-helper","delete","transaction-exit")
    for caller in ("standalone","legacy-opportunistic")
    for state in (("open","closed") if phase != "transaction-exit" else ("open",))
    for transition in ("stop","rollback")
)

class OwnedOperationBarrier(NativeCase):
    """This does not accept the product or manufacture a quiescence receipt."""
    def owned_worker(self, f, operation):
        self._worker_fixture=f
        return self.worker(operation)

    def closed_mapping(self, f, attempt):
        row=self.row(f,attempt)
        if row["state"]!="COMMITTED" or row["origin_overflow_id"] is None:
            raise ApparatusFailure("CLOSED barrier setup needs genuine mapped queued row")
        with f.owner.transaction():
            f.api.close_source_mapping(f.owner.cursor(),tenant_id=f.tenant_id,
                                       overflow_id=row["origin_overflow_id"])
        self.need(self.row(f,attempt)["state"]=="CLOSED","actual mapping did not close")

    def ordinary_actor(self, f, caller):
        if caller=="standalone":
            return self.drain(f)
        # The existing legacy producer, including its opportunistic drain, owns
        # one actual outer context. No replacement producer or fabricated queue.
        return f.damper.submit_report(f.drainer,tenant_id=f.tenant_id,
            source_channel="member_web",reporter_ref=None,verification_tier="unverified",
            content_text="Fictional separate legacy caller at example.edu.",
            provenance={"source":"member_web","chain":["member_web"]})

    def test_owned_operation_stop_rollback_bind_and_closed_windows(self):
        for f in self.schedules("future",BARRIER_SCHEDULES):
            phase,caller,state,transition=self.decode(f.schedule)
            attempt=self.queued(f)
            if state=="closed":
                self.closed_mapping(f,attempt)
            generation=self.actual_generation(f)
            authority=f.authority
            self.need(authority is f.context.authority and authority is f.api.AUTHORITY,
                      "normal web and ordinary workers use different Authority owners")
            finished=threading.Event()
            def transition_call():
                try:
                    if transition=="stop":
                        authority.stop_and_wait()
                    else:
                        authority.rollback_and_wait()
                finally:
                    finished.set()
            with f.faults.drain_barrier(phase) as cut:
                worker,box=self.owned_worker(f,lambda:self.ordinary_actor(f,caller))
                reached=cut.wait(WAIT)
                self.need(reached["attempt_id"]==attempt["id"],"barrier targets another attempt")
                self.need(reached["backend_pid"]==f.drainer.info.backend_pid,
                          "barrier does not belong to actual ordinary driver")
                if phase=="transaction-exit":
                    self.need(reached["actual_backend_query"].lstrip().upper().startswith("COMMIT"),
                              "deferred barrier is not actual outer transaction exit")
                stopper,stopbox=self.owned_worker(f,transition_call)
                def counted_cut():
                    with authority._condition:
                        return authority._drain_cuts>0 and authority._active>0
                self.eventually(counted_cut)
                self.need(not finished.is_set(),"owner stop/rollback completed while actual operation is live")
                self.need(self.actual_generation(f)==generation,"generation advanced during live drain")
                proposed=str(uuid4())
                try:
                    authority.bind(profile=f.owners.profile,generation=proposed,
                        key_id=authority._key_id,signing_key=f.signing_keys[authority._key_id],
                        source_owner=f.owners.source,read_owner=f.owners.read,
                        cleanup_owner=f.owners.cleanup,worker_ready=f.owners.ready)
                except f.api.Unavailable:
                    pass
                else:
                    self.fail("owner rebound while a pre-helper/commit operation remained live")
                self.need(authority._generation==generation,"failed bind changed actual owner generation")
                cut.release()
                actual=self.finish(worker,box)
                self.finish(stopper,stopbox)
                self.need(finished.is_set(),"owner transition failed to complete after actual exit")
                with authority._condition:
                    self.need(authority._active==0 and authority._drain_cuts==0,
                              "actual owned operation/cut counters did not retire")
                    self.need(authority._admitting is False,"transition reopened web admission")
                    self.need(authority._drains_open==(transition=="rollback"),
                              "rollback/stop drain admission differs from current interface")
                receipt=self.control_receipt(cut.receipt(),"drain-barrier-"+phase)
                self.observed("owned-operation-complete",actual=actual,cut=receipt,
                              prior_generation=generation,transition=transition,state=state,caller=caller)
            if state=="closed":
                self.need(self.row(f,attempt)["state"]=="CLOSED","ordinary drain reopened closed mapping")
                self.unavailable(f,attempt,self.http(f,"GET",attempt["receipt"],cookie=attempt["cookie"]))
            # A stopped generation cannot silently resume ordinary workers.
            if transition=="stop":
                before=len(f.records.events)
                try:
                    self.drain(f)
                except f.api.Unavailable:
                    pass
                else:
                    self.fail("stopped owner admitted an ordinary drain")
                self.need(len(f.records.events)==before,"stopped entry touched native database")
            authority.stop_and_wait()
            next_generation=str(uuid4())
            f.write_generation(next_generation)
            f.rebind(next_generation)
            self.need(self.actual_generation(f)==next_generation and next_generation!=generation,
                      "quiescent explicit generation advance was not earned")
            positive=self.issue(f)
            self.need(self.row(f,positive)["state"]=="ISSUED",
                      "current generation issuance failed after honest restored binding")

    @staticmethod
    def decode(name):
        # Schedule names are fixed; avoid ambiguity from hyphenated phase/caller.
        for phase in ("pre-helper","delete","transaction-exit"):
            for caller in ("standalone","legacy-opportunistic"):
                for state in ("open","closed"):
                    for transition in ("stop","rollback"):
                        if name==phase+"-"+caller+"-"+state+"-"+transition:
                            return phase,caller,state,transition
        raise ApparatusFailure("unqualified owned-operation schedule")

    def test_concurrent_rollback_cuts_and_stop_dominance(self):
        for f in self.schedules("future",("rollback-overlap","rollback-stop-overlap")):
            attempt=self.queued(f)
            authority=f.authority
            prior=self.actual_generation(f)
            with f.faults.drain_barrier("pre-helper") as cut:
                worker,box=self.owned_worker(f,lambda:self.drain(f))
                reached=cut.wait(WAIT)
                self.need(reached["attempt_id"]==attempt["id"],"overlap cut targeted another mapping")
                rollbacks=[self.owned_worker(f,authority.rollback_and_wait) for _ in range(2)]
                def two_cuts():
                    with authority._condition:
                        return authority._drain_cuts==2 and authority._active>0
                self.eventually(two_cuts)
                stopper=None
                if f.schedule=="rollback-stop-overlap":
                    stopper=self.owned_worker(f,authority.stop_and_wait)
                    def stopped_cut():
                        with authority._condition:
                            return authority._drain_cuts==3 and authority._drain_stopped is True
                    self.eventually(stopped_cut)
                self.need(all(thread.is_alive() for thread,_ in rollbacks),
                          "one concurrent rollback retired while the actual drain remained live")
                self.need(self.actual_generation(f)==prior,"overlapping cuts changed generation")
                cut.release()
                self.finish(worker,box)
                for thread,result in rollbacks:
                    self.finish(thread,result)
                if stopper is not None:
                    self.finish(*stopper)
                with authority._condition:
                    self.need(authority._active==0 and authority._drain_cuts==0,
                              "concurrent owner cuts did not finish")
                    self.need(authority._admitting is False,"rollback overlap reopened web admission")
                    self.need(authority._drains_open==(stopper is None),
                              "completed rollback cuts overrode permanent stop")
                    self.need(authority._drain_stopped==(stopper is not None),
                              "owner stop dominance was lost")
                self.control_receipt(cut.receipt(),"drain-barrier-pre-helper")
            if stopper is None:
                # Genuine no-work SQL drain proves legacy/recovery admission was
                # reopened only after every cut and active transaction finished.
                before=len(f.records.events)
                self.need(self.drain(f)==[],"empty ordinary drain invented work after rollback")
                self.need(len(f.records.events)>before,"rollback positive had no native SQL")
            else:
                before=len(f.records.events)
                try:
                    self.drain(f)
                except f.api.Unavailable:
                    pass
                else:
                    self.fail("rollback completion reopened a permanently stopped owner")
                self.need(len(f.records.events)==before,"stopped concurrent cut touched native SQL")
