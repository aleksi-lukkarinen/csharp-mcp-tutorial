"""Validate the read-only MCP examples against a local, pinned official schema."""
import argparse
import json
from pathlib import Path
from jsonschema import Draft202012Validator
from .assets import data, digest, require
from .verify import verify

SHA256 = "ef70b61f99b6d2e5e3b46863822eab08dff6a45bedc7a08914e0e5b133f40203"
TYPES = {"list-request":"ListToolsRequest", "list-result":"ListToolsResultResponse",
         "call-request":"CallToolRequest", "call-result":"CallToolResultResponse"}


def main(candidate, schema):
    require(digest(schema)==SHA256, "The provided schema differs from the tagged file")
    spec=data(schema)
    doc=verify(candidate/"site", candidate/"reading-copy.zip")["mcp.html"]
    frames={}
    for key,name in TYPES.items():
        frame=json.loads(doc.get_element_by_id(key).xpath(".//code")[0].text_content())
        Draft202012Validator({**spec,"$ref":"#/$defs/"+name}).validate(frame)
        frames[key]=frame
    for op in ("list","call"):
        require(frames[op+"-request"]["id"]==frames[op+"-result"]["id"],"Unmatched ID")
    tool=frames["list-result"]["result"]["tools"][0]
    call=frames["call-request"]["params"]
    require(tool["name"]==call["name"]=="search_api","Tool name mismatch")
    Draft202012Validator(tool["inputSchema"]).validate(call["arguments"])
    reply=frames["call-result"]["result"]
    require(json.loads(reply["content"][0]["text"])==reply["structuredContent"],"Mismatch between representations")
    print("PASS · four MCP example frames, paired IDs, argument shape and result equivalence")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("candidate",type=Path)
    cli.add_argument("schema",type=Path)
    args=cli.parse_args()
    main(args.candidate,args.schema)
