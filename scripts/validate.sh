#!/usr/bin/env bash
# Validate skills, shell syntax, and Codex/Cursor install and uninstall.
set -euo pipefail

repo_root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd -P)
cd -- "$repo_root"

PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_skills.py
bash -n install.sh uninstall.sh

tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
home="$tmp/home"
mkdir -p -- "$home"

fail() {
  printf 'Smoke test failed: %s\n' "$*" >&2
  exit 1
}

skill_names=()
skill_dirs=()
while IFS= read -r -d '' file; do
  dir=${file%/*}
  [[ "$dir" != "$repo_root/skills" ]] || fail "SKILL.md is directly under skills/"
  dir=$(CDPATH= cd -- "$dir" && pwd -P) || fail "could not resolve $dir"
  skill_dirs+=("$dir")
  skill_names+=("${dir##*/}")
done < <(find "$repo_root/skills" -type f -name SKILL.md -print0)

[[ ${#skill_names[@]} -gt 0 ]] || fail "no skills to install"

codex="$home/.agents/skills"
cursor="$home/.cursor/skills"

assert_linked() {
  local dest=$1
  local i dir name link got
  for i in "${!skill_dirs[@]}"; do
    dir=${skill_dirs[$i]}
    name=${skill_names[$i]}
    link="$dest/$name"
    if [[ ! -L "$link" ]]; then
      fail "missing symlink $link"
    fi
    got=$(readlink -- "$link")
    if [[ "$got" != "$dir" ]]; then
      fail "symlink $link points to $got, expected $dir"
    fi
  done
}

assert_absent() {
  local dest=$1
  local name link
  for name in "${skill_names[@]}"; do
    link="$dest/$name"
    if [[ -e "$link" || -L "$link" ]]; then
      fail "unexpected path $link"
    fi
  done
}

link_count() {
  local text=$1
  printf '%s\n' "$text" | grep -c 'Would link:' || true
}

dry=$(HOME="$home" ./install.sh --dry-run)
[[ "$dry" == *"Would link:"* ]] || fail "dry-run did not report planned links"
expected=$(( ${#skill_names[@]} * 2 ))
got=$(link_count "$dry")
[[ "$got" -eq "$expected" ]] || fail "default dry-run planned $got links, expected $expected"
[[ "$dry" == *"/.agents/skills/"* && "$dry" == *"/.cursor/skills/"* ]] || fail "dry-run missed a target"
[[ ! -e "$home/.agents" && ! -e "$home/.cursor" ]] || fail "dry-run changed HOME"

HOME="$home" ./install.sh
assert_linked "$codex"
assert_linked "$cursor"

second=$(HOME="$home" ./install.sh)
[[ "$second" == *"Already linked:"* ]] || fail "second install did not keep existing links"
assert_linked "$codex"
assert_linked "$cursor"

HOME="$home" ./uninstall.sh --dry-run >/dev/null
assert_linked "$codex"
assert_linked "$cursor"

HOME="$home" ./uninstall.sh
assert_absent "$codex"
assert_absent "$cursor"
HOME="$home" ./uninstall.sh >/dev/null

HOME="$home" ./install.sh --target codex
assert_linked "$codex"
assert_absent "$cursor"

cursor_dry=$(HOME="$home" ./install.sh --dry-run --target cursor)
cursor_got=$(link_count "$cursor_dry")
[[ "$cursor_got" -eq ${#skill_names[@]} ]] || fail "cursor dry-run planned $cursor_got links"
[[ "$cursor_dry" == *"/.cursor/skills/"* ]] || fail "cursor dry-run used the wrong directory"
assert_absent "$cursor"
assert_linked "$codex"

HOME="$home" ./uninstall.sh --target cursor
assert_linked "$codex"

HOME="$home" ./install.sh --target cursor
assert_linked "$codex"
assert_linked "$cursor"

HOME="$home" ./uninstall.sh --target all
assert_absent "$codex"
assert_absent "$cursor"

mkdir -p -- "$cursor"
printf 'conflict\n' >"$cursor/${skill_names[0]}"
if HOME="$home" ./install.sh >"$tmp/install.out" 2>"$tmp/install.err"; then
  fail "install should reject an existing non-matching path"
fi
if ! grep -q 'nothing overwritten' "$tmp/install.err"; then
  fail "conflict error did not keep the safety message: $(cat "$tmp/install.err")"
fi
assert_absent "$codex"
[[ "$(cat "$cursor/${skill_names[0]}")" == "conflict" ]] || fail "install overwrote an existing path"
rm -f -- "$cursor/${skill_names[0]}"

mkdir -p -- "$codex"
ln -s /tmp "$codex/foreign-skill"
printf 'keep\n' >"$codex/regular-file"
ln -s "${skill_dirs[0]}" "$codex/wrong-name"
ln -s "$repo_root/skills/../skills/${skill_names[0]}" "$codex/${skill_names[0]}"
HOME="$home" ./install.sh --target codex
HOME="$home" ./uninstall.sh --target codex
[[ -L "$codex/foreign-skill" ]] || fail "uninstall removed a foreign symlink"
[[ -f "$codex/regular-file" ]] || fail "uninstall removed a regular file"
[[ -L "$codex/wrong-name" ]] || fail "uninstall removed a link whose name does not match"
[[ -L "$codex/${skill_names[0]}" ]] || fail "uninstall removed a link that contains /../"
remaining=$(readlink -- "$codex/${skill_names[0]}")
[[ "$remaining" == *"/../"* ]] || fail "unexpected remaining link $remaining"

HOME="$home" ./install.sh --help >/dev/null
HOME="$home" ./install.sh -h >/dev/null
HOME="$home" ./uninstall.sh --help >/dev/null
HOME="$home" ./uninstall.sh -h >/dev/null

status=0
HOME="$home" ./install.sh --target nope >/dev/null 2>&1 || status=$?
[[ "$status" -eq 2 ]] || fail "invalid install target exited $status"
status=0
HOME="$home" ./uninstall.sh --explode >/dev/null 2>&1 || status=$?
[[ "$status" -eq 2 ]] || fail "invalid uninstall flag exited $status"

printf 'Smoke test passed.\n'
