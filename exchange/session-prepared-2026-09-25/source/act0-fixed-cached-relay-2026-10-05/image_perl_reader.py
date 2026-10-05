"""Finite cached ACT image archive inspection. No extraction or payload execution."""
import hashlib
import io
import time
import zlib
import json
import os
from pathlib import PurePosixPath
import stat
import tarfile
import struct
import sys

ROOT = None  # Set only by the separately qualified exact invocation.
IMAGE = "sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a"
TARGET = "usr/bin/perl"
JSON_LIMIT = 1024 * 1024
ELF_LIMIT = 8 * 1024 * 1024
CHUNK = 1024 * 1024

# Proposed finite applicability; root must register before execution.
DECODED_LAYER_LIMIT = 512 * 1024 * 1024
DECODED_TOTAL_LIMIT = 2 * 1024 * 1024 * 1024
TIME_LIMIT = 120
EXPECTED_ARCHIVE_BYTES = 156818432
EXPECTED_ARCHIVE_SHA = "2e0be6b5d6158faf5bf257dee67b234674c10e27fd3571e460507cb35f1b2700"
EXPECTED_INSPECT_SHA = "18b2e7879342cbf47f28d1fea4ada18ec28a0892df54d2373178cde1ab10124a"
ARM_MANIFEST = "sha256:46481fb03d04f9160a2373d305f769eb34040fc866e7bd74b8f5b84a50cc2952"
CONFIG_DIGEST = "sha256:47231bed2c870708cfdc3a6961fbe16ec9d830eb1850772f6c0de72143ee9e9b"
OCI_INDEX = "application/vnd.oci.image.index.v1+json"
OCI_MANIFEST = "application/vnd.oci.image.manifest.v1+json"
OCI_CONFIG = "application/vnd.oci.image.config.v1+json"
OCI_GZIP = "application/vnd.oci.image.layer.v1.tar+gzip"
START = None
DECODED_TOTAL = 0

class SourceStop(Exception):
    pass

def require(condition, code):
    if not condition:
        raise SourceStop(code)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def refuse_header(member, name, code):
    # Selected target/ancestor header only; never follow or read link content.
    selected = {"status": "SOURCE_REFUSED", "code": code,
                "selected_header": {"path": name, "type_hex": member.type.hex(),
                                    "linkname": member.linkname, "size": member.size},
                "limit": "Header observation only; no automatic follow or new content admission."}
    print(json.dumps(selected, sort_keys=True), flush=True)
    raise SourceStop(code)

def pairs(items):
    out = {}
    for key, value in items:
        require(key not in out, "DUPLICATE_JSON_KEY")
        out[key] = value
    return out

def bad_constant(_):
    raise SourceStop("NONFINITE_JSON")

def decode(data):
    require(not data.startswith(b"\xef\xbb\xbf"), "JSON_BOM")
    return json.loads(data.decode("utf-8", errors="strict"),
                      object_pairs_hook=pairs, parse_constant=bad_constant)

def root_fd():
    parts = PurePosixPath(ROOT).parts
    fd = os.open("/", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        for part in parts[1:]:
            nxt = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                          dir_fd=fd)
            os.close(fd)
            fd = nxt
        st = os.fstat(fd)
        require(stat.S_ISDIR(st.st_mode) and st.st_uid == os.getuid() and
                stat.S_IMODE(st.st_mode) == 0o700, "ROOT_CUSTODY")
        return fd
    except BaseException:
        os.close(fd)
        raise

def signature(st):
    return (st.st_dev, st.st_ino, st.st_mode, st.st_uid, st.st_gid,
            st.st_nlink, st.st_size, st.st_mtime_ns, st.st_ctime_ns)

def open_input(rfd, name):
    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
                 dir_fd=rfd)
    st = os.fstat(fd)
    try:
        require(stat.S_ISREG(st.st_mode) and st.st_uid == os.getuid() and
                stat.S_IMODE(st.st_mode) == 0o600 and st.st_nlink == 1,
                "INPUT_CUSTODY")
        require(signature(st) == signature(os.stat(name, dir_fd=rfd,
                                                  follow_symlinks=False)),
                "INPUT_REPLACED")
        return fd, st
    except BaseException:
        os.close(fd)
        raise

