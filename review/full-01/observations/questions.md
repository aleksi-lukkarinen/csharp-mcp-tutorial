# Elicitation checks

Linux x64, .NET SDK 10.0.405, MCP Core 2.4.1 and MCP 2026-07-28. Two isolated builds of the developing solution exercised the Chapter 9 store and Chapter 16 integration. In an intermediate assembly including Chapters 10, 11, 14 and 15, the solution build succeeded with no warnings or errors. All eight tests then present passed, including the two new ticket and choice tests. The seven sources and insertions reassembled byte-for-byte from the expanded XML in a separate check.

Each trial started a fresh C# client and child from the workspace root with two trusted roots. In both GNU Bash and PowerShell 7 on Linux, all commands using the prefix `dotnet Client/bin/Debug/net10.0/Client.dll ask` returned the following results. After discovery ID 1 each initial tool call carried ID 2. All but the incapable trial retried with ID 3.

| Trial | Outcome | Exit |
| --- | --- | --- |
| accept and survey | CancellationToken signature | 0 |
| interactive with path on stdin | Single path signature | 0 |
| decline and cancel | Corresponding No selection text | 0 |
| confirm | Confirmed empty form | 0 |
| url | Cancellation, no navigation | 0 |
| expired | Choice expired | 1 |
| incapable | Protocol error -32021, missing form capability, one tool call | 2 |
| broken | Choose path or token | 1 |

A separate stdio probe validated 16 request and response pairs against the tagged official schema. It covered acceptance, refusal of replays and wrong capabilities, invalidation of the earlier of two pending questions, empty confirmation, URL cancellation and choosing the path-only signature. The survey’s requested schema accepts both 1 and 1.25 for weight. The general ElicitResult.content definition in the tag rejected the fractional value. The C# example uses 1.

An author-only observing relay in a separate Chapter 9 plus Chapter 16 test assembly recorded the actual SDK output for accepted choice, survey, confirmation and URL cancellation. The two programs were real C# SDK peers. Only the launch passed through the relay. Discovery and both calls and replies passed schema checks. Opaque state equality was checked before replacing that value with the same placeholder in the retained frames.

In both Linux shells Postman CLI 1.97.2 executed the survey at revision 2026-07-28, automatically declined, retried with ID 2 after ID 1 and returned No selection: decline and exit 0. Inspector Web and TUI comparisons came from separate live tests by the integration reviewer. The VS Code renderer comparison uses 1.150.0 source. The native workbench advertises 2025-11-25 and uses initialize. These observations leave native Windows, VS Code runtime, Visual Studio, Claude Code, Copilot and Postman Web verification open.

After the missing-capability correction, the 16-pair probe additionally checked the three wrong-mode replies against MissingRequiredClientCapabilityError. Each returned -32021 and error.data.requiredCapabilities with the needed form or URL capability. Both Linux shells passed all ten trials. A separate Inspector 2.19.0 TUI run in a 124 by 37 Linux pseudo-terminal rendered an empty Response pane for confirm. Down and Enter at Submit form returned Confirmed empty form. URL mode displayed o to open, Enter for done, d to decline and Esc to cancel. Esc directly returned No selection: cancel. No navigation was attempted.
