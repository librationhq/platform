# Offline job input disk

The trusted host supervisor runs the installed packer with isolated Python 3.14. Hand it a fresh, quiescent sparse checkout from the protected producer and a new output path in a runner-owned mode-0700 staging directory on the slot volume. The packer rejects extended ACLs on that directory. The installed supervisor provisions and verifies the ownership and ACLs of its trusted ancestors before running the packer. The packer reports the completed image's SHA-256 on stdout. Pass the exact checkout SHA independently from the protected workflow.

```sh
python3.14 -I "$installed_road/runner/job_input.py" \
  --checkout "$checkout" --sha "$commit" --job suite --group 1 \
  --output "$stage/input.raw"
```

For the fixed job use `--job fixed` and omit `--group`. The slot launcher receives the file and the emitted digest. It attaches the image to the Linux guest as a read-only block device. The guest supervisor reads the device as an uncompressed USTAR stream and verifies the selected job and SHA. It extracts source members under a fresh guest directory before exposing a guest-only copy to the test container.

The first member is `manifest.json`, a single ASCII JSON line with `schema` set to `libration-job-input-1`, the exact 40-digit lowercase `sha`, `job` set to `suite` or `fixed`, and `group` set to an integer from 1 through 8 for `suite` or JSON `null` for `fixed`. All following members are regular files under `tree/` in path order. The file modes are `0644` or `0755` according to the Git executable bit. Ownership and time fields are deterministic. There are no directory, link or extension headers. The image is a multiple of 512 bytes. Bounds are 8,192 allowed paths, 16 MiB of metadata per input or Git query, 16 MiB per source file, and 256 MiB of aggregate source bytes.

The packer uses the installed path map to exclude founder paths, including folded variants, and skips Git metadata, environment files and common credential-file names. It reads the exact commit's local tree metadata with network access disabled in Git, compares it with the local checkout index, and reads only resulting tracked files through no-follow descriptors. Under the protected checkout’s full-tree include with explicit exclusions, a skip-worktree flag on any remaining permitted name is an error. A file must have the checked-out Git blob identity and executable bit. The road's key-shape expressions screen names and bytes before export. The protected producer still owns the initial checkout and its credential boundary, including the files it allows Git to fetch. Keep the protected packer, path map and Python interpreter apart from candidate code and run the packer before candidate execution.

The format supports a normal sparse clone with its own `.git` directory, local SHA-1 objects, a conventional unsplit index and tracked regular files. A selected Git symlink or submodule, missing local metadata, a dirty checkout, or an unsafe staging target leaves the output unpublished. The packer adds only the relative source paths and fixed manifest. A path absent from the protected inventory stays excluded regardless of its index flag. It applies the road's defined credential shapes, which do not cover arbitrary encodings or every possible credential value.

## Git index inside the guest

Build the fixture index inside `tree/` from the verified regular members, before the container runs. Start with `git init --quiet --template= --object-format=sha1` under a sanitized environment with system and global Git configuration disabled. For each extracted file, pass its raw bytes to `git hash-object -w --stdin --no-filters`. Send one NUL-terminated record per file to `git update-index -z --index-info` with the format `MODE SP OBJECT_ID TAB RELATIVE_PATH NUL`. Compute `MODE` as `100644` or `100755` from the member. Use an argument vector and stream the bytes and index records over stdin.

Verify that `git ls-files -z` returns exactly the extracted `tree/` names without the archive prefix. This supplies the tracked-tree inventory that `test_fictional_register.py` uses. The manifest remains the source of the original commit identity. The guest repository has new local metadata and an index only, without a remote or history.

Run the standalone fictional fixtures with `python3.14 road/runner/test_job_input.py`.
