The frozen README's phrase "links the existing dependencies read-only for use"
overstates the filesystem boundary. The runner reuses the existing installation
through a symlink; it does not install a read-only mount or permission boundary.
No install was run, but no unchanged-complete-dependency-tree claim was measured.
Tool-generated caches are distinct from the six source/config inputs whose
unchanged hashes were checked. The recorded TypeScript and nine-test results
and their input bytes are unaffected. This correction preserves the original
README and evidence manifest rather than silently changing their bound bytes.
