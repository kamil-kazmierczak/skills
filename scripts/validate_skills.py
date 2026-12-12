#!/usr/bin/env python3
"""Validate every skill under skills/.

Pure Python 3 standard library. Run via scripts/validate.sh, which sets
PYTHONDONTWRITEBYTECODE=1.
"""

from __future__ import annotations

import os
import re
import sys
import urllib.parse
from pathlib import Path

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIRNAME = "skills"
MAX_DESCRIPTION = 250

TRUE_WORDS = {"true", "True", "TRUE", "yes", "Yes", "YES", "on", "On", "ON"}
FALSE_WORDS = {"false", "False", "FALSE", "no", "No", "NO", "off", "Off", "OFF"}
NULL_WORDS = {"null", "Null", "NULL", "~"}
TAG_RE = re.compile(r"</?[A-Za-z][^<>]*>")
BLOCK_HEADER_RE = re.compile(r"^([|>])([+-]?)([1-9])?$")
INT_RE = re.compile(r"-?(?:0|[1-9][0-9]*)\Z")
FLOAT_RE = re.compile(
    r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)\Z"
    r"|-?(?:0|[1-9][0-9]*)\.[0-9]+\Z"
)
INLINE_LINK_RE = re.compile(
    r"!?\[[^\]\n]*\]\(\s*(<[^>\n]+>|[^)\s]+)(?:\s+(?:\"[^\"]*\"|'[^']*'))?\s*\)"
)
REF_DEF_RE = re.compile(r"^[ ]{0,3}\[[^\]]+\]:[ \t]+(\S+)", re.MULTILINE)
AUTOLINK_RE = re.compile(r"<([^>\s]+)>")
FENCE_RE = re.compile(r"^[ ]{0,3}(```+|~~~+)")
SCHEME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")


class YAMLError(Exception):
    """The frontmatter or agents file is not YAML this checker accepts."""


