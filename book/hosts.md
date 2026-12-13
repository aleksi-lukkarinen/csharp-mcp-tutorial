A correct answer from an assistant can come from the source file it just read. How can you tell whether it asked the DLL inspector? Use this companion to [Chapter 10](#ch-10) to identify a call in the host, follow it into the child and compare the result with your independent client. Return after [Chapter 14](#ch-14) to see which hosts can ask you a question during a call.

**Windows rehearsal pending for every host below.** These are documented routes and planned checks. The version numbers identify course targets. Follow the controls your build actually offers and keep missing or policy-blocked steps visible in your notes. A host without frame capture leaves the protocol revision unknown until you obtain direct evidence from that connection.

## Establish one comparison

Open PowerShell 7 in the lab root. Use the server checkpoint for the feature you are testing. Close earlier copies of the lab server before rebuilding. Confirm these three commands succeed before you configure a host.

```powershell
Set-Location C:\McpLab\assembly-inspector
dotnet build fixtures/Atlas/Atlas.csproj
dotnet build src/Server/Server.csproj
Get-Item src/Server/bin/Debug/net10.0/Server.dll, fixtures/Atlas/bin/Debug/net10.0/Atlas.dll
```

All examples use the same executable and three arguments. They use absolute paths because a host may start the process outside your solution. In PowerShell, check which runtime the host needs with `(Get-Command dotnet).Source`. If the host cannot find it, use that full executable path as the command. Escape backslashes in JSON strings. Leave the DLL under inspection out of the launch arguments. Each call chooses that file independently.

Work with one host at a time in a disposable copy of the public lab. Review existing configuration before trusting the folder. Use a fresh copy without a prior lab entry. Merge individual entries into existing files and preserve unrelated settings. Keep machine-specific paths out of shared commits. Sign in with an authorized account, complete any browser and organization consent, and return to the original client to check the selected identity. Only send public metadata to the model.

Send this same request in a new interactive session on each route.

```text
Use only the atlas MCP server's search_api tool. Set path to
C:\McpLab\assembly-inspector\fixtures\Atlas\bin\Debug\net10.0\Atlas.dll
and nameContains to ReadAsync. Show the exact declarations returned.
Do not read source files, run terminal commands or edit anything.
If you cannot call that tool, say so.
```

Before approving, check the operation and both argument values. Choose a single-call approval where available. Inspect the completed action for the two declarations from [Chapter 2](#ch-2). Ask again with only the fragment changed to `NoSuchAtlasMember`. Expect a successful empty search. For refusal, first run this in the lab terminal to create a real file outside the permitted directory.

```powershell
New-Item -ItemType Directory -Force .\host-check
Copy-Item .\fixtures\Atlas\bin\Debug\net10.0\Atlas.dll .\host-check\Atlas.dll
```

Repeat the first request with `C:\McpLab\assembly-inspector\host-check\Atlas.dll`. Expect the server to refuse inspection. If the host blocks the request before dispatch, record that decision separately. Restore the original path and repeat the positive case. A different process ID on recovery tells you that the host launched a replacement. Compare the host action with a separate [C# client](#ch-5) run. That run supplies an independent result and has its own request IDs.

## VS Code 1.150.0 on this computer

The **harness** is the runtime that carries out a session’s work. A Copilot session running here and the older harness named **Local** are distinct. Select the Copilot harness for the main exercise. Microsoft documents [native configuration](https://code.visualstudio.com/docs/agents/reference/mcp-configuration) and [the Agents window](https://code.visualstudio.com/docs/agents/run/agents-window).

1. Open the lab folder in the Editor. Save this workspace file as `.mcp.json` beside `Inspector.slnx`. Review the contents before granting workspace trust. In a trusted workspace a changed command can run without a separate trust dialog.

```json
{
  "mcpServers": {
    "atlas": {
      "type": "stdio",
      "command": "dotnet",
      "args": [
        "C:\\McpLab\\assembly-inspector\\src\\Server\\bin\\Debug\\net10.0\\Server.dll",
        "--root",
        "C:\\McpLab\\assembly-inspector\\fixtures\\Atlas\\bin\\Debug\\net10.0"
      ],
      "tools": ["search_api"]
    }
  }
}
```

2. Select **Open in Agents** in the title bar, then **New Session** and **This Computer**. Select the lab folder. For a Git checkout choose **Branch** to keep the current folder. A new worktree may lack the built DLLs. Select Copilot and check the permission level in the input toolbar. Keep interactive approval enabled.
3. Run **Chat: Open Customizations** from the Command Palette and open **MCP Servers**. Check the source of `atlas`. The user alternative **Global** → **Copilot Global** writes to the Copilot user configuration, normally `~/.copilot/mcp-config.json`. A remote session uses its own execution host. Do not duplicate the entry at user level.
4. Use the server’s **…** menu and **Start Server** if stopped. Send the comparison request and expand the tool action in the conversation. From the chat **…** menu choose **Show Agent Debug Logs** or run **Developer: Open Agent Debug Logs**. Select this session and find the call in the chronological log. Record a tool error separately from a model request failure. [Agent Debug Logs](https://code.visualstudio.com/docs/agents/agent-troubleshooting/chat-debug-view)
5. In **MCP Servers** choose **…** → **Show Output** for this same registration. Inspect the selected output channel for the child’s stderr. If the channel describes another editor-managed connection, keep that evidence separate. Select **Open in Editor** to debug. Attach to the local `dotnet` process whose command line contains the absolute Server.dll path. Repeat the call and inspect the handler arguments as in [Chapter 3](#ch-3). Continue promptly so the host can finish.
6. To reload after an edit, choose **Stop Server**, then **Start Server**. **Disable** changes availability within the selected scope. For cleanup stop the server, remove just `atlas` from its source file and check a new session. Remove the empty file only if you created it for this exercise. [Management and removal](https://code.visualstudio.com/docs/agents/run/manage-mcp-servers)

For a separate compatibility comparison, an existing editor-managed **Local** session uses `.vscode/mcp.json` with the `servers` example in the next section. Use **MCP: Browse Resources** to open a [Chapter 12](#ch-12) resource. Where supported, choose **Add Context** → **MCP Resources** to attach it. Type `/mcp.atlas.` and select the prompt from the suggestions, then supply the [Chapter 13](#ch-13) arguments. Native Copilot sessions do not expose that prompt picker. An MCP App can read a resource without populating the editor’s resource browser. [Microsoft’s capability table and Local appendix](https://code.visualstudio.com/api/extension-guides/ai/mcp)

## Visual Studio 2026 Stable 18.13.0

Open `Inspector.slnx` in a clean lab copy. Microsoft’s [Visual Studio setup example](https://github.com/microsoft/azure-devops-mcp/blob/389e9756ecd3eecfe5fc6e2b2ae27b72aa8a2b54/docs/GETTINGSTARTED.md#visual-studio) uses a solution-level `.mcp.json` with a different outer property. Save this file beside the solution. A [profile-level registration](https://github.com/github/github-mcp-server/blob/4a307cb0dcac677c66d1df04b346a3745bcceefb/docs/installation-guides/install-other-copilot-ides.md#visual-studio) in `%USERPROFILE%` can also affect other solutions. Leave the profile unchanged.

```json
{
  "servers": {
    "atlas": {
      "type": "stdio",
      "command": "dotnet",
      "args": [
        "C:\\McpLab\\assembly-inspector\\src\\Server\\bin\\Debug\\net10.0\\Server.dll",
        "--root",
        "C:\\McpLab\\assembly-inspector\\fixtures\\Atlas\\bin\\Debug\\net10.0"
      ]
    }
  }
}
```

1. Open Copilot Chat and use the new experience if offered. Record the experience and account. Select **Agent** where a mode selector is available. Open the tool picker, find `atlas` and enable `search_api`. If the entry is absent, reopen the solution and check for policy warnings and duplicate profile entries.
2. Run the comparison. Inspect the tool interaction for the inputs and result. Open **View** → **Output** and inspect the available sources for this server’s diagnostics. Record the actual source name or that stderr was hidden. A general Copilot log can describe a request even when it omits the child’s diagnostics.
3. Use **Debug** → **Attach to Process** to attach to the identified server child. Set the same handler breakpoint and repeat the call. Compare the values before continuing. Check that the tool interaction completes. For a negative control deselect the tool, start a new conversation and ask again. An answer without a corresponding invocation cannot establish what this DLL declares.
4. Remove the lab entry from the solution file and reopen the solution. Check the picker again. If the name persists, locate the source before changing any user configuration. Check your build against the [Visual Studio release notes](https://learn.microsoft.com/en-us/visualstudio/releases/2026/release-notes) before attributing a missing control to a server defect.

## GitHub Copilot CLI 1.0.125 and app 1.6.2

The [CLI setup guide](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-mcp-servers) and [app customization guide](https://docs.github.com/en/copilot/how-tos/github-copilot-app/customize-github-copilot-app) describe shared registrations. One registration gives you two independent calls to check.

1. In PowerShell from the lab root, run `copilot --version` and `copilot mcp list`. Check for a collision with a previous `atlas` entry. Inside a Git repository, configuration nearer the working folder can shadow user settings. Check for `.mcp.json` and `.github/mcp.json` up to the repository root. The following command adds a **user** entry, normally in `~/.copilot/mcp-config.json`. The two dashes separate the Copilot options from the child command.

```powershell
copilot mcp add atlas --tools search_api -- dotnet C:\McpLab\assembly-inspector\src\Server\bin\Debug\net10.0\Server.dll --root C:\McpLab\assembly-inspector\fixtures\Atlas\bin\Debug\net10.0
copilot mcp get atlas
copilot
```

2. In the interactive terminal use `/login` if needed. Run `/permissions show`, choose `/permissions default` for this exercise and use `/mcp list` to check live status. Open `/mcp` to inspect the available tools. Run the comparison, review the call in the session timeline and use `/session info` to identify the session locally. Keep session links private. [CLI reference](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference)
3. In the app, complete sign-in and use **+** beside **Sessions** → **Open local folder**. Select the lab root. Open **Customize** → **MCP** → **Installed** to look for the CLI registration. Start a session in the connected folder and choose **Interactive** below the prompt. Run the same comparison and inspect the action details that this build exposes. Record any missing fields. A verified service connector delegates configuration to GitHub. A hosted coding agent needs a fixture in its own environment. Neither route tests the local child. [App quickstart](https://docs.github.com/en/copilot/get-started/quickstart-copilot-app)
4. If the CLI shows a disconnected entry, compare the effective command with the working server, check the owning scope and restart the session. To test availability independently, finish the turn, exit the CLI and run `copilot mcp disable atlas`. Reopen the session and check the status. Restore with `copilot mcp enable atlas`. After the app comparison run `copilot mcp remove atlas` in PowerShell, check `copilot mcp list` and check a fresh app session. Removing a user entry leaves repository-defined registrations intact.

## Claude Code 2.1.346 in an interactive terminal

Choose **local** scope to limit this registration to your own use in this project. **User** scope travels across your projects. **Project** scope writes a shareable `.mcp.json` requiring review by collaborators. Check the installed command’s scope choices first. See the [Claude Code MCP guide](https://code.claude.com/docs/en/mcp), [release history](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md) and [stdio example](https://github.com/microsoft/azure-devops-mcp/blob/389e9756ecd3eecfe5fc6e2b2ae27b72aa8a2b54/docs/GETTINGSTARTED.md#claude-code).

```powershell
claude --version
claude mcp add --help
claude mcp list
```

If `atlas` is absent, register the server from the lab root. Sign in and review the folder trust question before continuing.

```powershell
claude mcp add --transport stdio --scope local atlas -- dotnet C:\McpLab\assembly-inspector\src\Server\bin\Debug\net10.0\Server.dll --root C:\McpLab\assembly-inspector\fixtures\Atlas\bin\Debug\net10.0
claude mcp get atlas
claude
```

1. Open `/mcp`, select the server and inspect its connection and tools. Keep interactive permissions and review the named tool in the approval request. Compare the rendered tool result with the model's answer. For a failed connection check the scope, runtime and absolute paths with `claude mcp get atlas` in another terminal. Reconnect from `/mcp` after the correction.
2. With the resource and prompt checkpoint running, type `@atlas:` and inspect suggestions for the URI you read in Chapter 12. Choose it and check which content reaches the turn. Type `/mcp__atlas__` and look for the Chapter 13 prompt. Follow the generated argument hints using the same investigation and member. Compare the returned messages in the diagnostic client before attributing any generated explanation to the server. If no suggestions appear, check the client’s lists and the host’s live connection separately.
3. For [Chapter 22](#ch-22), record the provider, model and `/context` before naming any operation. In a separate PowerShell window set `$env:ENABLE_TOOL_SEARCH = 'true'`, start a fresh `claude` session and repeat the same task. Look for an actual ToolSearch step and inspect `/context` again. Repeat in a fresh window with `'false'`. Close the test windows afterward. Preserve any policy override or unsupported model result. A short context summary can aggregate many tools under a single server row. [Tool search](https://code.claude.com/docs/en/mcp#scale-with-mcp-tool-search)
4. At the end, exit the terminal client, run `claude mcp remove --scope local atlas` in the same folder and check `claude mcp list`. Recheck scope if the name remains.

## Claude Desktop 19.9903.1

This route uses a manually configured local process. A packaged desktop extension can include its own runtime and installation settings. A remote connector takes a service endpoint. Avoid installing a second copy through either route. Record the Desktop version and update channel from the installed application. [Desktop installation](https://support.claude.com/en/articles/10065433-install-claude-desktop) · [Local server walkthrough](https://modelcontextprotocol.io/docs/develop/connect-local-servers)

1. In **File** → **Settings** → **Developer**, choose **Edit Config**. Check the selected file against `%APPDATA%\Claude\claude_desktop_config.json`. The example shows a complete new file. If you have other servers, merge just the `atlas` entry inside `mcpServers`.

```json
{
  "mcpServers": {
    "atlas": {
      "command": "dotnet",
      "args": [
        "C:\\McpLab\\assembly-inspector\\src\\Server\\bin\\Debug\\net10.0\\Server.dll",
        "--root",
        "C:\\McpLab\\assembly-inspector\\fixtures\\Atlas\\bin\\Debug\\net10.0"
      ]
    }
  }
}
```

2. Save, quit Desktop completely and reopen it. Start a conversation. At the lower left of the input, open **Add files, connectors, and more** → **Connectors** → **Manage connectors**. Select `atlas` and check for `search_api`. Try the shared request, review the permission choice and check the tool result.
3. If startup fails, inspect the newest `mcp*.log` files in `%APPDATA%\Claude\logs` locally. Compare the time and server name with the failed launch. Check JSON escaping and the path to `dotnet`, quit and restart after correcting the entry, and retry discovery and invocation. [MCP debugging guide](https://modelcontextprotocol.io/docs/tools/debugging)
4. With the later server, inspect any resource and prompt controls offered for this connector. Compare the resource URI and prompt messages with the diagnostic client if these controls exist. A missing picker leaves the Desktop route unverified. For cleanup remove only the lab entry, save, quit and restart, and confirm the connector no longer lists its tools.

## When the tool needs your answer

Return to the four interactive routes in Chapter 14. Use the same public fixture, exact argument pair and fresh session in each IDE and each CLI. In VS Code add `"resolve_overload"` to the `tools` array and stop and start the server. In Visual Studio enable it in the picker. For Copilot CLI use `/mcp edit atlas` on the user registration to include the new tool, then verify availability. In Claude Code reconnect to the rebuilt server and inspect `/mcp`. Keep automatic response hooks out of the comparison.

Request `resolve_overload` in place of `search_api`. Approve a call when asked, then wait for the required selection field. Choose the declaration with `CancellationToken` and confirm. Expect one completed inspection. In fresh sessions try declining and canceling separately. Where the UI combines these actions, check the actual response if available and use the reference client to exercise both outcomes. A chat question alone gives no evidence that the protocol returned `input_required`.

[VS Code documents](https://code.visualstudio.com/api/extension-guides/ai/mcp#elicitation) form and URL requests during an active Copilot turn, cancellation in Autopilot and decline outside a turn. Compare modes only where policy permits. Keep [Copilot CLI](https://github.com/github/copilot-cli/blob/main/changelog.md) interactive and confirm the highlighted enum choice with Enter. For the controlled URL case first check the advertised capability. A [closed CLI report](https://github.com/github/copilot-cli/issues/4834) cannot establish successful continuation on this machine. In [Claude Code](https://code.claude.com/docs/en/mcp#respond-to-mcp-elicitation-requests) confirm the browser action separately from accepting a form. Record whether the operation resumed, keeping continuation data private.

For each route keep the product build, execution location, harness, permission mode, available tools, action, displayed arguments, returned evidence and child PID where observable. Record protocol revision, capabilities, original and retry IDs only from corresponding frames. Keep credentials, private paths, session links and authorization URLs out of shared captures. You can now distinguish a host’s presentation from the server’s result and identify exactly which observations still require a diagnostic client.
