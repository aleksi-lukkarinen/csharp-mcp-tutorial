"""One trace drives the printed transcript, the interactive view and the model input."""
from lxml import etree as x
from .assets import require
from .storyboard import CUES, columns, cue
from .interaction import notation

# Each event identifies sender, recipient, operation, payload, outcome, and
# optional additions to the conceptual model input. These are teaching traces.
def event(a, b, name, packet, change, *items):
    return a, b, name, packet, change, items


RULE = "The system instructs the model to verify signatures against the specified DLL."
LOCAL = "The local tool finds public declarations using a permitted DLL path and part of a member name."
HOSTED = "The hosted tool looks up a search term in the .NET reference."
QUESTION = "The user asks, “Can Reader.ReadAsync take a CancellationToken in fixtures/Atlas.dll?”"
CALL = "The model proposes searching fixtures/Atlas.dll for ReadAsync."
RESULT = ("The inspection found two Atlas.Reader.ReadAsync overloads. One takes a string. "
          "The other takes a string followed by a CancellationToken.")
DOC = "The model proposes looking up CancellationToken in the .NET reference."
FACT = "The documentation says a CancellationToken carries a request to stop an operation."
ANSWER = "This DLL declares an overload with a CancellationToken as the second parameter."
APP, API, MODEL, MCP = "Agent harness", "Inference service", "LLM", "Assembly Inspector"


def loop(hosted):
    question = ("The user asks, “What is a CancellationToken? Can Reader.ReadAsync take one in fixtures/Atlas.dll?”"
                if hosted else QUESTION)
    definitions = [HOSTED] if hosted else []
    answer = ANSWER + (" The token signals a request to stop." if hosted else "")
    return [
        event(APP, "MCP client", "Choose the inspection server",
              "The app asks its client to check the approved connection to Assembly Inspector.",
              "The app already has a rule for checking signatures. It needs a tool that can read the specified DLL.", RULE),
        event("MCP client", MCP, "Ask which tools are available",
              "In request 2 the client asks Assembly Inspector to list its tools.",
              "The server receives the request for a list. The conversation stays in the app."),
        event(MCP, "MCP client", "Learn what the search needs",
              "Reply 2 describes a search tool that needs two text values, a DLL path and part of a member name.",
              "The client matches the reply to its request for a list. The server has yet to search the file."),
        event("MCP client", APP, "Give the app the search rules",
              "The client passes on the tool’s name, what it searches and which inputs it requires.",
              "The app can now describe the tool to the model. A description alone tells us nothing about Atlas.", LOCAL),
        event(APP, API, "Request a response",
              "The app sends the question, the rule for checking signatures and the local tool description." +
              (" It also enables the hosted documentation search." if hosted else ""),
              "The service prepares the model’s first input from the question, instructions and available tools.",
              *definitions, question),
        event(API, MODEL, "Run the first inference",
              "The service asks the model how to answer the user’s question with the available tools.",
              "The model can propose a way to check the file. It has no declarations to quote yet."),
        *([event(MODEL, API, "Propose a documentation search",
                 "The model asks the service to look up the meaning of CancellationToken.",
                 "The LLM provider hosts this search. The inference service can run it while the app waits.", DOC),
           event(API, "Hosted search", "Look up the type",
                 "The service sends the term CancellationToken to the .NET reference search.",
                 "The search needs only the term. The DLL stays on the user’s computer."),
           event("Hosted search", API, "Learn what the token signals",
                 "A CancellationToken carries a request to stop. The operation has to notice the request and respond.",
                 "The service adds the definition to the history. It still has no evidence about Atlas.", FACT),
           event(API, MODEL, "Run the second inference",
                 "The service gives the model the original four items, the lookup it proposed and the definition it found.",
                 "The model can now explain cancellation. It still needs to check which overloads this DLL declares.")] if hosted else []),
        event(MODEL, API, "Propose a local inspection",
              "The model asks to search fixtures/Atlas.dll for ReadAsync.",
              "The app controls access to the local tool. The service must send the proposal back to the app.", CALL),
        event(API, APP, "Ask the app for approval",
              ("The service returns the documentation query and its answer. It" if hosted else "The service") +
              " asks the app to check ReadAsync in fixtures/Atlas.dll.",
              "The app must decide whether to allow this search. The proposal alone gives no permission to read the DLL."),
        event(APP, "MCP client", "Approve one search",
              "The app authorizes its client to search the practice DLL for ReadAsync once.",
              "The app checked the server, arguments and user’s decision. A refusal would stop the call here."),
        event("MCP client", MCP, "Ask the server to inspect Atlas",
              "In request 3 the client asks Assembly Inspector to search fixtures/Atlas.dll for ReadAsync.",
              "The client links request 3 to the proposal. The server checks its own file rules before reading the DLL."),
        event(MCP, "MCP client", "Return the two declarations",
              "Reply 3 gives two signatures for Atlas.Reader.ReadAsync. One requires a path. The other also requires a cancellation token.",
              "The client matches reply 3 to the search. The model has yet to receive either signature."),
        event("MCP client", APP, "Match the result to the proposal",
              "The client passes both declarations to the app as the result of the proposed inspection.",
              "The app records the result once, even if the server provided both text and structured data.", RESULT),
        event(APP, API, "Request a continuation",
              "The app sends the conversation with the new inspection result, the instructions and the tool settings.",
              "If the service kept its earlier response, the app can refer to it by ID and send just the new result and required settings."),
        event(API, MODEL, "Run the third inference" if hosted else "Run the second inference",
              "The service gives the model the earlier input, the proposed inspection and the two declarations.",
              "For the first time, the model can check the second parameter in a declaration from this copy of Atlas."),
        event(MODEL, API, "Answer from the evidence", answer,
              "The service checks whether the model requested any more work. This answer needs no further calls.",
              "The assistant answers, “" + answer + "”"),
        event(API, APP, "Show the answer to the user",
              "The service returns the answer about the overload" + (" and the meaning of the token." if hosted else "."),
              "The app displays the answer. Check the claim about the second parameter against the returned declaration.")
    ]