def stable(rfd, name, fd, before):
    require(signature(before) == signature(os.fstat(fd)) ==
            signature(os.stat(name, dir_fd=rfd, follow_symlinks=False)),
            "INPUT_CHANGED")

def bounded_fd(fd, limit):
    data = bytearray()
    while True:
        block = os.read(fd, min(CHUNK, limit + 1 - len(data)))
        if not block:
            return bytes(data)
        data.extend(block)
        require(len(data) <= limit, "SOURCE_SIZE_BOUND")

def normalized(name):
    require(type(name) is str and "\\" not in name and "\x00" not in name,
            "UNSUPPORTED_MEMBER_NAME")
    while name.startswith("./"):
        name = name[2:]
    if name.endswith("/"):
        name = name[:-1]
    if name in ("", "."):
        return ""
    p = PurePosixPath(name)
    require(not p.is_absolute() and bool(p.parts) and
            all(x not in (".", "..") for x in p.parts) and str(p) == name,
            "UNSAFE_MEMBER_NAME")
    return name

def reference(value):
    require(type(value) is str and normalized(value) == value and value,
            "UNSAFE_MANIFEST_REFERENCE")
    return value

def selected_member(outer, name):
    found = None
    for item in outer:
        tick()
        if normalized(item.name) == name:
            require(found is None, "AMBIGUOUS_ARCHIVE_MEMBER")
            require(item.isreg(), "NONREGULAR_ARCHIVE_MEMBER")
            found = item
    require(found is not None, "ARCHIVE_MEMBER_MISSING")
    return found

def member_bytes(outer, item, limit):
    require(item.size <= limit, "SOURCE_SIZE_BOUND")
    f = outer.extractfile(item)
    require(f is not None, "MEMBER_READ_FAILED")
    with f:
        data = f.read(limit + 1)
    require(len(data) == item.size and len(data) <= limit, "MEMBER_TRUNCATED")
    return data

def tick():
    require(START is not None and time.monotonic() - START <= TIME_LIMIT,
            "SOURCE_TIME_BOUND")

def identity_bytes(outer, path):
    item = selected_member(outer, path)
    require(item.sparse is None and item.type != tarfile.GNUTYPE_SPARSE,
            "SPARSE_IDENTITY_OBJECT")
    return member_bytes(outer, item, JSON_LIMIT)

def descriptor(value):
    require(type(value) is dict and type(value.get("digest")) is str and
            type(value.get("size")) is int and value["size"] >= 0 and
            type(value.get("mediaType")) is str, "DESCRIPTOR_SHAPE")
    d = value["digest"]
    require(d.startswith("sha256:") and len(d) == 71 and
            all(c in "0123456789abcdef" for c in d[7:]), "DESCRIPTOR_DIGEST")
    return value