class Parser:
    def __init__(self, text: str, line_offset: int = 0) -> None:
        if text.startswith("\ufeff"):
            text = text[1:]
        text = text.replace("\r\n", "\n").replace("\r", "\n")
        self.lines = text.split("\n")
        self.n = len(self.lines)
        self.i = 0
        self.line_offset = line_offset

    def error(self, message: str, line_index: int | None = None) -> None:
        if line_index is None:
            line_index = min(self.i, max(self.n - 1, 0))
        lineno = line_index + 1 + self.line_offset
        raise YAMLError(f"line {lineno}: {message}")

    def indent_of(self, raw: str, line_index: int) -> int:
        indent = 0
        while indent < len(raw) and raw[indent] == " ":
            indent += 1
        if indent < len(raw) and raw[indent] == "\t":
            self.error("tabs are not allowed for indentation", line_index)
        return indent

    def peek(self) -> tuple[int, int, str] | None:
        i = self.i
        while i < self.n:
            raw = self.lines[i]
            if raw.strip() == "":
                i += 1
                continue
            indent = self.indent_of(raw, i)
            content = strip_comment(raw[indent:]).strip()
            if content == "":
                i += 1
                continue
            if indent == 0 and content in {"---", "..."}:
                i += 1
                continue
            return i, indent, content
        return None

    def parse_document(self):
        item = self.peek()
        if item is None:
            return None
        _idx, indent, content = item
        if indent != 0:
            self.error("document must not be indented", item[0])
        if content.startswith("- ") or content == "-":
            value = self.parse_sequence(0)
        elif split_mapping_entry(content) is not None:
            value = self.parse_mapping(0)
        else:
            self.i = item[0] + 1
            value = self.scalar(content, item[0])
        extra = self.peek()
        if extra is not None:
            self.error("unexpected content after the YAML document", extra[0])
        return value

    def parse_mapping(self, indent: int) -> dict:
        mapping: dict = {}
        while True:
            item = self.peek()
            if item is None:
                break
            idx, ind, content = item
            if ind < indent:
                break
            if ind > indent:
                self.error("unexpected indentation", idx)
            entry = split_mapping_entry(content)
            if entry is None:
                self.error("expected a mapping key", idx)
            key, raw_value = entry
            if key in mapping:
                self.error(f"duplicate key {key!r}", idx)
            self.i = idx + 1
            mapping[key] = self.take_value(indent, raw_value, idx)
        return mapping

    def parse_sequence(self, indent: int) -> list:
        items = []
        while True:
            item = self.peek()
            if item is None:
                break
            idx, ind, content = item
            if ind < indent:
                break
            if ind > indent:
                self.error("unexpected indentation", idx)
            if content != "-" and not content.startswith("- "):
                break
            raw = self.lines[idx]
            key_indent = sequence_key_indent(raw, indent)
            rest = "" if content == "-" else content[2:].strip()
            self.i = idx + 1
            if rest == "":
                nxt = self.peek()
                if nxt is not None and nxt[1] > indent:
                    items.append(self.parse_node(indent + 1))
                else:
                    items.append(None)
                continue
            entry = split_mapping_entry(rest)
            if entry is not None:
                key, raw_value = entry
                value = self.take_value(key_indent, raw_value, idx)
                mapping = {key: value}
                self.absorb_keys(mapping, key_indent)
                items.append(mapping)
            else:
                items.append(self.scalar(rest, idx))
        return items

    def parse_node(self, min_indent: int):
        item = self.peek()
        if item is None or item[1] < min_indent:
            self.error("expected a nested block")
        idx, indent, content = item
        if content.startswith("- ") or content == "-":
            return self.parse_sequence(indent)
        if split_mapping_entry(content) is not None:
            return self.parse_mapping(indent)
        self.error("expected a nested mapping or sequence", idx)

    def absorb_keys(self, mapping: dict, indent: int) -> None:
        nxt = self.peek()
        if nxt is None or nxt[1] != indent:
            return
        if split_mapping_entry(nxt[2]) is None:
            return
        more = self.parse_mapping(indent)
        for key, value in more.items():
            if key in mapping:
                self.error(f"duplicate key {key!r}")
            mapping[key] = value

    def take_value(self, parent_indent: int, raw_value: str, line_index: int):
        if raw_value.startswith(("|", ">")):
            header = BLOCK_HEADER_RE.match(raw_value)
            if header is None:
                self.error("invalid block scalar header", line_index)
            return self.parse_block(parent_indent, header, line_index)
        if raw_value == "":
            nxt = self.peek()
            if nxt is not None and nxt[1] > parent_indent:
                return self.parse_node(parent_indent + 1)
            return None
        return self.scalar(raw_value, line_index)

    def parse_block(self, parent_indent: int, header: re.Match[str], line_index: int) -> str:
        style, chomp, explicit = header.group(1), header.group(2), header.group(3)
        collected: list[tuple[int, str] | None] = []
        while self.i < self.n:
            raw = self.lines[self.i]
            if raw.strip() == "":
                collected.append(None)
                self.i += 1
                continue
            indent = self.indent_of(raw, self.i)
            if indent <= parent_indent:
                break
            collected.append((indent, raw[indent:]))
            self.i += 1
        content_lines = self.block_lines(
            collected, parent_indent, int(explicit) if explicit else None, line_index
        )
        if style == ">":
            text = fold_lines(content_lines)
        else:
            text = literal_lines(content_lines)
        return apply_chomp(text, chomp)

    def block_lines(
        self,
        collected: list[tuple[int, str] | None],
        parent_indent: int,
        explicit: int | None,
        line_index: int,
    ) -> list[str]:
        nonempty = [item for item in collected if item is not None]
        if not nonempty:
            return []
        if explicit is None:
            content_indent = min(item[0] for item in nonempty)
        else:
            content_indent = parent_indent + explicit
        if content_indent <= parent_indent:
            self.error("block scalar indentation must exceed its parent", line_index)
        lines: list[str] = []
        started = False
        for item in collected:
            if item is None:
                if started:
                    lines.append("")
                continue
            indent, text = item
            if indent < content_indent:
                self.error("block scalar line is indented less than the block", line_index)
            started = True
            lines.append((" " * (indent - content_indent)) + text)
        return lines

    def scalar(self, text: str, line_index: int):
        def fail(message: str) -> None:
            self.error(message, line_index)

        return parse_scalar(text, fail)


