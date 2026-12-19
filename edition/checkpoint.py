"""Package an explicit source allowlist for comparison after the practical lesson."""
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from .assets import ED, read, require

ID = "atlas-stdio-v1"
ARCHIVE = ID + ".zip"
SOURCE = ED / "checkpoints" / ID
PROJECT_FILES = (
    "global.json", "Inspector.slnx", "Server/Server.csproj", "Server/Program.cs",
    "Server/SampleAccess.cs", "Server/SearchTools.cs", "Tests/Tests.csproj", "Tests/AccessTests.cs",
)
# Each stage keeps only the files added or changed since its predecessor.
STAGES = {
    6: ("atlas-wire-v1", ("Tests/WireTests.cs",)),
    7: ("atlas-client-v1", ("Inspector.slnx", "Client/Client.csproj", "Client/Program.cs")),
    8: ("atlas-replies-v1", ("Client/Program.cs", "Client/HandTransport.cs", "SchemaLab.cs")),
}
SUPPLIED = {"Server/AssemblyMetadata.cs": "AssemblyMetadata.cs",
            "fixtures/Atlas.dll": "Atlas.dll", "fixtures/Atlas-NOTICE.txt": "Atlas-NOTICE.txt"}


def zip_bytes(files):
    # Stable order, timestamps and file permissions keep identical rebuilds comparable.
    buffer = BytesIO()
    with ZipFile(buffer, "w") as archive:
        for name, payload in sorted(files.items()):
            info = ZipInfo(name)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, payload, compress_type=ZIP_DEFLATED)
    return buffer.getvalue()


def sources(number):
    files = {name: SOURCE/name for name in PROJECT_FILES}
    for stage in range(6, number + 1):
        key, changed = STAGES[stage]
        files.update({name: SOURCE.parent/key/name for name in changed})
    return files


def bundle(site, number=5):
    files = {name: read(path).encode() for name, path in sources(number).items()}
    files.update({name: (site/asset).read_bytes() for name, asset in SUPPLIED.items()})
    return zip_bytes(files)


def compare(workspace: Path, site: Path, number=5):
    # No checkpoint file enters the reconstruction. Compare only after execution.
    checkpoint = ID if number == 5 else STAGES[number][0]
    project = sources(number)
    with ZipFile(site/(checkpoint + ".zip")) as archive:
        require(sorted(archive.namelist()) == sorted((*project, *SUPPLIED)),
                "Unexpected checkpoint file")
        for name in project:
            require(read(workspace/name) == archive.read(name).decode(), "Checkpoint drift: " + name)
        for name, asset in SUPPLIED.items():
            require(archive.read(name) == (site/asset).read_bytes(), "Asset drift: " + asset)
            if asset != "Atlas-NOTICE.txt":
                require((workspace/name).read_bytes() == archive.read(name), "Input drift: " + name)
    print("PASS · reconstructed project and supplied inputs agree with", checkpoint)
