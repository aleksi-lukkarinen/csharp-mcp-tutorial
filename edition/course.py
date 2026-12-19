"""One ordered set of reader edits, printed at point of use and packaged for comparison."""
from base64 import b64encode
from pathlib import Path
from lxml import etree as xml
from .assets import ED, read, require
from .checkpoint import sources, SUPPLIED, zip_bytes

STEPS = ED / "steps"
SNIPPETS = {
    "server.txt": ("Server/Program.cs", "await using var server ="),
    "early.txt": ("Server/Program.cs", "var roots = new List<string>();"),
    "client.txt": ("Client/Program.cs", "    var tools = await client.ListToolsAsync"),
    "options.txt": ("Client/Program.cs", "IClientTransport transport ="),
}
BUILD = "dotnet build Inspector.slnx --disable-build-servers -m:1"
TEST = "dotnet test --project Tests/Tests.csproj"
LAUNCH = "dotnet Client/bin/Debug/net10.0/Client.dll"
GROUPS = {13:"atlas-scans-v1", 18:"atlas-evidence-v1", 27:"atlas-tasks-v1", 22:"atlas-hosts-v1", 29:"atlas-integrations-v1", 26:"assembly-inspector-final"}
PICTURES = {
    "inspector-app":("An MCP App showing the observed count",
        "ReadAsync matches: 2 above an expanded explanation of the count."),
    "inspector-form":("The completed survey before submission",
        "Inspector shows the chosen overload, five text fields, two numeric controls, a checked box, "
        "a style selector and removable chips for the two multiple-choice answers."),
    "inspector-confirm":("The same application with an empty form",
        "Inspector shows a question, a warning, and Cancel, Decline and Submit without any answer fields.")
}


# Stable source and recovery identifiers predate the four-part reading order.
ORDER = (*range(9,20),25,27,*range(20,25),28,29,26)


def stage(c):
    return c.get("stage",0)


def display(n):
    return 8 + ORDER.index(n)


def progression(n):
    return () if n == 8 else ORDER[:ORDER.index(n)+1]


def folder(n):
    return STEPS / f"{n:02}"


def edits(n):
    return {f.relative_to(folder(n)).as_posix():read(f) for f in folder(n).rglob("*")
            if f.is_file() and f.name!="lab.html" and f.suffix in
            (".cs",".csproj",".txt",".ps1",".cmd",".sh",".json")}


def state(n):
    tree = {k:read(v) for k,v in sources(8).items()}
    for step in progression(n):
        for name,value in sorted(edits(step).items()):
            if name in SNIPPETS:
                file,anchor = SNIPPETS[name]
                require(tree[file].count(anchor)==1, "Ambiguous edit "+name)
                tree[file] = tree[file].replace(anchor,value.rstrip()+"\n"+anchor)
            else:
                tree[name] = value
    return tree


def package(out,n):
    files = {k:(v.replace("\n","\r\n") if k.endswith(".cmd") else v).encode() for k,v in state(n).items()}
    files.update({k:(out/f).read_bytes() for k,f in SUPPLIED.items()})
    for sub in ("outside","copies","fixtures-other"):
        files[sub+"/Atlas.dll"]=(out/"Atlas.dll").read_bytes()
    if n>=18:
        from zipfile import ZipFile
        with ZipFile(out/"atlas-history.zip") as data:
            files.update({"fixtures/"+k:data.read(k) for k in data.namelist()})
    return zip_bytes(files)


def add(parent, node, tag, body, **attrs):
    child = xml.Element(tag,**attrs)
    child.text = body
    parent.insert(parent.index(node),child)
    return child


