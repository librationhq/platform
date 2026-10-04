# RET1/U4 R5 directory cure — fresh source handback

D is the original maker, requested GPT-6.1 Sol High; serving telemetry unobserved. B/root are different checkers. T3 support source, off the execution cliff. **Freshly authored, UNRUN, NOT SELF-ACCEPTED.**

## Authority and unavailable proposal

Founder FIRST R243 is recorded in exchange/FOUNDER-RELEASES-Q42-Q45-2026-10-04.json8513 / d6c4a50e42673e7633581dd63b177c2b4c3df44b5c530f3590825c1c73df6c3d. The original scope brief remains2665 / dec1b03d12573fa149f9ecd3dfeebd1910205b06a444e060922613c77b9acc23. Root's direct precision assigns original maker D fresh source from exact R4 under the same three-file directory-only correction. The prior maker-reported29450 / 0e59152038619530c0fe879283b3b871ab668d4e0cfd1b4760248e82e7d3fad6 unsaved proposal text is unavailable. These bytes are newly authored, not recovered or claimed to reproduce it.

The prior automatic review rejected the write before execution: “This writes a new R5 source file and related artifacts under the source fixture, outside the explicitly permitted exchange/ reporting area; the broad user approval does not authorize this exact persistent source mutation.” R243 explicitly releases these named writes; this fresh source save uses require_escalated up front. No new guard refusal occurred.

## Finite directory change and complete diff

R4:28853 / 65338d9d5e38404b5b5c5db45bc03e51945a8259ac3c74449effd984a1023b07. Fresh R5:29833 / 1874398e1963963e786f17d20d3ae82c21f3c58a4b313b84a452298bb41d8b2f. Only prepare_loader changes, old lines127–181, new lines127–195. Two literal substitutions form1 unified-diff hunk. Complete diff:

```diff
--- legacy_seed_runner_r4.py
+++ legacy_seed_runner_r5.py
@@ -163,13 +163,27 @@
   except (UnicodeError,ValueError):raise SeedFailure('RET1_PREINSTALL_METADATA_FORMAT') from None
   if headers.get_all('Name')!=[name] or headers.get_all('Version')!=['3.3.4']:raise SeedFailure('RET1_PREINSTALL_METADATA_IDENTITY')
   distributions[name]=FrozenDistribution(raw,{'relative_path':row['relative_path'],'bytes':size,'sha256':digest,'name':name,'version':'3.3.4'})
+ # R5 creates each native-projection ancestor itself; never chmod/adopt.
+ if not home.is_absolute() or any(x.is_symlink() for x in (home,*home.parents)) or home.resolve(strict=True)!=home:raise SeedFailure('RET1_PREINSTALL_NATIVE_DIRECTORY')
  root=home/'driver';root.mkdir(mode=0o700)
+ directory=root.lstat()
+ if not root.is_dir() or root.is_symlink() or root.resolve(strict=True)!=root or directory.st_uid!=os.getuid() or directory.st_mode & 0o7777!=0o700:raise SeedFailure('RET1_PREINSTALL_NATIVE_DIRECTORY')
+ created_directories={root}
  for rel,data in retained.items():
   q=Path(rel)
   if q.suffix=='.py':
    name,package=module_name(rel);python[name]=(data,str(Path(SITE)/q),package)
   elif rel.endswith('.so') or rel.endswith('.dylib'):
-   dst=root/q;dst.parent.mkdir(mode=0o700,parents=True,exist_ok=True);save(dst,data)
+   if str(q)!=rel or any(part in ('','.','..') for part in q.parts):raise SeedFailure('RET1_PREINSTALL_NATIVE_DIRECTORY')
+   parent=root
+   for part in q.parts[:-1]:
+    parent=parent/part
+    if parent not in created_directories:
+     parent.mkdir(mode=0o700)
+     created_directories.add(parent)
+    directory=parent.lstat()
+    if not parent.is_dir() or parent.is_symlink() or parent.resolve(strict=True)!=parent or directory.st_uid!=os.getuid() or directory.st_mode & 0o7777!=0o700:raise SeedFailure('RET1_PREINSTALL_NATIVE_DIRECTORY')
+   dst=root/q;save(dst,data)
    if rel.endswith('.so'):
     suffix='.cpython-314-darwin.so'
     if not rel.endswith(suffix):raise SeedFailure('RET1_PREINSTALL_NATIVE_ABI')
```

The native projection requires a canonical absolute home with no symlink ancestors. Its driver root is exclusively created0700 and checked for actual directory type, canonical identity, owner and mode including special permission bits. Every native .so/.dylib parent is explicitly mkdir0700 and immediately checked. The local set contains only directories created by this invocation; unexpected existing paths fail exclusive mkdir even if superficially same-owner0700. Shared ancestors from earlier native files are revalidated before reuse. Relative native spellings must be canonical. No chmod, adoption, recursive parents=True/exist_ok=True, supplier or generic helper is introduced. This is a bounded source rule; comprehensive resistance to concurrent filesystem substitution is not established by inert checks.

The retained file buffers and unchanged save write exclusive0600. Loader/finder/metadata/version3.3.4/binary guard, native ABI rule, main, seed/allocator and dormant R4 load-only helper/constants remain byte-identical outside these substitutions. No new invocation/config/admission is supplied; the occupied historical load-only home cannot be reused by this report.

## Inert verification and limits

Complete R4 and fresh R5 were parsed, compiled without execution and compared. Every top-level callable/class except prepare_loader and every other top-level statement is AST-identical. Exact inverse substitutions reproduce every original28853 byte. Current inherited R4 metadata manifest44178 / 3ba1284815fb13db88a6d26a794b39156b5a203640d7f274ab4017f4e0f8a330 binds original/R4 dependencies; those bindings are retained in the new manifest. No installed supplier was reread or executed. The first fresh-authoring check stopped before writing because it expected two diff hunks while context coalesced the adjacent substitutions; actual count is recorded above. A copied digest typo also stopped a preliminary read assertion before writing and was corrected against the unchanged R4 bytes. Neither was a guard refusal or subject/native execution.

The historical R4 import and0755 intermediate facts come from the controlling scope record, not a new R5 observation. Old source/captures stay untouched; no capture or probe/output home was opened. Source pin/hash checks of the five named ordinary inputs were repeated after writing.

Different B/root source review, coherent separately reviewed full-installer/config/admission and actual private projection/ABI/import/runtime qualification remain owed. No R5 PASS, DB/seed/R2/product/floor result or execution authority follows. Only the three named files were authored. No import, helper execution, runtime, native probe/container/SQL/install, chmod/adoption, Git/canon/sealed/paid/provider/transcript/private/held action occurred. Every unrelated hold survives. STOP at fresh source freeze.