def strip_comment(text: str) -> str:
    quote = None
    escaped = False
    i = 0
    while i < len(text):
        ch = text[i]
        if quote == "'":
            if ch == "'":
                if i + 1 < len(text) and text[i + 1] == "'":
                    i += 2
                    continue
                quote = None
            i += 1
            continue
        if quote == '"':
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                quote = None
            i += 1
            continue
        if ch in {'"', "'"}:
            quote = ch
            i += 1
            continue
        if ch == "#" and (i == 0 or text[i - 1].isspace()):
            return text[:i]
        i += 1
    return text


def split_mapping_entry(content: str) -> tuple[str, str] | None:
    quote = None
    escaped = False
    i = 0
    while i < len(content):
        ch = content[i]
        if quote == "'":
            if ch == "'":
                if i + 1 < len(content) and content[i + 1] == "'":
                    i += 2
                    continue
                quote = None
            i += 1
            continue
        if quote == '"':
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                quote = None
            i += 1
            continue
        if ch in {'"', "'"}:
            if i == 0 or content[:i].strip() == "":
                quote = ch
                i += 1
                continue
            return None
        if ch == ":" and (i + 1 == len(content) or content[i + 1] == " "):
            raw_key = content[:i].strip()
            if raw_key == "":
                return None
            return unquote_key(raw_key), content[i + 1 :].strip()
        i += 1
    if quote is not None:
        raise YAMLError("unterminated quoted string")
    return None


def unquote_key(raw_key: str) -> str:
    if raw_key[:1] in {'"', "'"}:
        value, end = read_quoted(raw_key, 0, YAMLError)
        if raw_key[end:].strip():
            raise YAMLError(f"invalid key {raw_key!r}")
        if not isinstance(value, str) or value == "":
            raise YAMLError("mapping key must be a non-empty string")
        return value
    if raw_key.startswith(("!", "&", "*")):
        raise YAMLError("YAML tags and anchors are not supported")
    return raw_key


def read_quoted(text: str, start: int, error: type[Exception] | callable) -> tuple[str, int]:
    quote = text[start]
    i = start + 1
    chars: list[str] = []
    if quote == "'":
        while i < len(text):
            if text[i] == "'":
                if i + 1 < len(text) and text[i + 1] == "'":
                    chars.append("'")
                    i += 2
                    continue
                return "".join(chars), i + 1
            chars.append(text[i])
            i += 1
        raise error("unterminated single-quoted string")
    while i < len(text):
        ch = text[i]
        if ch == "\\":
            if i + 1 >= len(text):
                raise error("unterminated escape in double-quoted string")
            nxt = text[i + 1]
            simple = {"n": "\n", "t": "\t", "r": "\r", "\\": "\\", '"': '"', "/": "/"}
            if nxt in simple:
                chars.append(simple[nxt])
                i += 2
                continue
            if nxt == "u" and i + 6 <= len(text):
                hexpart = text[i + 2 : i + 6]
                try:
                    chars.append(chr(int(hexpart, 16)))
                except ValueError:
                    raise error(f"invalid unicode escape \\u{hexpart}") from None
                i += 6
                continue
            raise error(f"unsupported escape \\{nxt}")
        if ch == '"':
            return "".join(chars), i + 1
        chars.append(ch)
        i += 1
    raise error("unterminated double-quoted string")


def parse_scalar(text: str, error):
    text = text.strip()
    if text == "" or text in NULL_WORDS:
        return None
    if text in TRUE_WORDS:
        return True
    if text in FALSE_WORDS:
        return False
    if text.startswith("!"):
        error("YAML tags are not supported")
    if text.startswith(("*", "&")):
        error("YAML anchors are not supported")
    if text.startswith(("{", "[")):
        return parse_flow(text, error)
    if text.startswith(("\"", "'")):
        value, end = read_quoted(text, 0, error)
        if text[end:].strip():
            error("trailing characters after quoted string")
        return value
    if INT_RE.fullmatch(text):
        return int(text)
    if FLOAT_RE.fullmatch(text):
        return float(text)
    return text


