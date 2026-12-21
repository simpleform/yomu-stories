# Publishing a Yomu library

Put the contents of this directory at the root of a public GitHub, GitLab or
Codeberg repository on the main branch. Keep this separate from the app and
any API keys. Users paste the HTTPS repository URL under Manage sources.
They can combine catalogs. Each source has its own story IDs and bookmarks.

## Authoring

Copy stories/train to stories/your-id. Keep story.json and its artwork together
in that folder. Use the same lowercase slug for the folder and story id.
See [the example](stories/train/story.json) and [JSON Schema](story.schema.json).
Use format 1 for each story. Supply title, titleKana, english, synopsis, level
(N5 through N1), a cover filename, and ordered chapters. Author and tags are
optional. Every chapter has a unique stable id, a title, lines and an optional
image filename. The reader shows that illustration on the first page.

A line starts with a natural sentence translation followed by one triple per
selectable unit. For example

    ["I'm studying.", ["勉強","べんきょう","study"], ["しています","","am studying"]]

Keep the displayed inflection. Provide kana when the token contains kanji.
Give the meaning in context. The reader supplies the Japanese full stop.
Review language quality separately. The validator checks structure only.

## Building a batch

Use Python 3 and run these commands from the repository root.

    python3 -m pip install -r requirements.txt
    python3 index.py

The builder checks every story, reports errors by ID and produces schema 2
index.json and packages/<id>.yomu. Each .yomu is an ordinary ZIP with story.json
and only the artwork it references. Image names must be simple lowercase
filenames ending in .webp, .jpg or .png. Use static images at most 2048 pixels
on either side and 2 MiB each. Keep story.json under 1 MiB, the archive under
8 MiB and the entire index under 1 MiB. Use at most 40 chapters of 80 lines.

Commit the packages and index together after a successful build. The reader
compares SHA-256 hashes so image-only changes count as updates. Rebuilding
unchanged content produces identical archives. If a host serves inconsistent
cached files, refresh later. Never edit the generated index manually.

Keep IDs for corrections, new illustrations or chapters appended at the end.
Give reordered content and changes to existing chapter lengths a new story ID.
Removing a story folder and rebuilding removes it from the index. Remove the
old package separately if it should no longer be available from the repo.
