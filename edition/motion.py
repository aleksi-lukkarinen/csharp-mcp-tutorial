"""One trace drives the printed transcript, the interactive view and the model input."""
from lxml import etree as x
from .assets import require
from .storyboard import CUES, columns, cue
from .interaction import notation

# Each event identifies sender, recipient, operation, payload, outcome, and
# optional additions to the conceptual model input. These are teaching traces.
def event(a, b, name, packet, change, *items):
    return a, b, name, packet, change, items


RULE = "System · Verify signatures against the specified DLL."
LOCAL = "Client tool · search_api(path, nameContains) finds public declarations in an allowed assembly."
HOSTED = "Hosted tool · docs_search(query) searches the .NET reference."
QUESTION = "User · Can Reader.ReadAsync take a CancellationToken in fixtures/Atlas.dll?"
CALL = "Call C7 · search_api(“fixtures/Atlas.dll”, “ReadAsync”)"
RESULT = "Result C7 · Reader.ReadAsync(string) and Reader.ReadAsync(string, CancellationToken)"
DOC = "Call D4 · docs_search(“CancellationToken”)"
FACT = "Result D4 · A token carries a request for cooperative cancellation."
ANSWER = "Assistant · This DLL declares an overload with a CancellationToken as the second parameter."
APP, API, MODEL, MCP = "App harness", "Inference service", "Model", "Assembly Inspector"


def loop(hosted):
    question = QUESTION if not hosted else "User · What is a CancellationToken? Can Reader.ReadAsync take one in fixtures/Atlas.dll?"
    definitions = [HOSTED] if hosted else []
    output = ANSWER + (" The token signals cancellation." if hosted else "")
    return [
        event(APP, "MCP client", "Prepare the investigation", "Load application instructions. Check the approved connection.",
              "The system instruction is shown first in our conceptual input. Actual APIs can carry it in a separate field.", RULE),
        event("MCP client", MCP, "Discover operations", "MCP request 2 · tools/list",
              "The server sees a request for its catalogue. The user’s conversation stays in the app."),
        event(MCP, "MCP client", "Read the advertised contract", "MCP reply 2 · search_api requires path and nameContains, both strings.",
              "The client matches the reply to its request on this connection."),
        event("MCP client", APP, "Prepare a local definition", "Name, purpose and argument schema for search_api",
              "The client passes the definition to the harness. No DLL has been inspected.", LOCAL),
        event(APP, API, "Request a response", "Instructions + local definition + " +
              ("enable hosted search + " if hosted else "") + "user question",
              "The service prepares the effective input, including descriptions of the enabled tools. The app supplies only the context it chose to share.", *definitions, question),
        event(API, MODEL, "Run inference 1", "Use the instructions, available tool definitions and question.",
              "A tool definition describes a possible action. It supplies no evidence about this file."),
        *([event(MODEL, API, "Propose a documentation search", "D4 · docs_search(“CancellationToken”)",
                 "The service recognizes a tool that it manages. The outer application is waiting.", DOC),
           event(API, "Hosted search", "Dispatch the allowed query", "D4 · query = CancellationToken",
                 "Only the search terms are needed here. There is no MCP operation on this leg."),
           event("Hosted search", API, "Receive general evidence", "D4 · A token carries a request for cooperative cancellation.",
                 "The service matches D4 and adds its result. This still says nothing about Atlas.", FACT),
           event(API, MODEL, "Run inference 2", "Earlier input + request D4 + result D4",
                 "The model can use the documentation. It still needs evidence from the local binary.")] if hosted else []),
        event(MODEL, API, "Propose a local operation", CALL, "The service cannot inspect the user's file using the hosted search.", CALL),
        event(API, APP, "Request local approval", "Response R1 · " + ("visible D4 items and " if hosted else "") + "call C7",
              "The service in this example returns public tool items. Providers differ in what they expose. The model input is not echoed in full."),
        event(APP, "MCP client", "Review the proposed arguments", "C7 · permission granted once for the practice file",
              "The harness checks the selected origin, schema and user decision. A refusal here would stop dispatch."),
        event("MCP client", MCP, "Send the MCP request", "JSON-RPC 3 · tools/call · search_api · path = fixtures/Atlas.dll · nameContains = ReadAsync",
              "The client records the association C7 ↔ 3. The server independently checks its file policy. No prompt or model history travels in this call."),
        event(MCP, "MCP client", "Read the actual declarations", "Reply 3 · two signatures from Atlas.Reader",
              "The transport delivered the tool result. The application still has to correlate it with the original proposal."),
        event("MCP client", APP, "Attach the result to C7", RESULT,
              "The harness includes the evidence once, even if the server provided text and structured representations.", RESULT),
        event(APP, API, "Request a continuation", "Selected history, instructions and tools, now including C7 and its result.",
              "A continuation API can use R1 and new input instead. Resupply settings required by that API. The logical input below can be identical."),
        event(API, MODEL, "Run inference " + ("3" if hosted else "2"), "Earlier input + proposed inspection C7 + its two declarations",
              "The second signature supplies direct evidence about this copy. Neither the tool description nor the question could establish that."),
        event(MODEL, API, "Generate the answer", output, "The answer is model output. It becomes part of the retained conversation if the application keeps it.", output),
        event(API, APP, "Present the answer", output,
              "The service reports completion and there are no pending calls. The harness shows the answer. Follow-up questions can require another turn.")
    ]


