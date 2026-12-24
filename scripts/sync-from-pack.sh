#!/usr/bin/env bash
# Sync vendored skills from a suede-creator-skills checkout, or verify them.
#
#   scripts/sync-from-pack.sh <pack-checkout> <ref>
#   scripts/sync-from-pack.sh --check <pack-checkout> [ref]
#
# The skill list comes from SOURCE.lock. Sync replaces each skills/<name>
# directory wholesale with the pack's tree at <ref>, then rewrites the
# commit: and version: lines of SOURCE.lock. --check is read-only and compares
# git tree hashes of the working copy (including uncommitted and untracked
# files) against the pack at <ref> (default: the lock's commit).
set -euo pipefail

usage() {
  echo "usage: $0 <pack-checkout> <ref>" >&2
  echo "       $0 --check <pack-checkout> [ref]" >&2
  exit 2
}

die() { echo "error: $*" >&2; exit 1; }

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LOCK="$REPO/SOURCE.lock"

MODE=sync
if [ "${1:-}" = "--check" ]; then
  MODE=check
  shift
fi

PACK="${1:-}"
REF="${2:-}"
[ -n "$PACK" ] || usage
if [ "$MODE" = sync ] && [ -z "$REF" ]; then usage; fi
[ $# -le 2 ] || usage

[ -f "$LOCK" ] || die "missing $LOCK"
git -C "$PACK" rev-parse --git-dir >/dev/null 2>&1 || die "not a git checkout: $PACK"

if [ -z "$REF" ]; then
  REF="$(sed -n 's/^commit:[[:space:]]*//p' "$LOCK" | head -n 1)"
  [ -n "$REF" ] || die "no commit: line in SOURCE.lock"
fi

SHA="$(git -C "$PACK" rev-parse --verify --quiet "${REF}^{commit}")" \
  || die "cannot resolve ref '$REF' in $PACK"
VERSION="$(git -C "$PACK" show "$SHA:VERSION" 2>/dev/null | tr -d '[:space:]')" \
  || die "no VERSION file at $SHA"
[ -n "$VERSION" ] || die "empty VERSION at $SHA"

# Skill names: the "  - <name>" lines after "skills:" in SOURCE.lock.
SKILLS=()
in_skills=0
while IFS= read -r line || [ -n "$line" ]; do
  case "$line" in
    skills:*) in_skills=1; continue ;;
  esac
  if [ "$in_skills" -eq 1 ]; then
    case "$line" in
      "  - "*)
        name="${line#  - }"
        name="${name%"${name##*[![:space:]]}"}"
        [ -n "$name" ] && SKILLS+=("$name")
        ;;
      "") ;;
      *) in_skills=0 ;;
    esac
  fi
done < "$LOCK"
[ "${#SKILLS[@]}" -gt 0 ] || die "no skills listed in SOURCE.lock"

LOCAL="$REPO/LOCAL_SKILLS"
[ -f "$LOCAL" ] || die "missing LOCAL_SKILLS"
for n in "${SKILLS[@]}"; do
  if grep -Fxq -- "$n" "$LOCAL"; then
    die "refusing to replace locally maintained skill: $n"
  fi
done
while IFS= read -r n || [ -n "$n" ]; do
  [[ "$n" =~ ^[a-z0-9][a-z0-9-]*$ ]] && [ -f "$REPO/skills/$n/SKILL.md" ] || die "invalid or missing local skill: $n"
done < "$LOCAL"

TMP="$(mktemp -d "${TMPDIR:-/tmp}/sync-from-pack.XXXXXX")"
trap 'rm -rf "$TMP"' EXIT

in_lock() {
  local s
  for s in "${SKILLS[@]}"; do
    [ "$s" = "$1" ] && return 0
  done
  return 1
}

