"""Probe the playback engine, then repeat against the exact two reading modes."""
import shutil

from lxml import etree as x
from playwright.sync_api import sync_playwright

from .assets import ED, read, require
from .motion import TRACES, expand
from .storyboard import ACTORS, CUES, PORTS, heading
from .interaction import ASYNCHRONOUS, EXECUTIONS

# Exercise rendered controls and geometry, not an exported animation API.
# Each frame is selected with reduced motion enabled. Sample the full motion
# separately using both the real clock and the reader's seek control.
WALK = """root => {
  const one=q=>root.querySelector(q), many=q=>[...root.querySelectorAll(q)]
  const pick=one('.jump'), board=one('.flow-chart')
  const positions=()=>many('.actor').map(e=>[e.dataset.name,e.getAttribute('transform')])
  const fixed=JSON.stringify(positions())
  const rows=many('.event-row')
  return [...pick.options].map((option,i)=>{
    pick.value=String(i)
    pick.dispatchEvent(new Event('change'))
    const current=one('.event-row[data-status=current]')
    const line=current.querySelector('path')
    const origin=line.getPointAtLength(0)
    const end=line.getPointAtLength(line.getTotalLength())
    const xs=many('.lifeline').map(e=>e.getPointAtLength(0).x)
    const tip=current.querySelector('.arrowhead')
    const visibleNote=current.querySelector('.action-note')
    const highlight=one('.active-route')
    const nearest=x=>xs.reduce((a,b)=>Math.abs(a-x)<Math.abs(b-x)?a:b)
    return {
      stable:JSON.stringify(positions())===fixed,
      names:positions().map(p=>p[0]),
      titles:many('.actor').map(e=>e.querySelector(':scope > text').textContent),
      headers:many('.participant-name').map(e=>e.textContent).join(' '),
      numbers:[current.querySelector('.step-number').textContent,one('.progress-count').textContent,
               one('.action-title').textContent,option.textContent.split('·')[0].trim()],
      a:one('.sending').dataset.name, b:one('.receiving').dataset.name,
      selected:rows.indexOf(current),
      horizontal:Math.abs(origin.y-end.y)<1e-4 && Math.abs(end.x-origin.x)>50,
      lanes:[xs.indexOf(nearest(origin.x)),xs.indexOf(nearest(end.x))],
      lost:Math.abs(nearest(end.x)-end.x)>16,
      action:[...current.querySelectorAll('.verb')].map(e=>e.textContent).join(' '),
      head:tip.dataset.type, dashed:!!line.getAttribute('stroke-dasharray'),
      fromBar:Math.abs(Math.abs(nearest(origin.x)-origin.x)-8)<1e-4,
      onBar:Math.abs(Math.abs(nearest(end.x)-end.x)-8)<1e-4,
      receiver:visibleNote?.querySelector('.note-action').textContent,
      route:[Number(highlight.dataset.from),Number(highlight.dataset.to)],
      activations:many('.activation').length, lanesShown:many('.participant-name').length,
      past:many('.event-row[data-status=past]').length,
      future:many('.event-row[data-status=future]').length,
      count:many('.context-list li').length,
      latest:one('.last-seen').textContent,
      input:many('.context-list li.carried').length,
      fact:one('.message').textContent,
      phase:board.dataset.phase, result:one('.operation').textContent,
      progress:one('.time').valueAsNumber, end:one('.ctrl-next').disabled,
      resting:many('.data-pulse').every(p=>getComputedStyle(p).visibility==='hidden')
    }
  })
}"""


