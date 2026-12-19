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

# Keep the same name on the map and its corresponding lifeline.
SHORT = {}

# An ordinary call can expect a reply. A signal is one-way. An interrupted
# path stops short of its target. A rejection takes place at the receiver.
SETUP = [
    ("Check the server connection", "Check which server is approved", "Connection selected"),
    ("Ask for the tool list", "Collect the tool descriptions", "List ready"),
    ("Return the search definition", "Match the reply to request 2", "Two required arguments", "reply"),
    ("Give the app the definition", "Prepare a local tool entry", "Tool available for a later call", "reply"),
    ("Send the question and tools", "Prepare the model input", "Ready for the first inference"),
    ("Ask the model what to do", "Consider the available tools", "No evidence from the DLL yet"),
]
HOSTED = [
    ("Propose a reference lookup", "Identify the hosted operation", "The provider handles D4", "reply"),
    ("Look up CancellationToken", "Search the .NET reference", "Documentation found"),
    ("Return the token definition", "Match the result to D4", "The DLL is still unchecked", "reply"),
    ("Ask what still needs checking", "Read the documentation", "The model needs local evidence"),
]


def investigation(hosted):
    return SETUP + (HOSTED if hosted else []) + [
        ("Propose inspecting the DLL", "Identify the local tool", "The app must arrange the call", "reply"),
        ("Request local approval", "Review the proposed arguments", "The app can allow or refuse C7", "reply"),
        ("Approve one inspection", "Select the approved server", "One call authorized"),
        ("Search Atlas for ReadAsync", "Check the path and read Atlas", "Two declarations found"),
        ("Return both signatures", "Match reply 3 to the request", "The client has the declarations", "reply"),
        ("Pass the results to the app", "Attach the result to C7 once", "The history has both signatures", "reply"),
        ("Send the inspection result", "Prepare the next model input", "Ready for another inference"),
        ("Ask for both answers" if hosted else "Ask about the overload", "Compare the two signatures", "The model has the DLL evidence"),
        ("Answer from the evidence", "Check for pending calls", "No further calls requested", "reply"),
        ("Return the answer to the app", "Display the answer", "The reader can check the claim", "reply"),
    ]


