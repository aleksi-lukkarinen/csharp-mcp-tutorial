"""Build a fresh offline author proof or an unpublished review candidate. No deployment."""
import argparse
import html
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from .offline import combine
from . import course
from .checkpoint import ARCHIVE, STAGES, bundle, zip_bytes

from lxml import etree
from lxml import html as dom
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name

from .assets import ROOT, ED, CONTROLS, FILES, data, digest, make, read, require, slug, write

h = html.escape
TITLE = "Building a C# MCP Assembly Inspector"
OPENING = ["prerequisites", "introduction", "json-rpc", "mcp", "first-server"]
PRACTICE = ["handwritten-requests", "first-client", "handwritten-replies"]
COUNT = 26
ACTIVE = OPENING + PRACTICE + [c["id"] for c in data(ED/"manifest.json")["chapters"][8:COUNT]]
ACTIONS = {
    "first-server": {"command","mkdir","write","replace","append","before","after","fixture","helper","run","stdout","stderr","serve"},
    "handwritten-requests": {"raw", "send", "command", "write", "append"},
    "first-client": {"command", "replace", "append", "client", "postman"},
    "handwritten-replies": {"command", "write", "replace", "append", "client", "manual", "answer"},
}
LABELS = {"proof": "Author proof · Partial chapters · Work in progress",
          "review": f"Editorial review · {min(COUNT,25)} chapters" + (" and capstone" if COUNT==26 else "") + " · Unpublished"}
fmt = HtmlFormatter(nowrap=True, style="friendly")


def select(m, mode):
    require(mode in LABELS, "A release requires a separate, owner-approved workflow")
    chapters, extras = m["chapters"], m["extras"]
    require(len(ACTIVE) == len(chapters), "Every planned unit must be included")
    require([c["number"] for c in chapters] == [*range(1, 26), None], "Unexpected chapter sequence")
    ids = [slug(c["id"]) for c in chapters + extras]
    require(len(ids) == len(set(ids)) and "index" not in ids, "Duplicate or reserved page ID")
    require(ids[:len(ACTIVE)] == ACTIVE and ids[24:26] == ["advanced-shells", "code-mode"], "Course order changed")
    for item in chapters:
        for field in ("entry", "goal", "tools", "action", "summary", "title"):
            require(item[field].strip(), "Missing course-map field " + field)
    units = chapters[:len(ACTIVE)] + extras
    for unit in units:
        require(unit["status"] in ("draft","ready"), "Missing active unit " + unit["id"])
        if mode == "review":
            require(unit["status"] == "ready", "Incomplete " + unit["id"])
    return units


def page(c):
    return c["id"] + ".html"


def link(href, title):
    return '<a href="'+h(href)+'">'+h(title)+'</a>'


def anchor_names(m, units):
    pages = {page(u) for u in units}
    all_pages = {page(u) for u in m["chapters"]+m["extras"]}
    require(m["aliases"].get("ch-1")=="introduction.html" and
            m["aliases"].get("ch-2")=="prerequisites.html", "Old aliases must follow the topic")
    for key, url in m["aliases"].items():
        slug(key)
        require(url.split("#")[0] in all_pages, "Unknown legacy destination "+url)
    return {k:v for k,v in m["aliases"].items() if v.split("#")[0] in pages}


def wrap(title, content, mode, extra=""):
    return f"""<!doctype html>
<html lang="en" data-reader-preference-key="csharp-mcp-stdio-course">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,user-scalable=yes">
<title>{h(title)}</title><style>{shared()['book.css']}</style></head>
<body><a class="skip" href="#book">Skip to reading</a><header id="top">
<div class="brand">C# <b>/</b> MCP <span>Assembly Inspector · .NET 10</span>
<a href="chapters.html#contents">Book contents</a></div>
{read(CONTROLS/'reader-controls.html')}</header>
<main data-reader-content id="book"><p class="issued">{LABELS[mode]}</p>{content}</main>{extra}<script>{shared()['reader.js']}</script></body></html>"""


