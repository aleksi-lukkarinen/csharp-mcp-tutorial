"""Read the two counters, colored blocks and history from the final ZIP in Chromium."""
from pathlib import Path
import shutil
from urllib.parse import urlsplit
from zipfile import ZipFile

from playwright.sync_api import sync_playwright


BOOK = Path(__file__).with_name('reading-copy.zip')
ORIGIN = 'https://reader.test/'
# Pairs after each step settles, including the final shortening of the first example.
EXPECTED = {
    'context': [(1,0), (3,0), (4,0), (4,4), (5,4), (6,4), (6,6), (2,6)],
    'agent': [(1,0)]*3 + [(2,0), (3,0), (3,3)] + [(4,3)]*5 + [(5,3)]*2 + [(5,5)] + [(6,5)]*2,
    'chain': [(1,0)]*3 + [(2,0), (4,0), (4,4)] + [(5,4)]*2 + [(6,4), (6,6)] +
             [(7,6)]*5 + [(8,6)]*2 + [(8,8)] + [(9,8)]*2
}


def check_meters(page):
    for key, pairs in EXPECTED.items():
        scene = page.locator(f'[data-sequence="{key}"]')
        actual = scene.evaluate("""root => {
            const select = root.querySelector('.jump')
            return Array.from(select.options, option => {
                select.value = option.value
                select.dispatchEvent(new Event('change'))
                const meters = Array.from(root.querySelectorAll('.counts > g'), group => {
                    const blocks = Array.from(group.querySelectorAll('rect'))
                    const lit = blocks.filter(b=>b.getAttribute('fill') !== 'var(--d-meter)')
                    return [group.querySelector('text').textContent,lit.length,blocks.length]
                })
                return [meters,root.querySelectorAll('.context-list li').length]
            })
        }""")
        peak = max(a for a,_ in pairs)
        for i, (found,(history,last)) in enumerate(zip(actual,pairs,strict=True), 1):
            wanted = [[[f'Logical context  {history}',history,peak],
                       [f'Last model input  {last}',last,peak]],history]
            if found != wanted:
                raise ValueError((key,i,found,wanted))


def main():
    with ZipFile(BOOK) as archive:
        files = {f:archive.read(f) for f in ('introduction.html','single-file.html')}
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which('chromium'))
        page = browser.new_page(reduced_motion='reduce')
        def serve(route):
            url = route.request.url
            name = urlsplit(url).path.lstrip('/')
            if url.startswith(ORIGIN) and name in files:
                route.fulfill(body=files[name],content_type='text/html; charset=utf-8')
            else:
                route.abort()
        page.route('**/*', serve)
        for name in files:
            page.goto(ORIGIN+name)
            for _ in range(2):
                check_meters(page)
                theme = page.locator('.sequence').first.get_attribute('data-theme')
                print('PASS ·',name,theme,'· 44 steps · two counter values, lit blocks, scale and history')
                page.locator('.ctrl-theme').first.click()
        browser.close()


if __name__ == '__main__':
    main()