def exercise(page, expected):
    scenes=page.locator('section.motion')
    require(scenes.count()==len(expected), "Missing sequence")
    for sc in scenes.all():
        key=sc.get_attribute("data-sequence")
        steps=expected[key][1]
        rows=sc.evaluate(WALK)
        require(len(rows)==len(steps),key)
        logical=seen=0
        for i,(row,(a,b,title,packet,change,items)) in enumerate(zip(rows,steps,strict=True)):
            where=f"{key} step {i+1}"
            actors=ACTORS[key]
            origin,target=(PORTS.get(p,p) for p in (a,b))
            require(row["stable"] and row["names"]==actors,where+" · moving actor")
            headings=list(map(heading,actors))
            require(row["titles"]==headings and row["headers"]==" ".join(headings),where+" · actor order")
            position=f"{i+1} / {len(steps)}"
            require(row["numbers"]==[str(i+1),position,f"{i+1} · {title}",position],where+" · step numbering")
            require((row["a"],row["b"])==(origin,target),where+" · wrong participants")
            require(row["horizontal"] and row["lanes"]==[actors.index(origin),actors.index(target)],
                    where+" · reversed or misplaced arrow")
            require(row["lost"]==(CUES[key][i][-1]=="lost"),where+" · interruption")
            kind=CUES[key][i][3] if len(CUES[key][i])==4 else "send"
            tip=kind if kind in ("lost","reply") else (
                "async" if kind=="signal" or i+1 in ASYNCHRONOUS.get(key,[]) else "call")
            require(row["head"]==tip and row["dashed"]==(kind=="reply" or kind=="lost" and key=="lost"),
                    where+" · arrow notation")
            require(row["fromBar"] and row["onBar"]==(kind!="lost"),where+" · execution edges")
            require(row["activations"]==sum(map(len,EXECUTIONS[key])) and row["lanesShown"]>=len(actors),
                    where+" · missing execution or header")
            require(row["route"]==row["lanes"] and row["action"]==CUES[key][i][0],
                    where+" · map or action disagreement")
            if row.get("receiver") is not None:
                require(row["receiver"]==CUES[key][i][1],where+" · wrong note")
            require(row["selected"]==row["past"]==i and row["future"]==len(rows)-i-1,
                    where+" · sequence position")
            require(row["fact"]==packet and row["result"]==CUES[key][i][2],where+" · wrong operation")
            require(row["phase"]=="settled" and row["resting"],where+" · packet left behind")
            require(row["end"]==(i==len(rows)-1) and row["progress"]==(i+1)*1000,where+" · progress")
            logical=(0 if key=="context" and i==len(steps)-1 else logical)+len(items)
            if b=="LLM":
                seen=logical
                require(row["input"]==seen,where+" · missing inference input")
            require(row["count"]==logical,where+" · wrong logical history")
            if seen:
                require(row["latest"]==f"Last model input · {seen} items",where+" · model boundary")
        sc.locator('.ctrl-restart').click()
        require(sc.locator(".jump").input_value()=="0",key)
        if key in ("agent","chain"):
            require(sc.locator('.flow-chart .zone').all_text_contents()[:2]==["PRACTICE COMPUTER","LLM PROVIDER"],
                    key+" · label the organization running the inference service")
            check=sc.locator('.alternative input')
            check.check()
            require("earlier response ID" in sc.locator('.message').text_content(),key)
            total=8 if key=="chain" else 5
            require(sc.locator('.context-list li').filter(has_text="From the earlier response").count()
                    == (4 if key=="chain" else 2),key+" · history recovered by the service")
            require(sc.locator(".context-list li.carried").count()==(4 if key=="chain" else 3),
                    "Reference should resend settings and one new result")
            sc.locator('.ctrl-next').click()
            require(sc.locator('.context-list li.carried').count()==total,key)
            sc.locator('.ctrl-back').click()
            check.uncheck()
            require("The app sends the conversation" in sc.locator('.message').text_content(),key)
            require(sc.locator('.context-list li.carried').count()==total,"Full history missing items")
            sc.locator('.ctrl-restart').click()
    print("PASS ·",len(expected),"sequences ·",sum(len(s[1]) for s in expected.values()),
          "steps · positions, arrows, outcomes, playback and context")


