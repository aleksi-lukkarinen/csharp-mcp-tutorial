// Enhancement only. The ordered transcript, including the context additions,
// remains the source for every frame in either form of the book.
;(() => {
  const visual = (name, value, cls) => {
    const e = document.createElement(name)
    if (cls) e.className = cls
    if (value) e.textContent = value
    return e
  }
  // Keep the participants in place, including the two ends of the MCP link.
  // At narrow widths the labelled, reflowable pair below replaces the overview.
  function participants(parent, hosted) {
    const make = (node, kind, props, text) => {
      const el = document.createElementNS('http://www.w3.org/2000/svg',kind)
      for (const [k,v] of Object.entries(props)) el.setAttribute(k,v)
      if (text) el.textContent = text
      node.append(el)
      return el
    }
    const svg = make(parent,'svg',{viewBox:'0 0 660 245','aria-hidden':'true',class:'participants'})
    const label = (root,x,y,text,cls='') => make(root,'text',{x,y,class:cls,'text-anchor':'middle'},text)
    const nodes = {
      'App harness':[104,54], 'MCP client':[104,135], 'Assembly Inspector':[104,216],
      'Inference service':[338,54], 'Model':[562,54]
    }
    if (hosted) nodes['Hosted search']=[338,135]
    const wires = [['MCP client','App harness'], ['MCP client','Assembly Inspector'],
      ['App harness','Inference service'], ['Inference service','Model']]
    if (hosted) wires.push(['Inference service','Hosted search'])
    make(svg,'rect',{x:0,y:0,width:209,height:243,rx:11,fill:'#f0f3ff'})
    make(svg,'rect',{x:233,y:0,width:426,height:243,rx:11,fill:'#eef7f5'})
    label(svg,104,20,'Practice computer','zone')
    label(svg,441,20,'Provider','zone')
    for (const [a,b] of wires) {
      const [x1,y1]=nodes[a], [x2,y2]=nodes[b]
      make(svg,'line',{x1,y1,x2,y2,stroke:'#95a1bc','stroke-width':2})
    }
    const boxes={}
    for (const [name,[x,y]] of Object.entries(nodes)) {
      const group=make(svg,'g',{})
      boxes[name]=group
      make(group,'rect',{x:x-86,y:y-19,width:172,height:38,rx:7})
      label(group,x,y+5,name)
    }
    const last=label(svg,441,190,'','last-input')
    const count=hosted ? 8 : 5
    const bars=Array.from({length:count},(_,i)=>make(svg,'rect',{
      x:441-count*16+32*i,y:207,width:27,height:13,rx:3}))
    const active=make(svg,'path',{stroke:'#ad3c13','stroke-width':3,fill:'none'})
    const arrow=make(svg,'path',{d:'M -9 -6 L 0 0 L -9 6',fill:'none',stroke:'#ad3c13','stroke-width':3})
    const dot=make(svg,'g',{})
    make(dot,'rect',{x:-9,y:-6,width:18,height:12,rx:2,fill:'#fff',stroke:'#9a320d','stroke-width':2})
    make(dot,'path',{d:'M -8 -5 L 0 0 L 8 -5',stroke:'#9a320d','stroke-width':2,fill:'none'})
    let flight
    return (frame,move,ms) => {
      const [x,y]=nodes[frame.from], [u,v]=nodes[frame.to]
      const dx=Math.sign(u-x), dy=Math.sign(v-y)
      const x1=x+dx*87, y1=y+dy*20, x2=u-dx*90, y2=v-dy*23
      Object.entries(boxes).forEach(([name,box]) => box.setAttribute('class',
        name===frame.from ? 'sending' : name===frame.to ? 'receiving' : ''))
      last.textContent=frame.seen ? 'Last model input · '+frame.seen+' items' : 'No model input yet'
      bars.forEach((rect,i)=>rect.setAttribute('fill',i<frame.seen?'#14665d':'#bbcfcf'))
      active.setAttribute('d','M '+x1+' '+y1+' L '+x2+' '+y2)
      arrow.setAttribute('transform','translate('+x2+' '+y2+') rotate('+Math.atan2(dy,dx)*180/Math.PI+')')
      const at = t=>'translate('+(x1+(x2-x1)*t)+'px,'+(y1+(y2-y1)*t)+'px)'
      flight?.cancel()
      dot.style.transform=at(.43)
      if (move && dot.animate) {
        flight=dot.animate([{transform:at(.15)},{transform:at(.68)}],
                           {duration:ms,easing:'ease-in-out',fill:'forwards'})
      }
      return flight
    }
  }
  const motion = matchMedia('(prefers-reduced-motion: reduce)')
  let stopActive
  for (const root of document.querySelectorAll('section.motion')) {
    const transcript = root.querySelector('details')
    const rows = [...transcript.querySelectorAll('li')]
    let input = [], seen = 0
    const frames = rows.map(row => {
      const [from, to] = row.querySelector('.route').textContent.split(' → ')
      const changes = [...row.querySelectorAll('.addition')].map(e => e.textContent)
      const name = row.querySelector('b').textContent
      if (name.startsWith('Compact')) input = []
      const start = input.length
      input = input.concat(changes)
      if (to==='Model') seen=input.length
      return {from, to, start, seen, input, name, message:row.querySelector('samp').textContent,
        consequence:row.querySelector('p').textContent}
    })
    let index = 0, timer, flying, networkFlight, playing = false
    const stage = visual('div', '', 'sequence')
    const commands = visual('div', '', 'transport-controls')
    const make = (name, action) => {
      const b = visual('button', name)
      b.type = 'button'
      b.onclick = action
      commands.append(b)
      return b
    }
    const play = make('Play', () => {
      if (playing) return pause()
      stopActive?.()
      stopActive = pause
      playing = true
      if (index === frames.length - 1) index = 0
      show()
    })
    const back = make('Back', () => go(index - 1))
    const next = make('Next', () => go(index + 1))
    make('Restart', () => go(0))
    const speed = visual('select')
    speed.setAttribute('aria-label','Playback speed')
    for (const factor of [0.5, 1, 1.5, 2]) speed.add(new Option(factor+'×', factor))
    speed.value = '1'
    speed.onchange = () => { if (playing) show() }
    commands.append(speed)
    const pick = visual('select')
    pick.setAttribute('aria-label','Jump to a step')
    frames.forEach((f,i) => pick.add(new Option((i+1)+' / '+frames.length+' · '+f.name, i)))
    pick.onchange = () => go(Number(pick.value))
    const status = visual('div','','scene-status')
    status.setAttribute('aria-live','polite')
    status.setAttribute('aria-atomic','true')
    const route = visual('div','','scene-route')
    const sender = visual('span'), receiver = visual('span'), line = visual('span','','lane')
    // An arrow remains visible at rest and when reduced motion is enabled.
    line.innerHTML='<svg width="100%" height="34" aria-hidden="true"><line x1="0" x2="100%" y1="17" y2="17" stroke="currentColor" stroke-width="2"/></svg><i aria-hidden="true"></i>'
    const token = line.lastElementChild
    route.append(sender, line, receiver)
    const title = visual('strong'), detail = visual('p')
    const packet=visual('details','','packet')
    const body=visual('samp')
    packet.append(visual('summary','Message or action'),body)
    packet.open = true
    status.append(title)
    const key=root.dataset.sequence
    const network=(key==='agent'||key==='chain') && participants(status,key==='chain')
    if (network) status.classList.add('mapped')
    status.append(route,packet,detail)
    const inputCount=visual('p','','last-seen')
    if (network) status.append(inputCount)
    const history=visual('div','','context-list')
    const alt=visual('label','','alternative')
    const swap=visual('input')
    swap.type='checkbox'
    alt.append(swap,' Compare continuing by response ID')
    swap.onchange=() => go(frames.findIndex(f=>f.name==='Request a continuation'))
    stage.append(commands,pick,status)
    if (frames.length && frames.some(f=>f.name==='Request a continuation')) stage.append(alt)
    stage.append(history)

    function pause() {
      playing = false
      clearTimeout(timer)
      flying?.pause()
      networkFlight?.pause()
      play.textContent=index===frames.length-1 ? 'Replay' : 'Play'
    }
    function go(i) {
      pause()
      index=Math.max(0, Math.min(i,frames.length-1))
      show()
    }
    function show(move=true) {
      clearTimeout(timer)
      flying?.cancel()
      const f=frames[index]
      if (network) {
        networkFlight=network(f,move && !motion.matches,1250/Number(speed.value))
        inputCount.textContent=f.seen ? 'Last model input · '+f.seen+' items' : 'No model input yet'
      }
      const byId = swap.checked && f.name==='Request a continuation'
      pick.value=String(index)
      sender.textContent=f.from
      receiver.textContent=f.to
      title.textContent=(index+1)+' · '+f.name
      body.textContent=byId ? 'Previous response R1 + result C7 + current instructions and tool settings' : f.message
      detail.textContent=byId ? 'Here the provider uses R1 to recover earlier items. The app transmits only new input and required settings. Compare the next model input with the full-history route.' : f.consequence
      if (f.input.length) {
        const list=visual('ol')
        f.input.forEach((item,i)=>{
          const li=visual('li',item,i>=f.start?'fresh':'')
          if (i>=f.start) li.prepend(visual('b','Added · '))
          const continuation=f.name==='Request a continuation'
          const settings=/^(System|Client tool|Hosted tool) ·/.test(item)
          if (network && (f.to==='Model' || f.name==='Request a response' ||
                           (continuation && (!byId || settings || item.startsWith('Result C7'))))) {
            li.classList.add('carried')
            li.append(visual('b', f.to==='Model' ? ' · In model input' : ' · Sent'))
          } else if (network && continuation && byId) {
            li.append(visual('b',' · From R1'))
          }
          list.append(li)
        })
        history.replaceChildren(visual('strong','Logical context · '+f.input.length+' items'),list)
      }
      back.disabled=index===0
      next.disabled=index===frames.length-1
      if (move && !motion.matches && token.animate) {
        flying=token.animate([{left:'5%'},{left:'90%'}],
          {duration:1250/Number(speed.value),easing:'ease-in-out',fill:'forwards'})
      }
      if (playing && !next.disabled) {
        play.textContent='Pause'
        timer=setTimeout(()=>{index++;show()},5500/Number(speed.value))
      } else {
        playing=false
        play.textContent=next.disabled?'Replay':'Play'
      }
    }
    show(false)
    root.insertBefore(stage,transcript)
    transcript.open=false
    document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()})
    motion.addEventListener?.('change',()=>{pause();show(false)})
    let openBeforePrint
    window.addEventListener('beforeprint',()=>{pause();openBeforePrint=transcript.open;transcript.open=true})
    window.addEventListener('afterprint',()=>{transcript.open=openBeforePrint})
  }
})()
