"""Read-only candidate overlay; never applies a patch or installs evidence."""
import runpy,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASE=HERE.parent
base=runpy.run_path(str(BASE/'probe.py'))
REPO=base['REPO']
candidate=types.ModuleType('v2_guard')
candidate.__file__=str(base['TARGET'])
exec(compile((HERE/'test_console_panel_sentences.py').read_text(),str(HERE/'test_console_panel_sentences.py'),'exec'),candidate.__dict__)
candidate._SCANNER=HERE/'console_strings.cjs'
candidate._CATALOG=HERE/'COPY_CATALOG.json'
candidate.source=lambda name:base['proposed_sources'][name]
