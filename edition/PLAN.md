# Assembly Inspector textbook

The current assignment is a complete, unpublished review edition. The owner extended the opening assignment through the full course and approved the revised four-part structure. Keep the earlier review copies, the historical pilot and the published edition intact. Stop at human editorial review.

## Reading order

The front matter comprises the preface, intended audience, reading guide, standalone Prerequisites and companion materials. Prerequisites carries no chapter number. The course then follows one question about Atlas.

| Part | Chapters | What changes for the reader |
| --- | --- | --- |
| I · From a Question to a Working MCP Application | 1–7 | Trace the actors and evidence, then build and operate both sides of one exchange. |
| II · Building a Dependable Inspection Tool | 8–12 | Admit the right file, observe progress, cancel, trace and diagnose incomplete work. |
| III · Turning an Investigation into a Repeatable Operation | 13–20 | Retain and compare reports, resolve questions, automate a decision and recover interrupted work. |
| IV · Integrating MCP Applications Safely | 21–27 | Connect other applications, account for the authority of each participant and check what actually ran. |

Keep Code Mode as an optional capstone. Keep troubleshooting entries independently addressable. See manifest.json for the ordered file IDs. Source-stage numbers remain stable for recovery and can differ from chapter numbers.

## WHO THE BOOK SERVES

Write one substantial, continuous programming textbook for an international team. A reader may be experienced in testing, user interfaces, backend work or customer support, and may be encountering MCP, JSON, terminals, debuggers or coding assistants for the first time. Professional seniority, education and job title tell you very little about familiarity with a particular tool. Do not assign beginner and advanced routes by role. Do not assume a reader can compile and debug a C# program, read a JSON object or navigate a shell. Provide a short, worked foundation wherever the next activity needs one. Readers who already know an operation can skip that foundation by checking a concrete result.

Use precise, idiomatic English. Introduce terms before relying on them. Name the actor performing each action. Explain the problem, develop the mechanism, make one change, predict behavior, observe it and interpret the outcome. Use connected prose to make the reasoning visible. Do not substitute a complete file, link to a manual, screenshot, checklist or passing test for an explanation. Show the code that matters in short, numbered, highlighted, commented extracts taken from verified source. State the exact file and edit location. Keep complete source available for comparison and recovery.

## IMPLEMENTATION AND REVIEW RULES FOR EVERY CHAPTER

Use .NET 10 and C# 14. Reference only ModelContextProtocol.Core from the MCP SDK directly in the main C# server and client. Keep the optional Tasks extension and SQLite dependencies in TasksLab. Construct dependencies explicitly. Add Serilog diagnostics on standard error. Use MSTest 4 and Microsoft.Testing.Platform. Revalidate exact stable versions, protocol revision, SDK APIs and vendor workflows before release. This review targets the stable MCP revision 2026-07-28 and pins the C# SDK to 2.4.1 throughout the exercises. The version check also found SDK 2.5.0 on NuGet. Keep the tested dependency set together when reproducing this review. Exclude deprecated features from the implementations. In particular, configured --root directories and standard error logs are application features. Keep the optional extension and HTTP comparisons separate from the core stdio dependencies.

The remaining chapters are a continuous course of development. Teach each new capability in the server and in the evolving C# client together when both participate. Make the smallest useful edit, run it, observe it with a named tool, and explain what the observation does and does not prove. Then vary a case, debug it and add a focused automated check. The tool for observation changes when another view answers a useful question. Use the same fixtures, arguments and expected application outcomes across clients. Keep implementation, GUI, protocol and shell outputs distinct.

Both Visual Studio and VS Code are primary routes for application development, unit testing, debugging and agent use. Give each procedure enough detail to stand alone. Use the new Copilot Chat experience in Visual Studio. In VS Code use the Agents window for agent activity, and the Editor window for local code, tests and debugging when appropriate. For Postman, give the same task through Web with the Desktop Agent and through the CLI. Keep the Windows desktop launch issue confined to a self-contained remedy. Record the observed affected build without generalizing it to later versions. Do not reintroduce a Desktop App lab. Keep preparation, official-domain checks, account access, registration and removing local registrations in Prerequisites. Link to them when an exercise needs them.

Start every new concept with its motivating problem. Explain it through a complete example before expecting an independent variation. Step-by-step help can diminish for an operation already taught and practiced. It must resume for an unfamiliar concept, shell, editor window or host. Tool-specific procedures need a version, window, control, value, expected state and recovery point. If a capability is unavailable or unverified, record the limitation and show a reproducible C# route. Never describe a substitute as evidence of the original GUI. Preserve one reading path with introductions, substantive connected prose, local and global contents, summaries and explained solutions throughout. No tool-specific chapters or stylistic references.

The following entries identify the intended teaching and evidence. They are instructions to the author. Do not paste these outlines into the manuscript as chapter prose.

## FRONT MATTER — PREREQUISITES

Make this a self-contained workstation preparation guide. A reader must be able to use it by itself on a Windows machine, without reading the Introduction, downloading the course repository, knowing the application, using any later chapter or having an AI account for local work. Explain the purpose of the software before asking readers to prepare it. Provide a quick inventory for returning readers, then full instructions. Distinguish the shared essentials, alternative ways to complete an activity, and the complete collection needed to do every comparison. Allow readers to return to a named subsection when they want an additional route.

