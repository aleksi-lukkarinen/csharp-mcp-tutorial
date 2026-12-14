# Opening review baseline · 14 December 2026

The clean task checkout initially pointed to `work` at `e515c91`. Reported before edits, fetched only the requested remote branch and switched directly to its verified tip. All work starts at [7af1504](https://github.com/aleksi-lukkarinen/csharp-mcp-tutorial/commit/7af15043a64240d18b7241d37ba40de27c25fecb) on `course/textbook-review`. The branch tracks AGENTS.md, edition/START.md (blob aaae82fb6a655083140c42b9e90547498b0945f3), PLAN, WORK, REVIEW and five partial manuscripts. No pilot workspace or publishing workflow was used.

The private tutorial guidance was available. The tracked edition instructions govern scope. The assigned author and continuity editor used the selectable GPT-6.3 Astra setting with xhigh effort. Technical checks, host source checks and independent first reading are separate roles. No human learning data were collected.

## Before editing

Debian 13 x64, Python 3.12.14, lxml 6.1.1, Pygments 2.21.0, jsonschema 4.26.0, Playwright 1.62.0, Chromium 156.0.8078.79. Both `dotnet --list-sdks` and `dotnet --version` exited 0. Installed 10.0.405 and 11.0.101, selected 10.0.405 with runtime 10.0.16. CLI caches are disposable. All paths below start at repository root.

| Command | Exit | Observation |
|---|---:|---|
| `python -m unittest edition.tests -v` | 0 | 14 tests. The peer self-test is simulated. |
| `python -m edition.build --name proof-01` | 0 | Atlas built in isolation, no warnings or errors. |
| `python -m edition.verify artifacts/proof-01` | 0 | Eight HTML files, local links, two supplied inputs and ZIP bytes agreed. |
| `python -m edition.mutations artifacts/proof-01` | 0 | Rejected all eight corruptions, including a hidden edit and an added starter. |
| `python -m edition.replay artifacts/proof-01` | 0 | Empty folders with spaces. Copy and download both built without warnings. Default search printed both overloads and NoSuchMember printed count zero on stderr. No protocol server in this draft. |
| `python -m edition.build --mode review --name reject-draft` | 1 | Expected refusal, incomplete prerequisites. |
| `python -m edition.review artifacts/proof-01 artifacts/baseline.json --template` then the same command without `--template` | 0, 1 | Expected refusal, a partial proof cannot pass. |
| `python -m edition.schema artifacts/proof-01 artifacts/schema.json` | 0 | Four frames matched the [tagged schema](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/2026-07-28/schema/2026-07-28/schema.json), SHA-256 ef70b61f99b6d2e5e3b46863822eab08dff6a45bedc7a08914e0e5b133f40203. |
| `python -m edition.browser artifacts/proof-01` | 1 | 48 layout combinations, preference, copy payload, alias and print control assertions ran before managed Chromium blocked file URL navigation with ERR_BLOCKED_BY_ADMINISTRATOR. Keep direct offline navigation pending on that host. |
| `node .agents/skills/create-programming-tutorials/scripts/check_reader_controls.mjs` | 0 | 15 controlled DOM and gesture tests. Physical touch remains separate. |

The expected positive case comes from fixtures/Atlas/Reader.cs. Both overloads take a string path, only one takes a CancellationToken, both return Task of string. The probe compares the fully qualified signatures, independently of any displayed client result.

## Version checks

- The [December release metadata](https://github.com/dotnet/core/blob/main/release-notes/10.0/releases.json) pairs SDK 10.0.405 with C# 14, runtime 10.0.16 and VS 18.11.5. The repository pins that SDK with roll-forward disabled, MSTest.Sdk 4.5.3 and Microsoft.Testing.Platform.
- Git tag listings and the NuGet flat-container version indexes agreed on [MCP 2026-07-28](https://github.com/modelcontextprotocol/modelcontextprotocol/releases/tag/2026-07-28) and [C# SDK 2.4.1](https://github.com/modelcontextprotocol/csharp-sdk/releases/tag/v2.4.1). Stable package checks also returned MSTest.Sdk 4.5.3, Serilog 4.4.2 and Serilog.Sinks.Console 6.1.2.
- GitHub latest-release redirects resolved to Windows Terminal 1.25.3131.0, PowerShell 7.7.1, Git for Windows 2.56.1.windows.2, VS Code 1.150.0 and jq 1.8.2. npm registry reads returned Copilot CLI 1.0.125 and Claude Code 2.1.346. These are source observations. No Windows GUI or account was exercised.
- [Node 26.15.0 LTS](https://nodejs.org/dist/index.json) and npm 11.21.3 ran here. The default npm cache was read-only. Repeating with an isolated writable cache succeeded. `npx --yes --package=@modelcontextprotocol/inspector@2.19.0 mcp-inspector --version` returned 2.19.0, exit 0. Web and CLI help both identify legacy as the default for ad-hoc launches. The review must check modern mode explicitly.
