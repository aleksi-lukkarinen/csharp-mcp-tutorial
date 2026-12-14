"""Check the worksheet conversation and validate the read-only MCP examples."""
import argparse
import json
from pathlib import Path
from jsonschema import Draft202012Validator
from .assets import data, digest, require
from .verify import verify
from .peer import EXPECTED
from .conversation import inputs, listing, one_line, request_sequence, CASES

SHA256 = "ef70b61f99b6d2e5e3b46863822eab08dff6a45bedc7a08914e0e5b133f40203"
PAIRS = {
    "discover": ("DiscoverRequest", "DiscoverResultResponse"),
    "list": ("ListToolsRequest", "ListToolsResultResponse"),
    "found": ("CallToolRequest", "CallToolResultResponse"),
    "call": ("CallToolRequest", "CallToolResultResponse"),
    "refused": ("CallToolRequest", "CallToolResultResponse"),
    # A deliberately unknown method has no method-specific request schema.
    "error": ("JSONRPCRequest", "JSONRPCErrorResponse"),
}


def worksheet(doc):
    """Follow the fictional service's contract in reading order, independent of MCP."""
    pending = {}
    replies = []
    notifications = 0
    for figure in doc.xpath("//figure"):
        packet = json.loads(figure.xpath(".//code")[0].text_content())
        if "jsonrpc" not in packet:
            continue  # The first examples are ordinary JSON values.
        require(packet["jsonrpc"] == "2.0", "Unexpected worksheet version")
        if "id" not in packet:
            require(packet.get("method") == "displayUnitsChanged", "Unexpected notification")
            notifications += 1
            continue
        ident = packet["id"]
        require(type(ident) in (str, int), "Unexpected ID type in the worksheet")
        if "method" in packet:
            require(ident not in pending, "Reused outstanding ID")
            pending[ident] = packet
            continue
        require(ident in pending, "Unmatched worksheet reply")
        question = pending.pop(ident)
        replies.append(ident)
        args = question["params"]
        require(("result" in packet) != ("error" in packet), "Ambiguous worksheet reply")
        if question["method"] != "subtract":
            require(packet["error"]["code"] == -32601, "Expected method error")
        elif not all(type(args[key]) in (int, float) for key in ("left", "right")):
            require(packet["error"]["code"] == -32602, "Expected parameter error")
        else:
            require(type(packet["result"]) is int and packet["result"] == args["left"] - args["right"],
                    "Incorrect subtraction")
    require(not pending and notifications == 2 and replies == ["b", "a", "c", "d", "8", 8],
            "The worked reply order or transfer exercise has changed")
    print("PASS · six worksheet pairs and two notifications, including distinct string and number IDs")


def examples(doc, spec):
    def validate(frame, name):
        Draft202012Validator({**spec, "$ref": "#/$defs/" + name}).validate(frame)

    frames = {}
    seen = set()
    for op, types in PAIRS.items():
        for side, name in zip(("request", "result"), types):
            key = op + "-" + side
            frame = json.loads(doc.get_element_by_id(key).xpath(".//code")[0].text_content())
            validate(frame, name)
            frames[key] = frame
        request, response = frames[op+"-request"], frames[op+"-result"]
        require(request["id"] == response["id"] and request["id"] not in seen,
                "Unmatched or reused example ID for " + op)
        seen.add(request["id"])
        require(("result" in response) != ("error" in response), "Ambiguous response")
        require(request["params"]["_meta"]["io.modelcontextprotocol/protocolVersion"]
                == "2026-07-28", "Wrong request revision")

    discovery = frames["discover-result"]["result"]
    require("tools" in discovery["capabilities"] and "2026-07-28" in discovery["supportedVersions"],
            "Discovery does not support this tool example")
    tool = frames["list-result"]["result"]["tools"][0]
    for op in ("found", "call", "refused"):
        call = frames[op+"-request"]["params"]
        require(tool["name"] == call["name"] == "search_api", "Tool name mismatch")
        Draft202012Validator(tool["inputSchema"]).validate(call["arguments"])
        path = "outside/Atlas.dll" if op == "refused" else "fixtures/Atlas.dll"
        name = "NoSuchMember" if op == "call" else "ReadAsync"
        require(call["arguments"] == {"path": path, "nameContains": name},
                "The example no longer matches the exercise")
        reply = frames[op+"-result"]["result"]
        require(reply["resultType"] == "complete", "Incomplete example")
        if op == "refused":
            require(reply["isError"] is True, "Expected a tool failure")
            continue
        structured = reply["structuredContent"]
        require(not reply.get("isError") and json.loads(reply["content"][0]["text"]) == structured,
                "Mismatch between representations")
        if "outputSchema" in tool:
            Draft202012Validator(tool["outputSchema"]).validate(structured)
        rows = structured["declarations"]
        require(sorted(row["signature"] for row in rows) == (EXPECTED if op == "found" else []),
                "Result does not match the sample")
        require(all(row["declaringType"] == "Atlas.Reader" and row["name"] == "ReadAsync"
                    for row in rows), "Wrong method")
    validate(frames["error-result"]["error"], "MethodNotFoundError")
    return frames


def conversations(docs, spec):
    def validate(frame, shape):
        Draft202012Validator({**spec, "$ref": "#/$defs/" + shape}).validate(frame)

    doc = docs["handwritten-requests.html"]
    lines = inputs(doc, "send", [f"send-{n}" for n in range(1, 9)])
    requests = request_sequence(lines)
    for i, request in enumerate(requests, 1):
        display = json.loads(listing(doc, f"read-{i}"))
        result = json.loads(listing(doc, f"reply-{i}"))
        require(request == display and request["id"] == result["id"], "Display or correlation drift")
        kind = {1: "Discover", 2: "ListTools"}.get(i, "CallTool")
        validate(request, kind + "Request")
        validate(result, "UnsupportedProtocolVersionError" if i == 7 else kind + "ResultResponse")
    require(lines[2] in listing(doc, "test-send"), "Process test no longer repeats the original request")

    hand = docs["handwritten-replies.html"]
    keys = ["hand-discover", "hand-list"] + ["hand-" + case for case in CASES]
    frames = [one_line(value) for value in inputs(hand, "answer", keys)]
    shapes = ("DiscoverResultResponse", "ListToolsResultResponse", "CallToolResultResponse",
              "CallToolResultResponse", "JSONRPCErrorResponse", "CallToolResultResponse")
    for message, shape in zip(frames, shapes, strict=True):
        validate(message, shape)
    validate(frames[4]["error"], "InvalidParamsError")
    require(frames[2]["id"] != frames[5]["id"] and frames[2]["result"] == frames[5]["result"],
            "The mismatch case should change only the ID")
    for i in (2, 3):
        result = frames[i]["result"]
        require(json.loads(result["content"][0]["text"]) == result["structuredContent"],
                "The two presentations of the manual result disagree")
    print("PASS · eight expanded and one-line pairs, test request and six hand replies")


def main(candidate, schema):
    require(digest(schema) == SHA256, "The provided schema differs from the tagged file")
    docs = verify(candidate/"site", candidate/"reading-copy.zip")
    worksheet(docs["json-rpc.html"])
    frames = examples(docs["mcp.html"], data(schema))
    print(f"PASS · {len(frames)} MCP frames, paired IDs, schemas, outcomes and result equivalence")
    conversations(docs, data(schema))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("candidate",type=Path)
    cli.add_argument("schema",type=Path)
    args=cli.parse_args()
    main(args.candidate,args.schema)
