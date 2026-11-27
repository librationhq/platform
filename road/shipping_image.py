"""Build the release Dockerfile and check what its final image installs and serves."""
from contextlib import ExitStack
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.parse import parse_qs, unquote
from uuid import uuid4

from dependencies import IMAGE, external_images, locked_wheels


SHA256 = re.compile(r"[0-9a-f]{64}")
PROVENANCE_KEY = "buildx.build.provenance"
BUILDKIT_V02 = "https://mobyproject.org/buildkit@v1"
BUILDKIT_V1 = "https://github.com/moby/buildkit/blob/master/docs/attestations/slsa-definitions.md"


class PackageMismatch(ValueError):
    pass


def check_inventory(expected, rows):
    installed = {}
    for name, version in rows:
        name = re.sub(r"[-_.]+", "-", name).lower()
        if name in installed:
            raise PackageMismatch(f"duplicate installed distribution {name}")
        installed[name] = version
    # The official Python base supplies pip through ensurepip.
    if "pip" not in expected:
        installed.pop("pip", None)
    if installed != expected:
        missing = sorted(expected.keys() - installed.keys())
        extra = sorted(installed.keys() - expected.keys())
        changed = sorted(name for name in installed.keys() & expected.keys() if installed[name] != expected[name])
        raise PackageMismatch(f"missing={missing}, extra={extra}, wrong version={changed}")


def check_receipt(expected, receipt):
    if receipt is None:
        raise ValueError("the final image has no runtime wheel installation receipt")
    names = set()
    for name, version, digest in receipt:
        name = re.sub(r"[-_.]+", "-", name).lower()
        if name in names or name not in expected or version != expected[name][0] or digest not in expected[name][1]:
            raise ValueError(f"unexpected or repeated wheel receipt for {name}")
        names.add(name)
    if expected.keys() != names:
        raise ValueError("the receipt is missing locked wheels")


def image_repository(reference):
    """Identify the repository independently of its tag or Docker Hub spelling."""
    prefix, slash, leaf = reference.rpartition("/")
    name = prefix + slash + leaf.split(":", 1)[0]
    first, slash, rest = name.partition("/")
    if slash and ("." in first or ":" in first or first == "localhost"):
        host, path = ("docker.io" if first == "index.docker.io" else first), rest
    else:
        host, path = "docker.io", name
    if host == "docker.io" and "/" not in path:
        path = "library/" + path
    if not re.fullmatch(r"[a-z0-9.-]+(?::[0-9]+)?", host) or not re.fullmatch(
        r"[a-z0-9]+(?:[a-z0-9._-]*[a-z0-9])?(?:/[a-z0-9]+(?:[a-z0-9._-]*[a-z0-9])?)*", path
    ):
        raise ValueError("unrecognized Docker base repository")
    return f"{host}/{path}"


def provenance_records(metadata):
    return [value for key, value in metadata.items()
            if key == PROVENANCE_KEY or key.startswith(PROVENANCE_KEY + "/")]


def provenance_materials(predicate):
    definition = predicate.get("buildDefinition")
    if predicate.get("buildType") == BUILDKIT_V02:
        return "slsa-v0.2", predicate.get("materials")
    if isinstance(definition, dict) and definition.get("buildType") == BUILDKIT_V1:
        return "slsa-v1", definition.get("resolvedDependencies")
    return "unrecognized", None


def material_repository(uri):
    reference = uri.removeprefix("pkg:docker/").split("?", 1)[0].split("@", 1)[0]
    return image_repository(unquote(reference))


def declared_base_digests(sources):
    bases = set()
    for source in sources:
        reference, digest = source.split("@sha256:")
        bases.add((image_repository(reference), digest))
    return bases


