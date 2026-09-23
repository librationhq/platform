from pathlib import Path
import hashlib,json
H=Path(__file__).resolve().parent;ROOT=H.parents[1];P=ROOT/'exchange/delivery-failure-honesty-2026-09-15/read-error-v2'
raw=(P/'source-manifest.json').read_bytes();assert hashlib.sha256(raw).hexdigest()=='feead8950e182df806b5e02f94f6f006dc73545dc8c54fcdf43335c452c4f52d'
m=json.loads(raw);(H/'predecessor-manifest.json').write_bytes(raw)
for n,x in m['submitted_files'].items():
 b=(P/'candidate'/n).read_bytes();assert hashlib.sha256(b).hexdigest()==x['candidate_sha256'],n
 for side in ('base','candidate'):
  dest=H/side/n;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
for side in ('base','candidate'):
 w=H/side/'web';(w/'tsconfig.json').write_bytes((P/'candidate/web/tsconfig.json').read_bytes());(w/'node_modules').symlink_to(ROOT/'web/node_modules',target_is_directory=True)
for side in ('base','candidate'):
 for kind,include in [('new',['src/console/CaseReadFocus.test.tsx']),('maintained',['src/console/CaseReadFocus.test.tsx','src/console/CaseReadFailure.test.tsx','src/console/DeliveryFailure.test.tsx','src/console/CaseRoom.test.tsx','src/console/SuppressionCauses.test.tsx','src/console/noticeReview.test.tsx','src/console/NoticeActions.test.tsx','src/console/ConsoleShell.test.tsx','src/console/SessionPropagationMatrix.test.tsx','src/console/SessionRecoveryFocus.test.tsx','src/console/SessionRecoveryCommitGap.test.tsx','src/console/ApprovalReview.test.tsx','src/console/ReviewConfirm.test.tsx'])]:
  config="import {fileURLToPath} from 'node:url'\nimport {defineConfig} from '../../web/node_modules/vitest/dist/config.js'\nimport react from '../../web/node_modules/@vitejs/plugin-react/dist/index.js'\nexport default defineConfig({root:fileURLToPath(new URL('./"+side+"/web',import.meta.url)),cacheDir:fileURLToPath(new URL('./cache-"+side+"',import.meta.url)),plugins:[react()],test:{environment:'jsdom',globals:true,css:true,include:"+json.dumps(include)+",reporters:['verbose']}})\n"
  (H/(side+'-'+kind+'.config.mjs')).write_text(config)
print('59 exact predecessor inputs preserved:55 client+4 backend; dependencies reused without installation.')
