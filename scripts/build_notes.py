#!/usr/bin/env python3
"""Build reviewed Markdown notes into static HTML; no vault access at build time."""
from pathlib import Path
import html
import json
from datetime import date
import re
import markdown

ROOT = Path(__file__).resolve().parents[1]

def build():
    home = (ROOT / 'index.html').read_text()
    head = home.split('<head>', 1)[1].split('</head>', 1)[0]
    nav = home.split('<nav ', 1)[1].split('</nav>', 1)[0]
    nav = '<nav ' + re.sub(r'href="#([^\"]+)"', r'href="/#\1"', nav) + '</nav>'
    nav = nav.replace('href="/notes/"', 'href="/notes/" aria-current="page"')
    footer = '<footer>' + home.split('<footer>', 1)[1].split('</footer>', 1)[0] + '</footer>'
    def page(title, description, body):
        h = re.sub(r'<title>.*?</title>', '<title>' + html.escape(title) + ' · Johan Gant</title>', head, flags=re.S)
        h = re.sub(r'(<meta\s+name="description"\s+content=")[^"]*', lambda m: m[1] + html.escape(description, quote=True), h)
        h = h.replace('href="styles.css"', 'href="/styles.css"')
        return '<!doctype html>\n<html lang="en"><head>' + h + '</head><body class="notes-page"><a class="skip-link" href="#main">Skip to main content</a><header class="hero">' + nav + '</header><main id="main" tabindex="-1" class="notes-main">' + body + '</main>' + footer + '</body></html>\n'
    entries = []
    latest = None
    metadata = json.loads((ROOT / "content/notes/metadata.json").read_text()) if (ROOT / "content/notes/metadata.json").exists() else {}
    for source in sorted((ROOT / 'content/notes').glob('*.md'), key=lambda p: (metadata.get(p.stem, {}).get('date', '9999'), p.stem), reverse=True):
        text = source.read_text()
        title = re.match(r'# (.+)\n', text)
        if not title:
            raise ValueError(f'{source.name}: start with a single # title')
        title = title[1]
        body = text.split('\n', 1)[1].strip()
        if '[[' in body or re.search(r'!\[[^\]]*\]\((?!https?://|/)[^)]+\)', body):
            raise ValueError(f'{source.name}: resolve wiki links and use root-relative image paths before building')
        description = next(p for p in body.split('\n\n') if not p.startswith(('#', '!', '<')))
        meta = metadata.get(source.stem, {})
        description = meta.get('summary', description)
        if latest is None:
            latest = (source.stem, title, description)
        published = meta.get('date')
        stamp = '<time datetime="' + published + '">' + date.fromisoformat(published).strftime('%d %B %Y').lstrip('0') + '</time>' if published else ''
        origin = meta.get('source')
        archive = '<p class="note-meta">Originally published on ' + stamp + ' · <a href="' + html.escape(origin, quote=True) + '">Read on Medium</a></p>' if origin else ''
        rendered = markdown.markdown(body, extensions=['fenced_code', 'tables', 'sane_lists'])
        out = ROOT / 'notes' / source.stem
        out.mkdir(parents=True, exist_ok=True)
        article = '<article class="note"><a class="back-link" href="/notes/">All notes</a><p class="eyebrow">Notes</p><h1>' + html.escape(title) + '</h1>' + archive + '<div class="note-body">' + rendered + '</div></article>'
        (out / 'index.html').write_text(page(title, description, article))
        entries.append('<article class="note-summary"><p class="eyebrow">' + html.escape(meta.get('category', 'Home projects')) + '</p>' + stamp + '<h2><a href="/notes/' + source.stem + '/">' + html.escape(title) + '</a></h2><p>' + html.escape(description) + '</p><a href="/notes/' + source.stem + '/">Read the note</a></article>')
    if latest:
        slug, title, description = latest
        feature = f'''<aside id="writing" class="section-inner writing-note" aria-labelledby="writing-title">
          <div>
            <p class="eyebrow">What I’m writing</p>
            <h2 id="writing-title">{html.escape(title)}</h2>
          </div>
          <div class="writing-note-copy">
            <p>{html.escape(description)}</p>
            <a href="/notes/{slug}/">Read the latest post</a>
          </div>
        </aside>'''
        home, count = re.subn(r'<aside id="writing"\s.*?</aside>', lambda match: feature, home, count=1, flags=re.S)
        if count != 1:
            raise ValueError('Homepage must contain the writing feature')
        (ROOT / 'index.html').write_text(home)
    (ROOT / 'notes/index.html').write_text(page('Notes', 'Short posts about things I am building, learning and trying.', '<div class="notes-intro"><p class="eyebrow">Notes</p><h1>Things worth writing down</h1><p>Short posts about things I’m building, learning and trying.</p></div>' + ''.join(entries)))

if __name__ == '__main__':
    build()
