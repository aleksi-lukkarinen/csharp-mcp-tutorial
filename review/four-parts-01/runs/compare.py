"""Check the retained review records offline using Python's standard library."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

RUNS = Path(__file__).resolve().parent
REVIEW = RUNS.parent


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def require(condition, label):
    if not condition:
        raise ValueError(label)


def digest(content):
    return sha256(content).hexdigest()


def check_copy(revisions):
    current = revisions["05"]
    for number in ("02", "03", "04"):
        for field in ("all_listing_payloads", "replay_actions", "archives"):
            require(revisions[number][field] == current[field], (number, field))
    require(revisions["03"]["external_links"] == current["external_links"], "Reference list")
    archive = REVIEW / "reading-copy.zip"
    require(digest(archive.read_bytes()) == current["zip_sha256"], "Review ZIP")
    with ZipFile(archive) as book:
        raw = book.read("inventory.json")
        require(raw == (REVIEW / "inventory.json").read_bytes(), "Inventory copy")
        require(digest(raw) == current["inventory_sha256"], "Inventory fingerprint")
        record = load(REVIEW / "editorial.json")
        require(record["inventory_sha256"] == digest(raw), "Editorial record")
        require(len(record["observations"]) == 105 and not record["unresolved_blockers"],
                "Review completeness")
        files = json.loads(raw)["files"]
        require(sorted(book.namelist()) == sorted([*files, "inventory.json"]), "File names")
        for name, fingerprint in files.items():
            require(digest(book.read(name)) == fingerprint, name)
        require(len(current["archives"]) == 11, "Archive count")
        for name, fingerprint in current["archives"].items():
            require(files[name] == fingerprint, name)
            with ZipFile(BytesIO(book.read(name))) as project:
                require(project.testzip() is None, name)
        final = "assembly-inspector-final.zip"
        require(book.read(final) == (REVIEW / final).read_bytes(), "Comparison project")
    print("PASS · review ZIP, inventory, editorial record, downloads and revision comparisons")


def outcome(run):
    # Old bookmark locations can differ. Keep the chapter, reading order,
    # command, exit status and exact output fragment for each comparison.
    rows = [(chapter, trial["command"], trial["exit"], trial["observed"])
            for chapter, trials in run["chapters"].items() for trial in trials]
    require(len(rows) == 218, "Expected 218 later trials")
    require(list(run["chapters"]) == [str(i) for i in range(8, 28)] + ["capstone"],
            "Chapter order")
    require(len(run["raw"]) == 8 and len(run["projection"]) == 7, "Worksheet count")
    require([entry["exit"] for entry in run["client"]] == [0, 0, 0, 1, 0, 0], "Client exits")
    require({k: v["exit"] for k, v in run["manual"].items()} ==
            {"true": 0, "fake": 0, "error": 2, "mismatch": 3}, "Manual exits")
    for chapter, count in (("27", 25), ("capstone", 28)):
        require(any(r["observed"] == f"{count} tests passed" for r in run["chapters"][chapter]),
                (chapter, count))
    return run["client"], run["raw"], run["manual"], run["projection"], rows


def main():
    revisions = load(REVIEW / "revisions.json")
    check_copy(revisions)
    comparison = None
    postman = []
    for stem, label, revision in (("direct", "direct", "05"), ("gnu-bash", "GNU Bash", "02"),
                                  ("powershell-7", "PowerShell 7", "02")):
        for helper in ("copy", "download"):
            name = f"{stem}-{helper}.json"
            run = load(RUNS / name)
            require((run["shell"], run["helper"]) == (label, helper), name)
            require(run["inventory_sha256"] == revisions[revision]["inventory_sha256"], name)
            current = outcome(run)
            if comparison is None:
                comparison = current
            require(comparison == current, name)
            if stem == "gnu-bash":
                postman.append(run["postman"])
            else:
                require(run["postman"] == [], name)
    print("PASS · six equivalent replays, including 218 later trials per workspace")
    extras = load(RUNS / "postman05.json")
    require([x["helper"] for x in extras] == ["copy", "download"], "Supplemental routes")
    for extra in extras:
        require(extra["inventory_sha256"] == revisions["05"]["inventory_sha256"], "Supplement")
        postman.append(extra["postman"])
    require([entry["exit"] for entry in postman[0]] == [0, 0, 0, 1, 0], "Postman exits")
    require(all(run == postman[0] for run in postman), "Postman results")
    print("PASS · five identical Postman CLI outcomes per shell and helper route")


if __name__ == "__main__":
    main()
