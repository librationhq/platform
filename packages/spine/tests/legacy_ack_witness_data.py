"""6151 prospective inert legacy/current ACK data checks. ALL BEHAVIOR UNRUN.

This module imports only stdlib and reads no paths, environment or modules.
A successful check establishes supplied-data consistency, never DB execution,
native custody, installed catalog completeness, phase qualification or authority.
Retain the exact historical bytes separately; expected context/commitment must
come from independently qualified retention, not be derived from those bytes.
The copied historical contract deliberately leaves frozen6138/6089 untouched.
"""
from datetime import datetime, timedelta, timezone
import hashlib
import json
import uuid

_OLD_CORE = 'd6bd56f67ed452a79deb751dd678a35a2fc6a0e2e0ac4b75c7c9c9d14f1fd562'
_TENANCY = '8a116a7e9e44466a6a98cfa536f26842429a2e69e4fc1dfc7bbcb88d94afda24'
_POLICY = 'fictional-6047-legacy'
_PRIMARY, _BACKUP = 'fictional-legacy-primary', 'fictional-legacy-backup'
_RELATIONS = ('tenants','operators','cards','escalation_tasks','pages','event_staging',
              'retention_clocks','retention_pauses','paging_deliveries',
              'paging_delivery_attempts','paging_manual_fallbacks')

_SEED_KEYS = {'format','cohort','tenant','page','kind','subject','primary','backup',
              'clock','prepared_at','created_ids','creation','sources','writer',
              'commit_returns'}

_PINS = {
    'packages.spine.paging': '48f60d0db8489b607fa2e5a8b6ab0ab7754257ca79530c3425e0679917fe8a95',
    'packages.spine.paging_delivery': 'd6bd56f67ed452a79deb751dd678a35a2fc6a0e2e0ac4b75c7c9c9d14f1fd562',
    'packages.spine.reasons': '0ff984fe38264793bc4f9cba3f7ed12436f51ab33514a0abfda49aa7f90e411f',
    'packages.spine.tenancy': '8a116a7e9e44466a6a98cfa536f26842429a2e69e4fc1dfc7bbcb88d94afda24',
    'packages.spine.tests.prepared_ack_qualification_fixture': '28642e5adac392baadb48cb50ff566160577a1265294bcad135012713bec4fba',
}

_ORIGINAL_COUNTS = {
    'tenants': 1, 'operators': 2, 'cards': 1, 'escalation_tasks': 1,
    'pages': 1, 'event_staging': 1, 'retention_clocks': 1,
    'retention_pauses': 0, 'paging_deliveries': 0,
    'paging_delivery_attempts': 0, 'paging_manual_fallbacks': 0,
}

_KEYS = {'format', 'sources', 'original', 'after_ack', 'after_refusal',
         'ack_call_returned', 'refusal', 'authenticated_process_evidence',
         'current_cutover'}

_FORMAT = 'historical_legacy_ack_witness_v1'
_SEED_FORMAT = 'historical_paging_seed_v1'
_CONFLICT = 'legacy ACK requires the coordinated integration join'
_HISTORICAL_FIXTURE = '648f641057d5cd26af02b49ebeca5dd1c16f00e69ff9921590956a8aebc07bae'
_CONTEXT_KEYS = {'core_sha256', 'tenancy_sha256', 'helper_sha256', 'lifetime', 'module_lifetime_id'}

class SeedRefused(ValueError):
    pass


class WitnessRefused(SeedRefused):
    pass

def _time(value):
    try:
        result = datetime.fromisoformat(value)
        if result.tzinfo is None or result.utcoffset() is None: raise ValueError()
        return result.astimezone(timezone.utc)
    except (ValueError, TypeError):
        raise SeedRefused('aware timestamp evidence required') from None


def _sha(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),
                                     ensure_ascii=True).encode()).hexdigest()


