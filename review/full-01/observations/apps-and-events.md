# Chapter 20 extension and interface checks

Debian Linux x64, .NET SDK 10.0.405, MCP Core 2.4.1 and MCP 2026-07-28. The Chapter 20 snapshot also included the corrected Chapter 16 capability error. The solution compiled with zero warnings and zero errors. All 20 tests then present passed, including the two new event tests. The seven Chapter 20 edits in the expanded lesson reassembled byte-for-byte. The exhibit uses the original SDK dependencies with an isolated invocation, no additional package. It uses experimental custom request registration (MCPEXP002) only in the exhibit.

## Scripted reference

The expanded lesson's six one-shot C# launches and six Inspector CLI launches passed in each of Bash and PowerShell 7 on Linux. For Linux, npx replaced npx.cmd. Each command launched a new stdio child. The default server returned both declarations for ReadAsync before and after the exhibit. The exhibit's responses were as follows.

| Trial | Outcome | Status |
| --- | --- | --- |
| count | View URI and media type, initial 0, one tool result with count 2, one occurrence carrying 2, gap False | 0 |
| gap | Initial 0, two tool results with count 2, one retained occurrence carrying 2, gap True | 0 |
| invalid | Error -32602 at the first poll | 2 |
| count again | One occurrence carrying 2, gap False | 0 |

An independent direct stdio check sent 19 requests. Sixteen successful requests and replies passed JSON Schema validation against the tagged 2026-07-28 core definitions and official [Events beta schema](https://github.com/modelcontextprotocol/ext-events/blob/537c03d0815f422ce2b347651185164d53abbd32/schema/beta/schema.json). Same-process tools/list requests with no Apps capabilities, text/plain, the correct media type and no Apps capabilities revealed the link only for the correct type. The UI read had the expected media type. Other checks covered Events discovery, empty starting positions, replaying the same cursor, no new event at the current position, the retention gap, the age filter and payload validation. Three negative cases returned -32023 for an unknown event and -32602 for an extra subscription argument or zero maxEvents.

## Inspector 2.19.0

- Web, Chromium 156.0.8078.79 on Linux, ordinary two-root server. One search call returned two signatures in each representation. Protocol showed tools/call. Console showed Matches: 2.
- Web, same browser, separate atlas-exhibit process. Connected at revision 2026-07-28. Events showed one type. After Subscribe, events/poll completed before the tool call. Selecting show_matches in Apps triggered the call and resource read. The sandboxed view showed ReadAsync matches: 2 and expanding What is counted? displayed the explanation. The Events panel showed one occurrence, a valid payload and count 2. Unsubscribed and disconnected. The retained screenshot covers only the rendered view. [MCP Apps contract](https://github.com/modelcontextprotocol/ext-apps/blob/ceb8dba531b4b381f9167b850ee30c221c806e8f/specification/2026-01-26/apps.mdx).
- TUI, Linux pseudo-terminal, 124 columns by 37 rows. The search form and result showed the tool input and both signatures. The exhibit's Events tab started with zero occurrences. After subscription and one show_matches call the result held ReadAsync matches: 2. Events displayed one occurrence with count 2. Stopping retained the subscription entry marked stopped. Exited both processes.
- CLI. Search returned two structured declarations. With tools/list --app-info the default was hasApp false. Adding --advertise-apps yielded true, ui://atlas/matches and text/html;profile=mcp-app. No browser view was rendered. An ordinary call returned text and structured count 2. Separate commands returned one event type offering poll and an empty first poll with nextPollMs 1000, no gap and no additional batch. All six commands returned 0.

Each named Windows Terminal profile still requires an independent native run. IDE debugging and managed corporate Windows policy remain unverified. These checks cover one process-local occurrence and polling, without claims for persistent history, webhooks, push or other clients.
