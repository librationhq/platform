"""UNRUN creation-custody predicate controls, using the real retirement guard.
Fictional states distinguish source predicates only, never native/container ownership.
Future runtime/import qualification is separate; this file launches no native command.
"""
import unittest
from types import SimpleNamespace
from act0_capability import Owner, CapabilityRefused

class CreationAcknowledgement(unittest.TestCase):
    def owner(self, state, containers, command=None):
        o=object.__new__(Owner)
        o.creation=state;o.containers=containers;o.creation_command=command
        o.commands=[]if command is None else [command]
        return o

    def state(self, **changes):
        value=dict(attempted=False,native_entered=False,acknowledged=False,native_id=None)
        value.update(changes);return value

    def test_pre_entry_is_distinct_from_unknown_native_creation(self):
        untouched=self.owner(self.state(),[])
        self.assertEqual(untouched.ensure_creation_identity(),'NO_CREATE_ATTEMPT')
        before=self.owner(self.state(attempted=True),[],SimpleNamespace(acquisition_entered=False,proc=None))
        self.assertEqual(before.ensure_creation_identity(),'PRE_NATIVE_FAILURE')
        # A terminal client process is insufficient when no full native CID was retained.
        terminal=SimpleNamespace(acquisition_entered=True,proc=object(),event={'returncode':0})
        after=self.owner(self.state(attempted=True,native_entered=True),[],terminal)
        with self.assertRaisesRegex(CapabilityRefused,'^CREATION_ACK_UNCERTAIN$'):
            after.ensure_creation_identity()
        self.assertIs(after.creation_command,terminal)
        self.assertEqual(after.containers,[])

    def test_only_full_recorded_ack_with_original_command_can_close(self):
        cid='a'*64
        command=SimpleNamespace(is_creation=True,acquisition_entered=True,proc=object(),event={'returncode':0})
        o=self.owner(self.state(attempted=True,native_entered=True,acknowledged=True,native_id=cid),[cid],command)
        self.assertEqual(o.ensure_creation_identity(),'ACKNOWLEDGED_ID')
        original=dict(o.creation)
        for bad in (None,'a'*63,'a'*65,'A'*64):
            with self.subTest(native_id=bad):
                o.creation=dict(original,native_id=bad)
                with self.assertRaisesRegex(CapabilityRefused,'^CREATION_ACK_UNCERTAIN$'):o.ensure_creation_identity()
                o.creation=dict(original)
                self.assertEqual(o.ensure_creation_identity(),'ACKNOWLEDGED_ID')
        o.containers=[]
        with self.assertRaisesRegex(CapabilityRefused,'^CREATION_ACK_UNCERTAIN$'):o.ensure_creation_identity()
        o.containers=[cid];o.commands=[]
        with self.assertRaisesRegex(CapabilityRefused,'^CREATION_ACK_UNCERTAIN$'):o.ensure_creation_identity()
        o.commands=[command];command.event=None
        with self.assertRaisesRegex(CapabilityRefused,'^CREATION_ACK_UNCERTAIN$'):o.ensure_creation_identity()
        command.event={'returncode':0}
        self.assertEqual(o.ensure_creation_identity(),'ACKNOWLEDGED_ID')

    def test_pre_entry_cannot_hide_an_actual_acquired_command(self):
        command=SimpleNamespace(acquisition_entered=True,proc=object())
        o=self.owner(self.state(attempted=True),[],command)
        with self.assertRaisesRegex(CapabilityRefused,'^CREATION_STATE_INVALID$'):o.ensure_creation_identity()
