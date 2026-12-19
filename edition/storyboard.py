"""Visual cues for the transcript. A label, receiving operation and observable state
share one row. Column order is physical, independent of message direction.
"""
import json

# A port belongs to its process. The transcript still names the actual stream.
PORTS = {"Server stdin":"Server", "Server stdout":"Server", "Server stderr":"Server",
         "Client parser":"Client"}
ACTORS = {
    "context": ["User", "App harness", "Input builder", "Model"],
    "agent": ["Assembly Inspector", "MCP client", "App harness", "Inference service", "Model"],
    "chain": ["Assembly Inspector", "MCP client", "App harness", "Inference service", "Model", "Hosted search"],
    "rpc": ["Caller", "Service"],
    "discover": ["Client", "Server"],
    "stdio": ["Client", "Server", "Diagnostic reader"],
    "cancel": ["Client", "Server", "Output pipe"],
    "lost": ["Client", "Server", "Report shelf"],
    "listen": ["Client", "Server"],
    "http": ["Legacy client", "Legacy server", "Modern client", "MCP endpoint"],
    "tasks": ["Client", "New client", "Task service", "Worker", "New worker", "Persistent store"],
    "multiple": ["Reference server", "Reference client", "Host", "Assembly client", "Inspector"],
    "sandbox": ["Shell sandbox", "MCP server", "Host", "Isolated worker", "Read-only share", "OS policy"]
}

# Short column captions under the full, fixed participant map.
SHORT = {"Assembly Inspector":"Inspector", "MCP client":"Client", "App harness":"Harness",
         "Inference service":"Service", "Hosted search":"Search", "Diagnostic reader":"Log reader",
         "Reference client":"Ref. client", "Assembly client":"DLL client", "Reference server":"Publisher",
         "Task service":"Service", "Persistent store":"Store", "Isolated worker":"Worker",
         "Read-only share":"Share", "Shell sandbox":"Sandbox", "Legacy client":"Old client",
         "Legacy server":"Old server", "Modern client":"New client"}

# A reply is drawn with a dashed line. A broken route terminates before the
# destination. A rejected request reaches an actor that can actually refuse it.
SETUP = [
    ("Check connection", "Check the selected server", "Approved connection"),
    ("2 · tools/list", "Describe the available tools", "Catalogue ready"),
    ("2 · search_api schema", "Match the reply to request 2", "Two required arguments", "reply"),
    ("Local definition", "Register the client tool", "Tool available · no search yet", "reply"),
    ("Model request", "Assemble the effective input", "Ready for inference"),
    ("Inference 1", "Consider the available tools", "First input received"),
]
HOSTED = [
    ("D4 · docs_search", "Identify the hosted operation", "Provider handles D4", "reply"),
    ("D4 · CancellationToken", "Look up the type", "Documentation found"),
    ("D4 · documentation", "Attach the result to D4", "General evidence only", "reply"),
    ("Inference 2", "Read the documentation", "Local evidence still needed"),
]


def investigation(hosted):
    return SETUP + (HOSTED if hosted else []) + [
        ("C7 · search_api", "Identify the client tool", "Execution belongs to the app", "reply"),
        ("R1 · pending C7", "Check the proposed arguments", "Awaiting a local decision", "reply"),
        ("C7 · allow once", "Bind C7 to the approved server", "One call authorized"),
        ("3 · tools/call", "Check the path and read Atlas", "Two declarations found"),
        ("3 · signatures", "Match reply 3 to call C7", "Evidence reached the client", "reply"),
        ("C7 · tool result", "Attach the evidence once", "History now includes the DLL", "reply"),
        ("Continue with C7", "Build the next model input", "Input ready · awaiting inference"),
        ("Inference 3" if hosted else "Inference 2", "Compare the two signatures", "The model has DLL evidence"),
        ("Answer", "Check for pending calls", "Turn complete", "reply"),
        ("Final response", "Display the supported answer", "The reader can inspect the result", "reply"),
    ]


