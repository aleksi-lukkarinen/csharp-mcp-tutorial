# Chapters 1–8 for editorial review

14 December 2026 UTC · Assembly Inspector · `course/textbook-review` · Unpublished

[Download the reading copy](reading-copy.zip), extract the whole archive to a fresh folder and open **index.html**. Start with **Prerequisites** for the managed workstation changes. The separate remedy **Windows blocks an installation or a launch** includes a sample IT request. Returning readers can continue with Chapter 6 from their completed Chapter 5 workspaces.

The [independent agent review](editorial.json) recommends human assessment. It covers 43 goals with passages, questions, observations and limits. No student took part. The [Windows checklist](windows-review.md) and [three-shell matrix](windows.csv) remain open.

## What changed

- Chapters 1 and 5 separate product detection, approved installation, elevation, execution and access to a package source. A reader can keep a working installation, use a company catalog, request IT deployment or choose an approved non-Store installer. The guide covers a missing App Installer dependency, an approval request or denial under BeyondTrust or comparable controls and the return to a standard account. A narrow PowerShell window truncated a displayed digest during review. The revised check prints the full Hash property.
- Chapter 6 starts a real server in each tab, changes one request at a time and builds the first process test after the manual exchange. Chapter 7 builds the C# client in two runnable stages, follows both processes in each debugger and repeats the investigation in Postman. The CLI examples now distinguish the JSON from the server diagnostics visible beside it.
- Chapter 8 lets the reader supply replies to actual SDK requests. The client can display an invented overload even when every ID matches. Removing the manual option reconnects the client to the real server. Both theory chapters remain read-only.

