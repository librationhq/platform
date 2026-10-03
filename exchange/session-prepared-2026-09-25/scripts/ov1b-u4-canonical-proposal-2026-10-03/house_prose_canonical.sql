-- PROSPECTIVE UNRUN SOURCE EXHIBIT, not a migration or installed function.
-- No CREATE EXTENSION or installer/role/owner grant is authorized here.
-- The qualified installer must authenticate the backend CPython/json implementation
-- against the real record_step producer and bind privileges/source before use.
-- New callable is private: PUBLIC/runtime EXECUTE revoked; only the distinct
-- OV1 private owner calls it from record_overflow_prose's ordered transaction.
-- This validates lexical canonical text. The outer SQL operation must also
-- test p_text::jsonb compatibility before mutation, preserving current storage's
-- rejection of unsupported Unicode/non-finite/range cases, then store the exact
-- validated text as JSON (NOT JSONB) in the sole erasable prose column.
-- No raw text is retained in ai_runs/output, overflow state or another column.
CREATE FUNCTION spine.ov1b_house_prose_canonical(p_text text)
RETURNS text
LANGUAGE plpython3u
IMMUTABLE
SECURITY INVOKER
AS $ov1b_python$
import json

def pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result

def no_constant(_):
    raise ValueError("non-finite JSON constant")

invalid = False
canonical = None
try:
    if not isinstance(p_text, str):
        raise ValueError("missing text")
    value = json.loads(p_text, object_pairs_hook=pairs,
                       parse_int=int, parse_float=float,
                       parse_constant=no_constant)
    if type(value) is not dict or not value:
        raise ValueError("prose root")
    canonical = json.dumps(value, sort_keys=True, ensure_ascii=True,
                           allow_nan=False, separators=(", ", ": "))
    if canonical != p_text:
        raise ValueError("noncanonical representation")
except Exception:
    invalid = True
if invalid:
    plpy.error("OV_CANONICAL_INVALID", sqlstate="23514")
return canonical
$ov1b_python$;
REVOKE ALL ON FUNCTION spine.ov1b_house_prose_canonical(text) FROM PUBLIC;
-- Exact owner/EXECUTE grant is applied only by the independently qualified U5
-- installation, not inferred from the function name or this exhibit.