def flights(page):
    page.emulate_media(reduced_motion="no-preference")
    for sc in page.locator("section.motion").all():
        key=sc.get_attribute("data-sequence")
        problem=sc.evaluate("""root=>{
          const input=root.querySelector('.time'), chart=root.querySelector('.flow-chart')
          const one=q=>root.querySelector(q)
          const actors=[...root.querySelectorAll('.actor')]
          const centers=actors.map(n=>n.getAttribute('transform'))
          const seek=t=>{input.value=t;input.dispatchEvent(new Event('input'))}
          const expected=['source','transfer','transfer','transfer','process','settled']
          for(let j=0;j<input.max;j+=1000){
            let prior=-1
            for(const [k,t] of [85,280,350,420,650,905].entries()){
              seek(j+t)
              const carrier=one('.carrier'), current=one('.event-row[data-status=current]')
              if(chart.dataset.phase!==expected[k] || actors.some((n,i)=>n.getAttribute('transform')!==centers[i]))return [j,t,'state']
              const a=actors.indexOf(one('.sending')),b=actors.indexOf(one('.receiving'))
              if(t===85 && Number(one('.sending .processing').getAttribute('opacity'))<=0)return [j,t,'emission']
              if(t>=280&&t<=420) {
                if(getComputedStyle(carrier).visibility!=='visible'||!carrier.textContent)return [j,t,'missing payload']
                const arrow=current.querySelector('path').getBoundingClientRect()
                const dot=one('.order-chart .data-pulse circle').getBoundingClientRect()
                if(Math.abs(dot.y+dot.height/2-arrow.y)>0.5)return [j,t,'pulse off its row']
                // A network link can be vertical or bend. Sample the
                // actual path, then check the simultaneous UML arrow.
                const route=one('.active-route path'),length=route.getTotalLength()
                const p=(t/1000-.16)/.38, along=p*p*(3-2*p)
                const expected=route.getPointAtLength(along*length)
                const pulse=one('.data-stream .data-pulse circle')
                const attrs=['cx','cy'].map(k=>Number(pulse.getAttribute(k)))
                if(Math.hypot(expected.x-attrs[0],expected.y-attrs[1])>.1)return [j,t,'network path']
                const seq=current.querySelector('.message-line'), at=seq.getPointAtLength(along*seq.getTotalLength())
                const seqX=Number(one('.order-chart .data-pulse circle').getAttribute('cx'))
                if(Math.abs(seqX-at.x)>.1 || along<=prior)return [j,t,'travel']
                prior=along
                if(t===350 && Number(carrier.getAttribute('opacity'))<.85)return [j,t,'midpoint']
              } else if(getComputedStyle(carrier).visibility!=='hidden')return [j,t,'lingering payload']
              if(t===650){
                const lit=Number(one('.receiving .processing').getAttribute('opacity'))>0
                const lost=one('.phase').textContent==='INTERRUPTED'
                if(lost===lit)return [j,t,'receiving']
              }
              if(t===905 && !one('.operation').textContent)return [j,t,'outcome']
              if(!current)return [j,t,'missing row']
            }
          }
        }""")
        require(problem is None,f"{key} · {problem}")
    print("PASS · six samples per message · emission, named payload, travel direction, processing, interruption and removal")


def playback(page):
    sc=page.locator('[data-sequence="discover"]')
    sc.locator('.ctrl-restart').click()
    sc.locator('.rate').select_option("2")
    play=sc.locator('.ctrl-play')
    sc.locator('.ctrl-play[aria-label=Pause]').click()
    play.click()
    page.wait_for_function("""document.querySelector('[data-sequence=discover] .jump').value==='1'""",timeout=6000)
    play.click()
    position=sc.locator('.time').input_value()
    page.wait_for_timeout(175)
    require(position==sc.locator('.time').input_value(),"Pause did not freeze the frame")
    sc.locator('.time').press('End')
    require(play.get_attribute('aria-label')=='Replay',"Replay")
    sc.locator('.time').press('ArrowLeft')
    require(sc.locator('.jump').input_value()=='4',"Seek backward")
    sc.locator('.ctrl-next').press("Enter")
    page.emulate_media(reduced_motion="reduce")
    page.wait_for_function("document.querySelector('[data-sequence=discover] .flow-chart').dataset.phase==='settled'")
    require(page.evaluate('document.getAnimations().length===0'),"Reduced motion")
    print("PASS · clock, speed, pause, replay, keyboard, reduced motion")