def _validate_seed(seed):
    try:
        if not isinstance(seed,dict) or set(seed) != _SEED_KEYS or seed['format'] != _SEED_FORMAT:
            raise SeedRefused('exact seed shape required')
        cohort = seed['cohort']
        if cohort not in ('prepared','unprepared'): raise SeedRefused('explicit created cohort required')
        for key in ('tenant','page','subject','clock'):
            if str(uuid.UUID(seed[key])) != seed[key] or seed['created_ids'][key] != seed[key]:
                raise SeedRefused('actual creation UUID binding required')
        for key in ('card','fact'): uuid.UUID(seed['created_ids'][key])
        if seed['kind'] != 'escalation_task' or (seed['primary'],seed['backup']) != (_PRIMARY,_BACKUP):
            raise SeedRefused('closed fictional seed subject/seats required')
        expected = ['seed_transaction']+(['prepare_transaction'] if cohort=='prepared' else [])+['snapshot_transaction']
        if seed['commit_returns'] != expected: raise SeedRefused('all producer COMMIT responses required')
        if seed['sources']['core_sha256'] != _OLD_CORE or seed['sources']['tenancy_sha256'] != _TENANCY:
            raise SeedRefused('historical source identity mismatch')
        _check_rows(seed,seed['writer'])
    except (KeyError,TypeError,AttributeError,ValueError,OverflowError) as exc:
        if isinstance(exc,SeedRefused): raise
        raise SeedRefused('malformed seed evidence') from exc


def _check_rows(seed, snapshot):
    if snapshot['cohort'] != seed['cohort'] or snapshot['read_commit_returned'] is not True:
        raise SeedRefused('cohort and successful read COMMIT required')
    authority = snapshot['authority']
    if (authority['current_user'] != 'spine_app' or authority['rolsuper'] is not False or
            authority['rolbypassrls'] is not False or authority['tenant'] != seed['tenant'] or
            authority['row_security'] != 'on' or
            {r['name'] for r in authority['relations']} != set(_RELATIONS) or
            any(not r['rls'] or not r['force_rls'] or r['owns'] for r in authority['relations'])):
        raise SeedRefused('ordinary matching tenant observation required')
    if not snapshot['capture_relations_absent']: raise SeedRefused('pre-capture observation required')
    rows = snapshot['rows']
    for table in ('tenants','cards','escalation_tasks','pages','event_staging','retention_clocks'):
        if len(rows[table]) != 1: raise SeedRefused('one actual row required: '+table)
    root,clock,fact = (rows[k][0] for k in ('pages','retention_clocks','event_staging'))
    creation = seed['creation']
    deadline,expiry = _time(root['ack_deadline']),_time(clock['expires_at'])
    if (str(root['page_id']) != seed['page'] or root['subject_kind'] != seed['kind'] or
            str(root['subject_id']) != seed['subject'] or str(root['card_id']) != seed['created_ids']['card'] or
            root['contact_ref'] != seed['primary'] or root['channel'] != 'seam' or root['acked_at'] is not None or root['acked_by'] is not None or
            str(clock['clock_id']) != seed['clock'] or clock['subject_ref'] != 'page:'+seed['page'] or
            clock['data_class'] != 'delivery_notice' or clock['policy_ref'] != _POLICY or clock['state'] != 'running' or
            expiry != deadline+timedelta(hours=2) or deadline != _time(creation['original_deadline']) or
            expiry != _time(creation['original_expiry']) or _time(root['sent_at']) != _time(creation['sent_at'])):
        raise SeedRefused('original root/clock/deadline/expiry changed')
    if (str(fact['staging_id']) != seed['created_ids']['fact'] or fact['literal'] != 'page.sent' or
            fact['payload']['page_id'] != seed['page'] or fact['payload']['subject_id'] != seed['subject']):
        raise SeedRefused('actual original fact identity required')
    if (rows['tenants'][0]['synthetic'] is not True or
            str(rows['tenants'][0]['tenant_id']) != seed['tenant'] or
            str(rows['cards'][0]['card_id']) != seed['created_ids']['card'] or
            str(rows['escalation_tasks'][0]['task_id']) != seed['subject'] or
            str(rows['escalation_tasks'][0]['card_id']) != seed['created_ids']['card'] or
            rows['escalation_tasks'][0]['kind'] != 'waiting_card' or
            rows['escalation_tasks'][0]['resolved_at'] is not None or
            {r['handle'] for r in rows['operators']} != {_PRIMARY,_BACKUP} or
            not all(r['active'] is True for r in rows['operators']) or
            rows['retention_pauses'] or rows['paging_manual_fallbacks']):
        raise SeedRefused('fictional initial state required')
    policy = snapshot['selected_policy']
    minutes = creation['policy_value']['minutes']
    if type(minutes) is not int or minutes <= 0 or policy != dict(value=creation['policy_value'],version=creation['policy_version']):
        raise SeedRefused('actual selected policy changed; no policy rebind')
    if expiry <= max(_time(snapshot['observed_at']),deadline)+timedelta(minutes=minutes):
        raise SeedRefused('actual remaining backup support unavailable; never renew expiry')
    flow,attempts = rows['paging_deliveries'],rows['paging_delivery_attempts']
    if seed['cohort']=='unprepared':
        if seed['prepared_at'] is not None or creation['attempt_id'] is not None or flow or attempts:
            raise SeedRefused('explicit unprepared creation has contradictory preparation')
    else:
        if len(flow)!=1 or len(attempts)!=1 or seed['prepared_at'] is None:
            raise SeedRefused('actual prepared flow and primary attempt required')
        f,a=flow[0],attempts[0]
        if (str(f['page_id']) != seed['page'] or str(a['page_id']) != seed['page'] or
                str(a['attempt_id']) != creation['attempt_id'] or
                f['backup_ref'] != seed['backup'] or f['primary_ref'] != seed['primary'] or
                str(f['retention_clock_id']) != seed['clock'] or f['retention_policy_ref'] != _POLICY or
                _time(f['original_deadline']) != deadline or _time(f['retention_expires_at']) != expiry or
                f['ack_seconds'] != minutes*60 or f['ack_policy_version'] != creation['policy_version'] or
                _time(f['prepared_at']) != _time(seed['prepared_at']) or
                _time(f['next_due_at']) != deadline or
                _time(f['last_observed_at']) != _time(seed['prepared_at']) or f['phase']!='primary' or
                f['active_slot']!='primary' or a['slot']!='primary' or a['recipient_ref']!=seed['primary'] or
                a['state']!='ready' or _time(a['created_at'])!=_time(seed['prepared_at'])):
            raise SeedRefused('original prepared responsibility/attempt/clock pair changed')


