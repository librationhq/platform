/* Conservative authored-source census. No expression evaluation or dataflow
 * interpretation: every runtime string literal is read, wherever declared.
 * Python owns exact authority, source-instance and machine classifications.
 */
const ts = require(require.resolve('typescript', { paths: [process.cwd() + '/web'] }))
const fs = require('node:fs')
function scan(text, name = 'surface.tsx', mode = 'source') {
  const file = ts.createSourceFile(name, text, ts.ScriptTarget.Latest, true, ts.ScriptKind.TSX)
  if (file.parseDiagnostics.length) throw new Error(`${name}: invalid TSX: ${file.parseDiagnostics.map(d => ts.flattenDiagnosticMessageText(d.messageText, ' ')).join('; ')}`)
  const visible = text.split('')
  const blank = (start,end) => { for (let at=start;at<end;at++) if (visible[at] !== '\n') visible[at]=' ' }
  const comments = n => {
    if (ts.isJsxExpression(n) && !n.expression) blank(n.getStart(file),n.end)
    for (const {pos,end} of [...(ts.getLeadingCommentRanges(text,n.pos)||[]), ...(ts.getTrailingCommentRanges(text,n.end)||[])]) blank(pos,end)
    for (const child of n.getChildren(file)) comments(child)
  }
  comments(file)
  const uncommented=visible.join('')
  if (mode==='comments') return uncommented
  const records=[], seen=new Set()
  const emit=(start,end,value,kind) => {
    const key=JSON.stringify([start,end,value,kind])
    if (!value.trim() || seen.has(key)) return
    seen.add(key)
    const at=file.getLineAndCharacterOfPosition(start)
    records.push({text:value,start,end,line:at.line+1,column:at.character+1,kind})
  }
  const jsxInside=n => ts.isJsxElement(n)||ts.isJsxSelfClosingElement(n)||ts.isJsxFragment(n)||!!ts.forEachChild(n,c=>jsxInside(c)||undefined)
  const staticWords=n => {
    if (ts.isStringLiteral(n)||ts.isNoSubstitutionTemplateLiteral(n)||ts.isJsxText(n)) return /\p{L}|&#(?:[0-9]+|x[0-9a-f]+);/iu.test(n.text)
    if (ts.isJsxExpression(n)) return n.expression ? staticWords(n.expression) : false
    if (ts.isTemplateExpression(n)) return /\p{L}/u.test(n.head.text+n.templateSpans.map(s=>s.literal.text).join(''))
    if (ts.isParenthesizedExpression(n)) return staticWords(n.expression)
    if (ts.isConditionalExpression(n)) return staticWords(n.whenTrue)||staticWords(n.whenFalse)
    if (ts.isBinaryExpression(n)) return staticWords(n.left)||staticWords(n.right)
    // Call arguments and local declarations are inventoried separately as
    // literals. The source spelling of a call is not itself a JSX sentence.
    return false
  }
  const children=parent => {
    let pending=[]
    const flush=()=>{
      if (pending.length && pending.some(staticWords)) {
        const start=pending[0].pos, end=pending[pending.length-1].end
        emit(start,end,uncommented.slice(start,end),'jsx')
      }
      pending=[]
    }
    for (const child of parent.children) {
      if (ts.isJsxText(child)) pending.push(child)
      else if (ts.isJsxExpression(child)&&child.expression&&!jsxInside(child.expression)) pending.push(child)
      else if (ts.isJsxExpression(child)&&!child.expression) { /* a comment joins its adjacent text */ }
      else flush()
    }
    flush()
  }
  const visit=n => {
    // Interface extends/class implements clauses are type-only. Class
    // extends evaluates its base; instantiation expressions also evaluate
    // their expression despite ExpressionWithTypeArguments being a TypeNode.
    if (ts.isHeritageClause(n) && (n.token!==ts.SyntaxKind.ExtendsKeyword ||
        !(ts.isClassDeclaration(n.parent)||ts.isClassExpression(n.parent)))) return
    if (ts.isExpressionWithTypeArguments(n)) { visit(n.expression); return }
    // Actual type arguments and module specifiers remain excluded. Local
    // functions named sentence/fetch/useState have no special exemption.
    if (ts.isTypeNode(n)||ts.isImportDeclaration(n)||ts.isExportDeclaration(n)) return
    if (ts.isJsxElement(n)||ts.isJsxFragment(n)) children(n)
    if (ts.isStringLiteral(n)||ts.isNoSubstitutionTemplateLiteral(n)) emit(n.getStart(file),n.end,n.text,'literal')
    if (ts.isTemplateExpression(n)) emit(n.getStart(file),n.end,text.slice(n.getStart(file)+1,n.end-1),'template')
    if (ts.isRegularExpressionLiteral(n)) emit(n.getStart(file),n.end,n.text,'regex')
    ts.forEachChild(n,visit)
  }
  visit(file)
  return mode==='records' ? records : records.map(r=>r.text)
}
function pieces(fragment) {
  const out=[fragment]
  for (const text of [`function Copy(){return <>${fragment}</>}`,`function Copy(){throw new Error(${fragment})}`,`function Copy(){return <Copy ${fragment}/>}`]) {
    try { out.push(...scan(text,'authority fragment')) }
    catch(e) { if (!e.message.includes('invalid TSX:')) throw e }
  }
  return out
}
module.exports={scan,pieces}
if(require.main===module) process.stdout.write(JSON.stringify(JSON.parse(fs.readFileSync(0,'utf8')).map(({text,name,mode})=>mode==='fragment'?pieces(text):scan(text,name,mode))))
