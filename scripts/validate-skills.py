#!/usr/bin/env python3
"""Validate the mcodeforlegal marketplace scaffold (stdlib only).

Checks: (1) frontmatter of every plugins/*/skills/*/SKILL.md — '---' enclosed,
kebab-case name equal to the directory name, description >= 50 chars,
metadata.last_reviewed as YYYY-MM-DD and metadata.legal_frame within the
known frames when present; (2) every JSON manifest (.claude-plugin/*.json,
plugins/*/.claude-plugin/*.json, plugins/*/.mcp.json, any hooks.json) parses;
(3) every plugin source in marketplace.json exists with a plugin.json.
One PASS/FAIL line per check; exit 1 if any FAIL occurred.
"""

import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

KEBAB_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
KEY_RE = re.compile(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$")
VALID_LEGAL_FRAMES = {"cn-mainland", "hk", "mo", "tw", "sg"}
MIN_DESCRIPTION_LEN = 50
BLOCK_INDICATORS = {">", ">-", ">+", "|", "|-", "|+"}

# Collected results: list of (ok, label, detail)
results = []


def record(ok, label, detail=""):
    results.append((ok, label, detail))


def parse_frontmatter(path):
    """Parse a minimal YAML-subset frontmatter block.

    Returns (data, error). Keys nested under mappings are exposed with dotted
    paths ('metadata.legal_frame'). Supported subset: flat 'key: value' pairs,
    nested mappings, block scalars ('>-', '|' ...) and indented continuation
    lines (folded into one string), and sequence items ('- ...', skipped —
    nothing in them needs validating).
    """
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        return None, "frontmatter must start with a '---' line"
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return None, "frontmatter closing '---' not found"
    data = {}
    paths = {}       # indent -> dotted key path of the mapping opened there
    last_key = None  # data key still accepting continuation lines
    last_indent = 0  # indent of the line that opened last_key
    for raw in lines[1:end]:
        if not raw.strip() or raw.strip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip())
        text = raw.strip()
        # A more-indented line continues the previous scalar (block or plain).
        if last_key is not None and indent > last_indent:
            data[last_key] = (data[last_key] + " " + text).strip()
            continue
        if text.startswith("- "):  # sequence item: valid YAML, nothing to check
            last_key = None
            continue
        m = KEY_RE.match(text)
        if not m:
            return None, f"unparseable frontmatter line: {text!r}"
        key, value = m.group(1), m.group(2).strip()
        paths = {i: p for i, p in paths.items() if i < indent}
        parent = next((p for _, p in sorted(paths.items(), reverse=True) if p), None)
        full = f"{parent}.{key}" if parent else key
        if value in BLOCK_INDICATORS:
            data[full] = ""
            last_key, last_indent = full, indent
        elif value == "":
            paths[indent] = full  # opening a nested mapping
            last_key = None
        else:
            data[full] = value.strip("'\"")
            last_key, last_indent = full, indent
    return data, None


def validate_skill(path):
    """Validate one SKILL.md file against the frontmatter rules."""
    label = f"SKILL {path.relative_to(REPO_ROOT)}"
    data, err = parse_frontmatter(path)
    if err:
        record(False, label, err)
        return
    name = data.get("name")
    if not name:
        record(False, label, "missing 'name'")
        return
    if not KEBAB_RE.match(name):
        record(False, label, f"name '{name}' is not kebab-case")
        return
    if name != path.parent.name:
        record(False, label, f"name '{name}' != directory '{path.parent.name}'")
        return
    description = data.get("description", "")
    if len(description) < MIN_DESCRIPTION_LEN:
        record(False, label, f"description too short ({len(description)} < {MIN_DESCRIPTION_LEN} chars)")
        return
    last_reviewed = data.get("metadata.last_reviewed")
    if last_reviewed and not DATE_RE.match(last_reviewed):
        record(False, label, f"metadata.last_reviewed '{last_reviewed}' is not YYYY-MM-DD")
        return
    legal_frame = data.get("metadata.legal_frame")
    if legal_frame and legal_frame not in VALID_LEGAL_FRAMES:
        record(False, label, f"metadata.legal_frame '{legal_frame}' not in {sorted(VALID_LEGAL_FRAMES)}")
        return
    record(True, label)


def validate_json_file(path):
    """Validate that a manifest file parses as JSON."""
    label = f"JSON {path.relative_to(REPO_ROOT)}"
    try:
        json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        record(False, label, f"invalid JSON: {exc}")
        return
    record(True, label)


def validate_marketplace():
    """Validate marketplace.json plugin sources exist with a plugin.json."""
    manifest = REPO_ROOT / ".claude-plugin" / "marketplace.json"
    label = "MARKETPLACE sources"
    try:
        data = json.loads(manifest.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        record(False, label, f"cannot read marketplace.json: {exc}")
        return
    plugins = data.get("plugins")
    if not isinstance(plugins, list) or not plugins:
        record(False, label, "marketplace.json has no 'plugins' list")
        return
    for plugin in plugins:
        name = plugin.get("name", "<unnamed>")
        source = plugin.get("source", "")
        src_dir = (REPO_ROOT / source).resolve() if source.startswith(".") else Path(source)
        candidates = [src_dir / ".claude-plugin" / "plugin.json", src_dir / "plugin.json"]
        if not src_dir.is_dir():
            record(False, label, f"{name}: source dir missing: {source}")
            return
        if not any(c.is_file() for c in candidates):
            record(False, label, f"{name}: no plugin.json under {source}")
            return
    record(True, label, f"{len(plugins)} plugin source(s) OK")


def main():
    # Keep output readable on Windows GBK consoles.
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

    skill_files = sorted(REPO_ROOT.glob("plugins/*/skills/*/SKILL.md"))
    if not skill_files:
        record(True, "SKILL scan", "no skills yet (scaffold stage)")

    json_files = sorted(
        set(REPO_ROOT.glob(".claude-plugin/*.json"))
        | set(REPO_ROOT.glob("plugins/*/.claude-plugin/*.json"))
        | set(REPO_ROOT.glob("plugins/*/.mcp.json"))
        | set(REPO_ROOT.glob("**/hooks.json"))
    )

    for path in skill_files:
        validate_skill(path)
    for path in json_files:
        validate_json_file(path)
    validate_marketplace()

    failed = 0
    for ok, label, detail in results:
        status = "PASS" if ok else "FAIL"
        line = f"{status}  {label}"
        if detail:
            line += f"  -- {detail}"
        print(line)
        if not ok:
            failed += 1

    print(f"\n{len(results) - failed} passed, {failed} failed, {len(results)} total")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
