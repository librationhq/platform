// Contrast from the sealed token values (both themes), alpha composited over the ground where a token is rgba.
const T = {
 dark: { field:'#0d0e10', raised:'#17181b', 'raised-hi':'#1b1c20', sunk:'#08090b', ink:'#e8eaed', 'ink-soft':'#a9b3c9', 'ink-muted':'#8792ab', acc:'#e8eaed', 'acc-hi':'#ffffff', 'on-acc':'#101214', 'struct-text':'#909bb4', 'struct-wash':'#14161a', 'warn-text':'#e2ab55', 'warn-wash':'#1d1610', 'alarm-text':'#ec8580', 'alarm-wash':'#211112', 'seal-text':'#5fcbad', 'warn-line':'rgba(221,160,74,.3)', 'hair-strong':'rgba(235,237,240,.18)', hair:'rgba(235,237,240,.09)' },
 light: { field:'#f1f2f4', raised:'#ffffff', 'raised-hi':'#ffffff', sunk:'#e5e7ea', ink:'#1b1d20', 'ink-soft':'#3a4459', 'ink-muted':'#46536e', acc:'#1b1d20', 'acc-hi':'#26282c', 'on-acc':'#ffffff', 'struct-text':'#4a5670', 'struct-wash':'#eaecee', 'warn-text':'#7d590f', 'warn-wash':'#f5ecdd', 'alarm-text':'#b3362e', 'alarm-wash':'#f8e9e7', 'seal-text':'#0f6f5c', 'warn-line':'rgba(125,89,15,.32)', 'hair-strong':'rgba(23,25,28,.2)', hair:'rgba(23,25,28,.1)' } }
const parse = s => { if (s[0] === '#') return [1,3,5].map(i => parseInt(s.slice(i, i+2), 16)).concat(1); const m = s.match(/rgba?\(([^)]+)\)/)[1].split(',').map(Number); return [m[0], m[1], m[2], m[3] ?? 1] }
const over = (fg, bg) => { const a = fg[3]; return [0,1,2].map(i => fg[i]*a + bg[i]*(1-a)).concat(1) }
const lum = c => { const f = v => { v /= 255; return v <= 0.03928 ? v/12.92 : Math.pow((v+0.055)/1.055, 2.4) }; return 0.2126*f(c[0]) + 0.7152*f(c[1]) + 0.0722*f(c[2]) }
const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + 0.05)/(y + 0.05) }
const pairs = [
 ['ink','field'],['ink-soft','field'],['ink-muted','field'],['struct-text','field'],['warn-text','field'],
 ['ink','raised'],['ink-soft','raised'],['ink-muted','raised'],['struct-text','raised'],['warn-text','raised'],
 ['ink','raised-hi'],['ink-soft','raised-hi'],['ink-muted','raised-hi'],['struct-text','raised-hi'],
 ['ink','sunk'],['ink-soft','sunk'],['ink-muted','sunk'],['struct-text','sunk'],
 ['ink','warn-wash'],['ink-soft','warn-wash'],['ink-muted','warn-wash'],['warn-text','warn-wash'],['struct-text','warn-wash'],
 ['ink','struct-wash'],['ink-soft','struct-wash'],['ink-muted','struct-wash'],['struct-text','struct-wash'],['warn-text','struct-wash'],
 ['ink','alarm-wash'],['alarm-text','alarm-wash'],['ink-soft','alarm-wash'],
 ['on-acc','acc'],['on-acc','acc-hi'],
 ['acc','field'],['acc-hi','field'],['acc','warn-wash'],['acc','raised'],
 ['warn-line','warn-wash'],['warn-line','field'],['hair-strong','field'],['hair-strong','raised'],['hair','field'],
]
for (const th of ['dark','light']) { console.log('==', th); for (const [f, b] of pairs) { const bg = parse(T[th][b]); const fg = over(parse(T[th][f]), bg); const r = ratio(fg, bg); console.log(`${f.padEnd(12)} on ${b.padEnd(12)} ${r.toFixed(2)}${r < 3 ? '  <3' : r < 4.5 ? '  <4.5' : ''}`) } }
