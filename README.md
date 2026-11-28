# whoisjohan.com

A static HTML/CSS site, with Markdown source for the Notes section. Generated
`notes/**/index.html` files are checked in, so the existing static hosting can
serve them without a server or deployment changes.

## Build notes

With Python 3.10+ and the dependencies from `requirements.txt` installed:

```sh
python3 scripts/build_notes.py
python3 -m http.server 8000
```

Visit `/notes/`. Edit `content/notes/*.md` and rebuild. Start each note with one
`# Title`; its filename becomes the URL. The first paragraph becomes its summary.
Markdown supports fenced code and tables. Use `/assets/notes/<slug>/...` image
paths. The homepage supplies the shared page head, navigation and footer.
Remove a deleted note's generated directory as well as its Markdown source.

## Export a selected Obsidian page

```sh
python3 scripts/import_obsidian.py /path/to/vault 'Work/My note.md' my-note
python3 scripts/build_notes.py
```

The importer leaves the vault untouched. It strips YAML front matter, converts
Obsidian image embeds and local Markdown images into standard Markdown, and copies
only those images to `assets/notes/my-note/`. It supports PNG, JPEG, WebP, GIF and
AVIF. Image aliases become alt text; size hints are omitted. Review alt text after
export. Duplicate filenames, missing images, unsupported embeds and unresolved
wiki links stop the export. Linked notes are never exported automatically.
Existing exports are never overwritten.

Review exported text and images for private information before publishing.
Obsidian plugin queries and other vault-specific syntax require manual editing.
Markdown is trusted, reviewed author content and may contain HTML.

The Kindle sample preserves the full vault article, with a separate SVG diagram
illustrating its data flow. No household screenshots or private settings are
included. The article describes device behaviour; importing it does not verify
the hardware setup. Shorter future notes use the same pipeline.

## Legacy Medium posts

The three imported articles retain their original wording, publication dates,
links and image captions. Their 22 images are stored locally as WebP assets
exported from the rendered Medium pages; no Medium scripts are needed. The
original Twitter thread and YouTube video are plain links. The self-care post's
link to the co-working article points to its local copy.

`content/notes/metadata.json` holds optional original dates, source URLs,
categories and summaries. Dated posts appear newest first, after undated notes.
Rebuilding requires only the local Markdown, metadata and assets; it never
contacts Medium. The original articles contain historical prices and services.

The single **Writing** navigation item opens the post archive. The notes build
also refreshes the homepage’s “What I’m writing” feature from the first post in
the archive, using its title and summary.
