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


def check(argv, cwd):
    proc = subprocess.Popen(argv,cwd=cwd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    packets = queue.Queue(maxsize=256)
    diagnostic = bytearray()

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
        print("PASS · discovery, list, match, absence, refusal, recovery, EOF")
    finally:
        if proc.poll() is None:
            proc.kill()
        proc.wait(timeout=5)
        for thread in threads:
            thread.join(timeout=2)
        for stream in (proc.stdin,proc.stdout,proc.stderr):
            stream.close()