def bind_identity(outer, config_bytes, layer_refs):
    idx = decode(identity_bytes(outer, "index.json"))
    require(type(idx) is dict and idx.get("schemaVersion") == 2 and
            type(idx.get("manifests")) is list, "ARCHIVE_INDEX_SHAPE")
    selected = [descriptor(d) for d in idx["manifests"]
                if type(d) is dict and d.get("digest") == IMAGE]
    require(len(selected) == 1 and selected[0]["mediaType"] == OCI_INDEX and
            selected[0]["size"] == 1609, "EXACT_IMAGE_INDEX_DESCRIPTOR")
    ib = identity_bytes(outer, "blobs/sha256/" + IMAGE[7:])
    require(len(ib) == 1609 and "sha256:" + digest(ib) == IMAGE,
            "IMAGE_INDEX_HASH_OR_SIZE")
    image_index = decode(ib)
    require(type(image_index) is dict and image_index.get("schemaVersion") == 2 and
            image_index.get("mediaType") == OCI_INDEX and
            type(image_index.get("manifests")) is list, "IMAGE_INDEX_SHAPE")
    arm = [descriptor(d) for d in image_index["manifests"]
           if type(d) is dict and type(d.get("platform")) is dict and
           d["platform"].get("os") == "linux" and
           d["platform"].get("architecture") == "arm64"]
    require(len(arm) == 1 and arm[0]["digest"] == ARM_MANIFEST and
            arm[0]["size"] == 3149 and arm[0]["mediaType"] == OCI_MANIFEST and
            arm[0]["platform"] == {"os":"linux", "architecture":"arm64"},
            "EXACT_ARM64_DESCRIPTOR")
    mb = identity_bytes(outer, "blobs/sha256/" + ARM_MANIFEST[7:])
    require(len(mb) == 3149 and "sha256:" + digest(mb) == ARM_MANIFEST,
            "ARM64_MANIFEST_HASH_OR_SIZE")
    m = decode(mb)
    require(type(m) is dict and m.get("schemaVersion") == 2 and
            m.get("mediaType") == OCI_MANIFEST and type(m.get("layers")) is list,
            "ARM64_MANIFEST_SHAPE")
    cd = descriptor(m.get("config"))
    require(cd["mediaType"] == OCI_CONFIG and cd["digest"] == CONFIG_DIGEST and
            cd["size"] == 11270 and len(config_bytes) == cd["size"] and
            "sha256:" + digest(config_bytes) == cd["digest"],
            "CONFIG_DESCRIPTOR_HASH_OR_SIZE")
    layers = [descriptor(d) for d in m["layers"]]
    require(len(layers) == len(layer_refs) == 15 and
            len({d["digest"] for d in layers}) == len(layers), "LAYER_DESCRIPTOR_COUNT")
    for ref, d in zip(layer_refs, layers):
        require(d["mediaType"] == OCI_GZIP and 0 < d["size"] <= EXPECTED_ARCHIVE_BYTES and
                ref == "blobs/sha256/" + d["digest"][7:], "ORDERED_COMPRESSED_LAYER_REFERENCE")
    return layers, {"image_index_sha256":digest(ib),
                    "arm64_manifest_sha256":digest(mb),
                    "config_descriptor_sha256":cd["digest"][7:],
                    "config_bytes":cd["size"],
                    "other_platform_or_attestation_followed":False}

def decoded_layer(outer, item, desc, expected):
    # Strict single gzip member: zlib wbits31 validates gzip framing, CRC32 and ISIZE.
    # No gzip.GzipFile concatenation/zero-padding tolerance or compression fallback.
    global DECODED_TOTAL
    require(item.isreg() and item.sparse is None and item.type != tarfile.GNUTYPE_SPARSE and
            item.size == desc["size"], "COMPRESSED_LAYER_TYPE_OR_SIZE")
    source = outer.extractfile(item)
    require(source is not None, "LAYER_READ_FAILED")
    decoded = io.BytesIO()
    compressed_sha = hashlib.sha256()
    decoded_sha = hashlib.sha256()
    compressed_count = decoded_count = 0
    dec = zlib.decompressobj(wbits=31)
    try:
        with source:
            while True:
                tick()
                block = source.read(CHUNK)
                if not block:
                    break
                require(not dec.eof, "GZIP_TRAILING_BYTES")
                compressed_sha.update(block)
                compressed_count += len(block)
                require(compressed_count <= desc["size"], "COMPRESSED_SIZE_OVERRUN")
                pending = block
                while pending:
                    tick()
                    cap = min(CHUNK, DECODED_LAYER_LIMIT-decoded_count+1,
                              DECODED_TOTAL_LIMIT-DECODED_TOTAL+1)
                    require(cap > 0, "DECODED_SIZE_BOUND")
                    try:
                        data = dec.decompress(pending, cap)
                    except zlib.error:
                        raise SourceStop("GZIP_FRAMING_CRC_OR_SIZE_INVALID") from None
                    pending = dec.unconsumed_tail
                    decoded_count += len(data)
                    DECODED_TOTAL += len(data)
                    require(decoded_count <= DECODED_LAYER_LIMIT and
                            DECODED_TOTAL <= DECODED_TOTAL_LIMIT, "DECODED_SIZE_BOUND")
                    decoded_sha.update(data)
                    decoded.write(data)
                    require(not dec.unused_data, "GZIP_TRAILING_OR_CONCATENATED_MEMBER")
                    if dec.eof:
                        require(not pending, "GZIP_UNCONSUMED_AFTER_EOF")
                        break
            require(dec.eof and not dec.unused_data and not dec.unconsumed_tail,
                    "GZIP_TRUNCATED_OR_NONCONFORMING")
            require(compressed_count == desc["size"] and
                    "sha256:" + compressed_sha.hexdigest() == desc["digest"],
                    "COMPRESSED_DIGEST_OR_SIZE_MISMATCH")
            require("sha256:" + decoded_sha.hexdigest() == expected,
                    "UNCOMPRESSED_DIFF_ID_MISMATCH")
        decoded.seek(0)
        return decoded
    except BaseException:
        decoded.close()
        raise

