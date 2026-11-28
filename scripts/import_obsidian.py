#!/usr/bin/env python3
"""Export one explicitly selected note and embedded images, leaving the vault untouched."""
import argparse
from pathlib import Path
import re
import shutil
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
IMAGES = {'.png', '.jpg', '.jpeg', '.webp', '.gif', '.avif'}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('vault', type=Path)
    parser.add_argument('note', help='Path relative to vault')
    parser.add_argument('slug', help='Lowercase output slug')
    args = parser.parse_args()
    if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', args.slug):
        parser.error('Use a lowercase slug with optional hyphens')
    vault = args.vault.resolve()
    source = (vault / args.note).resolve()
    if not source.is_relative_to(vault):
        parser.error('Note must be inside vault')
    target = ROOT / 'content/notes' / (args.slug + '.md')
    asset_dir = ROOT / 'assets/notes' / args.slug
    if target.exists() or asset_dir.exists():
        parser.error('Output already exists; choose a new slug or edit the reviewed export')
    text = source.read_text()
    text = re.sub(r'\A---\n.*?\n---\n', '', text, flags=re.S)
    assets = {}
    def image(target, alt):
        path = unquote(target.split('#', 1)[0])
        candidates = {(source.parent / path).resolve(), (vault / path).resolve()}
        matches = [p for p in candidates if p.is_file() and p.is_relative_to(vault)]
        if not matches:
            matches = [p.resolve() for p in vault.rglob(Path(path).name) if p.is_file() and p.resolve().is_relative_to(vault)]
        if len(matches) != 1 or matches[0].suffix.lower() not in IMAGES:
            raise ValueError(f'Image must resolve to one supported file: {target}')
        src = matches[0]
        name = re.sub(r'[^a-z0-9.-]+', '-', src.stem.lower()).strip('-') + src.suffix.lower()
        if name in assets and assets[name] != src:
            raise ValueError(f'Conflicting asset filename: {name}')
        assets[name] = src
        return f'![{alt}](/assets/notes/{args.slug}/{name})'
    text = re.sub(r'!\[\[([^\]|]+)(?:\|([^\]]+))?\]\]', lambda m: image(m[1], m[2] if m[2] and not re.fullmatch(r'\d+(?:x\d+)?', m[2]) else Path(m[1]).stem), text)
    text = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', lambda m: m[0] if m[2].startswith(('https://', 'http://', '/assets/notes/')) else image(m[2], m[1]), text)
    if '[[' in text:
        raise ValueError('Resolve internal vault links before export; linked notes are never exported automatically')
    text = re.sub(r'\A\s*## ', '# ', text, count=1)
    if not text.startswith('# '):
        text = '# ' + source.stem + '\n\n' + text
    target.parent.mkdir(parents=True, exist_ok=True)
    if assets:
        asset_dir.mkdir(parents=True)
        for name, src in assets.items():
            shutil.copyfile(src, asset_dir / name)
    target.write_text(text)
    print(f'Exported {target.name} and {len(assets)} images. Review before building or publishing.')

if __name__ == '__main__':
    main()
