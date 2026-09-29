

class GovernedHandoffCutCPagingAndStarvation(unittest.TestCase):
    """PR-117 Cut C, family 5: C-W15 (and its explicit acceptance half) and C-W29.

    Pages owed by emergency episodes (plan v2 §6, pass 5) need no calendar
    window, and work nobody can move never occupies the batch that a new
    episode needs (§3.1, B3). Owner DSN. The on-call contact is an
    owner-labelled fixture row, as B's own page tests write it. The 30-minute
    stale half is `acceptance_…`, outside default discovery (PR-97, PR-110):
    the sealed 1800-s shard cannot carry it.
    """
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        handoff_isolated_store_fixture(self)

    _second_tenant = GovernedHandoffCutBRemaining._second_tenant

    def _oncall(self, ref):
        self.conn.execute('INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) VALUES(%s,%s)',
                          (db_util.TENANT, ref))

    def _paged_manual_episode(self):
        """A campus with no artifact and an on-call contact: discovery makes
        the card artifact_missing (absorbing), which is owed a page at once."""
        self._oncall('fictional-handoff-oncall')
        _, card = cutc_card(self)
        path, fake = cutc_fake(self)
        return card, fake, cutc_beat(self, fake, 'fictional-cutc-w15')

    def test_C_W15_emergency_pages_need_no_calendar_window(self):
        """C-W15 — F9 and Contract §4's page rule ("without calendar_window/
        business-hour predicates"); plan v2 §6.

        Failure modes: an owed emergency page waits for a window seam (B's
        page organ is window-gated and never pages this subject); a campus
        with no on-call contact fabricates a page; a later configuration
        never pages. window_at=None throughout: (a) a manual episode with
        on-call configured → exactly one `emergency_handoff` page bound to
        the episode (`recorded_seam`), while the incumbent page organ reports
        `unconfigured`; (b) no on-call → `unconfigured_contact` and no page,
        then configured → one page. Death after C's ACK before paging (F9)
        is this same property: the page is owed on the next beat.
        σ: move the page pass behind `window_at` → asserts on STATE (a).
        Role: owner DSN. First RED on B: "one emergency page" (0).
        """
        card, fake, out = self._paged_manual_episode()
        pages, episode = cutc_pages(self), cutc_episode(self, card) or {}
        self.assertEqual(len(pages), 1, out)
        self.assertEqual((pages[0]['subject_id'], pages[0]['card_id']), (episode['episode_id'], card))
        self.assertEqual((episode['page_id'], episode['page_status']), (pages[0]['page_id'], 'recorded_seam'))
        self.assertIn('unconfigured', out['page'])
        campus = self._second_tenant()
        with cutc_on(self, campus):
            _, other = cutc_card(self)
            other_path, other_fake = cutc_fake(self)
            first = cutc_beat(self, other_fake, 'fictional-cutc-w15')
            self.assertEqual(((cutc_episode(self, other) or {}).get('page_status'), cutc_pages(self)),
                             ('unconfigured_contact', []), first)
            self._oncall('fictional-later-oncall')
            later = cutc_beat(self, other_fake, 'fictional-cutc-w15')
            pages, episode = cutc_pages(self), cutc_episode(self, other)
            self.assertEqual(len(pages), 1, later)
            self.assertEqual((episode['page_id'], episode['page_status']), (pages[0]['page_id'], 'recorded_seam'))

    def acceptance_C_W15c_an_unacknowledged_emergency_page_seals_stale_without_a_window(self):
        """C-W15(c) — explicit acceptance (PR-97): the real 30-minute ack clock.

        Failure modes: stale sealing of an emergency page waits for a window,
        never fires, or fires twice. A manual episode is paged (window_at
        None); after the unchanged `oncall_page_ack` deadline passes on the
        database clock, one beat seals it stale — one `page.stale_escalated`
        fact — and a further beat adds nothing.
        σ: omit the performer's emergency stale step → asserts on STATE.
        Role: owner DSN. Real wait: ~1800 s (bound 1850 s).
        First RED on B: "one emergency page" (0), before any wait.
        """
        card, fake, out = self._paged_manual_episode()
        pages = cutc_pages(self)
        self.assertEqual(len(pages), 1, out)
        cutc_until(self, 'SELECT clock_timestamp()>ack_deadline FROM spine.pages WHERE tenant_id=%s AND page_id=%s',
                   (db_util.TENANT, pages[0]['page_id']), 1850, 'the unchanged thirty-minute page deadline')
        stale = ("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s AND literal='page.stale_escalated' "
                 "AND payload->>'page_id'=%s")
        late = cutc_beat(self, fake, 'fictional-cutc-w15c')
        self.assertEqual(self.conn.execute(stale, (db_util.TENANT, pages[0]['page_id'])).fetchone()[0], 1, late)
        self.assertIsNotNone(cutc_pages(self)[0]['stale_sealed_at'])
        again = cutc_beat(self, fake, 'fictional-cutc-w15c')
        self.assertEqual(self.conn.execute(stale, (db_util.TENANT, pages[0]['page_id'])).fetchone()[0], 1, again)

    def _twenty_absorbing(self, fake):
        """Twenty real web reports, rendered and folded, on a campus with no
        artifact; one beat discovers all twenty (one batch of 20) as
        artifact_missing, an absorbing reason."""
        for _ in range(20):
            handoff_web(self)
        handoff_fold(self)
        cutc_beat(self, fake, 'fictional-cutc-w29')

    def _admits_again(self, tenants):
        """The intake damper admits 20 unverified member_web reports per 60 s
        per campus (B's `ADMISSION`); a 21st report inside that window is
        queued, not admitted. Wait, on the damper's own count, until each
        campus admits again."""
        from packages.spine.intake.damper import ADMISSION, window_counts
        deadline = time.monotonic() + 90
        for tenant in tenants:
            with cutc_on(self, tenant):
                while window_counts(self.conn, tenant_id=tenant, source_channel='member_web')[0] >= ADMISSION['unverified_per_window']:
                    if time.monotonic() > deadline:
                        self.fail('bound reached: the intake damper did not admit a 21st report within 90 s')
                    time.sleep(0.5)

    def test_C_W29_twenty_absorbing_episodes_do_not_starve_a_new_one(self):
        """C-W29 — R20, starvation (plan v2 §3.1, B3), both variants.

        Failure modes: a single bounded selection over all open episodes,
        ordered by age, is filled by twenty episodes nobody can move, so a
        new eligible emergency is neither dispatched nor paged. Campus A:
        twenty absorbing artifact_missing episodes (real producers, one
        beat), then a ratified artifact and a 21st report: one beat
        dispatches the 21st — one receipt — while the twenty stay manual.
        Campus B, the adapter=None variant with an on-call contact: the 21st
        becomes adapter_missing and is paged, and the twenty are paged too —
        21 pages, one per episode. The 21st report must wait out B's intake
        damper (20 member_web admissions per 60 s per campus), so both
        campuses share that one ~60-s wait.
        σ (door 4659 A9, one hunk of v2): drop pass 4's
        `h.phase IN ('queued','awaiting_human')`, so the twenty older manual
        episodes take the batch → asserts on STATE.
        Role: owner DSN. Real wait: the damper's ~60-s window.
        First RED on B: "one receipt for the 21st" (0), after the wait.
        """
        path, fake = cutc_fake(self)
        self._twenty_absorbing(fake)
        other = self._second_tenant()
        with cutc_on(self, other):
            self._oncall('fictional-handoff-oncall')
            self._twenty_absorbing(None)
        self._admits_again([db_util.TENANT, other])
        cutc_ratify(self)
        _, card = cutc_card(self)
        out = cutc_beat(self, fake, 'fictional-cutc-w29')
        receipts, _ = cutc_store(path, db_util.TENANT)
        self.assertEqual([r['request']['episode_id'] for r in receipts],
                         [(cutc_episode(self, card) or {}).get('episode_id')], out)
        census = ('SELECT phase,manual_reason,count(*) FROM spine.emergency_handoffs WHERE tenant_id=%s '
                  'AND card_id<>%s GROUP BY 1,2')
        self.assertEqual(self.conn.execute(census, (db_util.TENANT, card)).fetchall(),
                         [('manual_required', 'artifact_missing', 20)])
        with cutc_on(self, other):
            cutc_ratify(self)
            _, other_card = cutc_card(self)
            late = cutc_beat(self, None, 'fictional-cutc-w29')
            episode = cutc_episode(self, other_card) or {}
            self.assertEqual((episode.get('phase'), episode.get('manual_reason')),
                             ('manual_required', 'adapter_missing'), late)
            pages = cutc_pages(self)
            self.assertIn(episode['episode_id'], [p['subject_id'] for p in pages])
            self.assertEqual((len(pages), len({p['subject_id'] for p in pages})), (21, 21))
            self.assertEqual(self.conn.execute(census, (other, other_card)).fetchall(),
                             [('manual_required', 'artifact_missing', 20)])