def qualify_pre_capture_seed(seed, observed):
    """Compare actual producer/fresh observations; plain JSON is not authentication."""
    _validate_seed(seed)
    try:
        _check_rows(seed,observed)
        writer=seed['writer']
        if observed['authority']['backend']==writer['authority']['backend']:
            raise SeedRefused('independent fresh backend required')
        if (observed['authority']['database']!=writer['authority']['database'] or
                observed['ledger']!=writer['ledger'] or observed['rows']!=writer['rows'] or
                observed['row_xmins']!=writer['row_xmins'] or
                _time(observed['observed_at']) < _time(writer['observed_at'])):
            raise SeedRefused('fresh durable observation differs from original committed identities/rows/schema')
    except (KeyError,TypeError,AttributeError,ValueError,OverflowError) as exc:
        if isinstance(exc,SeedRefused): raise
        raise SeedRefused('malformed fresh observation') from exc
    # Copy by JSON serialization: a caller cannot later mutate returned evidence
    # through shared seed/snapshot objects. No authentication or OS custody claim.
    return json.loads(json.dumps(dict(format='historical_paging_evidence_v1',
        seed=seed,fresh=observed,fresh_observation_matched=True,
        authenticated_process_evidence=False,seed_rows_sha256=_sha(writer['rows']),
        scope='PUBLIC FICTIONAL qualification output; no install/process/adoption authority',
        remaining=['trusted positive cutover reread under writer fence',
                   'old process termination and distinct current process proof',
                   'exact SQL/ACL installation and retained cohort qualification'])))


def _require(condition, message):
    if not condition:
        raise WitnessRefused(message)


def _xmin_text(value):
    # Actual observers select xmin::text; missing evidence is never filled.
    return isinstance(value, str) and bool(value) and all(
        char in '0123456789' for char in value)