def run():
    body=x.Element("div")
    for key in TRACES:
        x.SubElement(body,"animation",key=key)
    expand(body)
    markup=x.tostring(body,encoding='unicode',method='html')
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which("chromium"))
        p=browser.new_page(reduced_motion="reduce")
        errors=[]
        p.on("pageerror",lambda e: errors.append(str(e)))
        p.set_content("<style>body{margin:0}*{box-sizing:border-box}"+read(ED/"motion.css")+"</style>"+markup)
        require(p.locator("details[open]").count()==len(TRACES),"No-script transcript")
        p.add_script_tag(content=read(ED/"motion.js"))
        exercise(p,TRACES)
        flights(p)
        playback(p)
        for w in [320,375,500,738,1100]:
            p.set_viewport_size(dict(width=w,height=760))
            require(p.evaluate("document.documentElement.scrollWidth <= innerWidth+1"),str(w))
        require(not errors,str(errors))
        browser.close()


def appearance(page, origin):
    """Use public controls, measured paths and computed colors in both themes."""
    page.goto(origin+'single-file.html')
    first=page.locator('.ctrl-theme').first
    require(page.locator('.sequence[data-theme=light]').count()==13, "Light default")
    page.locator('[data-sequence=chain] .jump').select_option('11')
    for mode in ('light','dark'):
        if mode=='dark':
            first.click()
        require(page.locator(f'.sequence[data-theme={mode}]').count()==13, "Shared theme")
        require(page.locator('[data-sequence=chain] .jump').input_value()=='11', "Theme reset step")
        result=page.evaluate("""()=>{
          const rgb=c=>c.match(/[0-9.]+/g).slice(0,3).map(Number)
          const light=c=>rgb(c).reduce((s,v,i)=>{
            v/=255
            return s+[.2126,.7152,.0722][i]*(v<=.04045?v/12.92:((v+.055)/1.055)**2.4)
          },0)
          const contrast=(a,b)=>{
            const x=light(a)+.05,y=light(b)+.05
            return Math.max(x/y,y/x)
          }
          let edges=0,ratios=[],notes=0
          for(const node of document.querySelectorAll('section.motion')){
            const key=node.dataset.sequence
            const actors=[...node.querySelectorAll('.actor')].map(e=>{
              const m=e.transform.baseVal.getItem(0).matrix
              return [m.e,m.f]
            })
            const connections=[...node.querySelectorAll('.connections [data-link]')]
            const rows=[...node.querySelectorAll('details li')]
            const declared=new Set(rows.map(r=>[r.dataset.from,r.dataset.to].sort().join('-')))
            if(connections.length!==declared.size)return [key,'edge count']
            for(const path of connections){
              const id=path.dataset.link
              if(!declared.delete(id))return [key,'invented edge',id]
              const len=path.getTotalLength(), endpoints=id.split('-').map(Number)
              for(let i=0;i<41;i++){
                const pt=path.getPointAtLength(len*i/40)
                for(const [j,[x,y]] of actors.entries()){
                  if(endpoints.includes(j))continue
                  if(Math.abs(x-pt.x)<55&&Math.abs(pt.y-y)<48)return [key,'crosses actor',id,j]
                }
              }
              edges++
            }
            if(key==='chain'){
              const [host,client,dll,service,search,model]=actors
              if(!(dll[0]===host[0]&&client[0]===host[0]&&dll[1]>client[1]&&client[1]>host[1]&&
                   service[0]===search[0]&&search[1]>service[1]&&service[0]>host[0]&&
                   model[0]>service[0]&&model[1]===service[1]))return [key,'wrong topology']
            }
            const color=(selector,prop)=>getComputedStyle(node.querySelector(selector))[prop]
            for(const selector of ['.ctrl-theme','.ctrl-play','.jump','.rate','.arrangement','.message','.readout']){
              ratios.push(contrast(color(selector,'color'),color(selector,'backgroundColor')))
            }
            const face=color('.order-chart>rect','fill')
            for(const row of node.querySelectorAll('.event-row')){
              const index=Array.from(node.querySelectorAll('.event-row')).indexOf(row)
              const background=getComputedStyle(node.querySelectorAll('.band')[index]).fill
              for(const word of row.querySelectorAll('.verb')){
                ratios.push(contrast(getComputedStyle(word).fill,background))
                const bar=row.querySelector('.message-line'), width=bar.getTotalLength()
                if(!row.querySelector('.arrowhead[data-type=lost]')&&
                   word.getComputedTextLength()>width-5)return [key,index,'label outside activation',word.textContent]
              }
              if(contrast(getComputedStyle(row.querySelector('.message-line')).stroke,background)<3)
                return [key,'arrow contrast',index]
              if(row.querySelector('.action-note'))notes++
            }
            if(contrast(color('.lifeline','stroke'),face)<3)return [key,'lifeline contrast']
          }
          return [true,edges,Math.min(...ratios),notes]
        }""")
        require(result[0] is True and result[2]>=4.5,mode+" · "+str(result))
        print(f"PASS · {mode} · {result[1]} graph connections · {result[3]} action notes · "
              f"lowest sampled text contrast {result[2]:.2f} to 1")
    page.reload()
    require(page.locator('.sequence[data-theme=dark]').count()==13,"Theme lost on reload")
    page.goto(origin+'introduction.html')
    require(page.locator('.sequence[data-theme=dark]').count()==3,"Dark preference lost")
    page.locator('[data-sequence=chain] .ctrl-expand').click()
    expanded=page.locator('dialog[open] .sequence')
    require(expanded.get_attribute('data-theme')=='dark',"Expanded theme")
    expanded.locator('.ctrl-theme').click()
    require(page.locator('.sequence[data-theme=light]').count()==3,"Light theme in dialog")
    page.keyboard.press('Escape')
    for key,first_dll in [('chain',18),('agent',14)]:
        scene=page.locator('[data-sequence='+key+']')
        for step in (first_dll-1,first_dll,first_dll+2,first_dll-2):
            scene.locator('.jump').select_option(str(step-1))
            require(('Both signatures' in scene.locator('.role-note').text_content())==(step>=first_dll),
                    'Evidence changed before or after actual inference')
    print("PASS · appearance across chapters, reload and dialog · evidence at model delivery")


