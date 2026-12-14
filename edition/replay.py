"""Reproduce the rendered Chapter 5 in an empty directory. Run only trusted source."""
import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from .assets import data, digest, read, require, write
from .checkpoint import ARCHIVE, compare
from .peer import check, EXPECTED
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
                or args[1:] == ["test","--project","Tests/Tests.csproj"], "Unknown command")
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
    # Only use a shell after the small token grammar in command() has checked
    # every token. File edits and the direct protocol probe never use a shell.
    argv = args
    if shell:
        name, prefix, suffix = shell
        line = " ".join(args)
        if args[0] == "mkdir":
            # A PowerShell cmdlet has no native process exit code.
            suffix = "\nif (-not $?) { exit 1 }" if name == "PowerShell 7" else ""
        argv = [*prefix, line + suffix]
    env = os.environ.copy()
    if args[1:2] == ["test"]:
        env["DOTNET_CLI_UI_LANGUAGE"] = "en-US"
    proc = subprocess.run(argv, cwd=base, capture_output=True, encoding="utf-8",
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


def check_test_summary(stdout):
    # Check that MTP actually discovered and executed the one test.
    for label, count in (("total",1),("succeeded",1),("failed",0),("skipped",0)):
        require(re.search(rf"(?m)^\s*{label}:\s*{count}\s*$", stdout),
                "Expected one executed, passing MSTest in English MTP output")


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


def run(candidate, shells=()):
    site=candidate/"site"
    docs=verify(site,candidate/"reading-copy.zip")
    for shell in shells or [None]:
        label = shell[0] if shell else "direct"
        for route in ("copy","download"):
            with tempfile.TemporaryDirectory(prefix="MCP reader ") as folder:
                served = replay(site, docs["first-server.html"], route, Path(folder), shell)
            scope = "real stdio server" if served else "ordinary C# search only"
            print(f"PASS · {label} · {route} · {scope}")
    return served


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("candidate",type=Path)
    cli.add_argument("--windows-shells", action="store_true",
                     help="Replay the construction from scratch in each Windows shell")
    cli.add_argument("--git-bash", type=Path, help="Path to Git for Windows bin/bash.exe")
    options = cli.parse_args()
    require(not options.git_bash or options.windows_shells, "--git-bash needs --windows-shells")
    run(options.candidate, windows_shells(options.git_bash) if options.windows_shells else ())
