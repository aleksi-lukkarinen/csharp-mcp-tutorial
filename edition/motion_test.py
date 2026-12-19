"""Render a probe for every trace, then exercise the shared controls in Chromium."""
from lxml import etree as x
from playwright.sync_api import sync_playwright
from .assets import ED, read, require
from .motion import TRACES, expand
import shutil


def exercise(page, expected):
    scenes=page.locator('section.motion')
    require(scenes.count()==len(expected), "Missing sequence")
    for sc in scenes.all():
        key=sc.get_attribute("data-sequence")
        steps=expected[key][1]
        choice=sc.locator('.sequence > select')
        require(choice.locator('option').count()==len(steps),key)
        for i,event in enumerate(steps):
            choice.select_option(str(i))
            require(sc.locator('.scene-status samp').text_content()==event[3],key)
            require(sc.locator('.scene-route > span').all_text_contents()==[event[0],"",event[1]],key)
        require(sc.locator('button').nth(2).is_disabled(),key)
        sc.get_by_text("Restart",exact=True).click()
        require(choice.input_value()=="0",key)
        if key in ("agent","chain"):
            check=sc.locator('.alternative input')
            check.check()
            require("R1" in sc.locator('.scene-status samp').text_content(),key)
            sc.get_by_text("Next",exact=True).click()
            require(sc.locator('.context-list li').count()==(8 if key=="chain" else 5),key)
            sc.get_by_text("Back",exact=True).click()
            check.uncheck()
            require("Selected history" in sc.locator('.scene-status samp').text_content(),key)
        sc.get_by_text("Restart",exact=True).click()
    print("PASS ·",len(expected),"animations ·",sum(len(s[1]) for s in expected.values()),"steps")


def run():
    body=x.Element("div")
    for key in TRACES:
        x.SubElement(body,"animation",key=key)
    expand(body)
    markup=x.tostring(body,encoding='unicode',method='html')
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which("chromium"))
        p=browser.new_page()
        errors=[]
        p.on("pageerror",lambda e: errors.append(str(e)))
        p.set_content("<style>"+read(ED/"motion.css")+"</style>"+markup)
        require(p.locator("details[open]").count()==len(TRACES),"No-script transcript")
        p.add_script_tag(content=read(ED/"motion.js"))
        exercise(p,TRACES)
        p.locator('.transport-controls select').first.select_option("2")
        p.locator('button').first.click()
        p.wait_for_function('document.querySelector(".sequence>select").value==="1"',timeout=5000)
        p.locator('button').first.click()
        require(p.locator('button').first.inner_text()=="Play","Pause")
        p.emulate_media(reduced_motion="reduce")
        p.locator('.transport-controls button').nth(2).press("Enter")
        require(p.evaluate('document.getAnimations().length===0'),"Reduced motion")
        for w in [320,375,500,738,1100]:
            p.set_viewport_size(dict(width=w,height=760))
            require(p.evaluate("document.documentElement.scrollWidth <= innerWidth+1"),str(w))
        require(not errors,str(errors))
        browser.close()


def integrated(candidate):
    """Exercise exact, embedded reader assets with every other request blocked."""
    from .verify import verify
    site = candidate/"site"
    docs = verify(site,candidate/"reading-copy.zip")
    pages = {name:doc.xpath('//section[@class="motion"]/@data-sequence') for name,doc in docs.items()}
    pages["single-file.html"] = list(TRACES)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
        problems = []
        for enabled in (False,True):
            ctx = browser.new_context(java_script_enabled=enabled,reduced_motion="reduce",
                                      viewport=dict(width=1080,height=920))
            page = ctx.new_page()
            page.on("pageerror",lambda e: problems.append(str(e)))
            origin="https://animations.test/"
            def serve(route):
                url=route.request.url
                name = url.removeprefix(origin)
                if url.startswith(origin) and name in pages and pages[name]:
                    route.fulfill(path=site/name)
                else:
                    problems.append("Unexpected request "+url)
                    route.abort()
            ctx.route("**/*",serve)
            for name,keys in pages.items():
                if not keys:
                    continue
                page.goto(origin+name)
                expected={k:TRACES[k] for k in keys}
                root=page.locator("section.motion")
                require(root.count()==len(expected), "Wrong placement "+name)
                if not enabled:
                    require(page.locator("section.motion>details[open] li").count()==
                            sum(len(t[1]) for t in expected.values()),"Missing fallback "+name)
                    continue
                exercise(page,expected)
                for key in ("agent","chain"):
                    if key not in keys:
                        continue
                    scene=page.locator(f'[data-sequence="{key}"]')
                    select=scene.locator(".sequence > select")
                    slot=0
                    for i,(_,dest,_,_,_,_) in enumerate(TRACES[key][1]):
                        select.select_option(str(i))
                        if dest=="Model":
                            slot=scene.locator(".context-list li.carried").count()
                        sender=scene.locator(".sending text").text_content()
                        receiver=scene.locator(".receiving text").text_content()
                        require((sender,receiver)==TRACES[key][1][i][:2], "Incorrect active pair")
                        require(scene.locator('.participants rect[fill="#14665d"]').count()==slot,
                                "Input changed before the model received it")
                    response=scene.locator(".alternative input")
                    response.check()
                    require(scene.locator(".context-list li.carried").count()==(4 if key=="chain" else 3),
                            "Reference should resend settings and one new result")
                    response.uncheck()
                    require(scene.locator(".context-list li.carried").count()==(8 if key=="chain" else 5),
                            "Full history missing items")
                    require(scene.locator(".participants").is_visible(),"Missing actor overview")
                    for width in (320,375):
                        page.set_viewport_size(dict(width=width,height=820))
                        require(not scene.locator(".participants").is_visible(),"Narrow view")
                        require(scene.locator(".scene-route").is_visible(),"No small screen route")
                        require(page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"),
                                "Narrow view overflow")
                    page.set_viewport_size(dict(width=1080,height=920))
                require(page.evaluate('document.getAnimations().length===0'),"Reduced motion")
                page.evaluate('window.dispatchEvent(new Event("beforeprint"))')
                require(page.locator("section.motion>details[open]").count()==len(keys),"Print transcript")
                page.evaluate('window.dispatchEvent(new Event("afterprint"))')
                require(not page.locator("section.motion>details[open]").count(),"Print state was lost")
            ctx.close()
        browser.close()
        require(not problems,str(problems))
        print("PASS · both readers · static transcripts, desktop participants, phone reflow, "
              "reduced motion, continuation payloads, print state and no external assets")


if __name__=="__main__":
    import argparse
    from pathlib import Path
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("candidate",nargs="?",type=Path)
    opt=cli.parse_args()
    run()
    if opt.candidate:
        integrated(opt.candidate)
