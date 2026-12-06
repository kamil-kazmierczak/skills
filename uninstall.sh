#!/usr/bin/env bash
# Remove only Codex skill links that this checkout's install.sh could create.
set -e

usage() { printf 'Usage: %s [--dry-run]\n' "${0##*/}"; }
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
shopt -s nullglob dotglob
matched=0

for link in "$destination"/*; do
  [[ -L "$link" ]] || continue
  target=$(readlink "$link") || continue
  [[ "$target" == "$source_root/"* ]] || continue
  relative=${target#"$source_root/"}
  [[ "${relative##*/}" == "${link##*/}" ]] || continue
  # install.sh creates absolute paths with no relative path segments.
  case "/$relative/" in
    *'//'*|*'/./'*|*'/../'*) continue ;;
  esac
  if [[ -d "$target" ]]; then
    resolved=$(CDPATH= cd -- "$target" && pwd -P) || continue
    [[ "$resolved" == "$target" ]] || continue
  elif [[ -e "$target" || -L "$target" ]]; then
    continue
  fi

  matched=1
  if (( dry_run )); then
    printf 'Would unlink: %s -> %s\n' "$link" "$target"
  else
    [[ -L "$link" && "$(readlink "$link")" == "$target" ]] || continue
    rm -- "$link"
    printf 'Unlinked: %s\n' "$link"
  fi
done

if (( matched == 0 )); then
  printf 'No Codex skill links found for this checkout.\n'
fi
