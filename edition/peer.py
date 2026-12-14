"""Exercise a reader-built stdio child in a disposable folder; no external service."""
import json
import queue
import subprocess
import threading
import time
from .assets import require

METHOD = "System.Threading.Tasks.Task<System.String> ReadAsync(System.String path"
EXPECTED = sorted((METHOD+")", METHOD+", System.Threading.CancellationToken cancellationToken)"))
META = {"io.modelcontextprotocol/protocolVersion":"2026-07-28",
        "io.modelcontextprotocol/clientCapabilities":{}}


def check(argv, cwd, *, sdk=False):
    proc = subprocess.Popen(argv,cwd=cwd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    packets = queue.Queue(maxsize=256)
    diagnostic = bytearray()
    exchange = []

    def protocol():
        try:
            while line := proc.stdout.readline(1_048_577):
                require(len(line)<=1_048_576 and line.endswith(b"\n"),"Oversize or unterminated frame")
                msg = json.loads(line.decode("utf-8"))
                require(isinstance(msg,dict) and msg.get("jsonrpc")=="2.0","Not a JSON-RPC frame")
                packets.put_nowait(msg)
        except Exception as error:
            if not packets.full():
                packets.put_nowait(error)
        finally:
            if not packets.full():
                packets.put_nowait(None)

    def errors():
        while block := proc.stderr.read1(8192):
            diagnostic.extend(block[:max(0,65536-len(diagnostic))])

    threads = [threading.Thread(target=f,daemon=True) for f in (protocol,errors)]
    for thread in threads:
        thread.start()

    def result(i, method, **params):
        msg={"jsonrpc":"2.0","id":i,"method":method,"params":{"_meta":META,**params}}
        proc.stdin.write((json.dumps(msg)+"\n").encode())
        proc.stdin.flush()
        until=time.monotonic()+15
        while True:
            left=until-time.monotonic()
            require(left>0, "Reply deadline exceeded")
            packet=packets.get(timeout=left)
            if isinstance(packet,Exception):
                raise packet
            require(packet is not None, "Premature EOF")
            if "id" not in packet and isinstance(packet.get("method"),str):
                continue
            require(type(packet.get("id")) is int and packet["id"]==i and "error" not in packet,
                    "Unexpected response to "+method)
            value=packet["result"]
            require(value["resultType"]=="complete", "Incomplete operation")
            exchange.append({"request": msg, "response": packet})
            return value

    def call(i,path,fragment):
        return result(i,"tools/call",name="search_api",arguments={"path":path,"nameContains":fragment})

    try:
        require("2026-07-28" in result(1,"server/discover")["supportedVersions"],"Incorrect revision")
        schema=next(tool["inputSchema"] for tool in result(2,"tools/list")["tools"] if tool["name"]=="search_api")
        require(set(schema["required"])=={"path","nameContains"}, "Unexpected arguments")
        found=call(3,"fixtures/Atlas.dll","ReadAsync")
        rows=found["structuredContent"]["declarations"]
        require(not found.get("isError") and sorted(x["signature"] for x in rows)==EXPECTED and
                all(x["declaringType"]=="Atlas.Reader" and x["name"]=="ReadAsync" for x in rows),
                "Incorrect public declarations")
        missed=call(4,"fixtures/Atlas.dll","NoSuchMember")
        require(not missed.get("isError") and missed["structuredContent"]["declarations"]==[],
                "Successful absence not demonstrated")
        refused=call(5,"outside/Atlas.dll","ReadAsync")
        require(refused.get("isError") is True and not refused.get("structuredContent",{}).get("declarations"),
                "No refusal on an existing, unauthorized DLL")
        require(call(6,"fixtures/Atlas.dll","ReadAsync")["structuredContent"]["declarations"]==rows,
                "Child did not recover")
        proc.stdin.close()
        require(proc.wait(timeout=10)==0, "Abnormal child exit")
        for thread in threads:
            thread.join(timeout=3)
            require(not thread.is_alive(),"Output still open")
        while not packets.empty():
            item=packets.get_nowait()
            require(item is None or (isinstance(item,dict) and "method" in item and "id" not in item),
                    "Unexpected frame on shutdown")
        if sdk:
            verify_sdk(exchange, diagnostic.decode("utf-8").splitlines(), proc.pid)
        print("PASS · discovery, list, match, absence, refusal, recovery, EOF")
        return exchange
    finally:
        if proc.poll() is None:
            proc.kill()
        proc.wait(timeout=5)
        for thread in threads:
            thread.join(timeout=2)
        for stream in (proc.stdin,proc.stdout,proc.stderr):
            stream.close()


def verify_sdk(exchange, logs, pid):
    results = [pair["response"]["result"] for pair in exchange]
    require("tools" in results[0]["capabilities"], "Tools capability missing")
    tool, = results[1]["tools"]
    fields = tool["inputSchema"]["properties"]
    require(set(fields) == {"path", "nameContains"} and
            all(field["type"] == "string" for field in fields.values()), "Wrong input schema")
    require("declarations" in tool["outputSchema"]["required"], "Missing output contract")
    for result in (results[2], results[3], results[5]):
        text, = result["content"]
        require(text["type"] == "text" and json.loads(text["text"]) == result["structuredContent"],
                "Text and structured output disagree")
    require("Only fixtures/Atlas.dll is permitted." in results[4]["content"][0]["text"],
            "The failed call did not identify the path policy")
    require(logs == [f"Assembly Inspector PID {pid}", "Starting search_api", "Matches: 2",
                     "Starting search_api", "Matches: 0", "Starting search_api",
                     "Starting search_api", "Matches: 2"], "Unexpected diagnostic sequence")
    print("PASS · SDK schemas, equivalent payloads and stderr sequence")
