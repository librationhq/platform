"""Native setup-rollback controls; no product behavioral pass is inferred."""
from .test_fd1c_native import NativeCase

class SetupCustody(NativeCase):
    def test_lineage_ddl_setup_failure_rolls_back_exact_bundle(self):
        for f in self.schedules("future",("check","foreign-key","transaction-exit","affected-row")):
            old=f.owner.before_execute
            reached=False
            def setup_fault(sql,params):
                nonlocal reached
                if old is not None:
                    old(sql,params)
                text=str(sql)
                target=(text.startswith("CREATE TRIGGER ") if f.schedule=="affected-row"
                        else text.startswith("ALTER TABLE spine.member_web_attempts ADD CONSTRAINT "))
                if target and not reached:
                    reached=True
                    # Genuine server-side SQLSTATE22012 within the real setup
                    # transaction, not a fabricated driver error.
                    f.owner.before_execute=old
                    f.owner.execute("SELECT 1/0")
            f.owner.before_execute=setup_fault
            try:
                with f.faults.real_lineage_fault(f.schedule):
                    self.fail("failed native setup improperly reached product yield")
            except f.driver.Error as primary:
                self.need(primary.sqlstate=="22012","native setup primary SQLSTATE replaced")
                self.need(not hasattr(primary,"witness_cleanup_error"),
                          "native partial setup retirement was not earned")
            finally:
                f.owner.before_execute=old
            self.need(reached,"actual selected setup statement never reached")
            custody=f.faults.pending_lineages[-1]
            self.need(custody.retired and not any(custody.catalog().values()),
                      "atomic setup rollback left objects or unresolved native custody")
            self.need(f.owner.info.transaction_status.name=="IDLE" and
                      not f.live_workers() and not f.runtime.quarantined,
                      "native setup failure left live/uncertain ownership")
            self.observed("lineage-native-setup-rollback",kind=f.schedule,
                          original_sqlstate="22012",object_name=custody.name)
