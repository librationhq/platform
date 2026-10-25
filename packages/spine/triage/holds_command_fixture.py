"""Explicit durable public synthetic Holds installation wrappers; UNRUN.

The same existing journal/PG/retained protocol owns BOTH closed purposes.
Startup only opens existing stores; this module is never called by startup.
"""
from packages.spine.triage import commands as tc
from packages.spine.triage import command_installation_fixture as installation
from packages.spine.triage.holds_commands import PURPOSE,OwnedHoldsService

def genesis_fictional_holds(conn,*,declaration,key_path,retained_path,budget=None):
    if declaration.holds_initial_key_id is None:raise tc.ServiceUnavailable()
    return installation.genesis(conn,declaration=declaration,key_path=key_path,
                                retained_path=retained_path,budget=budget)

def install_or_reopen_fictional_holds(conn,*,runtime,synthetic_installation=None):
    """Compatibility binding only: never create/alter keys under a running API.

    v2 stores must already exist from the explicit offline genesis ceremony.
    A caller-supplied old ephemeral inventory is refused, not migrated/inferred.
    """
    if synthetic_installation is not None or runtime.holds_service is None:raise tc.ServiceUnavailable()
    return runtime.holds_service

def rotate_or_retire_fictional_holds_key(conn,*,service,new_key_id=None,synthetic_bytes=None,retire_key_id=None):
    if not isinstance(service,OwnedHoldsService):raise tc.ServiceUnavailable()
    identity=new_key_id if new_key_id is not None else retire_key_id
    if type(identity) is not str or not identity.startswith('TEST_ONLY_HOLDS_BINDING_'):raise tc.ServiceUnavailable()
    with service.runtime.operation():
        return service.runtime.installation.rotate_or_retire(conn,
            tenant_id=service.runtime.installation.declaration.tenant_id,
            new_key_id=new_key_id,synthetic_bytes=synthetic_bytes,retire_key_id=retire_key_id,
            retained=service.retained,budget=tc.Budget.start())
