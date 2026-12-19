"""Reproduce the rendered practical chapters in an empty directory. Run only trusted source."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from .assets import data, digest, read, require, write
from .checkpoint import ARCHIVE, compare
from .peer import check, EXPECTED
from .conversation import argv, listing, manual, postman_check, raw, run_client
from .build import PRACTICE, ACTIVE
from .advanced import complete
from .verify import verify


def path(base, value):
    require(bool(re.fullmatch(r"[a-zA-Z0-9._/-]+",value)) and
            not any(x in (".","..","") for x in value.split("/")), "Invalid relative path")
    destination=base/value
    require(destination.resolve().is_relative_to(base.resolve()), "Outside workspace")
    return destination


def command(code, kind):
    args=code.split()
    require(bool(args) and args[0]=="dotnet" and len(args)>1, "Use a single dotnet command")
    require(all(re.fullmatch(r"[a-zA-Z0-9/.:-]+",t) and not t.startswith("/") and ".." not in t
                for t in args) and "\n" not in code, "Unsupported command format")
    if kind=="command":
        require(args[1] in ("new","build","sln","add","restore","--version")
                or args[1:] == ["run","--file","SchemaLab.cs"] or args[1:] == ["test","--project","Tests/Tests.csproj"], "Unknown command")
    else:
        require(args[1]=="Server/bin/Debug/net10.0/Server.dll", "Launch the built reader program")
    return args


def windows_shells(git_bash):
    require(os.name == "nt", "Native shell comparison requires a Windows machine")
    if git_bash is None:
        git_bash = Path(os.environ["ProgramFiles"]) / "Git" / "bin" / "bash.exe"
    require(git_bash.is_file(), "Supply the Git for Windows bin/bash.exe using --git-bash")
    pwsh = shutil.which("pwsh.exe")
    require(pwsh, "PowerShell 7 (pwsh.exe) is missing from PATH")
    return [
        ("Command Prompt", [os.environ["ComSpec"], "/d", "/c"], ""),
        ("PowerShell 7", [pwsh, "-NoProfile", "-NonInteractive", "-Command"], "\nexit $LASTEXITCODE"),
        ("Git Bash", [str(git_bash), "--noprofile", "--norc", "-c"], ""),
    ]


def execute(args, base, shell):
    env = os.environ.copy()
    if args[1:2] == ["test"]:
        env["DOTNET_CLI_UI_LANGUAGE"] = "en-US"
    proc = subprocess.run(argv(args, shell), cwd=base, capture_output=True, encoding="utf-8",
                          errors="replace", timeout=300, env=env)
    require(proc.returncode == 0,
            f"Failed {args} with {proc.returncode}\n{proc.stdout}\n{proc.stderr}")
    print(" ".join(args), "· exit", proc.returncode, flush=True)
    return proc


def check_dependencies(assets):
    framework=assets["project"]["frameworks"]["net10.0"]
    names={k.lower() for k in framework["dependencies"]}
    sdk={n for n in names if n.startswith("modelcontextprotocol")}
    require(sdk=={"modelcontextprotocol.core"},"Use only the Core MCP SDK directly")
    require("modelcontextprotocol.core/2.4.1" in {k.lower() for k in assets["libraries"]},
            "Unexpected resolved MCP SDK version")
    print("Direct dependencies:", ", ".join(sorted(names)))


def check_test_summary(stdout, total=1):
    # Check that MTP actually discovered and executed the required tests.
    for label, count in (("total",total),("succeeded",total),("failed",0),("skipped",0)):
        require(re.search(rf"(?m)^\s*{label}:\s*{count}\s*$", stdout),
                "Unexpected test counts in English MTP output")


def replay(site, doc, route, base, shell=None):
    require(not any(base.iterdir()), "Reader folder must be empty")
    previous, pending = None, None
    local_match=local_empty=served=tested=False
    edits=0
    comparisons = {"compare-local": "Server/Program.cs", "compare-handler": "Server/SearchTools.cs",
                   "compare-access": "Server/SampleAccess.cs", "compare-server": "Server/Program.cs",
                   "compare-test": "Tests/AccessTests.cs"}
    for f in doc.xpath('//figure[@data-action]'):
        action=f.get("data-action")
        code=f.xpath("./pre/code")[0].text_content()
        key=f.get("id")
        if action=="read":
            if key in comparisons:
                require(read(base/comparisons[key]) == code+"\n", "Comparison drift: "+key)
            continue
        dest=f.get("data-file")
        print(route, f.get("id"), action, dest, flush=True)
        require(not served, "Put the final serve check after the construction")
        require(not pending or action=="after","A before excerpt needs its replacement")
        if action in ("write","replace","append","helper","fixture","before","after"):
            target=path(base,dest)
            require(target.parent.is_dir(), "A directory was never created for "+dest)
            require(target.is_file()==(action in ("replace","append","before","after")),
                    "Wrong starting file state for "+dest)
            if action=="fixture":
                require(dest=="fixtures/Atlas.dll" and dest==code, "Wrong fixture destination")
                shutil.copyfile(site/"Atlas.dll",target)
            elif action=="helper":
                require(dest=="Server/AssemblyMetadata.cs","Unexpected helper destination")
                if route=="copy":
                    write(target,code)
                else:
                    shutil.copyfile(site/"AssemblyMetadata.cs",target)
                require(digest(target)==digest(site/"AssemblyMetadata.cs"), "Copied source differs")
            elif action=="before":
                require(read(target).count(code)==1,"Edit anchor must occur once")
                pending=(dest,code)
            elif action=="after":
                require(pending and pending[0]==dest,"Edit has no matching before excerpt")
                write(target,read(target).replace(pending[1],code,1))
                pending=None
                edits+=1
            else:
                write(target, (read(target) if action=="append" else "")+code+"\n")
                edits+=1
        elif action=="mkdir":
            require(code.startswith("mkdir "), "Show the actual mkdir command")
            folder = path(base, code[6:])
            require(not folder.exists(), "Use a fresh folder")
            if shell:
                execute(["mkdir", code[6:]], base, shell)
            else:
                folder.mkdir()
            require(folder.is_dir(), "Folder not created")
        elif action in ("command","run","serve"):
            args=command(code,action)
            if action=="serve":
                require(local_match and local_empty,"Missing earlier observations")
                require(tested, "Missing focused test")
                # Place a real second copy for the refusal case, as in File Explorer.
                (base/"outside").mkdir()
                shutil.copyfile(site/"Atlas.dll",base/"outside/Atlas.dll")
                check_dependencies(data(base/"Server/obj/project.assets.json"))
                require(digest(base/"outside/Atlas.dll")==digest(base/"fixtures/Atlas.dll"),
                        "Outside copy differs from fixture")
                check(args,base,sdk=True)
                served=True
            else:
                previous=execute(args,base,shell)
                if action=="command" and args[1] in ("build","test"):
                    print(previous.stdout, previous.stderr, flush=True)
                    if args[1]=="test":
                        check_test_summary(previous.stdout)
                        tested=True
                if action=="run":
                    require(previous.stdout=="","Local example unexpectedly wrote to stdout")
                    lines=previous.stderr.splitlines()
                    if args[-1]=="NoSuchMember":
                        require(lines==["Matches: 0"], "Expected successful absence")
                        local_empty=True
                    elif lines and lines[0]=="Matches: 2":
                        require(sorted(lines[1:])==EXPECTED, "Wrong local declarations")
                        local_match=True
                    print("stdout empty · stderr", *lines, sep="\n")
        elif action in ("stdout","stderr"):
            require(previous and getattr(previous,action).rstrip("\n")==code,
                    "Printed output differs for "+f.get("id"))
        else:
            raise ValueError("Unknown action "+str(action))
    require(pending is None and edits>=3 and local_match and local_empty, "Incomplete construction")
    require(served or data(site/"inventory.json")["mode"]=="proof","Stdio check is required")
    require(digest(base/"fixtures/Atlas.dll")==digest(site/"Atlas.dll"),"Fixture changed")
    if (site/ARCHIVE).exists():
        compare(base,site)
    return served


def continue_lesson(site, docs, base, shell, postman):
    """Apply new edits to the same reader-built solution, in the order printed."""
    record = {"client": [], "postman": []}
    allowed = {6: {"Tests/WireTests.cs"}, 7: {"Client/Program.cs"},
               8: {"Client/HandTransport.cs", "Client/Program.cs", "SchemaLab.cs"}}
    for number, name in enumerate(PRACTICE, 6):
        doc = docs[name + ".html"]
        written = set()
        events = []
        for f in doc.xpath("//figure[@data-action]"):
            action, key, file = (f.get(a) for a in ("data-action", "id", "data-file"))
            if action in ("read", "send", "answer"):
                continue  # The two interactive exercises consume their own ordered inputs.
            code = listing(doc, key)
            if action in ("write", "replace", "append"):
                require(file in allowed[number], "Unexpected edit " + file)
                dest = path(base, file)
                require(dest.parent.is_dir() and dest.is_file() == (action != "write"),
                        "Incorrect initial file state: " + file)
                require((file in written) == (action == "append"), "Unexpected edit order")
                write(dest, (read(dest) if action == "append" else "") + code + "\n")
                written.add(file)
            elif action == "command":
                args = command(code, action)
                proc = execute(args, base, shell)
                if args[1] == "run":
                    lines = proc.stdout.strip().splitlines()
                    require(lines == ["normal | Y Y Y", "missing name | N Y N", "missing path | N Y N",
                                      "number | N N N", "null | N N N", "outside | Y Y Y", "zero matches | Y Y Y"], "Schema loss")
                    record["projection"]=lines
                    events.append("schema")
                if args[1] == "test":
                    check_test_summary(proc.stdout, 2)
                    events.append("test")
                if args[1] == "build":
                    check_dependencies(data(base/"Client/obj/project.assets.json"))
            elif action == "raw":
                require(not written, "Explain the exchange before writing its test")
                record["raw"] = raw(doc, base, shell)
                events.append("raw")
            elif action == "client":
                record["client"].append(run_client(key, code, base, shell))
                events.append(key)
            elif action == "postman":
                result = postman_check(key, code, base, shell, postman)
                if result:
                    output = doc.get_element_by_id("postman-output-" + key.split("-")[-1], None)
                    if output is not None:
                        require(json.loads(output.xpath("./pre/code")[0].text_content()) == result["result"],
                                "Displayed Postman result differs from the CLI")
                    record["postman"].append(result)
                events.append(key)
            elif action == "manual":
                record["manual"] = manual(doc, base, shell)
                events.append("manual")
            else:
                raise ValueError("Unexpected action " + action)
        require(written == allowed[number], "Missing reader edit")
        required = {6: ["raw", "test"], 7: ["list-client", "run-found", "run-miss", "run-refusal", "run-again",
                                            *(f"postman-{i}" for i in range(5))],
                    8: ["manual", "schema", "restore-real"]}
        require(events == required[number], f"Missing or reordered exercise in {number}: {events}")
        if (site/ARCHIVE).exists():
            compare(base, site, number)
    return record


def portable_shells():
    require(os.name != "nt", "Use --windows-shells on Windows")
    require(shutil.which("bash") and shutil.which("pwsh"), "Requires GNU Bash and PowerShell 7")
    return [("GNU Bash", ["bash", "--noprofile", "--norc", "-c"], ""),
            ("PowerShell 7", ["pwsh", "-NoProfile", "-NonInteractive", "-Command"], "\nexit $LASTEXITCODE")]


def run(candidate, shells=(), postman=False, evidence=None):
    site=candidate/"site"
    docs=verify(site,candidate/"reading-copy.zip")
    if evidence:
        evidence.mkdir()
    def reproduce(pair):
        shell, route = pair
        label = shell[0] if shell else "direct"
        with tempfile.TemporaryDirectory(prefix="MCP reader ") as folder:
            base = Path(folder)
            served = replay(site, docs["first-server.html"], route, base, shell)
            require(served, "Need a working server")
            info = continue_lesson(site, docs, base, shell, postman)
            info["chapters"] = complete(site,docs,base,shell)
            if evidence:
                info.update(shell=label, helper=route, inventory_sha256=digest(site/"inventory.json"))
                file = label.replace(" ", "-").lower() + "-" + route + ".json"
                write(evidence/file, json.dumps(info, indent=2) + "\n")
        print(f"PASS · {label} · {route} · through the capstone · real server restored")
        return served

    pairs = [(shell, route) for shell in shells or [None] for route in ("copy", "download")]
    # Independent temporary workspaces let us run the two direct builds together.
    # Avoid concurrent host sessions for the shell or external CLI checks.
    with ThreadPoolExecutor(max_workers=1 if shells or postman else 2) as pool:
        return all(pool.map(reproduce, pairs))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("candidate",type=Path)
    cli.add_argument("--windows-shells", action="store_true",
                     help="Replay the construction from scratch in each Windows shell")
    cli.add_argument("--git-bash", type=Path, help="Path to Git for Windows bin/bash.exe")
    cli.add_argument("--portable-shells", action="store_true", help="Run through GNU Bash and pwsh on Unix")
    cli.add_argument("--postman", action="store_true", help="Also run the local Postman CLI exercises")
    cli.add_argument("--evidence", type=Path, help="New directory for the public fixture exchanges")
    options = cli.parse_args()
    require(not options.git_bash or options.windows_shells, "--git-bash needs --windows-shells")
    require(not (options.windows_shells and options.portable_shells), "Choose one platform")
    shells = windows_shells(options.git_bash) if options.windows_shells else (
        portable_shells() if options.portable_shells else ())
    run(options.candidate, shells, options.postman, options.evidence)
