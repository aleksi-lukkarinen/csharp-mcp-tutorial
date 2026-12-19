"""Check responsive layouts directly from the ZIP with Playwright and local Chromium."""
from pathlib import Path
import shutil
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile

from lxml import html
from playwright.sync_api import sync_playwright


BOOK = Path(__file__).with_name('reading-copy.zip')
SUBFOLDER = '/Training%20materials/C%23%20%26%20MCP/%C3%84%C3%A4/'
ORIGIN = 'https://reader.test'+SUBFOLDER
SIZES = [(280,650), (320,480), (360,720), (375,804), (568,320), (640,320),
         (734,355), (853,320), (915,377), (1024,600), (1180,770), (1440,900),
         (1920,1080), (2560,1080), (3440,1440), (1920,475), (1280,325), (2560,560)]
ARRANGEMENTS = ('auto', 'stack', 'split')


def check(success, detail):
    if not success:
        raise ValueError(detail)


def navigate(page, chapters, mode, blocked, theme):
    page.goto(ORIGIN+'introduction.html')
    page.locator('.arrangement').first.select_option(mode)
    if page.locator('.sequence').first.get_attribute('data-theme')!=theme:
        page.locator('.ctrl-theme').first.click()
    count = 0
    for name in chapters:
        page.locator('a[href^="index.html#contents"]').first.click()
        page.wait_for_url('**/index.html*')
        check(urlsplit(page.url).fragment == 'contents', 'Lost bookmark')
        page.locator(f'a[href="{name}"]:visible').first.click()
        page.wait_for_url('**/'+name+'*')
        choices = page.locator('.arrangement').evaluate_all('a=>a.map(e=>e.value)')
        check(choices == [mode]*len(chapters[name]), (mode, name, choices))
        check(('diagramLayout=' in page.url) == blocked, 'Unexpected navigation URL')
        check(page.locator(f'.sequence[data-preference="{mode}"]').count() == len(choices),
              'Rendered preference disagrees with control')
        check(('diagramTheme=' in page.url) == blocked, 'Unexpected theme URL')
        check(page.locator(f'.sequence[data-theme="{theme}"]').count()==len(choices),
              'Rendered theme disagrees with selection')
        count += len(choices)
    check(count == 13, count)
    print('PASS · all 13 diagrams through Contents ·', mode, theme, '· storage blocked', blocked)


def dimensions(page):
    count = 0
    for name, key in [('introduction', 'chain'), ('mcp', 'discover'), ('tasks', 'tasks')]:
        page.goto(ORIGIN+name+'.html')
        root = page.locator(f'[data-sequence="{key}"]')
        root.locator('.ctrl-expand').click()
        for w, h in SIZES:
            page.set_viewport_size(dict(width=w, height=h))
            for mode in ARRANGEMENTS:
                result = root.evaluate("""async (el,layout)=>{
                    const select=el.querySelector('.arrangement')
                    select.value=layout
                    select.dispatchEvent(new Event('change'))
                    await new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(ok)))
                    const dim=s=>Math.floor(el.querySelector(s).getBoundingClientRect().height)
                    const bar=el.querySelector('.console-bar')
                    return [el.querySelector('.sequence').dataset.layout,dim('.flow-chart'),
                            dim('.order-chart'),dim('.readout'),bar.scrollWidth-bar.clientWidth,
                            document.documentElement.scrollWidth-innerWidth]
                }""", mode)
                check((mode=='auto' or result[0]==mode) and min(result[1:4])>=25
                      and result[4]<=3 and result[5]<=2, (key, w, h, mode, result))
                count += 1
        page.keyboard.press('Escape')
    print('PASS ·', page.locator('.sequence').first.get_attribute('data-theme'), count, 'expanded layouts · panel heights, toolbar and page widths')


def destinations(page, files, entries):
    """Test the reader's actual link handler. Construct file URLs as strings only."""
    identifiers = {name: set(html.fromstring(raw.decode()).xpath('//*[@id]/@id'))
                   for name, raw in files.items()}
    folder = 'file:///C:'+SUBFOLDER
    cross = local = untouched = 0
    for name in sorted(files):
        source = name+'?diagramLayout=split&diagramTheme=dark'
        page.goto(ORIGIN+source)
        # Suppress the default visit, including downloads and external sites.
        outcomes = page.evaluate("""base => {
            document.addEventListener('click', e => e.preventDefault(), true)
            return Array.from(document.links, a => {
                const raw = a.getAttribute('href')
                const prior = new URL(raw,base)
                a.dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true}))
                const value = a.getAttribute('href')
                if (!/^[a-z0-9-]+[.]html([?#]|$)/i.test(raw) || a.hasAttribute('download')) {
                    if (value !== raw) throw Error('Changed an unrelated link')
                    return prior.protocol === 'file:' ? [false, prior.href] : null
                }
                const actual = new URL(value,base)
                prior.searchParams.set('diagramLayout','split')
                prior.searchParams.set('diagramTheme','dark')
                if (prior.href !== actual.href) throw Error('Destination changed for '+raw)
                return [true, actual.href]
            })
        }""", folder+source)
        for result in outcomes:
            if result is None:
                untouched += 1
                continue
            linked, url = result
            check(url.startswith(folder), (name, url))
            parsed = urlsplit(url[len(folder):])
            target, anchor = unquote(parsed.path), unquote(parsed.fragment)
            check(target in entries, (name, target))
            if anchor:
                check(anchor in identifiers[target], (name, target, anchor))
            cross += int(linked)
            local += 1
    print('PASS ·', len(files), 'HTML files ·', local, 'local links resolved as Windows file URLs',
          '·', cross, 'chapter links with settings ·', untouched, 'unchanged web or data links')


def main():
    with ZipFile(BOOK) as archive:
        entries = set(archive.namelist())
        files = {f:archive.read(f) for f in archive.namelist() if f.endswith('.html')}
    chapters = {}
    for name, body in sorted(files.items()):
        keys = html.fromstring(body).xpath('//section[@class="motion"]/@data-sequence')
        if keys and name!='single-file.html':
            chapters[name] = keys
    errors = []

    def serve(route):
        url = route.request.url
        name = urlsplit(url).path.removeprefix(SUBFOLDER)
        if url.startswith(ORIGIN) and name in files:
            route.fulfill(body=files[name], content_type='text/html; charset=utf-8')
        else:
            errors.append('Unexpected request')
            route.abort()

    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which('chromium'))
        for blocked in (True, False):
            context = browser.new_context(viewport=dict(width=390, height=844),
                                          reduced_motion='reduce')
            context.route('**/*', serve)
            if blocked:
                context.add_init_script("""Object.defineProperty(window,'localStorage',{
                    get(){throw new Error('storage disabled')}
                })""")
            page = context.new_page()
            page.on('pageerror', lambda e: errors.append(str(e)))
            for mode in ('stack', 'split', 'auto'):
                navigate(page, chapters, mode, blocked,'light' if mode=='split' else 'dark')
            if blocked:
                destinations(page, files, entries)
            else:
                dimensions(page)
                page.locator('.ctrl-theme').first.click()
                dimensions(page)
            context.close()
        browser.close()
    check(not errors, errors[:2])
    print('PASS · no external loads or script errors')


if __name__ == '__main__':
    main()
