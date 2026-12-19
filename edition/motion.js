// Enhancement only. The ordered transcript, including the context additions,
// remains the source for every frame in either form of the book.
;(() => {
  const visual = (name, value, cls) => {
    const e = document.createElement(name)
    if (cls) e.className = cls
    if (value) e.textContent = value
    return e
  }
  const motion = matchMedia('(prefers-reduced-motion: reduce)')
  let stopActive
  for (const root of document.querySelectorAll('section.motion')) {
    const transcript = root.querySelector('details')
    const rows = [...transcript.querySelectorAll('li')]
    let input = []
    const frames = rows.map(row => {
      const [from, to] = row.querySelector('.route').textContent.split(' → ')
      const changes = [...row.querySelectorAll('.addition')].map(e => e.textContent)
      const name = row.querySelector('b').textContent
      if (name.startsWith('Compact')) input = []
      const start = input.length
      input = input.concat(changes)
      return {from, to, start, input, name, message:row.querySelector('samp').textContent,
        consequence:row.querySelector('p').textContent}
    })
    let index = 0, timer, flying, playing = false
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
    status.append(title,route,packet,detail)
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
