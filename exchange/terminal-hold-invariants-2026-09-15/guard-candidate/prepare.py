"""Copy only the two reviewed source dependencies and apply the lock delta."""
from pathlib import Path
import hashlib,json
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
manifest=json.loads((ROOT/'exchange/r6-holds-review-binding-2026-09-14/source-manifest.json').read_text())
for name in ('packages/spine/console/holds_review.py','packages/spine/notify/notice_action_review.py',
             'packages/spine/api/console_api.py','packages/spine/tests/test_holds_review.py',
             'packages/spine/tests/test_console_holds.py'):
    item=manifest['files'][name];original=(ROOT/item['candidate_path']).read_bytes()
    assert hashlib.sha256(original).hexdigest()==item['candidate_sha256']
    text=original.decode()
    if name.endswith(('/holds_review.py','/notice_action_review.py')):
        text=text.replace('from packages.spine.tenancy import assert_session_tenant',
            'from packages.spine.terminal_holds import lock_hold_cards\nfrom packages.spine.tenancy import assert_session_tenant')
    if name.endswith('/holds_review.py'):
        needle='        # Existing staging FKs reference the immutable literal table and tenant.'
        text=text.replace(needle,"""        if act != 'stale_resolve':
            hidden['parent'] = lock_hold_cards(cur, tenant_id=tenant_id,
                card_ids=[target['audience']['card_id']])
"""+needle)
    elif name.endswith('/notice_action_review.py'):
        start=text.index("            if act == 'approve':\n                # Acquire the approval FK lock")
        end=text.index("            if act == 'approve' and terms['harm_correction']:",start)
        text=text[:start]+"""            hidden['parent'] = lock_hold_cards(cur, tenant_id=tenant_id,
                card_ids=[terms['card_id']])
"""+text[end:]
    elif name.endswith('/console_api.py'):
        text=text.replace('locked_actor, APPROVAL_REFUSED)', 'locked_actor, APPROVAL_REFUSED, REFUSAL_REFUSED)')
        start=text.index('def _notice_review_or_act(');end=text.index('@router.post',start)
        body=text[start:end]
        needle='        except ValueError as e:'
        body=body.replace(needle,"""        except psycopg.errors.CheckViolation as e:
            if e.diag.constraint_name not in ('card_hold_i1','card_hold_i5','card_hold_i6'):
                raise
            raise HTTPException(status_code=409, detail=(
                APPROVAL_REFUSED if act == 'approve' else REFUSAL_REFUSED)) from None
"""+needle)
        text=text[:start]+body+text[end:]
    elif name.endswith('/test_holds_review.py'):
        text=text.replace('    _sign_in = Holds._sign_in', '    _sign_in = Holds._sign_in\n    _post = Holds._post')
        text=text.replace('test_existing_terminal_advisory_hold_witness_remains_explicit',
                          'test_existing_terminal_hold_witness_now_refuses')
        text=text.replace('# This is the existing known defect witness, not acceptance of that defect.',
                          '# The predecessor defect witness now requires the committed-state floor.')
        text=text.replace('test_TWO_OF_THE_FOUR_HOLDS_ARE_ADVISORY_AND_THE_STORE_LETS_A_CARD_PAST_THEM',
                          'test_cross_table_terminal_holds_refuse_and_roll_back')
    else:
        import ast
        tree=ast.parse(text);cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='Holds')
        node=next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name=='test_TWO_OF_THE_FOUR_HOLDS_ARE_ADVISORY_AND_THE_STORE_LETS_A_CARD_PAST_THEM')
        lines=text.splitlines(keepends=True)
        lines[node.lineno-1:node.end_lineno]=['''    def test_cross_table_terminal_holds_refuse_and_roll_back(self):
        """The preserved predecessor allowed this terminal; the DB floor refuses."""
        self._sign_in()
        card=self._card(base="triage_review")
        self._audience(card);self._live_notice(card)
        before=self._holds(card)
        self.assertEqual((len(before["unserved"]),len(before["in_flight"])),(1,1))
        response=self._post(f"/api/console/cards/{card}/not-campus",
            json={"reason":"Outside the campus responsibility."})
        self.assertEqual(response.status_code,409,response.text)
        self.assertEqual(self.conn.execute("SELECT base FROM spine.cards WHERE card_id=%s",(card,)).fetchone(),("triage_review",))
        self.assertEqual(self.conn.execute("SELECT count(*) FROM spine.event_staging WHERE card_id=%s AND literal='report.dispositioned'",(card,)).fetchone()[0],0)
        after=self._holds(card)
        self.assertEqual((len(after["unserved"]),len(after["in_flight"])),(1,1))
''']
        text=''.join(lines)
    path=HERE/'files'/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(text)
