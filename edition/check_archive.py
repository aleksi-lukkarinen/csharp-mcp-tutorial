"""Verify the comparison download separately from the reader's construction."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
from zipfile import ZipFile

from jsonschema import Draft202012Validator

from .assets import data, digest, require, write
from .checkpoint import ARCHIVE, STAGES, compare
from .conversation import CLIENT, listing, manual, raw, run_client
from .peer import check
from .replay import check_dependencies, check_test_summary, execute
from .schema import PAIRS, SHA256
from .verify import verify


def validate(exchange, spec):
    # The last pair here repeats the positive call after the refusal. In the
    # read-only chapter the last pair illustrates an unknown method instead.
    cases = ("discover", "list", "found", "call", "refused", "found")
    tool, = exchange[1]["response"]["result"]["tools"]
    for pair, case in zip(exchange, cases, strict=True):
        for side, shape in zip(("request", "response"), PAIRS[case]):
            Draft202012Validator({**spec, "$ref": "#/$defs/" + shape}).validate(pair[side])
        if case in ("found", "call", "refused"):
            args = pair["request"]["params"]["arguments"]
            Draft202012Validator(tool["inputSchema"]).validate(args)
            if case != "refused":
                result = pair["response"]["result"]["structuredContent"]
                Draft202012Validator(tool["outputSchema"]).validate(result)
    print("PASS · 12 live frames, advertised input and structured output schemas")


def validate_case(spec, case):
    def validate_frame(frame, kind):
        Draft202012Validator({**spec, "$ref": "#/$defs/" + kind}).validate(frame)

    for step in case:
        if "notification" in step:
            validate_frame(step["notification"], "CancelledNotification")
            continue
        msg, reply = step["request"], step["response"]
        shape = {"server/discover": "Discover", "tools/list": "ListTools",
                 "tools/call": "CallTool"}[msg["method"]]
        validate_frame(msg, shape + "Request")
        if "error" in reply:
            validate_frame(reply, "JSONRPCErrorResponse")
            if reply["error"]["code"] == -32022:
                validate_frame(reply, "UnsupportedProtocolVersionError")
            else:
                validate_frame(reply["error"], "InvalidParamsError")
        else:
            validate_frame(reply, shape + "ResultResponse")


def check_launch_examples(docs, base):
    """Compare the Web field alternatives and try their argv, without assuming Web accepted them."""
    pre, client = docs["prerequisites.html"], docs["first-client.html"]
    command = listing(client, "web-command")
    obj = json.loads(listing(client, "web-config"))
    named = json.loads(listing(pre, "named-template"))["mcpServers"]["atlas-lab"]
    require(obj == json.loads(listing(pre, "process-template")) == named, "Process templates differ")
    require(command == listing(pre, "absolute-launch") and
            command.split() == [obj["command"], *obj["args"]], "Absolute command and JSON disagree")
    prefix = "C:/Users/Ada/AssemblyLab/CmdLab"
    expected = ["dotnet", prefix+"/Server/bin/Debug/net10.0/Server.dll", "--root", prefix+"/fixtures"]
    require(command.split() == expected, "Unexpected Web example launch")
    require(json.loads(listing(client, "web-arguments")) ==
            {"path": "fixtures/Atlas.dll", "nameContains": "ReadAsync"}, "Web example arguments changed")
    # Substitute after splitting, so the real absolute paths may include spaces.
    args = [word.replace(prefix, base.as_posix()) for word in command.split()]
    check(args, base/"Client", sdk=True)
    print("PASS · equivalent absolute launch from another folder. Web UI untested.")


def check_stage(site, docs, number, name, spec):
    with tempfile.TemporaryDirectory(prefix="MCP comparison ") as folder:
        base = Path(folder)
        with ZipFile(site/(name + ".zip")) as archive:
            archive.extractall(base)
        compare(base, site, number)
        build = execute("dotnet build Inspector.slnx --disable-build-servers -m:1".split(), base, None)
        print(build.stdout, build.stderr)
        tests = execute("dotnet test --project Tests/Tests.csproj".split(), base, None)
        check_test_summary(tests.stdout, 2)
        (base/"outside").mkdir()
        shutil.copyfile(site/"Atlas.dll", base/"outside/Atlas.dll")
        if number == 6:
            frames = raw(docs["handwritten-requests.html"], base, None)
            validate_case(spec, frames)
            return {"raw": frames}
        client = data(base/"Client/obj/project.assets.json")
        check_dependencies(client)
        result = {"client_libraries": sorted(client["libraries"])}
        if number == 7:
            check_launch_examples(docs, base)
        if number == 8:
            cases = manual(docs["handwritten-replies.html"], base, None)
            for case in cases.values():
                validate_case(spec, case["steps"])
            result["manual"] = cases
        result["restored"] = run_client("restore-real", CLIENT, base, None)
        return result


def run(candidate, schema, evidence):
    site = candidate/"site"
    require(digest(schema) == SHA256, "The provided schema differs from the tagged file")
    docs = verify(site, candidate/"reading-copy.zip")
    require((site/ARCHIVE).is_file(), "Build the review edition first")
    with tempfile.TemporaryDirectory(prefix="MCP comparison ") as folder:
        base = Path(folder)
        # verify() has already checked the exact contents against the allowlist.
        with ZipFile(site/ARCHIVE) as archive:
            archive.extractall(base)
        compare(base, site)
        build = execute("dotnet build Inspector.slnx --disable-build-servers -m:1".split(), base, None)
        print(build.stdout, build.stderr)
        test = execute("dotnet test --project Tests/Tests.csproj".split(), base, None)
        check_test_summary(test.stdout)
        print(test.stdout, test.stderr)
        assets = {name: data(base/name/"obj/project.assets.json") for name in ("Server", "Tests")}
        check_dependencies(assets["Server"])
        dependencies = {name: sorted(info["libraries"]) for name, info in assets.items()}
        (base/"outside").mkdir()
        shutil.copyfile(site/"Atlas.dll", base/"outside/Atlas.dll")
        command = ["dotnet", "Server/bin/Debug/net10.0/Server.dll"]
        missing = subprocess.run(command, cwd=base, capture_output=True, timeout=15, text=True)
        require(missing.returncode == 2 and not missing.stdout and
                missing.stderr.splitlines() == ["Expected --root followed by the trusted sample directory."],
                "Expected usage diagnostic and exit 2 without a sample directory")
        exchange = check([*command, "--root", "fixtures"], base, sdk=True)
        validate(exchange, data(schema))
    spec = data(schema)
    records = {name: check_stage(site, docs, number, name, spec)
               for number, (name, _) in STAGES.items()}
    print("PASS · first four comparison projects and their protocol cases")
    from .advanced import archives
    archives(site)
    if evidence:
        evidence.mkdir()
        for name, value in (("protocol", exchange), ("dependencies", dependencies), ("exchanges", records)):
            write(evidence/(name + ".json"), json.dumps(value, indent=2) + "\n")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("candidate", type=Path)
    cli.add_argument("schema", type=Path)
    cli.add_argument("--evidence", type=Path, help="New folder for public fixture messages and dependencies")
    args = cli.parse_args()
    run(args.candidate, args.schema, args.evidence)
