"""Notation for the illustrated examples, indexed by one-based transcript step.

Executions belong to lifelines. A range models one participant's responsibility
through nested calls. It does not measure CPU time or a thread's lifetime.
"""
import json

from .storyboard import ACTORS, CUES


# A packet names what travels. The action above the corresponding UML arrow
# names what a participant does. Correlation IDs stay in the detail view.
_SETUP = ["Connection", "Tool list?", "Schema", "Definition", "Question", "Input"]
_LOOKUP = ["Proposal", "Query", "Definition", "Evidence"]
_INSPECT = ["Proposal", "Local call", "Approval", "tools/call", "Signatures",
            "Result", "History", "Evidence", "Answer", "Answer"]
PACKETS = {
    "agent": _SETUP + _INSPECT,
    "chain": _SETUP + _LOOKUP + _INSPECT,
    "context": ["Rule", "Tools", "Question", "4 items", "Proposal", "Result", "6 items", "Summary"],
    "rpc": ["add(20, 2)", "add(2, 3)", "Result 5", "Result 22", "Notification"],
    "discover": ["server/discover", "Capabilities", "tools/list", "Tool schema", "tools/call", "Two declarations"],
    "stdio": ["tools/list", "Log line", "Tool list", "Log text"],
    "cancel": ["Scan", "Progress", "Result", "Cancel", "New scan"],
    "lost": ["Save A", "Report", "Receipt", "Retry A", "Save B"],
    "listen": ["subscriptions/listen", "Accepted", "Change notice", "subscriptions/listen", "Accepted", "resources/list"],
    "http": ["GET", "POST", "POST", "Progress", "Subscribe", "Close"],
    "tasks": ["Request", "Task", "Handle", "Checkpoint", "Status?", "Approval", "Update", "Results", "Status?", "Results"],
    "multiple": ["Reference", "Member", "Binary", "Path", "Disconnect", "Search"],
    "sandbox": ["Launch", "Launch", "Limits", "Read", "Read"],
}

# An open arrow describes asynchronous work in this example. In particular a
# client can issue a second RPC while the first is outstanding. This describes
# the illustrated interaction and makes no claim about the implementation API.
ASYNCHRONOUS = {
    "context": [3, 4, 7], "rpc": [1, 2], "cancel": [1, 5],
    "listen": [1, 4, 6], "http": [1, 2, 3, 5],
    "multiple": [5], "stdio": [4], "tasks": [7],
}

# Use explicit paired calls for long-running executions. Short actions that
# stand on their own have their own start and finish at the same event.
EXECUTIONS = {
    "agent": [[(2, 3), (10, 11)], [(1, 4), (9, 12)], [(1, 16)],
              [(5, 8), (13, 16)], [(6, 7), (14, 15)]],
    "chain": [[(2, 3), (14, 15)], [(1, 4), (13, 16)], [(1, 20)],
              [(5, 12), (17, 20)], [(6, 7), (10, 11), (18, 19)], [(8, 9)]],
    "context": [[(3, 3)], [(1, 2), (5, 6), (8, 8)], [(1, 4), (6, 7), (8, 8)], [(4, 5), (7, 7)]],
    "rpc": [[(1, 5)], [(1, 4), (5, 5)]],
    "discover": [[(1, 6)], [(1, 2), (3, 4), (5, 6)]],
    "stdio": [[(1, 3), (4, 4)], [(1, 3), (4, 4)], [(2, 2)]],
    "cancel": [[(1, 5)], [(1, 3), (4, 4), (5, 5)], [(3, 3)]],
    "lost": [[(1, 5)], [(1, 3), (4, 4), (5, 5)], [(2, 2)]],
    "listen": [[(1, 2), (4, 6)], [(1, 2), (3, 3), (4, 5), (6, 6)]],
    "http": [[(1, 2)], [(1, 2)], [(3, 6)], [(3, 6)]],
    "tasks": [[(1, 3)], [(5, 6), (9, 10)], [(1, 3), (5, 5), (6, 6), (9, 10)],
              [(4, 4), (7, 7)], [(8, 8)], [(2, 2), (4, 4), (8, 8)]],
    "multiple": [[(2, 2), (5, 5)], [(1, 2)], [(1, 4)], [(3, 4), (6, 6)], [(4, 4), (6, 6)]],
    "sandbox": [[(1, 1)], [(2, 2)], [(1, 3)], [(3, 5)], [(4, 4)], [(5, 5)]],
}


def notation(key):
    spans = EXECUTIONS[key]
    if len(spans) != len(ACTORS[key]) or len(PACKETS[key]) != len(CUES[key]):
        raise ValueError(f"Incomplete notation for {key}")
    return json.dumps(dict(executions=spans, packets=PACKETS[key],
                           asynchronous=ASYNCHRONOUS.get(key, [])), separators=(',', ':'))