Every reader completes each command-line exercise in Command Prompt, PowerShell 7 and Git Bash, using Windows Terminal as the host. A common command can be printed once with an explicit instruction to run it in all three tabs. Where syntax differs, show all three spellings. Keep the fixture, arguments, expected results and failure cases identical. Give each shell a fresh process, session or working folder when an operation changes state. Install each workstation product once. GUI exercises remain in the named application.

Start from the desktop. First check the installed Windows Terminal, PowerShell 7 and Git for Windows versions. Install missing products, update older installations and verify all three profiles, including the built-in Command Prompt. Explain how to find an installed application and open Windows Terminal, how to select a shell profile, what a prompt is, how to find the working folder, and what to type and leave out. Cover Command Prompt, PowerShell 7 and Git Bash separately where necessary, including standalone launch. Label the shell, folder, input, sample output and machine-specific values. Explain path quoting. Use a disposable folder that the reader owns. Identify the purpose and location of controls so someone using another UI language has more to go on than an English label.

Derive the inventory from all exercises, including advanced chapters and the bonus. Include .NET, Visual Studio workloads and chat options, VS Code extensions and its Editor and Agents windows, terminal programs, shells, Git for Windows, Node.js, npm and npx, MCP Inspector, Postman Web with Desktop Agent, Postman CLI, Claude and GitHub Copilot desktop and CLI products, relevant accounts and any optional utilities such as jq. Distinguish the MCP Inspector diagnostic client from the Assembly Inspector server built in the book. Separate software the reader installs from automatically restored project packages and author-only build tools.

For each component, provide the following procedure.

1. Explain which activity needs it. Distinguish an exact version requirement, a supported minimum, the version tested for this edition and a continuously updated service. Link to a dated or versioned official source.
2. Check for an existing installation first. Show where to look, how to identify the active copy, its version, architecture or channel as applicable, and which options, credentials or capabilities matter. A command that cannot be found warrants checking the installation and the command path separately.
3. Give the relevant alternatives. If already compatible, explain whether the reader can proceed unchanged and how to obtain the latest compatible stable update if desired. If a capability is missing, add it. If too old, update using the supported method for that installation. For an exact requirement, arrange for that version to be available without disturbing other projects. If absent, install from the official source. If an employer manages it, specify what to request and what can still be done.
4. Give explicit update and installation instructions, explain whether to restart the program or open a fresh shell, and repeat the check. Show browser-based corporate sign-in where applicable, the expected return to the application, how to verify the intended account and how to recognize missing entitlement. Never ask readers to bypass policy, reveal credentials or paste access tokens into the book's examples.
5. Verify readiness independently of the course. Show how to check a version, required workload or extension, local agent connection or account access. For any deeper optional checks, supply a neutral disposable example with all instructions in this chapter. Explain what each check proves and how to clean up. Readers must be able to finish preparation without writing code, building the course project, registering a server or sending MCP requests. Reserve the first programming, debugger and protocol exercises for after the two theory chapters. Distinguish readiness from functionality that can only be verified in a later exercise. Mark untested host-specific procedures accurately.

Put every installation, update, first sign-in, extension, workload, persistent host configuration and reusable profile here. Supply templates for configuration values that will only exist after a build, and state when it is safe to activate them. Do not register a nonexistent server, enable broad permissions or require a full solution to test the workstation. Explain how to extract an archive independently where needed. Keep the optional course checkpoints on the downloads page. Remove the starter project, starter ZIP, starter link and any starter prerequisite from the new reader edition. Keep the historical commits recoverable. The first exercise uses exactly two supplied domain artifacts. Later chapters link back to exact setup steps. Activities such as compiling a newly written server, choosing the process to attach to, setting a breakpoint and sending a request belong with the behavior they teach.

## CHAPTER 1 — INTRODUCTION

Begin the actual teaching here. Explain the developer's problem, why a coding assistant might request assembly information, what MCP contributes, and the roles of the model, host, client, server and inspected file. Trace one question all the way to the evidence used to answer it. Explain what can and cannot be concluded from that evidence. Give a linked course map showing each chapter's entry capabilities, learning goals, activities, tools and resulting capabilities. Connect adjacent chapters. Keep assembly-reading internals brief.

Introduce the model context before the harness. Show a local call, a provider-hosted operation and a local MCP call in sequence. Distinguish the logical history, the request on each connection and the effective input at inference. Use documented examples and label illustrative internals. Explain the USB analogy and its limits, retrieval, memory, sandbox boundaries and the cost of carrying evidence.

## CHAPTER 2 — HOW JSON-RPC WORKS

Teach this chapter entirely through explanation and annotated, read-only examples. The reader needs no terminal, editor, live server, account or programming task. Begin with the problem of one program asking another to do something. Explain just enough JSON to read objects, property names, strings, numbers, arrays and nesting. Use a simple invented operation to trace a complete request, a matching successful response, an error response to a different request and a notification that expects no response. Explain how IDs correlate replies that arrive out of order. Distinguish a protocol error from an ordinary result. Show why JSON syntax alone cannot say what operations exist or how programs exchange bytes. Explain which features of general JSON-RPC carry over to MCP and flag differences again in the following chapter. Make it clear that examples of a generic RPC operation cannot be sent to the Assembly Inspector. Annotate outside the JSON so examples remain valid.

