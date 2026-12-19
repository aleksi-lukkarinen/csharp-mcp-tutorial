"""Reconstruct the follow-on work in the existing Chapter 8 reader workspace."""
from pathlib import Path
import json
import os
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from .assets import require, read, write, digest
from .conversation import argv
from .course import BUILD, ORDER, progression, display
from .course import TEST, LAUNCH, SNIPPETS, state, GROUPS, package

LOOPBACK = "dotnet build Loopback/Loopback.csproj --disable-build-servers -m:1"


def trial(base, shell, code, status, marker, seconds=100):
    require(re.fullmatch(r"[A-Za-z0-9._:/ -]+",code) and (".." not in code)
            and (code in (BUILD,TEST,LOOPBACK) or code.startswith(LAUNCH+" ")
                or re.fullmatch(r"dotnet (?:build (?:TasksLab/TasksLab|Reference/Reference|Witness/Witness)\.csproj --disable-build-servers -m:1|TasksLab/bin/Debug/net10.0/TasksLab\.dll(?: [a-zA-Z0-9._-]+)*)",code)), "Unexpected command "+code)
    env = dict(os.environ, DOTNET_CLI_UI_LANGUAGE="en-US")
    proc = subprocess.run(argv(code.split(),shell),cwd=base,capture_output=True,encoding="utf-8",
                          errors="replace",env=env,timeout=seconds)
    both = proc.stdout+"\n"+proc.stderr
    require(proc.returncode==status and marker in both,
            f"{code} expected {status} / {marker}, got {proc.returncode}\n"+both[-1800:])
    if code.startswith("dotnet build "):
        require("0 Warning(s)" in both and "0 Error(s)" in both, "Inspect compiler diagnostics "+both[-1200:])
        marker="0 warnings and 0 errors"
    elif code==TEST:
        counts=dict(re.findall(r"(?m)^\s*(total|failed|succeeded|skipped):\s*(\d+)\s*$", both))
        require(counts.get("failed")==counts.get("skipped")=="0" and
                counts.get("succeeded")==counts.get("total") and int(counts["total"])>=2,"Test summary "+both[-400:])
        marker=counts["total"]+" tests passed"
    print(code, "· exit",status,"·",marker,flush=True)
    return dict(command=code,exit=status,observed=marker)


def place_files(n,base,site):
    if n==9:
        for folder in ("copies","fixtures-other"):
            (base/folder).mkdir()
            shutil.copyfile(base/"fixtures/Atlas.dll",base/folder/"Atlas.dll")
    if n==18:
        with ZipFile(site/"atlas-history.zip") as z:
            for name in z.namelist():
                require(name.startswith("cache/") and ".." not in name and "\\" not in name, "Unsafe entry")
                z.extract(name,base/"fixtures")
    if n in (27,28,29):
        (base/{27:"TasksLab",28:"Reference",29:"Witness"}[n]).mkdir()
    if n==21:
        (base/"Loopback").mkdir()


def step(n,doc,site,base,shell):
    place_files(n,base,site)
    rows=[]
    for f in doc.xpath('//figure[starts-with(@data-action,"stage-")]'):
        action=f.get("data-action")[6:]
        code=f.xpath("./pre/code")[0].text_content()
        key=f.get("data-file")
        if action in ("build","test","loopback"):
            require(code==dict(build=BUILD,test=TEST,loopback=LOOPBACK)[action],"Unexpected build step")
            result=trial(base,shell,code,0,"",300)
        elif action=="project":
            result=trial(base,shell,code,0,"",300)
        elif action=="run":
            want=f.getnext().xpath("./code")[0].text
            status=int(f.xpath("./figcaption/span")[0].text_content().rsplit(" ",1)[1])
            result=trial(base,shell,code,status,want)
        elif action=="insert":
            file,anchor=SNIPPETS[key]
            old=read(base/file)
            require(old.count(anchor)==1,"Ambiguous anchor "+key)
            write(base/file,old.replace(anchor,code+anchor))
            continue
        else:
            require(action in ("write","append","replace") and re.fullmatch(r"[a-zA-Z0-9_./-]+",key)
                    and ".." not in key and not key.startswith("/"),"Bad file action "+key)
            dest=base/key
            require(dest.parent.is_dir() and dest.is_file()==(action!="write"),"Initial state "+key)
            write(dest,(read(dest) if action=="append" else "")+code)
            continue
        rows.append(dict(result,listing=f.get("id"),section=f.xpath("preceding::h2[1]/@id")[0]))
    require(any(r["command"]==TEST for r in rows) or (n==27 and any("TasksLab.dll" in r["command"] for r in rows)),f"Chapter {n} needs a test run")
    for k,v in state(n).items():
        require(read(base/k)==v, f"Source mismatch after {n} in {k}")
    if n in GROUPS and (site/(GROUPS[n]+".zip")).is_file():
        with ZipFile(site/(GROUPS[n]+".zip")) as z:
            for k in z.namelist():
                if k.endswith("Atlas-NOTICE.txt"): continue
                require((base/k).read_bytes()==z.read(k) or
                        (k.endswith((".csproj",".slnx",".cmd")) and read(base/k)==z.read(k).decode("utf-8-sig").replace("\r\n","\n")),
                        f"Comparison mismatch at {n} for {k}")
    print("PASS · rendered edits, build and cases ·",n,flush=True)
    return rows


def complete(site,docs,base,shell):
    from .build import ACTIVE
    return {str(display(n)) if n!=26 else "capstone":step(n,docs[name+".html"],site,base,shell) for n,name in zip(ORDER, ACTIVE[-len(ORDER):], strict=True)}


def archives(site):
    from .build import ACTIVE
    for n,id in GROUPS.items():
        if n>len(ACTIVE):
            continue
        with TemporaryDirectory(prefix="MCP reference ") as folder:
            base=Path(folder)
            require((site/(id+".zip")).read_bytes()==package(site,n),"Noncanonical archive")
            with ZipFile(site/(id+".zip")) as z:
                z.extractall(base)
            trial(base,None,BUILD,0,"",300)
            trial(base,None,TEST,0,"",300)
            trial(base,None,LAUNCH+" ReadAsync fixtures/Atlas.dll",0,"Matches: 2")
            if n>=18:
                trial(base,None,LAUNCH+" history Atlas net10.0",4,"1.2.0")
            if 21 in progression(n):
                trial(base,None,LOOPBACK,0,"",300)
            for k,project in [(27,"TasksLab"),(28,"Reference"),(29,"Witness")]:
                if k in progression(n):
                    trial(base,None,BUILD.replace("Inspector.slnx",f"{project}/{project}.csproj"),0,"",300)
            if n==26:
                trial(base,None,LAUNCH+" compose",0,"1.2.0")
            print("PASS · extracted",id,flush=True)
