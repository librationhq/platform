"""The existing H5 per-field character estimator; no price or authority."""

MAX_INT = (1 << 63) - 1


def require(value):
    if not value:
        raise ValueError("Terminal token basis is unavailable.")


def integer(value, optional=False):
    require((optional and value is None) or (type(value) is int and 0 <= value <= MAX_INT))


def estimate_missing(*, reported, source, characters, input_side):
    """H5's existing per-field estimator, never replace a reported zero."""
    integer(reported, True); integer(characters, True)
    require(type(source) is str and source in ('unknown', 'reported', 'estimated'))
    require(type(input_side) is bool)
    require((reported is None) == (source == 'unknown'))
    if reported is not None:
        return reported, source
    if characters is None:
        return None, 'unresolved'
    return (max(1, characters // 4) if input_side else characters // 4), 'estimated'


