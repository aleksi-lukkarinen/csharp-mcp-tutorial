"""Validate the produced HTML, included files and complete local navigation."""
import argparse
from pathlib import Path
from urllib.parse import urlsplit
import zipfile

from lxml import html

from .offline import check as check_single
from . import course
from .assets import ED, FILES, data, digest, read, require, consolidate
from .checkpoint import ARCHIVE, STAGES, bundle
from .build import ACTIVE, LABELS, anchor_names, page, select, shared


def verify(out, archive=None):
    m = data(ED/"manifest.json")
    inventory = data(out/"inventory.json")
    mode = inventory["mode"]
    units = select(m,mode)
    pages = {"index.html", *(page(c) for c in units)}
    expected = pages | set(FILES) | {"chapters.html", "single-file.html", "SHA256SUMS.txt", "Atlas-NOTICE.txt"}
    if mode == "review":
        expected.add(ARCHIVE)
        require((out/ARCHIVE).is_file() and not (out/ARCHIVE).is_symlink()
                and (out/ARCHIVE).read_bytes() == bundle(out), "Checkpoint drift")
        for number, (name, _) in STAGES.items():
            path = out/(name + ".zip")
            expected.add(path.name)
            require(path.is_file() and not path.is_symlink() and path.read_bytes() == bundle(out, number),
                    "Checkpoint drift in " + name)
        for n,key in course.GROUPS.items():
            if n<=len(ACTIVE):
                expected.add(key+".zip")
                require((out/(key+".zip")).read_bytes()==course.package(out,n),"Comparison drift "+key)
    if len(ACTIVE)>=18:
        expected.add("atlas-history.zip")
    actual = {f.name for f in out.iterdir()}
    require(actual == expected|{"inventory.json"}, "Missing or unexpected file in site")
    require(set(inventory["files"])==expected, "Incomplete inventory")
    for f,sha in inventory["files"].items():
        require(not (out/f).is_symlink() and digest(out/f)==sha, "Checksum mismatch "+f)
    require(not (out/"inventory.json").is_symlink(), "Unexpected inventory link")
    if archive:
        with zipfile.ZipFile(archive) as z:
            require(sorted(z.namelist()) == sorted(actual), "Incorrect ZIP inventory")
            for f in actual:
                require(z.read(f)==(out/f).read_bytes(), "ZIP differs from the site for "+f)
    require(read(out/"SHA256SUMS.txt")=="".join(f"{digest(out/f)}  {f}\n" for f in FILES),
            "Wrong download checksums")
    require(read(out/"AssemblyMetadata.cs")==consolidate(), "Metadata source is stale")
    docs = {f:html.fromstring(read(out/f)) for f in pages}
    ids = {f:set(doc.xpath("//@id")) for f,doc in docs.items()}
    for f,doc in docs.items():
        require(doc.xpath("//style/text()")==[shared()["book.css"]] and not doc.xpath("//script/@src"), "Missing embedded styles or script dependency")
        require(len(ids[f])==len(doc.xpath("//@id")), "Duplicate HTML ID in "+f)
        require(len(doc.xpath("//h1"))==1 and doc.xpath("//p[@class='issued']/text()")==[LABELS[mode]], f)
        require(all(name in ids[f] for name in ("reader-text-size","reader-pinch-text")),f)
        for url in doc.xpath("//@href|//@src"):
            if url.startswith("data:image/png;base64,"):
                continue
            u = urlsplit(url)
            if u.scheme=="https" and u.hostname:
                continue
            require(not (u.scheme or u.netloc or u.query), "Unexpected URL "+url)
            dest = u.path or f
            require(dest in actual and (not u.fragment or u.fragment in ids.get(dest,set())),
                    "Broken local link "+f+" "+url)
        require(not doc.xpath("//listing | //course-map | //practice | //source | //run | //build | //history | //animation | //project-build | //project-run"), "Unexpanded template "+f)
        require("start.zip" not in doc.text_content().lower(),"Obsolete starter")
        if f not in {key+".html" for key in ACTIVE[ACTIVE.index("first-server"):]}:
            require(not doc.xpath('//figure[@data-action!="read"]'), "Misplaced replay step")
    from .motion import TRACES, item_kind
    from .storyboard import columns, cue
    from .interaction import notation
    placed = [sc for d in docs.values() for sc in d.xpath('//section[@class="motion"]')]
    require(sorted(sc.get("data-sequence","") for sc in placed)==sorted(TRACES),
            "Each illustrated sequence must occur once")
    for sc in placed:
        title, events = TRACES[sc.get("data-sequence")]
        require(sc.get("aria-label")==title and sc.xpath("./h3/text()")==[title],
                "Name the diagram in both reading modes")
        key=sc.get('data-sequence')
        require(sc.get("data-actors")==columns(key),"Fixed participants changed in "+title)
        require(sc.get("data-notation")==notation(key),"Interaction notation changed in "+title)
        rows=sc.xpath("./details[@open]/ol/li")
        require(len(rows)==len(events), "Missing transcript steps in "+title)
        for i,(row,(a,b,operation,message,outcome,additions)) in enumerate(zip(rows,events,strict=True)):
            require(dict(row.attrib)==cue(key,i,a,b),"Wrong diagram route or state in "+title)
            require(row.xpath("./div[@class='route']/text()")==[a+' → '+b] and
                    row.xpath("./b/text()")==[operation] and row.xpath("./samp/text()")==[message]
                    and row.xpath("./p/text()")==[outcome]
                    and row.xpath("./div[@class='addition']/text()")==list(additions)
                    and row.xpath("./div[@class='addition']/@data-item-kind")==list(map(item_kind, additions)),
                    "Transcript changed in "+title)
    for name in ("json-rpc","mcp"):
        require(not docs[name+".html"].xpath('//figure[@data-action!="read"]'),"Keep the theory read-only")
    for name,key in (("resources","receipt-store"),("identity","policy-cases")):
        figures=docs[name+".html"].xpath('//figure/@id')
        trial="guarded-retry" if name=="resources" else "policy-test"
        require(key in figures and figures.count(trial)==1 and figures.index(key)<figures.index(trial),
                "Create the implementation before its trial")
    landing = docs["index.html"]
    require(not landing.xpath("//article|//figure|//pre"), "The index must not contain lessons")
    require(landing.xpath('//section[@class="cover"]//a/@href') == ["single-file.html"],
            "Missing optional single-file edition")
    toc=landing.xpath('//*[@id="contents"]//li')
    require(len(toc)==len(units),"TOC omissions")
    for u,li in zip(units,toc):
        require(li.xpath(".//a/@href")==[page(u)] and li.xpath(".//a/text()")==[u["title"]]
                and li.xpath(".//p/text()")==[u["summary"]] and not li.xpath(".//p//a|.//a//p"),
                "Only the TOC title may link")
        chapter=docs[page(u)]
        require(chapter.xpath("//article/@id")==[u["id"]], "Unit missing or combined")
        require(chapter.xpath("//h1/text()")==[u["title"]], "Wrong unit title")
        require(chapter.xpath('//nav[@class="within"]//a/@href')==
                ["#"+x for x in chapter.xpath('//h2/@id')], "Local contents mismatch")
        if "number" in u:
            i=units.index(u)
            targets=([page(units[i-1])] if i else [])+["index.html#contents"]+([page(units[i+1])] if i+1<len(ACTIVE) else [])
        else:
            targets=["index.html#contents",*u["return_to"]]
            labels = [a.text_content() for a in chapter.xpath("//footer/a")]
            require(len(set(labels)) == len(labels), "Indistinguishable remedy links " + u["id"])
        require(chapter.xpath("//footer/a/@href")==targets, "Navigation mismatch "+u["id"])
    live = {n.get("id"):n.xpath("./a/@href")[0] for n in docs["index.html"].xpath('//*[@class="alias"]')}
    from .offline import previous_bookmarks
    expected_aliases = anchor_names(m, units)
    expected_aliases.update(previous_bookmarks(out, [page(u) for u in units]))
    require(live == expected_aliases, "Bookmark mapping changed")
    map_items=docs["introduction.html"].xpath('//ol[@class="map"]/li')
    require(len(map_items)==len(ACTIVE) and not any(li.xpath('.//dd//a') for li in map_items), "Invalid course map")
    for i,li in enumerate(map_items):
        require(li.xpath(".//a/@href")==([page(units[i])] if i<len(ACTIVE) else []),"Wrong course map link")
    doc=docs["first-server.html"]
    helper=doc.xpath('//figure[@data-action="helper"]//code')
    require(len(helper)==1 and helper[0].text_content()==read(out/"AssemblyMetadata.cs"),
            "Copied helper differs from download")
    actions=doc.xpath("//figure/@data-action")
    require(actions.count("fixture")==1, "Missing or duplicate assembly data")
    require(actions.count("serve")<=1,"More than one final server")
    if mode=="review":
        require(actions.count("serve")==1, "Review requires a real stdio server launch")
    require(doc.xpath('//a[@href="Atlas.dll"]') and doc.xpath('//a[@href="AssemblyMetadata.cs"]'),
            "Missing artifact link")
    # Compare visible pages to a fresh rendering of this revision, including source edits.
    from .build import chapter as render, index
    for u in units:
        require(read(out/page(u))==render(u,m,units,out,mode), "Stale page "+page(u))
    require(read(out/"index.html")==index(m,units,mode,out),"Stale contents")
    require(read(out/"chapters.html")==read(out/"index.html"), "Stale compatibility contents")
    check_single(out, [page(u) for u in units])
    print(f"PASS · {len(pages)} pages · two learner inputs · {mode}")
    return docs


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("candidate",type=Path)
    p=cli.parse_args().candidate
    verify(p/"site",p/"reading-copy.zip")
