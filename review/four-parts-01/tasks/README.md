# Chapter 20 · Durable Tasks

## Scope and reproducibility

This independent Linux lab check used .NET SDK 10.0.405, .NET runtime 10.0.16, ModelContextProtocol.Extensions.Tasks 2.4.1 and Microsoft.Data.Sqlite 10.0.16. The protocol and Tasks schema revision was 2026-07-28. The separate wire check used Python 3.12.14 and jsonschema 4.26.0.

A fresh workspace began at the previous chapter's packaged state, including the Atlas fixtures. The lesson was rendered through the edition's listing renderer and replayed in order. All 34 source edits succeeded, comprising eight files created and 26 appends. All five builds reported zero warnings and zero errors. All ten scripted trials passed. The final reconstructed source matched the expected course state. `replay.json` records each of these 15 commands, with a matching output fragment and the observed exit code. The debug entry point also returned successfully when supplied with Enter in a separate run.

The MCP client disconnected after saving its handle. A separate worker was released after the disconnection, saved its first target and paused for input. A new peer recovered the question. Accepting it allowed the second target to start. A controlled worker exit with code 17 interrupted a transaction before commit. The supervising process verified the exit code and the task's working state. A fresh worker completed exactly two target reports. The observations retained the missing package-version evidence. Other trials checked the in-memory limitation, replay of the same intent, rejection of a changed target, simulated owner and lifetime checks, early and late cancellation, a worker fault and a tool-level error.

## Repeat the independent wire check

1. Use a disposable copy of the complete Chapter 20 workspace, with the original training fixtures, and build `TasksLab/TasksLab.csproj` in Debug mode. The test starts only that local executable and creates additional task records inside the copy. Never point it at a shared database.
2. Use Python with the `jsonschema` package. Place `verify_tasks.py` and an unmodified copy of the [extension schema](https://github.com/modelcontextprotocol/ext-tasks/blob/main/schema/2026-07-28/schema.json) named `schema.json` in that workspace's root. The script checks the canonical JSON digest before starting a process.
3. From that directory run `python verify_tasks.py schema.json`. This is a maintainer test. Its successful final line reads `PASS 24 validated Tasks requests and results`.

Each request used a fresh stdio peer. The script verified discovery of the Tasks extension, the named tool, a plain complete reply without the capability and a task handle with the capability. It validated three creation results, twelve management requests and nine successful management replies against the schema's Draft 2020-12 definitions. The three refusals were checked separately by error code. Missing Tasks support returned −32021. The other profile and an expired task each returned −32602.

The responses covered working, input_required, completed, cancelled and failed. The script checked the form request, sent an acceptance through tasks/update, retrieved both reports, and confirmed that cancelling after completion left the response unchanged. A second task was cancelled first and a third failed on an injected fault.

## Limits

The account profiles, clock offset, tool input change and internal worker fault are controlled test cases. The lab tests recovery after process exit on a local SQLite database. Production authentication, worker scheduling, hardware power loss and concurrent multi-machine use remain outside this check. There was no live inference service. Native Windows Command Prompt, PowerShell 7, Git Bash, the IDE debugger attachments and managed desktop policy still require separate observations.