CUES = {
    "agent": investigation(False),
    "chain": investigation(True),
    "context": [
        ("System instruction", "Keep the standing rule", "One instruction"),
        ("Tool definitions", "Add both tool descriptions", "Two tools available"),
        ("User question", "Include the question", "Four items ready"),
        ("First model input", "Read the four items", "No local result yet"),
        ("C7 · proposal", "Record the proposed call", "Permission still required", "reply"),
        ("C7 · result", "Append the verified result", "Evidence added after inspection"),
        ("Next model input", "Read the two new items", "Six items in the model input"),
        ("Compaction", "Replace details with a summary", "Literal signatures omitted"),
    ],
    "rpc": [
        ("41 · add(20, 2)", "Begin the first addition", "Waiting for 41"),
        ("42 · add(2, 3)", "Begin another addition", "Waiting for 41 and 42"),
        ("42 · result 5", "Resolve request 42", "Still waiting for 41", "reply"),
        ("41 · result 22", "Resolve request 41", "Both requests answered", "reply"),
        ("Notification · no ID", "Record the notification", "No reply expected"),
    ],
    "discover": [
        ("1 · server/discover", "Check supported capabilities", "Server can advertise tools"),
        ("1 · tools available", "Read the capabilities", "Client can request the list", "reply"),
        ("2 · tools/list", "Collect the tool definitions", "Descriptions ready · 0 searches"),
        ("2 · search_api schema", "Read both required arguments", "Contract known · 0 searches", "reply"),
        ("3 · tools/call · search_api", "Check the path and read Atlas", "Handler called once"),
        ("3 · two declarations", "Match both signatures to call 3", "Two declarations · 1 search", "reply"),
    ],
    "stdio": [
        ("stdin · tools/list", "Read one line from stdin", "Request received"),
        ("stderr · startup", "Read the diagnostic line", "Reply parser unaffected"),
        ("stdout · tool list", "Parse the JSON-RPC result", "Valid reply", "reply"),
        ("stdout · log text", "Try to parse the diagnostic", "Invalid protocol line", "reject"),
    ],
    "cancel": [
        ("41 · start scan", "Associate the progress token", "Request 41 active"),
        ("scan-a · 1 of 2", "Update the progress display", "Request 41 still open", "reply"),
        ("41 · result", "Queue the completed reply", "Client has yet to read it"),
        ("Cancel 41", "Look for active work", "Too late · 41 already finished"),
        ("42 · new request", "Accept independent work", "Connection still usable"),
    ],
    "lost": [
        ("51 · save A", "Check the intention key", "First attempt"),
        ("A · publish report", "Record the report for A", "One report saved"),
        ("51 · reply lost", "No receipt reaches the client", "Client cannot tell if A succeeded", "lost"),
        ("52 · retry A", "Find the recorded outcome", "Still one report"),
        ("53 · new save B", "Recognize a separate intention", "A new save is legitimate"),
    ],
    "listen": [
        ("subscriptions/listen", "Register the selection", "Subscription requested"),
        ("S1 · accepted", "Establish a baseline", "S1 active", "reply"),
        ("Change during outage", "No notice reaches the client", "Cached list may be stale", "lost"),
        ("subscriptions/listen", "Register a new selection", "Waiting for acknowledgement"),
        ("S2 · accepted", "Record the new selection", "Future changes covered", "reply"),
        ("resources/list", "Start listing from page one", "Refresh requested"),
    ],
    "http": [
        ("GET · event stream", "Open the legacy stream", "Posting endpoint announced"),
        ("POST · message", "Use the advertised endpoint", "Reply via the earlier stream"),
        ("POST · request 41", "Select the response format", "Stream tied to POST 41"),
        ("41 · progress", "Update the pending request", "Request 41 still active", "reply"),
        ("POST · subscribe", "Open another response stream", "Two independent streams"),
        ("Close stream 41", "Handle the cancellation signal", "Subscription can stay open"),
    ],
    "tasks": [
        ("tools/call", "Check support for Tasks", "Service chooses a task"),
        ("Persist job T", "Commit the job and scope", "Durable handle ready"),
        ("Return T", "Save the handle", "Initial call finished", "reply"),
        ("Commit net10.0", "Save the first checkpoint", "One target recorded"),
        ("tasks/get · T", "Retrieve the pending decision", "Input required"),
        ("tasks/update · T", "Record permission for net9.0", "Work may continue"),
        ("Interrupted write", "Worker exits before commit", "Only net10.0 is durable", "lost"),
        ("Resume T", "Commit the remaining work", "Both targets recorded"),
        ("tasks/get · T", "Check scope and expiry", "Completed record found"),
        ("T · completed", "Inspect both targets", "Version 1.2.0 still unobserved", "reply"),
    ],
    "multiple": [
        ("Select publisher", "Bind the reference schema", "Reference route selected"),
        ("Look up ReadAsync", "Read the published record", "Evidence about the contract"),
        ("Select assembly", "Bind the local schema", "Local route selected"),
        ("Read the DLL", "Inspect this binary", "Evidence about the file"),
        ("Lost connection", "Reference link closes", "Publisher unavailable", "lost"),
        ("Repeat local call", "Check the local grant", "Assembly still available"),
    ],
    "sandbox": [
        ("Launch shell", "Apply the restricted policy", "Shell boundary active"),
        ("Launch server", "Start outside the shell", "Shell policy does not cover it"),
        ("Isolate server", "Apply the worker’s grants", "Separate boundary active"),
        ("Read fixture", "Check the read grant", "Atlas data readable"),
        ("Read another file", "Check the requested path", "Access denied", "reject"),
    ],
}


def columns(key):
    return json.dumps([[name, SHORT.get(name, name)] for name in ACTORS[key]], ensure_ascii=False)


def cue(key, index, sender, receiver):
    actors = ACTORS[key]
    label, operation, state, *kind = CUES[key][index]
    origin, target = (actors.index(PORTS.get(actor, actor)) for actor in (sender, receiver))
    if origin == target:
        raise ValueError(f"{key} needs a distinct source and target")
    return {"data-from": str(origin), "data-to": str(target), "data-label": label,
            "data-operation": operation, "data-state": state,
            "data-kind": kind[0] if kind else "send"}
