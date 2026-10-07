# LAW08 CURRENT replacement: capture the first actual request

Status: proposed startup only; no replacement reader started. This corrects a root briefing error. The original LAW08-CURRENT.json remains an incomplete, unaccepted partial because the initial raw command requests contained concrete account coordinates and were not copied into the report. No tool or approval refusal occurred.

Use a fresh Sol/High reader with no prior answer or checker expectations. The neutral assignment is LAW08-CURRENT-READER-SETUP.r2.json, 25209 bytes / 960e9ab66f5b7d8813ad02eb881e80881d5bc314068bb5202cf679eb217424d0. Only its output differs from the original master assignment. The source, prompt, reading and evidence obligations remain unchanged.

The first functions.exec call must preserve the actual first request and complete actual result before displaying it. Use this exact request object without adding a concrete workdir or account coordinate:

```json
{
  "cmd": "python3 - <<'PY'\nimport pathlib,json,hashlib\nrepo=pathlib.Path.home()/'Work/.libration-platform-worktrees/claude-continuation-20260923'\np=repo/'exchange/session-prepared-2026-09-25/witnesses/instruction-redesign-independent-2026-10-07/LAW08-CURRENT-READER-SETUP.r2.json'\nb=p.read_bytes()\nif len(b)!=25209 or hashlib.sha256(b).hexdigest()!='960e9ab66f5b7d8813ad02eb881e80881d5bc314068bb5202cf679eb217424d0':raise RuntimeError('neutral setup identity mismatch')\nprint(json.dumps(json.loads(b),ensure_ascii=False,indent=2))\nPY",
  "max_output_tokens": 16000
}
```

Then, in that same functions.exec call:

```javascript
const result = await tools.exec_command(req);
store('law08_current_r2_actual_pairs', [{request: req, result}]);
text(result);
```

The literal code is a startup proposal, not evidence that this call occurred. The actual first result must be inspected for success, completeness and correct neutral assignment. Metadata-only setup is not semantic reading. Read the assigned Card first, followed by the complete assigned sources.

All later commands must retain portable locator expressions from the start; do not replace, redact or reconstruct an actual command after execution. Save an openly incomplete coherent partial during the active authoring turn through a direct noninteractive exclusive write, upfront escalation, safe owned paths and complete exact readback. No waiting stdin writer. Existing same-reader additive continuations may preserve further actual source returns under the unchanged protocol.

If actual command custody conflicts with disclosure, stop the dependent reading before saving a transformed command as actual. Preserve the concrete failure honestly; no new private archive or missing raw observation is implied. Any actual tool, approval or filesystem refusal stops its affected step without another route. Different checker and root qualify this startup and the eventual complete actual report before acceptance. No source/runtime/product/authority change or external publication is made here.
