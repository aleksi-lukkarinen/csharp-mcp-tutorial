"""Check the printed TasksLab peer over stdio. No network calls from the test."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import threading
import time
import uuid

import jsonschema


if not __debug__:
    raise SystemExit("Run Python without optimization so test assertions remain active.")
if len(sys.argv) != 2:
    raise SystemExit("In an isolated built workspace run python verify_tasks.py schema.json")
schema = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
canonical = json.dumps(schema, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
expected = "1b93cfe469143d08c4bf4a7c7f1cac587a96ca13d7b9f1ca885094a7c61ae3f4"
assert hashlib.sha256(canonical.encode()).hexdigest() == expected, "Review the schema revision."
app = Path("TasksLab/bin/Debug/net10.0/TasksLab.dll")
assert app.is_file() and Path("fixtures/cache/atlas").is_dir()
extension = "io.modelcontextprotocol/tasks"
capabilities = {"extensions": {extension: {}}, "elicitation": {"form": {}}}
validated = 0


def validate(name, instance):
    global validated
    subschema = {"$defs": schema["$defs"], "$ref": "#/$defs/" + name}
    checker = jsonschema.Draft202012Validator(subschema)
    assert checker.is_valid(instance), f"Invalid {name}"
    validated += 1


def rpc(method, params, profile="usual", caps=True, error=None):
    meta = {
        "io.modelcontextprotocol/protocolVersion": "2026-07-28",
        "io.modelcontextprotocol/clientCapabilities": capabilities if caps else {},
    }
    request = {
        "jsonrpc": "2.0", "id": 1, "method": method, "params": {"_meta": meta, **params}
    }
    kind = {
        "tasks/get": "GetTask", "tasks/update": "UpdateTask", "tasks/cancel": "CancelTask"
    }.get(method)
    if kind:
        validate(kind + "Request", request)

    # Keep stdin open until the response arrives. Every call starts a separate peer.
    with subprocess.Popen(
        ["dotnet", app, "peer", profile],
        text=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
    ) as peer:
        watchdog = threading.Timer(30, peer.kill)
        watchdog.start()
        try:
            peer.stdin.write(json.dumps(request) + "\n")
            peer.stdin.flush()
            reply = json.loads(peer.stdout.readline())
            peer.stdin.close()
            assert peer.wait(timeout=10) == 0
        finally:
            watchdog.cancel()
            if peer.poll() is None:
                peer.kill()
    assert reply["jsonrpc"] == "2.0" and reply["id"] == 1
    if error is not None:
        assert reply["error"]["code"] == error and "result" not in reply
        print(method, profile, "denied", error)
        return
    assert "result" in reply and "error" not in reply
    result = reply["result"]
    if kind:
        validate(kind + "Result", result)
    if result.get("resultType") == "task":
        validate("CreateTaskResult", result)
    print(method, result["resultType"], result.get("status", ""))
    if result.get("pollIntervalMs"):
        time.sleep(result["pollIntervalMs"] / 1000)
    return result


def work(key, mode):
    process = subprocess.run(
        ["dotnet", app, "worker", mode], text=True, input=key["taskId"] + "\n",
        capture_output=True, check=True, timeout=30,
    )
    assert process.stdout.strip() == "ready"


def call(caps=True):
    return rpc("tools/call", {
        "name": "inspect_targets",
        "arguments": {"framework": "net10.0", "operation": str(uuid.uuid4())},
    }, caps=caps)


def start():
    result = call()
    assert result["resultType"] == "task" and result["status"] == "working"
    return {"taskId": result["taskId"]}


assert extension in rpc("server/discover", {})["capabilities"]["extensions"]
assert rpc("tools/list", {})["tools"][0]["name"] == "inspect_targets"
quick = call(caps=False)
assert quick["resultType"] == "complete" and "taskId" not in quick
key = start()
assert rpc("tasks/get", key)["status"] == "working"
rpc("tasks/get", key, caps=False, error=-32021)
rpc("tasks/get", key, profile="guest", error=-32602)
rpc("tasks/cancel", key, profile="future", error=-32602)
work(key, "first")
pending = rpc("tasks/get", key)
assert pending["status"] == "input_required"
assert pending["inputRequests"]["compare"]["method"] == "elicitation/create"
rpc("tasks/update", {**key, "inputResponses": {"compare": {"action": "accept", "content": {}}}})
work(key, "finish")
answer = rpc("tasks/get", key)
assert answer["status"] == "completed" and len(answer["result"]["structuredContent"]) == 2
rpc("tasks/cancel", key)
assert rpc("tasks/get", key) == answer
key = start()
rpc("tasks/cancel", key)
assert rpc("tasks/get", key)["status"] == "cancelled"
key = start()
work(key, "fault")
assert rpc("tasks/get", key)["status"] == "failed"
assert validated == 24
print("PASS", validated, "validated Tasks requests and results")
