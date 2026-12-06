"""Recognize assertions in an already retained fictional U7 source field.

Clean-slate, strictly single-pass O(N), fail-closed recognizer:
- Only a supported label (`channel`, `source_channel`, `source`, `received`, `at`)
  or a top-level JSON object key binds a claim as its own value.
- Bare channel words, bare top-level times, unsupported labels, markup (`<...>`),
  fullwidth/non-ASCII wrappers, unclosed delimiters, and ambiguous trailing tokens
  fail closed deterministically as `partial` without leaking claims or hiding
  contradictory/invalid claims.
- Zero backtracking regexes, zero `@lru_cache`, zero wrapper/XML/CDATA peeling,
  and strictly bounded JSON decoding (depth cap, <= 4300 digits, finite numbers).
"""
import json
import math
import re
from datetime import datetime, timedelta, timezone

_MAX_FIELD_LEN = 256
_MAX_JSON_DEPTH = 16
_MAX_INT_DIGITS = 4300
_MAX_FRACTION_DIGITS = 256

_CHANNEL_LABELS = frozenset({"channel", "source_channel", "source"})
_CLOCK_LABELS = frozenset({"received", "at"})
_LABELS = _CHANNEL_LABELS | _CLOCK_LABELS

_ASCII_WS = " \t\r\n"
_WORD_STOP = _ASCII_WS + ",/:="
_VALUE_STOP = _ASCII_WS + ",/:=("
_JSON_STOP = _ASCII_WS + ",/"

_OFFSET = r"[+−-][0-9]{2}(?::?[0-9]{2})?"
_ZONE = rf"(?:UTC(?:[ \t]*{_OFFSET})?|Z|{_OFFSET})"
_DATE = r"(?:[0-9]{4}-[0-9]{2}-[0-9]{2}|[0-9]{8})"
_CLOCK = r"(?:[0-9]{2}(?::[0-9]{2}){1,2}|[0-9]{2}(?:[0-9]{2}){0,2})"
_INSTANT_BODY = (
    rf"(?P<date>{_DATE})(?:[Tt]|[ ]+)(?P<clock>{_CLOCK})"
    rf"(?:[.,](?P<fraction>[0-9]+))?(?P<zone>{_ZONE})?"
)

_INSTANT_TOK_RE = re.compile(rf"{_INSTANT_BODY}(?=$|[ \t\r\n,/\(:=])", re.I | re.A)
_INSTANT_PREFIX_RE = re.compile(rf"{_INSTANT_BODY}(?=$|[ \t\r\n\(\)])", re.I | re.A)
_PAREN_ZONE_RE = re.compile(rf"\([ \t]*(?P<zone>{_ZONE})[ \t]*\)(?=$|[ \t\r\n,/\(:=])", re.I | re.A)
_BARE_ZONE_RE = re.compile(rf"(?P<zone>{_ZONE})(?=$|[ \t\r\n,/\(:=])", re.I | re.A)
_WORD_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z0-9_]+)*", re.A)
_SIMPLE_NAME_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*", re.A)
_CLOCK_LABEL_PREFIX_RE = re.compile(r"(?:received|at)\b[ \t]*(?::=|[:=])?[ \t]*", re.I | re.A)


def _reject_constant(token):
    raise ValueError(f"non-standard JSON constant: {token!r}")


def _bounded_int(raw):
    if len(raw.lstrip("-")) > _MAX_INT_DIGITS:
        raise ValueError("integer literal exceeds digit cap")
    return int(raw)


def _bounded_float(raw):
    if len(raw) > _MAX_INT_DIGITS:
        raise ValueError("float literal exceeds length cap")
    value = float(raw)
    if not math.isfinite(value):
        raise ValueError("non-finite JSON number")
    return value


def _loads_bounded(raw):
    return json.loads(
        raw,
        object_pairs_hook=list,
        parse_constant=_reject_constant,
        parse_int=_bounded_int,
        parse_float=_bounded_float,
    )


def _is_disallowed_char(ch):
    code = ord(ch)
    if ch in ("<", ">"):
        return True
    if code > 127:
        return ch != "−"
    return (code < 32 and ch not in ("\t", "\r", "\n")) or code == 127


