#!/usr/bin/env python3
"""Offline publication checks for this GitHub wiki; no network or emulator run."""
import argparse
import html
import json
from pathlib import Path
import re
import subprocess
import unicodedata
from urllib.parse import unquote, urlsplit


def prose_lines(text):
    fence = None
    for number, line in enumerate(text.splitlines(), 1):
        match = re.match(r'^\s*(`{3,}|~{3,})', line)
        if match:
            token = match[1][0]
            fence = None if fence == token else token if fence is None else fence
            yield number, ''
        else:
            yield number, '' if fence else line


def heading_ids(text):
    result, seen = set(), set()
    for _, line in prose_lines(text):
        result.update(re.findall(r'<a\s+(?:name|id)=["\']([^"\']+)', line))
        match = re.match(r'^ {0,3}#{1,6}\s+(.+?)\s*#*\s*$', line)
        if not match:
            continue
        label = re.sub(r'!?\[([^\]]+)\]\([^)]*\)', r'\1', match[1])
        label = html.unescape(re.sub(r'<[^>]+>', '', label)).lower()
        # GitHub removes punctuation rather than replacing it. Thus the two
        # spaces around '/' survive independently as two hyphens.
        slug = ''.join(c for c in label if c in ' _-' or unicodedata.category(c)[0] in 'LMN').replace(' ', '-')
        candidate, suffix = slug, 0
        while candidate in seen:
            suffix += 1
            candidate = slug + '-' + str(suffix)
        seen.add(candidate)
        result.add(candidate)
    return result


def table_cells(line):
    return re.split(r'(?<!\\)\|', line.strip().strip('|'))


def links(line):
    for match in re.finditer(r'\[\[([^\]]+)\]\]', line):
        yield match[1].split('|')[-1].strip()
    # Inline code is not an emitted hyperlink. Fenced examples were removed
    # above; strip remaining wikilinks before ordinary Markdown extraction.
    line = re.sub(r'\[\[[^\]]+\]\]', '', line)
    line = re.sub(r'`+[^`]*`+', '', line)
    for match in re.finditer(r'!?\[[^\]\n]*\]\(([^\s)]+)(?:\s+[^)]*)?\)', line):
        yield match[1].strip('<>')


def check_wiki(root, source_repo=None):
    root = Path(root)
    pages = {p.stem: p.read_text() for p in root.glob('*.md')}
    anchors = {name: heading_ids(text) for name, text in pages.items()}
    aliases = {name.lower(): name for name in pages}
    errors = []
    for name, text in pages.items():
        expected = None
        for number, line in prose_lines(text):
            where = f'{name}:{number}'
            if line.lstrip().startswith('|'):
                if re.search(r'\[\[[^\]]*\|[^\]]*\]\]', line):
                    errors.append(where + ': pipe-containing wiki link in table')
                cells = table_cells(line)
                if expected is None:
                    expected = len(cells)
                elif len(cells) != expected:
                    errors.append(where + f': table columns {len(cells)} != {expected}')
            else:
                expected = None
            for target in links(line):
                parsed = urlsplit(target)
                if parsed.scheme or parsed.netloc:
                    if parsed.netloc != 'github.com' or not parsed.path.startswith('/Mainkill1/xemu/wiki'):
                        continue
                    slug = parsed.path.removeprefix('/Mainkill1/xemu/wiki').strip('/') or 'Home'
                else:
                    slug = parsed.path or name
                    if slug.startswith('../'):
                        # GitHub wiki links occasionally spell ../wiki/Page.
                        if slug.startswith('../wiki/'):
                            slug = slug[len('../wiki/'):]
                        else:
                            continue
                slug = unquote(slug).removesuffix('.md').replace(' ', '-')
                canonical = aliases.get(slug.lower())
                if canonical is None:
                    errors.append(where + ': missing wiki page ' + slug)
                elif parsed.fragment and unquote(parsed.fragment).removeprefix('user-content-') not in anchors[canonical]:
                    errors.append(where + ': missing fragment ' + canonical + '#' + parsed.fragment)

    metadata_path = root / '.wiki/current-pages.json'
    if metadata_path.exists():
        meta = json.loads(metadata_path.read_text())
        for name in meta['pages']:
            text = pages.get(name, '')
            if not all(value in text for value in [meta['source_sha'], meta['reviewed']]) or not re.search(r'availability|stable|release', text, re.I):
                errors.append(name + ': missing review metadata (date, source, release availability)')
    record_path = root / '.wiki/current-changes.json'
    if record_path.exists():
        record = json.loads(record_path.read_text())
        ids = set()
        register = pages.get('Current-Change-Register', '')
        for change in record['changes']:
            if change['id'] in ids:
                errors.append('duplicate feature record ' + change['id'])
            ids.add(change['id'])
            for field in ['name', 'problem', 'mechanism', 'source_sha', 'presence', 'availability', 'default', 'apply_behavior', 'platform', 'evidence_type', 'measured_outcome', 'adverse_or_unknown', 'owner', 'reviewed', 'page']:
                if not change.get(field):
                    errors.append(change['id'] + ': missing record field ' + field)
            if change['page'] not in pages:
                errors.append(change['id'] + ': missing feature page ' + change['page'])
            rows = [line for line in register.splitlines() if f"[#{change['pr']} — " in line]
            if len(rows) != 1 or any(change[key] not in rows[0] for key in ['name', 'availability', 'mechanism', 'measured_outcome']):
                errors.append(change['id'] + ': current register differs from feature metadata')
            elif any(change[key] not in rows[0] for key in ['default', 'apply_behavior', 'platform', 'adverse_or_unknown']):
                errors.append(change['id'] + ': register operating/evidence fields differ from metadata')
            if source_repo:
                for path in change['source_paths']:
                    result = subprocess.run(['git', '-C', str(source_repo), 'cat-file', '-e', change['source_sha'] + ':' + path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    if result.returncode:
                        errors.append(change['id'] + ': missing pinned source path ' + path)
        if source_repo:
            for name, text in pages.items():
                for match in re.finditer(r'https://github.com/Mainkill1/xemu/(?:blob|tree)/' + record['source_sha'] + r'/([^\s)#<>]+)', text):
                    path = unquote(match[1])
                    result = subprocess.run(['git', '-C', str(source_repo), 'cat-file', '-e', record['source_sha'] + ':' + path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    if result.returncode:
                        errors.append(name + ': missing pinned source-map path ' + path)
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', nargs='?', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--source', type=Path, help='Local xemu Git repository for pinned path checks')
    args = parser.parse_args()
    errors = check_wiki(args.root, args.source)
    for name in ['current-pages.json', 'current-changes.json']:
        if not (args.root / '.wiki' / name).is_file():
            errors.append('missing required publication manifest .wiki/' + name)
    print(json.dumps({'pages': len(list(args.root.glob('*.md'))), 'errors': errors, 'error_count': len(errors)}, indent=2))
    return bool(errors)


if __name__ == '__main__':
    raise SystemExit(main())
