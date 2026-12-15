# Runtime tools and discovery

## Scope of the focused check

These checks exercised the Chapter 23 and 24 increments on Linux x86-64 on 2026-12-15. The first pair of workspaces used the edition’s Chapter 8 comparison project and Chapters 9–17, followed by the two catalog labs. A second pair included the interactive client. A final build included all source increments through Chapter 24. These were focused checks during development. A complete empty-folder replay through the entire course is a separate exercise. The processes used .NET SDK 10.0.405, ModelContextProtocol.Core 2.4.1 and MCP revision 2026-07-28.

GNU Bash 5.2.37 used workspace readC. PowerShell 7.7.1 used readD. Both applied the lab edits from rendered listings, built twice and ran tests twice in each chapter. Each build reported zero warnings and zero errors. The isolated suite passed 15 tests at Chapter 23 and 17 at Chapter 24. Both shells ran catalog, discover eager and discover query with status 0. For the later timing check both shells executed catalog again, then eager, query, query and eager with a new process per command.

The second pair used the then-current source through Chapter 21 and the revised catalog labs with launch checks. These replays applied the Chapter 23 and 24 edits from rendered listings and ran both builds and test runs in each chapter without warnings, errors or failed tests. The snapshot had 18 tests at Chapter 23 and 20 at Chapter 24. The three one-shot commands again exited 0 in both shells. The file sessions.csv records interactive trials in readE and readF. The repeated edit trial reached revisions 4 and 5 on the same connection. Selecting the wrong launch mode reported status 2. A matching command in that session reported 0. Each session quit with process exit 0.

The complete source snapshot through Chapter 24, including Chapter 22, built with zero warnings and passed all 25 tests in a fifth workspace. All four interactive sessions passed again. This check also tried ReadAsync in a catalog-only session. The client reported that search_api was unavailable with status 2, then completed two catalog trials on that same connection.

The SHA-256 of fixtures/Atlas.dll was c6e9e29a6f1d025de355c9ab5ab592d54d6e84dc11afdf4d0139ef450f4d06d1. The schema used for the independent protocol checks had SHA-256 ef70b61f99b6d2e5e3b46863822eab08dff6a45bedc7a08914e0e5b133f40203.

## Chapter 23

Both clients reported edit_catalog and lab_none on page one. The listen grant preceded the first edit. Revision 2 exposed four entries. The old cursor failed with −32602. The simultaneous valid and refused calls returned both expected signatures and a tool error respectively. Revision 3 left three entries. A new call by the removed name returned −32602.

In a separate stdio exchange, a Draft 2020-12 validator checked all 18 messages against the corresponding request, response, error or notification definitions in the tagged schema. Both tool-list changes used the subscription ID from the acknowledged listen request. Both arrived before the matching edit replies in this recording. The client also accepts the other order. The file catalog-wire.jsonl contains reserialized messages in observed order with the opaque cursor replaced by OPAQUE in both places.

Ten invalid edits failed as tool errors. These included attempts to remove reserved names, an embedded line ending, unapproved names and member values, and invalid removal arguments. Twenty requests sent before reading any reply tried to add the same valid name. Exactly one succeeded at revision 2. The other 19 failed as tool errors. Filling the catalog to 12 entries caused a thirteenth to fail. Removing one entry and retrying the pending addition succeeded at revision 12. A request to edit_catalog on a fresh view-mode child received protocol error −32602.

MCP Inspector Web 2.19.0 ran in headless Chromium 156.0.8078.79 on Linux using the modern protocol setting. With automatic paging the initial list combined two requests. Adding lab_reader produced a revision 2 structured result and List updated beside Tools (3). Refresh exposed Tools (4). The valid path returned both signatures. The sibling path produced Tool Error and Choose a listed assembly. The valid path recovered both signatures. Removal at revision 3 left the stale button visible until refresh. Using it produced Tool Call Failed, Unknown Tool and −32602. Refresh restored Tools (3). A separate read-only launch displayed two entries. lab_none returned an empty array and lab_type returned Atlas.Reader.

## Chapter 24

The independent stdio check validated every list and call request and reply in both modes against the tagged schema. It verified all 500 ordered names, both signatures on each route, the single search result op_317 at revision 1 and tool errors for the stale, unknown and restricted variants. The file pages.csv records the actual response sizes including JSON-RPC envelopes and excluding line endings. With these numeric IDs the full list used 233,940 bytes over ten pages. The two-tool list used 1,195 bytes over one page. Page seven contained op_301 through op_350.

The C# client measured another quantity, the size of the reserialized list results. The file timings.csv records each pass, including the first pass after connection and a repeat on that connection. Each pass included listing through the last page, finding the operation, invoking it and extracting declarations. The timer omitted process launch, connection, server catalog construction, printing and deliberate failures. Both signatures matched in all sixteen passes.

| Route | Pages | List result bytes | Calls after listing | First pass in ms | Repeat in ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| 500 tools | 10 | 233,599 | 1 | 116.8–130.1 | 32.5–38.8 |
| Two tools | 1 | 1,161 | 2 | 88.7–95.5 | 2.6–3.1 |

Inspector displayed Tools (500) and ten list requests in the full route. A taller viewport was required to see every message row at once. Calling op_317 returned the expected declarations. In query mode Inspector displayed Tools (2), one list request and two calls for the successful sequence. The revision field had an accessible textbox role. Revision 0 returned Search again. The unknown and restricted IDs both returned Operation unavailable. Restoring op_317 at revision 1 returned both declarations again.

## Host limits

Postman CLI 1.97.2 ran 16 commands per shell against the local child with disposable settings. The files readC-cli.csv and readD-cli.csv give the commands, statuses and results. The 16 outcomes matched across shells. An attempt to call the newly added name in a separate process yielded tool_not_found. The separate attempt to remove the missing name yielded an unsuccessful tool result. Both exited 1. Neither reused the edited catalog.

Claude Code 2.1.346 local help exposed --mcp-config. The tagged changelog documented alwaysLoad and host deferral. No model session, context report, model-visible tool set, billed units or host latency was observed. No inference about those quantities follows from the list sizes. Postman Web with Desktop Agent needs a live check, including the child environment setting and connection lifetime. Native Windows Command Prompt, PowerShell 7 and Git Bash each need a separate run. Windows Terminal, Windows Inspector and the two IDE debugging paths were outside this Linux check.
