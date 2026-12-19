"""Combine the separate reading pages without depending on a sibling file or a script."""
from base64 import b64encode, b64decode
from urllib.parse import urlsplit
from lxml import html
from .assets import read, require


def target(filename, fragment=""):
    if filename == "index.html":
        return fragment or "top"
    return "unit-" + filename.removesuffix(".html") + ("--" + fragment if fragment else "")


def previous_bookmarks(out, pages):
    """Keep links into the former combined index working, even without JavaScript."""
    for name in pages:
        yield target(name), name
        article = html.fromstring(read(out/name)).xpath("//article")[0]
        for fragment in article.xpath(".//*[@id]/@id"):
            yield target(name, fragment), name + "#" + fragment


def combine(out, pages):
    root = html.fromstring(read(out/"index.html"))
    main = root.xpath("//main")[0]
    intro = main.xpath('.//p[@class="lead"]')[0]
    # These compatibility targets already exist on the combined articles.
    for alias in main.xpath('.//p[@class="alias" and starts-with(@id,"unit-")]'):
        alias.drop_tree()
    intro.remove(intro.xpath('./a[@href="single-file.html"]')[0])
    intro.text = ("Read the whole book in this file. Select a chapter title to jump to it. "
                  "The exercises and downloads work without a website. External references need internet access.")
    files = main.get_element_by_id("files").getnext()
    files.text = ("Save the two inputs below for Chapter 4. If a viewer blocks downloads, extract "
                  "the reading ZIP and use the files in its top folder. Follow ")
    for name in ["index.html", *pages]:
        if name == "index.html":
            node = root
        else:
            node = html.fromstring(read(out/name)).xpath("//article")[0]
            node.set("id", target(name))
            for child in node.xpath(".//*[@id]"):
                child.set("id", target(name, child.get("id")))
            for attr in ("aria-labelledby", "aria-describedby", "for", "headers"):
                for child in node.xpath(f".//*[@{attr}]"):
                    child.set(attr, " ".join(target(name, s) for s in child.get(attr).split()))
            main.append(node)
        for link in node.xpath(".//a[@href]"):
            href = link.get("href")
            if href.startswith("https://"):
                continue
            url = urlsplit(href)
            dest = url.path or name
            if dest.endswith(".html"):
                link.set("href", "#" + target(dest, url.fragment))
            else:
                require(dest in {p.name for p in out.iterdir()} and not url.fragment, "Unknown download "+dest)
                link.set("download", dest)
                payload = b64encode((out/dest).read_bytes()).decode("ascii")
                link.set("href", "data:application/octet-stream;base64," + payload)
    return html.tostring(root, encoding="unicode", doctype="<!doctype html>")


def check(out, pages):
    text = read(out/"single-file.html")
    require(text == combine(out, pages), "Stale single-file edition")
    doc = html.fromstring(text)
    require(not doc.xpath("//@src[not(starts-with(.,'data:image/png;base64,'))]|//link|//base") and doc.xpath("//style"), "Standalone dependency")
    ids = doc.xpath("//@id")
    require(len(ids)==len(set(ids)), "Duplicate single-file ID")
    known = set(ids)
    require([a.get("id") for a in doc.xpath("//article")] == [target(p) for p in pages], "Chapter order")
    internal = downloads = 0
    for a in doc.xpath("//a[@href]"):
        href = a.get("href")
        if href.startswith("#"):
            require(href[1:] in known, "Unresolved single-file link "+href)
            internal += 1
        elif a.get("download"):
            name = a.get("download")
            require(href.startswith("data:application/octet-stream;base64,") and
                    b64decode(href.split(",",1)[1], validate=True)==(out/name).read_bytes(),
                    "Wrong embedded file "+name)
            downloads += 1
        else:
            require(href.startswith("https://"), "Unresolved external reference")
    print(f"PASS · standalone · {internal} local links · {downloads} embedded download links")
    return doc