def course_map(m, units):
    items = []
    for c in m["chapters"]:
        name = f'{c["number"] or "Bonus"}. {c["title"]}'
        name = link(page(c), name) if c in units else h(name)
        fields = "".join(f"<dt>{k}</dt><dd>{h(c[v])}</dd>" for k,v in
                         (("Entry","entry"),("Goal","goal"),("Tools","tools"),("Activity","action")))
        items.append(f"<li><h3>{name}</h3><dl>{fields}</dl></li>")
    return '<ol class="map">'+"".join(items)+"</ol>"


def figure(item, c, n, out):
    key, label = slug(item.attrib["id"]), item.attrib["caption"]
    action = item.get("action", "read")
    code = item.text or ""
    if not action.startswith("stage-"):
        code = code.strip("\n")
    require(action == "read" or (course.number(c)>=9 and action.startswith("stage-")) or action in ACTIONS.get(c["id"], ()), "Invalid action for " + c["id"])
    require(not list(item), "Use CDATA in listing "+key)
    if action in ("send", "answer"):
        require(item.get("lang") == "json" and "\n" not in code, "Expected a single JSON line")
    if action == "helper":
        require(not code, "Helper has exactly one source")
        code = read(out/"AssemblyMetadata.cs")
    require(code.strip(), "Missing text in "+key)
    language = item.get("lang", "text")
    if language == "json":
        json.loads(code)
    lex = get_lexer_by_name(language, stripnl=False, ensurenl=False)
    printed = highlight(code, lex, fmt)
    if not code.endswith("\n"):
        printed = printed.removesuffix("\n")
    file = item.get("file","")
    number = str(c.get("number") or ("B" if c["id"]=="code-mode" else c["id"]))+"."+str(n)
    f = dom.fragment_fromstring(f'''<figure id="{key}" data-action="{action}" data-file="{h(file)}">
<figcaption><span>Listing {number} · {h(label)}</span>
<button hidden type="button" aria-label="Copy listing {number}">Copy</button></figcaption>
<pre tabindex="0"><code>{printed}</code></pre></figure>''')
    require(f.xpath('.//code')[0].text_content()==code, "Copy mismatch "+key)
    return f


def source_body(c):
    src = read(ED/"pages"/page(c))
    require("<!DOCTYPE" not in src.upper(), "Do not include a document type")
    body = etree.fromstring(src.encode(), parser=etree.XMLParser(resolve_entities=False,no_network=True))
    require(body.tag=="div", "Use a div as the fragment root")
    for a in body.xpath(".//a[@href]"):
        if a.get("href").split("#")[0]=="index.html":
            a.set("href",a.get("href").replace("index.html","chapters.html",1))
    return body


