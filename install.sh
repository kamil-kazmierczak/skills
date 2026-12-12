#!/usr/bin/env bash
# Link each skill directory in this checkout into Codex and/or Cursor.
set -euo pipefail

usage() {
  printf 'Usage: %s [--dry-run] [--target codex|cursor|all]\n' "${0##*/}"
}

die() {
  printf 'Error: %s\n' "$*" >&2
  exit 1
}

dry_run=0
target=all

while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run)
      dry_run=1
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    --target)
      shift
      if [[ $# -eq 0 ]]; then
        usage >&2
        exit 2
      fi
      target=$1
      ;;
    --target=*)
      target=${1#--target=}
      ;;
    *)
      usage >&2
      exit 2
      ;;
  esac
  shift
done

case "$target" in
  codex|cursor|all) ;;
  *)
    usage >&2
    exit 2
    ;;
esac

repo_root=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
source_root="$repo_root/skills"
home=${HOME:?HOME must be set}

destinations=()
case "$target" in
  codex) destinations+=("$home/.agents/skills") ;;
  cursor) destinations+=("$home/.cursor/skills") ;;
  all)
    destinations+=("$home/.agents/skills")
    destinations+=("$home/.cursor/skills")
    ;;
esac

[[ -d "$source_root" ]] || die "Missing skills directory: $source_root"

manifest=$(mktemp "${TMPDIR:-/tmp}/skills-install.XXXXXX")
trap 'rm -f -- "$manifest"' EXIT

find "$source_root" -type f -name SKILL.md -print0 >"$manifest" || die "Could not scan $source_root"

names=()
sources=()
while IFS= read -r -d '' file; do
  dir=${file%/*}
  [[ "$dir" != "$source_root" ]] || die 'Put SKILL.md in its own directory below skills/'
  dir=$(CDPATH= cd -- "$dir" && pwd -P) || die "Could not resolve ${file%/*}"
  name=${dir##*/}
  for i in "${!names[@]}"; do
    [[ "${names[i]}" != "$name" ]] || die "Duplicate skill name '$name': ${sources[i]} and $dir"
  done
  names+=("$name")
  sources+=("$dir")
done <"$manifest"

[[ ${#sources[@]} -gt 0 ]] || die "No SKILL.md files found below $source_root"

# Check the full plan before making changes.
pending_dirs=()
pending_dests=()
for destination in "${destinations[@]}"; do
  for i in "${!sources[@]}"; do
    link="$destination/${names[i]}"
    if [[ -L "$link" && -d "$link" ]] &&
       [[ "$(CDPATH= cd -- "$link" && pwd -P)" == "${sources[i]}" ]]; then
      printf 'Already linked: %s\n' "$link"
    elif [[ -e "$link" || -L "$link" ]]; then
      die "Path already exists and points elsewhere: $link (nothing overwritten)"
    else
      pending_dirs+=("${sources[i]}")
      pending_dests+=("$destination")
    fi
  done
done

if (( dry_run == 0 )); then
  for destination in "${destinations[@]}"; do
    mkdir -p -- "$destination"
  done
fi

for i in "${!pending_dirs[@]}"; do
  dir=${pending_dirs[i]}
  destination=${pending_dests[i]}
  link="$destination/${dir##*/}"
  if (( dry_run )); then
    printf 'Would link: %s -> %s\n' "$link" "$dir"
  else
    # Give ln the parent directory and let it derive the basename. If the
    # named entry appears since our check, ln fails rather than entering it.
    ln -s "$dir" "$destination/"
    printf 'Linked: %s -> %s\n' "$link" "$dir"
  fi
done
