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


if __name__=="__main__":
    run()
