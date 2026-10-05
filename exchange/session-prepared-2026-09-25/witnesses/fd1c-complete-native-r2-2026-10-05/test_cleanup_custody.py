"""Native custody controls; setup/capture faults are apparatus observations, not product red."""
from .contracts import ApparatusFailure
from .native_records import Records
from .test_fd1c_native import NativeCase

class CleanupCustody(NativeCase):
    def test_partial_barrier_setup_rollback_and_owned_retirement(self):
        for f in self.schedules("future", ("delete", "transaction-exit")):
            old = f.owner.before_execute
            entered = False
            def fail_trigger_setup(sql, params):
                nonlocal entered
                if old is not None:
                    old(sql, params)
                if not entered and str(sql).startswith(("CREATE TRIGGER ", "CREATE CONSTRAINT TRIGGER ")):
                    entered = True
                    # Genuine native SQLSTATE22012 after real function creation.
                    # This is a setup fault, never a product discriminator.
                    f.owner.before_execute = old
                    f.owner.execute("SELECT 1/0")
            f.owner.before_execute = fail_trigger_setup
            try:
                with f.faults.drain_barrier(f.schedule):
                    self.fail("native setup fault did not stop before yield")
            except f.driver.Error as error:
                self.need(error.sqlstate == "22012", "setup fault lost original native SQLSTATE")
                self.need(not hasattr(error, "witness_cleanup_error"), "partial setup retirement failed")
            finally:
                f.owner.before_execute = old
            self.need(entered, "real trigger setup cut was not reached")
            custody = f.faults.pending_barriers[-1]
            self.need(custody.retired and custody.lock_released, "partial barrier ledger not retired")
            functions, triggers = custody.catalog()
            self.need(not functions and not triggers, "setup rollback/retirement left native objects")
            self.need(f.owner.info.transaction_status.name == "IDLE", "native owner setup transaction live")
            self.need(not f.runtime.quarantined, "partial setup entered quarantine")
            self.observed("native-partial-setup-retired", phase=f.schedule,
                          name=custody.name, blocker_pid=custody.blocker_pid,
                          original_sqlstate="22012", native_steps=f.records.events)

    def test_exclusive_error_capture_collision_preserves_native_error(self):
        for f in self.schedules("future"):
            # Native SQL provides the primary object. A separate capture owner
            # with sequence0 deliberately collides with already-retained native-000000.
            try:
                f.owner.execute("SELECT 1/0")
            except f.driver.Error as error:
                primary = error
                self.need(error.sqlstate == "22012", "native primary error differs")
            else:
                self.fail("native division by zero unexpectedly succeeded")
            collision = Records(f.records.home, f.records.source_pins)
            self.need(collision.error("custody-collision-control", {}, primary) is None,
                      "occupied exclusive capture was adopted")
            self.need(len(collision.capture_failures) == 1 and
                      collision.capture_failures[0][0] is primary and
                      isinstance(primary.witness_capture_error, FileExistsError),
                      "actual exclusive capture failure replaced/lost primary")
            try:
                collision.receipt("forbidden-incomplete-custody", 0, [])
            except ApparatusFailure:
                pass
            else:
                self.fail("failed capture earned a complete control receipt")
            self.observed("actual-capture-collision-retained", primary_sqlstate=primary.sqlstate,
                          secondary_type=type(primary.witness_capture_error).__name__)
