// Finite-source AST inventory. No product imports or execution. Timer sites
// are counted separately from action paths (some components share a timer).
import fs from 'node:fs'
import path from 'node:path'
import crypto from 'node:crypto'
import { fileURLToPath } from 'node:url'
import ts from '../../web/node_modules/typescript/lib/typescript.js'

const root = fileURLToPath(new URL('../../', import.meta.url))
const names = ['CaseRoom', 'ConsoleShell', 'Dispatch', 'Escalations', 'Holds', 'Quarantine']
const sources = {}
const sites = []
for (const name of names) {
  const rel = `web/src/console/${name}.tsx`
  const src = fs.readFileSync(path.join(root, rel), 'utf8')
  sources[rel] = crypto.createHash('sha256').update(src).digest('hex')
  const tree = ts.createSourceFile(rel, src, ts.ScriptTarget.Latest, true, ts.ScriptKind.TSX)
  const line = (node) => tree.getLineAndCharacterOfPosition(node.getStart(tree)).line + 1
  function visit(node, owner = '') {
    if (ts.isFunctionDeclaration(node) && node.name) owner = [owner, node.name.text].filter(Boolean).join('/')
    if (ts.isCallExpression(node) && node.expression.getText(tree) === 'setTimeout') {
      sites.push({ file: rel, owner, line: line(node), expression: node.getText(tree) })
    }
    ts.forEachChild(node, (child) => visit(child, owner))
  }
  visit(tree)
}
const support = [
  'design/console/DESIGN.md', 'ARCHITECTURE.md',
  'packages/spine/tests/test_console_design.py',
  'packages/spine/tests/test_reason_visible.py',
  'web/src/console/console-tokens.css', 'web/src/console/console-shell.css',
  'web/src/console/reason.ts', 'web/src/console/lexicon.ts',
  'web/package.json', 'web/vitest.config.ts',
]
for (const rel of support) sources[rel] = crypto.createHash('sha256')
  .update(fs.readFileSync(path.join(root, rel))).digest('hex')
const result = { instrument: 'TypeScript AST, six explicit console sources; finite reference hashes',
  limits: 'Source inventory, not proof of complete product scope or runtime behavior. Escalations alone has a separate fake-HTTP/jsdom behavioral probe.',
  sources, timer_implementation_count: sites.length, timer_implementations: sites }
fs.writeFileSync(fileURLToPath(new URL('./inventory.json', import.meta.url)), JSON.stringify(result, null, 2) + '\n')
console.log(JSON.stringify({ sources: Object.keys(sources).length, timer_implementations: sites }, null, 2))
