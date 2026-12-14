"""Optional Chromium checks. Requires Playwright and a local Chromium executable."""
import argparse
from pathlib import Path
import shutil
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright
from .assets import require, read
from .verify import verify


def main(candidate, exe):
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
        require(tab.evaluate("window.copied")+"\n"==read(site/"AssemblyMetadata.cs"),"Wrong copy payload")
        tab.go_back()
        tab.goto(root+"index.html#ch-1")
        tab.wait_for_url("**/introduction.html",timeout=6000)
        tab.emulate_media(media="print")
        require(not tab.locator("#reader-text-size").is_visible(),"Reader controls visible in print")
        ctx.close()
        off=browser.new_context(java_script_enabled=False)
        tab=off.new_page()
        tab.goto((site/"index.html").as_uri()+"#ch-2")
        tab.locator("#ch-2 a").click()
        require("prerequisites.html" in tab.url,"Broken offline old link")
        tab.get_by_role("link",name="Next · Introduction",exact=True).click()
        require("introduction.html" in tab.url,"Broken offline next")
        off.close()
        browser.close()
    print(f"PASS · {count} layouts, preference, copy payload, aliases, offline navigation and print controls")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("candidate",type=Path)
    cli.add_argument("--chromium",default=shutil.which("chromium"))
    args=cli.parse_args()
    main(args.candidate,args.chromium)
