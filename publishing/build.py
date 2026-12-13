"""Rebuild a self-contained book from reviewed source and immutable reader checkpoints."""
from pathlib import Path
import hashlib, html, io, re, subprocess, sys, zipfile
import markdown
from lxml import html as dom
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name
from pygments.util import ClassNotFound

out = Path(sys.argv[1]) if len(sys.argv)>1 else Path('dist')
out.mkdir(exist_ok=True, parents=True)
plan = dom.parse('course/assembly-inspector-course-plan.html', parser=dom.HTMLParser(encoding='UTF-8'))
rows = plan.xpath('//section[@id="map"]//tr')[1:]
nav = plan.xpath('//nav//li')
assets = Path('.agents/skills/create-programming-tutorials/assets/reader-controls')
def asset(suffix): return (assets/('reader-controls.'+suffix)).read_text()
def git(*args): return subprocess.check_output(['git', *args])
stages = dict(line.split() for line in Path('publishing/checkpoints.txt').read_text().splitlines() if line.strip())
def files(rev):
    patterns = ['global.json','Directory.Build.props','Inspector.slnx','fixtures','tests','src','labs','RUN.md']
    return git('ls-tree','-r','--name-only',rev,'--',*patterns).decode().splitlines()
def pack(rev):
    return git('archive','--format=zip',rev,*files(rev))
(out/'START.zip').write_bytes(pack(stages['00']))
(out/'solution.zip').write_bytes(pack(list(stages.values())[-1]))
with zipfile.ZipFile(out/'stages.zip','w',zipfile.ZIP_DEFLATED) as z:
    for stage,rev in stages.items():
        with zipfile.ZipFile(io.BytesIO(pack(rev))) as inner:
            for name in inner.namelist():
                if not name.endswith('/'): z.writestr(('START' if stage=='00' else 'after-'+stage)+'/'+name,inner.read(name))
    z.write('publishing/checkpoints.txt','checkpoints.txt')
esc = html.escape
title='Building an stdio MCP Assembly Inspector in C#'
fmt=HtmlFormatter(nowrap=True,style='friendly')
def highlight_code(code,lang):
    try: lexer=get_lexer_by_name(lang,stripnl=False,ensurenl=False)
    except ClassNotFound: return esc(code)
    return highlight(code,lexer,fmt).removesuffix('\n')
def chapter(i): return 'ch-'+str(i) if i<24 else 'bonus-code-mode'
def label(i): return f'Chapter {i}' if i<24 else 'Optional capstone'
def link(target,txt): return f'<a href="#{target}">{esc(txt)}</a>'
def stringify(node): return dom.tostring(node,encoding='unicode')
def source(stage,path): return git('show',stages[stage]+':'+path).decode()
def suffix(path): return {'cs':'csharp','csproj':'xml','slnx':'xml','ps1':'powershell','cmd':'batch','sh':'bash','ndjson':'json'}.get(path.split('.')[-1],path.split('.')[-1])
parts=[]
for i,x in enumerate(nav,1):
    f=Path(f'book/{i:02}.md')
    if f.exists() and all(v in stages for v in re.findall(r'[{][{]file:(\w+):',f.read_text())): parts.append((i,chapter(i),label(i),x[0].text_content().removeprefix('Super bonus: '),x[1].text_content(),f.read_text()))
extra=[('hosts','Host workbench','Configure local clients, follow approvals and remove registrations.'),('issues','Common issues','Find a symptom, apply a repair and repeat the check.'),('references','Official references','Check protocol rules, tool versions and host documentation.')]
for key,name,desc in extra:
    if key=='references':
        refs={x.get('href'):x.text_content() for x in plan.xpath('//a[starts-with(@href,"https:")]') if 'chatgpt.site' not in x.get('href')}
        body='Use dated specifications and tagged source for wire behavior. Product manuals track their current releases. Check the version in the application before comparing a window or command.\n\n'+'\n'.join(f'* [{v}]({k})' for k,v in refs.items())
    else:
        body='\n\n'.join(p.read_text() for p in sorted(Path('book').glob('*issues.md' if key=='issues' else key+'.md')))
    if body: parts.append((0,key,'Reference',name,desc,body))
ids={p[1] for p in parts}
def learning_map():
    sections=[]
    for i,r in enumerate(rows,1):
        name,*values=[esc(x.text_content().strip()) for x in r]
        if chapter(i) in ids: name=link(chapter(i),r[0].text_content().strip())
        sections.append('<li><h4>'+name+'</h4><dl>'+''.join(f'<dt>{k}</dt><dd>{v}</dd>' for k,v in zip(['Before you start','Goal','Tools','Evidence'],values))+'</dl></li>')
    return '<ol class="map">'+''.join(sections)+'</ol>'
def contents():
    return '<nav id="contents" aria-label="Contents"><h2>Contents</h2><ol>'+''.join(f'<li><span>{i:02d}</span><div>{link(key,t)}<p>{esc(desc)}</p></div></li>'.replace('<span>00</span>','<span>+</span>').replace('<span>24</span>','<span>✦</span>') for i,key,_,t,desc,_ in parts)+'</ol></nav>'