def _scan_json_span(text, start):
    """Single-pass O(N) balanced JSON span check with depth and digit caps."""
    n, stack, i = len(text), [], start
    while i < n:
        ch = text[i]
        if ch == '"':
            i += 1
            while i < n:
                c = text[i]
                if c == "\\":
                    i += 2
                elif c == '"':
                    i += 1
                    break
                else:
                    i += 1
            else:
                return n, False
            continue
        if ch in "{[":
            if len(stack) >= _MAX_JSON_DEPTH:
                return n, False
            stack.append("}" if ch == "{" else "]")
            i += 1
        elif ch in "}]":
            if not stack or stack[-1] != ch:
                return n, False
            stack.pop()
            i += 1
            if not stack:
                return i, True
        elif "0" <= ch <= "9":
            j = i + 1
            while j < n and "0" <= text[j] <= "9":
                j += 1
            if j - i > _MAX_INT_DIGITS:
                return n, False
            i = j
        else:
            i += 1
    return n, False


def _scan_opaque_paren(text, start):
    """Single-pass O(N) balanced scan of an opaque (...) group without peeling."""
    n, depth, i = len(text), 0, start
    while i < n:
        ch = text[i]
        if ch in "\"'":
            close = text.find(ch, i + 1)
            if close == -1:
                return n, False
            i = close + 1
            continue
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                return i + 1, True
        i += 1
    return n, False


def _scan_glued_end(text, start):
    """Advance past glued non-whitespace/non-separator chars; escalate on opaque chars."""
    n, i = len(text), start
    while i < n and text[i] not in _ASCII_WS and text[i] not in ",/":
        ch = text[i]
        if _is_disallowed_char(ch) or ch in "()[]{}":
            return n, True
        if ch in "\"'":
            close = text.find(ch, i + 1)
            if close == -1:
                return n, True
            i = close + 1
            continue
        i += 1
    return i, False


def _emit_glued(tokens, text, start, end, *, kind="opaque"):
    glued_end, tail_opaque = _scan_glued_end(text, end)
    tokens.append(("opaque" if tail_opaque else kind, text[start:glued_end]))
    return len(text) if tail_opaque else glued_end


def _tokenize(text):
    """Single-pass O(N) tokenizer for flat receipt syntax."""
    tokens = []
    n, pos = len(text), 0
    while pos < n:
        ch = text[pos]
        if ch in _ASCII_WS:
            pos += 1
            while pos < n and text[pos] in _ASCII_WS:
                pos += 1
            continue
        if _is_disallowed_char(ch) or ch in ")]}":
            tokens.append(("opaque", text[pos:]))
            break
        if ch in ",/":
            tokens.append(("sep", ch))
            pos += 1
            continue
        if ch in ":=":
            step = 2 if ch == ":" and pos + 1 < n and text[pos + 1] == "=" else 1
            tokens.append(("assign", text[pos:pos + step]))
            pos += step
            continue
        if ch in "{[":
            end, closed = _scan_json_span(text, pos)
            if not closed:
                tokens.append(("opaque", text[pos:]))
                break
            if end < n and text[end] not in _JSON_STOP:
                pos = _emit_glued(tokens, text, pos, end)
                continue
            try:
                value = _loads_bounded(text[pos:end])
            except (ValueError, RecursionError):
                tokens.append(("opaque", text[pos:end]))
            else:
                tokens.append(("object" if ch == "{" else "array", value))
            pos = end
            continue
        if ch == "(":
            match = _PAREN_ZONE_RE.match(text, pos)
            if match:
                tokens.append(("paren_zone", match.group("zone")))
                pos = match.end()
                continue
            end, closed = _scan_opaque_paren(text, pos)
            if not closed:
                tokens.append(("opaque", text[pos:]))
                break
            if end < n and text[end] not in _VALUE_STOP:
                pos = _emit_glued(tokens, text, pos, end)
                continue
            tokens.append(("opaque", text[pos:end]))
            pos = end
            continue
        if ch in "\"'":
            close = text.find(ch, pos + 1)
            if close == -1:
                tokens.append(("opaque", text[pos:]))
                break
            end = close + 1
            if end < n and text[end] not in _VALUE_STOP:
                pos = _emit_glued(tokens, text, pos, end)
                continue
            tokens.append(("quoted", text[pos:end]))
            pos = end
            continue
        if "0" <= ch <= "9":
            match = _INSTANT_TOK_RE.match(text, pos)
            if match:
                tokens.append(("instant", match.group(0)))
                pos = match.end()
                continue
        match = _BARE_ZONE_RE.match(text, pos)
        if match:
            tokens.append(("bare_zone", match.group("zone")))
            pos = match.end()
            continue
        if ("A" <= ch <= "Z") or ("a" <= ch <= "z") or ch == "_":
            match = _WORD_RE.match(text, pos)
            if match:
                end, raw = match.end(), match.group(0)
                if end == n or text[end] in _WORD_STOP:
                    tokens.append(("word", raw))
                    pos = end
                    continue
                if text[end] in "\"'" and raw.lower() in _LABELS:
                    close = text.find(text[end], end + 1)
                    if close != -1 and (close + 1 == n or text[close + 1] in _VALUE_STOP):
                        tokens.append(("word", raw))
                        pos = end
                        continue
                pos = _emit_glued(tokens, text, pos, end, kind="other")
                continue
        next_pos = _emit_glued(tokens, text, pos, pos, kind="other")
        if next_pos == pos:
            tokens.append(("opaque", text[pos:]))
            break
        pos = next_pos
    return tokens


