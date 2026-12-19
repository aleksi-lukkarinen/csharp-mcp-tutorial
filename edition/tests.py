"""Negative controls and a simulated subprocess self-test of the verifier."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from lxml import html

from .assets import ED, consolidate, data, slug
from .build import ACTIVE, OPENING, anchor_names, select
from .checkpoint import sources, zip_bytes
from .conversation import argv, one_line, postman_check, postman_command, postman_launcher
from .peer import check, EXPECTED
from .replay import path, command, check_dependencies, check_test_summary
from .review import GOALS, template, assess


class Contracts(unittest.TestCase):
    def setUp(self):
        self.m=data(ED/"manifest.json")

    def test_order(self):
        self.assertEqual([u["id"] for u in select(self.m,"proof")[:len(OPENING)]],OPENING)
        self.assertEqual([u["id"] for u in select(self.m,"review")[:len(ACTIVE)]], ACTIVE)

    def test_chapter_numbers_do_not_control_source_order(self):
        from .course import ORDER, progression, display
        self.assertEqual(list(map(display, ORDER)),list(range(8,29)))
        self.assertEqual(progression(27)[-2:],(25,27))
        self.assertEqual(progression(26)[-3:],(28,29,26))
        self.m["chapters"][-3]["stage"]=27
        with self.assertRaises(ValueError):
            select(self.m,"review")

    def test_recovery_archives_are_cumulative(self):
        from .course import state
        tasks=state(27)
        self.assertIn("TasksLab/Ledger.cs",tasks)
        self.assertIn("Server/Receipts.cs",tasks)
        self.assertNotIn("Loopback/Loopback.csproj",tasks)
        final=state(26)
        for key in ("Client/WitnessDemo.cs","Client/PolicyCases.cs","Client/Origins.cs",
                    "Reference/Reference.csproj","Witness/Witness.csproj","TasksLab/TasksLab.csproj"):
            self.assertIn(key,final)
        self.assertEqual(final["Client/Program.cs"].count("Origins.Run("),1)
        self.assertEqual(final["Client/Program.cs"].count("RetryDemo.Run("),1)

    def test_model_boundaries(self):
        from .motion import RULE, TRACES, item_kind
        for key, counts in [("agent",[3,5]),("chain",[4,6,8])]:
            seen=[]
            items=[]
            for sender,to,name,packet,change,added in TRACES[key][1]:
                items.extend(added)
                if to=="LLM":
                    seen.append(len(items))
                if to=="Assembly Inspector":
                    self.assertEqual(sender, "MCP client")
                    self.assertNotIn(RULE,packet)
            self.assertEqual(seen,counts)
            self.assertEqual(items[0],RULE)
            self.assertEqual(list(map(item_kind,items)).count("inspection"),1)
            self.assertEqual(list(map(item_kind,items)).count("reference"),int(key=="chain"))

    def test_readable_interactions(self):
        from .interaction import PACKETS
        from .motion import TRACES
        from .storyboard import ACTORS, CUES, heading
        self.assertEqual(list(map(heading,ACTORS["chain"])),
                         ["Agent Harness","MCP Client","Assembly Inspector","Inference Service","Hosted Search","LLM"])
        for key,(title,steps) in TRACES.items():
            if "LLM" in ACTORS[key]:
                self.assertEqual(ACTORS[key][-1],"LLM")
            self.assertIn(ACTORS[key][0],("User","Agent harness","Host","Client","Caller","Legacy client"))
            for i,(_,_,name,packet,consequence,items) in enumerate(steps):
                copy=" ".join([title,name,packet,consequence,*items,*CUES[key][i],PACKETS[key][i]])
                self.assertNotRegex(copy,r"\b(?:R1|D4|C7|S1|S2)\b",(key,i))
                self.assertTrue(packet.endswith((".", "?", "”")),(key,i,packet))

    def test_visual_cues(self):
        from .motion import TRACES
        from .storyboard import ACTORS, CUES, cue
        self.assertEqual(set(TRACES),set(ACTORS))
        self.assertEqual(set(TRACES),set(CUES))
        for key,(title,steps) in TRACES.items():
            self.assertEqual(len(steps),len(CUES[key]),title)
            self.assertEqual(len(ACTORS[key]),len(set(ACTORS[key])),title)
            for i,(sender,recipient,*_) in enumerate(steps):
                event=cue(key,i,sender,recipient)
                self.assertNotEqual(event["data-from"],event["data-to"])
                self.assertIn(event["data-kind"],("send","reply","lost","reject","signal"))
        self.assertEqual(ACTORS["discover"],["Client","Server"])
        self.assertEqual([cue("discover",i,*e[:2])["data-from"]
                          for i,e in enumerate(TRACES["discover"][1])],["0","1"]*3)
        self.assertEqual(CUES["lost"][2][-1],"lost")
        self.assertEqual(CUES["sandbox"][-1][-1],"reject")

    def test_interaction_notation(self):
        from .motion import TRACES
        from .interaction import notation
        from .storyboard import ACTORS, CUES, cue
        for key, (_, steps) in TRACES.items():
            overlay=json.loads(notation(key))
            spans=overlay["executions"]
            self.assertEqual(len(spans),len(ACTORS[key]))
            self.assertEqual(len(overlay["packets"]),len(steps))
            for lane in spans:
                previous=0
                for a,b in lane:
                    self.assertTrue(previous<a<=b<=len(steps),(key,lane))
                    previous=b
            for i,(sender,recipient,*_) in enumerate(steps,1):
                event=cue(key,i-1,sender,recipient)
                for port in ("data-from","data-to"):
                    if port=="data-to" and event["data-kind"]=="lost":
                        continue
                    self.assertTrue(any(l<=i<=r for l,r in spans[int(event[port])]),(key,i,port))
                self.assertNotIn(" · ",event["data-label"])
                self.assertTrue(event["data-operation"] and event["data-state"])
            for i in overlay["asynchronous"]:
                self.assertTrue(1<=i<=len(steps))
        worker=ACTORS["tasks"].index("Worker")
        self.assertEqual(json.loads(notation("tasks"))["executions"][worker],[[4,4],[7,7]])
        self.assertIn("approval",CUES["chain"][11][0])
        self.assertEqual(CUES["context"][4][-1],"signal")
        self.assertEqual(CUES["cancel"][2][-1],"signal")
        self.assertEqual(CUES["cancel"][1][-1],"signal")
        self.assertEqual(CUES["http"][3][-1],"signal")
        self.assertEqual(CUES["rpc"][-1][-1],"signal")

    def test_group_scope(self):
        self.m["chapters"][7]["status"] = "planned"
        with self.assertRaises(ValueError):
            select(self.m, "review")

    def test_single_physical_line(self):
        self.assertEqual(one_line('{"id":"3"}'), {"id":"3"})
        for broken in ('{\n"id":3}', '{"id":3}\r', '{"id":3}\n'):
            with self.assertRaises(ValueError):
                one_line(broken)

    def test_local_postman_only(self):
        postman_check("postman-0", postman_command(0), None, None, False)
        with self.assertRaises(ValueError):
            postman_check("postman-0", postman_command(0) + " --debug", None, None, False)

    def test_postman_distribution(self):
        self.assertEqual(postman_launcher(r"C:\Tools\postman.CMD"), "postman.cmd")
        self.assertEqual(postman_launcher(r"C:\Tools\postman.exe"), "postman")
        self.assertEqual(postman_launcher("/usr/bin/postman"), "postman")

    def test_comparison_progression(self):
        self.assertNotIn("Tests/WireTests.cs", sources(5))
        self.assertIn("Tests/WireTests.cs", sources(6))
        self.assertNotIn("Client/Program.cs", sources(6))
        self.assertNotEqual(sources(7)["Client/Program.cs"], sources(8)["Client/Program.cs"])
        self.assertEqual(sources(8)["Server/Program.cs"], sources(5)["Server/Program.cs"])

    def test_shell_status(self):
        shell = ("PowerShell 7", ["pwsh", "-Command"], "\nexit $LASTEXITCODE")
        self.assertIn("$LASTEXITCODE", argv(["dotnet", "--version"], shell)[-1])
        self.assertNotIn("$LASTEXITCODE", argv(["mkdir", "Tests"], shell)[-1])

    def test_no_release(self):
        with self.assertRaises(ValueError):
            select(self.m,"release")

    def test_incomplete(self):
        self.m["chapters"][3]["status"]="draft"
        with self.assertRaisesRegex(ValueError,"Incomplete"):
            select(self.m,"review")

    def test_direct_mcp_dependencies(self):
        names={"ModelContextProtocol.Core":{}}
        data={"project":{"frameworks":{"net10.0":{"dependencies":names}}},
              "libraries":{"ModelContextProtocol.Core/2.4.1":{},"Microsoft.Extensions.DependencyInjection/10.0.0":{}}}
        check_dependencies(data)
        names["ModelContextProtocol"]={}
        with self.assertRaisesRegex(ValueError,"only the Core"):
            check_dependencies(data)

    def test_bad_path(self):
        for name in ("../a","a/../b","c:/file","/tmp/x"):
            with self.assertRaises(ValueError):
                path(Path("."),name)

    def test_device_name(self):
        with self.assertRaises(ValueError):
            slug("con")

    def test_command(self):
        with self.assertRaises(ValueError):
            command("dotnet build A.slnx && echo hi","command")

    def test_test_command(self):
        lesson = "dotnet test --project Tests/Tests.csproj"
        self.assertEqual(command(lesson, "command"), lesson.split())
        for unsafe in (lesson+" --settings unchecked", "dotnet test --project Other.csproj"):
            with self.assertRaises(ValueError):
                command(unsafe, "command")

    def test_test_summary(self):
        passed = "  total: 1\n  failed: 0\n  succeeded: 1\n  skipped: 0\n"
        check_test_summary(passed)
        for incomplete in ("", passed.replace("1", "0"), passed.replace("skipped: 0", "skipped: 1")):
            with self.assertRaises(ValueError):
                check_test_summary(incomplete)

    def test_repeatable_zip(self):
        files = {"first": b"one", "second": b"two"}
        self.assertEqual(zip_bytes(files), zip_bytes(dict(reversed(list(files.items())))))
        self.assertNotEqual(zip_bytes(files), zip_bytes({**files, "first": b"changed"}))

    def test_legacy_topic(self):
        self.m["aliases"]["ch-1"]="prerequisites.html"
        with self.assertRaises(ValueError):
            anchor_names(self.m,select(self.m,"proof"))

    def test_helper(self):
        for marker in ("namespace Inspection;","class TypeNames","record AssemblyIdentity("):
            self.assertEqual(consolidate().count(marker),1)

    def test_review(self):
        docs={p+".html":html.fromstring('<div><h2 id="one">Example</h2><p>The field is required.</p></div>')
              for p in GOALS}
        record=template("test")
        record.update(decision="recommend review",author="writer",reviewer="editor")
        for entry in record["observations"]:
            entry.update(section="one",passage="The field is required.",question_or_action="Omit it.",
                         answer_and_evidence="The input is invalid.",outside_knowledge="none",
                         decision="supported")
        assess(record,docs,"test")
        with self.assertRaisesRegex(ValueError,"another edition"):
            assess(record,docs,"other")
        record["observations"][0]["passage"]="The reader has been taught this."
        with self.assertRaisesRegex(ValueError,"Unsupported citation"):
            assess(record,docs,"test")

    def peer(self, defect):
        # This little peer exercises the harness. It is not the SDK server.
        script = """
