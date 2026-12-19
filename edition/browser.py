"""Optional Chromium checks. Requires Playwright and a local Chromium executable."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import shutil
from threading import Thread
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright
from .assets import require, read
from .verify import verify


def check_downloads(browser, site):
    # Downloads can bypass intercepted browser routes. Serve only the verified
    # directory, on a private loopback port, for the lifetime of this test.
    handler = partial(SimpleHTTPRequestHandler, directory=str(site))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            page = browser.new_page()
            page.goto(f"http://127.0.0.1:{server.server_port}/index.html")
            links = page.locator("a[download]").all()
            require(len(links) == 4 + len(list(site.glob("*.zip"))) - int((site/"atlas-history.zip").is_file() and not (site/"atlas-stdio-v1.zip").exists()),
                    "Missing chapter downloads")
            for link in links:
                name = link.get_attribute("href")
                page.wait_for_timeout(250)  # Space user gestures below Chromium’s burst limit.
                with page.expect_download() as event:
                    link.click()
                download = event.value
                require(download.suggested_filename == name and not download.failure()
                        and download.path().read_bytes() == (site/name).read_bytes(),
                        "Download differs from reading copy: " + name)
            page.close()
            print(f"PASS · {len(links)} browser downloads from loopback")
        finally:
            server.shutdown()
            thread.join()


def check_isolated(browser, site, docs):
    # Open the optional continuous reader on its own. Recreate that exact
    # condition. Every other request, including a request for CSS or a script, fails.
    from .offline import target
    root = "https://isolated.test/single-file.html"
    for enabled in (False, True):
        blocked = []
        ctx = browser.new_context(java_script_enabled=enabled, viewport={"width":360,"height":800})
        def only(route):
            if route.request.url.split("#")[0] == root:
                route.fulfill(path=site/"single-file.html")
            else:
                blocked.append(route.request.resource_type)
                route.abort()
        ctx.route("**/*", only)
        tab = ctx.new_page()
        tab.goto(root)
        require(tab.evaluate("getComputedStyle(document.body).backgroundColor")=="rgb(255, 254, 250)",
                "Standalone style failed")
        require(not tab.locator(".alias").first.is_visible(),"Legacy bookmarks obscure the book")
        require(tab.locator("#reader-text-size").is_visible()==enabled, "Script availability")
        for name in sorted(set(docs)-{"index.html"}):
            ref = "#" + target(name)
            tab.locator(f'#contents a[href="{ref}"]').click()
            tab.wait_for_url(root + ref)
            require(tab.locator(ref + ' > h1').inner_text()==docs[name].xpath("//h1")[0].text_content(),
                    "Wrong chapter loaded "+name)
            tab.locator(ref+' footer a[href="#contents"]').click()
            tab.wait_for_url(root+"#contents")
        require(not blocked,"Unexpected requests in isolated file")
        if enabled:
            tab.select_option("#reader-text-size","300")
            require(tab.evaluate("document.documentElement.scrollWidth <= innerWidth+1"), "Single-file overflow")
            tab.select_option("#reader-text-size","100")
            tab.locator("details").evaluate_all("ds=>ds.forEach(d=>d.open=true)")
            # Test the payload delivered by every Copy button, including code hidden in answers.
            count = tab.evaluate("""async () => {
                let sent = null
                Object.defineProperty(navigator, 'clipboard', {configurable: true,
                    value: {writeText: async text => {sent = text}}})
                const blocks = document.querySelectorAll('figure[data-action]')
                for (const block of blocks) {
                    const button = block.querySelector('button')
                    sent = null
                    button.click()
                    await Promise.resolve()
                    if (button.hidden || sent !== block.querySelector('pre code').textContent)
                        throw new Error('Bad clipboard text from ' + block.id)
                }
                return blocks.length
            }""")
            require(count==sum(len(d.xpath('//figure[@data-action]')) for d in docs.values()),
                    "Missing controls in the self-contained reader")
            print("PASS ·",count,"exact Copy payloads")
            tab.evaluate("Object.defineProperty(navigator,'clipboard',{value:undefined})")
            tab.locator("#unit-first-server--helper button").click()
            selection=tab.locator("#unit-first-server--helper textarea").evaluate(
                "e=>e.value.substring(e.selectionStart,e.selectionEnd)")
            require(selection==read(site/"AssemblyMetadata.cs"),"Manual Copy lost the last newline")
            for link in tab.locator('#book a[download]').all():
                print("Embedded download", link.get_attribute("download"),flush=True)
                tab.wait_for_timeout(250)
                with tab.expect_download(timeout=6000) as event:
                    link.click()
                download=event.value
                name=link.get_attribute('download')
                require(download.suggested_filename==name and download.path().read_bytes()==(site/name).read_bytes(),
                        "Embedded download mismatch "+name)
        ctx.close()
        print("PASS · isolated HTML with scripts", "on" if enabled else "off", "· all chapter and remedy links")


def check_chapter_pages(tab, root, docs, scripts):
    """Follow the default reading path and check the URL after every click."""
    home = root + "index.html"
    tab.goto(home)
    require(tab.locator("article, figure").count() == 0, "Lesson on the landing page")
    require(tab.locator(".alias:visible").count() == 0, "Bookmarks obscure contents")
    names = docs["index.html"].xpath('//*[@id="contents"]//a/@href')
    for name in names:
        tab.locator(f'#contents a[href="{name}"]').click()
        tab.wait_for_url(root + name)
        require(tab.locator("article > h1").inner_text() == docs[name].findtext(".//h1"),
                "Wrong chapter " + name)
        tab.locator('footer a[href="index.html#contents"]').click()
        tab.wait_for_url(home + "#contents")

    chapters = docs["index.html"].xpath('//*[@id="contents"]/ol[@class="course"]//a/@href')
    tab.locator(f'#contents a[href="{chapters[0]}"]').click()
    for label, sequence in (("Next", chapters[1:]), ("Previous", chapters[-2::-1])):
        for name in sequence:
            tab.locator("footer a").filter(has_text=label + " ·").click()
            tab.wait_for_url(root + name)

    tab.locator("header a").filter(has_text="Book contents").click()
    tab.wait_for_url(home + "#contents")
    tab.locator('.cover a[href="single-file.html"]').click()
    tab.wait_for_url(root + "single-file.html")
    require(tab.locator("article").count() == len(names), "Incomplete optional reader")

    for start, destination in (("index.html#unit-first-server--helper", "first-server.html#helper"),
                               ("chapters.html#ch-1", "introduction.html")):
        tab.goto(root + start)
        if not scripts:
            tab.locator(".alias:target a").click()
        tab.wait_for_url(root + destination, timeout=6000)
    print(f"PASS · {len(names)} separate pages and returns, {len(chapters)-1} Next and Previous pairs, "
          f"optional reader and old bookmarks · scripts {scripts}")


def main(candidate, exe, local_origin_only=False):
    site=(candidate/"site").resolve()
    docs=verify(site,candidate/"reading-copy.zip")
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=exe)
        ctx=browser.new_context()
        # Fulfil the fake origin locally. No HTTP traffic is sent.
        def serve(route):
            uri=urlsplit(route.request.url)
            name=uri.path[1:]
            if uri.netloc!="textbook.test" or name not in {x.name for x in site.iterdir()}:
                route.abort()
                return
            route.fulfill(path=site/name)
        ctx.route("**/*",serve)
        tab=ctx.new_page()
        root="https://textbook.test/"
        tab.goto(root+"index.html")
        require(tab.locator("#reader-text-size").input_value()=="100", "Initial size")
        pinch=tab.locator("#reader-pinch-text")
        require(not pinch.is_checked(), "Pinch must start off")
        pinch.focus()
        tab.keyboard.press("Space")
        tab.reload()
        require(pinch.is_checked(), "Keyboard or saved switch failed")
        pinch.uncheck()
        count=0
        for width in (360,1280):
            tab.set_viewport_size({"width":width,"height":800})
            for name in sorted(docs):
                tab.goto(root+name)
                for scale in ("75","100","300"):
                    tab.select_option("#reader-text-size",scale)
                    tab.evaluate("() => new Promise(resolve => requestAnimationFrame(resolve))")
                    measured=tab.evaluate("document.documentElement.scrollWidth")
                    require(measured<=width+1,f"Overflow {name} at {width}, {scale}%: {measured}")
                    require(tab.locator("pre, .table").evaluate_all("""els => els.every(e =>
                        !e.clientWidth || e.scrollWidth <= e.clientWidth ||
                        (['auto','scroll'].includes(getComputedStyle(e).overflowX)
                          && e.tabIndex >= 0))"""), "Unreachable content in "+name)
                    count+=1
        tab.goto(root+"index.html")
        tab.select_option("#reader-text-size","125")
        tab.locator('#contents a[href="first-server.html"]').click()
        require(tab.locator("#reader-text-size").input_value()=="125","Lost preference on same origin")
        tab.select_option("#reader-text-size","100")
        tab.locator("summary").filter(has_text="complete metadata reader").first.click()
        # Observe what the button passes to the clipboard API; no OS clipboard access.
        tab.evaluate("Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>{window.copied=t}}})")
        tab.locator("#helper button").click()
        require(tab.evaluate("window.copied")==read(site/"AssemblyMetadata.cs"),"Wrong copy payload")
        tab.go_back()
        require(tab.url==root+"index.html","Back did not return to contents")
        for name in ("handwritten-requests.html", "handwritten-replies.html"):
            tab.goto(root+name)
            tab.evaluate("Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>{window.copied=t}}})")
            tab.locator("details").evaluate_all("ds=>ds.forEach(d=>d.open=true)")
            for block in tab.locator('figure[data-action="send"],figure[data-action="answer"]').all():
                block.locator("button").click()
                copied = tab.evaluate("window.copied")
                require(copied == block.locator("code").text_content() and len(copied.splitlines()) == 1
                        and not copied.endswith("\n"), "Clipboard did not receive a single input line")
        tab.goto(root+"index.html#ch-1")
        tab.wait_for_url("**/introduction.html",timeout=6000)
        check_chapter_pages(tab, root, docs, True)
        tab.emulate_media(media="print")
        require(not tab.locator("#reader-text-size").is_visible(),"Reader controls visible in print")
        for name in sorted(docs):
            tab.goto(root+name)
            require(tab.pdf(format="A4").startswith(b"%PDF-"),"Print failed "+name)
        ctx.close()
        denied=browser.new_context()
        denied.route("**/*",serve)
        denied.add_init_script("""Object.defineProperty(window, 'localStorage',
            {get(){throw new DOMException('Storage unavailable', 'SecurityError')}})""")
        tab=denied.new_page()
        tab.goto(root+"introduction.html")
        tab.select_option("#reader-text-size","150")
        require(tab.evaluate("getComputedStyle(document.documentElement).fontSize")=="24px",
                "Controls failed without storage")
        denied.close()
        check_downloads(browser, site)
        check_isolated(browser, site, docs)
        off=browser.new_context(java_script_enabled=False)
        tab=off.new_page()
        if local_origin_only:
            off.route("**/*",serve)
        start=root+"index.html" if local_origin_only else (site/"index.html").as_uri()
        tab.goto(start+"#ch-2")
        tab.locator("#ch-2 a").click()
        require("prerequisites.html" in tab.url,"Broken offline old link")
        tab.get_by_role("link",name="Next · Companion Materials and Conventions",exact=True).click()
        require("companions.html" in tab.url,"Missing companion materials")
        tab.get_by_role("link",name="Next · Introduction",exact=True).click()
        require("introduction.html" in tab.url,"Broken offline next")
        for name in sorted(docs):
            tab.goto(root+name if local_origin_only else (site/name).as_uri())
            require(tab.locator("h1").is_visible() and not tab.locator(".reader-settings").is_visible(),
                    "No-script reading failed "+name)
        check_chapter_pages(tab, root if local_origin_only else site.as_uri()+"/", docs, False)
        off.close()
        browser.close()
    navigation="local origin only (file URLs untested)" if local_origin_only else "file URLs"
    print(f"PASS · {count} layouts, keyboard, storage, copy payload, Back, aliases, print, no JS via {navigation}")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("candidate",type=Path)
    cli.add_argument("--chromium",default=shutil.which("chromium"))
    cli.add_argument("--local-origin-only",action="store_true",
                     help="Exercise no-script navigation on the intercepted origin when file URLs are blocked")
    args=cli.parse_args()
    main(args.candidate,args.chromium,args.local_origin_only)
