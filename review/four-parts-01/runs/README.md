# Reconstructing the examples

Each of the six full runs used a fresh workspace, the supplied Atlas fixture and one of the two rendered helper routes. The replayer read commands and file edits from the extracted chapters. It checked the result of each edit against the corresponding comparison project at the recovery points. It did not use a supplied finished solution as a starting point.

| Invocation on Debian Linux x64 | Copy the listing | Download the helper | Reading copy |
| --- | --- | --- | --- |
| Direct application invocation | [Copy](direct-copy.json) | [Download](direct-download.json) | Delivered candidate 05 |
| GNU Bash 5.2.37 | [Copy](gnu-bash-copy.json) | [Download](gnu-bash-download.json) | Candidate 02 |
| PowerShell 7.7.1 | [Copy](powershell-7-copy.json) | [Download](powershell-7-download.json) | Candidate 02 |

The [candidate comparisons](../revisions.json) include the inventory fingerprint of each run, the ordered listing contents and all project ZIPs. The exercise payloads and project bytes agree. Some earlier listing anchors changed when previously published bookmark destinations were restored. For a lookup in the delivered book, use the direct run’s chapter, section and listing. Keep the original inventory hash with the record.

## What to compare

- **client** records listing, a match, no matches, refusal, recovery and restoration of the real server. **raw** records the eight requests and replies. **manual** includes a plausible false reply, a tool error and an ID mismatch as well as a true reply.
- **projection** compares seven inputs with the original, reduced and repaired checks. The omitted name and omitted path each pass the reduced check. The explicit null fails all three.
- **chapters** contains 218 trials per run, in order from Chapter 8 through the capstone. The `observed` field gives a checked output fragment or a summary of the verified build or test result. An expected failure must produce the documented exit code and matching evidence.
- **postman** in the Bash reports records five Postman CLI outcomes per helper route. The separate [PowerShell comparison](postman05.json) repeated Chapters 4–7 from both fresh starts on the delivered ZIP with Postman CLI enabled. The five outcomes matched on every run. The two direct and two full PowerShell reports leave this field empty because those runs omitted the optional CLI.

From this directory, `python compare.py` checks the saved files using Python 3 and its standard library. The check compares commands, order, exits and recorded outcomes across the six runs. It checks the ZIP and nested archives in memory. It starts no example, shell or network connection. To reproduce the actual execution, use the [authoring workflow](../../../edition/WORK.md).

Native Windows shell parsing, profile startup, interactive keyboard input and debugger UI behavior require separate observations. See the [outstanding worksheet](../windows.csv).