def parse_flow(text: str, error):
    pos = 0
    n = len(text)

    def skip() -> None:
        nonlocal pos
        while pos < n and text[pos] in " \t":
            pos += 1

    def parse_value():
        skip()
        if pos >= n:
            error("unexpected end of flow value")
        ch = text[pos]
        if ch == "{":
            return parse_map()
        if ch == "[":
            return parse_seq()
        if ch in "\"'":
            value, end = read_quoted(text, pos, error)
            pos_update(end)
            return value
        return parse_plain()

    def pos_update(end: int) -> None:
        nonlocal pos
        pos = end

    def parse_map() -> dict:
        nonlocal pos
        pos += 1
        result: dict = {}
        skip()
        if pos < n and text[pos] == "}":
            pos += 1
            return result
        while True:
            skip()
            key = parse_flow_key()
            skip()
            if pos >= n or text[pos] != ":":
                error("expected ':' in a flow mapping")
            pos += 1
            value = parse_value()
            if key in result:
                error(f"duplicate key {key!r}")
            result[key] = value
            skip()
            if pos < n and text[pos] == ",":
                pos += 1
                skip()
                if pos < n and text[pos] == "}":
                    pos += 1
                    return result
                continue
            if pos < n and text[pos] == "}":
                pos += 1
                return result
            error("expected ',' or '}' in a flow mapping")

    def parse_seq() -> list:
        nonlocal pos
        pos += 1
        result = []
        skip()
        if pos < n and text[pos] == "]":
            pos += 1
            return result
        while True:
            result.append(parse_value())
            skip()
            if pos < n and text[pos] == ",":
                pos += 1
                skip()
                if pos < n and text[pos] == "]":
                    pos += 1
                    return result
                continue
            if pos < n and text[pos] == "]":
                pos += 1
                return result
            error("expected ',' or ']' in a flow sequence")

    def parse_plain():
        nonlocal pos
        start = pos
        while pos < n and text[pos] not in ",{}[]":
            pos += 1
        raw = text[start:pos].strip()
        if raw == "":
            error("empty flow scalar")
        return parse_scalar(raw, error)

    def parse_flow_key() -> str:
        nonlocal pos
        skip()
        if pos < n and text[pos] in "\"'":
            value, end = read_quoted(text, pos, error)
            pos = end
            if not isinstance(value, str) or value == "":
                error("flow mapping key must be a non-empty string")
            return value
        start = pos
        while pos < n and text[pos] not in ":{}[],":
            pos += 1
        key = text[start:pos].strip()
        if key == "":
            error("empty flow mapping key")
        if key in TRUE_WORDS or key in FALSE_WORDS or key in NULL_WORDS:
            error("flow mapping keys must be strings")
        return key

    value = parse_value()
    skip()
    if pos != n:
        error("trailing characters after flow value")
    return value


def literal_lines(lines: list[str]) -> str:
    if not lines:
        return ""
    return "\n".join(lines) + "\n"


def fold_lines(lines: list[str]) -> str:
    if not lines:
        return ""
    paragraphs: list[str] = []
    buffer: list[str] = []

    def flush() -> None:
        if buffer:
            paragraphs.append(" ".join(buffer))
            buffer.clear()

    for line in lines:
        if line == "":
            flush()
            paragraphs.append("")
            continue
        if line.startswith(" ") and buffer:
            flush()
            paragraphs.append(line)
            continue
        buffer.append(line.strip())
    flush()
    return "\n".join(paragraphs) + "\n"


def apply_chomp(text: str, chomp: str) -> str:
    if chomp == "-":
        return text.rstrip("\n")
    if chomp == "+":
        return text
    stripped = text.rstrip("\n")
    if stripped == "":
        return ""
    return stripped + "\n"


def sequence_key_indent(raw: str, sequence_indent: int) -> int:
    body = raw[sequence_indent:]
    if body.startswith("- "):
        extra = len(body[2:]) - len(body[2:].lstrip(" "))
        return sequence_indent + 2 + extra
    return sequence_indent + 2


def parse_yaml(text: str, line_offset: int = 0):
    return Parser(text, line_offset).parse_document()


def split_frontmatter(text: str) -> str:
    if text.startswith("\ufeff"):
        text = text[1:]
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        raise YAMLError("missing opening YAML frontmatter delimiter")
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            return "\n".join(lines[1:index])
    raise YAMLError("missing closing YAML frontmatter delimiter")


