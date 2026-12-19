"""Notation for the illustrated examples, indexed by one-based transcript step.

Executions belong to lifelines. A range models one participant's responsibility
through nested calls. It does not measure CPU time or a thread's lifetime.
"""
import json

from .storyboard import ACTORS, CUES


# A packet names what travels. The action above the corresponding UML arrow
# names what a participant does. Correlation IDs stay in the detail view.
_SETUP = ["Check access", "List tools", "Search inputs", "Tool details", "Question and tools", "First input"]
_LOOKUP = ["Look up token", "Search docs", "Definition", "With definition"]
_INSPECT = ["Inspect Atlas", "Approve search?", "Approved", "Find ReadAsync", "Two signatures",
            "Search result", "Updated history", "With signatures", "Answer", "Final answer"]
PACKETS = {
    "agent": _SETUP + _INSPECT,
    "chain": _SETUP + _LOOKUP + _INSPECT,
    "context": ["Check signatures", "Tool descriptions", "Question", "First input", "Inspect Atlas", "Two signatures", "With evidence", "Summary"],
    "rpc": ["20 + 2", "2 + 3", "Second sum = 5", "First sum = 22", "End notice"],
    "discover": ["What is supported?", "Tools available", "List tools", "Search inputs", "Find ReadAsync", "Two declarations"],
    "stdio": ["List tools", "Startup log", "Tool list", "Misplaced log"],
    "cancel": ["Start scan", "One file read", "Scan result", "Stop request", "New scan"],
    "lost": ["Save report", "Report and receipt", "Receipt", "Retry save", "Separate save"],
    "listen": ["Subscribe to changes", "Listening", "Change notice", "Subscribe again", "Listening again", "Refresh list"],
    "http": ["Open stream", "Send message", "Start call", "Call progress", "Subscribe", "Close call stream"],
    "tasks": ["Compare releases", "Job details", "Task handle", "First checkpoint", "Check for input", "Approved", "Next update", "Saved results", "Check status", "Both results"],
    "multiple": ["Choose guide", "Find member", "Choose DLL", "Inspect file", "Link lost", "Search again"],
    "sandbox": ["Start shell", "Start server", "Limit access", "Read Atlas", "Other file"],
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
    "agent": [[(1, 16)], [(1, 4), (9, 12)], [(2, 3), (10, 11)],
              [(5, 8), (13, 16)], [(6, 7), (14, 15)]],
    "chain": [[(1, 20)], [(1, 4), (13, 16)], [(2, 3), (14, 15)],
              [(5, 12), (17, 20)], [(8, 9)], [(6, 7), (10, 11), (18, 19)]],
    "context": [[(3, 3)], [(1, 2), (5, 6), (8, 8)], [(1, 4), (6, 7), (8, 8)], [(4, 5), (7, 7)]],
    "rpc": [[(1, 5)], [(1, 4), (5, 5)]],
    "discover": [[(1, 6)], [(1, 2), (3, 4), (5, 6)]],
    "stdio": [[(1, 3), (4, 4)], [(1, 3), (4, 4)], [(2, 2)]],
    "cancel": [[(1, 5)], [(1, 3), (4, 4), (5, 5)], [(3, 3)]],
    "lost": [[(1, 5)], [(1, 3), (4, 4), (5, 5)], [(2, 2)]],
    "listen": [[(1, 2), (4, 6)], [(1, 2), (3, 3), (4, 5), (6, 6)]],
    "http": [[(1, 2)], [(1, 2)], [(3, 6)], [(3, 6)]],
    "tasks": [[(1, 3)], [(5, 6), (9, 10)], [(1, 3), (5, 5), (6, 6), (9, 10)],
              [(2, 2), (4, 4), (8, 8)], [(4, 4), (7, 7)], [(8, 8)]],
    "multiple": [[(1, 4)], [(1, 2)], [(2, 2), (5, 5)], [(3, 4), (6, 6)], [(4, 4), (6, 6)]],
    "sandbox": [[(1, 3)], [(1, 1)], [(2, 2)], [(3, 5)], [(4, 4)], [(5, 5)]],
}


def notation(key):
    spans = EXECUTIONS[key]
    if len(spans) != len(ACTORS[key]) or len(PACKETS[key]) != len(CUES[key]):
        raise ValueError(f"Incomplete notation for {key}")
    return json.dumps(dict(executions=spans, packets=PACKETS[key],
                           asynchronous=ASYNCHRONOUS.get(key, [])), separators=(',', ':'))
