"""Assemble reviewable diffs only. Never applies them to the repository."""
import difflib
from pathlib import Path
import runpy
HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
p=runpy.run_path(str(HERE/'probe.py'))

def diff(path,new):
    old=(REPO/path).read_text() if (REPO/path).exists() else ''
    return ''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),
        fromfile='a/'+path if old else '/dev/null',tofile='b/'+path))

a43=(REPO/'A43_PANEL_SENTENCES.md').read_text()+(HERE/'authority-addendum.md').read_text()
a44=(REPO/'A44_PANEL_SENTENCES_2.md').read_text()+'''

---

## D10 authority addendum, adopted 2026-09-14

A43's appended “D10 — bounded routine interface wording” section applies to
this sheet's exclusive-authorship rule within its stated bounds. Existing
A44 rows, dates and citations remain their original record. Exact newly
adopted W1–W6 and independently reviewed routine entries use the D10 catalog;
this pointer neither ratifies other historical copy nor applies the separate
untimed-confirmation amendment. Initial authority/safeguard merge remains
founder-reserved.
'''
workflow=(REPO/'.github/workflows/ai-code-gates.yml').read_text()
needle='''      # THE MATRIX AND THE PARTITION WIDTH MUST BE THE SAME NUMBER'''
prereq='''      # D10 keeps the copy tooth in the standalone Python oracle and gives
      # its single syntax extractor the same locked toolchain as web-tests.
      # Missing Node/TypeScript refuses; no skip or second copy definition.
      - uses: actions/setup-node@v4
        with:
          node-version: "22"
          cache: npm
          cache-dependency-path: web/package-lock.json
      - name: Install the console syntax toolchain for the oracle
        run: npm ci
        working-directory: web

'''
assert workflow.count(needle)==1
workflow=workflow.replace(needle,prereq+needle)
(HERE/'candidate.patch').write_text(''.join([
 diff('A43_PANEL_SENTENCES.md',a43),
 diff('A44_PANEL_SENTENCES_2.md',a44),
 diff('packages/spine/tests/test_console_panel_sentences.py',(HERE/'test_console_panel_sentences.py').read_text()),
 diff('tools/console_strings.cjs',(HERE/'console_strings.cjs').read_text()),
 diff('design/console/COPY_CATALOG.json',(HERE/'COPY_CATALOG.json').read_text()),
 diff('.github/workflows/ai-code-gates.yml',workflow),
]))
# Source/copy application is separate from the authority/guard/dependency diff.
(HERE/'product-cure.patch').write_text(''.join([
 diff('web/src/console/CaseRoom.tsx',p['proposed_sources']['CaseRoom.tsx']),
 diff('web/src/console/ConsoleShell.tsx',(HERE/'ConsoleShell.tsx').read_text()),
 diff('web/src/console/ConsoleShell.test.tsx',(HERE/'ConsoleShell.test.tsx').read_text()),
]))
