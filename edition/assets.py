"""Produce two reader inputs. The publisher builds Atlas in an isolated folder."""
from pathlib import Path
import hashlib
import json
import re
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
ED = ROOT / "edition"
CONTROLS = ROOT / ".agents/skills/create-programming-tutorials/assets/reader-controls"
FILES = ("Atlas.dll", "AssemblyMetadata.cs")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(path):
    return path.read_text(encoding="utf-8-sig")


def write(path, text):
    path.write_text(text, encoding="utf-8", newline="\n")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def slug(s):
    require(isinstance(s, str) and re.fullmatch(r"[a-z][a-z0-9-]*", s), f"Invalid ID {s!r}")
    require(s not in {"con", "aux", "prn", "nul"} and not re.fullmatch(r"(com|lpt)\d", s),
            f"Reserved basename {s}")
    return s


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "Duplicate JSON field " + key)
        result[key] = value
    return result


def data(path):
    return json.loads(read(path), object_pairs_hook=unique)


def consolidate():
    src = ROOT / "src" / "Inspection"
    main = read(src / "AssemblyMetadata.cs")
    names = read(src / "TypeNames.cs")
    identity = re.findall(r"^public sealed record AssemblyIdentity\([^\n]+?;\s*$",
                          read(src / "AssemblyScanner.cs"), re.MULTILINE)
    require(len(identity) == 1, "Review the AssemblyIdentity definition before generating the helper")
    imports = {"using System;", "using System.IO;", "using System.Collections.Generic;",
               "using System.Linq;"}
    bodies = []
    for component in (main, names):
        head, body = component.split("namespace Inspection;")
        for line in head.splitlines():
            if line.strip():
                require(line.startswith("using "), "Review the metadata reader's imports")
                imports.add(line.strip())
        bodies.append(body.strip())
    return "\n".join(sorted(imports)) + "\n\nnamespace Inspection;\n\n" + "\n\n".join(
        [identity[0].strip(), *bodies]) + "\n"


def make(out):
    write(out / "AssemblyMetadata.cs", consolidate())
    with tempfile.TemporaryDirectory(prefix="Atlas build ") as tmp:
        work = Path(tmp)
        for file in ("global.json", "Directory.Build.props", "fixtures/Atlas/Atlas.csproj",
                     "fixtures/Atlas/Reader.cs"):
            shutil.copyfile(ROOT / file, work / Path(file).name)
        write(work / "NuGet.Config", "<configuration><packageSources><clear/></packageSources></configuration>")
        # Build only the original course data, excluding any reader or pilot app.
        for args in (["restore", "Atlas.csproj", "--configfile", "NuGet.Config"],
                     ["build", "Atlas.csproj", "-c", "Release", "--no-restore",
                      "-p:DebugType=none", "-p:DebugSymbols=false", "-p:Deterministic=true",
                      "-p:PathMap="+str(work)+"=/_/Atlas"]):
            subprocess.run(["dotnet", *args, "--disable-build-servers", "-m:1"],
                           cwd=work, check=True, timeout=180)
        shutil.copyfile(work / "bin/Release/net10.0/Atlas.dll", out / "Atlas.dll")
    write(out / "Atlas-NOTICE.txt", read(ROOT / "fixtures/Atlas/NOTICE.md"))
    write(out / "SHA256SUMS.txt", "".join(f"{digest(out / f)}  {f}\n" for f in FILES))
