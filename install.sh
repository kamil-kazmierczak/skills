#!/usr/bin/env bash
# Link each skill directory in this checkout into Codex's user skill directory.
set -e

usage() { printf 'Usage: %s [--dry-run]\n' "${0##*/}"; }
die() { printf 'Error: %s\n' "$*" >&2; exit 1; }

dry_run=0
case "$#:${1:-}" in
  0:) ;;
  1:--dry-run) dry_run=1 ;;
  1:-h|1:--help) usage; exit 0 ;;
  *) usage >&2; exit 2 ;;
esac

repo_root=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
source_root="$repo_root/skills"
destination="${HOME:?HOME must be set}/.agents/skills"
manifest=$(mktemp "${TMPDIR:-/tmp}/codex-skills.XXXXXX")
trap 'rm -f -- "$manifest"' EXIT

find "$source_root" -type f -name SKILL.md -print0 >"$manifest" || die "Could not scan $source_root"
names=()
sources=()
while IFS= read -r -d '' file; do
  dir=${file%/*}
  [[ "$dir" != "$source_root" ]] || die 'Put SKILL.md in its own directory below skills/'
  name=${dir##*/}
  for i in "${!names[@]}"; do
    [[ "${names[i]}" != "$name" ]] || die "Duplicate skill name '$name': ${sources[i]} and $dir"
  done
  names+=("$name")
  sources+=("$dir")
done <"$manifest"

[[ ${#sources[@]} -gt 0 ]] || die "No SKILL.md files found below $source_root"

# Check the full plan before making changes.
pending=()
for i in "${!sources[@]}"; do
  target="$destination/${names[i]}"
  if [[ -L "$target" && -d "$target" ]] &&
     [[ "$(CDPATH= cd -- "$target" && pwd -P)" == "${sources[i]}" ]]; then
    printf 'Already linked: %s\n' "$target"
  elif [[ -e "$target" || -L "$target" ]]; then
    die "Path already exists and points elsewhere: $target (nothing overwritten)"
  else
    pending+=("${sources[i]}")
  fi
done

if (( dry_run == 0 )); then
  mkdir -p -- "$destination"
fi
for dir in "${pending[@]}"; do
  target="$destination/${dir##*/}"
  if (( dry_run )); then
    printf 'Would link: %s -> %s\n' "$target" "$dir"
  else
    # Give ln the parent directory and let it derive the basename. If the
    # named entry appears since our check, ln fails rather than entering it.
    ln -s "$dir" "$destination/"
    printf 'Linked: %s -> %s\n' "$target" "$dir"
  fi
done