def layouts(page, origin):
    page.goto(origin+"introduction.html")
    focus=page.locator('[data-sequence=chain]')
    selected=focus.locator('.arrangement')
    selected.select_option('split')
    require(page.locator('.sequence[data-layout=split]').count()==3,"Not applied to sibling diagrams")
    page.locator('a[href^="json-rpc.html"]').last.click()
    page.wait_for_url('**/json-rpc.html*')
    page.reload()
    page.locator('.jump').select_option('3')
    page.locator('.rate').select_option('2')
    page.locator('a[href^="mcp.html"]').last.click()
    page.wait_for_url('**/mcp.html*')
    require(page.locator('.sequence[data-preference=split]').count()==2,"Preference lost between pages")
    page.locator('.arrangement').first.select_option('auto')
    page.go_back()
    page.wait_for_url('**/json-rpc.html*')
    page.wait_for_function("document.querySelector('.arrangement').value==='auto'",timeout=3500)
    require(page.locator('.sequence').first.get_attribute('data-preference')=='auto','Back restored an obsolete layout')
    page.locator('.arrangement').first.select_option('split')
    current=int(page.locator('.flow-chart').get_attribute('data-step'))
    require(int(page.locator('.jump').input_value())==current-1 and
            int(page.locator('.time').input_value())==1000*current,
            "Restored controls do not match the visible step")
    print("PASS · layout, slider and visible step agree after chapter navigation, reload and Back")
    page.goto(origin+'single-file.html')
    require(page.locator('.sequence[data-preference=split]').count()==13,"Standalone lost preference")
    selected.select_option('stack')
    page.reload()
    require(page.locator('.sequence[data-layout=stack]').count()==13,"Manual stack did not survive reload")
    selected.select_option('auto')
    page.goto(origin+'introduction.html')
    page.emulate_media(reduced_motion="no-preference")
    for sc in page.locator("section.motion").all():
        require(sc.locator('.context-list strong').text_content()=="Logical context · 1 item","Singular item")
        sc.locator('.arrangement').select_option('stack')
        sc.locator('.time').evaluate("e=>{e.value=6350;e.dispatchEvent(new Event('input'))}")
        for mode in ('split','stack'):
            sc.locator('.arrangement').select_option(mode)
            page.evaluate("()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(ok)))")
            offset=sc.evaluate("""r=>{
                const path=r.querySelector('.event-row[data-status=current] path').getBoundingClientRect()
                const dot=r.querySelector('.order-chart .data-pulse circle').getBoundingClientRect()
                return Math.abs(path.y-dot.y-dot.height/2)
            }""")
            require(offset<0.5 and sc.locator('.time').input_value()=='6350',"Paused pulse after reflow")
    print("PASS · paused transfers stay on the selected row when switching layouts")
    page.emulate_media(reduced_motion="reduce")
    selected.select_option('auto')
    focus.locator('.jump').select_option('13')
    stage=focus.locator('.sequence')
    count=0
    for w,h in [(320,640),(390,844),(667,375),(844,390),(1024,768),(1280,920),(1920,1080)]:
        page.set_viewport_size(dict(width=w,height=h))
        for mode in ('auto','stack','split'):
            selected.select_option(mode)
            for expanded in (False,True):
                if expanded:
                    focus.locator('.ctrl-expand').click()
                page.evaluate('() => new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(ok)))')
                result=stage.evaluate("""el=>{
                  const box=e=>e.getBoundingClientRect()
                  const charts=[...el.querySelectorAll('.flow-chart,.order-chart')]
                  const c=el.querySelector('.transport-controls')
                  const visible=[...el.querySelectorAll('button,select')].every(e=>
                    box(e).width>=30 && box(e).height>=40 && box(e).right<=box(c).right+1)
                  return [el.dataset.layout,document.documentElement.scrollWidth<=innerWidth+1,
                    charts.every(e=>box(e).height>=36&&box(e).width>0),visible,
                    el.querySelector('.jump').value,el.querySelectorAll('.actor').length]
                }""")
                require(result[1:]==[True,True,True,'13',6],f"Layout {w} {mode} {expanded} {result}")
                if mode!='auto':
                    require(result[0]==mode,"Lost explicit choice")
                elif w<=390 or (expanded and w>=667):
                    require(result[0]==('stack' if w<=390 else 'split'),"Auto layout at "+str(w))
                count+=1
                if expanded:
                    page.keyboard.press("Escape")
                    focus.locator('.stage-slot .sequence').wait_for()
    selected.select_option("auto")
    focus.locator('.ctrl-expand').click()
    page.set_viewport_size(dict(width=390,height=844))
    focus.locator('dialog .sequence[data-layout=stack]').wait_for()
    page.set_viewport_size(dict(width=844,height=390))
    focus.locator('dialog .sequence[data-layout=split]').wait_for()
    focus.locator('.ctrl-zoom').click()
    require(focus.locator('.board-view').evaluate('e=>e.scrollWidth>e.clientWidth'),"No local pan")
    focus.locator('.ctrl-zoom').click()
    require(focus.locator('.jump').input_value()=='13',"Position lost on rotation")
    focus.locator('.ctrl-expand').click()
    focus.locator('.stage-slot .sequence').wait_for()
    page.goto(origin+'mcp.html')
    two=page.locator('[data-sequence=discover]')
    two.locator('.event-row').nth(3).locator('.hit').click()
    require(two.locator('.jump').input_value()=='3',"Arrow selection")
    require(two.locator('.actor').evaluate_all("a=>a[0].getBoundingClientRect().x < a[1].getBoundingClientRect().x"),
            "Reply reversed actors")
    print("PASS ·",count,"layouts · auto, manual, expanded, rotation, local pan, arrow selection and persistence")