def tar_ending(stream, offset):
    # tarfile.next accepts some incomplete/trailing inputs; require complete zero terminator.
    stream.seek(0, 2)
    size = stream.tell()
    require(size % 512 == 0 and offset >= 0 and size-offset >= 1024,
            "TAR_TERMINATOR_TRUNCATED")
    stream.seek(offset)
    while True:
        tick()
        block = stream.read(CHUNK)
        if not block:
            break
        require(not any(block), "TAR_TRAILING_NONZERO_DATA")

def elf_metadata(raw):
    """Fixed bounded ELF64 LE AArch64 metadata; never execute/follow suppliers."""
    require(len(raw) >= 64 and raw[:7] == b"\x7fELF\x02\x01\x01", "ELF_CLASS_ENCODING")
    require(raw[7] in (0, 3), "ELF_OSABI")
    header = struct.unpack_from("<HHIQQQIHHHHHH", raw, 16)
    kind, machine, version, entry, phoff, shoff, flags, ehsize, phsize, phnum, shsize, shnum, shstr = header
    require(kind in (2,3) and machine == 183 and version == 1 and ehsize == 64,
            "ELF_PLATFORM_OR_HEADER")
    require(phsize == 56 and 0 < phnum <= 4096 and phoff >= 64 and
            phoff + phsize * phnum <= len(raw), "ELF_PROGRAM_TABLE")
    if shnum:
        require(shsize == 64 and shoff >= 64 and shoff + shsize * shnum <= len(raw),
                "ELF_SECTION_TABLE")
    loads, interps, dynamics = [], [], []
    for number in range(phnum):
        values = struct.unpack_from("<IIQQQQQQ", raw, phoff + number * phsize)
        typ, perm, off, address, physical, filesz, memsz, align = values
        require(off <= len(raw) and filesz <= len(raw)-off and memsz >= filesz,
                "ELF_SEGMENT_RANGE")
        if typ == 1:
            loads.append((address,address+filesz,off))
        elif typ == 3:
            require(0 < filesz <= 4096, "ELF_INTERPRETER_BOUND")
            data = raw[off:off+filesz]
            require(data.endswith(b"\0") and b"\0" not in data[:-1], "ELF_INTERPRETER_STRING")
            text = data[:-1].decode("ascii","strict")
            require(text.startswith("/") and str(PurePosixPath(text)) == text and
                    all(x not in ("","..",".") for x in text.split("/")[1:]),
                    "ELF_INTERPRETER_PATH")
            interps.append(text)
        elif typ == 2:
            require(filesz % 16 == 0, "ELF_DYNAMIC_TABLE")
            dynamics.append((off,filesz))
    require(len(interps) <= 1 and len(dynamics) <= 1, "ELF_AMBIGUOUS_INITIALIZATION")
    needed, rpath, runpath = [], [], []
    if dynamics:
        off, size = dynamics[0]
        tags = []
        ended = False
        for pos in range(off,off+size,16):
            tag,value = struct.unpack_from("<qQ",raw,pos)
            if tag == 0:
                ended = True
                break
            tags.append((tag,value))
        require(ended, "ELF_DYNAMIC_UNTERMINATED")
        strings = [value for tag,value in tags if tag == 5]
        sizes = [value for tag,value in tags if tag == 10]
        require(len(strings) == len(sizes) == 1 and 0 < sizes[0] <= JSON_LIMIT,
                "ELF_DYNAMIC_STRING_TABLE")
        matches = [offset + strings[0]-lower for lower,upper,offset in loads
                   if lower <= strings[0] and strings[0]+sizes[0] <= upper]
        require(len(matches) == 1, "ELF_DYNAMIC_STRING_AMBIGUOUS")
        data = raw[matches[0]:matches[0]+sizes[0]]
        for tag,index in tags:
            if tag not in (1,15,29):
                continue
            require(index < len(data), "ELF_DYNAMIC_STRING_INDEX")
            end = data.find(b"\0",index)
            require(end >= index, "ELF_DYNAMIC_STRING_UNTERMINATED")
            text = data[index:end].decode("ascii","strict")
            require(text and all(32 <= ord(c) <= 126 for c in text),
                    "ELF_DYNAMIC_STRING_BYTES")
            (needed if tag == 1 else rpath if tag == 15 else runpath).append(text)
        require(len(rpath) <= 1 and len(runpath) <= 1 and len(needed)==len(set(needed)),
                "ELF_DYNAMIC_STRING_DUPLICATE")
    return {"class":"ELF64","encoding":"little-endian","machine":"AArch64",
            "type":"ET_EXEC" if kind == 2 else "ET_DYN",
            "PT_INTERP":interps,"DT_NEEDED":needed,"DT_RPATH":rpath,"DT_RUNPATH":runpath,
            "supplier_limit":"Declared strings nominate later fixed source scopes; no supplier body or lookup/launch is established."}

