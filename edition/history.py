"""Generate redistributable lesson data without consulting a package cache or a feed."""
from hashlib import sha256
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from .assets import ROOT, read, write, require
from .checkpoint import zip_bytes


def make_history(out):
    files = {"cache/NOTICE.txt": (read(ROOT/"fixtures/Atlas/NOTICE.md") +
             "\nSimulated package layout for the package investigation. Built from the course Reader.cs "
             "with SDK 10.0.405. The 1.3.0 variant has only the single-parameter method. "
             "The package labels are hypothetical. No NuGet package was downloaded.\n").encode()}
    original = read(ROOT/"fixtures/Atlas/Reader.cs")
    marker = "    public Task<string> ReadAsync(string path) =>"
    require(original.count(marker)==1, "Review the Atlas variant")
    short = original.split(marker)[0] + marker + " File.ReadAllTextAsync(path);\n}\n"
    sums=[]
    for version in ("1.0.0","1.1.0","1.3.0"):
        with TemporaryDirectory(prefix="Atlas sample ") as folder:
            temp=Path(folder)
            for name in ("global.json","Directory.Build.props"):
                write(temp/name,read(ROOT/name))
            write(temp/"NuGet.Config", "<configuration><packageSources><clear/></packageSources></configuration>")
            write(temp/"Atlas.csproj",read(ROOT/"fixtures/Atlas/Atlas.csproj"))
            write(temp/"Reader.cs",short if version=="1.3.0" else original)
            subprocess.run(["dotnet","build","Atlas.csproj","--disable-build-servers","-m:1","-c","Release",
                            "-p:Version="+version,"-p:AssemblyVersion=1.0.0.0","-p:DebugType=none",
                            "-p:DebugSymbols=false","-p:Deterministic=true","-p:PathMap="+folder+"=/_/Atlas"],
                           cwd=temp,check=True,timeout=120)
            key="atlas/"+version+"/lib/net10.0/Atlas.dll"
            payload=(temp/"bin/Release/net10.0/Atlas.dll").read_bytes()
            files["cache/"+key]=payload
            sums.append(f"{sha256(payload).hexdigest()}  {key}\n")
    files["cache/SHA256SUMS.txt"]="".join(sums).encode()
    (out/"atlas-history.zip").write_bytes(zip_bytes(files))