CUES = {
    "agent": investigation(False),
    "chain": investigation(True),
    "context": [
        ("Set the inspection rule", "Keep the standing instruction", "One instruction", "signal"),
        ("Describe the two tools", "Add both tool descriptions", "Two tools available", "signal"),
        ("Ask about the overload", "Include the question", "Four items ready"),
        ("Send the first four items", "Consider the available tools", "No local result yet"),
        ("Propose a DLL inspection", "Record the proposed call", "Permission still required", "signal"),
        ("Add the inspection result", "Include the verified result", "Both signatures in the history", "signal"),
        ("Send all six items", "Read the proposal and result", "The model has both signatures"),
        ("Shorten the conversation", "Keep the rule and a summary", "Exact signatures omitted"),
    ],
    "rpc": [
        ("Ask for the sum of 20 and 2", "Begin the first addition", "The caller is waiting for 41"),
        ("Ask for the sum of 2 and 3", "Begin the second addition", "Requests 41 and 42 outstanding"),
        ("Return 5 for the second sum", "Match 5 to request 42", "Still waiting for 41", "reply"),
        ("Return 22 for the first sum", "Match 22 to request 41", "Both requests answered", "reply"),
        ("Signal the end of the example", "Record the notification", "No reply expected", "signal"),
    ],
    "discover": [
        ("Ask what the server supports", "Check the available features", "The server supports tools"),
        ("Confirm support for tools", "Read the capabilities", "The client can ask for a list", "reply"),
        ("Ask for the tool list", "Collect the tool definitions", "Descriptions ready for listing"),
        ("Return the search definition", "Read the two required inputs", "No search has run yet", "reply"),
        ("Search Atlas for ReadAsync", "Check the path and read Atlas", "The handler ran once"),
        ("Return both declarations", "Match the result to request 3", "One search found two matches", "reply"),
    ],
    "stdio": [
        ("Request the list on stdin", "Read one line from stdin", "Request received"),
        ("Log startup on stderr", "Read the diagnostic line", "The log bypasses the parser", "signal"),
        ("Return the list on stdout", "Parse the JSON-RPC result", "Valid reply", "reply"),
        ("Send log text on stdout", "Try to parse the diagnostic", "Invalid protocol line", "reject"),
    ],
    "cancel": [
        ("Start a scan with updates", "Associate the progress token", "Request 41 active"),
        ("Report one file scanned", "Update the progress display", "Request 41 still open", "signal"),
        ("Queue the scan result", "Hold the completed reply", "The client has yet to read it", "signal"),
        ("Ask to stop the scan", "Look for active work", "Request 41 already finished", "signal"),
        ("Start the next scan", "Accept independent work", "Connection still usable"),
    ],
    "lost": [
        ("Ask to save the report", "Check the intention key", "First attempt"),
        ("Store the report and receipt", "Record the report for A", "One report saved"),
        ("Try to return the receipt", "No receipt reaches the client", "The client cannot confirm a save", "lost"),
        ("Retry the same save", "Find the recorded outcome", "Still one report"),
        ("Request a separate save", "Recognize a new intention", "A second save is legitimate"),
    ],
    "listen": [
        ("Subscribe to list changes", "Register the selection", "Subscription requested"),
        ("Confirm the subscription", "Check the accepted selection", "Subscription S1 active", "signal"),
        ("Change the list during a gap", "No notice reaches the client", "The cached list may be stale", "lost"),
        ("Start a new subscription", "Register the new selection", "Waiting for acknowledgment"),
        ("Confirm the new subscription", "Check the accepted selection", "S2 covers future changes", "signal"),
        ("Request the first page again", "List resources from page one", "Refresh requested"),
    ],
    "http": [
        ("Open the old event stream", "Start the receiving stream", "Posting address announced"),
        ("Send a message by POST", "Read the posted message", "The old stream can carry replies"),
        ("Start a new call by POST", "Choose the response format", "A stream for request 41"),
        ("Report the call’s progress", "Update the progress display", "Request 41 still active", "signal"),
        ("Open a subscription stream", "Start another response stream", "Two independent streams"),
        ("Close the call’s stream", "Handle the cancellation signal", "The subscription can stay open", "signal"),
    ],
    "tasks": [
        ("Ask for a release comparison", "Check support for Tasks", "The service chooses a task"),
        ("Save the job and its scope", "Record the inputs and state", "The task has a durable record"),
        ("Return the task handle", "Save the handle", "The initial request has ended", "reply"),
        ("Save the first target’s data", "Commit the first checkpoint", "One target recorded"),
        ("Check for pending questions", "Retrieve the pending decision", "The worker needs an answer"),
        ("Approve the second target", "Record permission for net9.0", "Work may continue"),
        ("Stop before saving the update", "The worker exits before commit", "Only net10.0 is on record", "lost"),
        ("Resume from the checkpoint", "Commit the remaining work", "Both targets recorded"),
        ("Check the task again", "Check scope and expiry", "Completed record found"),
        ("Return both sets of results", "Inspect both targets", "Version 1.2.0 still unobserved", "reply"),
    ],
    "multiple": [
        ("Choose the publisher’s guide", "Check the reference inputs", "Reference connection selected"),
        ("Look up the published member", "Read the published record", "Evidence about the contract"),
        ("Choose the local inspector", "Check the local inputs", "Local connection selected"),
        ("Read the DLL’s declarations", "Inspect the selected binary", "Evidence about the file"),
        ("Lose the reference connection", "The reference link closes", "Publisher unavailable", "lost"),
        ("Repeat the DLL search", "Check the local permission", "Assembly still available"),
    ],
    "sandbox": [
        ("Run a restricted shell", "Apply the shell restrictions", "The shell is confined"),
        ("Start a separate server", "Start outside the shell", "Shell rules do not cover it"),
        ("Use a restricted identity", "Apply the worker’s permissions", "Separate restrictions apply"),
        ("Read the public DLL", "Check the read permission", "Atlas data readable"),
        ("Try to read an unrelated file", "Check the requested path", "Access denied", "reject"),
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
