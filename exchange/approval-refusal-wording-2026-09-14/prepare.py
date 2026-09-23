"""Prepare a two-file delta; never edit the frozen product sources."""
import difflib
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCES = ("packages/spine/notify/compose.py",
           "packages/spine/tests/test_approval_review.py")


def replace_once(source, old, new):
    assert source.count(old) == 1, (old, source.count(old))
    return source.replace(old, new)


original = {path: (ROOT / path).read_text() for path in SOURCES}
changed = dict(original)
changed[SOURCES[0]] = replace_once(original[SOURCES[0]],
    'raise ValueError("The notice or its audience changed after your "\n'
    '                             "review. Nothing was approved. Review it again "\n'
    '                             "before confirming.")',
    'raise ValueError("This review cannot be used for this approval. "\n'
    '                             "This attempt did not record an approval. "\n'
    '                             "Review it again before confirming.")')

tests = original[SOURCES[1]]
tests = replace_once(tests,
    '    def _assert_unsigned(self, card, notice):',
    '    def _assert_unusable_review(self, response):\n'
    '        self.assertEqual(response.status_code, 409, response.text)\n'
    '        self.assertEqual(response.json()["detail"],\n'
    '                         "This review cannot be used for this approval. "\n'
    '                         "This attempt did not record an approval. "\n'
    '                         "Review it again before confirming.")\n\n'
    '    def _assert_unsigned(self, card, notice):')
tests = replace_once(tests,
    '''        _first_card, first = self._drafted()
        second_card, second = self._drafted()
        self.assertEqual(self._sign_in().status_code, 200)
        refused = self._approve(second, self._review(first))
        self.assertEqual(refused.status_code, 409, refused.text)
        self._assert_unsigned(second_card, second)
''',
    '''        first_card, first = self._drafted()
        second_card, second = self._drafted()
        self.assertEqual(self._sign_in().status_code, 200)
        first_review = self._review(first)
        approved = self._approve(first, first_review)
        self.assertEqual(approved.status_code, 200, approved.text)
        retained = self.conn.execute(
            "SELECT approval_id, artifact FROM spine.approvals "
            "WHERE tenant_id=%s AND card_id=%s",
            (fixtures.T1, first_card)).fetchall()
        self.assertEqual(len(retained), 1)
        refused = self._approve(second, first_review)
        self._assert_unsigned(second_card, second)
        # A successful, unrelated approval survives this refused attempt.
        self.assertEqual(self.conn.execute(
            "SELECT approval_id, artifact FROM spine.approvals "
            "WHERE tenant_id=%s AND card_id=%s",
            (fixtures.T1, first_card)).fetchall(), retained)
        self._assert_unusable_review(refused)
''')
tests = replace_once(tests,
    '''            self.assertEqual(self._approve(notice, review).status_code, 409)
            fresh = self._review(notice)
            self.assertEqual(fresh["view"], review["view"])
            self.assertEqual(self._approve(notice, fresh).status_code, 200)
''',
    '''            refused = self._approve(notice, review)
            self._assert_unsigned(card, notice)
            fresh = self._review(notice)
            self.assertEqual(fresh["view"], review["view"])
            # Key rotation changed the binding, not the notice or audience.
            self._assert_unusable_review(refused)
            self.assertEqual(self._approve(notice, fresh).status_code, 200)
''')
tests = replace_once(tests,
    '''        self.assertEqual(self._sign_in(handle="ops-lead").status_code, 200)
        refused = self._approve(notice, review)
        self.assertEqual(refused.status_code, 409, refused.text)
        self._assert_unsigned(card, notice)
''',
    '''        self.assertEqual(self._sign_in(handle="ops-lead").status_code, 200)
        refused = self._approve(notice, review)
        self._assert_unsigned(card, notice)
        self.assertEqual(self._review(notice)["view"], review["view"])
        self._assert_unusable_review(refused)
''')
tests = replace_once(tests,
    'with self.assertRaisesRegex(ValueError, "Nothing was approved"):',
    'with self.assertRaisesRegex(\n'
    '                        ValueError, "This attempt did not record an approval"):' )
changed[SOURCES[1]] = tests
diff = []
manifest = {}
for path in SOURCES:
    target = HERE / "candidate" / Path(path).name
    target.write_text(changed[path])
    diff.extend(difflib.unified_diff(original[path].splitlines(keepends=True),
                                   changed[path].splitlines(keepends=True),
                                   fromfile="a/"+path, tofile="b/"+path))
    manifest[path] = {
        "source_sha256": hashlib.sha256(original[path].encode()).hexdigest(),
        "candidate_sha256": hashlib.sha256(changed[path].encode()).hexdigest()}
payload = ''.join(diff).encode()
(HERE / "candidate.patch").write_bytes(payload)
(HERE / "source-manifest.json").write_text(json.dumps({
    "files": manifest, "patch_sha256": hashlib.sha256(payload).hexdigest()
}, indent=2)+"\n")
print(json.dumps(manifest, indent=2))