## CHAPTER 3 — HOW MCP WORKS

This is also theory only. Use the same developer question from Chapter 1 throughout. Explain what MCP adds, how a host uses a client to reach a server, and what the model can propose. Distinguish tools, resources and prompts through examples. Trace the server's advertised capabilities, a tool listing, the argument schema, the request to call a tool and its result. Distinguish a successful empty result, a reported tool failure and a JSON-RPC error. Show representative, complete request and reply pairs. Identify what JSON-RPC defines, what MCP defines and what our particular server's tool defines. Explain why a tool description can be returned without executing its handler.

Explain the stdio process, input, output and diagnostic streams. Distinguish a long-running process and its connection from protocol session state. Teach the stable revision verified for this edition, including per-request metadata and optional discovery by the client. Never imply that discovery is a required handshake. Distinguish the printed, expanded form of a message from one-line transmission. Briefly locate progress, cancellation, subscriptions and requests for additional input in the model. Save detailed mechanisms and exercises for the chapters that need them. Close by describing what the reader will be able to observe when the first server runs.

Keep the older initialization exchange in a Historical Note. Check the current discovery rules, request metadata and transport lifetimes against the dated standard.

## CHAPTER 4 — BUILD, CALL AND DEBUG THE FIRST SERVER

Begin the learner's practical work in an empty, writable folder. Show how to create the solution and projects, inspect the generated files, select the edition's SDK, add the references, and make each meaningful change. Explain which files are generated, which are edited and how new projects join the solution. A standard empty project template is appropriate. A completed project, START.zip or a script that silently supplies missing code is not an acceptable starting point.

Supply only these two teaching artifacts at the start of the practical work.

- Atlas.dll. Build and verify this original example assembly in the publisher’s environment. Distribute it as data to inspect, with a SHA-256 digest, the fixture license and optional source provenance on the downloads page. The reader saves it as fixtures/Atlas.dll in the new workspace. They do not build, reference, install, load for execution or run Atlas. Give the two known ReadAsync declarations as the expected result. The sample DLL is independent of the server binary the reader will build.
- AssemblyMetadata.cs. Supply the entire assembly metadata reader as one self-contained C# file, with a copy button and an identical download. Include all needed imports, records and private implementation helpers. Show exactly where to paste it into the reader-created project. Explain its public inputs, returned declarations, stream ownership, possible failures and limits in plain language. Leave metadata harvesting, PE layout, reflection and signature decoding outside the syllabus. The reader should be able to use this file without studying its internals.

The reader creates every solution, project and test, and writes all MCP-related code and configuration. Give instructions for the sample download and file placement alongside the first exercise, which creates the working folder. All software installation and workstation preparation remains exclusively in Prerequisites. Keep file access separate from metadata decoding. The reader's server opens files only under the configured roots and passes an authorized stream to the helper. Teach the policy in manageable steps. Do not offer arbitrary path arguments before the restrictions are in place. Develop a genuine, callable tool in short, understandable stages. Make each individually runnable stage explicit, and mark any temporary intermediate state that does not yet build. Call the tool in MCP Inspector immediately when it works. Observe the difference between listing the tool and invoking it. Have the reader step through the call in both Visual Studio and VS Code with equally explicit instructions.

For every important change, develop the explanation in normal prose. Establish the starting state, explain what is missing and why it matters, show the file and edit, explain the significant lines and predict what will change. Have the reader do the edit. Build, run or inspect at the first meaningful opportunity. Interpret the observation, then change one input or design choice and reason through the consequence. State how to restore the baseline. For learner-authored code, show the complete verified listing only after the learner has built it up. The one out-of-scope metadata helper is the explicit exception. Keep completed solutions and checkpoints available for optional comparison or recovery after the corresponding work.

### A required worked lesson — Calling the supplied reader

Start with ordinary C# so a reader can distinguish a local method call from the subsequent protocol exchange. Show how to add AssemblyMetadata.cs beside Program.cs in the reader’s executable project. Explain that the C# source file becomes part of the project at build time. The type is Inspection.AssemblyMetadata, and Search is a static method. No new instance, second program, project reference to Atlas or loading of Atlas for execution is involved.

Before adding MCP, show the following complete, temporary Program.cs in the console project with implicit usings enabled. Build and run it in each of the three shell workspaces. Demonstrate the IDE route as well. Launch the built program with the workspace as its working directory. Show how to check this directory and the location of fixtures/Atlas.dll in each route. For a project named Server under Server and a Debug build, the shell command from the workspace is dotnet Server/bin/Debug/net10.0/Server.dll. Adapt that path in the book if the final layout differs. Explain the statements while introducing them, then show this assembled listing.

~~~csharp
using Inspection;

// This local experiment reads only the known course sample.
using var assembly = File.OpenRead("fixtures/Atlas.dll");
var fragment = args.Length == 0 ? "ReadAsync" : args[0];
var declarations = AssemblyMetadata.Search(assembly, fragment);
Console.Error.WriteLine($"Matches: {declarations.Count}");
foreach (var declaration in declarations)
{
    Console.Error.WriteLine(declaration.Signature);
}
~~~

