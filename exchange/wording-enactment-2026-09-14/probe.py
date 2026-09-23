"""Maker-only, non-gating probe. No product writes and no runtime providers.

Loads the candidate with its intended repo path, redirects only its two candidate
artifacts, and compares the current source against in-memory copy changes. It
never fabricates semantic reviews: the unreviewed routine catalog must refuse.
"""
import importlib.util
import json
from pathlib import Path
import subprocess
import types
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
TARGET = REPO / 'packages/spine/tests/test_console_panel_sentences.py'

def load(path, name):
    module = types.ModuleType(name)
    module.__file__ = str(TARGET)
    exec(compile(path.read_text(), str(path), 'exec'), module.__dict__)
    return module

old = load(TARGET, 'old_guard')
candidate = load(HERE / TARGET.name, 'candidate_guard')
candidate._SCANNER = HERE / 'console_strings.cjs'
candidate._CATALOG = HERE / 'COPY_CATALOG.json'
original_sources = {n: old.source(n) for n in old.ruled_surfaces()}
proposed_sources = dict(original_sources)
case = proposed_sources['CaseRoom.tsx']
case = case.replace('Audience evidence for this approval', 'Audience summary')
case = case.replace('Owner: {review.owner_ref}. Criteria: {review.view.criteria_version}.',
    'Notice owner: {review.owner_ref}. Criteria version: {review.view.criteria_version}.')
case = case.replace('Restricted audience evidence is not available in this view.',
    'This view does not show restricted audience details.')
for key, needle in [
    ('review:summary', '<summary>Audience summary</summary>'),
    ('review:attribution', '<p>Notice owner: {review.owner_ref}. Criteria version: {review.view.criteria_version}.</p>'),
    ('review:limit', '<p>This view does not show restricted audience details.</p>'),
]:
    case = case.replace(needle, '{/* COPY '+key+' · D10-RAT 2026-09-14 */}\n        '+needle)
case = case.replace('        Reload review\n', '        {/* COPY review:reload · D10-RAT 2026-09-14 */}\n        Reload review\n')
case = case.replace("      if (!response.ok) throw new Error(body?.detail || 'The review is unavailable.')",
    "      // COPY review:unavailable · D10-RAT 2026-09-14\n      if (!response.ok) throw new Error(body?.detail || 'The review is unavailable.')")
case = case.replace("        throw new Error('The review could not be verified. Reload it before approving.')",
    "        // COPY review:invalid · D10-RAT 2026-09-14\n        throw new Error('The review could not be verified. Reload it before approving.')")
proposed_sources['CaseRoom.tsx'] = case
proposed_sources['ConsoleShell.tsx'] = (HERE / 'ConsoleShell.tsx').read_text()
candidate.source = lambda name: proposed_sources[name]

class ParserWitnesses(unittest.TestCase):
    def test_actual_projection_is_code_not_prose(self):
        self.assertTrue(any('const reviewedNotice:' in s for s in old.human_strings(original_sources['CaseRoom.tsx'])))
        self.assertFalse(any('const reviewedNotice:' in s for s in candidate.human_strings(original_sources['CaseRoom.tsx'])))

    def test_error_fallback_was_missed_and_is_now_seen(self):
        body = "function Read() { throw new Error(body?.detail || 'The review is unavailable.') }"
        self.assertEqual([], old.human_strings(body))
        self.assertIn('The review is unavailable.', candidate.human_strings(body))

    def test_local_constant_helper_and_state_cannot_hide_new_copy(self):
        variants = [
            "const words = 'Unreviewed words.'; function View(){ return <p>{words}</p> }",
            "function words(){return 'Unreviewed words.'}; function View(){return <p>{words()}</p>}",
            "function View(){const [words,setWords]=useState(''); function press(){setWords('Unreviewed words.')}; return <p>{words}</p>}",
            "function View(){const words=[];words.push('Unreviewed words.');return <p>{words.join(' ')}</p>}",
            "let words='';words='Unreviewed words.';function View(){return <p>{words}</p>}",
            "function View(){return <p>{format('Unreviewed words.')}</p>}",
            "const missing='Unreviewed words.'; function View(){throw new Error(body?.detail ?? missing)}",
        ]
        for body in variants:
            with self.subTest(body=body):
                self.assertIn('Unreviewed words.', candidate.human_strings(body))

    def test_attributes_branches_and_literals_after_concatenation(self):
        for attr in ('aria-label', 'aria-description', 'title', 'placeholder', 'alt', 'said', 'tier', 'label', 'onLabel', 'data-guidance'):
            body = f'function View(){{return <p {attr}="Unreviewed words."/>}}'
            self.assertIn('Unreviewed words.', candidate.human_strings(body))
        body = "function View(){throw new Error('First clause ' + 'unreviewed second clause.')}"
        self.assertIn('unreviewed second clause.', candidate.human_strings(body))
        self.assertIn('Unreviewed words.', candidate.human_strings("function View(){setRefused(ok ? detail : 'Unreviewed words.')}"))

    def test_types_and_comments_cannot_supply_copy(self):
        body = "type T='Not visible words'; // Other absent words\nfunction View(){return <p>Visible words</p>}"
        self.assertEqual(['Visible words'], candidate.human_strings(body))
        url = 'function View(){return <p>Read https://example.edu/help</p>}'
        self.assertIn('Read https://example.edu/help', candidate.human_strings(url))

    def test_production_parse_failure_refuses(self):
        with self.assertRaisesRegex(AssertionError, 'invalid TSX'):
            candidate.human_strings('function View(){return <p>Not closed')

    def test_per_surface_whole_piece_and_count_control(self):
        allowed = candidate.surface_fragments()
        self.assertIn('Delivery honesty', allowed['CaseRoom.tsx'])
        self.assertNotIn('Delivery honesty', allowed['Quarantine.tsx'])
        found = 0
        for name, text in proposed_sources.items():
            for said in candidate.human_strings(text):
                found += 1
                self.assertTrue(said in allowed[name] or (name == 'ConsoleShell.tsx' and said in candidate.shell_pieces()), (name, said))
        self.assertEqual(155 + sum(e['scan_units'] for e in candidate.catalog()), found)

    def test_routine_entries_without_real_independent_reviews_refuse(self):
        for entry in candidate.catalog():
            if entry['authority'] == 'reviewed-routine':
                with self.assertRaisesRegex(AssertionError, 'two independent semantic approvals'):
                    candidate.validate_entry(entry)

if __name__ == '__main__':
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(ParserWitnesses))
    counts = {name: len(candidate.human_strings(text)) for name, text in proposed_sources.items()}
    print(json.dumps({'candidate_counts': counts, 'candidate_total': sum(counts.values()),
                      'routine_reviews': 'pending; refusal required'}, indent=2))
    raise SystemExit(not result.wasSuccessful())
