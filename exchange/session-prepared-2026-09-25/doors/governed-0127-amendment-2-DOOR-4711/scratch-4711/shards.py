"""door 4711: the runner's own partition, imported read-only from the tree named in argv[1]."""
import json, os, sys
sys.path.insert(0, os.path.join(sys.argv[1], 'evals'))
import statespec_shards as s
mods = s.discover()
shards = s.partition(mods, 6)
want = ['test_governed_handoff_races', 'test_governed_handoff', 'test_migrations', 'test_archmap',
        'test_tenant_coherence', 'test_suite_integrity', 'test_tenancy_guard', 'test_paging',
        'test_overlay_release', 'test_journey_1_member_reports', 'test_living_loop']
print('ROOT', s.ROOT, 'modules', len(mods), 'HEAVY', sorted(s.HEAVY))
print(json.dumps({m: next(i + 1 for i, sh in enumerate(shards) if m in sh) for m in want}))
print('sizes', [len(x) for x in shards])
for i, sh in enumerate(shards):
    print('shard', i + 1, sh)
