# Canva design from a design file

Turn an InDesign, Publisher, QuarkXPress, or PDF file into a Canva design.

Connect the MarkzPortal MCP server from this repository’s README before using this skill. The server URL is `https://portalapi.markzware.com/mcp`. This skill needs a local executor such as Codex or Claude Code, and `python3`.

Connect the Canva MCP as well. This skill creates the design through that connection. It does not call the Canva REST API.

The design link includes the source wording and the file’s photographs. Those edits are saved as part of the run.
