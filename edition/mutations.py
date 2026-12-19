"""Negative controls applied only to temporary copies of a candidate."""
from pathlib import Path
import argparse
import json
import shutil
import tempfile

from .assets import data, digest, read, require, write
from .verify import verify


def main(candidate):
    verify(candidate/"site", candidate/"reading-copy.zip")
    tests=[
        ("combined landing page","index.html","</main>","<article>Unexpected lesson</article></main>"),
        ("chapter replaced with inline jump","index.html",'href="prerequisites.html"','href="single-file.html#unit-prerequisites"'),
        ("wrong contents link","first-server.html",'href="index.html#contents">Contents','href="chapters.html#contents">Contents'),
        ("missing optional reader","single-file.html",None,None),
        ("wrong fragment", "index.html","introduction.html#participants","introduction.html#lost"),
        ("wrong previous or next link","introduction.html",'href="json-rpc.html">Next','href="mcp.html">Next'),
        ("renumbered bookmark","index.html",'id="ch-1"><a href="introduction','id="ch-1"><a href="prerequisites'),
        ("hidden edit","first-server.html",'data-action="append"','data-action="read"'),
        ("hidden request", "handwritten-requests.html",'data-action="send"','data-action="read"'),
        ("missing client", "first-client.html",None,None),
        ("hidden reply", "handwritten-replies.html",'data-action="answer"','data-action="read"'),
        ("duplicate section","prerequisites.html",'id="sdk"','id="terminal"'),
        ("missing page","first-server.html",None,None),
        ("modified binary","Atlas.dll",None,None),
        ("broken single-file target","single-file.html",'href="#unit-introduction"','href="#missing"'),
        ("missing capstone","code-mode.html",None,None),
        ("missing application instructions","host-capabilities.html",None,None),
        ("unreachable listing","dynamic-tools.html",'data-action="stage-insert"','data-action="read"'),
        ("standalone stylesheet missing","single-file.html","<style>","<style media=print>"),
        ("damaged embedded download","single-file.html","octet-stream;base64,","octet-stream;base64,x"),
        ("no task recovery","tasks.html",None,None),
        ("no second provider","multiple-servers.html",None,None),
        ("missing security chapter","security.html",None,None),
        ("wrong diagram","introduction.html",'data-sequence="chain"','data-sequence="agent"'),
        ("wrong diagram destination","mcp.html",'data-to="1" data-label="Ask what the server supports"',
         'data-to="0" data-label="Ask what the server supports"'),
        ("altered activation","mcp.html",'data-notation=','data-removed='),
        ("false successful delivery","changes.html",'data-kind="lost"','data-kind="reply"'),
        ("changed task transcript","tasks.html","Save the first framework","Save the wrong framework"),
        ("false DLL evidence","introduction.html",'data-item-kind="reference"','data-item-kind="inspection"'),
        ("dropped continuation","introduction.html",'data-context-action="continue"','data-context-action="initial"'),
        ("incorrect boolean controls","elicitation.html","Yes and No in the English","True and False in the English"),
        ("missing guarded trial","resources.html",'id="guarded-retry"','id="lost-retry"'),
        ("wrong policy bookmark","identity.html",'id="policy-test"','id="unknown-step"'),
        ("added starter","START.zip",None,None)]
    if (candidate/"site/atlas-replies-v1.zip").exists():
        tests.append(("changed comparison project", "atlas-replies-v1.zip", None, None))
    if (candidate/"site/assembly-inspector-final.zip").exists():
        tests.append(("changed final project", "assembly-inspector-final.zip", None, None))
    for label,file,old,new in tests:
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"site"
            shutil.copytree(candidate/"site",out)
            target=out/file
            if old:
                src=read(target)
                require(old in src,"Update test setup for "+label)
                write(target,src.replace(old,new,1))
                # Recalculate the outer checksum to test the deeper semantic check.
                index=data(out/"inventory.json")
                index["files"][file]=digest(target)
                write(out/"inventory.json",json.dumps(index))
            elif file.endswith(".html"):
                target.unlink()
            else:
                target.write_bytes(b"unauthorized test bytes")
            try:
                verify(out)
            except ValueError as ex:
                print("Correctly rejected:",label,"-",ex)
            else:
                raise RuntimeError("Not detected: "+label)
    print("PASS ·",len(tests),"corrupted candidates rejected")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("candidate",type=Path)
    main(cli.parse_args().candidate)