def check_build_bases(declared, image, metadata):
    """Bind BuildKit's resolved Docker materials to the locally exported image."""
    if not declared or any(not IMAGE.fullmatch(source) for source in declared):
        raise ValueError("the release needs digest-pinned external bases")
    if not isinstance(metadata, dict):
        raise ValueError("the release build has no readable builder provenance")
    if not re.fullmatch(r"sha256:[0-9a-f]{64}", image) or metadata.get("containerimage.config.digest") != image:
        raise ValueError("the release build receipt does not match the exported image ID")

    records = provenance_records(metadata)
    if len(records) != 1 or not isinstance(records[0], dict):
        raise ValueError("the release build needs one builder provenance record")
    version, materials = provenance_materials(records[0])
    if version == "unrecognized":
        raise ValueError("unrecognized BuildKit provenance format")
    if not isinstance(materials, list):
        raise ValueError("the release builder provenance has no resolved materials")

    expected = declared_base_digests(declared)
    observed = set()
    for material in materials:
        if not isinstance(material, dict) or not isinstance(material.get("uri"), str):
            raise ValueError("unreadable source in the builder provenance")
        uri = material["uri"]
        if not uri.startswith("pkg:docker/"):
            continue
        digests = material.get("digest")
        digest = digests.get("sha256") if isinstance(digests, dict) else None
        if not isinstance(digest, str) or not SHA256.fullmatch(digest):
            raise ValueError("Docker base material has no resolved SHA-256 digest")
        observed.add((material_repository(uri), digest))
    if observed != expected:
        raise ValueError("the release build resolved different external bases than the Dockerfile declares")
    return sorted(observed)


def docker(*args, **kwargs):
    return subprocess.run(["docker", *args], check=True, text=True, **kwargs)


def output(*args):
    return docker(*args, stdout=subprocess.PIPE).stdout.strip()


INVENTORY = """from importlib.metadata import distributions
import json
from pathlib import Path
receipt = Path("/usr/local/share/spine-runtime-install.json")
rows = None
if receipt.is_file():
    rows = [(p["metadata"]["name"], p["metadata"]["version"], p["download_info"]["archive_info"]["hashes"]["sha256"])
            for p in json.loads(receipt.read_text())["install"]]
print(json.dumps([sorted((d.metadata['Name'], d.version) for d in distributions()), rows]))
"""

# This second container connects to the service through its network interface.
# It supplies no executable, argv, port override or application configuration to the service.
PROBE = """import json, time, urllib.error, urllib.request
url = 'http://api:8000/healthz'
client = urllib.request.build_opener(urllib.request.ProxyHandler({}))
deadline = time.monotonic() + 20
while time.monotonic() < deadline:
    try:
        with client.open(url, timeout=1) as response:
            good = (response.status == 200 and response.geturl() == url and
                    json.loads(response.read(1024)) == {'status': 'up'})
        print(json.dumps(good))
        break
    except (OSError, ValueError, urllib.error.URLError):
        time.sleep(.2)
else:
    print('false')
"""


def digest_label(fields, key, *, prefix="sha256:"):
    if key not in fields:
        return "absent"
    value = fields[key]
    if value is None:
        return "null"
    if not isinstance(value, str):
        return "non-string"
    if not value.startswith(prefix) or not SHA256.fullmatch(value.removeprefix(prefix)):
        return "invalid-sha256"
    return "sha256:" + value.removeprefix(prefix)


def provenance_diagnostic(declared, receipt):
    """Show only the original two pinned repository names and typed evidence."""
    pinned = {name: [] for name in ("docker.io/library/node", "docker.io/library/python")}
    for name, digest in sorted(declared_base_digests(declared)):
        if name in pinned:
            pinned[name].append("sha256:" + digest)

    predicates = []
    for predicate in provenance_records(receipt):
        version, materials = provenance_materials(predicate) if isinstance(predicate, dict) else ("non-object", None)
        found = {name: [] for name in pinned}
        other, malformed = 0, 0
        for material in materials if isinstance(materials, list) else ():
            uri = material.get("uri") if isinstance(material, dict) else None
            if not isinstance(uri, str):
                malformed += 1
                continue
            if not uri.startswith("pkg:docker/"):
                continue
            try:
                name = material_repository(uri)
            except ValueError:
                malformed += 1
                continue
            if name not in pinned:
                other += 1
                continue
            digests = material.get("digest", {})
            digest = digest_label(digests, "sha256", prefix="") if isinstance(digests, dict) else "non-object"
            platforms = parse_qs(uri.partition("?")[2]).get("platform", [])
            platform = "absent"
            if platforms:
                allowed_platforms = (["linux/amd64"], ["linux/arm64"], ["linux/arm64/v8"])
                platform = platforms[0] if platforms in allowed_platforms else "other"
            found[name].append({
                "platform": platform,
                "sha256": digest,
                "matches_declared": digest in pinned[name] if digest.startswith("sha256:") else None,
            })
        predicates.append({
            "version": version,
            "materials_are_a_list": isinstance(materials, list),
            "pinned_materials": found,
            "other_docker_material_count": other,
            "malformed_material_count": malformed,
        })
    return {"predicate_count": len(predicates), "declared_bases": pinned, "predicates": predicates}


