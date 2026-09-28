*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

const fs=require('fs');const assert=require('assert');const ts=require('~/.codex/worktrees/percard-sort-door/Libration AI Platform/web/node_modules/typescript');
const a=fs.readFileSync('/private/tmp/console-door4650-artifact-path.txt','utf8');
const sources=['base','final'].map(n=>ts.createSourceFile(n+'.tsx',fs.readFileSync(a+'/'+n+'-ConsoleShell.tsx','utf8'),ts.ScriptTarget.Latest,true,ts.ScriptKind.TSX));
let wrappers=[];
function repr(n,sf){
 if(ts.isJsxExpression(n)&&!n.expression)return null;
 if(ts.isJsxText(n)&&!n.getText(sf).trim())return null;
 if(ts.isJsxElement(n)&&n.openingElement.tagName.getText(sf)==='SessionRead'){
  wrappers.push(n.children.filter(ts.isJsxSelfClosingElement).map(x=>x.tagName.getText(sf)).join(','));
  const meaningful=n.children.map(x=>repr(x,sf)).filter(x=>x!==null);assert.equal(meaningful.length,1);return meaningful[0];
 }
 const children=[];ts.forEachChild(n,x=>{const v=repr(x,sf);if(v!==null)children.push(v)});
 return children.length?[ts.SyntaxKind[n.kind],children]:[ts.SyntaxKind[n.kind],n.getText(sf)];
}
const statements=sources.map(sf=>sf.statements.filter(n=>!ts.isImportDeclaration(n)&&!(ts.isFunctionDeclaration(n)&&n.name?.text==='SessionRead')).map(n=>repr(n,sf)));
assert.deepStrictEqual(statements[0],statements[1]);assert.deepStrictEqual(wrappers,['Escalations','Quarantine','Dispatch','Holds','Ledger']);
const result={all_original_nonimport_ast_identical_after_only_five_SessionRead_wrappers_removed:true,wrapper_children:wrappers,note:'Whitespace-only JSX text normalized; comments excluded by TypeScript AST. All literal leaf text, actions, handlers, durations, useSeat and SignIn remain equal.'};fs.writeFileSync(a+'/ast-equivalence.json',JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result,null,2));
