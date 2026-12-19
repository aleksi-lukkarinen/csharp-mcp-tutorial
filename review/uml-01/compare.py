"""Recheck both reading ZIPs and the retained evidence offline. Requires lxml."""
from collections import Counter
import csv
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

from lxml import html

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / 'sequence-01'
AUDIT = HERE.parent / 'four-parts-01'


def check(ok, what):
    if not ok:
        raise ValueError(what)


def digest(value):
    return sha256(value).hexdigest()


def inspect(folder):
    archive = folder / 'reading-copy.zip'
    with ZipFile(archive) as z:
        check(z.testzip() is None, 'Reader ZIP')
        raw = z.read('inventory.json')
        files = json.loads(raw)['files']
        check(raw == (folder / 'inventory.json').read_bytes(), 'Inventory copy')
        check(sorted(z.namelist()) == sorted([*files, 'inventory.json']), 'File list')
        actions, downloads, aliases, links, diagrams, sections = [], {}, {}, [], {}, {}
        for file in sorted(files):
            b = z.read(file)
            check(digest(b) == files[file], file)
            if not file.endswith('.html'):
                downloads[file] = files[file]
                if file.endswith('.zip'):
                    with ZipFile(BytesIO(b)) as nested:
                        check(nested.testzip() is None, file)
                        names = nested.namelist()
                        check(len(set(n.casefold() for n in names)) == len(names), file)
                continue
            if file in ('single-file.html', 'chapters.html'):
                continue
            doc = html.fromstring(b.decode())
            if file == 'index.html':
                aliases = {a.get('id'): a.xpath('./a/@href')[0]
                           for a in doc.xpath('//p[@class="alias"]')}
            for unit in doc.xpath('//h2[@id]'):
                sections[file, unit.get('id')] = unit.text_content()
            for item in doc.xpath('//figure[@data-action]'):
                actions.append((file, item.get('id'), item.get('data-action'),
                                item.get('data-file'), item.xpath('./pre/code')[0].text_content()))
            for motion in doc.xpath('//section[@class="motion"]'):
                diagrams[file, motion.get('data-sequence')] = len(motion.xpath('./details/ol/li'))
            links.extend((file, url) for url in doc.xpath('//@href|//@src') if url.startswith('https://'))
        check(z.read('assembly-inspector-final.zip') ==
              (folder / 'assembly-inspector-final.zip').read_bytes(), 'Final comparison copy')
        return dict(zip_sha256=digest(archive.read_bytes()), inventory_sha256=digest(raw),
                    files=files, actions=actions, downloads=downloads, aliases=aliases,
                    links=links, diagrams=diagrams, sections=sections)


def compare_books(issued, now):
    for field in ('actions', 'downloads', 'aliases', 'links', 'diagrams', 'sections'):
        check(now[field] == issued[field], 'Unexpected change to '+field)
    check(set(now['files']) == set(issued['files']), 'Page set')
    with (AUDIT / 'technical/external-links.csv').open(encoding='utf-8', newline='') as f:
        checked = {row['URL']: int(row['Uses']) for row in csv.DictReader(f) if row['Result']=='OK'}
    check(checked == Counter(url for _, url in now['links']), 'Reference audit')
    for key in ('zip_sha256', 'inventory_sha256'):
        print('Current', key, now[key])
    print('PASS ·', len(now['files'])+1, 'reader files and', len(now['downloads']), 'unchanged companion files')
    print('PASS ·', len(now['actions']), 'listings retain their chapter, anchor, action, target and source text')
    print('PASS ·', len(now['aliases']), 'bookmark destinations and', len(now['sections']), 'section headings')
    print('PASS ·', len(now['links']), 'links to', len(checked), 'distinct URLs match the earlier live audit')
    print('PASS ·', len(now['diagrams']), 'sequences with', sum(now['diagrams'].values()), 'steps')


def evidence(folder, fingerprint):
    editorial = json.loads((folder / 'editorial.json').read_bytes())
    check(editorial['inventory_sha256'] == fingerprint, 'Review fingerprint')
    check(len(editorial['observations']) == 105 and not editorial['unresolved_blockers'],
          'Instructional review')
    previous = None
    for route in ('copy', 'download'):
        run = json.loads((folder / 'runs' / f'direct-{route}.json').read_bytes())
        check(run.pop('inventory_sha256') == fingerprint, 'Run fingerprint')
        check(run.pop('helper') == route and run['shell'] == 'direct', route)
        check(len(run['raw']) == 8 and len(run['projection']) == 7, 'Protocol cases')
        check([case['exit'] for case in run['client']] == [0, 0, 0, 1, 0, 0], 'Client cases')
        check({k: v['exit'] for k, v in run['manual'].items()} ==
              {'true': 0, 'fake': 0, 'error': 2, 'mismatch': 3}, 'Handwritten replies')
        cases = run['chapters']
        check(list(cases) == [str(i) for i in range(8, 28)] + ['capstone'], 'Reading order')
        check(sum(len(rows) for rows in cases.values()) == 218, 'Later cases')
        for chapter, count in (('27', 25), ('capstone', 28)):
            check(any(r['observed'] == f'{count} tests passed' for r in cases[chapter]), chapter)
        check(previous is None or previous == run, 'Helper outcomes')
        previous = run
    return previous


def main():
    issued, now = inspect(OLD), inspect(HERE)
    compare_books(issued, now)
    check(evidence(OLD, issued['inventory_sha256']) == evidence(HERE, now['inventory_sha256']),
          'Reconstruction results')
    print('PASS · both helper routes match the prior direct runs, including 218 later trials each')


if __name__ == '__main__':
    main()