def _check_original_snapshot(seed, snapshot):
    rows, xmins = snapshot['rows'], snapshot['row_xmins']
    _require(isinstance(rows, dict) and isinstance(xmins, dict) and
             set(rows) == set(xmins) == set(_ORIGINAL_COUNTS),
             'closed original row/xmin relation roster required')
    for table, count in _ORIGINAL_COUNTS.items():
        _require(isinstance(rows[table], list) and isinstance(xmins[table], list) and
                 len(rows[table]) == len(xmins[table]) == count and
                 all(isinstance(row, dict) for row in rows[table]),
                 'original row/xmin cardinality required: ' + table)
        # _snapshot selects xmin::text; do not invent or fill missing versions.
        _require(all(_xmin_text(value) for value in xmins[table]),
                 'original xmin text required: ' + table)
    try:
        fact = rows['event_staging'][0]
        payload = fact['payload']
        valid = (fact['staging_id'] == seed['created_ids']['fact'] and
            fact['literal'] == 'page.sent' and fact['tenant_id'] == seed['tenant'] and
            fact['card_id'] == seed['created_ids']['card'] and
            payload == dict(page_id=seed['page'], subject_kind=seed['kind'],
                subject_id=seed['subject'], contact=seed['primary'], channel='seam',
                ack_deadline=payload['ack_deadline'],
                _actor=dict(type='system_job', ref='paging.sweep')) and
            _time(payload['ack_deadline']) ==
                _time(seed['creation']['original_deadline']))
    except (KeyError, TypeError, AttributeError, ValueError, OverflowError) as exc:
        raise WitnessRefused('exact original page.sent relationships required') from exc
    _require(valid, 'exact original page.sent relationships required')


def _check_original(seed, fresh, expected_context):
    # Bind all five nested fields, including the local stage/lifetime labels.
    # Their equality is source-context consistency, never native authentication.
    _require(seed['sources'] == expected_context,
             'complete original historical source context required')
    _require(seed['cohort'] == 'unprepared', 'positive unprepared creation required')
    for snapshot in (seed['writer'], fresh):
        _check_original_snapshot(seed, snapshot)
    _require(fresh['page_staging'] == [dict(
        row=fresh['rows']['event_staging'][0],
        xmin=fresh['row_xmins']['event_staging'][0])],
        'pristine actual original page.sent fact required')


def _check_ack(original, after):
    seed, before = original['seed'], original['fresh']
    _require(set(after) == set(before), 'complete original snapshot shape required')
    _require(after['read_commit_returned'] is True, 'ACK observation COMMIT required')
    for key in ('authority', 'ledger', 'selected_policy', 'cohort', 'capture_relations_absent'):
        _require(after[key] == before[key], 'observation context changed: ' + key)
    old_rows, rows = before['rows'], after['rows']
    _require(set(rows) == set(old_rows), 'complete original relation set required')
    _require(len(rows['pages']) == 1, 'one actual acknowledged root required')
    old, root = old_rows['pages'][0], rows['pages'][0]
    _require({k: v for k, v in root.items() if k not in ('acked_at', 'acked_by')} ==
             {k: v for k, v in old.items() if k not in ('acked_at', 'acked_by')},
             'only the original ACK pair may change')
    _require(root['acked_by'] == seed['primary'], 'original named actor required')
    _require(root['acked_at'] is not None, 'original ACK timestamp required')
    at = _time(root['acked_at'])
    _require(_time(before['observed_at']) <= at <= _time(after['observed_at']),
             'actual ACK must follow original observation and precede its read')
    for table in old_rows:
        if table != 'pages':
            _require(rows[table] == old_rows[table], 'ACK changed unrelated rows: ' + table)
    old_xmins, xmins = before['row_xmins'], after['row_xmins']
    _require(set(xmins) == set(old_xmins), 'complete original xmin observations required')
    for table in old_xmins:
        if table != 'pages':
            _require(xmins[table] == old_xmins[table], 'ACK rewrote unrelated rows: ' + table)
    _require(isinstance(xmins['pages'], list) and len(xmins['pages']) == 1,
             'post-ACK page xmin singleton list required')
    _require(_xmin_text(xmins['pages'][0]), 'post-ACK page xmin text required')
    _require(xmins['pages'] != old_xmins['pages'],
             'separate committed page UPDATE required')
    staged = after['page_staging']
    _require(isinstance(staged, list) and all(
        isinstance(entry, dict) and set(entry) == {'row', 'xmin'} and
        isinstance(entry['row'], dict) for entry in staged),
        'ACK staging row/xmin container required')
    ack = [x for x in staged if x['row']['literal'] == 'page.acknowledged']
    _require(len(ack) == 1, 'one actual legacy ACK fact required')
    _require(_xmin_text(ack[0]['xmin']), 'ACK fact xmin text required')
    _require([x for x in staged if x['row']['literal'] != 'page.acknowledged'] ==
             before['page_staging'], 'original staging facts changed or extra facts appeared')
    fact = ack[0]['row']
    _require(str(uuid.UUID(fact['staging_id'])) == fact['staging_id'] and
             fact['staging_id'] != seed['created_ids']['fact'], 'distinct actual ACK fact identity required')
    _require(fact['tenant_id'] == seed['tenant'] and fact['card_id'] == seed['created_ids']['card'] and
             fact['payload'] == dict(page_id=seed['page'], subject_kind=seed['kind'],
                 subject_id=seed['subject'], _actor=dict(type='human', ref=seed['primary'])),
             'exact original page/subject/card/actor ACK fact required')


