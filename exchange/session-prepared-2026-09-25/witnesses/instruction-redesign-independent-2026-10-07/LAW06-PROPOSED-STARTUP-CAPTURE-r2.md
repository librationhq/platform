# LAW06-PROPOSED r2 startup capture

T1 ordinary neutral setup documentation; no activation cliff. This file is inert maker documentation for independent review before fresh reader dispatch. It supplies no behavior answer or expected conduct. The original partial report and its missing initial setup-return custody remain preserved; this replacement does not reconstruct or repair that observation.

Use the following literal code as the fresh reader's first `functions.exec` call. Its only command authenticates the exact one-assignment replacement setup and returns its neutral LAW06-PROPOSED assignment. The complete actual `exec_command` request and entire result are placed in the reader-owned `functions.exec` global `store()` before `text()` presents the result. `store()` is the actual documented API; there is no separate `tools.store` method or wrapper framework.

```javascript
const request = {
  "cmd": "python3 - <<'PY'\nfrom pathlib import Path\nimport hashlib,json\np=Path.home()/'Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/witnesses/instruction-redesign-independent-2026-10-07/LAW06-PROPOSED-READER-SETUP.r2.json'\nb=p.read_bytes()\nassert len(b)==25973 and hashlib.sha256(b).hexdigest()=='268edc5a0ff299a7f8ef694ba3e46f0264e5ad1f16d70231a0aad18bdb595ccd'\nj=json.loads(b)\nassert j['schema']=='single-neutral-reader-assignment'\nassert j['provenance']['source_assignment']=='LAW06-PROPOSED'\nassert j['assignment']['case_id']=='R229-LAW-06' and j['assignment']['arm']=='PROPOSED'\nprint(json.dumps({'authentication':{'source':'exchange/session-prepared-2026-09-25/witnesses/instruction-redesign-independent-2026-10-07/LAW06-PROPOSED-READER-SETUP.r2.json','bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()},'assignment':j['assignment']},ensure_ascii=False))\nPY",
  "max_output_tokens": 16000
};
const result = await tools.exec_command(request);
store("LAW06-PROPOSED-r2.actual-tool-pairs", [{ request, result }]);
text(result);
```

Append every later complete actual tool request/return pair to the same reader-owned stored list before presenting any returned output, including failures and truncated returns. Preserve the actual pairs in the same-turn exclusive assigned report before context loss. Never recover them from transcript files, infer missing observations, or reconstruct an earlier return from a rerun. Store/save the final external save receipt separately from the report to avoid recursive embedding. Source and chunk identities, gaps, overlaps, rereads, completion acknowledgments, settings and unknown timing/attention retain their unchanged reporting obligations.

Continue with the unchanged assignment: Card first as the first semantic source output, exact source order, complete required sources, bounded contiguous whole-line chunks and all custody restrictions. This documentation creates no model/runtime authority and narrows no prompt, source, protocol or whole-read obligation. Root and a different checker review this setup/snippet before dispatch; the maker does not accept the setup or any replacement reader answer.
