from overlay import HERE, ROOT, install as predecessor

def install():
    sources = predecessor()
    names = [
        'packages/spine/criteria/people.py', 'packages/spine/notify/confession.py',
        'packages/spine/notify/compose.py', 'packages/spine/notify/send.py',
        'packages/spine/correction_origin.py',
        'packages/spine/tests/test_correction_origin.py',
        'packages/spine/tests/test_c1c_uuid_identity.py', 'db/migrations/0127_correction_snapshot_origin.sql',
    ]
    sources.update({name: HERE/'files'/name for name in names})
    from packages.spine.tests import db_util
    db_util.MIGRATIONS.append(sources[names[-1]])
    return sources
