# Five chapters for editorial review

14 December 2026 · Assembly Inspector · `course/textbook-review`

[Download the reading copy](reading-copy.zip), extract the whole archive into a new directory and open **index.html**. The first five chapters and three separate remedies are available. The comparison project belongs at the end of Chapter 5. Readers begin in empty folders with just the distributed Atlas.dll and AssemblyMetadata.cs.

**Verdict.** The independent reviewer recommends human editorial review. The technical gate and all 26 passage checks passed on the reviewed inventory. Native Windows verification remains open. Work stops here for the owner’s assessment.

## Scope and provenance

The [baseline](baseline.md) records the initial checkout discrepancy, the verified [starting revision](https://github.com/aleksi-lukkarinen/csharp-mcp-tutorial/commit/7af15043a64240d18b7241d37ba40de27c25fecb) and the negative controls. The first increment was pushed and its remote tip verified at [365acf69f7286120719dd96c961e0168ae06e1dd](https://github.com/aleksi-lukkarinen/csharp-mcp-tutorial/commit/365acf69f7286120719dd96c961e0168ae06e1dd) before integrating the practical lesson. See the [foundation reading](foundations.md) and [host checks](host-sources.md). The second increment is the commit containing this report and the exact ZIP. To identify it in the branch history, run `git log -1 --format=%H -- review/opening-01/reading-copy.zip`. No publication or later chapter work is included.

A single primary instructor and continuity editor was assigned GPT-6.3 Astra with xhigh effort. The updated personal tutorial guidance was available privately. Separate agents reviewed host sources, the first four chapters and the assembled opening. The integration checks below were independent of the instructional decision. No student took part.

The durable directory is `review/opening-01`. The final build name was `opening-04`. After each repair the publisher built a new candidate. The earlier reading led to edits in Chapters 1 and 5 and distinct return links for remedies. All rendered listings and both inputs were byte-identical across the last editorial revisions. The independent reviewer revisited the revised extraction and checked the destinations. The [passage record](editorial.json) identifies the precise inventory and separates observed results from expectations.

| Deliverable | SHA-256 |
|---|---|
| Reading ZIP, before and after the durable copy | `3a0d4551d1257bfb31d1653e6f7c07dd581ec1aa00b5b74122655be540df3c8c` |
| Extracted inventory.json | `79390dee0b1320fca6c52473fa93e8d414cbefabb7f0160d0c341b8d7ccee9d6` |
| atlas-stdio-v1.zip inside the reading copy | `8c20fee8eb8708c20d861f5f940eddf9cde962ae8dcd2c34e709be4c49d110c3` |

## What a reader could establish

The independent first pass used visible pages and only the two supplied files in one fresh Linux Bash workspace. The reader used the downloaded helper, made the edits in order, built at each of the four stops and passed the single test. Changing the fragment to `readasync` still found both overloads. Changing it to `Reader` found one type. A repeat through the local stage independently confirmed both observations. A successful search says nothing about cancellation behavior or the assembly selected by another project.

The review exposed a risk of copying the wrong parent directory, an easily missed readiness check, a narrow table with columns off screen, two identical remedy link labels and a jump from VS Code’s file view to its project view. The fixes give the exact folder check, a short route to local readiness, keyboard and touch directions, section-specific links and the C# Dev Kit view selector. The lesson now distinguishes a signature printed in the terminal from a declaring type inspected in the debugger. The two theory chapters remain read-only.

## Reproduction and outcomes

Debian 13 x64 with Python 3.12.14, .NET SDK 10.0.405, C# 14, .NET 10.0.16, Node 26.15.0, npm 11.21.3 and Chromium 156.0.8078.79. The project selects MSTest.Sdk 4.5.3 with Microsoft.Testing.Platform 2.5.3 resolved. [Resolved libraries](dependencies.json) agreed between the two independent shell builds and the extracted comparison project. The server directly references ModelContextProtocol.Core 2.4.1, Serilog 4.4.2 and Serilog.Sinks.Console 6.1.2. Core is the only direct MCP SDK package.

The commands below start at repository root. In this table `C` stands for `artifacts/opening-04` and `X` for `artifacts/opening-04-extract`. Build names and evidence destinations must be unused. The schema input is the [tagged official file](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/2026-07-28/schema/2026-07-28/schema.json) with the digest in the baseline. The table distinguishes rejected controls and blocked environments from passes.

| Command | Exit | Observation |
|---|---:|---|
| `python -m unittest edition.tests -v` | 0 | 17 tests, including wrong IDs, stdout contamination, false admission and test summary checks. The simulated peer only tests the verifier. |
| `python -m edition.build --mode review --name opening-04` | 0 | Isolated fixture build, zero warnings or errors. Nine HTML files. |
| `python -m zipfile -t C/reading-copy.zip`, `python -m zipfile -e C/reading-copy.zip X/site`, `cp C/reading-copy.zip X/` | 0 each | Checked the packaged bytes and extracted them independently. |
| `python -m edition.verify X` | 0 | Contents, internal destinations, remedy labels, historical mappings in the manifest, inventory, two inputs and archive agree. |
| `python -m edition.mutations X` | 0 | All eight corruptions rejected, including a changed DLL, a missing edit and an added starter. |
| `python -m edition.schema X artifacts/schema.json` | 0 | Six JSON-RPC worksheet pairs and two notifications. Twelve read-only MCP messages checked at 2026-07-28. |
| `python -m edition.browser X` | 1 | Managed Chromium blocked direct file navigation with ERR_BLOCKED_BY_ADMINISTRATOR. |
| `python -m edition.browser X --local-origin-only` | 0 | 54 layout cases, keyboard, storage and denied storage, copy payloads, Back, aliases, no scripts, A4 print streams and five real loopback downloads with matching bytes. |
| `node .agents/skills/create-programming-tutorials/scripts/check_reader_controls.mjs` | 0 | 15 controlled behavior checks. Separate contrast sampling checked 52 text/background combinations. |
| `python -m edition.replay X` | 0 | Both empty-folder routes passed through the real stdio server. |
| `python -m edition.check_archive X artifacts/schema.json --evidence X/messages` | 0 | Fresh comparison extraction built with zero warnings, one test passed. Missing root returned 2, empty stdout and the expected diagnostic. Validated twelve live frames and advertised schemas. |
| `python -m edition.replay X --windows-shells` | 1 | Native Windows guard rejected this Linux host. |
| `python -m edition.build --mode review --name opening-04-repeat`, then `cmp C/reading-copy.zip artifacts/opening-04-repeat/reading-copy.zip` | 0 each | Byte-identical independent rebuild. |
| `python -m edition.review C C/editorial.json --template` and then the same command without `--template` on the empty record | 0, 1 | The blank review was correctly refused. |
| `python -m edition.review C C/editorial.json` after the independent review | 0 | All 26 passage decisions bound to the inventory. Both fresh reconstructions repeated, including the test and live child. Human assessment pending. |

## Practical evidence

Both automatic routes began with empty directories whose names contained spaces. The scripts use the listing text for commands and edits, then compare the result with the completed listings. The copied C# helper includes the final LF and matches the download exactly. Both builds used the same fixture bytes. The browser check examined the Copy payload and clicked the five downloads. The independent manual attempt covered the downloaded helper.

[Separate shell runs](shell-runs.csv) record 17 commands per workspace, one through GNU Bash 5.2.37 with the copied helper and one through PowerShell 7.7.1 Core with the download. Both ran on Linux. For those checks the rendered steps used `bash --noprofile --norc -c` or `pwsh -NoProfile -NonInteractive -Command` with a fresh process for each line. Native command status was propagated to the checker. Only the Linux launchers were available. `sha256sum` and `Get-FileHash -Algorithm SHA256` agreed on both files. Each route generated the same source as [atlas-stdio-v1](../../edition/checkpoints/atlas-stdio-v1), including the solution, projects and test. The checkpoint was captured from a successful earlier reconstruction. No checkpoint source was used to make the reader builds.

The default local process wrote two method signatures to stderr, exited 0 and left stdout empty. With `NoSuchMember` it wrote only `Matches: 0` and exited 0. The portable PDB sequence points were inspected using PowerShell and System.Reflection.Metadata. The local Program.cs had visible points on lines 4–7, the final SearchTools.cs on lines 15–20 and AccessTests.cs on lines 12–14. They cover the proposed search, handler, return and test stops. Actual debugger stops, variable displays and step behavior still require the editors.

The focused MSTest exercises the decision with byte 42 and no filesystem access. The process test separately puts identical DLL bytes under both fixtures and outside, then runs the reader-built executable once for all six requests. [The recorded requests and replies](protocol.json) come from the separate comparison archive run. The same peer assertions ran against the reader builds. Each request carries **MCP 2026-07-28**. Local C# runs before registration involve no MCP traffic.

| Request | Observation |
|---|---|
| 1 · server/discover | Advertised 2026-07-28 and tools. |
| 2 · tools/list | One search_api tool with required string fields path and nameContains and an output schema requiring declarations. |
| 3 · tools/call, fixtures/Atlas.dll and ReadAsync | Two Atlas.Reader.ReadAsync signatures. One takes a string and one also takes a cancellation token. |
| 4 · same file and NoSuchMember | Success with an empty array. |
| 5 · outside/Atlas.dll and ReadAsync | Recognized tool, isError true, policy explanation, no match count. The other file exists. |
| 6 · original call | Same two records in the same child. Closing stdin led to clean exit 0. |

On all three successful calls, parsing the text content yielded the same object as structuredContent. The diagnostics were a PID line, four invocation starts and the count sequence 2, 0, 2. Only protocol frames appeared on stdout. The single permitted logical name selects a read-only stream over trusted bytes read at startup. General filesystem authorization is outside this sample.

### Inspector Web

In each reconstructed shell workspace a process supervisor ran the following Linux launcher. The Windows spelling in the book is `npx.cmd`. Automatic browser opening was disabled. The checker opened the ephemeral local session in Chromium without preserving the address. It disconnected and stopped the supervised launcher after each run. Both UI checks exited 0.

```text
npx --yes --package=@modelcontextprotocol/inspector@2.19.0 mcp-inspector --web --protocol-era modern -- dotnet Server/bin/Debug/net10.0/Server.dll --root fixtures
```

Connected the STDIO entry and checked the displayed revision 2026-07-28. The default ad hoc protocol era would have been legacy. In Protocol → Messages, Replay produced a second tools/list. Expanding the row exposed the schemas. The PID in Console → Server Console was unchanged and there was no search diagnostic. Tools → search_api → Execute Tool then gave the positive, empty, refused and restored cases above. Both representations of the successful results were visible. Tool Error included the logical-path restriction. Four call entries, the same PID and the diagnostic counts survived the refusal. These are live Linux Inspector observations by the technical checker.

## What remains open

- **Native Windows.** The [verification matrix](windows.csv) leaves 77 entries per shell pending, including conditional and deferred checks. Record Windows Terminal About separately. Exercise absent, compatible, incomplete or outdated and managed installations. Check three actual profiles, application lookup, paths with spaces, independent workspaces, input digests, status syntax, both local searches, package installation and Inspector launch, controls and disconnect in each. The native replay command also needs both helper routes in all three shells. No Linux observations were credited to those rows.
- **Visual Studio 2026 and VS Code.** Verify installation and extension profiles, local F5 launch and working directory, F9 and F10, changed name and recovery, attachment to Inspector’s PID, listing without stopping, both handler stops, refusal before return, log views, detach and test discovery, run and debug. Repeat the changed case across editors. Check Visual Studio in CmdLab and VS Code in PwshLab and BashLab as assigned. Current Visual Studio Chat and VS Code Agents labels and registration cleanup need their own checks.
- **Additional hosts and identity.** Browser sign-in, enterprise authorization, optional entitlements, Copilot and Claude host registration, Postman Web with Desktop Agent, Cloud Agent restriction and the accepted single-field format require the real products. No account data was collected. The Desktop App 12.38.6 issue remains a reported observation, with no inference about newer releases.
- **Reading and links.** Physical touch, direct file navigation, actual printed output and human accessibility and comprehension checks remain open. The final set has 87 distinct HTTPS links. All 23 GitHub destinations returned 200 directly or after one redirect. Three NuGet package pages returned 404 to HEAD and 200 to GET. The environment proxy blocked direct checks for 60 other destinations, including after a retry. The GitHub connector separately confirmed source files for ten VS Code documentation paths, eight .NET paths and eight tagged MCP paths. Confirm the live rendered destinations and anchors on an unrestricted authorized network. No production site was deployed.