Explain the two appearances of using. The first makes the type name available. The second keeps the file open for the duration of this scope and disposes the stream when the scope ends. The fixed path belongs to this local, pre-MCP experiment only. ReadAsync is a case-insensitive name fragment. The search reads metadata. It never calls either ReadAsync overload. Explain the DeclaringType, Name and Signature properties of each ApiDeclaration and why a signature is printed with fully qualified type names.

Ask the reader to predict the count, set a breakpoint on the Search line, run, step over the call, expand declarations and compare the signatures. Expect the count and these two signatures on standard error.

~~~text
Matches: 2
System.Threading.Tasks.Task<System.String> ReadAsync(System.String path)
System.Threading.Tasks.Task<System.String> ReadAsync(System.String path, System.Threading.CancellationToken cancellationToken)
~~~

Explain why Console.Error writes to the diagnostic stream even on success. A zero-match search with NoSuchMember writes “Matches: 0” with no signatures. Inspect Count in the debugger to distinguish that result from a failure to open the DLL. Restore ReadAsync and remove the temporary printing loop.

Then show exactly how the data crosses the server boundary. The following excerpt belongs inside the reader-written SearchApi handler after input validation, once the authorized access policy and result type have been introduced.

~~~csharp
using var assembly = access.OpenRead(path);
var declarations = AssemblyMetadata.Search(assembly, nameContains);
return new SearchResult(declarations);
~~~

Explain where path and nameContains come from, how access was constructed from operator-configured roots, and where the reader defined SearchResult. Never substitute File.OpenRead(path) for the policy when path comes from a caller. The stream returned by the policy is the very stream inspected. Search returns materialized declarations and leaves the stream open. The caller disposes it. Step over Search again. Inspect the returned C# object, then compare the same signatures with the structured result in MCP Inspector. Explain why the handler now returns a value to the SDK and leaves protocol output to the transport. If platform access checks are substantial, use resident bytes from the trusted sample for the first demonstration, with no arbitrary file-opening capability. Introduce live path-based reads only after the policy exists. Preserve the final multi-root, per-call path contract without a permanent list of DLL names.

Return to the helper in Chapter 8 for ReadIdentity. Use the same admitted, seekable stream. Read the identity, set Position to zero before a fresh search on the stream, and compare the assembly version to the package version in Chapter 17. Explain the helper’s limits on public declarations, inherited and forwarded members, binding and the DLL actually referenced at compile time. Restrict demonstrations to trusted files. Admission under a root does not authenticate a DLL or make malformed PE input safe.

Review the sequence by asking a reader to explain four separate events. The client sends tools/call. The requested tool is search_api. Its handler SearchApi invokes AssemblyMetadata.Search. The returned declarations describe Atlas.Reader.ReadAsync. Listing the tool does not run the handler. Invoking the tool does not run ReadAsync.

## CHAPTER 5 — COMMUNICATING WITH YOUR SERVER BY HAND

Build on Chapters 2–4. The reader can now connect a request to an observable method call. In Command Prompt, PowerShell 7 and Git Bash, launch the child, type a complete discovery request, list the tools, use the returned schema to compose a call and inspect the whole reply. Supply both annotated display copies and valid single-line input. Keep input open until the expected reply arrives. Separate the shell prompt from the foreground server’s input and the server’s diagnostics from its messages.
Check understanding by changing the ID alone, then one argument, then the requested version. Ask which changes affect the search, which affect the envelope, and which prevent execution. Recover in the same process. Build a small raw-process integration test only after explaining the exchange it exercises.

## CHAPTER 6 — BUILDING YOUR FIRST C# MCP CLIENT

Begin with one successful hand-written exchange. Create a second project. Launch the same server, list tools, call search_api and read its structured result. Develop the minimal client before adding timeout management, command parsing and other diagnostic capabilities. Explain the working directory, distinct argument values, disposal and who handles process shutdown. Step through both sides in Visual Studio and VS Code.
Repeat the same call in Postman Web with Desktop Agent and in the CLI. For Web show exactly what goes in the single stdio field as a command and as a verified JSON configuration. Explain the equivalent CLI target and show where the returned declarations appear. Check that the reader can map each SDK call to the previously written request and explain why changing the public tool name affects the client.

## CHAPTER 7 — COMMUNICATING WITH YOUR CLIENT BY HAND

The reader now knows what the client should send and which signatures a real server returns. Write a small teaching transport or peer that shows actual outgoing requests and accepts hand-entered replies without mixing them with diagnostic output. Follow the emitted IDs, handle discovery when requested, and supply both a plausible reply and a fabricated overload. Supply a protocol error and a mismatched ID with a bounded wait. Use any of the three terminals and client breakpoints in both editors.
Restore the real peer and verify the original result. Ask why successful parsing of a fabricated signature proves something about the client and nothing about the DLL. Reuse this separation in tests of later features.

Demonstrate the consequences of dropping a schema constraint, including missing, null, wrong type, empty search result and outside-path cases. Restore the contract and the real peer.

## CHAPTER 8 — FINDING AND IDENTIFYING ASSEMBLIES UNDER PERMITTED ROOTS

