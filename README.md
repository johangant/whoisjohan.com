# whoisjohan.com

A static HTML/CSS site, with Markdown source for the Notes section. Generated
`notes/**/index.html` files are checked in, so the existing static hosting can
serve them without a server or deployment changes.

## Get started

Run commands from the repository root (the directory containing this README).
You need Python 3.10 or newer. There is no Node.js toolchain or application server.

### Preview the existing site

The generated pages are already included, so you can preview the site without
installing dependencies or building anything:

```sh
python3 -m http.server --bind 127.0.0.1 8000
```

Open [the homepage](http://localhost:8000/) or [the Writing archive](http://localhost:8000/notes/).
Keep the server running while browsing; press `Ctrl+C` to stop it. Refresh the
browser after edits. Serve the repository root rather than opening HTML files
directly, so root-relative links and images work.

### Set up the notes builder

To create or change notes, first create a virtual environment and install the
pinned dependency:

```sh
python3 -m venv /tmp/whoisjohan-venv
source /tmp/whoisjohan-venv/bin/activate
python -m pip install -r requirements.txt
python scripts/build_notes.py
```

The environment lives outside the repository to keep local dependencies out of
version control. Activate it again in each new terminal where you build notes.
If `/tmp` has been cleared, repeat the setup. Run `deactivate` when finished.

The build writes `notes/index.html`, each note's `notes/<slug>/index.html`, and
the homepage's “What I’m writing” feature. It does not start the preview server;
use the preview command above after building, or in a second terminal.

## Project layout

| Path | Purpose |
| --- | --- |
| `index.html` | Homepage and shared page head, navigation and footer used by the notes builder. |
| `styles.css` | Shared styles for the homepage and notes. |
| `content/notes/*.md` | Editable Markdown source for notes. |
| `content/notes/metadata.json` | Optional dates, source URLs, categories and summaries, keyed by note filename without `.md`. |
| `assets/` | Images and other static assets; note images live in `assets/notes/<slug>/`. |
| `notes/` | Generated archive and note pages, checked in for static hosting. |
| `scripts/build_notes.py` | Builds the notes and refreshes the homepage writing feature. |
| `scripts/import_obsidian.py` | Exports one selected Obsidian note and its images. |
| `requirements.txt` | Pinned Python dependency for the notes builder. |
| `CNAME` | Custom domain configuration for static hosting. |

## Edit the site and write notes

Edit homepage content in `index.html` and shared styling in `styles.css`. Rebuild
notes after changing the homepage's shared head, navigation or footer so the
note pages receive those changes too. The build replaces the homepage's
“What I’m writing” feature, so edit the featured note's title or summary at source.

To add a note:

1. Create `content/notes/my-note.md`. Use a lowercase, hyphen-separated filename;
   it becomes the URL `/notes/my-note/`.
2. Start with one `# Title`, followed by a blank line and an introductory
   paragraph. The first prose paragraph becomes the summary unless metadata
   supplies one.
3. Put images in `assets/notes/my-note/` and reference them with root-relative
   paths, such as `![Description](/assets/notes/my-note/photo.webp)`.
4. Run `python scripts/build_notes.py` with the virtual environment active.
5. Preview the homepage, `/notes/` and `/notes/my-note/`. Check the title, summary,
   links and images, then review `git diff` for the source and generated changes.

For example:

```markdown
# My note

A short introduction that also serves as the archive summary.

## What I learned

The rest of the note goes here.
```

Markdown supports fenced code blocks, tables and inline HTML. Content is trusted,
reviewed author content. Resolve Obsidian wiki links before building and use
root-relative paths for local Markdown images.

Dated posts appear newest first, after undated notes. The first post in the
archive supplies the homepage writing feature. Metadata dates use `YYYY-MM-DD`;
see the existing entries in `content/notes/metadata.json` for examples. The
`source` field is intended for the original Medium URL and is rendered as a
“Read on Medium” link.

Keep generated HTML changes alongside the source changes when preparing the
site for publication. The builder does not remove stale pages: when deleting or
renaming a note, also remove its old `notes/<slug>/` directory and update any
metadata and links that refer to it, then rebuild.

## Publish with GitHub Pages

`.github/workflows/pages.yml` builds the site on pull requests targeting `main`.
Pushes to `main` also deploy the built site to GitHub Pages. The workflow can be
run manually from the Actions tab; only runs on `main` deploy.

To enable deployment once the workflow is on GitHub:

1. Open the repository's **Settings → Pages**.
2. Under **Build and deployment**, set **Source** to **GitHub Actions**.
3. Keep **Custom domain** set to `whoisjohan.com` and enable **Enforce HTTPS**
   when available. Custom workflows use the Pages setting for the domain;
   the checked-in `CNAME` is retained for the existing hosting setup.
4. Run **Build and deploy GitHub Pages** from the Actions tab on `main`, or
   publish the next change to `main`. Check that both jobs succeed.

The workflow installs `requirements.txt`, rebuilds the notes and homepage writing
feature, and stages only the homepage, stylesheet, assets and current note pages.
Markdown sources, scripts and documentation are excluded from the published
artifact. Pull requests validate the build without deploying a preview.

Generated HTML remains checked in for local previews. Deployment rebuilds it
from source and does not commit generated changes back to the repository.
Root-relative links assume the custom domain serves the site at `/`.

## Troubleshooting

- **`ModuleNotFoundError: No module named 'markdown'`:** activate the virtual
  environment and run `python -m pip install -r requirements.txt`.
- **Port 8000 is already in use:** choose another port, such as
  `python3 -m http.server --bind 127.0.0.1 8001`, and open `http://localhost:8001/`.
- **Changes are missing:** rebuild after editing Markdown or shared homepage
  markup, then refresh the browser. CSS changes only need a browser refresh.
- **The builder rejects a note:** check for a leading `# Title`, unresolved
  `[[wiki links]]`, and local image paths that do not start with `/`.

## Export a selected Obsidian page

With the virtual environment active, run these commands from the repository root.
Use a note path relative to the vault and a new lowercase, hyphen-separated slug.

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