if [ "$MODE" = check ]; then
  echo "Checking ${#SKILLS[@]} skills against $SHA (v$VERSION)"
  bad=0
  for n in "${SKILLS[@]}"; do
    want="$(git -C "$PACK" rev-parse --verify --quiet "$SHA:skills/$n" 2>/dev/null || true)"
    if [ -z "$want" ]; then
      echo "MISSING-UPSTREAM skills/$n"
      bad=1
      continue
    fi
    if [ ! -d "$REPO/skills/$n" ]; then
      echo "MISSING-LOCAL    skills/$n"
      bad=1
      continue
    fi
    idx="$TMP/index.$n"
    GIT_INDEX_FILE="$idx" git -C "$REPO" add -A -- "skills/$n"
    have="$(GIT_INDEX_FILE="$idx" git -C "$REPO" write-tree --prefix="skills/$n/")"
    if [ "$have" = "$want" ]; then
      echo "ok               skills/$n"
    else
      echo "MISMATCH         skills/$n (local $have, pack $want)"
      bad=1
    fi
  done
  if [ -d "$REPO/skills" ]; then
    for d in "$REPO"/skills/*/; do
      [ -d "$d" ] || continue
      n="$(basename "$d")"
      if ! in_lock "$n" && ! grep -Fxq -- "$n" "$LOCAL"; then
        echo "EXTRA            skills/$n (not in SOURCE.lock or LOCAL_SKILLS)"
        bad=1
      fi
    done
  fi
  lock_commit="$(sed -n 's/^commit:[[:space:]]*//p' "$LOCK" | head -n 1)"
  lock_version="$(sed -n 's/^version:[[:space:]]*//p' "$LOCK" | head -n 1)"
  if [ "$lock_commit" != "$SHA" ]; then
    echo "NOTE: SOURCE.lock commit is $lock_commit, checked against $SHA"
  fi
  if [ "$lock_commit" = "$SHA" ] && [ "$lock_version" != "$VERSION" ]; then
    echo "MISMATCH         SOURCE.lock version $lock_version, pack VERSION $VERSION"
    bad=1
  fi
  if [ "$bad" -ne 0 ]; then
    echo "FAIL: vendored skills differ from pack $SHA"
    exit 1
  fi
  echo "OK: all ${#SKILLS[@]} skills match pack $SHA (v$VERSION)"
  exit 0
fi

# --- sync mode ---------------------------------------------------------------

# 1. Every skill must exist upstream before anything is touched.
missing=0
PATHS=()
for n in "${SKILLS[@]}"; do
  if ! git -C "$PACK" rev-parse --verify --quiet "$SHA:skills/$n" >/dev/null 2>&1; then
    echo "missing upstream at $SHA: skills/$n" >&2
    missing=1
  fi
  PATHS+=("skills/$n")
done
[ "$missing" -eq 0 ] || die "aborting; nothing changed"

# 2. Stage the exact tree from git, never the pack's working files.
STAGE="$TMP/stage"
mkdir -p "$STAGE"
git -C "$PACK" archive --format=tar "$SHA" -- "${PATHS[@]}" | tar -x -C "$STAGE"
for n in "${SKILLS[@]}"; do
  [ -f "$STAGE/skills/$n/SKILL.md" ] || die "staged skills/$n has no SKILL.md; aborting, nothing changed"
done

# 3. Replace each skill directory wholesale so upstream deletions land.
mkdir -p "$REPO/skills"
for n in "${SKILLS[@]}"; do
  rm -rf "${REPO:?}/skills/$n"
  mv "$STAGE/skills/$n" "$REPO/skills/$n"
done

# 4. Rewrite only the commit: and version: lines of SOURCE.lock, last.
NEWLOCK="$TMP/SOURCE.lock"
while IFS= read -r line || [ -n "$line" ]; do
  case "$line" in
    commit:*) printf 'commit: %s\n' "$SHA" ;;
    version:*) printf 'version: %s\n' "$VERSION" ;;
    *) printf '%s\n' "$line" ;;
  esac
done < "$LOCK" > "$NEWLOCK"
mv "$NEWLOCK" "$LOCK"

echo "Synced ${#SKILLS[@]} skills from $PACK"
echo "  commit:  $SHA"
echo "  version: $VERSION"
echo
echo "Review with: git -C \"$REPO\" status --short skills SOURCE.lock"