Begin with the working single-assembly tool. Add find_assemblies and inspect_assembly. Turn one allowed directory into repeated --root arguments and distinguish candidate discovery from declaration search. Introduce AssemblyMetadata.ReadIdentity at its first live call. Apply the same file admission and result limits to every tool. Build a small interface for directory listings and admitted streams, with an in-memory implementation for tests.
Use two copies of the supplied DLL in separate allowed locations. Compare the selected path and identity, deterministic search order and refusal of a sibling directory that merely shares a prefix. Exercise both Postman routes and both IDE test runners. Keep genuine Windows junction, link, mapped path and final-handle checks separate from the fake tree. Never describe application restrictions as an OS sandbox.

## CHAPTER 9 — REPORTING PROGRESS DURING A SEARCH

A scan may outlast a normal interaction. Explain what an observer needs to know, then add a progress token, location and distinctly labelled counts. Limit protocol reports to once per two seconds. Use a controllable clock and a pause at a known item instead of requiring a large disk or sleeping. Add the client callback and inspect the notification in the C# client and Inspector where exposed.
Compare a long call, a short call and a call without progress opt-in. Match updates to the right call and reconcile the counters with the final result. Explain why a successful call may produce no intermediate update.

## CHAPTER 10 — CANCELLING ONE REQUEST AND KEEPING THE SERVER USABLE

Start from an observable pause in Chapter 9. Add cooperative cancellation to the handler and the client. Correlate a cancellation notification to the request ID. Distinguish cancellation, a timeout, end of input and child termination. Observe token handling and cleanup at breakpoints in each IDE.
Stop request A, independently verify that its work stopped, and complete request B in the same process. Test concurrent work and cancellation arriving after completion. Explain why silence alone cannot establish that the work stopped.

## CHAPTER 11 — TRACING AN ASSISTANT’S TOOL CALL

Start with a search that the reader already understands and can run without an assistant. Add detailed, redacted Serilog events on stderr. Follow one model-proposed action through approval, arguments, server handler and returned declarations. Teach local registration and trust by linking to Prerequisites. In VS Code use the Agents window, tool details, Agent Debug Logs, server Show Output and an Editor debugger. In Visual Studio use the new Copilot Chat experience, available tool details, Output and the attached debugger. Compare with the diagnostic client’s transcript.
Identify what each view actually recorded and any content masked or omitted. Introduce an accidental stdout write in a disposable copy. Use the evidence to find it, explain why an ordinary log line can corrupt the protocol and repair it. Avoid writing real private paths or full prompts into shared logs.

## CHAPTER 12 — HANDLING FAILURES AND INCOMPLETE RESULTS

Build on the known-good trace. Introduce controlled cases for no match, invalid arguments, protocol failure, refused access, a failed read, cancellation and truncation. Define how to stop on the first scan error and describe any incomplete evidence. Design the client’s exit statuses independently of the server process exit.
Repeat the same cases in Postman Web and CLI and examine one host-visible failure in Claude Code. Inject deterministic failures into the fake tree. Give a previously unseen trace and ask what the reader may conclude, how to recover and how to verify the recovery.

## CHAPTER 13 — MAKING AN INSPECTION REPORT AVAILABLE AS A RESOURCE

Begin with a result worth revisiting. Explain a resource URI, template and content type. Implement a small fixed guide and bounded, process-local report snapshots. Return a resource link from a tool and compare it with embedded content. Demonstrate text, a small binary payload and annotated content where applicable.
Use Inspector, the C# client and both Postman routes. Use a fixed resource for routes that start a new process on each command. Follow a snapshot in the same process and then restart the child. Explain why the snapshot may disappear while the fixed guide survives. Exercise missing and unauthorized resources.

Lose a receipt at a controlled boundary. Compare an ordinary retry, a repeated intention, a changed request with the same key and a deliberately new save.

## CHAPTER 14 — OFFERING PROMPTS AND ARGUMENT COMPLETION

The reader can now address a report. Create explain_api_change, obtain its messages, and complete a member argument and a resource-template argument. Separate selecting a prompt, retrieving messages and submitting them to a model. Use Inspector, the C# client, both Postman routes and suitable host prompt interfaces.
Inspect the roles, arguments and suggested values. Compare a model’s answer with a declaration in the report. Explain what the prompt contributed and where the evidence for the answer came from.

## CHAPTER 15 — ASKING THE USER TO CHOOSE AN OVERLOAD

Use the two signatures from Chapter 4. Add resolve_overload. Show capability advertisement, the input_required result, continuation, user response and retried operation. Use the C# client as the controlled reference. Run the same form in Visual Studio, VS Code, Claude Code CLI and GitHub Copilot CLI where supported. Observe a controlled URL-mode example separately.
Compare accept, decline, cancel, expiry, an incapable client and a failed continuation. Distinguish host approval to run a tool from elicitation during its operation. Log the actual host, mode, protocol version, request ID and result. Reproduce missing GUI outcomes with the reference client and label them accordingly.

## CHAPTER 16 — PAGING, CACHING AND SUBSCRIBING TO CHANGES

