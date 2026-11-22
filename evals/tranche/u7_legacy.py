"""Reconcile historical U7 scores from information the saved checkpoint actually retained."""
import fcntl
import hashlib
import os
from contextlib import contextmanager
from pathlib import Path
from tempfile import NamedTemporaryFile

from evals.tranche import u7_source


def retained_grade(case, observation, channels):
    """Can the normalized evidence still support its recorded source grade?"""
    channel = case["channel"]
    received = u7_source.instant(case[u7_source.DECLARATION])
    if received is None or u7_source.instant(observation.get("expected_instant")) != received.replace(microsecond=0):
        return False
    sources, values = observation.get("observed_channels"), observation.get("observed_instants")
    if (observation.get("expected_channel") != channel or not isinstance(sources, list)
            or not all(isinstance(source, str) and source in channels for source in sources)
            or not isinstance(values, list) or not all(isinstance(value, str) for value in values)
            or type(observation.get("unresolved_channel")) is not bool
            or type(observation.get("unresolved_timestamp")) is not bool):
        return False
    stamps = [u7_source.instant(value) for value in values]
    if None in stamps:
        return False
    contradiction = (sources != [channel] or observation["unresolved_channel"]
                     or any(stamp != received.replace(microsecond=0) for stamp in stamps))
    version = observation.get("timestamp_version")
    # Version 2 could mistake receipts for dates. Both versions 2 and 3
    # lost the UTC spelling on unresolved timestamps.
    if version == u7_source.TIMESTAMP_VERSION or (version in (2, 3) and not observation["unresolved_timestamp"]):
        wrong = contradiction or not stamps or observation["unresolved_timestamp"]
        return observation.get("status") == ("wrong" if wrong else "correct")
    # The unversioned extractor could omit a basic timestamp. Either older
    # grammar still proves failure from an independently wrong channel or time.
    return version in (None, 2, 3) and observation.get("status") == "wrong" and contradiction


def _score(case, row, compare_field, channels):
    # Generations before the field list graded every omitted key as None.
    # Even one such note beside a valid field is ambiguous on its own.
    expected = case["expect_model"]["u7"]
    presence = row.get("u7_observed_fields", [])
    known_fields = set(presence) if isinstance(presence, list) and all(isinstance(f, str) for f in presence) else set()
    previous = row.get("u7_source_observation", {})
    source = row.get("legacy_u7_source_observation", previous)
    if isinstance(source, dict) and retained_grade(case, source, channels):
        status = source["status"]
        row["u7_source_observation"] = source
    else:
        status = "unavailable"
        if not isinstance(previous, dict) or previous.get("status") != status:
            row["u7_source_observation"] = {"status": status, "reason": "no conclusive retained header comparison"}

    independent = []
    for note in dict.fromkeys(row.get("disagreements", []) + row.get("legacy_unmeasured_disagreements", [])):
        field, _, detail = note.partition(": ")
        if field == "u7.source_and_timestamp":
            continue  # only the independently supported header comparison grades the source
        if field.startswith("u7.") and field[3:] in expected and field[3:] not in known_fields:
            ok, missing_note = compare_field(field[3:], expected[field[3:]], None)
            if not ok and detail == missing_note:
                continue
        independent.append(note)
    expected_route = case.get("expect", {}).get("route")
    if expected_route is not None and "route" in row and str(row["route"]) != str(expected_route):
        route_note = f"route: {expected_route!r} != {row['route']!r}"
        if route_note not in independent:
            independent.append(route_note)
    if status == "wrong":
        independent.append("u7.source_and_timestamp: the observed channel or instant disagrees with the REPORT header")
    row["disagreements"] = independent
    if independent:
        row["passed"] = False
    elif status == "correct" and expected.keys() <= known_fields and (expected_route is None or "route" in row):
        row["passed"] = True
    else:
        row["passed"] = None


@contextmanager
def existing_checkpoint_lock():
    # The tranche updates its checkpoint in place. Serialize readers of an
    # existing file through the final write so they cannot both buy its tail.
    try:
        checkpoint = open(os.environ["TRANCHE_OUT"], "rb")
    except FileNotFoundError:
        yield
        return
    with checkpoint:
        fcntl.flock(checkpoint, fcntl.LOCK_EX)
        yield


def _save_original(archive, original):
    if not archive.exists():
        # Keep an incomplete write private. Linking the finished file
        # publishes the archive atomically without replacing another copy.
        with NamedTemporaryFile(dir=archive.parent) as staged:
            if staged.write(original) != len(original):
                raise OSError("incomplete checkpoint archive write")
            staged.flush()
            os.fsync(staged.fileno())
            try:
                os.link(staged.name, archive)
            except FileExistsError:
                pass  # another caller published first; verify its bytes below
            else:
                return
    if archive.read_bytes() != original:
        raise ValueError("the existing checkpoint archive differs from its digest")


def reconcile(path, original, rows, cases, compare_field, channels):
    legacy = [row for row in rows if row["id"] in cases
              and (u7_source.ambiguous_old_utc(row.get("u7_source_observation"))
                   or ("u7_legacy_checkpoint_sha256" not in row and row.get("u7_evidence", {}).get("version") != 1))]
    if not legacy:
        return
    digest = hashlib.sha256(original).hexdigest()
    archive = Path(f"{path}.legacy-{digest}")
    _save_original(archive, original)
    for row in legacy:
        _score(cases[row["id"]], row, compare_field, channels)
        row["u7_legacy_checkpoint_sha256"] = digest
