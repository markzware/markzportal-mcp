---
name: markzportal-design-file-to-canva
description: >-
  Turn an InDesign, Publisher, QuarkXPress, or PDF file into a Canva design.
  Use when someone asks to turn one of those files into a Canva design.
compatibility: >-
  Requires the MarkzPortal MCP server, the Canva MCP, a local executor such
  as Codex or Claude Code, and python3. Password-protected PDFs are not
  supported.
---

# Canva design from a design file

Skill version: 1

Connect the MarkzPortal MCP server from this repository’s README, and connect the Canva MCP, before using this skill. The MarkzPortal server URL is `https://portalapi.markzware.com/mcp`. This skill needs a local executor and `python3`. ChatGPT on the web and Claude in the browser cannot run it. Canva work goes through the Canva MCP. Do not call the Canva REST API. Do not use a Canva token. MarkzPortal does not call Canva.

Supported sources are InDesign, Publisher, QuarkXPress, and PDF. Password-protected PDFs are not supported. Create no Canva design when the MarkzPortal MCP server is not connected, when the Canva MCP is not connected, when no design file was given, or when the conversion fails. If the Canva MCP is missing, say so. Do not create a WordPress draft of the design file. If the user did not give a design file, an `input_id`, or a public `https` URL, ask for a design file and create no Canva design.

## Convert with MarkzPortal

The MarkzPortal MCP server is `https://portalapi.markzware.com/mcp`.

1. If the MarkzPortal MCP server is not connected, point the user at this repository’s README and stop.
2. Do not read the design file and do not put its bytes in the conversation. A file already stored in MarkzPortal is an `input_id`. A public `https` URL is `source_url`. A file on the user’s computer uses `prepare_upload`: show `upload_url`, do not POST the file to that page, and poll `get_upload` until `conversion_id` is present. A host that already has the file may POST it once to `post_url`.
3. Call `list_formats` with the input extension before starting a paid `mzjson` conversion.
4. Start an `mzjson` conversion. Pass `export_format` `mzjson`. Do not pass a different paid export. `mzjson` uses the account’s license.
5. Poll `get_conversion` until `terminal` is true. `Held` means the conversion is waiting on payment: say so and stop. `Errored` or `Reversed` stops the skill. Do not retry a rate-limit failure immediately.
6. Call `prepare_download` with the conversion id. GET the grant `download_url` and save the zip. That GET needs no bearer token. Do not GET the signed URL that `get_conversion` returns. Do not ask the user to paste a token, and do not print a token. If `prepare_download` fails or the grant GET fails, stop and say the host cannot read the conversion output. Do not retry a rate-limit failure immediately. Unpack the zip. If the zip contains more than one `.mzjson`, read the unsuffixed file unless the user names a layout. Read that `.mzjson` document and the image files it names.
7. When the skill needs page pictures, call `get_previews` on the `mzjson` conversion. `get_previews` needs `previews.read`. If that permission is missing, ask for it. If the tool says there is no preview, start a `png` conversion for the same input, poll it until it completes, then call `get_previews` again. PNG is free. If the preview is still missing, stop. Open the returned preview URLs as the page pictures. Do not treat a page preview as a photograph to upload. The `mzjson` zip does not contain those page pictures.

This skill needs page pictures. After the `mzjson` zip is unpacked, run step 7.

When the zip contains more than one `.mzjson`, use the unsuffixed file unless the user names a layout. Name that file in the reply when more than one was returned. Do not mix pages from two layouts.

If the unpacked MZJSON has no usable text and no photograph, say the file had no usable text or photo and create no Canva design.

`create-design` makes the document and its pages together. Ask for one page per source page, in that order. A presentation passes an outline with one section per source page. A doc, flyer, card, or other non-presentation format passes no outline. The brief carries the source wording and the layout notes. Pass a named Canva format, and include the orientation in that name. A 5 by 7 inch portrait page uses a portrait card format. Name the format string in the reply. Pages that differ in size use the first page’s format. Name any later page that differs. Do not call `resize-design`. Do not use `generate-design` when `create-design` is available.

If the create job fails, say so, do not call the design finished, and do not save. When Canva returns exactly one more page than the source, open the editing transaction and inspect page 1. If that page has no text and no images, it is Canva’s blank page. Cancel that transaction. Delete page 1 with `merge-designs`, using `modify_existing_design` and one `delete_pages` operation for page 1. Do not ask the user. The request to create the design is the approval for removing that one blank page. Then open a new editing transaction. Match each remaining page to a source page by the wording on it. Canva may return those pages in reverse order. Say that the blank page was removed. Continue the wording and photograph edits on the matched pages. Any other page-count difference stops the run with no save. Do not add a blank page. Do not call `merge-designs` to copy a page, reorder pages, or delete any page other than that one leading blank page.

Page pictures are a layout guide. Do not upload a page picture as the page. A photograph is an image frame whose `content.type` is `preview`. Its file is the image at `content.href`, named by the unpacked MZJSON. Upload that file once, as local bytes, through `create-upload-url`. Do not use `upload-asset-from-url`. Do not put the file on a public host. Place that upload in every spot the page picture shows it. `content.type` `linked` is a URL. Do not download it and do not upload it. Leave an original TIFF or PSD alone.

After generation, put the source wording back on each existing text box and set that box’s color to the color noted for that block. A missing text box, a missing flat background, or a missing image frame is reported. Leave the rest of the page. Do not add a text box, draw a colored shape, or upload the page picture to stand in for the background.

Show the pages and give the user the design link. Call `commit-editing-transaction` in the same turn, as soon as the wording and photograph edits are applied. The link includes those edits. The request to create the design is the approval for that save. Do not ask the user to save. If a page-count mismatch means the run must stop, and an editing transaction is already open, call `cancel-editing-transaction` and do not save. A pasted Canva URL is not edited. Say that this run created a new design.

Do not publish the design, order a print, or export a file unless the user asks for that export in the same request.

Field notes and the Canva MCP calls are in [reference.md](reference.md).
