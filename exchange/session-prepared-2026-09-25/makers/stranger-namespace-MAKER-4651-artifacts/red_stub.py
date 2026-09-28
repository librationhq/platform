"""Historical deliberately inadequate hash-only draft, never a release."""
import hashlib,json

def validate_records(raw, receipt, binding):
    if hashlib.sha256(raw).hexdigest() != receipt['events_sha256']:
        raise ValueError('digest')
    return {'bounded_record_consistent': True, 'runtime_qualified': False, 'ceremony_complete': False}

def validate_directory(root,binding):
    return validate_records((root/'events.jsonl').read_bytes(),json.loads((root/'receipt.json').read_text()),binding)

def require_namespace_init():
    raise ValueError('unqualified draft')