def main():
    global START, DECODED_TOTAL, ROOT
    require(len(sys.argv) == 2, "FIXED_ROOT_ARGUMENT")
    ROOT = sys.argv[1]
    START = time.monotonic()
    DECODED_TOTAL = 0
    os.umask(0o077)
    rfd = root_fd()
    archive_fd = inspect_fd = None
    try:
        inspect_fd, ibefore = open_input(rfd, "00-IMAGE-IDENTITY.stdout.bin")
        inspected_bytes = bounded_fd(inspect_fd, JSON_LIMIT)
        require(len(inspected_bytes) == 1411 and digest(inspected_bytes) == EXPECTED_INSPECT_SHA,
                "CAPTURED_INSPECTION_IDENTITY")
        inspected = decode(inspected_bytes)
        require(type(inspected) is dict and set(inspected) ==
                {"Id", "Os", "Architecture", "RepoDigests", "RootFS", "Entrypoint"},
                "INSPECTION_SHAPE")
        require(inspected["Id"] == IMAGE and inspected["Os"] == "linux" and
                inspected["Architecture"] == "arm64", "IMAGE_IDENTITY_MISMATCH")
        require(type(inspected["RepoDigests"]) is list and
                all(type(x) is str for x in inspected["RepoDigests"]),
                "PROVENANCE_SHAPE")
        rf = inspected["RootFS"]
        require(type(rf) is dict and rf.get("Type") == "layers" and
                type(rf.get("Layers")) is list and
                all(type(x) is str for x in rf["Layers"]), "ROOTFS_SHAPE")
        stable(rfd, "00-IMAGE-IDENTITY.stdout.bin", inspect_fd, ibefore)
        archive_fd, abefore = open_input(rfd, "image.tar")
        raw = os.fdopen(os.dup(archive_fd), "rb")
        with raw:
            h = hashlib.sha256()
            for block in iter(lambda: raw.read(CHUNK), b""):
                tick()
                h.update(block)
            archive_sha = h.hexdigest()
            require(abefore.st_size == EXPECTED_ARCHIVE_BYTES and archive_sha == EXPECTED_ARCHIVE_SHA,
                    "CAPTURED_ARCHIVE_IDENTITY")
            raw.seek(0)
            # Docker save uncompressed tar only. No archive extraction API is used.
            with tarfile.open(fileobj=raw, mode="r:") as outer:
                manifest_item = selected_member(outer, "manifest.json")
                require(manifest_item.sparse is None and manifest_item.type != tarfile.GNUTYPE_SPARSE,
                        "SPARSE_LEGACY_MANIFEST")
                manifest_bytes = member_bytes(outer, manifest_item, JSON_LIMIT)
                manifest = decode(manifest_bytes)
                require(type(manifest) is list and len(manifest) == 1 and
                        type(manifest[0]) is dict, "MANIFEST_SELECTION")
                entry = manifest[0]
                require("Config" in entry and "Layers" in entry and
                        type(entry["Layers"]) is list, "MANIFEST_SHAPE")
                config_ref = reference(entry["Config"])
                layer_refs = [reference(x) for x in entry["Layers"]]
                require(len(layer_refs) == len(set(layer_refs)), "DUPLICATE_LAYER_REFERENCE")
                config_bytes = identity_bytes(outer, config_ref)
                compressed_layers, identity_binding = bind_identity(outer, config_bytes, layer_refs)
                # Unrelated config values are parsed only as opaque JSON structure;
                # Config.Env/history are not queried, interpreted, emitted or retained separately.
                config = decode(config_bytes)
                require(type(config) is dict and config.get("os") == "linux" and
                        config.get("architecture") == "arm64", "CONFIG_PLATFORM")
                require(type(config.get("rootfs")) is dict and
                        config["rootfs"].get("type") == "layers" and
                        config["rootfs"].get("diff_ids") == rf["Layers"] and
                        len(layer_refs) == len(rf["Layers"]), "ORDERED_LAYER_IDENTITY")
                require(type(config.get("config")) is dict and
                        config["config"].get("Entrypoint") == inspected["Entrypoint"],
                        "ENTRYPOINT_MISMATCH")
                # Only this fixed leaf and their literal ancestors are projected.
                # Header state is resolved across all layers; no intermediate link is followed.
                fixed = ("usr", "usr/bin", TARGET)
                leaves = (TARGET,)
                whiteouts = {
                    ".wh..wh..opq": "", ".wh.usr": "usr",
                    "usr/.wh..wh..opq": "usr/", "usr/.wh.bin": "usr/bin",
                    "usr/bin/.wh..wh..opq": "usr/bin/", "usr/bin/.wh.perl": TARGET,
                }
                overlay = {}
                verified = []
                for layer_ref, expected, desc in zip(layer_refs, rf["Layers"], compressed_layers):
                    item = selected_member(outer, layer_ref)
                    # All compressed/decoded integrity checks precede even header interpretation.
                    stream = decoded_layer(outer, item, desc, expected)
                    verified.append(expected)
                    with stream, tarfile.open(fileobj=stream, mode="r:") as layer:
                        seen = set()
                        removals = []
                        entries = {}
                        for member in layer:
                            tick()
                            name = normalized(member.name)
                            if name not in fixed and name not in whiteouts:
                                continue
                            require(name not in seen, "AMBIGUOUS_OVERLAY_TARGET")
                            seen.add(name)
                            if name in whiteouts:
                                require(member.isreg() and member.size == 0 and
                                        member.sparse is None and member.type != tarfile.GNUTYPE_SPARSE,
                                        "UNSUPPORTED_WHITEOUT")
                                removals.append(whiteouts[name])
                                continue
                            kind = ("directory" if member.isdir() else
                                    "regular" if member.isreg() else
                                    "symlink" if member.issym() else
                                    "hardlink" if member.islnk() else "unsupported")
                            if name in leaves:
                                require(member.size <= ELF_LIMIT, "SOURCE_SIZE_BOUND")
                            entries[name] = {
                                "kind": kind, "linkname": member.linkname, "mode": member.mode,
                                "sparse": member.sparse is not None or member.type == tarfile.GNUTYPE_SPARSE,
                                "layer_ref": layer_ref, "offset": member.offset_data,
                                "size": member.size, "type_hex": member.type.hex(),
                            }
                        tar_ending(stream, layer.offset)
                        # Whiteouts affect inherited entries, not same-layer replacements.
                        # Trailing slash means opaque directory children only.
                        for cut in removals:
                            for path in tuple(overlay):
                                if (cut == "" or
                                    (cut.endswith("/") and path.startswith(cut)) or
                                    (not cut.endswith("/") and
                                     (path == cut or path.startswith(cut + "/")))):
                                    del overlay[path]
                        # A non-directory ancestor replaces its inherited subtree.
                        # Apply ancestor state before same-layer fixed children, regardless of tar order.
                        for name in sorted(entries, key=lambda p: (p.count("/"), p)):
                            record = entries[name]
                            if name not in leaves and record["kind"] != "directory":
                                for path in tuple(overlay):
                                    if path.startswith(name + "/"):
                                        del overlay[path]
                            overlay[name] = record
                require(TARGET in overlay, "FINAL_PERL_MISSING")
                require(all(overlay.get(p, {}).get("kind") == "directory" and
                            not overlay[p]["sparse"] for p in ("usr", "usr/bin")),
                        "FINAL_TARGET_ANCESTOR_NONDIR_OR_SPARSE")
                final = overlay[TARGET]
                # Exact link header is a stop fact, never followed. It can only
                # nominate a later separately qualified fixed target.
                if final["kind"] in ("symlink", "hardlink"):
                    # Emit only the one final header nomination. It is not a
                    # supplier read, followed link or executable-presence fact.
                    stable(rfd,"image.tar",archive_fd,abefore)
                    stable(rfd,"00-IMAGE-IDENTITY.stdout.bin",inspect_fd,ibefore)
                    print(json.dumps({"status":"SOURCE_REFUSED",
                        "code":"FINAL_PERL_LINK_REQUIRES_SEPARATE_SCOPE",
                        "fixed_path":TARGET,"final_link_type":final["kind"],
                        "final_link_header":final["linkname"],
                        "link_body_bytes":final["size"],"final_overlay_complete":True}))
                    raise SourceStop("FINAL_PERL_LINK_REQUIRES_SEPARATE_SCOPE")
                require(final["kind"] == "regular" and not final["sparse"],
                        "FINAL_PATH_LINK_OR_NONREGULAR")
                require(type(final["mode"]) is int and final["mode"] & 0o111,
                        "FINAL_EXECUTABLE_MODE")
                require(0 < final["size"] <= ELF_LIMIT, "SOURCE_SIZE_BOUND")
                ordinal = layer_refs.index(final["layer_ref"])
                stream = decoded_layer(outer,selected_member(outer,final["layer_ref"]),
                                       compressed_layers[ordinal],rf["Layers"][ordinal])
                with stream:
                    stream.seek(final["offset"])
                    executable = stream.read(final["size"])
                require(len(executable) == final["size"], "ELF_BODY_TRUNCATED")
                metadata = elf_metadata(executable)
                report = {"status":"SOURCE_FACT_ONLY","image":IMAGE,
                    "platform":"linux/arm64","archive_bytes":abefore.st_size,
                    "archive_sha256":archive_sha,"manifest_sha256":digest(manifest_bytes),
                    "config_sha256":digest(config_bytes),"ordered_diff_ids":verified,
                    "identity_binding":identity_binding,"gzip_single_member_validated":True,
                    "decoded_bytes_all_passes":DECODED_TOTAL,
                    "decoded_layer_cap":DECODED_LAYER_LIMIT,"decoded_total_cap":DECODED_TOTAL_LIMIT,
                    "repository_digests":inspected["RepoDigests"],
                    "provenance_limit":"Cached source metadata, not registry signature proof.",
                    "fixed_path":"/usr/bin/perl","final_overlay_complete":True,
                    "executable_bytes":len(executable),"executable_sha256":digest(executable),
                    "executable_mode":final["mode"],"ELF":metadata,
                    "limits":"No executable launch, Socket supplier presence, effective startup, relay/EOF/isolation/SQL or ACT behavior proof."}
        stable(rfd, "image.tar", archive_fd, abefore)
        stable(rfd, "00-IMAGE-IDENTITY.stdout.bin", inspect_fd, ibefore)
        body = (json.dumps(report, sort_keys=True, indent=2) + "\n").encode()
        fd = os.open("SOURCE-FACT-PERL.json", os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                     0o600, dir_fd=rfd)
        with os.fdopen(fd, "wb") as output:
            output.write(body)
        print(json.dumps({"status": "SOURCE_FACT_ONLY", "bytes": len(body), "sha256": digest(body)}))
    finally:
        if archive_fd is not None:
            os.close(archive_fd)
        if inspect_fd is not None:
            os.close(inspect_fd)
        os.close(rfd)

if __name__ == "__main__":
    main()