The reader has several reports, a live client and separate request and progress identifiers. Teach paging on its own first. Next implement cache scope and expiry. Finally add opted-in change notifications and a subscriptions/listen request. Contrast the subscription identifier with the ID and progress token of an ordinary call.
Make a controlled report update without modifying Atlas. Use two small pages, a retained revision and an updated current report. Compare subscribed and unsubscribed clients. Verify cache behavior, expiration, an invalid cursor and the lifetime of an active subscription with a controllable clock.

## CHAPTER 17 — INVESTIGATING AN API ACROSS CACHED NUGET VERSIONS

Use all the preceding operations to answer the motivating question. Add find_api_in_cached_versions. Record package version, assembly identity, target framework, selected asset, exact overload and completeness separately. Use simulated version facts for hermetic tests and author-built, redistributable DLL variants for the later integration exercise. Supply such later examples as data only, with provenance and hashes. Never modify a real NuGet cache or require historical builds. Using a real trusted local cache is optional. Do not fetch missing packages.
Run the same question through the C# client, GitHub Copilot app and CLI, Claude Desktop and Claude Code. For the controlled series, show presence in 1.0 and 1.1, an unobserved 1.2 and absence in a comparable 1.3. Add a separate case with an unavailable target asset. Require the strongest conclusion the evidence supports and an explicit account of what remains unknown.

## CHAPTER 18 — COMPLETING AND TESTING THE C# DIAGNOSTIC CLIENT

Consolidate the pieces developed with each feature into interactive and scriptable modes. Route tool calls, resource reads, prompts, completions, elicitation, progress and subscriptions through the same tested components. Use MSTest 4 and Microsoft.Testing.Platform in both IDEs and from the command line.
Organize coverage by what can fail. Exercise handler logic and the real SDK peers over in-memory streams, a malformed peer, concurrent IDs, Unicode and shutdown. Separately exercise a real stdio child, stderr pressure, process exits, timeouts and native file checks. Debug a deliberately broken contract and explain which tests would miss it. Extend the client and repeat the appropriate checks again in Chapters 19 and 24–27 and the bonus so the final download operates the final server.

## CHAPTER 19 — ADVANCED COMMAND-LINE EXAMPLES

Start from the earlier hand-written messages and complete diagnostic client. Develop equivalent scripts one step at a time for Command Prompt, PowerShell 7 and Git Bash, in the three required Windows Terminal profiles. First use the shell’s own facilities to supply input, collect stdout and stderr independently, preserve exit statuses and branch. Explain the limits of interpreting arbitrary JSON in a batch script. Then use PowerShell JSON processing, jq, Inspector CLI, Postman CLI or the diagnostic client's documented exit contract where appropriate.
Demonstrate quoting, spaces, non-ASCII names, pipes, buffering, concurrent IDs, timeout, cancellation, end-of-input and cleanup. Differentiate process exit, protocol failure and an unsuccessful investigation. Each script must report found, absent, inconclusive or failed, save an auditable transcript and make the same decision about the same evidence. Finish the scripts by revisiting the original assistant’s question.

## CHAPTER 20 — RUNNING LONG OPERATIONS WITH MCP TASKS

Use the versioned Tasks extension with the existing Atlas history reader. Compare the lifetime of a request, progress, an in-memory object, a task handle and a durable record. Show the ordinary response path. Check an input request, reconnect, worker interruption, recovery, cancellation, failure, expiry and scope. Explain who starts the worker and why a database transaction alone cannot guarantee an external effect.

## CHAPTER 21 — COMPARING HOSTS AND OPTIONAL MCP EXTENSIONS

Use the diagnostic client as the reference for a shared investigation. Compare the behavior of all named hosts and Inspector’s Web, terminal and command-line interfaces. Explain where the host, harness, model provider, product build, policy or local/remote execution changes the result. Inspect the sources of registration, permissions, advertised capabilities and visible logs.
Review the extension registry at the edition date. Separate core behavior from stable, beta and experimental extensions. Include a small MCP Apps presentation and an Events comparison where supported. Locate Tasks, Skills, Server Cards and authorization extensions without adding SDK packages to the main application. For an extension available only in an independent fixture, identify the fixture and its limits. Have readers build a capability table from observations and mark unsupported, policy-blocked and untested cases separately.

## CHAPTER 22 — COMPARING STDIO WITH STREAMABLE HTTP

Start from a known request, reply and diagnosis. Use a short isolated loopback experiment with public data and a test identity. Keep the principal application a stdio server. Compare framing, request metadata, HTTP headers, cancellation, process or connection lifetime, challenges, metadata discovery, consent and browser callback. Provide an annotated recorded trace for readers unable to use the loopback route.
Use the C# client, Inspector and both Postman routes where supported. Have the reader identify which parts of the exchange are the same and which checks belong to the transport. Keep all reusable workstation preparation in Prerequisites. When a separate peer is needed, teach construction of the minimal test peer or demonstrate it as an expressly optional external comparison.

## CHAPTER 23 — IDENTIFYING WHO CAN DO WHAT