def render(part,following):
    i,key,tag,t,_,raw=part
    index=0
    def listing(lang,code,filename='',stage=''):
        nonlocal index
        index+=1
        code=code.rstrip('\n')
        caption=filename or {'text':'Console','json':'JSON','powershell':'PowerShell','batch':'Command Prompt','bash':'Bash','csharp':'C#'}.get(lang,lang)
        ident=f'{key}-listing-{index}'
        return f'<figure id="{ident}" data-file="{esc(filename)}" data-stage="{stage}"><figcaption><span>Listing {i or key}.{index} · {esc(caption)}</span><button hidden type="button" aria-label="Copy listing {i or key}.{index}">Copy</button></figcaption><pre tabindex="0"><code class="language-{lang}">{highlight_code(code,lang)}</code></pre></figure>'
    def file_entry(m):
        stage,p=m.groups()
        return '\n'+listing(suffix(p),source(stage,p),p,stage)+'\n'
    blocks=[]
    def block(m):
        blocks.append(file_entry(m) if m.re is file_re else listing(m[1],m[2]))
        return f'\n\n<div data-block="{len(blocks)-1}"></div>\n\n'
    file_re=re.compile(r'^\{\{file:(\w+):([^}\n]+)\}\}$',re.M)
    raw=file_re.sub(block,raw)
    raw=re.sub(r'^```([\w+#-]*)\n(.*?)^```[ \t]*$',block,raw,flags=re.S|re.M)
    raw=raw.replace('{{map}}','<div id="map-slot"></div>')
    body=markdown.markdown(raw,extensions=['tables','attr_list','sane_lists','md_in_html'])
    body=re.sub(r'<div data-block="(\d+)"></div>',lambda m:blocks[int(m[1])],body)
    body=body.replace('<div id="map-slot"></div>',learning_map())
    root=dom.fragment_fromstring(body,create_parent='div')
    for n, fig in enumerate(root.xpath('.//figure'),1):
        fig.set('id',f'{key}-listing-{n}')
        span=fig.xpath('./figcaption/span')[0]
        span.text=f'Listing {i or key}.{n} · '+span.text.split(' · ',1)[1]
        fig.xpath('./figcaption/button')[0].set('aria-label',f'Copy listing {i or key}.{n}')
    local=[]
    for j,h in enumerate(root.xpath('./h2|./h3|./h4'),1):
        if h.tag=='h2':
            h.set('id',h.get('id',key+'-s'+str(j)))
            local.append(link(h.get('id'),h.text_content()))
        h.tag='h'+str(int(h.tag[1])+1)
    for p in root.xpath('.//p[strong[1]]'):
        if p.text_content().lower().startswith('common issues'): p.set('class','issues')
    for table in root.xpath('.//table'):
        parent=table.getparent()
        box=dom.Element('div',{'class':'table','tabindex':'0'})
        parent.replace(table,box)
        box.append(table)
    nextlink=link(following[1], 'Next · '+following[3]) if following else link('top','Back to the beginning')
    menu='<nav class="within" aria-label="In '+esc(t)+'">'+' · '.join(local)+'</nav>' if local else ''
    return f'<article id="{key}"><p class="kicker">{tag}</p><h2>{esc(t)}</h2>{menu}{stringify(root)}<footer>{link("contents","Contents")}{nextlink}</footer></article>'
body=''.join(render(p,parts[i+1] if i+1<len(parts) else None) for i,p in enumerate(parts))
css=asset('css')+fmt.get_style_defs('pre')+Path('publishing/book.css').read_text()
js=asset('js')+'\n'+Path('publishing/book.js').read_text()
header=f'''<header id="top"><div class="brand">C# <b>/</b> MCP <span>Field guide · .NET 10</span></div>{asset('html')}</header>
<main data-reader-content id="book"><section class="cover"><p class="kicker">Model Context Protocol · 2026-07-28</p><h1>{title}</h1>
<p class="lead">Which overloads does this DLL actually declare? Build a local server, question it by hand and write a client that can show you the evidence.</p>
<nav class="downloads" aria-label="Downloads"><a href="#ch-1">Start reading</a><a href="START.zip" download>Starter ZIP</a><a href="stages.zip" download>Checkpoints ZIP</a><a href="solution.zip" download>Solution ZIP</a></nav></section>'''
page=f'''<!doctype html><html lang="en" data-reader-preference-key="csharp-mcp-stdio-course"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,user-scalable=yes"><title>{title}</title><style>{css}</style></head>
<body><a class="skip" href="#book">Skip to reading</a>{header}{contents()}{body}</main><script>{js}</script></body></html>'''
if sum(bool(part[0]) for part in parts)<24:
    # Excerpt builds never advertise an unavailable chapter link as a working destination.
    page=re.sub(r'<a href="#(ch-\d+|bonus-code-mode)">(.*?)</a>', lambda m:m[0] if m[1] in ids else m[2],page)
    page=page.replace('Solution ZIP','Latest example ZIP')
(out/'index.html').write_text(page)
doc=dom.fromstring(page)
anchors=doc.xpath('//*[@id]/@id')
assert len(anchors)==len(set(anchors)), {x for x in anchors if anchors.count(x)>1}
missing=set(x for x in doc.xpath('//a/@href') if x.startswith('#') and x[1:] not in anchors)
for f in doc.xpath('//figure[@data-file!=""]'):
    assert f.xpath('.//code')[0].text_content()==source(f.get('data-stage'),f.get('data-file')).rstrip('\n'),f.get('data-file')
print(len(parts),'sections,',len(anchors),'anchors,',len(doc.xpath('//figure')),'listings, missing',sorted(missing))
if len(rows)==len([p for p in parts if p[0]]): assert not missing