def expand(body, c, out):
    n = stage(c)
    if n<9:
        return
    slot, = body.xpath(".//practice")
    lab = xml.fromstring(read(folder(n)/"lab.html").encode(), parser=xml.XMLParser(resolve_entities=False,no_network=True))
    all_files = edits(n)
    previous = state(([8]+list(progression(n)))[-2])
    used = {}
    add(body,slot,"p","Continue in Windows Terminal with Command Prompt in CmdLab, PowerShell 7 in PwshLab "
        "and Git Bash in BashLab. Complete each edit and command in all three workspaces. Use the same values "
        "in each. Run the separate GUI exercises in the named applications. Save open files before each build.",
        attrib={"class":"issues"})
    # New mid-lesson material takes its own name so previously printed URLs
    # continue to point to the same instruction in both reading modes.
    ordinal = 0
    for tag in lab.xpath(".//source|.//run|.//build|.//copies|.//image-note|.//history|.//loopback|.//project-build|.//project-run"):
        parent = tag.getparent()
        key = tag.get("bookmark")
        if not key:
            ordinal += 1
            key = f"step-{ordinal}"
        def text(value):
            return add(parent,tag,"p",value)
        def block(code,label,action="read",lang="text",file=""):
            return add(parent,tag,"listing",code,id=key,action=action,lang=lang,caption=label,file=file)
        if tag.tag=="source":
            name=tag.attrib["path"]
            data=all_files[name]
            start=used.get(name,0)
            lines=data.splitlines(keepends=True)
            end=int(tag.get("end",len(lines)))
            require(start<end<=len(lines), f"Invalid excerpt {n} {name} {start}:{end}")
            snippet="".join(lines[start:end])
            used[name]=end
            file,action=name,"append" if start else "replace" if name in previous else "write"
            if name in SNIPPETS:
                file,anchor = SNIPPETS[name]
                require(start==0 and end==len(lines),"Split insertion "+name)
                statement=text("In ")
                xml.SubElement(statement,"code").text=file
                statement[-1].tail=", insert the following lines immediately before the line beginning with "
                xml.SubElement(statement,"code").text=anchor.strip()
                statement[-1].tail=". Keep that line and everything after it."
                action="insert"
                label="Insert in "+file
                snippet=data.rstrip()+"\n"
            else:
                label={"write":"Create ","replace":"Replace the contents of ","append":"Append to "}[action]+file
                if end<len(lines):
                    label+=" · continue below"
            language={".cs":"csharp",".csproj":"xml",".ps1":"powershell",".sh":"bash",".cmd":"batch",".json":"json"}
            block(snippet,label,"stage-"+action,language.get(Path(file).suffix,"text"),name)
        elif tag.tag=="build":
            block(BUILD,"Build from each workspace root","stage-build")
            key+="-tests"
            block(TEST,"Run the tests and check the passing count","stage-test")
        elif tag.tag=="project-build":
            project=tag.attrib["path"]
            block(BUILD.replace("Inspector.slnx",project),"Build this separate project","stage-project")
        elif tag.tag in ("run","project-run"):
            command=((LAUNCH if tag.tag=="run" else "dotnet "+tag.attrib["dll"])+" "+(tag.text or "").strip()).strip()
            status=tag.get("exit","0")
            want=tag.attrib["expect"]
            block(command,"Run in each workspace · expect exit "+status,"stage-run")
            p=text("Check for ")
            xml.SubElement(p,"code").text=want
            p[-1].tail=(" " if want.endswith((".", "?", "!")) else ". ")+"Check the status immediately with the "
            xml.SubElement(p,"a",href="handwritten-requests.html#finish").text="command for your shell"
            p[-1].tail="."
        elif tag.tag=="copies":
            text("In File Explorer open each workspace in turn. At the same level as fixtures create two "
                 "folders named copies and fixtures-other. Copy the verified fixtures/Atlas.dll into each "
                 "folder without moving the original. Check the names and file extensions. Leave the separate "
                 "outside folder from Chapter 4 in place.")
        elif tag.tag=="image-note":
            image=tag.get("key")
            title,alt=PICTURES[image]
            figure=add(parent,tag,"figure",None,attrib={"class":"capture"})
            payload=b64encode((ED/"media"/(image+".png")).read_bytes()).decode("ascii")
            xml.SubElement(figure,"img",src="data:image/png;base64,"+payload,alt=alt)
            xml.SubElement(figure,"figcaption").text=title+" · MCP Inspector Web 2.19.0, Chromium on Linux"
        elif tag.tag=="loopback":
            from .advanced import LOOPBACK
            block(LOOPBACK,"Build the separate loopback project","stage-loopback")
        elif tag.tag=="history":
            p=text("Download ")
            xml.SubElement(p,"a",href="atlas-history.zip",download="atlas-history.zip").text="atlas-history.zip"
            p[-1].tail=(" once. In File Explorer choose Extract All into a new temporary folder. Open it and copy "
                         "the cache folder into fixtures in each workspace. The first file should be "
                         "fixtures/cache/atlas/1.0.0/lib/net10.0/Atlas.dll. Keep the included checksums beside "
                         "the extracted data for comparison. Leave the NuGet cache alone.")
        parent.remove(tag)
    require(set(used)==set(all_files) and all(used[k]==len(v.splitlines()) for k,v in all_files.items()),
            f"Missing source in chapter {n}: {set(all_files)-set(used)}")
    for child in list(lab):
        body.insert(body.index(slot),child)
    body.remove(slot)