Use the contrast in Chapter 22 to distinguish corporate sign-in to a host, the operating-system identity of the child process, the application’s path rules, and optional credentials for a separate downstream service. Explain why advertised names do not prove identity. The MCP authorization framework addresses HTTP. The stdio guidance points to the environment for credentials when needed. The local inspector itself requires none.
Launch under the same account and demonstrate a refused path. Optionally pass a synthetic credential to a fake downstream adapter. Test absent, invalid and valid values. Explain who checks each value, what the agent can learn and what a shared user account does not isolate. Never log credentials, use production accounts or add a custom bearer-token handshake to stdio.

## CHAPTER 24 — DEFINING AND UPDATING TOOLS AT RUNTIME

Return to the first explicitly registered tool, schema and handler. Use validated data descriptors and a fixed set of implementations to produce independently callable tools with public names and schemas at runtime. Separate what the client sees from how the server dispatches a call. Introduce immutable catalog revisions and change notifications.
Add one tool without recompiling. List and call it in the diagnostic client and Inspector, and compare the two Postman routes. Remove it and invoke the stale name. Test duplicates, invalid arguments, changing catalogs during paging, authorization and concurrent calls. Keep executable source, arbitrary file writes and code evaluation out of descriptors.

## CHAPTER 25 — COMPARING THREE WAYS TO DISCOVER TOOLS

Begin with a small, comprehensible catalog. Generate 500 deterministic variants only after the reader understands the first few. Hold the task and catalog constant. Compare eager tool loading, deferred loading by the Claude Code harness where supported, and two ordinary tools named search_operations and invoke_operation backed by the same catalog. Explain that in the last case the internal operations are data returned through those two tools.
Inspect actual tools/list pages and model-visible evidence separately. Use the same query and expected result, repeat in fresh sessions and distinguish cold and warm runs. Compare accuracy, calls, latency and available context or usage measurements. Include stale, unknown and unauthorized operation IDs. Explicitly mark inaccessible measurements and unavailable harness modes. No inference about token savings from a smaller wire payload alone.

## CHAPTER 26 — WORKING WITH MULTIPLE MCP SERVERS

Use two distinct providers of search_api. Compare a publisher’s reference entry with local binary metadata. Bind arguments, selected connection and permissions. Test disambiguation, a visitor, a stale grant, refresh and disconnection without fallback. Inspect what a host can reveal about a call.

## CHAPTER 27 — INVESTIGATING THE SECURITY OF MCP INTEGRATIONS

Trace authority from registration through the process boundary to a resource. Compare restricted identities, brokering, containers, virtual machines and remote services. Observe controlled claims, a changed definition, an extra suggestion and a refusal in existing approved hosts. Keep all data synthetic. Separate proposals, authorizations, dispatch, observed effects and missing evidence. Relate each scenario to the OWASP MCP Top 10. Keep unsafe actions on paper.

## OPTIONAL CAPSTONE — CODE MODE FOR AN ASSEMBLY INVESTIGATION

First explain programmatic tool use and compare the execution boundaries of the Anthropic and Cloudflare examples. Reuse the local package-history exercise. Build a deliberately small, read-only evaluator incrementally in C#, with typed inspection operations, bounded iteration, filtering and a returned evidence table. Treat the bounded language as a course design choice. It supplies no OS sandbox and does not execute general-purpose host scripts.
Run the same investigation as separate tool calls and as a composed program. Verify each operation against the same access policy. Limit time, steps and output. Preserve the audit record on cancellation or failure. Compare the evidence, visible intermediate results, actual call counts and any measured timing. Explain how to account for each result, identify partial work and show why grouping calls gives no automatic rollback. Recheck the final client against all supported application features.

## ONE UNIT PER FILE

Produce separately editable source and separately addressable HTML files for every chapter, capstone, appendix and substantial reference unit. Give each independent troubleshooting entry its own page. Keep the landing page limited to the contents, reading options and downloads. Link only titles in the table of contents. Keep descriptions plain. Share styles, navigation and reader controls. Give every unit a stable descriptive URL independent of its chapter number. Include chapter contents, previous and next links, and a return to the book contents. Retain accessible text sizing and navigation on phones and desktops.

Update the publisher, course map, cross-references, checkpoint links, offline ZIP and reconstruction tests together. Replace any Atlas project reference and configuration-dependent fixture path in the reader tests with the same distributed fixtures/Atlas.dll, embedded as a test resource when a hermetic test needs its bytes. Byte-compare the distributed fixture with the one in the tests. The release tooling can retain a separate author-only Atlas build. Remove any reader requirement for that build, an existing inspection project or missing helper files. At the reviewed revision, AssemblyMetadata.cs uses TypeNames from TypeNames.cs and AssemblyIdentity from AssemblyScanner.cs. Consolidate only the necessary types, eliminate duplicate definitions, and compile the pasted helper by itself against the documented framework. Verify that copying from the rendered listing produces the same C# contents as the download and account explicitly for line endings and encoding. Separate immutable checkpoint IDs from chapter numbers. Reconcile all remaining chapter numbers after inserting the two theory chapters. Preserve old fragment links by topic, including subsections. In particular, an old bookmark for the Introduction must still lead to the Introduction after renumbering. Provide usable navigation without JavaScript. Check titles, ordering, unique targets, downloads, browser Back, direct page entry, offline navigation and chapter printing. Fail a release check if a planned unit is missing. Identify intentional preview builds clearly.

## REVIEW BEFORE CONTINUING