def integrated(candidate):
    """Exercise exact embedded assets with every other request blocked."""
    from .verify import verify
    site=candidate/"site"
    docs=verify(site,candidate/"reading-copy.zip")
    pages={name:d.xpath('//section[@class="motion"]/@data-sequence') for name,d in docs.items()}
    pages["single-file.html"]=list(TRACES)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which("chromium"))
        problems=[]
        origin="https://animations.test/"
        def serve(route):
            name=route.request.url.removeprefix(origin).split('?')[0]
            if name in pages and route.request.url.startswith(origin):
                route.fulfill(path=site/name)
            else:
                problems.append("Unexpected request "+name)
                route.abort()
        for enabled in (False,True):
            ctx=browser.new_context(java_script_enabled=enabled,reduced_motion="reduce",
                                    viewport=dict(width=1080,height=920))
            page=ctx.new_page()
            page.on("pageerror",lambda e: problems.append(str(e)))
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
                require(page.evaluate('document.getAnimations().length===0'),"Reduced motion")
                page.evaluate('window.dispatchEvent(new Event("beforeprint"))')
                require(page.locator("section.motion>details[open]").count()==len(keys),"Print transcript")
                page.evaluate('window.dispatchEvent(new Event("afterprint"))')
                require(not page.locator("section.motion>details[open]").count(),"Print state was lost")
            if enabled:
                appearance(page,origin)
                layouts(page,origin)
            ctx.close()
        # A cookie/storage policy must leave playback and navigation usable.
        ctx=browser.new_context(reduced_motion="reduce",has_touch=True,is_mobile=True,viewport=dict(width=390,height=844))
        ctx.route("**/*",serve)
        ctx.add_init_script("Object.defineProperty(window,'localStorage',{get(){throw new Error('storage disabled')}})")
        page=ctx.new_page()
        page.on("pageerror",lambda e:problems.append(str(e)))
        page.goto(origin+'introduction.html')
        page.locator('.arrangement').first.select_option('stack')
        page.locator('.ctrl-theme').first.tap()
        page.locator('.ctrl-next').first.tap()
        require(page.locator('.jump').first.input_value()=='1',"Touch step failed")
        page.locator('a[href^="json-rpc.html"]').first.tap()
        page.wait_for_url('**/json-rpc.html*')
        require(page.locator('.arrangement').first.input_value()=='stack',"Offline choice lost")
        require('diagramLayout=stack' in page.url,"Missing storage fallback")
        require('diagramTheme=dark' in page.url and page.locator('.sequence[data-theme=dark]').count()==1,
                "Missing theme fallback")
        ctx.close()
        browser.close()
        require(not problems,str(problems[:5]))
        print("PASS · both readers · static transcripts, print, offline storage fallback, touch and no external assets")


if __name__=="__main__":
    import argparse
    from pathlib import Path
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("candidate",nargs="?",type=Path)
    opt=cli.parse_args()
    run()
    if opt.candidate:
        integrated(opt.candidate)
