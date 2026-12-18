#!/usr/bin/env python3
"""Verify the public install repository contains only the install page."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALLOWED = {
    Path("README.md"),
    Path("LICENSE"),
    Path("scripts/check.py"),
}

REQUIRED = [
    "https://portalapi.markzware.com/mcp",
    "https://markzportal.markzware.com/auth/register/",
    "## ChatGPT",
    "## Codex",
    "## Perplexity",
    "## Claude",
    "## Cursor",
    "## After you connect",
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
]

HEADINGS = [
    "## ChatGPT",
    "## Codex",
    "## Perplexity",
    "## Claude",
    "## Cursor",
    "## After you connect",
]

FORBIDDEN = [
    "client_secret",
    "bearer_token",
    "PORTAL_API_KEY",
    "registration_endpoint",
    "dynamic client registration",
    "mcpServers",
    "Leave Client ID blank",
    "https://portalapi.markzware.com/mcp/",
    "metadata document",
]


def main() -> int:
    errors = []
    found = []
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(ROOT)
        if rel.parts[0] == ".git":
            continue
        found.append(rel)
        if rel not in ALLOWED:
            errors.append(f"unexpected file: {rel}")
    for required in sorted(ALLOWED):
        if required not in found:
            errors.append(f"missing file: {required}")

    readme_path = ROOT / "README.md"
    readme = readme_path.read_text(encoding="utf-8") if readme_path.is_file() else ""
    for text in REQUIRED:
        if text not in readme:
            errors.append(f"README missing: {text}")

    position = -1
    for heading in HEADINGS:
        found_at = readme.find("\n" + heading + "\n")
        if found_at < 0 or found_at <= position:
            errors.append(f"README heading out of order: {heading}")
            break
        position = found_at

    for text in FORBIDDEN:
        if text in readme:
            errors.append(f"README contains: {text}")

    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    print("ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
