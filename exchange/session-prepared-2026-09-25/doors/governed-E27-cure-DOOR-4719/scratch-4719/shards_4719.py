import json, sys
sys.path.insert(0, sys.argv[1])
import evals.statespec_shards as s
shards = s.partition(s.discover(), 6)
print(json.dumps({'root': str(s.ROOT), 'modules': sum(map(len, shards)),
                  'races_shard': [i + 1 for i, sh in enumerate(shards) if 'test_governed_handoff_races' in sh],
                  'gh_shard': [i + 1 for i, sh in enumerate(shards) if 'test_governed_handoff' in sh],
                  'races_heavy': 'test_governed_handoff_races' in s.HEAVY,
                  'shards': shards}))