Use one primary textbook author with responsibility for the whole narrative. Report only model settings that can actually be verified. Keep independent technical and educational reviews.

Review the opening from the desktop and then the whole course in order. Preserve the earlier five-unit and continuation reviews as historical evidence. Check both reader modes, every link, all diagram states, layouts with and without scripts, print, the independent comparison projects and the changed cases. The scope ends with the owner’s editorial decision.

Record every non-deprecated requirement against a named lesson, official source, concrete observation and test. State whether it is implemented, exercised through a host or maintained fixture, discussed as a comparison, unsupported in the tested configuration, or unverified. Distinguish the wire protocol, SDK behavior, host capability and the reader’s knowledge. Retain the versions, operating system, inputs, exits, traces and limits behind claims. A failure at an instructional or technical review blocks the dependent work until the defect is fixed.

Before release, review the entire reading sequence, English, terminology, code and screenshots. Reconstruct the course from its rendered edits using only the advertised artifacts. Check every separate page, download, copy action, original-topic bookmark and offline link. Ship complete source for the final client and server, optional checkpoints and verified data. Preserve the existing publication until the user authorizes the reviewed edition. A separate deletion always requires explicit approval.

## VERIFIED REFERENCE POINTS

Check these sources again when preparing the release. Publish citations beside the explanations they support. In the reviewed project, the SDK selection is exact. Do not tell readers to remove newer SDKs or assume that a newer SDK will satisfy the existing pin.

Project instructions and original plan
- <https://github.com/aleksi-lukkarinen/csharp-mcp-tutorial/blob/c0ad2443704169cc4c05e45577250f35c928e0c8/AGENTS.md>
- <https://github.com/aleksi-lukkarinen/csharp-mcp-tutorial/blob/c0ad2443704169cc4c05e45577250f35c928e0c8/course/assembly-inspector-course-plan.html>
- <https://github.com/aleksi-lukkarinen/csharp-mcp-tutorial/blob/c0ad2443704169cc4c05e45577250f35c928e0c8/global.json>
- <https://github.com/aleksi-lukkarinen/csharp-mcp-tutorial/blob/c0ad2443704169cc4c05e45577250f35c928e0c8/publishing/build.py>
- <https://github.com/aleksi-lukkarinen/csharp-mcp-tutorial/blob/c0ad2443704169cc4c05e45577250f35c928e0c8/verification/reconstruct.py>

Fixture and helper dependencies in the reviewed revision
- <https://github.com/aleksi-lukkarinen/csharp-mcp-tutorial/blob/c0ad2443704169cc4c05e45577250f35c928e0c8/fixtures/Atlas/NOTICE.md>
- <https://github.com/aleksi-lukkarinen/csharp-mcp-tutorial/blob/c0ad2443704169cc4c05e45577250f35c928e0c8/fixtures/Atlas/Reader.cs>
- <https://github.com/aleksi-lukkarinen/csharp-mcp-tutorial/tree/c0ad2443704169cc4c05e45577250f35c928e0c8/src/Inspection>
- <https://github.com/aleksi-lukkarinen/csharp-mcp-tutorial/blob/c0ad2443704169cc4c05e45577250f35c928e0c8/tests/Inspection.Tests/Inspection.Tests.csproj>

Protocol specifications and C# SDK
- <https://www.jsonrpc.org/specification>
- <https://modelcontextprotocol.io/specification/2026-07-28/basic>
- <https://modelcontextprotocol.io/specification/2026-07-28/basic/versioning>
- <https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/stdio>
- <https://modelcontextprotocol.io/specification/2026-07-28/server/tools>
- <https://github.com/modelcontextprotocol/modelcontextprotocol/releases/tag/2026-07-28>
- <https://github.com/modelcontextprotocol/csharp-sdk/releases/tag/v2.4.1>

Workstation checks
- <https://learn.microsoft.com/en-us/dotnet/core/install/how-to-detect-installed-versions>
- <https://learn.microsoft.com/en-us/dotnet/core/tools/global-json>
- <https://learn.microsoft.com/en-us/windows/terminal/install>

Further source checks for the advanced lessons and production handoff
- <https://modelcontextprotocol.io/specification/2026-07-28/changelog>
- <https://modelcontextprotocol.io/specification/2026-07-28/deprecated>
- <https://modelcontextprotocol.io/specification/2026-07-28/basic/patterns/progress>
- <https://modelcontextprotocol.io/specification/2026-07-28/client/elicitation>
- <https://modelcontextprotocol.io/specification/2026-07-28/server/resources>
- <https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization>
- <https://modelcontextprotocol.io/extensions/overview>
- <https://learn.microsoft.com/en-us/dotnet/api/system.reflection.portableexecutable.pereader?view=net-10.0>
- <https://learn.microsoft.com/en-us/nuget/consume-packages/managing-the-global-packages-and-cache-folders>
- <https://github.com/serilog/serilog>
- <https://github.com/modelcontextprotocol/inspector>
- <https://code.claude.com/docs/en/mcp>
- <https://developers.cloudflare.com/agents/model-context-protocol/guides/build-codemode-mcp-server/>
- <https://learn.chatgpt.com/docs/agent-configuration/agents-md>
- <https://learn.chatgpt.com/docs/build-skills>
