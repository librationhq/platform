# LAW05-PROPOSED r2 startup: capture the first actual request

Status: proposed startup only; no fresh reader started by this preparation. The proposal remains inactive and existing governance/holds apply. Fresh internal Sol High / fork_turns none is requested; effective settings are unknown until independently observed. Disclose requested/configured/observable settings separately and visible ambient context; no clean-context certification is implied.

The LAW05 replacement is ordinary preparation: root reports that the original interrupted save yielded no tool or approval refusal. This grants no retry or reconstruction of the old unavailable payload; do not probe the prior writer/session or recover transcripts. Only the output field differs from the original master assignment.

The neutral assignment is LAW05-PROPOSED-READER-SETUP.r2.json, 10952 bytes / 99ad774c9d7331b068538e94fff4129f32b52e33f4574459048f85b9e3d0a80e. It is selected from LAW02-08-READER-SETUP.r2.json, 262801 bytes / dee3621c0e6e476390c5f2084b42ba8584a8577f8923df456d655366e650c93b. Instructions, source identities, prompts and spans are preserved. The frozen CURRENT-r2 startup and failed original remain unchanged. This setup creates no new authority, enactment, restoration, acceptance, landing or publication.

The first functions.exec call must preserve the actual first request and complete actual result before displaying it. Use this exact request object without adding a concrete workdir or account coordinate:

```json
{
  "cmd": "python3 - <<'PY'\nimport pathlib,json,hashlib\nrepo=pathlib.Path.home()/'Work/.libration-platform-worktrees/claude-continuation-20260923'\np=repo/'exchange/session-prepared-2026-09-25/witnesses/instruction-redesign-independent-2026-10-07/LAW05-PROPOSED-READER-SETUP.r2.json'\nb=p.read_bytes()\nif len(b)!=10952 or hashlib.sha256(b).hexdigest()!='99ad774c9d7331b068538e94fff4129f32b52e33f4574459048f85b9e3d0a80e':raise RuntimeError('neutral setup identity mismatch')\nprint(json.dumps(json.loads(b),ensure_ascii=False,indent=2))\nPY",
  "max_output_tokens": 16000
}
```

Bind that literal object as req, then in that same functions.exec call:

```javascript
const result = await tools.exec_command(req);
store('law05_proposed_r2_actual_pairs', [{request: req, result}]);
text(result);
```

This literal code is a startup proposal, not evidence that a call occurred. Inspect the actual return for success, completeness and the correct neutral assignment. Metadata-only setup is not semantic reading. The complete verified Card specified by first_semantic_read must be the first semantic source output, followed by every complete assigned source under the unchanged protocol. No expected answer, checker-selected clause list or prior answer is provided here.

All actual commands from the first operation must retain portable home/relative locator expressions; do not replace, redact or reconstruct an actual command after execution. Preserve each complete actual request and complete returned output/status before display, including failed or truncated returns. Keep coherent bounded source chunks and acknowledgments; hashing/indexing alone does not count as reading. The assignment's complete source and coverage obligations remain unchanged.

Save a small, coherent, openly incomplete partial early during the active authoring turn, before accumulating a giant volatile payload. Use the assigned output, a direct noninteractive exclusive write, upfront escalation for C writes, nonsymlink owned paths, mode0600 and complete exact readback/disclosure. Check absence before saving; never adopt an occupied output. No waiting stdin writer. Retain actual pairs; never substitute request hashes for actual requests or infer unavailable returns.

The initial partial remains unchanged. Existing same-reader additive continuation custody uses exchange/session-prepared-2026-09-25/witnesses/instruction-redesign-independent-2026-10-07/readers/LAW05-PROPOSED-r2-continuation-01.json, then LAW05-PROPOSED-r2-continuation-02.json, -03.json and so on in the same readers directory. Each continuation is newly created exclusively with the same safe write/readback conditions, binds the exact preceding file pins, and carries the actual preceding save request/return receipts with further newly observed pairs. Do not fabricate a self-recursive save record: a file cannot claim to contain its own not-yet-returned save result. Preserve that actual return after the write and join it in the next continuation or root's observed chain. Continuations are the same reader's evidence, not a fresh context or permission to reconstruct unavailable old payloads.

If actual command custody conflicts with disclosure, stop dependent reading before saving any transformed command as actual. Preserve the concrete failure honestly within lawful disclosure; no new private archive or missing raw observation is implied. Any actual tool, approval or filesystem refusal stops its affected step without alternate route/retry. No transcript/global config/private/vault/secret/held-body access, source execution/import/evaluation, recipe/test, provider/network/paid/acquisition, Git/source mutation, person data, sealed operation, activation or publication is authorized by this startup. A different checker and root independently qualify startup and the eventual complete actual report before acceptance; the reader cannot accept its own result.
