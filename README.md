# MarkzPortal MCP

MarkzPortal lists your conversions. After you allow it, it can show previews and start a conversion from a file already stored, from a public https URL, or from a file on your computer through an upload page. This repository is the install guide for the hosted server at `https://portalapi.markzware.com/mcp`.

Sign in with a MarkzPortal account when the app asks. Someone without an account can [register](https://markzportal.markzware.com/auth/register/). Choose OAuth. Do not paste an API key, a bearer token, or a client secret.

## ChatGPT

Follow [Connecting custom MCP servers in ChatGPT](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt). As of 2026-12-17 the path is Plugins, the plus button, Add custom MCP server. Name the server `MarkzPortal`. Use the server URL above. Authentication is OAuth. Acknowledge the risk warning, create the plugin, then install it. If the menu labels have moved, use the labels in that help article. Do not use Developer mode as a second path.

Custom MCP on ChatGPT is available for Business and Enterprise/Edu on the web, not on mobile. On Business, only admins and owners can create the plugin.

## Codex

Add this block to `~/.codex/config.toml`:

```toml
[mcp_servers.markzportal]
url = "https://portalapi.markzware.com/mcp"
```

Then sign in:

```bash
codex mcp login markzportal
```

## Perplexity

Perplexity cannot connect from this page. The steps in [Adding Custom Remote Connectors](https://www.perplexity.ai/help-center/en/articles/13915507-adding-custom-remote-connectors) ask for a client id and a client secret when the server will not create a client for the app. MarkzPortal does not issue those.

## Claude

Follow [Get started with custom connectors using remote MCP](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp).

On Pro and Max, open Connectors, choose Add, then Add custom connector. On Team and Enterprise, an owner opens Organization settings, Connectors, Add, then Custom, Web. Use the server URL above. You can keep the name Claude fills in, or set it to `MarkzPortal`. Set the sign-in method to OAuth. Choose Claude's OAuth client (CIMD). Do not choose automatic registration. Do not choose Your own OAuth client.

A free account can add one custom connector.

Claude Code:

```bash
claude mcp add --transport http markzportal https://portalapi.markzware.com/mcp
```

Then sign in from `/mcp`.

## Cursor

Cursor cannot connect from this page. Cursor signs in by creating a client on the server, or with a client id the server gives you. MarkzPortal does not offer either.

## After you connect

Start a new chat. A chat that was already open does not see the tools. Connecting one app does not sign you in to another. In ChatGPT, @mention the plugin in that new chat.

Claude asks on the first sign-in for every permission the server offers, including previews and starting a conversion. Codex asks first for permission to list conversions. Starting a conversion asks again. Previews ask for their own permission.

ChatGPT and Claude may ask you to sign in again after about an hour.

Try `List my recent conversions.`

## Skills

These skills need the MarkzPortal server connected, a local executor, and `python3`. Codex and Claude Code can run them. They do not use OmniMarkz. They start an `mzjson` conversion.

ChatGPT on the web and Claude in the browser do not run these skills. Cursor cannot install them from this page while Cursor cannot connect.

Connect the server first with the sections above. Then install the skills.

Codex:

```bash
codex plugin marketplace add markzware/markzportal-mcp
codex plugin add markzportal@markzportal-mcp
```

Claude Code:

```text
/plugin marketplace add markzware/markzportal-mcp
/plugin install markzportal@markzportal-mcp
```

- `markzportal-design-file-to-wordpress` — WordPress draft from a design file
- `markzportal-design-file-what-changed` — what changed between two versions
- `markzportal-design-file-social-image` — social image and caption
- `markzportal-design-file-slides` — slides from a design file
- `markzportal-design-file-to-canva` — Canva design from a design file

