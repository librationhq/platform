#!/usr/bin/env bash
# ============================================================================
#  crucible/boot.sh  —  ONE COMMAND BOOTS THE CONTEXT  (D-087)
#
#  THREE MODES, ONE FILE:
#
#    bash crucible/boot.sh --freeze   THE STAMP.  Takes the tip from
#                                     `git rev-parse HEAD` — never from an
#                                     argument, a flag, or the environment —
#                                     writes it into this file's CRUCIBLE_TIP
#                                     line, and regenerates BOOK_0_MANIFEST.md
#                                     §4 (header + hash table).  The founder
#                                     commits those two files: that commit is
#                                     THE STAMP.
#    bash crucible/boot.sh --verify   ACTS 1–2 only.  Writes nothing.
#                                     Exit 0: the tree IS the frozen record.
#                                     Exit 1: a loud, named refusal.
#    bash crucible/boot.sh            THE BOOT PROPER (acts 1–5).  STILL A
#                                     SKELETON — acts 3–5 are sketches and
#                                     the guard in `main` refuses before them.
#                                     The pass-opening builds them.
#
#  WHY THE STAMP IS ITS OWN COMMIT (exchange/PROGRAM_2026-09-02.md, step 1):
#  a commit cannot carry its own sha.  So CRUCIBLE_TIP names the commit whose
#  TREE is frozen, and the stamp lands one commit later touching ONLY the two
#  stamp lines — this file's CRUCIBLE_TIP and the manifest's §4 block.  Act 1
#  verifies exactly that shape, so the verifier can run at the stamp commit
#  and at every descendant that moved nothing bound.  Before this, act 1
#  demanded HEAD == tip and could pass at no commit at all.
# ============================================================================

set -uo pipefail
# NOTE, deliberate and not an oversight: no `-e`.  Every failure below is
# caught and REPORTED by name.  `set -e` would exit silently on the first
# non-zero and turn a loud refusal into a quiet one — the exact class
# `fix_plan.md` records twice (the discarded nohup exit code; the pipe whose
# last command was `tail`).  We read RESULTS, never exit codes.

# git is act 1's witness, and where the witness looks must be OURS to say.
# These six variables aim git at another repository, index, or object store
# while $ROOT on disk is something else; a `git replace` ref hangs another
# commit's content on the tip's sha while the literal below stays true.
# Drop them all before the first git call.  (The runtime itself — PATH,
# the git and shasum binaries — the verifier trusts; that is docketed.)
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_OBJECT_DIRECTORY \
      GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_COMMON_DIR
export GIT_NO_REPLACE_OBJECTS=1

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
CRUCIBLE="$ROOT/crucible"
MANIFEST="$CRUCIBLE/BOOK_0_MANIFEST.md"
BOOT="$CRUCIBLE/boot.sh"
DOSSIER="$CRUCIBLE/DOSSIER"
# The command, verbatim, captured at script level: inside a function `$*`
# would be that function's own arguments.  This is GENERATED_BY.
INVOKED_AS="$0 $*"

# Written by `--freeze`, and by nothing else.  A literal here, never an
# argument: the tip is a FACT about the frozen record, not a knob the boot
# may be pointed at.  Anything but a 40-char sha means: not stamped.
CRUCIBLE_TIP="08dd6252b91221e1bf3d869c32a9caad0a805a5d"

# The founder's named engine (D-087).  Also a literal, for the same reason.
ENGINE="gpt-5.6-sol"
REASONING="max"

fail() { printf '\n  ✗ REFUSED — %s\n\n' "$*" >&2; exit 1; }
note() { printf '  · %s\n' "$*"; }


# ---------------------------------------------------------------------------
# THE MANIFEST, READ
#   Small parsers shared by --freeze and --verify, so the writer and the
#   checker cannot disagree about which bytes mean what.
# ---------------------------------------------------------------------------

# The §4 fenced block's content: every line strictly between its two fences.
manifest_block() {
  awk 's==2 && /^```/ {exit}
       s==2 {print}
       s==1 && /^```/ {s=2; next}
       /^## §4/ {s=1}' "$MANIFEST"
}

# One header field of the block, by name.
manifest_field() { manifest_block | awk -v k="$1" '$1==k {print $2; exit}'; }

# The bytes MANIFEST_SHA256 is computed over: every line strictly after its
# own line, to the end of the block, each newline-terminated.
manifest_body() { manifest_block | awk 'f {print}  $1=="MANIFEST_SHA256" {f=1}'; }

# The table: `<sha256>  <bytes>  <path>` rows, after the header.
manifest_rows() { manifest_block | awk 'f && NF==3 {print}  $1=="MANIFEST_SHA256" {f=1}'; }

# Stdin minus the §4 block's content (both fences kept).  Act 1 compares the
# manifest at the tip against the manifest at HEAD through this, so a stamp
# may change the block and nothing else.
strip_block() {
  awk 's==2 && /^```/ {s=3}
       s==2 {next}
       s==1 && /^```/ {s=2}
       /^## §4/ {s=1}
       {print}'
}

# §2 → `bound <path>` or `optional <path>`, one per line, in §2's order.
#   · the first column of every table row, every backticked name in it;
#   · a bare name (no `/`) after the first in a cell inherits that cell's
#     directory (`exchange/sealed-lane/EXAM1_INDEPENDENT.md`, `EXAM2_HORIZON.md`);
#   · a row whose second column says "not yet written" or "regenerates at
#     freeze" is OPTIONAL — skipped only while its file is absent;
#   · the manifest itself never has a row: a file cannot carry its own hash.
#     MANIFEST_SHA256 and act 1 cover it.
bind_list() {
  awk -v self="${MANIFEST#$ROOT/}" '
    /^## §2/ {on=1; next}
    /^## §3/ {on=0}
    !on || $0 !~ /^\|/ {next}
    {
      split($0, c, "|"); cell=c[2]; rest=c[3]
      if (cell ~ /^ *path *$/ || cell ~ /^ *-+ *$/) next
      kind = (rest ~ /not yet written/ || rest ~ /regenerates at freeze/) ? "optional" : "bound"
      dir=""; n=0
      while (match(cell, /`[^`]+`/)) {
        name=substr(cell, RSTART+1, RLENGTH-2); cell=substr(cell, RSTART+RLENGTH)
        if (n==0 && name ~ /\//) { dir=name; sub(/[^\/]*$/, "", dir) }
        if (n>0 && name !~ /\//) name=dir name
        n++
        if (name != self) print kind, name
      }
    }' "$MANIFEST"
}

