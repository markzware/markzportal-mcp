---
name: markzportal-design-file-slides
description: >-
  Turn an InDesign, Publisher, QuarkXPress, or PDF file into a PowerPoint
  in reading order. Use when someone asks for slides or a PowerPoint from
  one of those files.
compatibility: >-
  Requires the MarkzPortal MCP server, a local executor such as Codex or
  Claude Code, and python3. Password-protected PDFs are not supported. The
  PowerPoint stays on the computer that runs the skill.
---

# Slides from a design file

Skill version: 1

Connect the MarkzPortal MCP server from this repository’s README before using this skill. The server URL is `https://portalapi.markzware.com/mcp`. This skill needs a local executor and `python3`. ChatGPT on the web and Claude in the browser cannot run it.

Supported sources are InDesign, Publisher, QuarkXPress, and PDF. Password-protected PDFs are not supported. Say so and stop. Write no `.pptx` when the MarkzPortal MCP server is not connected, when no design file was given, or when the conversion fails. If the user asks for slides and did not give a design file, an `input_id`, or a public `https` URL, ask for a design file and write no `.pptx`.

## Convert with MarkzPortal

The MarkzPortal MCP server is `https://portalapi.markzware.com/mcp`.

1. If the MarkzPortal MCP server is not connected, point the user at this repository’s README and stop.
2. Do not read the design file and do not put its bytes in the conversation. A file already stored in MarkzPortal is an `input_id`. A public `https` URL is `source_url`. A file on the user’s computer uses `prepare_upload`: show `upload_url`, do not POST the file to that page, and poll `get_upload` until `conversion_id` is present. A host that already has the file may POST it once to `post_url`.
3. Call `list_formats` with the input extension before starting a paid `mzjson` conversion.
4. Start an `mzjson` conversion. Pass `export_format` `mzjson`. Do not pass a different paid export. `mzjson` uses the account’s license.
5. Poll `get_conversion` until `terminal` is true. `Held` means the conversion is waiting on payment: say so and stop. `Errored` or `Reversed` stops the skill. Do not retry a rate-limit failure immediately.
6. Call `prepare_download` with the conversion id. GET the grant `download_url` and save the zip. That GET needs no bearer token. Do not GET the signed URL that `get_conversion` returns. Do not ask the user to paste a token, and do not print a token. If `prepare_download` fails or the grant GET fails, stop and say the host cannot read the conversion output. Do not retry a rate-limit failure immediately. Unpack the zip. If the zip contains more than one `.mzjson`, read the unsuffixed file unless the user names a layout. Read that `.mzjson` document and the image files it names.
7. When the skill needs page pictures, call `get_previews` on the `mzjson` conversion. `get_previews` needs `previews.read`. If that permission is missing, ask for it. If the tool says there is no preview, start a `png` conversion for the same input, poll it until it completes, then call `get_previews` again. PNG is free. If the preview is still missing, stop. Open the returned preview URLs as the page pictures. Do not treat a page preview as a photograph to upload. The `mzjson` zip does not contain those page pictures.

This skill does not need page pictures. Skip step 7.

When the zip contains more than one `.mzjson`, use the unsuffixed file unless the user names a layout. Name that file in the reply when more than one was returned.

If a qualifying frame’s `content.href` is not a local file after the zip is unpacked, skip that frame. Do not invent a path.

Write the deck only by running `scripts/pptx.py` next to this file, with Python’s standard library. Do not use PowerPoint, Keynote, Google Slides, or a Microsoft account. Do not pip install. Do not upload the `.pptx`. Do not create a WordPress post from the design file.

The path is `{source-basename}_slides.pptx` in the source file’s folder when that folder is writable. Otherwise ask for a folder. `{source-basename}` is the source file name without its extension. When that file exists, use `_2`, then `_3`. Leave the existing file in place. When `_3` also exists, stop and tell the user. The script refuses to overwrite. Tell the user the path it wrote.

One slide per section, in reading order: the cover or title first, then left to right and top to bottom. Copy the source wording, including typos. Do not summarize. The canvas shows the title and that section’s qualifying photos. The title stays visible. The body, including a list of short labels, is only in the speaker notes.

A heading is a text block of at most two lines that has a paragraph style whose name contains Heading or Title, or that is larger or bolder than the following text. A section starts at that heading and runs through the body before the next heading. The first heading is slide 1. A file with no heading is one slide per page, not one slide per text frame. A title-only file is one slide with that title and empty notes. A file with no text and no qualifying photo is one slide titled with the source filename, empty notes, and a reply that says the file had no text. That empty-file case includes a Completed conversion whose MZJSON page has an empty `items` array.

Field notes, the heading rule, the photo rule, and the `slides.json` shape are in [reference.md](reference.md).
