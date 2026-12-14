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
            require(len(links) == (8 if (site/"atlas-stdio-v1.zip").exists() else 4),
                    "Missing chapter downloads")
            for link in links:
                name = link.get_attribute("href")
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
        off=browser.new_context(java_script_enabled=False)
        tab=off.new_page()
        if local_origin_only:
            off.route("**/*",serve)
        start=root+"index.html" if local_origin_only else (site/"index.html").as_uri()
        tab.goto(start+"#ch-2")
        tab.locator("#ch-2 a").click()
        require("prerequisites.html" in tab.url,"Broken offline old link")
        tab.get_by_role("link",name="Next · Introduction",exact=True).click()
        require("introduction.html" in tab.url,"Broken offline next")
        for name in sorted(docs):
            tab.goto(root+name if local_origin_only else (site/name).as_uri())
            require(tab.locator("h1").is_visible() and not tab.locator(".reader-settings").is_visible(),
                    "No-script reading failed "+name)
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