def chapter(c, m, units, out, mode):
    body = source_body(c)
    course.expand(body,c,out)
    for t in body.xpath(".//listing[@join]"):
        require(t.get("action","read")=="read" and not t.text, "Comparison listing must be read-only")
        sources=[]
        for ident in t.attrib["join"].split():
            part=body.xpath(".//listing[@id=$name and not(@join)]",name=ident)
            require(len(part)==1 and part[0].text, "Missing comparison source "+ident)
            sources.append(part[0].text.strip("\n"))
        t.text="\n".join(sources)
    for i, t in enumerate(body.xpath(".//listing"), 1):
        replacement = figure(t,c,i,out)
        replacement.tail=t.tail
        t.getparent().replace(t,replacement)
    for t in body.xpath(".//course-map"):
        replacement=dom.fragment_fromstring(course_map(m,units))
        t.getparent().replace(t,replacement)
    headings = body.xpath(".//h2")
    require(bool(headings), "Missing sections "+c["id"])
    if 9 <= course.number(c) <= 25:
        for index, heading in enumerate(headings, 1):
            prefix = f"{course.number(c)}.{index} "
            if not (heading.text or "").startswith(prefix):
                require(not (heading.text or "")[:1].isdigit(), "Section order in "+c["id"])
                heading.text = prefix + (heading.text or "")
    links = ''.join("<li>"+link("#"+slug(t.attrib["id"]),"".join(t.itertext()))+"</li>" for t in headings)
    local = f'<nav aria-label="Sections" class="within"><ul>{links}</ul></nav>'
    number = course.number(c)
    label = "Capstone" if number==26 else f"Chapter {number:02}" if number else "Common issues"
    navigation = [link("chapters.html#contents", "Contents")]
    if number:
        i = units.index(c)
        if i:
            navigation.insert(0, link(page(units[i-1]), "Previous · "+units[i-1]["title"]))
        if i+1 < len(ACTIVE):
            navigation.append(link(page(units[i+1]), "Next · "+units[i+1]["title"]))
    else:
        require(bool(c["return_to"]), "Missing return targets")
        for url in c["return_to"]:
            target=next(u for u in units if page(u)==url.split("#")[0])
            require("#" in url, "Return to a specific step")
            heading = source_body(target).xpath(".//h2[@id=$section]", section=url.split("#")[1])
            require(len(heading) == 1, "Return to a named section: " + url)
            navigation.append(link(url, "Resume · " + "".join(heading[0].itertext())))
    text=etree.tostring(body, method="html",encoding="unicode")
    return wrap(c["title"], f'<article id="{c["id"]}"><p class="kicker">{label}</p><h1>{h(c["title"])}</h1>'
                +local+text+"<footer>"+" ".join(navigation)+"</footer></article>",mode)


def index(m, units, mode):
    def group(group):
        return "<ol>"+''.join(f'<li><span>{c.get("number","•") or "B"}</span><div>{link(page(c),c["title"])}'
                              +f'<p>{h(c["summary"])}</p></div></li>' for c in group)+"</ol>"
    aliases = anchor_names(m,units)
    titles = {page(u): u['title'] for u in units}
    legacy = "".join(f'<p class="alias" id="{h(k)}">{link(url,"Continue to "+titles[url.split("#")[0]])}</p>'
                     for k,url in aliases.items())
    # Use only already checked, static hrefs, with a working fallback for readers without JS.
    script = """<script>
function followBookmark(){
 const el=document.getElementById(location.hash.slice(1));
 if(el && el.classList.contains('alias')) location.replace(el.firstElementChild.href);
}
addEventListener('hashchange',followBookmark); followBookmark();
</script>"""
    intro = ("These pages are a working proof for the authors."
             if mode=="proof" else "Extract the complete ZIP first. For one self-contained book, open index.html in your browser. This contents page opens each chapter separately.")
    downloads=' '.join(f'<a href="{name}" download>{name}</a>' for name in
                       (*FILES, "SHA256SUMS.txt","Atlas-NOTICE.txt"))
    provenance = ("https://github.com/aleksi-lukkarinen/csharp-mcp-tutorial/blob/"
                  "7af15043a64240d18b7241d37ba40de27c25fecb/fixtures/Atlas/Reader.cs")
    content = (f'<section class="cover"><p class="kicker">Model Context Protocol</p><h1>{TITLE}</h1>'
               +f'<p class="lead">{intro}</p></section><nav id="contents" aria-label="Contents">'
               +'<h2>Chapters</h2>'+group(units[:len(ACTIVE)])+'<h2>Common issues</h2>'+group(units[len(ACTIVE):])+'</nav>'
               +'<h2 id="files">Files for Chapter 5</h2>'
               +'<p>Keep this folder together after extraction. Open <code>index.html</code> for the single-file edition. '
                'The two inputs for your empty workspace are the sample DLL and the C# metadata reader. '
                'Follow <a href="first-server.html#inputs">the placement instructions</a> before copying them.</p>'
               +'<nav class="downloads" aria-label="Sample files and checksums">'+downloads+'</nav>'
               +'<p>The checksums cover both files. Atlas is original course data. See the '
                '<a href="Atlas-NOTICE.txt">redistribution terms</a> and optional '
               +link(provenance, "fixture source")+'.</p>')
    if mode == "review":
        content += (f'<h3 id="comparison">After completing Chapter 5</h3>'
                    f'<p>For comparison or recovery, extract <a href="{ARCHIVE}" download>{ARCHIVE}</a> '
                    'into a separate folder. Open its Inspector.slnx and compare the files with your work. '
                    'The checkpoint contains the finished source, tests and public fixture. '
                    'Build and test it from its own folder with the same commands as in Chapter 5. '
                    'Keep your three practice folders intact.</p>')
    content += '<h2>Comparison projects for the next three chapters</h2>'
    for number, (name, _) in STAGES.items():
        content += f'<h3 id="check-{number}">After completing Chapter {number}</h3>'
        if mode == "review":
            content += f'<p><a href="{name}.zip" download>{name}.zip</a> · '
            content += {6: "The server and its first process test.",
                        7: "The first C# client, its server and both tests.",
                        8: "The same solution with a transport for hand-entered replies."}[number]
            content += (' Extract to a fresh folder. Build Inspector.slnx there, run both tests and '
                        'repeat the chapter’s final check before comparing files.</p>')
        else:
            content += '<p>Comparison project available in the review copy.</p>'
    if mode=="review" and COUNT>=13:
        content += '<h2 id="projects">Later files and recovery projects</h2>'
        if COUNT>=18:
            content += '<p>Chapter 18 · <a href="atlas-history.zip" download>Public Atlas version data and checksums</a></p>'
        for n,key in course.GROUPS.items():
            if n<=COUNT:
                name="Final solution including the capstone" if n==26 else f"After Chapter {n}"
                content += f'<p id="after-{n}"><a href="{key}.zip" download>{name}</a></p>'
        content += ('<p>For comparison, extract a project into a fresh folder. Open Inspector.slnx. '
                    'Use the build and test commands at the end of the corresponding chapter. '
                    'Keep your own workspaces separate.</p>')
    return wrap(TITLE,content+legacy,mode,script)


