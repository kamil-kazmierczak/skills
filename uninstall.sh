#!/usr/bin/env bash
# Remove only skill links that this checkout's install.sh could create.
set -euo pipefail

usage() {
  printf 'Usage: %s [--dry-run] [--target codex|cursor|all]\n' "${0##*/}"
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

shopt -s nullglob dotglob

# Decide the full set of links before removing any of them.
remove_links=()
remove_targets=()
for destination in "${destinations[@]}"; do
  [[ -d "$destination" ]] || continue
  for link in "$destination"/*; do
    [[ -L "$link" ]] || continue
    target_path=$(readlink -- "$link") || continue
    [[ "$target_path" == "$source_root/"* ]] || continue
    relative=${target_path#"$source_root/"}
    [[ "${relative##*/}" == "${link##*/}" ]] || continue
    # install.sh creates absolute paths with no relative path segments.
    case "/$relative/" in
      *'//'*|*'/./'*|*'/../'*) continue ;;
    esac
    if [[ -d "$target_path" ]]; then
      resolved=$(CDPATH= cd -- "$target_path" && pwd -P) || continue
      [[ "$resolved" == "$target_path" ]] || continue
    elif [[ -e "$target_path" || -L "$target_path" ]]; then
      continue
    fi
    remove_links+=("$link")
    remove_targets+=("$target_path")
  done
done

if (( ${#remove_links[@]} == 0 )); then
  printf 'No skill links found for this checkout.\n'
  exit 0
fi

for i in "${!remove_links[@]}"; do
  link=${remove_links[i]}
  target_path=${remove_targets[i]}
  if (( dry_run )); then
    printf 'Would unlink: %s -> %s\n' "$link" "$target_path"
    continue
  fi
  [[ -L "$link" && "$(readlink -- "$link")" == "$target_path" ]] || continue
  rm -- "$link"
  printf 'Unlinked: %s\n' "$link"
done
