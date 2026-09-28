from pathlib import Path
p=Path('packages/spine/api/console_api.py')
s=p.read_text()
old='''        yield conn
    finally:
        conn.close()
'''
new='''        yield conn
    except psycopg.errors.CheckViolation as exc:
        # Includes a performer's final outer COMMIT, after nested savepoints
        # returned. Match schema identity, never echo database row values.
        if exc.diag.constraint_name not in {
                "card_hold_consistency", "card_hold_context"}:
            raise
        raise HTTPException(status_code=409, detail=_a_refusal(exc)) from None
    except psycopg.errors.SerializationFailure:
        # A relevant child really writes its parent tuple: an older snapshot
        # must abort. Never replay a named human's act automatically.
        raise HTTPException(
            status_code=409,
            detail="the card changed while this act was being recorded. "
                   "Nothing was written. Refresh the card before acting again.") from None
    finally:
        conn.close()
'''
assert s.count(old)==1
p.write_text(s.replace(old,new))
p=Path('packages/spine/tests/test_lifecycle.py');s=p.read_text()
start=s.index('                with self.conn.cursor() as cur:',s.index('    def test_an_APPROVED_notice_on_a_card_OFF_the_live_span'))
end=s.index('\n\n\nif __name__',start)
body=s[start:end]
s=s[:start]+'''                # PR-42: this state is now uncommittable. Retain the real
                # rail guard witness in a rollback-only enclosing transaction;
                # _would_arm already supports a nested savepoint. Direct-store
                # tests separately require each final commit to refuse.
                with self.conn.transaction(force_rollback=True):
'''+''.join('    '+line+'\n' for line in body.splitlines()).rstrip('\n')+s[end:]
p.write_text(s)
p=Path('packages/spine/tests/test_terminal_organ.py');s=p.read_text()
old='''        live = self._card(conn, tenant, "resolved_pending_proof")
        self._notice(conn, tenant, live, "notice_active")
        unserved = self._card(conn, tenant, "resolved_pending_proof")
        with conn.cursor() as cur:
            cur.execute("INSERT INTO spine.audiences (tenant_id, card_id, "
                        "audience_idx) VALUES (%s,%s,0)", (tenant, unserved))
'''
new='''        # PR-42: pending-proof plus owed/live children cannot commit. The
        # full beat still runs on valid rows (these two held by the permitted
        # pending-proof overlay); below, the real terminal organ reads each
        # child clause without that overlay in a rollback-only transaction.
        live = self._card(conn, tenant, "resolved_pending_proof", overlay="engaged")
        unserved = self._card(conn, tenant, "resolved_pending_proof", overlay="engaged")
'''
assert s.count(old)==1;s=s.replace(old,new)
needle='''             engaged: "resolved_pending_proof", control: "resolved"})
'''
append='''
        with conn.transaction(force_rollback=True):
            conn.execute("UPDATE spine.cards SET overlay='none' WHERE "
                         "tenant_id=%s AND card_id IN (%s,%s)", (tenant, live, unserved))
            self._notice(conn, tenant, live, "notice_active")
            with conn.cursor() as cur:
                cur.execute("INSERT INTO spine.audiences (tenant_id, card_id, "
                            "audience_idx) VALUES (%s,%s,0)", (tenant, unserved))
            guarded = worker._terminal(conn, tenant_id=tenant, sign=self.sign,
                                       trusted_ca_pem=self.ca)
            self.assertEqual(guarded["resolved"], 0)
            self.assertEqual(
                {h["card_id"]: (h["layer"], h["detail"])
                 for h in guarded["held"] if h["card_id"] in (live, unserved)},
                {live: ("guard", "seal_proof"), unserved: ("guard", "seal_proof")})
            self.assertEqual(conn.execute(
                "SELECT overlay FROM spine.cards WHERE card_id IN (%s,%s)",
                (live, unserved)).fetchall(), [("none",), ("none",)])
        self.assertEqual(conn.execute(
            "SELECT count(*) FROM spine.audiences WHERE card_id IN (%s,%s)",
            (live, unserved)).fetchone()[0], 0, "temporary contradictions escaped rollback")
'''
assert s.count(needle)==1;s=s.replace(needle,needle+append)
p.write_text(s)
