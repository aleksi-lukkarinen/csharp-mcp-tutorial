"""Rehearse the two directions of the exchange with the reader's actual processes."""
from contextlib import contextmanager
import json
import queue
import re
import shutil
import subprocess
import threading
import time

from .assets import require
from .peer import EXPECTED, META

SERVER = "dotnet Server/bin/Debug/net10.0/Server.dll --root fixtures"
CLIENT = "dotnet Client/bin/Debug/net10.0/Client.dll"
CLIENT_ARGS = {"list-client": "", "run-found": "", "run-miss": " NoSuchMember",
               "run-refusal": " ReadAsync outside/Atlas.dll", "run-again": "", "restore-real": ""}
CASES = ("true", "fake", "error", "mismatch")
FAKE = "System.Threading.Tasks.Task<System.String> ReadAsync(System.String path, System.Int32 retries)"


def listing(doc, key):
    return doc.get_element_by_id(key).xpath("./pre/code")[0].text_content()


def one_line(line):
    require("\n" not in line and "\r" not in line, "One message per physical line")
    return json.loads(line)


def inputs(doc, action, keys):
    figures = doc.xpath("//figure[@data-action=$action]", action=action)
    require([f.get("id") for f in figures] == keys, "Missing or reordered " + action)
    return [listing(doc, key) for key in keys]


def argv(args, shell):
    # All callers first match a fixed command or the restricted dotnet grammar.
    if not shell:
        return args
    name, prefix, suffix = shell
    if args[0] == "mkdir":
        suffix = "\nif (-not $?) { exit 1 }" if name == "PowerShell 7" else ""
    return [*prefix, " ".join(args) + suffix]


@contextmanager
def exchange(base, line, shell, expected):
    """Keep stdin open between turns and bound reads on Windows as well as Unix."""
    with subprocess.Popen(argv(line.split(), shell), cwd=base, stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="utf-8") as child:
        messages = queue.Queue()
        errors = []

        def read_output():
            for value in child.stdout:
                messages.put(value)
            messages.put(None)

        def read_error():
            errors.extend(child.stderr)

        def receive():
            try:
                frame = messages.get(timeout=20)
            except queue.Empty as err:
                raise TimeoutError("No complete message from " + line) from err
            require(frame and frame.endswith("\n"), "Peer closed before a complete message")
            return json.loads(frame)

        def send(value):
            one_line(value)
            child.stdin.write(value + "\n")
            child.stdin.flush()

        workers = [threading.Thread(target=fn, daemon=True) for fn in (read_output, read_error)]
        for worker in workers:
            worker.start()
        try:
            yield send, receive, child, errors
            child.stdin.close()
            require(child.wait(timeout=15) == expected, "Unexpected exit for " + line)
            for worker in workers:
                worker.join(timeout=3)
                require(not worker.is_alive(), "A peer left an output stream open")
            require(messages.get_nowait() is None, "Unexpected additional stdout")
        finally:
            if child.poll() is None:
                child.kill()
                child.wait(timeout=5)


def request_sequence(lines):
    packets = [one_line(line) for line in lines]
    require([m["id"] for m in packets] == [1, 2, 3, "3", 4, 5, 6, 7], "Wrong typed IDs")
    for pos, msg in enumerate(packets):
        method = ("server/discover", "tools/list")[pos] if pos < 2 else "tools/call"
        params = {"_meta": dict(META)}
        if pos >= 2:
            args = {"path": "outside/Atlas.dll" if pos == 5 else "fixtures/Atlas.dll",
                    "nameContains": "NoSuchMember" if pos == 4 else "ReadAsync"}
            params.update(name="search_api", arguments=args)
        if pos == 6:
            params["_meta"]["io.modelcontextprotocol/protocolVersion"] = "2099-01-01"
        require(msg == {"jsonrpc": "2.0", "id": msg["id"], "method": method, "params": params},
                "Unexpected input in send-" + str(pos+1))
    return packets


def raw(doc, base, shell):
    line = listing(doc, "raw-server")
    require(line == SERVER, "Unexpected raw launch")
    lines = inputs(doc, "send", ["send-" + str(i) for i in range(1, 9)])
    requests = request_sequence(lines)
    transcript = []
    with exchange(base, line, shell, 0) as (send, receive, _, errors):
        for i, msg in enumerate(requests, 1):
            send(lines[i-1])
            response = receive()
            require(response["id"] == msg["id"] and response == json.loads(listing(doc, f"reply-{i}")),
                    f"Reply {i} differs from the displayed JSON")
            transcript.append({"request": msg, "response": response})
    require(transcript[6]["response"]["error"]["code"] == -32022, "Unsupported revision expected")
    require(transcript[2]["response"]["result"] == transcript[7]["response"]["result"],
            "Expected recovery with the original declarations")
    logs = "".join(errors).splitlines()
    require(logs and re.fullmatch(r"Assembly Inspector PID [0-9]+", logs[0]), "Missing server PID")
    require(logs[1:] == ["Starting search_api", "Matches: 2"]*2 +
            ["Starting search_api", "Matches: 0", "Starting search_api", "Starting search_api", "Matches: 2"],
            "Unexpected handler activity or stream contamination")
    print("PASS · eight typed messages, refusal, unsupported revision, recovery, EOF exit 0")
    return transcript