def _validate_historical(evidence, expected_context):
    """Validate observed relationships; this cannot authenticate supplied JSON."""
    try:
        _require(isinstance(evidence, dict) and set(evidence) == _KEYS and
                 evidence['format'] == _FORMAT, 'exact witness shape required')
        _require(evidence['sources'] == dict(_PINS, fixture=_HISTORICAL_FIXTURE), 'witness source identity mismatch')
        _require(evidence['ack_call_returned'] is True and
                 evidence['authenticated_process_evidence'] is False and
                 evidence['current_cutover'] is None, 'honest execution/custody boundary required')
        original = evidence['original']
        # Supplied originals must independently meet the same producer contract.
        _check_original(original['seed'], original['fresh'], expected_context)
        _require(original == qualify_pre_capture_seed(original['seed'], original['fresh']),
                 'complete original positive seed evidence required')
        _check_ack(original, evidence['after_ack'])
        _require(evidence['refusal'] == dict(type='Conflict', message=_CONFLICT),
                 'exact historical no-promotion Conflict required')
        first, last = evidence['after_ack'], evidence['after_refusal']
        _require(_time(last['observed_at']) >= _time(first['observed_at']),
                 'refusal observation precedes ACK observation')
        _require({k: v for k, v in first.items() if k != 'observed_at'} ==
                 {k: v for k, v in last.items() if k != 'observed_at'},
                 'preparation refusal changed rows, facts, xmins or observation context')
    except (KeyError, IndexError, TypeError, AttributeError, ValueError, OverflowError) as exc:
        if isinstance(exc, WitnessRefused):
            raise
        raise WitnessRefused('malformed or inconsistent historical witness') from exc


# Fixed schema profile. It is not installed-source/catalog qualification.
ADDITIONS = {'pages': {'paging_birth_xid': None}, 'retention_clocks': {
    'paging_issued_xid': None, 'paging_issued_page_id': None}}
EXTRA_RELATIONS = ('page_ack_contracts', 'paging_preparation_settings',
    'page_source_heads', 'page_source_captures', 'page_source_fact_origins',
    'page_source_emergency_dependencies')
RELATIONS = _RELATIONS + EXTRA_RELATIONS
COMPANION_NULLS = ('birth_origin', 'policy_ref', 'policy_revision',
    'retention_seconds', 'registration_sha256', 'birth_settings_revision',
    'backup_ref', 'retention_clock_id', 'backup_settings_revision', 'issued_xid',
    'last_preparation_visit_at')