def shared():
    return {"book.css":"\n".join([read(CONTROLS/"reader-controls.css"),fmt.get_style_defs("pre"),
                                  read(ROOT/"publishing/book.css"),read(ED/"layout.css")]),
            "reader.js":read(CONTROLS/"reader-controls.js")+"\n"+read(ED/"copy.js")}


def render(out, m, mode):
    units=select(m,mode)
    for unit in units:
        write(out/page(unit), chapter(unit,m,units,out,mode))
    write(out/"chapters.html",index(m,units,mode))
    if mode == "review":
        (out/ARCHIVE).write_bytes(bundle(out))
        for number, (name, _) in STAGES.items():
            (out/(name + ".zip")).write_bytes(bundle(out, number))
        for n,key in course.GROUPS.items():
            if n<=COUNT:
                (out/(key+".zip")).write_bytes(course.package(out,n))
    write(out/"index.html",combine(out, [page(u) for u in units]))
    write(out/"inventory.json",json.dumps({"mode":mode,"files":{p.name:digest(p) for p in sorted(out.iterdir())
                                                                if p.name!="inventory.json"}},indent=2)+"\n")


def build(name, mode):
    from .verify import verify
    m=data(ED/"manifest.json")
    select(m,mode)
    base=ROOT/"artifacts"
    require(not base.is_symlink(),"Unsafe output directory")
    base.mkdir(exist_ok=True)
    target=base/slug(name)
    require(not target.exists() and not target.is_symlink(), "Choose a fresh --name. Existing outputs are preserved.")
    with TemporaryDirectory(dir=base) as tmp:
        work=Path(tmp)/"candidate"
        out=work/"site"
        out.mkdir(parents=True)
        make(out)
        if COUNT>=18:
            from .history import make_history
            make_history(out)
        render(out,m,mode)
        verify(out)
        (work/"reading-copy.zip").write_bytes(zip_bytes({p.name:p.read_bytes() for p in out.iterdir()}))
        work.rename(target)
    print(target/"reading-copy.zip")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--mode",choices=LABELS,default="proof")
    cli.add_argument("--name",required=True)
    args=cli.parse_args()
    build(args.name,args.mode)
