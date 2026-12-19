// All views share the same ordered transcript, including the no-script reader.
// Geometry uses SVG user units. Only playback changes, never the actor layout.
;(() => {
  const reduced = matchMedia('(prefers-reduced-motion: reduce)')
  const clamp = t => Math.max(0, Math.min(1, t))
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

  // Theme colors are inherited by both SVGs, including gradients, arrowheads
  // and active packets. Every illustration is accompanied by the actor's name.
  const pen=name=>'var(--d-'+name+')'
  const ink=pen('ink'), quiet=pen('quiet'), paper=pen('paper'), rule=pen('rule')
  const blue=pen('blue'), green=pen('green'), purple=pen('purple'), alert=pen('alert')

  function paint(board,id){
    const defs=svg(board,'defs')
    const fill=name=>'url(#'+id+'-'+name+')'
    for(const [name,stops] of Object.entries({
      enamel:['ridge','enamel','rim'],screen:['sky','ocean'],page:['sheet','paper-edge'],
      metal:['pearl','metal'],sea:['foam','lagoon'],iris:['lilac','iris'],
      local:['back','local'],provider:['back','provider']
    })){
      const g=svg(defs,'linearGradient',{id:id+'-'+name,x1:0,y1:0,x2:.55,y2:1})
      stops.forEach((v,j)=>svg(g,'stop',{offset:j/(stops.length-1),'stop-color':pen(v)}))
    }
    for(const [name,color] of [['shine','shine'],['receive','success'],['heat','heat']]){
      const g=svg(defs,'radialGradient',{id:id+'-'+name})
      for(const [offset,opacity] of [[0,.76],[.55,.29],[1,0]]){
        svg(g,'stop',{offset,'stop-color':pen(color),'stop-opacity':opacity})
      }
    }
    const grid=svg(defs,'pattern',{id:id+'-grid',width:18,height:18,patternUnits:'userSpaceOnUse'})
    circle(grid,2,2,.95,rule,{opacity:.28})
    return fill
  }

  // Small original illustrations show concrete objects. The documents, plug,
  // controller, chip and books distinguish the roles even without color.
  function illustrate(g,name,fill){
    attr(g,{'stroke-linecap':'round','stroke-linejoin':'round'})
    const edge=pen('outline'), snow=pen('snow'), teal=pen('foam')
    const metal=fill('metal'), panel=fill('enamel'), sheet=fill('page'), screen=fill('screen')
    const stroke=(d,c=edge,w=2.2)=>path(g,d,c,w)
    const shape=(d,f,c=edge,w=1.8)=>path(g,d,c,w,f)
    const tile=(x,y,w,h,r,f,c=edge,s=1.8)=>rect(g,x,y,w,h,r,f,{stroke:c,'stroke-width':s})
    const dot=(x,y,r,f,c=edge,s=1.8)=>circle(g,x,y,r,f,{stroke:c,'stroke-width':s})
    const shadow=()=>{
      for(let j=0;j<4;j++)svg(g,'ellipse',{cx:1,cy:39,rx:52-5*j,ry:9-1.6*j,fill:pen('shadow'),opacity:.105})
    }
    const glass=(x,y)=>{
      const lens=group(g,x,y)
      path(lens,'M9 10L23 24',edge,10)
      path(lens,'M9 10L23 24',pen('iris'),6)
      circle(lens,0,0,18,fill('sea'),{stroke:edge,'stroke-width':2.5})
      circle(lens,0,0,13,pen('lens'),{stroke:snow,'stroke-width':1.5})
      path(lens,'M-9 0Q-8 -7 -1 -9',snow,3)
    }
    const page=(x,y,tag)=>{
      const p=group(g,x,y)
      path(p,'M-26 -34H9L25 -18V34H-26Z',edge,2,sheet)
      path(p,'M9 -34V-18H25',edge,1.8,metal)
      if(tag){
        rect(p,-33,-11,48,23,4,fill('enamel'))
        label(p,-9,6,tag,16,snow,800)
        path(p,'M-17 20H13M-17 26H5',pen('ocean'),2)
      } else {
        for(let i=0;i<4;i++)path(p,'M-16 '+(-8+i*10)+'h'+(i===3?17:31),pen('ocean'),2.8)
      }
    }
    const laptop=()=>{
      shape('M-42 -27L-36 -35H40Q47 -35 47 -28V19L42 26H-39Z',panel)
      tile(-42,-33,84,59,6,metal)
      tile(-37,-28,74,49,3,screen,edge,1.4)
      shape('M-36 19L-36 -27H10L-12 19Z',snow,'none').setAttribute('opacity',.12)
      shape('M-42 24H42L51 32Q50 37 44 37H-44Q-50 37 -51 32Z',metal)
      stroke('M-47 32H47',edge,1.4)
      stroke('M-10 29H10',pen('ocean'),3)
    }
    const rack=()=>{
      for(const y of [-21,0,21]){
        shape('M-34 '+(y-5)+'l13 -11h62l-8 12Z',metal)
        shape('M30 '+(y-5)+'l13 -11v16l-13 12Z',fill('iris'))
        tile(-36,y-6,69,18,5,panel)
        stroke('M-29 '+(y-4)+'h54',pen('pearl'),1.2)
        stroke('M-26 '+(y+3)+'h22',snow,2.7)
        dot(27,y+3,3,teal,'none')
        dot(17,y+3,2.3,snow,'none')
      }
    }
    const lock=(x,y)=>{
      stroke('M'+(x-10)+' '+y+'v-8a10 10 0 0 1 20 0v8',edge,8)
      stroke('M'+(x-10)+' '+y+'v-8a10 10 0 0 1 20 0v8',pen('pearl'),3)
      tile(x-18,y-2,36,28,5,fill('sea'))
      dot(x,y+9,4,edge,'none')
      stroke('M'+x+' '+(y+9)+'v8',edge,4)
    }
    shadow()
    if(name==='User'){
      dot(0,-16,18,sheet)
      shape('M-18 -14Q-23 -37 1 -37Q20 -34 18 -15L6 -24Q-2 -15 -18 -14Z',panel)
      shape('M-34 34Q-31 6 -10 6L0 17 10 6Q31 6 34 34Z',panel)
      stroke('M-10 6L0 17 10 6',teal,3)
    }else if(name==='LLM'){
      for(const x of [-21,-7,7,21]){
        stroke('M'+x+' -39v10M'+x+' 29v10M-42 '+x+'h10M32 '+x+'h10',edge,4)
      }
      tile(-31,-28,68,64,10,fill('iris'))
      tile(-34,-32,68,64,10,metal)
      tile(-28,-26,56,52,7,fill('iris'))
      label(g,0,6,'LLM',20,snow,830)
      shape('M12 -43H48Q53 -43 53 -37V-19Q53 -13 48 -13H29L19 -5V-13H12Q8 -13 8 -19V-37Q8 -43 12 -43Z',sheet)
      for(const x of [20,30,40]) dot(x,-28,2.7,edge,'none')
    }else if(['Hosted search','Reference server'].includes(name)){
      shape('M-45 -25Q-24 -32 -3 -20Q17 -32 38 -25V31Q20 25 -3 36Q-25 25 -45 31Z',panel)
      shape('M-40 -32Q-22 -37 -3 -26Q15 -37 34 -32V23Q14 19 -3 29Q-22 19 -40 23Z',sheet)
      stroke('M-3 -26V28',edge,1.5)
      for(const y of [-20,-10,0,10])stroke('M-32 '+y+'q11 -2 21 3M5 '+(y+3)+'q10 -5 21 -3',pen('ocean'),2)
      glass(22,9)
    }else if(['Assembly Inspector','Inspector'].includes(name)){
      shape('M-52 -24L-10 -38 4 25 -37 36Z',panel)
      page(-13,-3,'DLL')
      glass(19,10)
    }else if(name==='Agent harness'||name==='Host'){
      laptop()
      stroke('M-36 -16H36',snow,1.4)
      for(const x of [-29,-22,-15])dot(x,-22,1.7,snow,'none')
      for(const [y,x] of [[-8,-10],[2,4],[12,-17]]){
        stroke('M-28 '+y+'H17',snow,2)
        dot(x,y,3.8,teal,edge,1)
      }
      shape('M17 0L45 16 32 19 39 33 31 37 24 22 15 31Z',sheet)
    }else if(name==='Input builder'){
      page(6,-6,'')
      page(-9,2,'')
      dot(23,16,17,fill('sea'))
      stroke('M14 16h18M23 7v18',edge,4)
    }else if(name==='Inference service'||name==='MCP endpoint'){
      rack()
      // One incoming request can be routed to either of two operations.
      tile(-33,-39,65,46,7,screen)
      stroke('M-23 -16H-5L6 -28H22M-5 -16L6 -4H22M16 -34L23 -28 16 -22M16 -10L23 -4 16 2',snow,3.7)
    }else if(name==='Report shelf'||name==='Read-only share'){
      shape('M-44 30V-25H-9L0 -16H41V30Z',metal)
      page(0,-5,'')
      shape('M-43 34L-38 -6H46L39 34Z',fill('sea'))
      if(name==='Read-only share')lock(22,8)
      else stroke('M-16 7H16M-16 17H5',edge,3)
    }else if(name==='Persistent store'){
      for(const y of [16,-7,-29]){
        shape('M-36 '+y+'v16a36 10 0 0 0 72 0v-16Z',panel)
        svg(g,'ellipse',{cx:0,cy:y,rx:36,ry:10,fill:metal,stroke:edge,'stroke-width':2})
        dot(23,y+16,2.5,teal,'none')
      }
    }else if(name==='OS policy'||name==='Isolated worker'){
      shape('M0 -39L35 -25V-9Q34 24 0 39Q-34 24 -35 -9V-25Z',panel)
      if(name==='OS policy')lock(0,-6)
      else stroke('M-17 0l11 12 23 -26',teal,7)
    }else if(name==='Shell sandbox'){
      laptop()
      stroke('M-25 -14l11 10 -11 10M-9 8H5',teal,4)
      lock(23,6)
    }else if(name==='Diagnostic reader'){
      page(-2,-3,'LOG')
      glass(25,11)
    }else if(name==='Output pipe'){
      tile(-40,-20,80,40,9,metal)
      svg(g,'ellipse',{cx:34,cy:0,rx:11,ry:21,fill:panel,stroke:edge,'stroke-width':2})
      stroke('M-49 0H10M0 -10L10 0 0 10',pen('ocean'),5)
    }else if(name==='Worker'||name==='New worker'||name==='Task service'){
      page(-12,-3,'')
      for(const y of [-12,0,12])stroke('M-28 '+y+'l4 4 7 -8',pen('ocean'),2.5)
      dot(17,11,23,panel)
      if(name==='Task service')stroke('M17 -3V11L28 17',snow,4)
      else shape('M11 -1L31 11 11 23Z',teal,'none')
      if(name==='New worker')stroke('M-1 -5Q15 -22 34 -6M32 -16L35 -5 24 -3',green,4)
    }else if(name==='Caller'||name.toLowerCase().includes('client')){
      laptop()
      stroke('M-27 -12H17M10 -19L18 -12 10 -5M13 6H-27M-20 0L-28 6 -20 12',snow,3.8)
      // A connector marks a client that talks to another process.
      stroke('M24 33H51Q55 33 55 27',edge,5)
      shape('M9 14V2H39V14Q38 26 24 26Q10 26 9 14Z',fill('sea'))
      stroke('M16 1V-9M32 1V-9M24 26V33',edge,4.2)
    }else rack()
  }

  // Coordinates describe placement only. Connections come exclusively from
  // the transcript. A disconnected pair of transports stays disconnected.
  function topology(key){
    const pair=[[160,98],[960,98]]
    const local=[[183,115],[183,305],[183,495],[576,115]], llm=[937,115]
    const branch=[[176,112],[560,112],[944,264]]
    const sites={
      chain:[576,[...local,[576,305],llm]],agent:[576,[...local,llm]],
      context:[452,[[177,291],[560,104],[560,291],[943,291]]],
      rpc:[187,pair],discover:[187,pair],listen:[187,pair],
      stdio:[356,branch],cancel:[356,branch],lost:[356,branch],
      http:[393,[[226,112],[894,112],[226,306],[894,306]]],
      tasks:[576,[[260,115],[260,495],[260,305],[860,305],[860,115],[860,495]]],
      multiple:[576,[[560,115],[259,305],[259,495],[861,305],[861,495]]],
      sandbox:[576,[[168,305],[560,115],[560,305],[560,495],[948,305],[948,495]]]
    }
    return sites[key]
  }
  function connection(points,a,b){
    const [x,y]=points[a],[u,v]=points[b]
    if(y===v){
      const s=Math.sign(u-x)
      return [[x+s*63,y],[u-s*63,v]]
    }
    if(x===u){
      return [[x,y+(y<v?83:-51)],[u,v+(v>y?-51:83)]]
    }
    // A bend goes around the outside of a branch, never through an
    // unrelated participant. Both directions use the same path.
    const bottomFirst=y>v
    const [lx,ly,rx,ry]=bottomFirst?[u,v,x,y]:[x,y,u,v]
    const direction=Math.sign(rx-lx)
    // The isolated worker has two destinations. Route the read between
    // them, not through the OS-policy actor.
    if(lx===948){
      const read=[[lx-63,ly],[754,ly],[754,ry-25],[rx+63,ry-25]]
      return bottomFirst?read.reverse():read
    }
    const chain=lx===168
      ? [[lx,ly+83],[lx,ry],[rx-63*direction,ry]]
      : [[lx+63*direction,ly],[rx,ly],[rx,ry-51]]
    return bottomFirst?chain.reverse():chain
  }
  function track(points){
    const [a,b,c]=points
    if(points.length===4){
      const d=points[3],sx=Math.sign(b[0]-a[0]),sy=Math.sign(c[1]-b[1])
      return 'M'+a+'H'+(b[0]-16*sx)+'Q'+b+' '+b[0]+' '+(b[1]+16*sy)+
        'V'+(c[1]-16*sy)+'Q'+c+' '+(c[0]+16*sx)+' '+c[1]+'L'+d
    }
    if(!c) return 'M'+a+'L'+b
    const near=(v,i)=>b[i]+Math.sign(v-b[i])*Math.min(23,Math.abs(v-b[i])/2)
    return 'M'+a+'L'+a.map(near)+'Q'+b+' '+c.map(near)+'L'+c
  }

  function diagram(container,key,actors,frames,notation){
    const {executions,packets,asynchronous}=notation
    const pair=actors.length===2, investigation=key==='chain'||key==='agent'
    const loop=investigation||key==='context'
    const w=1120,[mapEnd,points]=topology(key)
    const header=mapEnd+80
    const board=svg(container,'svg',{viewBox:'0 0 '+w+' '+header,class:'flow-chart',
      'aria-hidden':'true',focusable:'false'})
    const fill=paint(board,'scene-'+key)
    const sequence=svg(container,'svg',{class:'order-chart','aria-hidden':'true',focusable:'false'})
    const zone=(x,y,width,h,name,shade='local')=>{
      rect(board,x,y,width,h,16,fill(shade),{stroke:pen('divider'),'stroke-width':1.4})
      rect(board,x,y,width,h,16,fill('grid'))
      if(name)label(board,x+23,y+32,name,20,shade==='local'?blue:green,750,'start','zone')
    }
    if(investigation){
      zone(10,9,353,mapEnd-4,'PRACTICE COMPUTER')
      zone(375,9,735,key==='chain'?388:222,'LLM PROVIDER','provider')
    }else if(key==='http'){
      zone(10,8,1100,189,'LEGACY HTTP + SSE')
      zone(10,201,1100,194,'STREAMABLE HTTP','provider')
    }else{
      zone(10,8,1100,mapEnd-4,{
        context:'BUILDING THE MODEL INPUT',stdio:'STANDARD STREAMS',cancel:'CANCELLATION',
        lost:'SAVING REPORTS',tasks:'DURABLE TASKS',multiple:'TWO MCP SERVERS',sandbox:'ACCESS BOUNDARIES'
      }[key])
    }

    const tracks=group(board,0,0,'connections')
    const links=new Set()
    for(const {a,b} of frames){
      const id=[a,b].sort().join('-')
      if(links.has(id))continue
      links.add(id)
      path(tracks,track(connection(points,a,b)),pen('link'),3,'none',{'data-link':id})
    }
    const people=actors.map(([name,heading],i)=>{
      const [x,y]=points[i], g=group(board,x,y,'actor')
      g.dataset.name=name
      const glow=svg(g,'ellipse',{cx:0,cy:0,rx:112,ry:84,opacity:0})
      const pulse=circle(g,0,0,50,'none',{opacity:0,'stroke-width':3})
      const work=group(g,0,0,'processing')
      circle(work,0,0,53,'none',{stroke:'currentColor','stroke-width':4,
        'stroke-dasharray':'84 24 12 45','stroke-linecap':'round'})
      const light=group(g,0,0,'device')
      const casting=group(light)
      if(name!=='User') attr(casting,{transform:'translate(0 -2) scale(1.09)'})
      illustrate(casting,name,fill)
      const title=label(g,0,72,heading,pair?29:25,ink,710)
      return {g,glow,pulse,work,light,title}
    })
    // An always visible legend records the difference between accumulated
    // evidence and the last input actually delivered to the model.
    const max=Math.max(...frames.map(f=>f.input.length))
    const counts=group(board,0,0,'counts')
    const counter=(x,y,title,color,width)=>{
      const meter=group(counts,x,y)
      const t=label(meter,0,8,'',23,ink,690,'start')
      const pitch=width/max
      const bars=Array.from({length:max},(_,i)=>rect(meter,252+i*pitch,-9,pitch-6,19,4,rule))
      return total=>{
        t.textContent=title+'  '+total
        bars.forEach((s,i)=>attr(s,{fill:i<total?color:pen('meter')}))
      }
    }
    let logical,last,modelEvidence
    if(investigation){
      const x=414,y=429
      const helper=group(board,key==='agent'?416:762,key==='agent'?244:221,'role-note')
      label(helper,0,29,'LAST INFERENCE',19,green,810,'start','zone')
      modelEvidence=[0,1,2].map(n=>label(helper,0,63+n*31,'',23,ink,610,'start'))
      rect(counts,375,410,735,170,15,pen('rail'),{stroke:pen('divider'),'stroke-width':1.4})
      logical=counter(x,y+30,'Logical context',purple,406)
      last=counter(x,y+88,'Last model input',green,406)
    }else if(loop){
      logical=counter(40,412,'Logical context',purple,251)
      last=counter(589,412,'Last model input',green,251)
    }
    const ribbon=group(board,0,mapEnd+12)
    rect(ribbon,0,0,w,68,0,pen('rail'))
    const phasePill=rect(ribbon,18,11,245,46,23,blue)
    const phase=label(ribbon,140,42,'',20,pen('on'),780,'middle','phase')
    const operation=label(ribbon,286,43,'',25,ink,680,'start','operation')
    const stepNumber=label(ribbon,1095,43,'',21,quiet,670,'end','progress-count')
    const kind=(f,i)=>f.kind==='lost'?'lost':f.kind==='reply'?'reply':
      f.kind==='signal'||asynchronous.includes(i+1)?'async':'call'
    const routeColor=f=>f.kind==='lost'||f.kind==='reject'?alert:f.kind==='reply'?green:
      kind(f,frames.indexOf(f))==='async'?purple:blue
    function arrow(parent,coords,type,detail=false){
      const list=coords.map(p=>[...p])
      const end=list.at(-1),prev=list.at(-2)
      const dx=end[0]-prev[0],dy=end[1]-prev[1]
      const angle=Math.atan2(dy,dx)
      if(type==='lost'){
        const offset=Math.min(detail?31:44,Math.hypot(dx,dy)*.44)
        end[0]-=offset*Math.sign(dx)
        end[1]-=offset*Math.sign(dy)
      }
      const line=path(parent,track(list),'currentColor',detail?4:2.6,'none',{'class':'message-line'})
      if(type==='reply'||(type==='lost'&&key==='lost'))attr(line,{'stroke-dasharray':'9 6'})
      const tip=group(parent,...end,'arrowhead')
      tip.dataset.type=type
      const g=group(tip)
      attr(g,{transform:'rotate('+(angle*180/Math.PI)+')'})
      if(type==='lost'){
        path(g,'M-20 -7L-7 0 -20 7','currentColor',2.8)
        circle(g,0,0,7,ink)
      }
      else path(g,'M-15 -7L0 0 -15 7'+(type==='call'?'Z':''),'currentColor',
                type==='call'?1:3,type==='call'?'currentColor':'none',{'stroke-linejoin':'round'})
      return line
    }

    // UML lifelines have their own fixed column order. The network above can
    // branch freely. The two views share the same sender and receiver keys.
    const n=actors.length
    const base=pair?86:n>=5?62:70
    const lane=i=>pair?points[i][0]:61+(w-75)*(i+.5)/n
    const top=129
    const side=8
    const outer=rect(sequence,6,6,w-12,0,0,paper,{stroke:rule,'stroke-width':1.5})
    const frameName={context:'LLM input',agent:'Local inspection',chain:'Combined tool loop',
      rpc:'Concurrent requests',discover:'Tool discovery',stdio:'Standard streams',
      cancel:'Cancellation',lost:'Retry after loss',listen:'Subscriptions',http:'HTTP transports',
      tasks:'Task recovery',multiple:'Server selection',sandbox:'Process isolation'}[key]
    path(sequence,'M6 6H365V29L347 47H6Z',rule,1.7,pen('rail'))
    label(sequence,22,34,'sd',23,ink,840,'start')
    label(sequence,62,34,frameName,22,ink,650,'start')
    const keyline=group(sequence,406,26,'uml-key')
    for(const [x,type,text,color] of [[0,'call','Call',blue],[144,'async','Async',purple],[320,'reply','Reply',green]]){
      const example=group(keyline,x,0)
      attr(example,{color})
      arrow(example,[[0,0],[53,0]],type)
      label(example,63,7,text,20,ink,630,'start')
    }
    rect(keyline,485,-12,13,26,0,pen('bar'),{stroke:blue,'stroke-width':2})
    label(keyline,511,7,'Execution',20,ink,630,'start')
    const highlights=group(sequence,0,0,'highlights')
    const ladder=group(sequence,0,0,'lifelines')
    const wrap=(value,maxChars)=>{
      if(value.length<=maxChars)return [value]
      const cuts=[...value.matchAll(/ /g)].map(m=>m.index)
      const mid=cuts.sort((a,b)=>Math.abs(a-value.length/2)-Math.abs(b-value.length/2))[0]
      return mid?[value.slice(0,mid),value.slice(mid+1)]:[value]
    }
    const metrics=[]
    const fitted=(root,x,y,value,size,width,color,weight,cls)=>{
      const el=label(root,x,y,value,size,color,weight,'middle',cls)
      // No font measurement on detached or hidden chapters. Constrain only
      // labels that actually overflow once their font metrics are available.
      const fit=()=>{
        el.removeAttribute('textLength')
        if(el.getComputedTextLength()>width)
          attr(el,{textLength:width,lengthAdjust:'spacingAndGlyphs'})
      }
      metrics.push(fit)
      return el
    }
    const columns=actors.map(([,heading],i)=>{
      const x=lane(i),width=pair?256:Math.min(272,(w-75)/n-12)
      const head=rect(ladder,x-width/2,58,width,61,1,pen('rail'),{stroke:rule,'stroke-width':2,class:'participant'})
      const lines=wrap(heading,width/12)
      lines.forEach((v,j)=>fitted(ladder,x,96+(j-(lines.length-1)/2)*23,v,pair?24:20,width-10,ink,720,'participant-name'))
      const line=path(ladder,'',pen('lifeline'),1.8,'none',{'stroke-dasharray':'7 6',class:'lifeline'})
      const spans=executions[i].map(([start,end])=>{
        const bar=rect(ladder,x-side,0,side*2,0,0,pen('bar'),{stroke:pen('bar-edge'),'stroke-width':1.8,
          class:'activation','data-start':start,'data-end':end,'data-lane':i})
        return {start,end,bar}
      })
      return {head,line,spans}
    })
    const rows=frames.map((f,i)=>{
      const g=group(sequence,0,0,'event-row')
      const row=group(highlights,0,0)
      const band=rect(row,8,0,w-16,0,0,'transparent',{class:'band'})
      const edge=rect(row,8,0,6,0,0,routeColor(f))
      const marker=circle(g,41,0,pair?21:17,'none')
      const number=label(g,41,pair?8:7,i+1,pair?22:18,quiet,720,'middle','step-number')
      const dir=Math.sign(f.b-f.a),x=lane(f.a)+side*dir,dest=lane(f.b)-side*dir
      const type=kind(f,i)
      const line=arrow(g,[[x,0],[dest,0]],type)
      const width=Math.abs(dest-x)-22
      const size=pair?27:n>=5?18.5:22
      const parts=wrap(f.label,width/(size*.56))
      // Give a long, undivided identifier enough room over its own arrow.
      const text=group(g,0,0,'message-label')
      parts.forEach((v,j)=>{
        const el=fitted(text,(x+dest)/2,-12-(parts.length-1-j)*(size+1),v,size,width,ink,610,'verb')
        attr(el,{'paint-order':'stroke',stroke:paper,'stroke-width':2.8,'stroke-linejoin':'round'})
      })
      // A folded UML comment explains the selected action in the unused
      // part of the row. Its dotted connector has no arrowhead.
      const left=Math.min(x,dest),right=Math.max(x,dest)
      // Keep notes beside their message without covering any active bar.
      // A call can span the whole local group on its way to the provider.
      let min=75, max=w-24
      executions.forEach((spans,j)=>{
        if(j===f.a || j===f.b || !spans.some(([l,r])=>l<=i+1 && i+1<=r))return
        if(lane(j)<left)min=Math.max(min,lane(j)+22)
        if(lane(j)>right)max=Math.min(max,lane(j)-22)
      })
      const before=left-min>=330&&(dir<0||max-right<330)
      const space=(before?left-min:max-right)-50
      let note
      if(space>=280){
        const width=Math.min(space,364)
        const nx=before?left-width-50:right+50
        note=group(g,nx,-44,'action-note')
        const lineStart=before?width:0, lineEnd=(before?left-9:right+9)-nx
        path(note,'M'+lineStart+' 31L'+lineEnd+' 44',quiet,1.8,'none',{'stroke-dasharray':'3 5'})
        path(note,'M0 0H'+(width-14)+'l14 14V50H0Z',routeColor(f),1.5,pen('paper'))
        path(note,'M'+(width-14)+' 0v14h14',routeColor(f),1.5,pen('source'))
        const who=f.kind==='lost'?'Interrupted':actors[f.b][0]===f.to?actors[f.b][1]:f.to
        fitted(note,width/2,20,who,17,width-36,routeColor(f),780,'note-actor')
        fitted(note,width/2,41,f.operation,18,width-14,ink,620,'note-action')
      }
      const hit=rect(g,0,0,w,0,0,'transparent',{class:'hit'})
      hit.addEventListener('click',()=>container.dispatchEvent(new CustomEvent('choose',{detail:i})))
      return {g,row,band,edge,marker,number,line,text,note,hit}
    })
    const logicalH=top+base*frames.length+18
    container.style.setProperty('--diagram-size',(w/16)+'rem')
    container.style.setProperty('--fit-width',(100*w/(header+logicalH))+'cqh')
    // Extra height in a wide view is used to separate events vertically.
    // The font, lifeline columns and activation endpoints stay aligned.
    let spacing
    function resize(){
      const stage=container.closest('.sequence')
      if(metrics.length&&sequence.isConnected&&sequence.clientWidth>0){
        for(const fit of metrics)fit()
        metrics.length=0
      }
      const split=!pair&&stage.classList.contains('fit')&&stage.dataset.layout==='split'
      const available=split&&sequence.clientWidth?sequence.clientHeight*w/sequence.clientWidth:logicalH
      const pitch=Math.max(base,Math.min(210,(available-top-18)/frames.length))
      if(spacing===pitch)return
      spacing=pitch
      const height=top+frames.length*pitch+18
      attr(sequence,{viewBox:'0 0 '+w+' '+height})
      attr(outer,{height:height-12})
      const gap=Math.min(42,12+(pitch-base)*.3)
      const lineY=i=>top+(i+1)*pitch-gap
      rows.forEach(({g,row,band,edge,hit,number,marker},i)=>{
        const y=lineY(i)
        attr(g,{transform:'translate(0 '+y+')'})
        attr(row,{transform:'translate(0 '+y+')'})
        for(const item of [hit,edge,band])attr(item,{y:gap+1-pitch,height:pitch-1})
        attr(marker,{cy:gap-pitch/2})
        attr(number,{y:gap+(pair?8:7)-pitch/2})
      })
      columns.forEach(({line,spans},i)=>{
        attr(line,{d:'M'+lane(i)+' 119V'+(height-10)})
        for(const {bar,start,end} of spans){
          const y=lineY(start-1)-(frames[start-1].a===i?pitch*.56:0)
          const bottom=lineY(end-1)+(start===end||frames[end-1].a!==i?Math.min(gap+8,pitch*.45):0)
          attr(bar,{y,height:bottom-y})
        }
      })
    }
    if(window.ResizeObserver&&!pair)new ResizeObserver(resize).observe(sequence)

    const link=group(board,0,0,'active-route')
    const moving=group(board,0,0,'data-stream')
    const particles=[moving,sequence].map((where,i)=>{
      const p=group(where,0,0,'data-pulse')
      const trail=path(p,'','currentColor',i?4:6,'none',{'stroke-linecap':'round'})
      const glow=circle(p,0,0,i?14:22,fill('shine'))
      const core=circle(p,0,0,i?4.6:6,'currentColor',{stroke:paper,'stroke-width':2})
      return {p,trail,glow,core}
    })
    const packet=group(moving,0,0,'carrier')
    const plate=rect(packet,-60,-18,120,36,13,blue,{stroke:paper,'stroke-width':2})
    const content=label(packet,0,7,'',21,pen('on'),720)
    let selected,frame,previousPhase,lines,span,vertical
    function set(i,byId){
      selected=i
      frame=frames[i]
      previousPhase=''
      const tone=routeColor(frame),broken=frame.kind==='lost'
      stepNumber.textContent=(i+1)+' / '+frames.length
      people.forEach(({g,glow,title},j)=>{
        const source=j===frame.a, target=j===frame.b
        const hue=source?blue:target?(broken||frame.kind==='reject'?alert:green):quiet
        attr(g,{class:'actor'+(source?' sending':target?' receiving':''),color:hue})
        attr(glow,{fill:fill(source?'shine':hue===alert?'heat':'receive'),opacity:source||target?1:0})
        attr(title,{fill:source||target?hue:ink,'font-weight':source||target?800:650})
        const column=columns[j]
        attr(column.head,{stroke:source||target?hue:rule,fill:source?pen('source'):target?pen(broken?'warning':'target'):pen('rail'),
          'stroke-width':source||target?3:1.75})
        for(const {bar,start,end} of column.spans){
          const here=start<=i+1&&i+1<=end
          const color=here?(source||target?hue:blue):pen('bar-edge')
          attr(bar,{fill:here&&(source||target)?hue:pen('bar'),stroke:color})
        }
      })
      rows.forEach(({g,band,edge,number,marker,text,note},j)=>{
        const active=j===i, past=j<i, accent=routeColor(frames[j])
        g.dataset.status=active?'current':past?'past':'future'
        const field=active?pen('focus-row'):paper
        attr(band,{fill:field})
        attr(g,{color:accent})
        attr(number,{fill:active?pen('on'):past?green:quiet})
        attr(marker,{fill:active?accent:past?pen('target'):pen('rail')})
        for(const word of text.children)attr(word,{fill:active?accent:ink,stroke:field,'font-weight':active?740:610})
        attr(edge,{opacity:active?1:0})
        if(note)attr(note,{visibility:active?'visible':'hidden'})
      })
      for(const path of tracks.children){
        const selectedLink=[frame.a,frame.b].sort().join('-')
        attr(path,{visibility:path.dataset.link===selectedLink?'hidden':'visible'})
      }
      const route=connection(points,frame.a,frame.b)
      vertical=route.length===2&&route[0][0]===route[1][0]
      link.replaceChildren()
      attr(link,{color:tone,'data-from':frame.a,'data-to':frame.b})
      const active=arrow(link,route,kind(frame,i),true)
      circle(link,...route[0],5.5,tone)
      rows[i].g.append(particles[1].p)
      lines=[active,rows[i].line].map(p=>({p,length:p.getTotalLength()}))
      for(const {p} of particles)attr(p,{color:tone})
      content.textContent=byId?'Result and ID':packets[i]
      span=Math.ceil(content.getComputedTextLength())+32
      attr(plate,{x:-span/2,width:span,fill:tone})
      board.dataset.step=i+1
    }
    function flow(j,progress){
      const {p,length}=lines[j], {trail,glow,core}=particles[j]
      const head=length*progress
      const point=d=>p.getPointAtLength(Math.max(0,d))
      const pos=point(head)
      const size=Math.min(clamp(progress*9),clamp((1-progress)*8))
      if(j===0){
        // Near a vertical branch the packet label travels alongside the edge.
        // On a horizontal link it grows out of the sender and clears the tip.
        const space=vertical?18:span*.5
        const amp=vertical?Math.min(size,clamp(progress*3.4),clamp((1-progress)*3.4)):
          Math.min(size,clamp(head/(space+4)),clamp((length-head-12)/(space+2)))
        const dx=vertical?(pos.x>w*.7?-1:1)*(span/2+16):0
        attr(packet,{opacity:amp,transform:'translate('+(pos.x+dx)+' '+pos.y+') scale('+amp+')'})
      }
      const tail=Math.min(68,length*.33)*size
      let d=''
      for(let n=0;n<10;n++){
        const pt=point(head-n*tail/9)
        d+=(n?' L':'M')+pt.x+' '+pt.y
      }
      attr(trail,{d,opacity:size*.85})
      for(const dot of [glow,core])attr(dot,{cx:pos.x,cy:pos.y,opacity:size})
    }
    function draw(t){
      const broken=frame.kind==='lost',bad=broken||frame.kind==='reject'
      const part=t<.16?0:t<.54?1:t<.79?2:3
      const phaseName=['source','transfer','process','settled'][part]
      if(previousPhase!==phaseName){
        previousPhase=board.dataset.phase=phaseName
        phase.textContent=['PREPARING','IN TRANSIT',broken?'INTERRUPTED':'PROCESSING',
          broken?(key==='tasks'?'ROLLED BACK':'UNDELIVERED'):bad?'REJECTED':'RESULT'][part]
        const hue=part<2?blue:bad?alert:green
        attr(phasePill,{fill:hue})
        operation.textContent=[frame.label,frame.from+' → '+frame.to,frame.operation,frame.state][part]
        operation.removeAttribute('textLength')
        if(operation.getComputedTextLength()>685)attr(operation,{textLength:685,lengthAdjust:'spacingAndGlyphs'})
        if(loop){
          const status=part===3?frame:frames[selected-1]
          logical(status?.input.length||0)
          last(status?.seen||0)
          if(modelEvidence){
            const seen=status?.seen||0
            const hasDLL=status?.delivered.some(item=>item.kind==='inspection')
            const hasDocs=status?.delivered.some(item=>item.kind==='reference')
            const evidence=hasDLL?['Both signatures','from Atlas are','in the model input.']:
              hasDocs?['The LLM has the','definition. It lacks','the signatures.']:
              seen?['The question and','tool descriptions','are in the input.']:
                ['The LLM has yet','to receive its','first input.']
            modelEvidence.forEach((row,i)=>row.textContent=evidence[i])
          }
        }
        for(const actor of people){
          attr(actor.work,{opacity:0})
          attr(actor.light,{transform:'scale(1)'})
          attr(actor.pulse,{opacity:0})
        }
        for(const el of [moving,particles[1].p])attr(el,{visibility:part===1?'visible':'hidden'})
      }
      if(part===1){
        const p=(t-.16)/.38
        const travel=p*p*(3-2*p)
        flow(0,travel)
        flow(1,travel)
      }else if(part===0||part===2&&!broken){
        const u=part===0?t/.16:(t-.54)/.25
        const target=people[part===0?frame.a:frame.b]
        attr(target.pulse,{stroke:'currentColor',r:39+u*30,opacity:Math.sin(u*Math.PI)})
        attr(target.light,{transform:'scale('+(1+.08*Math.sin(u*Math.PI))+')'})
        attr(target.work,{opacity:Math.sin(u*Math.PI)**.45,transform:'rotate('+(320*u)+')'})
      }
      return phaseName
    }
    return {set,draw,resize,ratio:(header+logicalH)/w,
      description:()=>phase.textContent+' · '+operation.textContent}
  }

  function story(rows) {
    let input=[], seen=0, delivered=[]
    return rows.map(row=>{
      const {from:a,to:b,label,kind,operation,state,contextAction}=row.dataset
      const [from,to]=row.querySelector('.route').textContent.split(' → ')
      const changes=[...row.querySelectorAll('.addition')].map(e=>({text:e.textContent,kind:e.dataset.itemKind}))
      const name=row.querySelector('b').textContent
      if(contextAction==='compact') input=[]
      const start=input.length
      input=input.concat(changes)
      if(to==='LLM'){
        delivered=input
        seen=input.length
      }
      return {from,to,a:Number(a),b:Number(b),label,kind,operation,state,name,start,input,seen,delivered,contextAction,
        message:row.querySelector('samp').textContent,consequence:row.querySelector('p').textContent}
    })
  }
  function contextList(history,f,byId) {
    if(!f?.input.length) return history.replaceChildren()
    const list=dom('ol','')
    const continuation=f.contextAction==='continue'
    f.input.forEach((item,i)=>{
      const li=dom('li',i>=f.start?'fresh':'',item.text)
      if(i>=f.start) li.prepend(dom('b','','Added · '))
      if(f.to==='LLM'||f.contextAction==='initial'||
        (continuation&&(!byId||item.kind==='setting'||item.kind==='inspection'))){
        li.classList.add('carried')
        li.append(dom('b','',f.to==='LLM'?' · In model input':' · Sent'))
      } else if(continuation && byId) li.append(dom('b','',' · From the earlier response'))
      list.append(li)
    })
    history.replaceChildren(dom('strong','','Logical context · '+f.input.length+(f.input.length===1?' item':' items')),list)
  }

  const symbols={
    Light:'M12 2V4M12 20V22M2 12H4M20 12H22M5 5L6 6M18 18L19 19M5 19L6 18M18 6L19 5M12 7a5 5 0 1 1 0 10a5 5 0 1 1 0 -10',
    Dark:'M20 15A9 9 0 0 1 9 3 9 9 0 1 0 20 15Z',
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
  // The reader shares appearance settings, never playback or message data.
  // Some browsers isolate file URLs by path. Carry only the two enumerated choices across
  // same-folder chapter links in that case, never across download or web links.
  const layoutKey='assembly-inspector.diagram-layout.v1'
  const themeKey='assembly-inspector.diagram-theme.v1'
  const themes=['light','dark']
  let theme='light'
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
  function applyTheme(value,persist=false){
    if(!themes.includes(value))return
    theme=value
    document.documentElement.dataset.diagramTheme=value
    if(persist){
      try { localStorage.setItem(themeKey,value) } catch { canStore=false }
    }
    subscribers.forEach(update=>update(preference))
  }
  function restoreChoice(){
    let appearance='light'
    try {
      appearance=localStorage.getItem(themeKey)||'light'
      const value=localStorage.getItem(layoutKey)
      if(layouts.has(value)) preference=value
    } catch { canStore=false }
    const query=new URLSearchParams(location.search)
    const linked=query.get('diagramLayout')
    const carry=(localFile||!canStore)&&themes.includes(query.get('diagramTheme'))
    applyTheme(carry?query.get('diagramTheme'):appearance,carry)
    if((localFile||!canStore)&&layouts.has(linked)) saveChoice(linked)
    else subscribers.forEach(update=>update(preference))
  }
  restoreChoice()
  window.addEventListener('storage',e=>{
    if(e.key===themeKey)applyTheme(e.newValue||'light')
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
    url.searchParams.set('diagramTheme',theme)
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
    const continuation=frames.findIndex(f=>f.contextAction==='continue')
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
    frames.forEach((f,i)=>pick.add(new Option((i+1)+' / '+frames.length+'  ·  '+f.name,i)))
    pick.onchange=()=>go(Number(pick.value))
    commands.append(pick)
    const layoutLabel=dom('label','layout-choice')
    const layout=dom('select','arrangement')
    attr(layout,{'aria-label':'Diagram layout',title:'Use this layout for all diagrams'})
    layouts.forEach((name,key)=>layout.add(new Option(name,key)))
    layoutLabel.append(dom('span','','Layout'),layout)
    commands.append(layoutLabel)
    layout.onchange=()=>saveChoice(layout.value)
    const themeButton=make('Dark',()=>applyTheme(theme==='light'?'dark':'light',true))
    themeButton.className='ctrl-theme'
    const syncTheme=()=>{
      const next=theme==='light'?'Dark':'Light'
      buttonTitle(themeButton,next)
      attr(themeButton,{'aria-label':'Use '+next.toLowerCase()+' theme for all diagrams',
        title:'Use '+next.toLowerCase()+' theme for all diagrams'})
      stage.dataset.theme=theme
    }
    syncTheme()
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
    const scene=diagram(pane,key,actors,frames,JSON.parse(root.dataset.notation))
    const caption=dom('div','readout')
    caption.tabIndex=0
    const status=dom('div','scene-status')
    attr(status,{'aria-live':'polite','aria-atomic':'true'})
    const heading=dom('strong','action-title')
    const summary=dom('div','step-summary')
    const route=dom('div','scene-route')
    const message=dom('samp','message')
    const activity=dom('p','receiver-action')
    const detail=dom('p','consequence')
    const liveCount=dom('p','last-seen')
    status.append(heading,route,activity,message,detail,liveCount)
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
      const wide=roomy && ((w>h*1.1 && (dialog.open||w*scene.ratio+unit*10>h)) ||
        (actors.length>2 && w>=unit*60 && w>h*.87))
      const split=preference==='split'||(preference==='auto'&&wide)
      stage.dataset.layout=split?'split':'stack'
      stage.style.setProperty('--reading-height',(frames.length>=13?65:frames.length>=8?49:42)+'cqw')
      stage.dataset.preference=preference
      layout.value=preference
      scene.resize()
      layout.title='Current layout · '+(split?'Side by side':'Stacked')+' · Applies to all diagrams'
      viewport.tabIndex=split&&w<unit*38?0:-1
    }
    for (const control of [layout,pick,speed,progress,swap]) control.setAttribute('autocomplete','off')
    subscribers.push(()=>{
      if(stage.dataset.theme!==theme)syncTheme()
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
      heading.textContent=(index+1)+' · '+f.name
      route.textContent=f.kind==='lost'?f.from+' × '+f.to+' · Interrupted':f.from+' → '+f.to
      const role=f.kind==='lost'?'Interruption':f.to
      activity.replaceChildren(dom('b','',role+' · '),document.createTextNode(f.operation))
      message.textContent=reference?'The app sends the earlier response ID, the new inspection result and the current instructions and tool settings.':f.message
      detail.textContent=reference?'The service uses the ID to retrieve the question and earlier tool requests. Compare the next LLM input with what the app would send if it repeated the full conversation.':f.consequence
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