def _unquote(raw):
    return raw[1:-1].strip(_ASCII_WS)


def _offset(zone):
    text = zone.upper().removeprefix("UTC").strip(_ASCII_WS).replace("−", "-")
    if text in ("", "Z"):
        return timedelta()
    digits = text[1:].replace(":", "")
    hours, minutes = int(digits[:2]), int(digits[2:] or 0)
    if hours > 23 or minutes > 59:
        return None
    value = timedelta(hours=hours, minutes=minutes)
    return value if text[0] == "+" else -value


def _utc(match, offset):
    date_s = match.group("date").replace("-", "")
    clock_s = match.group("clock").replace(":", "")
    local = datetime(
        int(date_s[0:4]), int(date_s[4:6]), int(date_s[6:8]),
        int(clock_s[0:2]),
        int(clock_s[2:4]) if len(clock_s) >= 4 else 0,
        int(clock_s[4:6]) if len(clock_s) == 6 else 0,
    )
    fraction = (match.group("fraction") or "").rstrip("0")
    if len(fraction) > _MAX_FRACTION_DIGITS:
        return None
    unit = {2: 3600, 4: 60, 6: 1}[len(clock_s)]
    if fraction:
        seconds, remainder = divmod(int(fraction) * unit, 10 ** len(fraction))
        local += timedelta(seconds=seconds)
        suffix = str(remainder).zfill(len(fraction)).rstrip("0") if remainder else ""
    else:
        suffix = ""
    utc = local.replace(tzinfo=timezone(offset)).astimezone(timezone.utc)
    base = f"{utc.year:04d}-{utc.month:02d}-{utc.day:02d}T{utc.hour:02d}:{utc.minute:02d}:{utc.second:02d}"
    return base + ("." + suffix if suffix else "") + "Z"


def _parse_clock_expr(text, extra_zones=(), *, allow_label=False):
    """Parse clock expression + trailing zone strings.

    Returns (instants_set, invalid_bool, partial_bool).
    """
    body = text.strip(_ASCII_WS)
    if allow_label:
        label_match = _CLOCK_LABEL_PREFIX_RE.match(body)
        if label_match:
            body = body[label_match.end():].strip(_ASCII_WS)
    match = _INSTANT_PREFIX_RE.match(body)
    if not match:
        return set(), False, True
    pos, n, inner_zones, trailing_junk = match.end(), len(body), [], False
    while pos < n:
        while pos < n and body[pos] in _ASCII_WS:
            pos += 1
        if pos >= n:
            break
        zmatch = _PAREN_ZONE_RE.match(body, pos) or _BARE_ZONE_RE.match(body, pos)
        if not zmatch:
            trailing_junk = True
            break
        inner_zones.append(zmatch.group("zone"))
        pos = zmatch.end()
    annotations = {_offset(z) for z in (*inner_zones, *extra_zones)}
    primary = {_offset(match.group("zone"))} if match.group("zone") else annotations
    all_zones = primary | annotations
    if trailing_junk:
        had_conflict = (None in all_zones) or (len(all_zones) > 1)
        return set(), had_conflict, True
    invalid = (None in all_zones) or (len(all_zones) != 1)
    instants = set()
    try:
        for off in primary:
            if off is not None:
                rendered = _utc(match, off)
                if rendered is None:
                    return set(), invalid, True
                instants.add(rendered)
    except (ValueError, OverflowError):
        return set(), True, False
    return instants, invalid, False


