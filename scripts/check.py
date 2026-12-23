#!/usr/bin/env python3
"""Verify the public MarkzPortal MCP repository."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SKILL_IDS = (
    "markzportal-design-file-to-wordpress",
    "markzportal-design-file-what-changed",
    "markzportal-design-file-social-image",
    "markzportal-design-file-slides",
    "markzportal-design-file-to-canva",
)

SKILL_FILES = {
    "SKILL.md",
    "README.md",
    "reference.md",
    "version.txt",
}

EXTRA_SKILL_FILES = {
    "markzportal-design-file-to-wordpress": {"scripts/wp.py"},
    "markzportal-design-file-slides": {"scripts/pptx.py"},
}

TOP_LEVEL = {
    Path("README.md"),
    Path("LICENSE"),
    Path("scripts/check.py"),
    Path("CHANGELOG.md"),
    Path(".claude-plugin/marketplace.json"),
    Path(".claude-plugin/plugin.json"),
    Path(".codex-plugin/plugin.json"),
}

MANIFESTS = (
    Path(".claude-plugin/marketplace.json"),
    Path(".claude-plugin/plugin.json"),
    Path(".codex-plugin/plugin.json"),
)

REQUIRED_README = [
    "https://portalapi.markzware.com/mcp",
    "https://markzportal.markzware.com/auth/register/",
    "## ChatGPT",
    "## Codex",
    "## Perplexity",
    "## Claude",
    "## Cursor",
    "## After you connect",
    "## Skills",
    "List my recent conversions.",
    "OAuth",
    "Business and Enterprise/Edu on the web, not on mobile.",
    "On Business, only admins and owners can create the plugin.",
    "Claude's OAuth client (CIMD)",
    "Do not choose automatic registration.",
    "Do not choose Your own OAuth client.",
    "codex mcp login markzportal",
    'url = "https://portalapi.markzware.com/mcp"',
    "claude mcp add --transport http markzportal https://portalapi.markzware.com/mcp",
    "~/.codex/config.toml",
    "ChatGPT and Claude may ask you to sign in again after about an hour.",
    "Cursor cannot connect from this page.",
    "Perplexity cannot connect from this page.",
    "@mention the plugin",
    "Do not paste an API key, a bearer token, or a client secret.",
    "Codex asks first for permission to list conversions.",
    "Claude asks on the first sign-in for every permission the server offers, including previews and starting a conversion.",
    "A free account can add one custom connector.",
    "ChatGPT on the web and Claude in the browser do not run these skills.",
    "They do not use OmniMarkz.",
    "They start an `mzjson` conversion.",
    *SKILL_IDS,
]

HEADINGS = [
    "## ChatGPT",
    "## Codex",
    "## Perplexity",
    "## Claude",
    "## Cursor",
    "## After you connect",
    "## Skills",
]

FORBIDDEN_README = [
    "client" + "_secret",
    "bearer" + "_token",
    "PORTAL" + "_API_KEY",
    "registration" + "_endpoint",
    "dynamic client registration",
    "mcp" + "Servers",
    "Leave Client ID blank",
    "https://portalapi.markzware.com/mcp/",
    "metadata document",
]

FORBIDDEN_ANY = [
    "mcp" + "Servers",
    "client" + "_secret",
    "bearer" + "_token",
    "PORTAL" + "_API_KEY",
    "registration" + "_endpoint",
    "probe" + "_path",
]

FORBIDDEN_SKILLS = [
    "convert" + "_file",
    "OmniMarkz → Preferences",
]

REQUIRED_SKILL = [
    "prepare_upload",
    "prepare_download",
    "get_conversion",
    "get_previews",
    "mzjson",
    "https://portalapi.markzware.com/mcp",
]


def allowed_files() -> set[Path]:
    allowed = set(TOP_LEVEL)
    for skill_id in SKILL_IDS:
        names = set(SKILL_FILES) | EXTRA_SKILL_FILES.get(skill_id, set())
        for name in names:
            allowed.add(Path("skills") / skill_id / name)
    return allowed


def yaml_name(skill_md: Path) -> str | None:
    text = skill_md.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return None
    end = text.find("\n---", 3)
    if end < 0:
        return None
    for line in text[3:end].splitlines():
        if line.startswith("name:"):
            return line.split(":", 1)[1].strip()
    return None


def collect_skills(value, found: list[str]) -> None:
    if isinstance(value, dict):
        skills = value.get("skills")
        if isinstance(skills, str):
            found.append(skills.removeprefix("./").rstrip("/"))
        elif isinstance(skills, list):
            found.extend(
                item.removeprefix("./").rstrip("/")
                for item in skills
                if isinstance(item, str)
            )
        for item in value.values():
            collect_skills(item, found)
    elif isinstance(value, list):
        for item in value:
            collect_skills(item, found)


def skills_section(readme: str) -> str:
    start = readme.find("\n## Skills\n")
    if start < 0:
        return ""
    rest = readme[start + 1 :]
    nxt = rest.find("\n## ")
    return rest if nxt < 0 else rest[:nxt]


def starts_json_conversion(text: str) -> bool:
    lowered = text.lower()
    needles = (
        'export_format json',
        "export_format: json",
        'export_format` `json`',
        '"json"',
        "start a `json` conversion",
        "start a json conversion",
        "starts a `json` conversion",
        "starts a json conversion",
    )
    return any(needle in lowered or needle in text for needle in needles)


def main() -> int:
    errors: list[str] = []
    found: list[Path] = []
    allowed = allowed_files()

    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(ROOT)
        if rel.parts[0] == ".git":
            continue
        found.append(rel)
        if rel not in allowed:
            errors.append(f"unexpected file: {rel}")

    for required in sorted(allowed):
        if required not in found:
            errors.append(f"missing file: {required}")

    for path in found:
        text = path.read_text(encoding="utf-8", errors="replace")
        for needle in FORBIDDEN_ANY:
            if needle in text:
                errors.append(f"{path} contains {needle}")
        if path.parts[0] == "skills":
            for needle in FORBIDDEN_SKILLS:
                if needle in text:
                    errors.append(f"{path} contains {needle}")

    for skill_id in SKILL_IDS:
        folder = ROOT / "skills" / skill_id
        skill_md = folder / "SKILL.md"
        version_path = folder / "version.txt"
        if skill_md.is_file():
            name = yaml_name(skill_md)
            if name != skill_id:
                errors.append(f"{skill_id} YAML name is {name}")
            skill = skill_md.read_text(encoding="utf-8")
            for needle in REQUIRED_SKILL:
                if needle not in skill:
                    errors.append(f"{skill_id} SKILL.md missing {needle}")
            if "https://portalapi.markzware.com/mcp/conversions/" in skill:
                errors.append(f"{skill_id} SKILL.md tells the host to use the bearer download URL")
            if "get_conversion.download_url" in skill:
                errors.append(f"{skill_id} SKILL.md tells the host to download get_conversion.download_url")
            if starts_json_conversion(skill):
                errors.append(f"{skill_id} SKILL.md starts a json conversion")
        if version_path.is_file() and version_path.read_text(encoding="utf-8").strip() != "1":
            errors.append(f"{skill_id} version.txt is not 1")

    expected_skills = {f"skills/{skill_id}" for skill_id in SKILL_IDS}
    for manifest in MANIFESTS:
        path = ROOT / manifest
        if not path.is_file():
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"{manifest} is not valid JSON: {exc}")
            continue
        listed: list[str] = []
        collect_skills(data, listed)
        if set(listed) != expected_skills or len(listed) != len(expected_skills):
            errors.append(f"{manifest} skills are {listed}")
        text = path.read_text(encoding="utf-8")
        if "https://portalapi.markzware.com/mcp" in text:
            errors.append(f"{manifest} contains the server URL")

    codex_path = ROOT / ".codex-plugin/plugin.json"
    if codex_path.is_file():
        try:
            codex = json.loads(codex_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            codex = {}
        if codex.get("requires_local_executor") is not True:
            errors.append("Codex manifest requires_local_executor is not true")
        if codex.get("name") != "markzportal":
            errors.append("Codex manifest name is not markzportal")
        if codex.get("marketplace") != "markzportal-mcp":
            errors.append("Codex manifest marketplace is not markzportal-mcp")

    marketplace_path = ROOT / ".claude-plugin/marketplace.json"
    if marketplace_path.is_file():
        try:
            marketplace = json.loads(marketplace_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            marketplace = {}
        if marketplace.get("name") != "markzportal-mcp":
            errors.append("marketplace name is not markzportal-mcp")

    plugin_path = ROOT / ".claude-plugin/plugin.json"
    if plugin_path.is_file():
        try:
            plugin = json.loads(plugin_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            plugin = {}
        if plugin.get("name") != "markzportal":
            errors.append("Claude plugin name is not markzportal")

    pptx = ROOT / "skills/markzportal-design-file-slides/scripts/pptx.py"
    if pptx.is_file():
        pptx_text = pptx.read_text(encoding="utf-8")
        if "MarkzPortal" not in pptx_text:
            errors.append("pptx.py missing MarkzPortal")
        if "OmniMarkz" in pptx_text:
            errors.append("pptx.py contains OmniMarkz")

    readme_path = ROOT / "README.md"
    readme = readme_path.read_text(encoding="utf-8") if readme_path.is_file() else ""
    for text in REQUIRED_README:
        if text not in readme:
            errors.append(f"README missing: {text}")

    position = -1
    for heading in HEADINGS:
        found_at = readme.find("\n" + heading + "\n")
        if found_at < 0 or found_at <= position:
            errors.append(f"README heading out of order: {heading}")
            break
        position = found_at

    for text in FORBIDDEN_README:
        if text in readme:
            errors.append(f"README contains: {text}")

    section = skills_section(readme)
    if "Codex" not in section:
        errors.append("README Skills section missing Codex")
    if "Claude Code" not in section:
        errors.append("README Skills section missing Claude Code")

    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    print("ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