import sys,json
fault=sys.argv[1]
signatures=json.loads(sys.argv[2])
for line in sys.stdin:
    msg=json.loads(line)
    ident=msg['id']
    if ident==1:
        result={'supportedVersions':['2026-07-28']}
        sys.stderr.write('d'*131072)
        sys.stderr.flush()
    elif ident==2:
        result={'tools':[{'name':'search_api','inputSchema':{'required':['path','nameContains']}}]}
    elif ident==5 and fault!='allowed':
        result={'isError':True}
    else:
        ds=[] if ident==4 else [{'signature':s,'declaringType':'Atlas.Reader','name':'ReadAsync'} for s in signatures]
        result={'structuredContent':{'declarations':ds}}
    result['resultType']='complete'
    if fault=='noise':
        print('Listening on stdio',flush=True)
    print(json.dumps({'id':ident if fault!='id' else -2,'jsonrpc':'2.0','result':result}),flush=True)
"""
        with tempfile.TemporaryDirectory() as work:
            check([sys.executable,"-c",script,defect,json.dumps(EXPECTED)],Path(work))

    def test_good_peer(self):
        self.peer("none")

    def test_stdout_contamination(self):
        with self.assertRaises(ValueError):
            self.peer("noise")

    def test_wrong_reply(self):
        with self.assertRaisesRegex(ValueError,"Unexpected response"):
            self.peer("id")

    def test_forbidden_file(self):
        with self.assertRaisesRegex(ValueError,"No refusal"):
            self.peer("allowed")


if __name__=="__main__":
    unittest.main()
