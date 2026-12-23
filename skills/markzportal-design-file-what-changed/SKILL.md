---
name: markzportal-design-file-what-changed
description: >-
  Compares two versions of an Adobe InDesign, Microsoft Publisher,
  QuarkXPress, or PDF file with MarkzPortal and writes a local markdown report
  of the text and photos that changed. Use when someone asks what changed
  between two versions of an INDD, PUB, QXP, or PDF file.
compatibility: >-
  Requires the MarkzPortal MCP server, a local executor such as Codex or
  Claude Code, and python3. Password-protected PDFs are not supported. The
  report stays on the computer that runs the skill.
---

# What changed between two versions

Skill version: 1

Connect the MarkzPortal MCP server from this repository’s README before using this skill. The server URL is `https://portalapi.markzware.com/mcp`. This skill needs a local executor and `python3`. ChatGPT on the web and Claude in the browser cannot run it.

Compare two design files by converting each one to MZJSON with MarkzPortal, then write one local markdown report. Do not upload the report. Do not create a WordPress post. Start an `mzjson` conversion for each file.

The comparison steps are in [reference.md](reference.md). Follow them. Do not compare the two documents by eye.

## Before converting

Supported sources are Adobe InDesign, Microsoft Publisher, QuarkXPress, and PDF. If a file is not one of those, say so and stop. If the user did not give two design files, two `input_id` values, or two public `https` URLs, ask for the two files and stop.

If the MarkzPortal MCP server is not connected, point the user at this repository’s README and stop.

Guess which file is newer with the version-token rules in reference.md.

- A version token is case-insensitive. It sits at the end of the filename stem, or it is set off by a space, `_`, or `-`.
- Tokens that count: `v` plus an integer (`v2`, `v02`, `v.2`, `v_2`, `v-2`); `ver` or `version` plus an integer; `rev` or `revision` plus an integer; `rev` plus one letter (`revA`, `rev B`); `round` plus an integer; `r` plus an integer only when a space, `_`, or `-` comes immediately before the `r` (`_r2`, `-r2`).
- `v02` and `v2` are the same integer. When a name has more than one token, the token closest to the extension is the version. `Brochure_v2_revB.indd` is `rev B`.
- These are not version tokens: `copy`, `final`, `new`, `old`, `draft`, `wip`, `proof`, a date in the name, and a bare trailing number such as `Brochure2`.
- The names pick a winner only when both tokens are the same kind. `v`, `ver`, and `version` are one kind. `rev` and `revision` integers are another. `rev` letters are another. `round` is another. A delimited `r` is another. The greater token is newer. `v2` and `rev3` do not pick a winner.
- When the names do not pick a winner, the later modification date is the guess. When those dates are equal or cannot be read, name either file in the question.

Ask exactly:

`Is {filename} the newer version?`

Use the file’s name, including its extension. Wait for yes or no. Yes keeps that file as the newer one. No makes the other file the newer one. Do not convert until the user answers.

## Convert

If the two path strings, the two `input_id` values, or the two `source_url` values are the same, do not convert. Write the report described in reference.md for that case and stop.

Otherwise run the MarkzPortal conversion procedure once for the earlier file, then once for the newer file. One conversion at a time.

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

If the zip contains more than one `.mzjson`, compare the unsuffixed file, which is the default layout, unless the user names a layout. Mention that file in the report.

If either conversion fails, including a password-protected PDF, `Held`, `Errored`, `Reversed`, a missing `prepare_download` grant, or a failed grant GET, say what failed and stop. Do not leave a report that uses the six headings.

If an unpacked MZJSON has no usable text and no photograph, the report says that file had no usable text or photo.

Two different strings that name the same stored input are still two conversions.

## Report

Run the comparison program in reference.md. It writes `what-changed.md` in the newer file’s folder when that folder is writable, and prints the path. If that folder is not writable, ask for a folder and do not write the report until the user gives one.

The report lists added text, removed text, reworded text, added photos, removed photos, and linked photos whose URL changed. Spaces and line breaks are differences. Unpaired wording is added or removed. Do not pair passages by meaning.