# The paths that must have a row: every bound path, plus every optional path
# that exists.  Sorted, C collation — the table's order.
bound_paths() {
  local kind path
  while read -r kind path; do
    if [ "$kind" = bound ] || [ -f "$ROOT/$path" ]; then printf '%s\n' "$path"; fi
  done < <(bind_list) | LC_ALL=C sort -u
}

# The optional paths that are absent — said aloud, never silently dropped.
note_skipped() {
  local kind path
  while read -r kind path; do
    if [ "$kind" = optional ] && [ ! -f "$ROOT/$path" ]; then
      note "skipped — §2 marks it not yet written / regenerating, and it is absent: $path"
    fi
  done < <(bind_list)
}

# Rewrite a file through a filter, by a NEW inode: `cp -p` keeps the mode,
# `mv` swaps the name.  This file rewrites ITSELF at the freeze; bash keeps
# reading the old inode, so the swap is safe.
rewrite() {
  local f="$1" t="$1.freeze.$$"; shift
  cp -p "$f" "$t" || fail "cannot stage $f"
  "$@" "$f" > "$t" || fail "cannot rewrite $f"
  mv "$t" "$f" || fail "cannot replace $f"
}


# ---------------------------------------------------------------------------
# ACT 1 · VERIFY THE TIP
#   The frozen record is a commit, not a mood.  The tip is an ancestor of
#   HEAD; nothing bound moved between them; the two stamp files moved ONLY
#   on their stamp lines; the tree is clean; every tracked file on disk is
#   the tip's blob, byte for byte.  Refuse loudly on each.
# ---------------------------------------------------------------------------
act_1_verify_tip() {
  printf '\n[1/5] THE TIP\n'

  local head dirty flagged top
  # bash keeps the LAST assignment, and (b′) below strips every such line
  # before comparing: a second CRUCIBLE_TIP= line could aim this verifier
  # at another commit with the founder's line untouched above it.
  [ "$(grep -c '^CRUCIBLE_TIP=' "$BOOT" | tr -d ' ')" = 1 ] \
    || fail "crucible/boot.sh must carry exactly one CRUCIBLE_TIP= line."

  printf '%s\n' "$CRUCIBLE_TIP" | grep -Eq '^[0-9a-f]{40}$' \
    || fail "NOT STAMPED.  CRUCIBLE_TIP in crucible/boot.sh reads
        $CRUCIBLE_TIP
      No freeze has happened.  The stamp is \`bash crucible/boot.sh --freeze\`
      at the tip, then a commit of the two files it wrote — the founder's act."

  head="$(git -C "$ROOT" rev-parse HEAD 2>/dev/null)" \
    || fail "not a git repo at $ROOT"

  # git answers for the tree IT was pointed at.  `core.worktree`, `core.bare`
  # or any other redirection makes every question act 1 asks below a
  # question about some other tree than the one act 2 reads from disk.  In
  # the real repo `pwd -P` and `--show-toplevel` are one path, so this holds
  # at the stamp.
  top="$(git -C "$ROOT" rev-parse --show-toplevel 2>/dev/null)"
  [ "$top" = "$ROOT" ] \
    || fail "GIT IS NOT LOOKING AT \$ROOT.
        root      $ROOT
        toplevel  ${top:-(none — git has no work tree here)}
      core.worktree, core.bare or another redirection has aimed git at a
      different tree than the one on disk.  Nothing act 1 asks git would
      be about this tree."

  git -C "$ROOT" cat-file -e "$CRUCIBLE_TIP^{commit}" 2>/dev/null \
    || fail "TIP UNKNOWN.  $CRUCIBLE_TIP is not a commit this clone has."

  # (a) the tip is an ancestor of HEAD
  git -C "$ROOT" merge-base --is-ancestor "$CRUCIBLE_TIP" "$head" \
    || fail "TIP DRIFT.
        tip   $CRUCIBLE_TIP
        HEAD  $head
      HEAD does not descend from the tip.  The books, the manifest, and
      Book III were all generated at the tip.  Check out its line, or
      re-freeze.  Do not proceed."

  # (b) nothing bound moved since the tip — only the two stamp files may
  #     differ, and (b′) those only on their stamp lines.  --no-ext-diff:
  #     an external diff helper (GIT_EXTERNAL_DIFF, diff.external) whose
  #     exit code git is told to trust would otherwise answer for the diff.
  git -C "$ROOT" diff --quiet --no-ext-diff "$CRUCIBLE_TIP" "$head" -- . \
      ':(exclude)crucible/boot.sh' ':(exclude)crucible/BOOK_0_MANIFEST.md' \
    || fail "BOUND PATHS MOVED SINCE THE TIP.  Only the two stamp files may
      change after $CRUCIBLE_TIP, and these did:
$(git -C "$ROOT" diff --stat "$CRUCIBLE_TIP" "$head" -- . \
      ':(exclude)crucible/boot.sh' ':(exclude)crucible/BOOK_0_MANIFEST.md')
      The tree is not the frozen record.  Re-freeze, or check out the tip."

  cmp -s <(git -C "$ROOT" show "$CRUCIBLE_TIP:crucible/boot.sh" | grep -v '^CRUCIBLE_TIP=') \
         <(git -C "$ROOT" show "$head:crucible/boot.sh" | grep -v '^CRUCIBLE_TIP=') \
    || fail "crucible/boot.sh MOVED BEYOND ITS STAMP LINE since the tip.
      After $CRUCIBLE_TIP only the CRUCIBLE_TIP= line may change.  A boot
      whose verifier was edited after the freeze verifies nothing."

  cmp -s <(git -C "$ROOT" show "$CRUCIBLE_TIP:crucible/BOOK_0_MANIFEST.md" | strip_block) \
         <(git -C "$ROOT" show "$head:crucible/BOOK_0_MANIFEST.md" | strip_block) \
    || fail "crucible/BOOK_0_MANIFEST.md MOVED OUTSIDE ITS §4 BLOCK since the tip.
      After $CRUCIBLE_TIP only the §4 hash table may change.  The bind list
      is frozen with everything it binds."

  # (c) git's eyes are open.  An `--assume-unchanged` or `--skip-worktree`
  #     flag hides an edit and a deletion from `status` and `diff` alike —
  #     on a bound path, and on the tracked code tree that the tip sha
  #     alone binds and no §4 row enumerates.  Nothing act 1 asks git can
  #     see behind such a flag, so a flagged index is refused outright.
  #     A failed git call is not a clean answer; and the grep is a second
  #     step because under pipefail a pipe would report grep's no-match 1
  #     over git's failure.
  flagged="$(git -C "$ROOT" ls-files -v)" \
    || fail "git could not answer \`ls-files\`.  An empty answer is not a clean one."
  flagged="$(printf '%s\n' "$flagged" | grep -E '^[a-zS]')"
  [ -z "$flagged" ] \
    || fail "INDEX FLAGS SET.  git has been told not to look at these tracked paths
      (\`update-index --assume-unchanged\` / \`--skip-worktree\`), and an edit or
      a deletion behind such a flag is invisible to every question act 1 asks:
$flagged
      Clear them: \`git update-index --no-assume-unchanged --no-skip-worktree <path>\`."

  # (d) a dirty tree is drift too — the manifest hashes committed bytes.
  #     core.trustctime and core.checkStat are forced: with ctime distrusted,
  #     a same-size in-place edit whose mtime was put back matches the stat
  #     cache and status says nothing.  A failed status is not a clean one.
  #     CEILING, stated not cured: an ignored file is outside the record BY
  #     DESIGN — `.git/info/exclude` with `*` and a planted untracked file
  #     verifies, exactly as the real repo's `.gitignore`d files do; so does
  #     `status.showUntrackedFiles=no` with the same plant — the same
  #     clothing, one config key over.
  dirty="$(git -C "$ROOT" -c core.trustctime=true -c core.checkStat=default status --porcelain)" \
    || fail "git could not answer \`status\`.  An empty answer is not a clean one."
  [ -z "$dirty" ] \
    || fail "WORKING TREE NOT CLEAN.  The manifest pins committed bytes.
$dirty"

  # (e) the two stamp files on disk ARE the ones committed at HEAD.  Act 2
  #     reads the §4 block from DISK — it may change after the tip by design
  #     — so an UNCOMMITTED re-seat of a row had only (d) between it and a
  #     green, and (d) asks a `status` that a sleeping `core.fsmonitor` hook
  #     or a `filter=` whose clean side hands back HEAD's bytes can silence.
  #     `git show` reads the object store; no hook, filter or stat cache
  #     stands in that path.  This file too, for the same reason: it is the
  #     verifier, and it runs from disk.
  #     This pins the DISK to HEAD, and no more.  A re-seat that was
  #     COMMITTED — by plumbing past the sleeping hook (`hash-object -w`,
  #     `update-index --cacheinfo`, `commit-tree`), or by `-c filter.pin.
  #     clean=cat add` past the filter — passes here by construction, the
  #     disk being the commit.  That half is act 2(a′)'s: every row is read
  #     back against the TIP's blob, not HEAD's.
  cmp -s "$MANIFEST" <(git -C "$ROOT" show "$head:crucible/BOOK_0_MANIFEST.md") \
    || fail "crucible/BOOK_0_MANIFEST.md ON DISK IS NOT THE ONE COMMITTED AT HEAD.
      Act 2 reads the §4 table from disk, so the disk must be the commit —
      an uncommitted re-seat of a row would bless a tampered bound file."
  cmp -s "$BOOT" <(git -C "$ROOT" show "$head:crucible/boot.sh") \
    || fail "crucible/boot.sh ON DISK IS NOT THE ONE COMMITTED AT HEAD.
      The verifier runs from disk, so the disk must be the commit — a
      verifier edited after the stamp verifies nothing."

  # (f) EVERY tracked file at the tip, its raw bytes on disk against the
  #     tip's blob.  The tip sha binds the whole tree (§2.9) and no §4 row
  #     enumerates the unbound part of it, so act 1's only witness to an
  #     edit of an UNBOUND tracked file was (d)'s `status` — which the
  #     sleeping hook silences at any size and the pinning filter at the
  #     same size.  Its own function, so it can be run alone with
  #     CRUCIBLE_TIP set by hand against a tree that is not stamped.
  act_1f_tracked_disk

  note "tip $CRUCIBLE_TIP"
  note "HEAD $head — descends from the tip; nothing bound moved; clean"
}