def _label_name(kind, raw):
    if kind == "word" and _SIMPLE_NAME_RE.fullmatch(raw):
        return raw.lower()
    if kind == "quoted":
        inner = _unquote(raw)
        if _SIMPLE_NAME_RE.fullmatch(inner):
            return inner.lower()
    return None


def _is_key_at(tokens, idx):
    return idx + 1 < len(tokens) and tokens[idx + 1][0] == "assign"


def _is_zone_kind(kind):
    return kind in ("paren_zone", "bare_zone")


class _Receipt:
    def __init__(self, channels):
        self.vocabulary = frozenset(c for c in channels if isinstance(c, str))
        self.channels = set()
        self.instants = set()
        self.invalid = False
        self.partial = False

    def channel(self, value):
        if isinstance(value, str) and value in self.vocabulary:
            self.channels.add(value)
        else:
            self.invalid = True

    def _consume_zones(self, tokens, i):
        zones = []
        while i < len(tokens) and _is_zone_kind(tokens[i][0]) and not _is_key_at(tokens, i):
            zones.append(tokens[i][1])
            i += 1
        return zones, i

    def _is_clean_sibling_after_clock(self, tokens, idx):
        """Strict allowlist for tokens that may follow a clock without a separator."""
        if idx >= len(tokens):
            return True
        kind, raw = tokens[idx]
        if kind == "sep":
            return True
        if kind == "assign":
            return False
        name = _label_name(kind, raw)
        if name in _LABELS:
            return True
        if _is_key_at(tokens, idx):
            if kind not in ("word", "quoted", "bare_zone"):
                return False
            key_text = _unquote(raw).lower() if kind == "quoted" else raw.lower()
            val_idx = idx + 2
            vkind = tokens[val_idx][0] if val_idx < len(tokens) else None
            if vkind in ("opaque", "assign") or _is_zone_kind(vkind):
                return False
            if kind == "bare_zone":
                return (key_text == "utc" and tokens[idx + 1][1] == ":"
                        and vkind == "word" and tokens[val_idx][1] in self.vocabulary)
            if key_text == "via" or key_text.startswith("via."):
                return True
            return raw in self.vocabulary or key_text in self.vocabulary
        if name == "via":
            val_idx = idx + 1
            vkind = tokens[val_idx][0] if val_idx < len(tokens) else None
            return vkind not in ("opaque", "assign") and not _is_zone_kind(vkind)
        return False

    def _record_clock(self, kind, raw, zones, tokens, next_i, *, allow_label=False):
        if kind == "instant":
            instants, invalid, partial = _parse_clock_expr(raw, zones, allow_label=False)
        elif kind == "quoted":
            instants, invalid, partial = _parse_clock_expr(_unquote(raw), zones, allow_label=allow_label)
        else:
            self.partial = True
            return
        if partial:
            self.partial = True
            self.invalid |= invalid
            return
        if not self._is_clean_sibling_after_clock(tokens, next_i):
            self.partial = True
            if invalid:
                self.invalid = True
            return
        self.instants.update(instants)
        self.invalid |= invalid

    def text(self, text, *, clocks_only=False, quote_depth=0):
        if not clocks_only and quote_depth == 0:
            stripped = text.strip(_ASCII_WS)
            if stripped.startswith("{"):
                end, closed = _scan_json_span(stripped, 0)
                if closed and end == len(stripped):
                    try:
                        pairs = _loads_bounded(stripped)
                    except (ValueError, RecursionError):
                        self.partial = True
                        return
                    self.object(pairs)
                    return

        tokens = _tokenize(text)
        if not tokens:
            return
        if all(kind == "sep" for kind, _ in tokens):
            self.partial = True
            return

        allow_bare_clock = clocks_only
        i, n = 0, len(tokens)
        while i < n:
            kind, raw = tokens[i]
            if kind == "sep":
                allow_bare_clock = False
                i += 1
                continue
            if _is_key_at(tokens, i):
                name = _label_name(kind, raw)
                i += 2
                if name in _LABELS:
                    i = self._bind_supported_label(name, True, tokens, i, clocks_only=clocks_only)
                    allow_bare_clock = False
                else:
                    self.partial = True
                    allow_bare_clock = False
                    if i < n and tokens[i][0] not in ("sep", "assign") and not _is_key_at(tokens, i):
                        i += 1
                        _, i = self._consume_zones(tokens, i)
                continue
            name = _label_name(kind, raw)
            if name in _LABELS and (not clocks_only or name in _CLOCK_LABELS):
                i = self._bind_supported_label(name, False, tokens, i + 1, clocks_only=clocks_only)
                allow_bare_clock = False
                continue
            if kind == "object":
                prev_ok = (i == 0 or tokens[i - 1][0] == "sep")
                i += 1
                next_ok = (i == n or tokens[i][0] == "sep")
                if not clocks_only and quote_depth == 0 and prev_ok and next_ok:
                    self.object(raw)
                else:
                    self.partial = True
                allow_bare_clock = False
                continue
            if allow_bare_clock and kind in ("instant", "quoted"):
                i += 1
                zones, i = self._consume_zones(tokens, i)
                self._record_clock(kind, raw, zones, tokens, i, allow_label=True)
                allow_bare_clock = False
                continue
            if kind == "quoted" and quote_depth == 0 and not clocks_only:
                i += 1
                zones, i = self._consume_zones(tokens, i)
                inner = _unquote(raw)
                if not inner:
                    self.partial = True
                    continue
                if zones and _CLOCK_LABEL_PREFIX_RE.match(inner):
                    self._record_clock("quoted", raw, zones, tokens, i, allow_label=True)
                    continue
                sub = _Receipt(self.vocabulary)
                sub.text(inner, clocks_only=False, quote_depth=1)
                self.channels.update(sub.channels)
                self.invalid |= sub.invalid
                if zones or (sub.instants and not self._is_clean_sibling_after_clock(tokens, i)):
                    self.partial = True
                else:
                    self.instants.update(sub.instants)
                    self.partial |= sub.partial
                continue
            self.partial = True
            allow_bare_clock = False
            i += 1
            if name is not None and i < n and tokens[i][0] not in ("sep", "assign") and not _is_key_at(tokens, i):
                if not (tokens[i][0] == "word" and tokens[i][1].lower() in _LABELS):
                    i += 1
                    _, i = self._consume_zones(tokens, i)

    def _bind_supported_label(self, label, is_key, tokens, i, *, clocks_only):
        n = len(tokens)
        if (i >= n or tokens[i][0] in ("sep", "assign") or _is_key_at(tokens, i)
                or (not is_key and tokens[i][0] == "word" and tokens[i][1].lower() in _LABELS)):
            self.partial = True
            return i
        vkind, vraw = tokens[i]
        i += 1
        if label in _CHANNEL_LABELS:
            if clocks_only:
                self.partial = True
            elif vkind == "word" or (vkind == "bare_zone" and _SIMPLE_NAME_RE.fullmatch(vraw)):
                self.channel(vraw)
            elif vkind == "quoted":
                self.channel(_unquote(vraw))
            else:
                self.partial = True
            return i
        zones, i = self._consume_zones(tokens, i)
        self._record_clock(vkind, vraw, zones, tokens, i, allow_label=True)
        return i

    def object(self, pairs):
        for key, value in pairs:
            name = key.lower()
            if name in _CHANNEL_LABELS:
                self.channel(value)
            elif name in _CLOCK_LABELS:
                if isinstance(value, str):
                    sub = _Receipt(self.vocabulary)
                    sub.text(value, clocks_only=True, quote_depth=1)
                    if not sub.instants and not sub.invalid and not sub.partial:
                        sub.invalid = True
                    self.instants.update(sub.instants)
                    self.invalid |= sub.invalid
                    self.partial |= sub.partial
                else:
                    self.invalid = True
            else:
                self.partial = True

    def result(self, coverage):
        return {
            "coverage": coverage,
            "channels": sorted(self.channels),
            "instants": sorted(self.instants),
            "invalid": self.invalid,
        }


def recognize(value, channels):
    """Read only the acquired field and channel vocabulary. Ellipsis denotes no retained field."""
    receipt = _Receipt(channels)
    if value is not None and (not isinstance(value, str) or len(value) > _MAX_FIELD_LEN):
        return receipt.result("unavailable")
    if value is not None:
        receipt.text(value)
    return receipt.result("partial" if receipt.partial else "complete")
