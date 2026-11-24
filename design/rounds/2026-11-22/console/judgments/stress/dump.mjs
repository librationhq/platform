import { readFileSync, writeFileSync } from 'node:fs'
const D = '[scratch]/design/console/judgments/stress/data'
const pick = process.argv[2] ? new RegExp(process.argv[2]) : /./
const tag = process.argv[3] || 'all'
for (const v of ['1', '2', '3']) {
  const rows = readFileSync(`${D}/v${v}.jsonl`, 'utf8').trim().split('\n').map(l => JSON.parse(l)).filter(r => !r.pageLevel && r.width === 1280 && pick.test(r.frame))
  let out = ''
  for (const r of rows) {
    out += `\n\n######## V${v} ${r.frame}  (url ${r.url}; focus-after ${r.focusAfter}; arrival ${r.arrival?.tag} ${r.arrival?.id || ''})\n`
    out += (r.text || '').replace(/\n{2,}/g, '\n') + '\n'
    out += '-- controls: ' + (r.controls || []).map(c => `${c.tag}${c.type ? '(' + c.type + ')' : ''}${c.ceremony ? '[HOLD]' : ''}${c.ariaDisabled === 'true' ? '[unarmed]' : ''}${c.disabled ? '[disabled]' : ''}${c.value ? ' value="' + c.value.slice(0, 60) + '"' : ''}${c.checked ? '[checked]' : ''} "${c.name.slice(0, 70)}"`).join(' | ') + '\n'
  }
  writeFileSync(`${D}/text-${tag}-v${v}.txt`, out)
  console.log(v, rows.length, out.length)
}
