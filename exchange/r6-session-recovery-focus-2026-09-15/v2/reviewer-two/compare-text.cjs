const fs = require('node:fs')
const assert = require('node:assert/strict')
const ts = require('typescript')
function collect(path) {
  const source = ts.createSourceFile(path, fs.readFileSync(path, 'utf8'), ts.ScriptTarget.Latest, true, ts.ScriptKind.TSX)
  const values = []
  function visit(node) {
    if (ts.isStringLiteral(node) || ts.isNoSubstitutionTemplateLiteral(node) || node.kind === ts.SyntaxKind.JsxText) {
      values.push({kind: ts.SyntaxKind[node.kind], text: node.text})
    }
    ts.forEachChild(node, visit)
  }
  visit(source)
  return values
}
const before = collect('baseline/ConsoleShell.tsx')
const after = collect('candidate/web/src/console/ConsoleShell.tsx')
assert.deepEqual(after, before)
process.stdout.write(JSON.stringify({unchanged: true, literals_and_jsx_text_nodes: after.length, typescript: ts.version}, null, 2) + '\n')