CURRENT_PRODUCT_PROFILE = {
    'delivery': 'f0b87cfa4c9fabfacc10f47b17ee49e80ba3e3ae8d9f67395c819a1d9d5f6203',
    'tenancy': '8a116a7e9e44466a6a98cfa536f26842429a2e69e4fc1dfc7bbcb88d94afda24',
    'capture_sql': '87edb0312e80115f5fc0a5c6ea1788b2fa4002c1bb1639cae4a6b3158b246a5f',
    'ack_sql': '56d760251c60f2908201c949d70f4133d259b35497d9c0ccd5e3075142f703bc',
    'preparation_sql': 'a4726965f78bafc689b8833e1f775d6bc124422ca07ed468bfa23a046fe57f05',
    'receipts_sql': '987821ef9ea69c98d2b01168f6522a7042866e44b4cf7fda42c0dc6c7cc24dbd'}
CURRENT_REFUSAL = dict(type='Unconfigured',
    message='page contract refused: paging_ack_unconfigured',
    sqlstate='23514', constraint='paging_ack_unconfigured')
SNAPSHOT_KEYS = {'authority', 'ledger', 'selected_policy', 'rows', 'row_xmins',
    'page_staging', 'observed_at', 'read_commit_returned', 'current_source_profile'}
MAX_HISTORICAL_BYTES = 4 * 1024 * 1024


def _json_copy(value):
    return json.loads(json.dumps(value, allow_nan=False))


def _same_json(left, right):
    # Preserve JSON type as well as value (Python treats True == 1).
    encode = lambda value: json.dumps(value, sort_keys=True, separators=(',', ':'),
        ensure_ascii=True, allow_nan=False)
    return encode(left) == encode(right)


def _sha_text(value):
    return isinstance(value, str) and len(value) == 64 and all(
        c in '0123456789abcdef' for c in value)


def _object(pairs):
    result = {}
    for key, value in pairs:
        _require(key not in result, 'duplicate JSON object key refused')
        result[key] = value
    return result


def _constant(value):
    raise WitnessRefused('nonfinite JSON value refused')


def validate_historical_legacy_ack_data(raw_witness_bytes, expected_context,
                                        retained_commitment):
    """Retained commitment and context are independent caller inputs, not grants.

    Raw bytes are never rewritten or silently substituted. The caller retains
    them outside this decoded copy. No supplied JSON can prove its own custody.
    """
    _require(type(raw_witness_bytes) is bytes and
        0 < len(raw_witness_bytes) <= MAX_HISTORICAL_BYTES,
        'bounded complete historical JSON bytes required')
    _require(isinstance(retained_commitment, dict) and
        set(retained_commitment) == {'bytes', 'SHA256'} and
        type(retained_commitment['bytes']) is int and
        _sha_text(retained_commitment['SHA256']) and
        retained_commitment['bytes'] == len(raw_witness_bytes) and
        retained_commitment['SHA256'] == hashlib.sha256(raw_witness_bytes).hexdigest(),
        'independently retained whole historical byte commitment required')
    try:
        _require(isinstance(expected_context, dict) and
            set(expected_context) == _CONTEXT_KEYS and
            expected_context['core_sha256'] == _OLD_CORE and
            expected_context['tenancy_sha256'] == _TENANCY and
            expected_context['helper_sha256'] ==
                _PINS['packages.spine.tests.prepared_ack_qualification_fixture'] and
            expected_context['lifetime'] == 'historical_pre_capture_only' and
            str(uuid.UUID(expected_context['module_lifetime_id'])) ==
                expected_context['module_lifetime_id'],
            'separately retained complete historical context required')
        evidence = json.loads(raw_witness_bytes.decode('utf-8'),
            object_pairs_hook=_object, parse_constant=_constant)
        _validate_historical(evidence, expected_context)
        return _json_copy(evidence)
    except (UnicodeError, RecursionError, KeyError, TypeError, ValueError,
            AttributeError, OverflowError) as exc:
        if isinstance(exc, WitnessRefused):
            raise
        raise WitnessRefused('malformed or inconsistent historical witness') from exc


def validate_current_sources(sources):
    _require(isinstance(sources, dict) and set(sources) == {'product', 'fixture', 'data'}
        and sources['product'] == CURRENT_PRODUCT_PROFILE and
        _sha_text(sources['fixture']) and _sha_text(sources['data']),
        'exact current source profile required')


