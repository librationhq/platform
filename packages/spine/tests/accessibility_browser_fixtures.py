"""Shared stdlib-only constants and fictional browser fixtures for accessibility driver tests."""
import os
import pathlib

WEB = pathlib.Path(__file__).resolve().parents[3] / "web"

# The driver asks each candidate browser `--version` before it starts one, within the limit its caller passes in this
# variable (whole milliseconds). A real browser can start cold on a shared hosted runner well past five seconds (issue
# 1523); every test here that starts the driver for a real browser passes 30000 ms, the cold-runner budget the start-up
# probe's own real-browser test passes for the same check (issue 1349) and the first-reply time issue 1523's audit
# names for such a runner.
VERSION_DEADLINE_VARIABLE = "LIBRATION_BROWSER_VERSION_DEADLINE_MS"
COLD_RUNNER_VERSION_DEADLINE_MS = 30000
COLD_RUNNER_VERSION_DEADLINE = {VERSION_DEADLINE_VARIABLE: str(COLD_RUNNER_VERSION_DEADLINE_MS)}
COMMAND_DEADLINE_VARIABLE = "LIBRATION_BROWSER_COMMAND_DEADLINE_MS"
COLD_RUNNER_COMMAND_DEADLINE_MS = 30000
COLD_RUNNER_COMMAND_DEADLINE = {COMMAND_DEADLINE_VARIABLE: str(COLD_RUNNER_COMMAND_DEADLINE_MS)}
COLD_RUNNER_BROWSER_DEADLINES = {**COLD_RUNNER_VERSION_DEADLINE, **COLD_RUNNER_COMMAND_DEADLINE}

# A fictional browser that answers `--version` only after 5.5 s (the audit of issue 1523 reproduced the hosted failures
# with 5.2 s), then serves the native audit: it reports `label` for a textarea without a label, and nothing else.
SLOW_FICTIONAL_AUDIT_BROWSER = r"""#!/usr/bin/env node
const { createReadStream, readFileSync, writeSync } = require('node:fs')
const { fileURLToPath } = require('node:url')
if (process.argv.includes('--version')) {
  setTimeout(() => { console.log('Chromium 159.0.0.0'); process.exit(0) }, 5500)
} else {
  let url = null
  let input = ''
  createReadStream(null, { fd: 3, encoding: 'utf8' }).on('data', chunk => {
    input += chunk
    let end
    while ((end = input.indexOf('\0')) !== -1) {
      const { id, method, params } = JSON.parse(input.slice(0, end))
      input = input.slice(end + 1)
      let result = {}
      if (method === 'Target.getTargets') {
        result = { targetInfos: [{ targetId: 'fictional-target', type: 'page', url: 'about:blank' }] }
      }
      if (method === 'Target.createTarget') result = { targetId: 'fictional-target' }
      if (method === 'Target.attachToTarget') result = { sessionId: 'fictional-session' }
      if (method === 'Page.navigate') { url = params.url; result = { frameId: 'fictional-frame' } }
      if (method === 'Page.getResourceContent') result = { content: readFileSync(fileURLToPath(url), 'utf8') }
      if (method === 'Page.createIsolatedWorld') result = { executionContextId: 1 }
      if (method === 'Runtime.evaluate') {
        const call = /^window\.auditServerPage\((.*), (\d+)\)$/.exec(params.expression)
        if (!call) {
          result = { result: { value: true } }
        } else {
          const page = readFileSync(fileURLToPath(url), 'utf8')
          const violations = page.includes('<textarea') && !page.includes('<label') ? ['label: ["textarea"]'] : []
          result = { result: { value: { surface: JSON.parse(call[1]), width: Number(call[2]), violations,
            incomplete: [], targetSize: 'passes', passes: 1, inapplicable: 0, focus: { targets: 1, failures: [] },
            horizontalOverflow: 0 } } }
        }
      }
      writeSync(4, JSON.stringify({ id, result }) + '\0')
      if (method === 'Browser.close') process.exit(0)
    }
  })
}
"""

# What a fictional browser does when it is started for the audit, once its version check has passed: it writes a mark
# beside itself and exits 23, so the driver's words show that the version check passed and this browser was started.
LAUNCHED = 'require("node:fs").writeFileSync(__filename + ".launched", "");\n' \
           'process.stderr.write("fictional launch\\n", () => process.exit(23));'
STARTED = "Chromium startup failed at Target.getTargets (exit 23): unclassified startup failure."
NEVER_ANSWERS = ('require("node:fs").writeFileSync(__filename + ".pid", String(process.pid));\n'
                 'process.on("SIGTERM", () => {});\nsetInterval(() => {}, 1000);')
EXITS_3 = ('process.stderr.write("error while loading shared libraries: libfictional.so\\n/not-for-output/fictional\\n",'
           ' () => process.exit(3));')
KILLED = 'process.kill(process.pid, "SIGHUP");\nsetInterval(() => {}, 1000);'
NO_VERSION = 'console.log("Fictional Browser build seven");\nprocess.exit(0);'
ANSWERS = 'console.log("Google Chrome for Testing 159.0.0.0");\nprocess.exit(0);'
SLOW = 'setTimeout(() => { console.log("Google Chrome for Testing 159.0.0.0"); process.exit(0) }, 5500);'


def alive(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True
