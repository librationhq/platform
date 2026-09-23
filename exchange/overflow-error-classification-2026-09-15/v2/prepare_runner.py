"""Adapt the established maker harness without executing any peer probes."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
source = (HERE.parent / 'run_env.py').read_text()
source = source.replace("HERE = Path('/Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/quarantine-tenant-unit-2026-09-15')\nROOT = HERE.parents[1]",
                        "HERE = Path(__file__).resolve().parent\nROOT = HERE.parents[2]")
start = source.index("OWN = ROOT/'exchange/overflow-error-classification-2026-09-15'")
end = source.index('sys.meta_path.insert(0, Overlay())', start)
source = source[:start] + '''base = HERE.parent/'source-manifest.json'
assert sha(base)=='e72ed9d49a3f1be1806f9f7df5412f7ec028b76358022cf92595a0b0fcb2562d'
hashes[str(base.relative_to(ROOT))]=sha(base)
for logical,entry in json.loads(base.read_text())['files'].items():
    path=ROOT/entry['candidate_path'];assert sha(path)==entry['candidate_sha256'],logical
    sources[logical]=path;hashes[str(path.relative_to(ROOT))]=sha(path)
logical='packages/spine/tests/test_overflow_error_classification.py'
path=HERE/'files'/logical
assert sha(path)=='16bfaccdffc0483a4ecd3999534364f69de3333ec7d38733741f72e6a695eae3'
sources[logical]=path;hashes[str(path.relative_to(ROOT))]=sha(path)
if '--candidate' in sys.argv:
    selected=HERE/'source-manifest.json'
    verification=HERE/'source-verification.json'
    assert sha(selected)==json.loads(verification.read_text())['source_manifest_sha256']
    hashes[str(selected.relative_to(ROOT))]=sha(selected)
    hashes[str(verification.relative_to(ROOT))]=sha(verification)
    for logical,entry in json.loads(selected.read_text())['files'].items():
        path=ROOT/entry['candidate_path'];assert sha(path)==entry['candidate_sha256'],logical
        sources[logical]=path;hashes[str(path.relative_to(ROOT))]=sha(path)
    for name,digest in json.loads(selected.read_text())['patches'].items():
        path=HERE/name;assert sha(path)==digest
        hashes[str(path.relative_to(ROOT))]=sha(path)
''' + source[end:]
source = source.replace("LABEL = 'overflow-classification-maker-20260915-4319'",
                        "LABEL = 'overflow-caller-cure-20260915-4319-c68f34'")
old = '    return raw_run(*args, **kwargs)\n'
assert source.count(old) == 1
source = source.replace(old, "    if args[:3] == ('docker', 'exec', NAME) and 'pg_isready' in args:\n" +
    "        args = list(args)\n" +
    "        args[args.index('pg_isready') + 1:args.index('pg_isready') + 1] = ['-h', '127.0.0.1']\n" + old)
dest = HERE / 'run_env.py'
assert not dest.exists()
dest.write_text(source)
