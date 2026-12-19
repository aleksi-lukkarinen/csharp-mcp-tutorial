// All views share the same ordered transcript, including the no-script reader.
// Geometry uses SVG user units. Only playback changes, never the actor layout.
;(() => {
  const reduced = matchMedia('(prefers-reduced-motion: reduce)')
  const clamp = t => Math.max(0, Math.min(1, t))
  const pad = n => String(n).padStart(2, '0')
  const dom = (tag, cls, value) => {
    const node = document.createElement(tag)
    node.className = cls
    if (value) node.textContent = value
    return node
  }
  const attr = (node, props) => {
    for (const [k,v] of Object.entries(props)) node.setAttribute(k, v)
    return node
  }
  const svg = (parent, name, props = {}) => {
    const node = attr(document.createElementNS('http://www.w3.org/2000/svg',name), props)
    parent.append(node)
    return node
  }
  const group = (parent,x=0,y=0,cls='') =>
    svg(parent,'g',{transform:`translate(${x} ${y})`,class:cls})
  const path = (parent,d,stroke,width=1,fill='none',extra={}) =>
    svg(parent,'path',{d,fill,stroke,'stroke-width':width,...extra})
  const circle = (parent,cx,cy,r,fill,extra={}) => svg(parent,'circle',{cx,cy,r,fill,...extra})
  const rect = (parent,x,y,width,height,rx,fill,extra={}) =>
    svg(parent,'rect',{x,y,width,height,rx,fill,...extra})
  const label = (parent,x,y,value,size,fill,weight=600,anchor='middle',cls='') => {
    const node = svg(parent,'text',{x,y,'text-anchor':anchor,fill,'font-size':size,'font-weight':weight,class:cls})
    node.textContent = value
    return node
  }

  // Local gradients, prisms and circuit traces keep the diagrams self-contained.
  const ice = '#65ecff', mint = '#5cf3c1', violet = '#b3a1ff', amber = '#ffbc80'
  const white = '#f2f7ff', faint = '#a4b8d5'
  function paint(board, id) {
    const defs = svg(board,'defs')
    const ink = key => 'url(#' + id + '-' + key + ')'
    const gradient = (name, stops, radial=false, vertical=false) => {
      const props = {id:id+'-'+name}
      if (vertical) Object.assign(props, {x1:0,x2:0,y1:0,y2:1})
      const g = svg(defs,radial?'radialGradient':'linearGradient',props)
      for (const [i,[color,opacity=1]] of stops.entries()) {
        svg(g,'stop',{offset:i/(stops.length-1),'stop-color':color,'stop-opacity':opacity})
      }
    }
    gradient('sky',[['#101d39'],['#0b1329'],['#0b172b']],false,true)
    gradient('focus',[[ice,.18],[ice,.065],[violet,.1]])
    gradient('glass',[['#c5fbff'],['#5dc8ff'],['#5276ff']])
    gradient('edge',[['#417fff'],['#6d56c9'],['#34257b']])
    gradient('face',[['#2a4678'],['#10284d'],['#161e43']],false,true)
    gradient('lid',[['#3357af'],['#7988ff'],['#bcb1ff']])
    gradient('crystal',[['#bcceff'],['#9579ff'],['#493ca6']],false,true)
    gradient('pool',[[ice,.22],[ice,.075],[ice,0]],true)
    gradient('indigo',[[violet,.24],[violet,.08],[violet,0]],true)
    gradient('halo',[[mint,.4],[mint,.13],[mint,0]],true)
    gradient('flare',[[white],[ice,.5],[ice,0]],true)
    gradient('heat',[[amber,.3],[amber,0]],true)
    const grid=svg(defs,'pattern',{id:id+'-grid',width:18,height:18,patternUnits:'userSpaceOnUse'})
    circle(grid,2,2,.8,'#87aaff',{opacity:.22})
    return ink
  }

  // The silhouettes also distinguish roles when the reader cannot see color.
  function sculpture(node, role, ink) {
    const g=group(node)
    attr(g,{'stroke-linejoin':'round','stroke-linecap':'round'})
    const hair='#a2c6ff', glass=ink('glass'), face=ink('face'), edge=ink('edge')
    const poly=(d,fill,stroke='#9db9ff',width=.85)=>path(g,d,stroke,width,fill)
    const stroke=(d,color=ice,w=2)=>path(g,d,color,w)
    const platform=(y,top=ink('lid'))=>{
      poly(`M-43 ${y}l43 -17 43 17v8l-43 18 -43 -18Z`,edge,'#769dff')
      poly(`M-43 ${y}l43 -17 43 17 -43 18Z`,top,hair)
      stroke(`M-37 ${y+4}l37 16 37 -16`,ice,1.3)
    }
    const server=()=>{
      for(const y of [10,-8,-26]){
        poly(`M-33 ${y}l33 -12 33 12v13l-33 13 -33 -13Z`,face,'#6a8ee0')
        poly(`M0 ${y+13}l33 -13v13l-33 13Z`,edge,'#738bff')
        poly(`M-33 ${y}l33 -12 33 12 -33 13Z`,glass,hair)
        stroke(`M-26 ${y+8}l14 5.5`,ice,2.4)
        for(const x of [19,24])circle(g,x,y+19-x*.38,1.4,mint)
      }
    }
    if (role==='Model') {
      // A cut crystal with an illuminated internal network.
      for(const turn of [-28,28]){
        svg(g,'ellipse',{rx:51,ry:17,transform:'rotate('+turn+')',fill:'none',stroke:'#9ba3ff',opacity:.8})
      }
      poly('M0 -43L33 -16 29 20 0 42 -29 20 -33 -16Z',ink('crystal'),'#dbd2ff',1.6)
      poly('M0 -43L14 -4 -19 -12Z','#c6bdff')
      poly('M0 -43L33 -16 14 -4Z','#9a8bff')
      poly('M-33 -16L-19 -12 0 42 -29 20Z','#6354cb')
      poly('M14 -4L33 -16 29 20 0 42Z',edge)
      poly('M14 -4L-19 -12 0 42Z','#8174ff')
      stroke('M-33 -16L14 -4 29 20M-29 20L14 -4 0 -43','#e4deff',1)
      for(const [x,y] of [[-19,-12],[14,-4],[0,-43],[29,20],[-29,20]]){
        circle(g,x,y,10,ink('flare'));circle(g,x,y,2,white)
      }
    } else if (role==='App harness'||role==='Host'||role==='Input builder'||role==='OS policy') {
      platform(16,face)
      platform(4,face)
      platform(-9,ink('glass'))
      poly('M0 -39L26 -26 26 1 0 14 -26 1 -26 -26Z',edge)
      poly('M0 -39L26 -26 0 -13 -26 -26Z',ink('lid'))
      poly('M-26 -26L0 -13V14L-26 1Z',face)
      stroke('M-19 -14L-7 -8M-19 -8L-11 -4',mint,2.5)
      stroke('M8 -7L17 -12M8 -1L22 -8',hair,2)
      if(role==='OS policy') {
        poly('M0 -21L20 -13Q20 11 0 22Q-20 11 -20 -13Z',face,ice,2)
        stroke('M-9 0L-3 6 10 -7',mint,3)
      }
    } else if (role==='Inference service'||role==='MCP endpoint'||role==='Output pipe') {
      for(let i=2;i>=0;i--){
        const x=i*12-13
        poly(`M${x} -38l23 13v48l-23 13 -22 -13v-48Z`,i===0?face:edge,i===0?ice:hair,1.8)
      }
      stroke('M-26 -17L-14 -24 -2 -17V-4L-14 3 -26 -4Z',ice,2)
      stroke('M-14 4V19M-22 0V13M-6 0V13',mint)
      for(const [x,y] of [[-14,19],[-6,13],[-22,13]])circle(g,x,y,2.5,white)
    } else if (role==='Hosted search'||role==='Reference server') {
      platform(16,face)
      for(let i=0;i<3;i++) {
        const x=-31+i*8,y=-27-i*6
        poly(`M${x} ${y}l42 9v43l-42 -9Z`,i===2?face:ink('crystal'),hair,1.3)
        stroke(`M${x+6} ${y+9}l28 6M${x+6} ${y+17}l22 5M${x+6} ${y+25}l26 6`,ice,1.6)
      }
      stroke('M22 9L37 25','#66a9fe',7)
      circle(g,14,0,15,'#142d5c',{'fill-opacity':.82,stroke:mint,'stroke-width':4})
      stroke('M5 -1Q6 -8 12 -9',white)
    } else if (/store|shelf|share/.test(role)) {
      for(const y of [15,-4,-23]){
        poly(`M-32 ${y}v12a32 11 0 0 0 64 0v-12`,edge,hair)
        svg(g,'ellipse',{cx:0,cy:y,rx:32,ry:11,fill:y===-23?glass:face,stroke:hair})
        stroke(`M-24 ${y+16}q22 9 44 1`,mint,1.6)
      }
    } else if (/server|Service|Server|Inspector|service/.test(role)) {
      server()
      if (/Inspector/.test(role)) {
        stroke('M29 22L40 34',mint,6)
        circle(g,19,12,14,face,{stroke:mint,'stroke-width':3.5})
        stroke('M13 13L18 17 26 7',mint,2.5)
      }
    } else if(role==='User'){
      circle(g,0,-18,18,glass,{stroke:white})
      poly('M-32 26Q-30 4 0 4Q30 4 32 26Q0 45 -32 26Z',ink('crystal'))
    } else {
      poly('M-43 20L21 8 45 22 44 27 -18 40 -43 25Z',edge,hair,1.35)
      poly('M-43 20L21 8 45 22 -18 35Z',glass)
      poly('M-31 21L15 13 29 20 -16 29Z','#284878','#285fb1')
      stroke('M-25 21L13 15M-19 24L19 17M-14 26L22 20',hair,1.25)
      poly('M-40 19V-28L20 -40 24 -37V10L-37 23Z',edge,hair,1.35)
      poly('M-36 17V-24L18 -35V6Z',face,ice,1.3)
      if (/worker|Worker|sandbox/.test(role)){
        stroke('M-18 -9L-25 -2 -18 3M0 -13L7 -7 0 1M-6 -15L-12 5',mint,2.7)
      } else {
        stroke('M-26 -12L-17 -6 -26 4M-11 0L5 -3',mint,3.8)
        stroke('M-27 9L8 2',ice,1)
      }
    }
  }

  // Two linked views. Large figures show the execution path above the lifelines.
  // For a pair of actors the same two centers also head the two lifelines.
  function diagram(container,key,actors,frames) {
    const pair = actors.length === 2
    const loop = ['chain','agent','context'].includes(key)
    const w = pair ? 820 : 1120
    const step = pair ? 59 : frames.length > 12 ? 34 : 43
    const mapEnd = pair ? 198 : 221
    const stripEnd = mapEnd + (pair ? 0 : 55)
    const header = stripEnd + (loop ? 47 : 0)
    const first = header + (pair ? 38 : 45 + step/2)
    const height = first + step * (frames.length - .5) + 10
    const upper = i => pair ? (i? w-108 : 108) : w*(i+.5)/actors.length
    const lower = i => pair ? upper(i) : 282+(w-290)*(i+.5)/actors.length
    const board = svg(container,'svg',{viewBox:`0 0 ${w} ${header}`, class:'flow-chart',
      'aria-hidden':'true', focusable:'false'})
    container.style.setProperty('--diagram-size', (w/16)+'rem')
    container.style.setProperty('--fit-width', (100*w/height)+'cqh')
    const sequence=svg(container,'svg',{viewBox:`0 ${header} ${w} ${height-header}`,class:'order-chart',
      'aria-hidden':'true',focusable:'false'})
    const ink=paint(board, 'art-'+key)
    rect(board,0,0,w,height,0,ink('sky'))
    rect(board,0,0,w,mapEnd,0,ink('grid'))
    svg(board,'ellipse',{cx:w*.23,cy:0,rx:w*.45,ry:mapEnd,fill:ink('pool'),opacity:.67})
    svg(board,'ellipse',{cx:w*.83,cy:mapEnd,rx:w*.47,ry:mapEnd*1.6,fill:ink('indigo'),opacity:.58})
    const zone=(a,b,name)=>{
      const x=(a+b)/2, gap=name.length*4.55+12
      path(board,`M${a} 21H${x-gap}M${x+gap} 21H${b}`,'#485a80')
      label(board,x,26,name,13,faint,650,'middle','zone')
    }
    if (key==='chain'||key==='agent') {
      // Persistent, undirected links show the two separate call paths.
      // The luminous track below the names shows the direction of this step.
      for (let i=0;i<4;i++){
        const a=upper(i)+54,b=upper(i+1)-54
        path(board,`M${a} 88H${b}`,'#6983ab',1.6)
        for(const x of [a,b]) circle(board,x,88,2.4,'#a2bbdd')
      }
      if(key==='chain'){
        path(board,`M${upper(3)} 178v8q0 12 12 12H${upper(5)-12}q12 0 12 -12v-8`,'#5e7296',1.6)
        for(const i of [3,5])circle(board,upper(i),178,2.4,'#90a7cd')
      }
      const split=w*3/actors.length
      zone(22,split-14,'PRACTICE COMPUTER')
      zone(split+14,w-22,'PROVIDER')
      path(board,`M${split} 15V${mapEnd-8}`,'#697c9e',1,'none',{'stroke-dasharray':'4 6'})
    } else if (key==='http') {
      zone(22,w/2-14,'LEGACY HTTP + SSE')
      zone(w/2+14,w-22,'STREAMABLE HTTP')
    } else if (!pair) zone(22,w-22,'PARTICIPANTS')
    const people = actors.map(([name],i)=>{
      const g = group(board,upper(i),pair?79:88,'actor')
      g.dataset.name=name
      const tile = group(g,0,0,'portrait')
      const ambient = circle(tile,0,0,75,ink(i%2?'indigo':'pool'))
      const orbit=group(tile,0,0,'orbit')
      for(const r of [49,54]){
        circle(orbit,0,0,r,'none',{stroke:'#6f93d2',opacity:.36,'stroke-width':.85,
          'stroke-dasharray':r===49?'3 5':'36 9 2 6'})
      }
      const pulse=circle(tile,0,0,55,'none',{stroke:ice,opacity:0,'stroke-width':2})
      const work=group(tile,0,0,'processing')
      circle(work,0,0,53,'none',{stroke:mint,'stroke-width':3.5,
        'stroke-dasharray':'56 37 10 54 88 88','stroke-linecap':'round'})
      circle(work,0,0,48,'none',{stroke:mint,opacity:.65,'stroke-width':1.5,'stroke-dasharray':'2 6'})
      const light=group(tile,0,0,'device')
      sculpture(light,name,ink)
      const title=label(g,0,pair?83:79,name,pair?23:17,white,650)
      if(!pair && name.length>15 && actors.length===6) title.setAttribute('font-size',16)
      const role=pair&&label(g,0,104,'',13,ice,700,'middle','actor-role')
      const port=circle(g,0,pair?0:90,4,ice)
      if (pair) port.setAttribute('visibility','hidden')
      return {g,ambient,orbit,work,pulse,title,role,port,light}
    })
    const ribbon=group(board,0,mapEnd)
    if(!pair)rect(ribbon,0,0,w,55,0,'#1a2a46')
    const phase=label(ribbon,pair?w/2:24,pair?-154:34,'',pair?15:15,ice,700,pair?'middle':'start','phase')
    const token=label(ribbon,pair?w/2:225,pair?-120:35,'',pair?22:20,white,660,pair?'middle':'start','signal')
    const operation=label(ribbon,pair?w/2:w-25,pair?-52:35,'',pair?19:19,mint,600,pair?'middle':'end','operation')
    const context=group(board,0,stripEnd,'counts')
    if(loop) rect(context,0,0,w,47,0,'#11233c')
    const totals = (x,title,size,color) => {
      const g=group(context,x)
      const t=label(g,0,29,'',17,white,600,'start')
      const cells=Array.from({length:size},(_,i)=>rect(g,225+i*28,17,23,12,3,'#354667'))
      return count=>{
        t.textContent=title+'  '+count
        cells.forEach((c,i)=>c.setAttribute('fill',i<count?color:'#354667'))
      }
    }
    const max = Math.max(...frames.map(f=>f.input.length))
    const logical = loop && totals(24,'Logical context',max,violet)
    const last = loop && totals(w/2+14,'Last model input',max,mint)
    rect(sequence,0,header,w,height-header,0,'#0b152a')
    const ladder=group(sequence,0,0,'lifelines')
    path(ladder,`M0 ${header}H${w}`,'#374968')
    if (!pair) label(ladder,25,header+28,'SEQUENCE',14,faint,700,'start','zone')
    for (const [i,[name,short]] of actors.entries()) {
      if (!pair) label(ladder,lower(i),header+29,short,16,'#c7d7f0')
      const y1=pair?header+4:header+41
      const x=lower(i)
      path(ladder,`M${x} ${y1}V${height-16}`,'#536891',1,'none',{'stroke-dasharray':'4 4'})
      circle(ladder,x,y1,3,'#7c93bb')
    }

    // Labels and lanes remain in reading order. An interrupted path has no head
    // at its intended destination. That participant never gets a processing cue.
    const routeColor = f => f.kind==='lost'||f.kind==='reject' ? amber : f.kind==='reply'?mint:ice
    function route(root,x1,x2,y,dropped,detail) {
      const dir = Math.sign(x2-x1)
      const end=x2-(dropped ? Math.min(42,Math.abs(x2-x1)*.23) : 0)*dir
      const d = detail && !pair
        ? `M${x1} 178V183q0 17 ${17*dir} 17H${end-17*dir}q${17*dir} 0 ${17*dir} -17V178`
        : `M${x1} ${y}H${end}`
      const line=path(root,d,'currentColor',detail?2.8:2)
      const head=group(root,end,detail&&!pair?178:y,'arrowhead')
      if(dropped) {
        path(head,'M-6 -6L6 6M-6 6L6 -6','currentColor',3)
      } else {
        const a=path(head,'M0 0L-13 -6L-10 0L-13 6Z','none',0,'currentColor')
        a.setAttribute('transform','rotate('+(detail&&!pair?-90:dir<0?180:0)+')')
      }
      return line
    }
    const rows = frames.map((f,i)=>{
      const y = first+i*step
      const g=group(sequence,0,y,'event-row')
      const frame=rect(g,6,-step/2+1,w-12,step-2,7,'transparent',{class:'band'})
      const edge=rect(g,6,-step/2+3,4,step-6,2,routeColor(f))
      const marker=circle(g,36,0,pair?17:13,'none')
      const n=label(g,36,pair?6:5,pad(i+1),pair?17:14,faint,660)
      const caption = label(g,pair?w/2:61,pair?-2:6,f.label,pair?21:17,white,560,pair?'middle':'start')
      const x=lower(f.a), tip=lower(f.b), dy=pair?12:0
      const line=route(g,x,tip,dy,f.kind==='lost',false)
      if (f.kind==='reply') line.setAttribute('stroke-dasharray','7 4')
      circle(g,x,dy,4.6,'currentColor')
      const failure=f.kind==='lost'||f.kind==='reject'
      const done=path(g,failure?`M${w-40} -6l12 12m0 -12l-12 12`:`M${w-41} 0l5 5 10 -11`,
                      failure?amber:'currentColor',2.4)
      // For adjacent lanes the last lifeline has at least 69 units of clearance.
      const rail=rect(g,0,-step/2,w,step,0,'transparent',{class:'hit'})
      rail.addEventListener('click',()=>container.dispatchEvent(new CustomEvent('choose',{detail:i})))
      return {g,frame,edge,marker,n,caption,line,done,rail}
    })
    const link=group(board,0,0,'active-route')
    const moving=group(board,0,0,'data-stream')
    const particles = Array.from({length:2},(_,i)=>{
      const p=group(i?sequence:moving,0,0,'data-pulse')
      const trail=path(p,'',ice,i?3:5,'none',{'stroke-linecap':'round'})
      const glow=circle(p,0,0,i?13:24,ink('flare'))
      const core=circle(p,0,0,i?3.5:5,white)
      const bits=Array.from({length:i?4:9},(_,j)=>rect(p,0,0,i?4:6,j%2?2:3,1,white))
      return {p,trail,glow,core,bits}
    })
    // The packet contains the actual handle, method, or data for this step.
    // It expands out of the source and dissolves before the destination tip.
    const packet=group(moving,0,0,'carrier')
    const plate=rect(packet,-60,-15,120,30,10,'#09223b',{stroke:ice,'stroke-width':1.6})
    const content=label(packet,0,6,'',17,white,710)
    let current, frame, selected, lines=[], previousPhase, span, travelY
    function set(i, byId) {
      frame=frames[i]
      selected=i
      previousPhase=''
      const tone=routeColor(frame), broken=frame.kind==='lost'
      people.forEach(({g,ambient,title,role,port,orbit},j)=>{
        const source = j===frame.a, target=j===frame.b
        const hue=source?ice:target?(broken||frame.kind==='reject'?amber:mint):faint
        g.setAttribute('class','actor'+(source?' sending':target?' receiving':''))
        attr(title,{fill:source||target?white:faint})
        attr(ambient,{fill:ink(source?'pool':target?(hue===amber?'heat':'halo'):'indigo'),opacity:source||target?1:.6})
        attr(port,{fill:hue,opacity:source?1:0})
        attr(g,{color:hue})
        attr(orbit,{color:hue,opacity:source||target?1:.46})
        if(role) {
          attr(role,{fill:hue})
          role.textContent=source?'SOURCE':broken?'INTERRUPTED':'DESTINATION'
        }
      })
      rows.forEach(({g,frame:band,edge,n,caption,marker,done},j)=>{
        const active=j===i, past=j<i
        const accent=routeColor(frames[j])
        g.dataset.status=active?'current':past?'past':'future'
        attr(g,{color:active?accent:past?'#7babc6':'#607698'})
        attr(band,{fill:active?ink('focus'):'transparent'})
        attr(n,{fill:active?'#081626':past?ice:faint})
        attr(marker,{fill:active?accent:'#182b47'})
        attr(caption,{fill:active?white:past?'#cad9ed':'#adbfdc','font-weight':active?740:540})
        attr(edge,{opacity:active?1:0})
        attr(done,{opacity:past?1:0})
      })
      token.textContent=byId?'Continue via R1':frame.label
      link.replaceChildren()
      const a=upper(frame.a), b=upper(frame.b)
      const gap=pair?72*Math.sign(b-a):0
      link.setAttribute('color',tone)
      const line=route(link,a+gap,b-gap,106,broken,true)
      if(pair)circle(link,a+gap,106,5,tone)
      if(frame.kind==='reply') line.setAttribute('stroke-dasharray','8 5')
      // Parent the pulse to its own row. The line and pulse now share a
      // coordinate system even when a paused diagram changes layout.
      rows[i].g.append(particles[1].p)
      lines=[line,rows[i].line].map(p=>({p,length:p.getTotalLength()}))
      const parts=frame.label.split(' · ')
      const text=byId?'R1 + C7':parts.length===1 ? frame.label :
        frame.label.includes('tools/call')?'tools/call':(key==='discover'?parts[1]:parts[0])
      content.removeAttribute('textLength')
      content.textContent=text
      const available=Math.abs(b-a)-2*Math.abs(gap)-34
      span=Math.min(available,Math.ceil(content.getComputedTextLength())+32)
      attr(plate,{x:-span/2,width:span,stroke:tone})
      if(content.getComputedTextLength()>span-16) attr(content,{textLength:Math.max(1,span-16),lengthAdjust:'spacingAndGlyphs'})
      travelY=pair?106:200
      current=people[frame.b]
      board.dataset.step=i+1
    }
    function flow(j,progress) {
      const {p,length}=lines[j], {trail,glow,core,bits}=particles[j]
      const head=progress*length
      const point=distance=>p.getPointAtLength(Math.max(0,distance))
      const pos=point(head)
      const size=Math.min(clamp(progress*11),clamp((1-progress)*10))
      if(j===0) {
        const src=upper(frame.a),dst=upper(frame.b)
        const lead=pair?72:0
        const safe=Math.min(Math.abs(src-pos.x)-lead, Math.abs(dst-pos.x)-lead-14)
        const amp=Math.min(1,clamp(safe/(span*.56)),size)
        const rise=clamp(amp*amp)
        attr(packet,{opacity:amp,transform:`translate(${pos.x} ${pos.y*(1-rise)+travelY*rise}) scale(${amp})`})
      }
      const tail=Math.min(68,length*.38)*size
      let d=''
      for(let n=0;n<9;n++){
        const pt=point(head-n*tail/8)
        d+=(n?' L':'M')+pt.x+' '+pt.y
      }
      attr(trail,{d,opacity:size*.85})
      for(const dot of [glow,core])attr(dot,{cx:pos.x,cy:pos.y,opacity:size})
      bits.forEach((bit,n)=>{
        const pt=point(head-tail*(n+1)/bits.length)
        attr(bit,{x:pt.x-3,y:pt.y+size*(n%2?1:-1)*(3+n*.95),opacity:size*(1-n*.09)})
      })
    }
    function draw(t) {
      const broken=frame.kind==='lost', bad=broken||frame.kind==='reject'
      const phaseIndex=t<.16?0:t<.54?1:t<.79?2:3
      const phaseName=['source','transfer','process','settled'][phaseIndex]
      if(previousPhase!==phaseName){
        previousPhase=board.dataset.phase=phaseName
        phase.textContent=['PREPARING','IN TRANSIT',broken?'INTERRUPTED':'PROCESSING',
          broken?(key==='tasks'?'ROLLED BACK':'UNDELIVERED'):frame.kind==='reject'?'REJECTED':'RESULT'][phaseIndex]
        const hue=phaseIndex<2?ice:bad?amber:mint
        attr(phase,{fill:hue})
        attr(operation,{fill:phaseIndex<2?white:hue})
        operation.textContent=[frame.from+' · '+frame.name,frame.from+' → '+frame.to,
                               frame.operation,frame.state][phaseIndex]
        operation.removeAttribute('textLength')
        const lineWidth=pair?456:510
        if(operation.getComputedTextLength()>lineWidth) attr(operation,{textLength:lineWidth,lengthAdjust:'spacingAndGlyphs'})
        rows[selected].done.setAttribute('opacity',phaseIndex===3?1:0)
        if(loop){
          const state=phaseIndex===3?frame:frames[selected-1]
          logical(state?.input.length||0)
          last(state?.seen||0)
        }
        for(const actor of people){
          attr(actor.work,{opacity:0})
          actor.light.setAttribute('transform','scale(1)')
          actor.orbit.removeAttribute('transform')
          attr(actor.pulse,{opacity:0})
        }
        moving.setAttribute('visibility',phaseIndex===1?'visible':'hidden')
        particles[1].p.setAttribute('visibility',phaseIndex===1?'visible':'hidden')
      }
      if(phaseIndex===0){
        const t0=t/.16
        const source=people[frame.a]
        attr(source.pulse,{stroke:ice,r:36+t0*24,opacity:Math.sin(Math.PI*t0)})
        attr(source.orbit,{transform:`rotate(${-78*t0})`})
        attr(source.light,{transform:`scale(${1+.075*Math.sin(Math.PI*t0)})`})
        attr(source.work,{opacity:1-t0,transform:`rotate(${-90*t0})`})
      }else if(phaseIndex===1){
        const p=(t-.16)/.38
        const travel=p*p*(3-2*p)
        flow(0,travel)
        flow(1,travel)
      }else if(phaseIndex===2 && !broken){
        const t1=(t-.54)/.25
        attr(current.orbit,{transform:`rotate(${-165*t1})`})
        attr(current.light,{transform:`scale(${1+.08*Math.sin(Math.PI*t1)})`})
        attr(current.work,{opacity:Math.sin(t1*Math.PI)**.45,transform:`rotate(${300*t1})`})
        attr(current.pulse,{stroke:bad?amber:mint,opacity:1-t1,r:37+31*t1})
      }
      return phaseName
    }
    // Give each interaction its own share of the available vertical space.
    // The positions depend only on the viewport, never on the active row.
    const lifelines=[...ladder.querySelectorAll('path')].slice(1)
    let spacing, labelSize
    const resize=()=>{
      if(pair) return
      const outer=container.closest('.sequence')
      const wide=outer.classList.contains('fit')&&outer.dataset.layout==='split'
      const px=sequence.clientWidth
      if(!px) return
      const target=wide?sequence.clientHeight*w/px:height-header
      const pitch=Math.max(step,Math.min(94,(target-55)/rows.length))
      const size=px<860?20:17
      if(size!==labelSize){
        labelSize=size
        for(const row of rows){
          row.caption.removeAttribute('textLength')
          attr(row.caption,{'font-size':size})
        }
        // Batch text measurements to avoid a document reflow for every row.
        const long=rows.filter(row=>row.caption.getComputedTextLength()>251)
        for(const row of long)attr(row.caption,{textLength:251,lengthAdjust:'spacingAndGlyphs'})
      }
      if(pitch===spacing)return
      spacing=pitch
      const h=55+pitch*rows.length
      attr(sequence,{viewBox:`0 ${header} ${w} ${h}`})
      attr(sequence.firstElementChild,{height:h})
      lifelines.forEach((v,i)=>attr(v,{d:`M${lower(i)} ${header+41}V${header+h-12}`}))
      rows.forEach((row,i)=>{
        attr(row.g,{transform:`translate(0 ${header+45+(i+.5)*pitch})`})
        attr(row.frame,{y:-pitch/2+1,height:pitch-2})
        attr(row.edge,{y:-pitch/2+3,height:pitch-6})
        attr(row.rail,{y:-pitch/2,height:pitch})
      })
    }
    if(window.ResizeObserver && !pair) new ResizeObserver(resize).observe(sequence)
    return {set,draw,resize,ratio:height/w,
      description:()=>phase.textContent+' · '+operation.textContent}
  }

  function story(rows) {
    let input=[], seen=0
    return rows.map(row=>{
      const {from:a,to:b,label,kind,operation,state}=row.dataset
      const [from,to]=row.querySelector('.route').textContent.split(' → ')
      const changes=[...row.querySelectorAll('.addition')].map(e=>e.textContent)
      const name=row.querySelector('b').textContent
      if(name.startsWith('Compact')) input=[]
      const start=input.length
      input=input.concat(changes)
      if(to==='Model') seen=input.length
      return {from,to,a:Number(a),b:Number(b),label,kind,operation,state,name,start,input,seen,
        message:row.querySelector('samp').textContent,consequence:row.querySelector('p').textContent}
    })
  }
  function contextList(history,f,byId) {
    if(!f?.input.length) return history.replaceChildren()
    const list=dom('ol','')
    const continuation=f.name==='Request a continuation'
    f.input.forEach((item,i)=>{
      const li=dom('li',i>=f.start?'fresh':'',item)
      if(i>=f.start) li.prepend(dom('b','','Added · '))
      const settings=/^(System|Client tool|Hosted tool) ·/.test(item)
      if(f.to==='Model'||f.name==='Request a response'||
        (continuation&&(!byId||settings||item.startsWith('Result C7')))){
        li.classList.add('carried')
        li.append(dom('b','',f.to==='Model'?' · In model input':' · Sent'))
      } else if(continuation && byId) li.append(dom('b','',' · From R1'))
      list.append(li)
    })
    history.replaceChildren(dom('strong','','Logical context · '+f.input.length+(f.input.length===1?' item':' items')),list)
  }

  const symbols={
    Play:'M6 4L20 12 6 20Z', Pause:'M7 5V19M17 5V19',
    Back:'M5 5V19M19 5L8 12 19 19Z', Next:'M19 5V19M5 5L16 12 5 19Z',
    Restart:'M4 10A8.3 8.3 0 1 1 5 17M4 4V10H10',
    Expand:'M4 10V4H10M14 4H20V10M20 14V20H14M10 20H4V14',
    Close:'M5 5L19 19M19 5L5 19',
    'Zoom in':'M11 4a7 7 0 1 0 .1 0M16 16L21 21M8 11H14M11 8V14',
    Fit:'M3 5H21V19H3ZM7 9L10 12 7 15M17 9L14 12 17 15'
  }
  function buttonTitle(btn,text) {
    const icon=svg(btn,'svg',{viewBox:'0 0 24 24',width:20,height:20,'aria-hidden':'true'})
    path(icon,symbols[text]||symbols.Restart,'currentColor',text==='Pause'?3.5:2,text==='Play'?'currentColor':'none',
         {'stroke-linecap':'round','stroke-linejoin':'round'})
    btn.replaceChildren(icon,dom('span','',text))
    attr(btn,{'aria-label':text,title:text})
  }
  // One preference for the whole reader, independent of playback and zoom.
  // Some browsers isolate file URLs by path. Carry only the layout enum across
  // same-folder chapter links in that case, never across download or web links.
  const layoutKey='assembly-inspector.diagram-layout.v1'
  const layouts=new Map([['auto','Auto'],['stack','Stacked'],['split','Side by side']])
  const subscribers=[]
  const localFile=location.protocol==='file:'
  let preference='auto', canStore=true
  function saveChoice(value) {
    if(!layouts.has(value)) return
    preference=value
    try { localStorage.setItem(layoutKey,value) } catch { canStore=false }
    subscribers.forEach(update=>update(value))
  }
  function restoreChoice(){
    try {
      const value=localStorage.getItem(layoutKey)
      if(layouts.has(value)) preference=value
    } catch { canStore=false }
    const linked=new URLSearchParams(location.search).get('diagramLayout')
    if((localFile||!canStore)&&layouts.has(linked)) saveChoice(linked)
    else subscribers.forEach(update=>update(preference))
  }
  restoreChoice()
  window.addEventListener('storage',e=>{
    if(e.key===layoutKey && layouts.has(e.newValue)){
      preference=e.newValue
      subscribers.forEach(update=>update(preference))
    }
  })
  // Form restoration can run after the page script even without a cached
  // document. Reconcile the actual control with the book-wide choice on Back.
  window.addEventListener('pageshow',()=>{
    if(!localFile && canStore)restoreChoice()
    else subscribers.forEach(update=>update(preference))
  })
  function carryChoice(e){
    if(!localFile && canStore)return
    const a=e.target.closest?.('a[href]')
    if(!a || a.hasAttribute('download'))return
    const href=a.getAttribute('href')
    if(!/^[a-z0-9-]+\.html(?:[?#]|$)/i.test(href))return
    const url=new URL(href,location.href)
    url.searchParams.set('diagramLayout',preference)
    a.setAttribute('href',url.pathname.split('/').pop()+url.search+url.hash)
  }
  document.addEventListener('click',carryChoice,true)
  document.addEventListener('auxclick',carryChoice,true)

  let stopActive
  function enhance(root){
    const transcript=root.querySelector('details')
    const frames=story([...transcript.querySelectorAll('li')])
    const key=root.dataset.sequence
    const actors=JSON.parse(root.dataset.actors)
    const last=frames.length-1
    const continuation=frames.findIndex(f=>f.name==='Request a continuation')
    const title=root.querySelector('h3').textContent
    const slot=dom('div','stage-slot')
    slot.dataset.diagram=key
    const stage=dom('div','sequence fit')
    stage.classList.add(actors.length===2?'pair':'many')
    const commands=dom('div','transport-controls')
    const make=(name,action)=>{
      const b=dom('button','ctrl-'+name.split(' ')[0].toLowerCase())
      b.type='button'
      buttonTitle(b,name)
      b.onclick=action
      commands.append(b)
      return b
    }
    const play=make('Play',()=>running ? pause() : playFromHere())
    const back=make('Back',()=>go(index-1))
    const next=make('Next',()=>go(index+1))
    make('Restart',()=>go(0))
    const speed=dom('select','rate')
    speed.setAttribute('aria-label','Playback speed')
    for(const factor of [.5,1,1.5,2]) speed.add(new Option(factor+'×',factor))
    speed.value='1'
    commands.append(speed)
    const pick=dom('select','jump')
    pick.setAttribute('aria-label','Jump to a step')
    frames.forEach((f,i)=>pick.add(new Option(pad(i+1)+' / '+pad(frames.length)+'  ·  '+f.name,i)))
    pick.onchange=()=>go(Number(pick.value))
    commands.append(pick)
    const layoutLabel=dom('label','layout-choice')
    const layout=dom('select','arrangement')
    attr(layout,{'aria-label':'Diagram layout',title:'Use this layout for all diagrams'})
    layouts.forEach((name,key)=>layout.add(new Option(name,key)))
    layoutLabel.append(dom('span','','Layout'),layout)
    commands.append(layoutLabel)
    layout.onchange=()=>saveChoice(layout.value)
    const zoom=make('Zoom in',()=>fit(!stage.classList.contains('fit')))
    const expand=make('Expand',toggle)
    const progress=dom('input','time')
    progress.type='range'
    progress.min='0'
    progress.max=String(frames.length*1000)
    progress.step='1'
    progress.setAttribute('aria-label','Seek through the message flow')
    const pane=dom('div','board-view')
    attr(pane,{role:'region','aria-label':title+' · scrollable diagram',tabindex:'0'})
    const scene=diagram(pane,key,actors,frames)
    const caption=dom('div','readout')
    caption.tabIndex=0
    const status=dom('div','scene-status')
    attr(status,{'aria-live':'polite','aria-atomic':'true'})
    const heading=dom('strong','action-title')
    const summary=dom('div','step-summary')
    const route=dom('div','scene-route')
    const message=dom('samp','message')
    const detail=dom('p','consequence')
    const liveCount=dom('p','last-seen')
    status.append(heading,route,message,detail,liveCount)
    caption.append(summary)
    const history=dom('div','context-list')
    const alt=dom('label','alternative')
    const swap=dom('input','')
    swap.type='checkbox'
    alt.append(swap,' Compare continuing by response ID')
    swap.onchange=()=>go(continuation)
    caption.append(status)
    if(continuation>=0) caption.append(alt)
    caption.append(history)
    const bar=dom('div','console-bar')
    bar.append(commands,progress)
    const body=dom('div','demonstration')
    body.append(pane,caption)
    const viewport=dom('div','view-window')
    viewport.append(body)
    stage.append(bar,viewport)
    slot.append(stage)
    const dialog=dom('dialog','enlarged')
    dialog.setAttribute('aria-label',title)
    root.insertBefore(slot,transcript)
    root.append(dialog)
    transcript.open=false
    // Select a physical arrangement. A stacked pair keeps both lifelines
    // directly below their actors. A split pair also keeps that alignment.
    // In a split multi-party view the map and readout share the left side.
    function arrange(){
      const w=stage.clientWidth
      if(!w) return
      const h=dialog.open?dialog.clientHeight:window.innerHeight
      const unit=parseFloat(getComputedStyle(stage).fontSize)
      const roomy=w>=Math.max(620,unit*38)
      const wide=roomy && w>h*1.1 && (dialog.open||w*scene.ratio+unit*10>h)
      const split=preference==='split'||(preference==='auto'&&wide)
      stage.dataset.layout=split?'split':'stack'
      stage.style.setProperty('--reading-height',(frames.length>=13?46:frames.length>=8?36:31)+'cqw')
      stage.dataset.preference=preference
      layout.value=preference
      scene.resize()
      layout.title='Current layout · '+(split?'Side by side':'Stacked')+' · Applies to all diagrams'
      viewport.tabIndex=split&&w<unit*38?0:-1
    }
    for (const control of [layout,pick,speed,progress,swap]) control.setAttribute('autocomplete','off')
    subscribers.push(()=>{
      if(stage.dataset.preference!==preference)fit(true)
      arrange()
    })
    if(window.ResizeObserver)new ResizeObserver(arrange).observe(stage)
    window.addEventListener('resize',arrange)
    arrange()
    let index=0, position=1, request, running=false, auto=false, previous=0, drawn
    function fit(enabled) {
      stage.classList.toggle('fit',enabled)
      scene.resize()
      buttonTitle(zoom,enabled?'Zoom in':'Fit')
      pane.scrollLeft=pane.scrollTop=0
      viewport.scrollLeft=0
    }
    function toggle(){
      if(dialog.open) { dialog.close();return }
      slot.style.height=slot.offsetHeight+'px'
      dialog.append(stage)
      buttonTitle(expand,'Close')
      fit(true)
      stopActive?.()
      dialog.showModal()
      arrange()
      expand.focus({preventScroll:true})
    }
    dialog.onclose=()=>{
      pause()
      slot.append(stage)
      arrange()
      slot.style.height=''
      fit(true)
      buttonTitle(expand,'Expand')
      expand.focus({preventScroll:true})
    }
    if(!dialog.showModal) expand.hidden=true

    function pause(){
      running=false
      cancelAnimationFrame(request)
      buttonTitle(play,index===last&&position>=1?'Replay':'Play')
    }
    function updateDetails() {
      const f=frames[index], reference=swap.checked&&index===continuation
      scene.set(index,reference)
      heading.textContent=pad(index+1)+' · '+f.name
      route.textContent=f.kind==='lost'?f.from+' × '+f.to+' · Interrupted':f.from+' → '+f.to
      message.textContent=reference?'Previous response R1 + result C7 + current instructions and tool settings':f.message
      detail.textContent=reference?'The provider uses R1 to recover earlier items. The app transmits only new input and required settings. Compare the next model input with the full-history route.':f.consequence
      if(dialog.open||stage.dataset.layout==='split')caption.scrollTop=0
      pick.value=String(index)
      back.disabled=index===0
      next.disabled=index===last
      drawn=''
    }
    function draw(){
      // Reduced motion keeps the current step readable, with no traveling pulse.
      const phase=scene.draw(reduced.matches?1:position)
      if(phase!==drawn){
        drawn=phase
        summary.dataset.phase=phase
        summary.textContent=scene.description()
        const f=frames[phase==='settled'?index:index-1]
        if(frames[0].input.length){
          contextList(history,f,swap.checked)
          liveCount.textContent=f?.seen?'Last model input · '+f.seen+' items':'No model input yet'
        }
        progress.setAttribute('aria-valuetext','Step '+(index+1)+' of '+frames.length+' · '+frames[index].name)
      }
      const elapsed=index+position
      progress.value=Math.round(elapsed*1000)
      progress.style.setProperty('--played',(elapsed*100/frames.length)+'%')
    }
    function tick(now){
      if(!running)return
      const dt=Math.max(0,now-previous)
      previous=now
      position=Math.min(1,position+dt*Number(speed.value)/5000)
      if(position===1 && auto && index<last){
        index++
        position=0
        updateDetails()
      }
      draw()
      if(position===1||(!auto&&position>=.8)){
        position=1
        draw()
        pause()
      }else request=requestAnimationFrame(tick)
    }
    function start(continuous){
      stopActive?.()
      stopActive=pause
      running=true
      auto=continuous
      previous=performance.now()
      buttonTitle(play,'Pause')
      request=requestAnimationFrame(tick)
    }
    function playFromHere(){
      if(position===1){
        if(index===last)index=0
        position=0
        updateDetails()
        draw()
      }
      start(true)
    }
    function go(i,animate=true){
      pause()
      index=Math.max(0,Math.min(last,i))
      position=animate&&!reduced.matches?0:1
      updateDetails()
      draw()
      if(position===0)start(false)
      else pause()
    }
    pane.addEventListener('choose',e=>go(e.detail))
    progress.addEventListener('keydown',e=>{
      const target={ArrowRight:index+1,ArrowLeft:index-1,Home:0,End:last}[e.key]
      if(target!==undefined){e.preventDefault();go(target,false)}
    })
    progress.oninput=()=>{
      pause()
      const exact=Number(progress.value)/1000
      index=Math.min(last,Math.floor(exact))
      position=exact-index
      updateDetails()
      draw()
      pause()
    }
    document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()})
    reduced.addEventListener?.('change',()=>go(index,false))
    let openBeforePrint
    window.addEventListener('beforeprint',()=>{pause();if(dialog.open)dialog.close();openBeforePrint=transcript.open;transcript.open=true})
    window.addEventListener('afterprint',()=>{transcript.open=openBeforePrint})
    go(0,false)
  }
  document.querySelectorAll('section.motion').forEach(enhance)
})()