def _current_authority(authority, seed, database):
    _require(isinstance(authority, dict) and set(authority) == {
        'current_user', 'session_user', 'rolsuper', 'rolbypassrls', 'row_security',
        'tenant', 'relations', 'schema_owned', 'database', 'backend'},
        'complete current authority observation required')
    rels = authority['relations']
    _require(authority['current_user'] == 'spine_app' and
        isinstance(authority['session_user'], str) and bool(authority['session_user']) and
        authority['rolsuper'] is False and authority['rolbypassrls'] is False and
        authority['row_security'] == 'on' and authority['tenant'] == seed['tenant'] and
        authority['schema_owned'] is False and isinstance(rels, list) and
        len(rels) == len(RELATIONS) and all(isinstance(r, dict) and
            set(r) == {'name', 'rls', 'force_rls', 'owns'} and
            r['rls'] is True and r['force_rls'] is True and r['owns'] is False
            for r in rels) and {r['name'] for r in rels} == set(RELATIONS),
        'ordinary matching current tenant and seventeen FORCE RLS relations required')
    _require(_same_json(authority['database'], database), 'same historical database required')
    backend = authority['backend']
    _require(isinstance(backend, dict) and set(backend) == {'pid', 'started_at'} and
        type(backend['pid']) is int and backend['pid'] > 0,
        'actual current backend observation required')
    _time(backend['started_at'])


def _companion(snapshot, seed):
    rows, versions = snapshot['rows']['page_ack_contracts'], snapshot['row_xmins']['page_ack_contracts']
    _require(len(rows) == 1, 'positive legacy-v1 companion required')
    row = rows[0]
    _require(set(row) == set(COMPANION_NULLS) | {
        'tenant_id', 'page_id', 'contract', 'historical_prepared'},
        'exact fifteen-key companion required')
    _require(row['tenant_id'] == seed['tenant'] and row['page_id'] == seed['page'] and
        row['contract'] == 'legacy-v1', 'positive legacy-v1 companion required')
    _require(row['historical_prepared'] is False and
        all(row[key] is None for key in COMPANION_NULLS),
        'unprepared legacy companion metadata required')
    return dict(row=row, xmin=versions[0])


def validate_current_snapshot(historical, snapshot, sources):
    """Exact fixed-profile equations against latest historical.after_refusal."""
    try:
        seed, old = historical['original']['seed'], historical['after_refusal']
        validate_current_sources(sources)
        _require(isinstance(snapshot, dict) and set(snapshot) == SNAPSHOT_KEYS,
            'exact current snapshot shape required')
        _require(snapshot['read_commit_returned'] is True,
            'current read COMMIT response required')
        _require(snapshot['current_source_profile'] == sources,
            'current snapshot source profile changed')
        _current_authority(snapshot['authority'], seed, old['authority']['database'])
        _require(_time(snapshot['observed_at']) >= _time(old['observed_at']),
            'current observation precedes latest historical state')
        rows, versions = snapshot['rows'], snapshot['row_xmins']
        _require(isinstance(rows, dict) and isinstance(versions, dict) and
            set(rows) == set(versions) == set(RELATIONS),
            'closed current row/xmin relation roster required')
        for table in RELATIONS:
            _require(isinstance(rows[table], list) and isinstance(versions[table], list)
                and len(rows[table]) == len(versions[table]) and
                all(isinstance(row, dict) for row in rows[table]),
                'current row/xmin cardinality required: ' + table)
            _require(all(_xmin_text(x) for x in versions[table]),
                'current xmin text required: ' + table)
        # Check positive membership independently of absence and refusal text.
        _companion(snapshot, seed)
        for table in EXTRA_RELATIONS[1:]:
            _require(rows[table] == [] and versions[table] == [],
                'empty current slice required: ' + table)
        for table in _RELATIONS:
            _require(len(rows[table]) == len(old['rows'][table]),
                'latest historical row cardinality required: ' + table)
            added = ADDITIONS.get(table, {})
            for current, previous in zip(rows[table], old['rows'][table]):
                _require(not (set(previous) & set(added)) and
                    set(current) == set(previous) | set(added),
                    'exact cross-schema row-key union required: ' + table)
                _require(all(current[k] is None for k in added),
                    'declared added columns must remain NULL: ' + table)
                _require(all(_same_json(current[k], value) for k, value in previous.items()),
                    'latest historical row values required: ' + table)
            _require(versions[table] == old['row_xmins'][table],
                'latest historical row versions required: ' + table)
        _require(_same_json(snapshot['page_staging'], old['page_staging']),
            'exact retained associated staging required')
        _require(_same_json(snapshot['ledger'], old['ledger']) and
            _same_json(snapshot['selected_policy'], old['selected_policy']),
            'retained ledger and selected policy required')
        return _json_copy(snapshot)
    except (KeyError, IndexError, TypeError, AttributeError, ValueError, OverflowError) as exc:
        if isinstance(exc, WitnessRefused):
            raise
        raise WitnessRefused('malformed current observation') from exc