def report_release_identity(tag, iid, receipt, declared):
    """Report only typed identifiers from this build and its local export."""
    evidence = {
        "iidfile": digest_label({"iid": iid}, "iid"),
        "config_digest": digest_label(receipt, "containerimage.config.digest"),
        "export_digest": digest_label(receipt, "containerimage.digest"),
    }
    if "containerimage.descriptor" in receipt:
        descriptor = receipt["containerimage.descriptor"]
        evidence["export_descriptor_digest"] = (
            digest_label(descriptor, "digest") if isinstance(descriptor, dict) else "non-object"
        )
    else:
        evidence["export_descriptor_digest"] = "absent"
    fmt = '{"id":{{json .Id}},"descriptor":{{if .Descriptor}}{{json .Descriptor.Digest}}{{else}}null{{end}}}'
    try:
        result = docker("image", "inspect", "--format", fmt, tag,
                        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        loaded = json.loads(result.stdout)
    except (OSError, ValueError, subprocess.CalledProcessError):
        loaded = None
    if isinstance(loaded, dict):
        evidence["loaded_id"] = digest_label(loaded, "id")
        evidence["loaded_descriptor_digest"] = digest_label(loaded, "descriptor")
    else:
        evidence["loaded_id"] = evidence["loaded_descriptor_digest"] = "unavailable"
    evidence["provenance"] = provenance_diagnostic(declared, receipt)
    print("Shipping-image-identity " + json.dumps(evidence, sort_keys=True), flush=True)


def installed(image):
    return json.loads(output("run", "--rm", "--network", "none", "--entrypoint", "python3", image, "-c", INVENTORY))


def serves(image, observer, network):
    # docker create leaves the image's entry point, CMD, uid and internal port untouched.
    container = output("create", "--network", network, "--network-alias", "api",
                       "--env", "SPINE_TENANT_ID=00000000-0000-4000-8000-000000000735", image)
    try:
        docker("start", container, stdout=subprocess.DEVNULL)
        healthy = json.loads(output("run", "--rm", "--network", network, "--entrypoint", "python3",
                                    observer, "-c", PROBE))
        state = json.loads(output("inspect", "--format", "{{json .State}}", container))
        return healthy is True and state["Running"], state["Status"], state["ExitCode"]
    finally:
        docker("rm", "-f", container, stdout=subprocess.DEVNULL)


def verify(tree):
    tree = Path(tree).resolve()
    wheels = locked_wheels(tree / "packages/spine/requirements-runtime.txt")
    expected = {name: version for name, (version, _) in wheels.items()}
    sources = external_images((tree / "Dockerfile").read_text(encoding="utf-8"))
    if not sources or any(not IMAGE.fullmatch(source) for source in sources):
        raise ValueError("the release needs digest-pinned external bases")
    python_bases = {ref for ref in sources if image_repository(ref.split("@", 1)[0]) == "docker.io/library/python"}
    if len(python_bases) != 1:
        raise ValueError("the fresh-stage control needs the repository's pinned Python base")
    python_base, = python_bases
    prefix = f"spine-proof-{uuid4().hex}"
    with TemporaryDirectory(prefix="spine-image-") as empty, ExitStack() as cleanup:
        metadata = Path(empty) / "release-metadata.json"

        def build(label, fixture=None):
            tag = f"{prefix}:{label}"
            iid = Path(empty) / f"{label}.iid"
            args = ["--quiet", "--iidfile", str(iid), "-t", tag]
            if fixture is None:
                # The builder records the evidence outside the context, independently of the image.
                docker("buildx", "build", "--load", "--metadata-file", str(metadata), *args, ".", cwd=tree,
                       env={**os.environ, "BUILDX_METADATA_PROVENANCE": "min"})
            else:
                docker("build", *args, "--network=none", "-f", "-", empty, input=fixture)
            cleanup.callback(docker, "image", "rm", tag, stdout=subprocess.DEVNULL)
            return tag, iid.read_text().strip()

        tag, subject = build("release")
        try:
            receipt = json.loads(metadata.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise ValueError("the release build has no readable builder provenance") from exc
        try:
            observed = check_build_bases(sources, subject, receipt)
        except ValueError:
            if isinstance(receipt, dict):
                report_release_identity(tag, subject, receipt, sources)
            raise
        print(f"PASS release base provenance {subject}: " +
              ", ".join(f"{repo}@sha256:{digest}" for repo, digest in observed), flush=True)
        docker("network", "create", "--internal", prefix, stdout=subprocess.DEVNULL)
        cleanup.callback(docker, "network", "rm", prefix, stdout=subprocess.DEVNULL)
        copy_app = f"FROM {tag} AS installed\nFROM {python_base}\nWORKDIR /app\nCOPY --from=installed /app /app\n"
        service_cmd = 'CMD ["uvicorn", "packages.spine.api.app:app", "--host", "0.0.0.0", "--port", "8000"]\n'
        _, empty_stage = build("fresh-stage", copy_app + service_cmd)
        empty_rows, _ = installed(empty_stage)
        try:
            check_inventory(expected, empty_rows)
        except PackageMismatch as reason:
            observed = {name.lower() for name, _ in empty_rows}
            if observed.intersection({"uvicorn", "fastapi", "psycopg", "procrastinate"}):
                raise RuntimeError("fresh external stage unexpectedly contains an application dependency") from reason
            print(f"CONTROL fresh final stage rejected: {reason}", flush=True)
        else:
            raise RuntimeError("a fresh stage with the application copy passed the runtime lock")

        _, diagnostic = build("diagnostic", f'FROM {tag}\nCMD ["uvicorn","packages.spine.api.app:app","--version"]\n')
        # A build-stage-only default also picks the base Python command, despite a complete installed runtime.
        _, builder_only = build("builder-only", copy_app + "COPY --from=installed /usr/local /usr/local\n")
        for label, image in (("diagnostic", diagnostic), ("builder-only", builder_only)):
            rows, receipt = installed(image)
            check_inventory(expected, rows)
            check_receipt(wheels, receipt)
            outcome = serves(image, subject, prefix)
            if outcome != (False, "exited", 0):
                raise RuntimeError(f"{label}: expected a clean exit without /healthz, got {outcome}")
            print(f"CONTROL {label} had all locked packages and exited 0 without serving", flush=True)

        wrap = service_cmd.replace(', "packages.', ', ' + chr(92) + '\n    "packages.')
        _, inherited = build("inherited", f"FROM {tag} AS serving\n{wrap}FROM serving\n")
        for label, image in (("inherited continued default", inherited), ("release final image", subject)):
            rows, receipt = installed(image)
            check_inventory(expected, rows)
            check_receipt(wheels, receipt)
            healthy, status, code = serves(image, subject, prefix)
            if not healthy:
                raise RuntimeError(f"{label}: default command did not serve /healthz on port 8000 ({status}, {code})")
            print(f"PASS {label} {image}: {len(expected)} locked packages; GET /healthz on 8000 returned 200 "
                  f"and {{\"status\":\"up\"}}; actual distributions: {json.dumps(rows)}", flush=True)


if __name__ == "__main__":
    verify(sys.argv[1] if len(sys.argv) > 1 else ".")