def manual(doc, base, shell):
    line = listing(doc, "hand-client")
    require(line == CLIENT + " --manual", "Unexpected hand transport launch")
    keys = ["hand-discover", "hand-list"] + ["hand-" + case for case in CASES]
    responses = dict(zip(keys, inputs(doc, "answer", keys), strict=True))
    observed = {}
    for case, status in zip(CASES, (0, 0, 2, 3), strict=True):
        steps = []
        with exchange(base, line, shell, status) as (send, receive, child, errors):
            for method, key in zip(("server/discover", "tools/list", "tools/call"),
                                   keys[:2] + ["hand-" + case], strict=True):
                msg = receive()
                params = msg["params"]
                require(msg["method"] == method and
                        params["_meta"]["io.modelcontextprotocol/protocolVersion"] == "2026-07-28",
                        "Unexpected client message")
                if method == "tools/call":
                    require(params["name"] == "search_api" and params["arguments"] ==
                            {"path": "fixtures/Atlas.dll", "nameContains": "ReadAsync"}, "Changed real call")
                reply = one_line(responses[key])
                wrong = case == "mismatch" and method == "tools/call"
                require((reply["id"] != msg["id"]) == wrong, "Unexpected correlation for " + key)
                start = time.monotonic()
                send(responses[key])
                steps.append({"request": msg, "response": reply})
            # Leave input open. EOF must not be the cause of the timed-out request.
            require(child.wait(timeout=15) == status, "Unexpected hand exchange outcome")
            if case == "mismatch":
                require(time.monotonic()-start >= 3.5, "Mismatch did not exercise the bounded wait")
                cancel = receive()
                require(cancel["method"] == "notifications/cancelled" and
                        cancel["params"]["requestId"] == msg["id"], "Expected cancellation for outstanding ID")
                steps.append({"notification": cancel})
        log = "".join(errors)
        require("Assembly Inspector PID" not in log and log.count("Enter one reply line.") == 3,
                "Unexpected server or prompt count")
        if not status:
            expected = EXPECTED if case == "true" else [EXPECTED[0], FAKE]
            require(log.splitlines()[-3:] == ["Matches: 2", *expected], "Incorrect signature display")
        else:
            marker = "Protocol error -32602" if status == 2 else "No matching reply before the deadline."
            require(marker in log and "Matches:" not in log, "Expected failure without results")
        observed[case] = {"steps": steps, "exit": status}
        print("PASS · manual", case, "· exit", status)
    return observed


def run_client(key, code, base, shell):
    require(code == CLIENT + CLIENT_ARGS[key], "Unexpected client command " + key)
    proc = subprocess.run(argv(code.split(), shell), cwd=base, capture_output=True, encoding="utf-8", timeout=40)
    require(proc.returncode == int(key == "run-refusal"), "Wrong client exit " + key)
    lines = proc.stdout.splitlines()
    log = proc.stderr
    require("Revision 2026-07-28" in log and "Tool search_api" in log and
            "Server | Assembly Inspector PID " in log, "Missing server identity or listing")
    if key == "list-client":
        require(not lines and "Starting search_api" not in log, "Listing unexpectedly called the tool")
    elif key == "run-refusal":
        require(not lines and "Tool failed for outside/Atlas.dll" in log and
                "Matches:" not in log, "Missing client refusal")
    else:
        expected = ["Matches: 0"] if key == "run-miss" else ["Matches: 2", *EXPECTED]
        require(lines == expected and "Server | " + lines[0] in log, "Client output mismatch")
    print(code, "·", key, "· exit", proc.returncode)
    return {"case": key, "exit": proc.returncode, "stdout": lines}


def postman_command(i):
    name = "NoSuchMember" if i == 2 else "ReadAsync"
    path = "outside/Atlas.dll" if i == 3 else "fixtures/Atlas.dll"
    operation = "list" if i == 0 else f"call search_api --arg path={path} --arg nameContains={name}"
    return f"postman mcp tools {operation} --json --protocol-version 2026-07-28 --allow-stdio -- {SERVER}"


def postman_launcher(found):
    # Chapter 1 uses the npm distribution's .cmd shim in all three Windows shells.
    return "postman.cmd" if (found or "").lower().endswith(".cmd") else "postman"


def postman_check(key, line, base, shell, enabled):
    i = int(key.removeprefix("postman-"))
    require(0 <= i <= 4 and line == postman_command(i), "Unexpected Postman invocation")
    if not enabled:
        print("NOT RUN · Postman CLI · use --postman for this optional host")
        return
    args = line.split()
    args[0] = postman_launcher(shutil.which("postman"))
    proc = subprocess.run(argv(args, shell), cwd=base, capture_output=True, encoding="utf-8", timeout=80)
    require(proc.returncode == int(i == 3), "Unexpected Postman exit " + key)
    value = json.loads(proc.stdout)
    if i == 0:
        tool, = value["tools"]
        require(tool["name"] == "search_api" and set(tool["inputSchema"]["required"]) ==
                {"path", "nameContains"}, "Postman list did not match")
    elif i == 3:
        require(value["isError"] and "Only fixtures/Atlas.dll" in value["content"][0]["text"],
                "Missing Postman tool error")
    else:
        rows = value["structuredContent"]["declarations"]
        require(json.loads(value["content"][0]["text"]) == value["structuredContent"] and
                sorted(row["signature"] for row in rows) == ([] if i == 2 else EXPECTED),
                "Postman results did not match")
    print(key, "· verified Postman 2026-07-28 · exit", proc.returncode)
    return {"case": key, "exit": proc.returncode, "result": value}
