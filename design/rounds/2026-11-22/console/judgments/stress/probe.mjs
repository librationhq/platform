// Run one page in the engine and evaluate one expression (argv: url width expression-file-or-literal)
import { readFileSync, existsSync } from 'node:fs'
import { startEngine, HELPERS } from './cdp.mjs'
const [, , url, width, exprArg, scheme = 'dark'] = process.argv
const expr = existsSync(exprArg) ? readFileSync(exprArg, 'utf8') : exprArg
const e = await startEngine('probe')
await e.width(+width); await e.scheme(scheme)
await e.go(url, 800); await e.evalJs(HELPERS)
const r = await e.evalJs(expr)
console.log(typeof r === 'string' ? r : JSON.stringify(r, null, 1))
await e.close()