The starting point for this continuation was the clean [opening review](https://github.com/aleksi-lukkarinen/csharp-mcp-tutorial/commit/b100babd61c56a995839a5a9a6d8e5f7ecde548c) on the review branch, including [the original baseline](../opening-01/baseline.md). The [managed installation revision](https://github.com/aleksi-lukkarinen/csharp-mcp-tutorial/commit/32115e957eaae4d4799564ac2b61b12ebdeb497b) was pushed and verified before integrating the next group. This record belongs to the commit adding this ZIP. The five-chapter ZIP and its evidence remain intact.

The primary textbook author and continuity editor was assigned GPT-6.3 Astra with xhigh effort. The current personal tutorial guidance was available privately, alongside project instructions and the repository’s supporting material. A separate agent read the visible pages and reconstructed the work before receiving the review form. Technical verification was separate. The owner authorized continuation through Chapter 8 only.

## Reading copy and experiment

| File | SHA-256 |
| --- | --- |
| reading-copy.zip | `3b28fc5252a5f73851d5aea31675c8e7283b896ae7fc5a0a5f2f785b22f44ee2` |
| inventory.json in the extraction | `b08ac73d1f7ec23c41d941790dfa1c1244bc25228f0f40be90e688372fe567dd` |
| Atlas.dll | `c6e9e29a6f1d025de355c9ab5ab592d54d6e84dc11afdf4d0139ef450f4d06d1` |
| AssemblyMetadata.cs | `cfeb11fa90bb6f9dc4f1385f71f6380888694a81a2710beb22bcbc9775dbe2b4` |

The [execution table](shell-runs.csv) gives 276 observations. Each shell and helper route got an empty temporary workspace, identified here by a short label. The verifier applied the rendered edits in order with the two inputs above. It compared each chapter’s resulting sources with its project download only after running the code. Four supplemental Linux reconstructions produced identical recorded exchanges and client results after excluding the shell and route labels. The public transcripts are stored once. The repeated cases at the end of each shell’s rows used a fresh extraction of the last comparison project.

| Evidence | Observed outcome |
| --- | --- |
| [First server](protocol.json) | Local search printed both overloads or zero matches on stderr. The SDK server accepted discovery, listing, search and absence. It refused a real outside copy of Atlas and recovered in the same child. Starting without a root gave a diagnostic and exit 2. |
| [Requests](exchanges.json) | The eight replies matched the expanded examples. Number 3 and string “3” remained distinct. Unsupported revision 2099-01-01 produced −32022 without a handler start. The next valid call returned both declarations. EOF exit 0. |
| [C# client and Postman CLI](clients.json) | Each listed the tool without invoking it. Positive, empty, refused and restored cases exited 0, 0, 1 and 0. The CLI exposed the tool result and also forwarded diagnostics. The local requests used no account. |
| [Replies](exchanges.json) | Four fresh clients emitted discovery, listing and call with IDs 1, 2 and 3. Original and invented signatures both yielded two rows and exit 0. A matched −32602 exited 2. ID 9999 left 3 outstanding. With stdin open the four-second deadline triggered cancellation for 3 and exit 3. Ordinary launch restored the CancellationToken overload. |

The independent reader additionally changed only the structured declaration while retaining the original text. The client printed the changed value. Changing numeric ID 3 to string “3” caused a timeout in both workspaces. In a separate end-of-group regression both shells found two overloads for `readasync`, one type for `Reader`, no matches for `NoSuchMember` and both original signatures for `ReadAsync`.

MCP Inspector Web 2.19.0 was exercised separately on Linux with the modern protocol era and the built server. The UI showed revision 2026-07-28. Two listings displayed schemas without a handler start. The same PID served two matches, successful absence, refusal and recovery. Server Console showed the corresponding counts. The session was disconnected and the temporary launcher stopped. Its session URL is excluded.

## Reproduction and limits

Debian 13 x64, GNU Bash 5.2.37, PowerShell 7.7.1, Python 3.12.14, .NET SDK 10.0.405, .NET 10.0.16, Node 26.15.0, npm 11.21.3, Postman CLI 1.97.2 and Chromium 156.0.8078.79. Package caches were available. See [server and test libraries](dependencies.json) and the client libraries in [exchanges.json](exchanges.json). Both programs directly reference ModelContextProtocol.Core 2.4.1 as their sole MCP SDK package, with Serilog 4.4.2 and Serilog.Sinks.Console 6.1.2. MSTest.Sdk 4.5.3 selected Microsoft.Testing.Platform 2.5.3.

Follow [WORK.md](../../edition/WORK.md) from the repository root with fresh output directories. Below, C means `artifacts/communication-01`. X means a separate directory containing the identical ZIP and its independently extracted contents under `site/`. The schema is the [tagged source](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/2026-07-28/schema/2026-07-28/schema.json), SHA-256 `ef70b61f99b6d2e5e3b46863822eab08dff6a45bedc7a08914e0e5b133f40203`.

| Check | Exit | Result |
| --- | ---: | --- |
| `python -m unittest edition.tests -v` | 0 | 23 tests including controls for the checker, new stage order, framing, command validation and Windows launcher selection. |
| `python -m edition.build --mode review --name communication-01`, ZIP test and independent build | 0 | Repeated build, extraction source and saved ZIP identical. 13 pages including four remedies and contents. |
| `python -m edition.verify X` and `python -m edition.mutations X` | 0 | Links, navigation, registered aliases, downloads and inventory matched. All 12 corrupted copies rejected. |
| `python -m edition.schema X artifacts/schema.json` | 0 | JSON-RPC pairs, notifications, 12 MCP theory messages, eight raw pairs, process test input and six hand-entered replies checked. |
| `python -m edition.check_archive X artifacts/schema.json --evidence X/messages` | 0 | Four independent builds, one passing test in Chapter 5 and two in each later archive. Live frames checked. Absolute launch values and JSON agreed and worked from a different directory with spaces in the project path. |
| `python -m edition.replay X` and portable shell runs with `--postman` | 0 | Both routes directly, then each Linux shell and both routes with separate evidence directories. All five optional CLI operations also repeated in each shell after the Windows shim selection check was added. |
| `python -m edition.browser X --local-origin-only` | 0 | Eight loopback downloads, 78 layouts, keyboard, storage, Back, aliases, helper and 14 one-line clipboard payloads, print streams and script-free reading. Separate checks covered 52 contrast pairs and 15 reader-control behaviors. |
| Partial proof and blank review controls | 1 each | Both correctly refused. The proof also rejected 11 corrupted copies. |
| `python -m edition.review C C/editorial.json` | 0 | Checked the independent record, inventory and cited passages, then repeated both complete direct reconstructions. |

**Open checks.** Native replay exited 1 because the machine is Linux. The matrix leaves 130 checks per shell pending, including conditional and deferred activities. Linux results cannot close Windows rows. The [workstation review](windows-review.md) covers managed deployments, Terminal typing, debugger and editor operations, account access, Postman Web with Desktop Agent and the accepted single-field formats. The Web launch comparison checks only the process arguments.

Chromium blocked direct file navigation with `ERR_BLOCKED_BY_ADMINISTRATOR` (exit 1). The locally served run passed. Open the extracted copy on an authorized offline desktop and check physical touch, printing, assistive technology and human comprehension. Of 112 distinct external HTTPS links, 35 GitHub targets and the Node download page responded successfully. Three NuGet pages returned 404 to HEAD and 200 to GET. The network prevented live checks of the other 73 even after retry. Recheck those rendered destinations and anchors on an approved network.

This copy stops for editorial review. No Chapter 9 material, publication or merge is part of this delivery.