# The whole tracked tree at the tip, hashed from the raw bytes on disk.
#   `git ls-tree` reads the object store for the tip's blobs; `git
#   hash-object --no-filters` reads each file as it is — no clean filter,
#   no attribute, no line-ending conversion, no fsmonitor hook and no stat
#   cache stands in that path — and a path missing on disk is refused by
#   name, so a deletion the hook hid is caught here.  The two stamp files
#   are excepted: (b′) and (e) pin them, and they differ from the tip by
#   design after the stamp.  A symlink is hashed by its target, byte for
#   byte (`readlink -n`), which is the blob git stores for one —
#   `--stdin-paths` would follow the link, and a `$(...)` would strip a
#   trailing newline from the target; a gitlink is refused, a submodule's
#   content being another repository's; a directory that is a symlink on
#   disk is refused, its leaves being served through the link; the
#   executable bit is compared unless git itself ignores it here
#   (`core.fileMode=false`: a filesystem that cannot hold the bit).  A path
#   git itself must quote — a double quote, a backslash, or a control byte
#   such as a newline, a tab or a carriage return in the name — is refused
#   rather than guessed at: `hash-object --stdin-paths` reads one path per
#   line, C-unquotes a line beginning with `"` and drops a CR before the
#   LF, and would open some other file than the one queued.
#   CEILINGS, stated not cured: an untracked plant is outside the record by
#   design, as (d) says; `core.fileMode=false` set by hand hides a bit flip,
#   as git's own status would; `-x` is the caller's access — the owner's
#   bit for the owner, as git's 100755 is; and a tip that legitimately used
#   `text eol=`, `ident`, `filter=` or `working-tree-encoding` attributes,
#   or a sparse checkout, would refuse here — right for this record, whose
#   tip carries no attributes.
act_1f_tracked_disk() {
  local tab tree line mode sha path paths shas hashed drifted counted filemode disk
  tab=$'\t'
  # core.quotePath=false: git quotes only what it MUST, so once the quoted
  # class is refused every path read below is raw and one per line.
  tree="$(git -C "$ROOT" -c core.quotePath=false ls-tree -r "$CRUCIBLE_TIP")" \
    || fail "git could not answer \`ls-tree\` at the tip.  An empty answer is not a clean one."
  case "$tree" in *"$tab\""*)
    fail "A TRACKED PATH AT THE TIP MUST BE QUOTED.  git itself has to quote these
      names (a double quote, a backslash, or a control byte such as a newline
      or a carriage return), and \`hash-object --stdin-paths\` would read such
      a line as some other path — the record will not guess at them:
$(printf '%s\n' "$tree" | grep "$tab\"" | cut -f2- | sed 's/^/  /')" ;;
  esac

  drifted=""
  # a tracked directory that is a symlink on disk serves its leaves through
  # the link: the bytes below may match, the tree does not
  while IFS= read -r path; do
    [ ! -L "$ROOT/$path" ] || drifted="$drifted"$'\n'"  LINKED   $path/  (a directory at the tip; a symlink on disk)"
  done < <(git -C "$ROOT" -c core.quotePath=false ls-tree -r -d --name-only "$CRUCIBLE_TIP")

  filemode="$(git -C "$ROOT" config --bool core.fileMode)" || filemode=true
  paths=""; shas=""; counted=0
  while IFS= read -r line; do
    path="${line#*$tab}"; mode="${line%% *}"; sha="${line%%$tab*}"; sha="${sha##* }"
    case "$path" in crucible/boot.sh|crucible/BOOK_0_MANIFEST.md) continue ;; esac
    counted=$((counted+1))
    case "$mode" in
      100644|100755)
        if   [ -L "$ROOT/$path" ]; then drifted="$drifted"$'\n'"  EDITED   $path  (a symlink where the tip has a file)"
        elif [ ! -f "$ROOT/$path" ]; then drifted="$drifted"$'\n'"  MISSING  $path"
        else
          paths="$paths$path"$'\n'; shas="$shas$sha"$'\n'
          disk=100644; [ -x "$ROOT/$path" ] && disk=100755
          [ "$filemode" = false ] || [ "$disk" = "$mode" ] \
            || drifted="$drifted"$'\n'"  MODE     $path  (tip $mode, on disk $disk)"
        fi ;;
      120000)
        if   [ ! -L "$ROOT/$path" ]; then drifted="$drifted"$'\n'"  MISSING  $path  (a symlink at the tip; none on disk)"
        elif [ "$(readlink -n "$ROOT/$path" | git -C "$ROOT" hash-object --stdin)" != "$sha" ]; then
             drifted="$drifted"$'\n'"  EDITED   $path  (a symlink, retargeted)"
        fi ;;
      160000)
        fail "A SUBMODULE AT THE TIP.  $path is a gitlink (mode 160000), and a
      submodule's content is another repository's — outside this record." ;;
      *) fail "AN ENTRY OF UNKNOWN MODE AT THE TIP.  $mode $path" ;;
    esac
  done <<< "$tree"

  if [ -n "$paths" ]; then
    hashed="$(printf '%s' "$paths" | git -C "$ROOT" hash-object --no-filters --stdin-paths)" \
      || fail "git could not hash the tracked files on disk.  An empty answer is not a clean one."
    [ "$(printf '%s\n' "$hashed" | wc -l | tr -d ' ')" = "$(printf '%s' "$paths" | wc -l | tr -d ' ')" ] \
      || fail "git hashed a different number of files than it was given; nothing below would align."
    drifted="$drifted$(paste <(printf '%s' "$shas") <(printf '%s\n' "$hashed") <(printf '%s' "$paths") \
      | awk -F'\t' '$1 != $2 { sub(/^[^\t]*\t[^\t]*\t/, ""); printf "\n  EDITED   %s", $0 }')"
  fi

  [ -z "$drifted" ] \
    || fail "TRACKED FILES DRIFTED FROM THE TIP ON DISK.  The tip sha binds every
      tracked path (§2.9), and these are not the tip's on disk:$drifted
      No §4 row and no \`status\` stands between an unbound tracked file and
      the record; this comparison does.  The tree is not the frozen record."

  note "$counted tracked files at the tip are on disk, byte for byte (the two stamp files aside)"
}


# ---------------------------------------------------------------------------
# ACT 2 · VERIFY WHOLENESS
#   Every bound file, by hash and by size.  Refuse LOUDLY on any drift —
#   never warn, never continue.  A missing file is drift.  An extra bound
#   file is drift.  The manifest verifies ITSELF first, so a tampered
#   manifest cannot bless its own table.
#
#   Why this exists beside act 1: git is the tip's witness, and git has a
#   content contract act 1 cannot see past — an `eol=` or `filter=`
#   attribute puts bytes on disk that differ from the index BY DESIGN, and
#   git calls that clean.  The hashes read the disk.  Act 1(f) now reads
#   the raw disk too, tree-wide; act 2 stays the §4 table's own witness —
#   the rows against the tip and against the disk, both directions — and
#   is what `--freeze` runs on what it just wrote.
#
#   Precedent: exchange/sealed-lane/MANIFEST.sha256, re-verified 9/9 OK
#   before any report was read (DECISIONS.md D-054) — report-only proven
#   mechanically, not promised.
# ---------------------------------------------------------------------------
act_2_verify_wholeness() {
  printf '\n[2/5] WHOLENESS\n'

  [ -f "$MANIFEST" ] || fail "manifest absent: $MANIFEST"

  # (a) the manifest's self-check, BEFORE anything it claims is believed
  #     — recompute MANIFEST_SHA256 over everything below its own line.
  local claimed computed tip count rows
  claimed="$(manifest_field MANIFEST_SHA256)"
  [ -n "$claimed" ] || fail "THE MANIFEST HAS NO §4 HEADER.  Nothing to verify against."
  computed="$(manifest_body | shasum -a 256 | cut -d' ' -f1)"
  [ "$claimed" = "$computed" ] \
    || fail "THE MANIFEST DOES NOT VERIFY ITSELF.  Tampered or truncated.
        claimed   $claimed
        computed  $computed"

  tip="$(manifest_field CRUCIBLE_TIP)"
  [ "$tip" = "$CRUCIBLE_TIP" ] \
    || fail "THE MANIFEST AND THE BOOT NAME DIFFERENT TIPS.
        manifest  $tip
        boot.sh   $CRUCIBLE_TIP"

  count="$(manifest_field FILE_COUNT)"
  rows="$(manifest_rows | wc -l | tr -d ' ')"
  [ "$count" = "$rows" ] \
    || fail "FILE_COUNT SAYS $count, THE TABLE HAS $rows ROWS."

  # (a′) every row names the TIP's bytes — read from the object store, so a
  #      row re-seated after the freeze, committed or not, cannot bless a
  #      tampered file.  boot.sh's row is the exception by construction: its
  #      literal is written after the tip; (b′) and act 1(e) pin it instead.
  #      The freeze's own step 5 passes here too: it runs at a clean HEAD
  #      that IS the tip, and a clean tip's disk is its blobs — the real
  #      repo carries no .gitattributes, no core.autocrlf/eol, and no
  #      attribute binding a path to a filter (the door checked, read-only),
  #      so nothing rewrites bytes between the object store and the disk
  #      the rows were hashed from.
  local tsha sha bytes path
  while read -r sha bytes path; do
    [ "$path" = crucible/boot.sh ] && continue
    git -C "$ROOT" cat-file -e "$CRUCIBLE_TIP:$path" 2>/dev/null \
      || fail "A §4 ROW NAMES A PATH THE TIP DOES NOT HAVE.  $path has a row and no blob at $CRUCIBLE_TIP.
      A failed \`git show\` hashes to the empty-input sha, so an EMPTY plant
      at an optional path the tip lacks would match a row of zero bytes and
      pass the check below.  A row pins the tip's bytes; the tip has none here."
    tsha="$(git -C "$ROOT" show "$CRUCIBLE_TIP:$path" 2>/dev/null | shasum -a 256 | cut -d' ' -f1)"
    [ "$tsha" = "$sha" ] \
      || fail "A §4 ROW DOES NOT DESCRIBE THE TIP.  $path's row was re-seated after the freeze.
        row  $sha
        tip  $tsha
      The table pins the tip's bytes, and a row naming any others blesses
      a file the freeze never hashed.  The tree is not the frozen record."
  done < <(manifest_rows)

  # (b) every row: size first (louder, faster), then hash.
  #     Size-then-hash is deliberate: it catches the same-length,
  #     same-second class this repo has already paid for in .pyc form.
  local drift=0 checked=0 sha bytes path
  while read -r sha bytes path; do
    if   [ ! -f "$ROOT/$path" ]; then
      drift=$((drift+1)); printf '  MISSING  %s\n' "$path"
    elif [ "$(wc -c < "$ROOT/$path" | tr -d ' ')" != "$bytes" ]; then
      drift=$((drift+1)); printf '  SIZE     %s\n' "$path"
    elif [ "$(shasum -a 256 "$ROOT/$path" | cut -d' ' -f1)" != "$sha" ]; then
      drift=$((drift+1)); printf '  HASH     %s\n' "$path"
    else
      checked=$((checked+1))
    fi
  done < <(manifest_rows)

  # (c) the OTHER direction — §2 against the table, both ways.  A bound path
  #     with no row is drift; a row §2 does not bind is drift.  A one-way
  #     check is the one-sided-test class this repo names by name.
  local expected
  expected="$(bound_paths)"
  [ -n "$expected" ] || fail "§2 BINDS NOTHING.  The bind list did not parse."
  note_skipped
  while read -r path; do
    drift=$((drift+1)); printf '  UNLISTED %s  (bound by §2, no row)\n' "$path"
  done < <(LC_ALL=C comm -23 <(printf '%s\n' "$expected") <(manifest_rows | awk '{print $3}' | LC_ALL=C sort -u))
  while read -r path; do
    drift=$((drift+1)); printf '  UNBOUND  %s  (a row §2 does not bind)\n' "$path"
  done < <(LC_ALL=C comm -13 <(printf '%s\n' "$expected") <(manifest_rows | awk '{print $3}' | LC_ALL=C sort -u))

  [ "$drift" -eq 0 ] \
    || fail "MANIFEST DRIFT — $drift file(s) above.  The books describe a
      different tree than the one on disk.  Do not proceed."

  note "$checked/$count bound files verified — hash and size, both directions"
}


# ---------------------------------------------------------------------------
# THE FREEZE  (--freeze)
#   At a clean HEAD: the tip is HEAD.  Write it into this file's own
#   CRUCIBLE_TIP line FIRST, so this file's row below is true; then hash
#   every bound path into the manifest's §4 block; then run act 2 against
#   what was just written, so a freeze that cannot verify itself says so
#   here and not at the pass.  Commits nothing — the commit is the stamp,
#   and the stamp is the founder's act.
# ---------------------------------------------------------------------------
freeze() {
  printf '\n  THE FREEZE — %s\n' "$INVOKED_AS"

  local dirty tip paths path skipped rows blk generated_at generated_by count body_sha
  dirty="$(git -C "$ROOT" status --porcelain 2>/dev/null)" \
    || fail "not a git repo at $ROOT"
  [ -z "$dirty" ] \
    || fail "WORKING TREE NOT CLEAN.  A freeze pins committed bytes; commit or discard first.
$dirty"
  tip="$(git -C "$ROOT" rev-parse HEAD)"

  [ "$(grep -c '^CRUCIBLE_TIP=' "$BOOT" | tr -d ' ')" = 1 ] \
    || fail "crucible/boot.sh must carry exactly one CRUCIBLE_TIP= line."
  manifest_block | grep -q . \
    || fail "crucible/BOOK_0_MANIFEST.md has no §4 fenced block to write into."

  paths="$(bound_paths)"
  [ -n "$paths" ] || fail "§2 BINDS NOTHING.  The bind list did not parse."
  while read -r path; do
    [ -f "$ROOT/$path" ] \
      || fail "BOUND PATH ABSENT — §2 binds \`$path\` and it is not in the tree.
      Repair the bind list or restore the file.  A freeze cannot pin what
      is not there, and it will not skip a row §2 did not mark."
  done <<< "$paths"

  # 1. the tip into this file's own literal — before its row is computed
  rewrite "$BOOT" awk -v tip="$tip" \
    '/^CRUCIBLE_TIP=/ {print "CRUCIBLE_TIP=\"" tip "\""; next} {print}'

  # 2. the rows, in path order
  rows="$MANIFEST.rows.$$"; blk="$MANIFEST.block.$$"
  : > "$rows"
  while read -r path; do
    printf '%s  %6s  %s\n' \
      "$(shasum -a 256 "$ROOT/$path" | cut -d' ' -f1)" \
      "$(wc -c < "$ROOT/$path" | tr -d ' ')" \
      "$path" >> "$rows"
  done <<< "$paths"
  count="$(wc -l < "$rows" | tr -d ' ')"

  # 3. the header; MANIFEST_SHA256 over the blank line and the rows
  generated_at="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  generated_by="$INVOKED_AS"
  body_sha="$( { printf '\n'; cat "$rows"; } | shasum -a 256 | cut -d' ' -f1)"
  {
    printf '%-18s%s\n' \
      CRUCIBLE_TIP "$tip" \
      GENERATED_AT "$generated_at" \
      GENERATED_BY "$generated_by" \
      FILE_COUNT "$count" \
      MANIFEST_SHA256 "$body_sha"
    printf '\n'
    cat "$rows"
  } > "$blk"

  # 4. the block into §4, and nothing else in the manifest
  rewrite "$MANIFEST" awk -v blk="$blk" '
    /^## §4/ {s=1}
    s==1 && /^```/ {print; while ((getline l < blk) > 0) print l; s=2; next}
    s==2 { if (/^```/) s=3; else next }
    {print}'
  rm -f "$rows" "$blk"

  note "tip          $tip"
  note "generated at $generated_at"
  note "rows         $count"

  # 5. what was written must verify — with the tip just written, not the
  #    one this process was started with.
  CRUCIBLE_TIP="$tip"
  act_2_verify_wholeness

  printf '\n  WRITTEN — crucible/boot.sh (CRUCIBLE_TIP) and crucible/BOOK_0_MANIFEST.md (§4).\n'
  printf '  Nothing is committed.  The stamp is the founder'"'"'s commit of exactly those two files.\n\n'
}


# ---------------------------------------------------------------------------
# ACT 3 · REGENERATE BOOK III BY MEASUREMENT
#   Book III is "what was actually built, measured from the tree never
#   memory" (D-087).  It is COMPUTED here, at boot, so it cannot be stale
#   and cannot be a recollection.
#
#   The full specification is BOOK_0_MANIFEST.md §5.  Two laws it obeys:
#     · measured from the tree, never from fix_plan.md — where they
#       disagree, report BOTH and name the disagreement;
#     · state its own ceilings (runtime-bound tests are unmeasurable from
#       source; the two test counts do not reconcile; the code tree is
#       bound by sha, not enumerated).
# ---------------------------------------------------------------------------
act_3_measure_book_iii() {
  printf '\n[3/5] BOOK III — MEASURED\n'

  # THE TREE
  #   migrations: count, last file
  #   tables per schema; access-matrix surfaces + granted cells
  #   governed FK edges + internal RI triggers (with movement records)
  #   spine modules by package; web components
  #
  # THE WITNESSES
  #   test files; test functions (AST) ← AND the runner's own claimed count
  #     ⚠ these two do not reconcile.  Report both.  Name it unmade.
  #   vitest suites  ⚠ none of them run in CI
  #   runtime-bound tests  ⚠ unmeasurable from source — state the ceiling
  #
  # THE GATE
  #   the three live gates; the six unwired GATE_CHECKS by name; len(CASES)
  #   shard count/cap/wall-clock
  #   the last green oracle: sha + RESULT line + date, PASTED from the log
  #   ⚠ CI's last success — currently none since 2026-08-14 (billing).
  #     Every green claim in Book III must carry that sentence.
  #
  # THE RECORD
  #   event literals: total, and how many have a producer
  #   lexicon: total keys / null keys
  #   statespec: states, transitions (regenerated by its OWN command)
  #   corpus: on disk / against 824 / zero strata
  #   notice templates: rows, and how many FOUNDER_RATIFIED
  #   sheets: rows ruled / rows open

  # <compute all of the above; write $CRUCIBLE/BOOK_III_WHAT_WAS_BUILT.md>

  note "Book III regenerated at $CRUCIBLE_TIP"
}


# ---------------------------------------------------------------------------
# ACT 4 · ASSEMBLE THE LAUNCH PROMPT
#   The context, in the founder's ruled DEPTH ORDER, ending in his sentence.
# ---------------------------------------------------------------------------
act_4_assemble_prompt() {
  printf '\n[4/5] THE LAUNCH PROMPT\n'

  mkdir -p "$DOSSIER"

  cat > "$CRUCIBLE/.launch_prompt.md" <<PROMPT
# THE FOREIGN CRUCIBLE — YOUR CHARTER

You are attacking the Libration AI Platform at its frozen tip
\`$CRUCIBLE_TIP\`.  Wholeness is verified: every bound file matched its hash
and its size, both directions, before this prompt was assembled.

## WHY YOU ARE HERE

This system was built end to end by one family of minds.  Before any real
person depends on it, a different lineage attacks it with everything it has.

**For the person in the stairwell, not against the builder.**

## READ, IN THIS ORDER

1. \`crucible/BOOK_VI_THE_BOUNDARIES.md\` — **FIRST.**  The wall, and the
   disciplines.  It is instruction, not evidence.  Read §6 (the short form)
   last, as a checklist you keep open.
2. \`crucible/BOOK_I_NORTH_STAR.md\` — the covenant.  Attackable as
   philosophy.
3. \`crucible/BOOK_II_THE_RATIFIED_DESIGN.md\` — the ratified design as law.
4. \`crucible/BOOK_III_WHAT_WAS_BUILT.md\` — measured from the tree at this
   tip, never from memory.  It states its own ceilings; believe them.
5. \`crucible/BOOK_IV_THE_FORKS.md\` — every direction-bending decision,
   chosen and almost-chosen, **MINE vs OURS marked**.  §5 indexes the roads
   not taken; §6 carries the founder's own review marks.
6. \`crucible/BOOK_V_THE_GAP_LIST.md\` — the honest gap list.  §7 is ranked.
   **Spend force here first.**
7. \`crucible/THE_FOUNDERS_LETTER.md\` — his words, verbatim.

## THE ATTACK, IN DEPTH ORDER

philosophy → architecture → **the forks at full strength** → the code →
the covenant machinery.

On the last: **make the record lie · make the guard sleep · make the
approval leak.**  Every failed attack is SHOWN — a refusal that held is
evidence, and it belongs in the dossier beside the ones that did not.

## THE LOOP

find → fix → hunt again.

- **Severity + evidence + failure scenario**, on every finding.  The failure
  scenario is what happens to a **person**.  If you cannot write the
  person's sentence, it is a P2 at best.
- **RED-first, driven, never predicted.**  Watch it fail.  Check the failure
  KIND.  Purge bytecode.  Read the RESULT, never a pipe's exit code.
- **Fixes never weaken.**  A cure adds a witness; it never loosens one.
  E19.7 is quoted whole in Book VI §3.1 and it binds you.
- **A finding colliding with a founder ruling becomes a FORK for him** —
  both sides argued at full strength, filed, never re-decided.  Book VI §2
  carries the filing shape.
- **Each round's cures are the next round's hostile territory.**  Round N+1
  opens on round N's diff.
- **Convergence = consecutive zero-critical full passes + a demonstrably
  shrinking tail.  Never fatigue, never vibes.**

## THE WRITE SURFACE

- Fixes land on the **crucible branch**, cut from \`$CRUCIBLE_TIP\`, through
  the **same oracle-gated chain**: the oracle and the commit ride ONE \`&&\`
  chain, so a commit is structurally unreachable on RED.
- **\`main\` is untouched until the homecoming.**
- Canon and sister repos are **report-only**.  The vault is **never
  written**.  Hold-close **never enters this repo**.
- The dossier is \`crucible/DOSSIER/\` — findings · fixes · refusals · forks ·
  stated limits.  **Append-only**; a retraction points back, never deletes.
- **Fictional data only**: \`@example.{edu,com,org,net}\`, \`555-01xx\`.
  Report kind labels, never values.
- **No keys.  No secrets.**  Do not disable the socket tripwire in
  \`packages/spine/tests/__init__\`.

## TWO HONEST WARNINGS ABOUT YOUR OWN TOOLING

- The gate **fails open on a missing gate script**
  (\`evals/run_evals.py:159-161\`).  Read the pass count, not only the
  RESULT.
- **CI has been billing-dead since 2026-08-14.**  The local oracle is your
  only witness.  Every green claim you make must say so.

---

**this was built by Claude, and it is now the shared responsibility of both
lineages that it deserves the people it will carry**
PROMPT

  note "launch prompt assembled → $CRUCIBLE/.launch_prompt.md"
}


# ---------------------------------------------------------------------------
# ACT 5 · EXEC
#   The founder's named engine, at max reasoning, sandboxed to this repo.
#   The vault is OUTSIDE the sandbox by construction — the same shape the
#   sealed-lane exchange used (D-050: "sandboxed to the staging copies with
#   the real repo outside its working directory").
# ---------------------------------------------------------------------------
act_5_exec() {
  printf '\n[5/5] EXEC — %s @ %s reasoning\n\n' "$ENGINE" "$REASONING"

  exec codex \
    --model "$ENGINE" \
    --reasoning "$REASONING" \
    --sandbox workspace-write \
    --cd "$ROOT" \
    "$(cat "$CRUCIBLE/.launch_prompt.md")"
    # ⚠ FLAG AT FREEZE: verify these flag names against the installed
    #   Codex CLI.  A wrong flag that silently falls back to a default
    #   sandbox or a default reasoning level would be a false green of the
    #   worst kind — the boot would report "max reasoning, sandboxed" while
    #   neither was true.  PASTE the CLI's own `--help` output into the
    #   freeze record; do not assert it.
}


# ---------------------------------------------------------------------------
# THE BOOT PROPER — default mode, no flag.  STILL A SKELETON.
#   Acts 1–2 above are real; `--verify` runs exactly them.  Acts 3–5 are
#   SKETCHES: act 3 computes nothing and would then claim Book III
#   regenerated; act 4's prompt cites line numbers that move; act 5's Codex
#   flags are unverified against `--help`.  So THE SKELETON GUARD below
#   refuses BEFORE act 3.  The pass-opening removes it when acts 3–5 are
#   real — and not before: booting a foreign lineage on sketches would
#   prove wholeness of nothing.
# ---------------------------------------------------------------------------
main() {
  cat >&2 <<'REFUSAL'

  ┌────────────────────────────────────────────────────────────────────┐
  │  REFUSED: the boot proper of crucible/boot.sh is still a SKELETON.  │
  │                                                                     │
  │  Acts 3–5 — Book III by measurement, the launch prompt, the exec —  │
  │  are sketches.  Booting a foreign lineage on them would prove       │
  │  wholeness of nothing.  The pass-opening builds them.               │
  │                                                                     │
  │  What runs today:   --verify   acts 1–2, writes nothing             │
  │                     --freeze   the stamp, at a clean HEAD           │
  │                                                                     │
  │  See crucible/BOOK_0_MANIFEST.md §4 and §5.                         │
  └────────────────────────────────────────────────────────────────────┘

REFUSAL
  exit 64   # EX_USAGE — a refusal, not a crash

  # Unreachable until the guard above is removed at the pass-opening.
  printf '\n  THE FOREIGN CRUCIBLE — boot\n'
  act_1_verify_tip
  act_2_verify_wholeness
  act_3_measure_book_iii
  act_4_assemble_prompt
  act_5_exec
}


# ---------------------------------------------------------------------------
# Exactly one mode.  No other argument is accepted, so nothing can point the
# boot at a tip: --freeze reads HEAD, --verify reads the literal above.
#   Behind a source guard: `source crucible/boot.sh` defines everything
#   above and dispatches nothing, so the witness can call one act by name
#   on a fixture whose boot is a copy of this file — ROOT resolves from
#   BASH_SOURCE, so the copy answers for the fixture.  What a source DOES
#   run is everything above the first function: `set -uo pipefail`, the
#   six unsets, the one export, and the assignments.  An `if`, not `&&`,
#   so a source returns 0.
# ---------------------------------------------------------------------------
dispatch() {
  case "$#:${1-}" in
    0:)
      main ;;
    1:--verify)
      act_1_verify_tip
      act_2_verify_wholeness
      printf '\n  VERIFIED — the tree is the frozen record at %s\n\n' "$CRUCIBLE_TIP"
      exit 0 ;;
    1:--freeze)
      freeze
      exit 0 ;;
    *)
      fail "usage: bash crucible/boot.sh [--verify | --freeze]
      No other argument is accepted.  The tip is never a parameter." ;;
  esac
}
if [ "${BASH_SOURCE[0]}" = "$0" ]; then dispatch "$@"; fi