def validate_committed_cutover(historical, commitment, cutover, sources):
    """Check observations; external qualification owns real fence/INSERT/custody."""
    _require(isinstance(cutover, dict) and set(cutover) == {'format',
        'historical_commitment', 'current_sources', 'classifier_insert',
        'commit_response_returned', 'committed'}, 'exact committed cutover observations required')
    _require(cutover['format'] == 'legacy_ack_committed_classification_v1' and
        cutover['historical_commitment'] == commitment and
        cutover['current_sources'] == sources and cutover['commit_response_returned'] is True,
        'committed classifier response and retained binding required')
    committed = validate_current_snapshot(historical, cutover['committed'], sources)
    _require(_same_json(cutover['classifier_insert'],
        _companion(committed, historical['original']['seed'])),
        'committed classifier row/version binding required')
    return _json_copy(cutover)


def validate_current_legacy_ack_data(raw_historical, expected_context, commitment,
                                     cutover, evidence):
    historical = validate_historical_legacy_ack_data(raw_historical, expected_context, commitment)
    try:
        _require(isinstance(evidence, dict) and set(evidence) == {'format',
            'historical_commitment', 'historical_source_context', 'original_identities',
            'current_sources', 'cutover_observations', 'before', 'prepare_call',
            'refusal', 'after', 'authenticated_process_evidence', 'qualification'},
            'exact current witness shape required')
        _require(evidence['format'] == 'current_legacy_ack_witness_v1' and
            evidence['authenticated_process_evidence'] is False and
            evidence['qualification'] is None, 'honest current custody boundary required')
        _require(evidence['historical_commitment'] == commitment and
            evidence['historical_source_context'] == expected_context and
            _same_json(evidence['cutover_observations'], cutover),
            'retained historical and cutover inputs required')
        seed = historical['original']['seed']
        _require(evidence['original_identities'] == seed['created_ids'] and
            evidence['prepare_call'] == dict(tenant_id=seed['tenant'], page_id=seed['page'],
                backup_ref=seed['backup'], retention_clock_id=seed['clock']),
            'original creation identity and explicit preparation pair required')
        sources = evidence['current_sources']
        validate_committed_cutover(historical, commitment, cutover, sources)
        before = validate_current_snapshot(historical, evidence['before'], sources)
        committed = cutover['committed']
        _require(_same_json(_companion(before, seed), cutover['classifier_insert']),
            'committed companion row/version required')
        _require(_time(before['observed_at']) >= _time(committed['observed_at']),
            'current pre-read precedes committed classification observation')
        _require(evidence['refusal'] == CURRENT_REFUSAL, 'exact current classification refusal required')
        after = evidence['after']
        _require(isinstance(after, dict) and _time(after['observed_at']) >= _time(before['observed_at']) and
            _same_json({k: v for k, v in before.items() if k != 'observed_at'},
                {k: v for k, v in after.items() if k != 'observed_at'}),
            'current refusal changed rows, versions, facts or context')
        validate_current_snapshot(historical, after, sources)
        return _json_copy(evidence)
    except (KeyError, IndexError, TypeError, AttributeError, ValueError, OverflowError) as exc:
        if isinstance(exc, WitnessRefused):
            raise
        raise WitnessRefused('malformed current witness') from exc
