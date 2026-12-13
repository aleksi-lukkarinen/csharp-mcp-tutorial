import json
import subprocess
import sys
import time
from pathlib import Path

dll = sys.argv[1]
argv = sys.argv[2:]
results = [
    dict(capabilities=dict(tools={}), supportedVersions=["2026-07-28"],
         _meta={"io.modelcontextprotocol/serverInfo":dict(name="manual-peer",version="1.0")}),
    dict(tools=[dict(name="search_api",inputSchema=dict(type="object",
        properties=dict(path=dict(type="string"),nameContains=dict(type="string")),
        required=["path","nameContains"]))]),
    dict(content=[dict(type="text",text="Synthetic declaration")],
         structuredContent=dict(declarations=[dict(declaringType="Atlas.Reader",
                name="ReadAsync",signature="System.Threading.Tasks.Task<System.String> ReadAsync(System.Int32 count)")]))
]
for case in ("success", "error", "mismatch"):
    started = time.monotonic()
    process = subprocess.Popen(["dotnet", dll, *argv], stdout=subprocess.PIPE,
                               stdin=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    for result, method in zip(results, ("server/discover", "tools/list", "tools/call")):
        line = process.stdout.readline()
        print("request:", line.strip(), flush=True)
        request = json.loads(line)
        assert request["method"] == method, request
        assert request["params"]["_meta"]["io.modelcontextprotocol/protocolVersion"] == "2026-07-28"
        result = dict(result, resultType="complete")
        frame = {"jsonrpc":"2.0", "id":request["id"], "result":result}
        if method == "tools/call":
            if case == "error":
                frame = {"jsonrpc":"2.0","id":request["id"],"error":{"code":-32602,"message":"Synthetic parameter error"}}
            elif case == "mismatch":
                frame["id"] = 9999
        response = json.dumps(frame)
        print("reply:  ", response, flush=True)
        process.stdin.write(response + "\n")
        process.stdin.flush()
    exit_code = process.wait(80)
    print(case, "elapsed:", round(time.monotonic()-started, 2), "exit:", exit_code,
          "stderr:", process.stderr.read().strip())
    assert (exit_code == 0) == (case == "success")