E = event
TRACES = {
"context": ("What fits in the next model input?", [
 E(APP, "Input builder", "Set the task", "Instructions for this investigation", "These are example instructions written for the course.", RULE),
 E(APP, "Input builder", "Describe two available operations", "Local schema and hosted lookup", "Both definitions cost context in this example. Other hosts load some tools only when selected.", LOCAL, HOSTED),
 E("User", "Input builder", "Ask about the local file", QUESTION, "The question joins the instructions and definitions.", QUESTION),
 E("Input builder", MODEL, "First model input", "Four conceptual items", "An item may occupy many tokens. The number of rows does not measure token usage."),
 E(MODEL, APP, "Request an inspection", CALL, "The application records the proposal.", CALL),
 E(APP, "Input builder", "Include verified evidence", RESULT, "After the authorized call, the result joins the history.", RESULT),
 E("Input builder", MODEL, "Next model input", "Four original items + C7 + its result", "A later call can now use evidence that the first call lacked."),
 E(APP, "Input builder", "Compact a later conversation", "Keep the rule and a short summary. Reload tools when needed.",
   "This illustrative summary drops the literal signatures. Obtain the source again before quoting one.", RULE, "Summary · A previous Atlas inspection reported two ReadAsync overloads.")
]),
"agent": ("An application manages the tool loop", loop(False)),
"chain": ("A hosted lookup followed by a local MCP call", loop(True)),
"rpc": ("Two requests, reversed replies", [
 E("Caller","Service","Send the first request","id 41 · add(20, 2)","The caller records 41 as outstanding."),
 E("Caller","Service","Send another request","id 42 · add(2, 3)","Both 41 and 42 are now pending."),
 E("Service","Caller","Finish the second first","id 42 · result 5","The caller resolves 42 and keeps waiting for 41."),
 E("Service","Caller","Finish the first","id 41 · result 22","Matching by arrival order would have assigned both answers incorrectly."),
 E("Caller","Service","Send a notification","No id · record that the example ended","There is no reply slot for this message.")
]),
"discover": ("Describe a tool before invoking it", [
 E("Client","Server","Ask about capabilities","1 · server/discover","The client chooses to discover support up front."),
 E("Server","Client","Declare support","1 · tools available","The client can now request a list."),
 E("Client","Server","List tools","2 · tools/list","The method asks for descriptions."),
 E("Server","Client","Return the definition","2 · search_api(path, nameContains)","The handler has still been called zero times."),
 E("Client","Server","Select an operation","3 · tools/call · search_api(“fixtures/Atlas.dll”, “ReadAsync”)","This request enters the handler once."),
 E("Server","Client","Return evidence","3 · two declarations","Check the declaring type and parameters before answering.")
]),
"stdio": ("Three streams, three destinations", [
 E("Client","Server stdin","Send a request","tools/list · one UTF-8 line","A newline ends the message. Keep the input pipe open."),
 E("Server stderr","Diagnostic reader","Report startup","Assembly Inspector PID …","The log reader can display the line without touching the reply parser."),
 E("Server stdout","Client parser","Return the list","A JSON-RPC result on one line","This stream belongs to the protocol, including during startup."),
 E("Server stdout","Client parser","Change the destination","Starting search_api","This plain-text line in a disposable example is invalid protocol input. Restore stderr and restart.")
]),
"cancel": ("A deadline can race a completed operation", [
 E("Client","Server","Start work","Request 41 · progress token scan-a","The request ID identifies the work. The token associates updates."),
 E("Server","Client","Report progress","scan-a · 1 of 2","The request is still open."),
 E("Server","Output pipe","Finish before the deadline","Reply 41 queued","The server has finished. The client has yet to read the reply."),
 E("Client","Server","Reach a deadline","notifications/cancelled · requestId 41","The cancellation arrived after completion. It cannot reverse the result."),
 E("Client","Server","Check the connection","New request 42","A separate call can still succeed.")
]),
"lost": ("One intention, two delivery attempts", [
 E("Client","Server","Ask for a report","Request 51 · intention A · ReadAsync","The application key identifies this intended save."),
 E("Server","Report shelf","Publish and remember","A → atlas://reports/1","The change has happened."),
 E("Server","Client","The caller misses the result","Reply 51 · report 1","An unanswered request leaves the outcome uncertain."),
 E("Client","Server","Try to recover","Request 52 · same intention A and member","The server can return the recorded outcome without publishing again."),
 E("Client","Server","Make another deliberate save","Request 53 · intention B · ReadAsync","Same input, different intent. A second report is legitimate.")
]),
"listen": ("Close the gap after a lost subscription", [
 E("Client","Server","Subscribe","subscriptions/listen · resource list changes","Wait for the accepted selection."),
 E("Server","Client","Accept the subscription","Subscription S1","While S1 is active, relist to establish a baseline."),
 E("Server","Client","Change the catalogue","A resource changes during disconnection","The client cannot infer what happened from later silence."),
 E("Client","Server","Listen again","New request · subscriptions/listen","Discard assumptions about the old child and its cache."),
 E("Server","Client","Acknowledge the new selection","Subscription S2","The new acknowledgement covers future notifications."),
 E("Client","Server","Refresh from the first page","resources/list","If another notice races the refresh, mark the result stale and refresh again.")
]),
"http": ("How a response stream differs from the old SSE channel", [
 E("Legacy client","Legacy server","Open the historical channel","GET · event stream","A separate endpoint was announced for posting messages."),
 E("Legacy client","Legacy server","Post a message","POST to the advertised message endpoint","The earlier event stream could carry the reply."),
 E("Modern client","MCP endpoint","Start a fresh example","POST · request 41","A modern request can receive one JSON reply or its own SSE stream."),
 E("MCP endpoint","Modern client","Report progress","SSE on the response to POST 41","This update belongs to that operation."),
 E("Modern client","MCP endpoint","Open a subscription","A different POST · subscriptions/listen","The subscription has its own response stream."),
 E("Modern client","MCP endpoint","Close the stream for 41","Response stream 41 closed","This signals cancellation of 41. The separate subscription can remain active.")
]),
"tasks": ("What survives a restart?", [
 E("Client","Task service","Submit a series","tools/call with Tasks capability","The service decides to create a task."),
 E("Task service","Persistent store","Record the job","Scope, inputs, current state and task handle","The task must exist durably before returning the handle."),
 E("Task service","Client","Return a handle","resultType = task · taskId T","The initial request has ended."),
 E("Worker","Persistent store","Commit the first framework","net10.0 · found, found, unobserved, absent","The client and stdio child may exit. The separate worker has its own lifetime."),
 E("New client","Task service","Find the pending question","tasks/get · T → input_required","The worker has stopped. The new connection retrieves the decision from the record."),
 E("New client","Task service","Authorize one more target","tasks/update · T · accept net9.0","A fresh status check establishes that work may continue."),
 E("Worker","Persistent store","Lose an uncommitted update","Exit 17 before commit","The database still contains the net10.0 checkpoint. The second update did not commit."),
 E("New worker","Persistent store","Resume after interruption","Read checkpoint for T and commit both targets","A new worker repeats only the missing read. The job reports completion."),
 E("New client","Task service","Poll after reconnecting","tasks/get · T","Recheck authority and expiry. A handle alone grants no permission."),
 E("Task service","New client","Return the completed series","Two targets · 1.2.0 still unobserved","The task completed. The first release without the overload is still uncertain.")
]),
"multiple": ("One name, two independent providers", [
 E("Host","Reference client","Select the catalogue","Reference · search_api","The host resolves an origin before binding arguments."),
 E("Reference client","Reference server","Request documentation","Atlas · 1.1.0 · net10.0 · ReadAsync","The source describes a published contract."),
 E("Host","Assembly client","Select the binary","Assembly · search_api","The wire name can remain identical. Its input schema changes."),
 E("Assembly client","Inspector","Read the selected file","path and nameContains","Check the declaring type and the identity of this binary."),
 E("Reference server","Reference client","Lose one provider","Reference connection ended","The reference is unavailable. Silently substituting the DLL would change the question."),
 E("Assembly client","Inspector","Repeat the local inspection","A fresh tools/call on the surviving connection","The other origin and its own permissions remain usable.")
]),
"sandbox": ("Which process is confined?", [
 E("Host","Shell sandbox","Restrict a terminal command","Shell process starts inside a restricted environment","The policy applies to this process and covered descendants."),
 E("Host","MCP server","Start a separate child","Server launched by the host outside that environment","The shell restriction does not automatically govern this second child."),
 E("Host","Isolated worker","Change the launch boundary","Start the server under an independently restricted identity","File access now depends on the worker’s actual grants."),
 E("Isolated worker","Read-only share","Open the course fixture","Allowed read of public Atlas data","Read-only sharing can still disclose everything the worker is allowed to read."),
 E("Isolated worker","OS policy","Request an unrelated file","Denied by the worker’s access rules","This example assumes the operating system enforces the rule. Inspect network and inherited access separately.")
])
}


def expand(body):
    for marker in body.xpath(".//animation"):
        key = marker.attrib["key"]
        title, events = TRACES[key]
        root = x.Element("section", {"class":"motion", "data-sequence":key, "aria-label":title})
        root.set("data-actors", columns(key))
        root.set("data-notation", notation(key))
        require(len(CUES[key]) == len(events), "Missing operation cues")
        x.SubElement(root, "h3").text = title
        x.SubElement(root, "p", {"class":"motion-note"}).text = (
            "Read from top to bottom. Each row shows one step in this example.")
        transcript = x.SubElement(root, "details", open="open")
        x.SubElement(transcript,"summary").text = "Step-by-step transcript"
        lines = x.SubElement(transcript,"ol")
        for a,b,name,packet,change,items in events:
            row = x.SubElement(lines, "li", cue(key, len(lines), a, b))
            x.SubElement(row,"b").text = name
            x.SubElement(row,"div",{"class":"route"}).text = a+" → "+b
            x.SubElement(row,"samp").text = packet
            x.SubElement(row,"p").text = change
            for item in items:
                x.SubElement(row,"div",{"class":"addition"}).text = item
        require(len(lines)>1, "Empty animation")
        root.tail=marker.tail
        marker.getparent().replace(marker,root)