def rel(root: Path, path: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def walk_keys(value, key: str, found: list) -> None:
    if isinstance(value, dict):
        for name, inner in value.items():
            if name == key:
                found.append(inner)
            walk_keys(inner, key, found)
    elif isinstance(value, list):
        for inner in value:
            walk_keys(inner, key, found)


def strip_markdown_noise(text: str) -> str:
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    lines = text.splitlines(keepends=True)
    kept: list[str] = []
    fence: tuple[str, int] | None = None
    for line in lines:
        match = FENCE_RE.match(line)
        if fence is None:
            if match:
                fence = (match.group(1)[0], len(match.group(1)))
                continue
            kept.append(line)
            continue
        if (
            match
            and match.group(1)[0] == fence[0]
            and len(match.group(1)) >= fence[1]
            and line[match.end() :].strip() == ""
        ):
            fence = None
        continue
    text = "".join(kept)
    return re.sub(r"`+[^`]*`+", "", text)


def link_kind(destination: str) -> str | None:
    """Return a relative path to check, or None when the link is out of scope."""
    dest = destination.strip()
    if dest.startswith("<") and dest.endswith(">"):
        dest = dest[1:-1].strip()
    dest = urllib.parse.unquote(dest.strip())
    if dest == "" or dest.startswith("#") or dest.startswith("//"):
        return None
    if SCHEME_RE.match(dest):
        return None
    if dest.startswith("/"):
        return None
    path = dest.split("#", 1)[0].split("?", 1)[0]
    if path == "":
        return None
    return path


def markdown_destinations(text: str) -> list[str]:
    visible = strip_markdown_noise(text)
    found: list[str] = []
    for match in INLINE_LINK_RE.finditer(visible):
        found.append(match.group(1))
    for match in REF_DEF_RE.finditer(visible):
        found.append(match.group(1))
    for match in AUTOLINK_RE.finditer(visible):
        target = match.group(1)
        if "/" in target or target.startswith("."):
            found.append(target)
    return found


def check_markdown_file(root: Path, path: Path, errors: list[str]) -> None:
    text = path.read_text(encoding="utf-8")
    for destination in markdown_destinations(text):
        relative = link_kind(destination)
        if relative is None:
            if destination.strip() in {"", "<>"}:
                errors.append(f"{rel(root, path)}: empty Markdown link")
            continue
        resolved = (path.parent / relative).resolve()
        if not resolved.is_file():
            errors.append(
                f"{rel(root, path)}: relative link {destination!r} does not resolve to an existing file"
            )


def forbidden_docs(skill_dir: Path) -> list[Path]:
    found: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(skill_dir, followlinks=False):
        current = Path(dirpath)
        dirnames[:] = [name for name in dirnames if not (current / name).is_symlink()]
        for name in filenames:
            if name.lower() in {"readme.md", "changelog.md"}:
                found.append(current / name)
    return sorted(found)


def check_implicit_invocation(root: Path, skill_dir: Path, errors: list[str]) -> None:
    config = skill_dir / "agents" / "openai.yaml"
    display = rel(root, config)
    if not config.is_file():
        errors.append(
            f"{rel(root, skill_dir / 'SKILL.md')}: disable-model-invocation is true, "
            f"so {display} must set allow_implicit_invocation: false"
        )
        return
    try:
        document = parse_yaml(config.read_text(encoding="utf-8"))
    except YAMLError as exc:
        errors.append(f"{display}: invalid YAML ({exc})")
        return
    found: list = []
    walk_keys(document, "allow_implicit_invocation", found)
    if not found or any(value is not False for value in found):
        errors.append(f"{display}: must set allow_implicit_invocation: false")


def check_skill(root: Path, skill_md: Path, errors: list[str]) -> str | None:
    skill_dir = skill_md.parent
    skills_root = root / SKILLS_DIRNAME
    display = rel(root, skill_md)
    if skill_dir == skills_root:
        errors.append(f"{display}: put SKILL.md in its own directory below skills/")
        return None
    for banned in forbidden_docs(skill_dir):
        errors.append(f"{rel(root, banned)}: skill folders must not contain README.md or CHANGELOG.md")
    try:
        text = skill_md.read_text(encoding="utf-8")
    except UnicodeError:
        errors.append(f"{display}: SKILL.md is not valid UTF-8")
        return None
    try:
        frontmatter = split_frontmatter(text)
        data = parse_yaml(frontmatter, line_offset=1)
    except YAMLError as exc:
        errors.append(f"{display}: invalid YAML frontmatter ({exc})")
        return None
    if not isinstance(data, dict):
        errors.append(f"{display}: YAML frontmatter must be a mapping")
        return None
    name = data.get("name")
    description = data.get("description")
    if "name" not in data or not isinstance(name, str) or name.strip() == "":
        errors.append(f"{display}: frontmatter name must be a non-empty string")
        name = None
    elif name != skill_dir.name:
        errors.append(
            f"{display}: frontmatter name {name!r} does not match directory {skill_dir.name!r}"
        )
    if "description" not in data or not isinstance(description, str) or description.strip() == "":
        errors.append(f"{display}: frontmatter description must be a non-empty string")
    elif len(description) > MAX_DESCRIPTION:
        errors.append(
            f"{display}: description is {len(description)} characters (maximum {MAX_DESCRIPTION})"
        )
    if isinstance(description, str) and TAG_RE.search(description):
        errors.append(f"{display}: description contains an XML or HTML tag")
    check_markdown_file(root, skill_md, errors)
    references = skill_dir / "references"
    if references.is_dir():
        for reference in sorted(references.glob("*.md")):
            if reference.is_file():
                check_markdown_file(root, reference, errors)
    if data.get("disable-model-invocation") is True:
        check_implicit_invocation(root, skill_dir, errors)
    return name if isinstance(name, str) else None


AGENT_RULES = "AGENTS.md"
PLACEHOLDER_SKILL = "<skill-name>"


def mentions_concrete_skill(text: str, directory_name: str) -> bool:
    """True when text names a real skill directory, not skills/<skill-name>/."""
    if directory_name == "" or directory_name == PLACEHOLDER_SKILL:
        return False
    pattern = re.compile(
        rf"(?<![\w-]){re.escape(directory_name)}(?![\w-])",
        re.IGNORECASE,
    )
    return pattern.search(text) is not None


def check_agents_rules_stay_general(
    root: Path, directory_names: list[str], errors: list[str]
) -> None:
    path = root / AGENT_RULES
    if not path.is_file():
        errors.append(f"{AGENT_RULES}: file is missing")
        return
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeError:
        errors.append(f"{AGENT_RULES}: file is not valid UTF-8")
        return
    reported: set[str] = set()
    for directory_name in directory_names:
        key = directory_name.casefold()
        if key in reported:
            continue
        if mentions_concrete_skill(text, directory_name):
            reported.add(key)
            errors.append(
                f"{AGENT_RULES}: do not name the skill directory {directory_name!r}. "
                "Keep repository rules general. Use skills/<skill-name>/."
            )


def validate_root(root: Path) -> list[str]:
    skills_root = root / SKILLS_DIRNAME
    errors: list[str] = []
    if not skills_root.is_dir():
        return [f"missing {SKILLS_DIRNAME}/ directory"]
    skill_files = sorted(
        path for path in skills_root.rglob("SKILL.md") if path.is_file() and not path.is_symlink()
    )
    broken = sorted(
        path for path in skills_root.rglob("SKILL.md") if path.is_symlink() and not path.is_file()
    )
    for path in broken:
        errors.append(f"{rel(root, path)}: SKILL.md is a broken symlink")
    if not skill_files and not broken:
        errors.append(f"no SKILL.md files found below {SKILLS_DIRNAME}/")
    names: dict[str, Path] = {}
    for skill_md in skill_files:
        name = check_skill(root, skill_md, errors)
        if name is None:
            continue
        previous = names.get(name)
        if previous is not None:
            errors.append(
                f"duplicate skill name {name!r}: {rel(root, previous)} and {rel(root, skill_md)}"
            )
        else:
            names[name] = skill_md
    directory_names = [skill_md.parent.name for skill_md in skill_files]
    check_agents_rules_stay_general(root, directory_names, errors)
    return errors


def main() -> int:
    errors = validate_root(ROOT)
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        print(f"{len(errors)} error(s).", file=sys.stderr)
        return 1
    count = len(list((ROOT / SKILLS_DIRNAME).rglob("SKILL.md")))
    noun = "skill" if count == 1 else "skills"
    print(f"Validated {count} {noun}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