E = event
TRACES = {
"context": ("What fits in the next model input?", [
 E(APP, "Input builder", "Set a rule for the answer",
   "The app asks the input builder to include an instruction to check signatures against the specified DLL.",
   "This rule tells the model what evidence to seek.", RULE),
 E(APP, "Input builder", "Describe the available tools",
   "The app describes a local search of a DLL and a remote search of the .NET reference.",
   "Both descriptions take up space in this example, even if the model uses only one tool.", LOCAL, HOSTED),
 E("User", "Input builder", "Ask about the local file",
   "Can Reader.ReadAsync take a CancellationToken in fixtures/Atlas.dll?",
   "The question joins the instruction and two tool descriptions. The builder now has four items.", QUESTION),
 E("Input builder", MODEL, "Send the first model input",
   "The model receives the instruction, both tool descriptions and the question.",
   "The four items tell the model how to ask for a search. None contains a declaration from the file."),
 E(MODEL, APP, "Propose an inspection",
   "The model asks the app to search fixtures/Atlas.dll for ReadAsync.",
   "The app records the proposal. It must still authorize the search and obtain a result.", CALL),
 E(APP, "Input builder", "Add the inspection result",
   "After the approved search, the app supplies both declarations of Atlas.Reader.ReadAsync.",
   "The input builder has the evidence. The model’s last input still contains only the original four items.", RESULT),
 E("Input builder", MODEL, "Send the next model input",
   "The model receives the four original items, its proposal and the result of the search.",
   "The model can now see that one overload takes a cancellation token after the path."),
 E(APP, "Input builder", "Compact the conversation",
   "The app keeps the instruction and a short summary. It can supply the tools again when needed.",
   "The summary gives the count but omits the parameter lists. Recover the declarations before quoting either one.",
   RULE, "The summary records two ReadAsync overloads in Atlas.")
]),
"agent": ("How an application manages a local tool call", loop(False)),
"chain": ("How a documentation search and a local inspection answer two questions", loop(True)),
"rpc": ("What if the second reply arrives first?", [
 E("Caller", "Service", "Ask for the first sum",
   "The caller asks the service to add 20 and 2 and gives the request the number 41.",
   "The caller remembers which calculation is waiting for reply 41."),
 E("Caller", "Service", "Ask for another sum",
   "In request 42 the caller asks the service to add 2 and 3.",
   "The caller is now waiting for two answers. Either one could arrive first."),
 E("Service", "Caller", "Return the second sum first",
   "The service returns 5 as the answer to request 42.",
   "The caller can record the second sum and keep waiting for the answer to request 41."),
 E("Service", "Caller", "Return the first sum",
   "The service returns 22 as the answer to request 41.",
   "The numbers on the replies let the caller place both answers correctly. Arrival order would have swapped them."),
 E("Caller", "Service", "Send a notification",
   "The caller tells the service that the example has ended. The message has no request ID.",
   "The service sends no reply to a notification.")
]),
"discover": ("What does a tool description tell the client?", [
 E("Client", "Server", "Ask what the server supports",
   "In request 1 the client asks which protocol versions and features the server supports.",
   "This client chooses to check first. A client that knows the server can start with an ordinary request."),
 E("Server", "Client", "Confirm support for tools",
   "Reply 1 says the server supports the requested revision and offers tools.",
   "The client still needs the list to learn which tools it can use."),
 E("Client", "Server", "Ask for tool descriptions",
   "In request 2 the client asks for the available tools and their input rules.",
   "The server can prepare the list without running a search."),
 E("Server", "Client", "Describe the search inputs",
   "Reply 2 says the search requires two strings, a DLL path and part of a member name.",
   "The client can now offer a form with two fields. It still has no evidence about the overloads."),
 E("Client", "Server", "Request the actual search",
   "In request 3 the client asks the search tool to find ReadAsync in fixtures/Atlas.dll.",
   "The server checks the path and runs the search handler once."),
 E("Server", "Client", "Return the evidence",
   "Reply 3 contains two declarations of Atlas.Reader.ReadAsync.",
   "The second signature lists a CancellationToken after the path. That answers the question about this DLL.")
]),
"stdio": ("Which stream carries the reply?", [
 E("Client", "Server stdin", "Send the request on standard input",
   "The client writes a request for the tool list as one line of UTF-8 text.",
   "A newline ends this message. The client keeps the pipe open for later requests."),
 E("Server stderr", "Diagnostic reader", "Report startup on standard error",
   "The server writes its name and process number to the diagnostic stream.",
   "The log reader can display the line without sending it to the client’s reply parser."),
 E("Server stdout", "Client parser", "Reply on standard output",
   "The server returns the list of tools as one line of JSON.",
   "The client reads a complete JSON-RPC reply from this stream."),
 E("Server stdout", "Client parser", "Send a log line to the wrong stream",
   "Suppose the server writes the words “Starting search” to standard output.",
   "The client expects JSON and cannot parse this line. Send diagnostics to standard error and restart the server.")
]),
"cancel": ("What if the scan finishes before cancellation arrives?", [
 E("Client", "Server", "Request a scan with progress updates",
   "The client starts scan 41 and gives its progress updates the label scan-a.",
   "The request number identifies the work. The label lets the client recognize updates for this scan."),
 E("Server", "Client", "Report progress",
   "An update labelled scan-a says the server has examined one of two files.",
   "The client updates its display and keeps waiting for the final reply."),
 E("Server", "Output pipe", "Finish the scan before the deadline",
   "The server writes the result of request 41 to the output pipe.",
   "The scan has finished. The client has yet to read the reply."),
 E("Client", "Server", "Ask to stop the scan",
   "The client’s deadline expires. It sends a cancellation notification for request 41.",
   "The server has already finished that work. The notification cannot undo the result."),
 E("Client", "Server", "Use the same connection again",
   "The client sends a new scan as request 42.",
   "The server can accept the new request. Its success alone would tell us little about when the first scan stopped.")
]),
"lost": ("Did the server save the report?", [
 E("Client", "Server", "Ask to save a report",
   "In request 51 the client asks to save the ReadAsync report. It gives this intended save the key A.",
   "The request number identifies one attempt. The key lets the server recognize another attempt at the same save."),
 E("Server", "Report shelf", "Save the report and remember its address",
   "The server stores the first report and records its address under the original key.",
   "The save has taken effect. The client is still waiting for the receipt."),
 E("Server", "Client", "Lose the receipt",
   "The server sends the address in reply 51, but the reply never reaches the client.",
   "The missing receipt leaves the client unsure whether the server saved anything."),
 E("Client", "Server", "Retry the same save",
   "In request 52 the client asks for the same report using the original key A.",
   "The server can return the recorded address without saving a second copy."),
 E("Client", "Server", "Ask for a separate save",
   "In request 53 the client supplies a new key B to save the ReadAsync report again.",
   "The new key tells the server that the client wants a second report, even though the search term is the same.")
]),
"listen": ("How does a client catch up after a disconnection?", [
 E("Client", "Server", "Subscribe to list changes",
   "The client asks the server to send a notice whenever the list of resources changes.",
   "The client waits to learn which notices the server agrees to send."),
 E("Server", "Client", "Confirm the subscription",
   "The server confirms that the client will receive notices about changes to the list.",
   "The client can now read the list and watch for changes while it reads."),
 E("Server", "Client", "Miss a change during the interruption",
   "The resource list changes while the client is disconnected. No notice reaches the client.",
   "The client’s saved list may be out of date, even if it hears nothing after reconnecting."),
 E("Client", "Server", "Subscribe again",
   "The client asks for notices about list changes on the new connection.",
   "A different server process may be answering. The client discards the list it cached on the old connection."),
 E("Server", "Client", "Check the new subscription",
   "The server confirms that the new subscription covers changes to the list.",
   "This agreement covers future notices. The client still needs to find out what it missed."),
 E("Client", "Server", "Read the current list",
   "The client requests the first page of resources. It uses each returned cursor to ask for the next page.",
   "If a notice arrives during the refresh, the client marks the list stale and starts again within its retry limit.")
]),
"http": ("Which HTTP request opened this event stream?", [
 E("Legacy client", "Legacy server", "Open the earlier receiving stream",
   "In the earlier transport the client sends a GET request to open a stream of events.",
   "The server announces a separate address where the client can send messages."),
 E("Legacy client", "Legacy server", "Send a message to the announced address",
   "The client sends its message in a POST request to that address.",
   "The server can deliver the reply over the event stream the client opened earlier."),
 E("Modern client", "MCP endpoint", "Start a separate example with Streamable HTTP",
   "A new client sends request 41 in a POST to the MCP endpoint.",
   "The server could return a single JSON reply. Here it opens an event stream for this request."),
 E("MCP endpoint", "Modern client", "Report progress on the response stream",
   "The server sends a progress update on the stream for request 41.",
   "The client can associate the update with the call whose POST opened that stream."),
 E("Modern client", "MCP endpoint", "Open a subscription",
   "The client sends a second POST to subscribe to changes.",
   "The subscription has its own response stream. Both streams can be open at once."),
 E("Modern client", "MCP endpoint", "Cancel one request",
   "The client closes the response stream for request 41.",
   "This signals cancellation of that call. The client can still receive events on the subscription stream.")
]),
"tasks": ("What survives a restart?", [
 E("Client", "Task service", "Request a comparison of Atlas releases",
   "The client asks which releases have the overload and offers to follow the work as a task.",
   "The service chooses to create a task so the client can check the results later."),
 E("Task service", "Persistent store", "Keep a record of the job",
   "The service saves the task identifier, who can use it, what to inspect and how far the work has progressed.",
   "The service needs a durable record before it gives the identifier to the client."),
 E("Task service", "Client", "Return a task handle",
   "The service gives the client a handle it can use to ask about this investigation again.",
   "The initial request has ended. The investigation can continue after the client exits."),
 E("Worker", "Persistent store", "Save the first framework’s results",
   "For .NET 10 the worker finds the overload in Atlas 1.0.0 and 1.1.0. It cannot inspect 1.2.0 and finds no match in 1.3.0.",
   "The worker saves this checkpoint before asking whether to check another framework."),
 E("New client", "Task service", "Recover the pending question",
   "A new client uses the handle to check the task. The service asks whether to inspect the .NET 9 assets too.",
   "The first worker has stopped. The saved record lets the client recover the question."),
 E("New client", "Task service", "Approve the second framework",
   "The client sends the user’s decision to include the .NET 9 assets.",
   "A fresh status check tells the client whether the worker can continue."),
 E("Worker", "Persistent store", "Interrupt the second write",
   "The worker exits before it can commit the .NET 9 results to the database.",
   "The .NET 10 checkpoint survives. A replacement worker still has to finish the second part."),
 E("New worker", "Persistent store", "Resume from the checkpoint",
   "A new worker reads the checkpoint, repeats the missing check and saves the results for both frameworks.",
   "The service can now report that the agreed work is complete."),
 E("New client", "Task service", "Check the task again",
   "The client uses the same handle to request the latest status.",
   "The service checks the caller’s permission and the record’s expiry. Possessing the handle alone grants no access."),
 E("Task service", "New client", "Return the completed comparison",
   "The service returns both reports. Neither includes an observation of Atlas 1.2.0.",
   "The job finished, but the missing release still prevents us from identifying the first release without the overload.")
]),
"multiple": ("Which server will answer this search?", [
 E("Host", "Reference client", "Choose the documentation source",
   "The host selects the publisher’s search tool to check what the reference guide says.",
   "The host checks which connection it selected before choosing the arguments."),
 E("Reference client", "Reference server", "Look up the published declaration",
   "The client asks what the publisher documented for ReadAsync in Atlas 1.1.0 for .NET 10.",
   "The publisher’s record describes the advertised interface for that release."),
 E("Host", "Assembly client", "Choose the local inspection",
   "The host selects the tool with the same name on the Assembly Inspector connection.",
   "This search needs a file path and a name fragment. The documentation search used a package version and framework."),
 E("Assembly client", "Inspector", "Inspect the selected file",
   "The client asks Assembly Inspector to search the selected DLL for ReadAsync.",
   "Check the identity of the DLL and the type that declares the method before comparing it with the guide."),
 E("Reference server", "Reference client", "Lose the documentation source",
   "The reference connection closes. The client can no longer ask the publisher for a fresh reading.",
   "Substituting a local inspection would change the question from what the guide says to what the file declares."),
 E("Assembly client", "Inspector", "Repeat the local search",
   "The client sends another search over the surviving connection to Assembly Inspector.",
   "The local search can still run under its own permissions. The reference lookup remains unavailable.")
]),
"sandbox": ("Which process is confined?", [
 E("Host", "Shell sandbox", "Restrict a terminal command",
   "The host starts a shell in an environment that limits which files it can open.",
   "The restrictions apply to this process and any child processes the policy covers."),
 E("Host", "MCP server", "Start the server separately",
   "The host launches an MCP server outside the shell’s restricted environment.",
   "The shell’s file restrictions do not automatically apply to this server."),
 E("Host", "Isolated worker", "Change how the server starts",
   "This time the host starts the server under an identity with its own restricted permissions.",
   "The operating system can now enforce those permissions even if the server ignores its own rules."),
 E("Isolated worker", "Read-only share", "Read the practice file",
   "The worker opens the public Atlas DLL on a shared drive where it can read files.",
   "The worker can disclose anything it can read there, even though it cannot change the files."),
 E("Isolated worker", "OS policy", "Try to open an unrelated file",
   "The worker requests a file outside the permissions granted to its identity.",
   "The operating system denies this read. Check network access and inherited permissions separately.")
])
}


def item_kind(item):
    if item in (RULE, LOCAL, HOSTED):
        return "setting"
    if item == RESULT:
        return "inspection"
    if item == FACT:
        return "reference"
    return "other"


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
                x.SubElement(row,"div",{"class":"addition", "data-item-kind":item_kind(item)}).text = item
        require(len(lines)>1, "Empty animation")
        root.tail=marker.tail
        marker.getparent().replace(marker,root)
