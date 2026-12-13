<a id="sdk-selection"></a>

## The CLI cannot select 10.0.405

From the lab root run `dotnet --list-sdks` and `dotnet --info`. If 10.0.405 is installed but absent from the list, check the executable resolved by the current shell using `where dotnet` in Command Prompt, `Get-Command dotnet` in PowerShell or `command -v dotnet` in Bash. An editor’s integrated terminal may use a different installation. Install or select the correct architecture and SDK, reopen the shell and run `dotnet --version` from the directory with `global.json`. Check for `10.0.405` before rebuilding the fixture. [Return to Chapter 2](#ch-2) · [.NET 10 downloads](https://dotnet.microsoft.com/en-us/download/dotnet/10.0)

<a id="npm-script"></a>

## PowerShell blocks the npm script launcher

On a Windows system with a script execution policy, PowerShell can resolve `npm.ps1` or `npx.ps1` and report that script execution is disabled. From PowerShell try the corresponding `npm.cmd --version` or `npx.cmd --yes @modelcontextprotocol/inspector@2.19.0 --help` if the installation supplies those launchers. Another route is to use Command Prompt under the workstation’s normal policy. A working launch prints the expected version or usage. [Return to Chapter 2](#ch-2)

<a id="inspector-fetch"></a>

## Inspector cannot obtain its package

If npx reports a registry connection error before Inspector starts, verify that Node and npm resolve in that terminal. Use `npm config get registry` to identify the registry configured for that shell and check the organization’s supported npm access. Once the package fetch is available, repeat the explicitly versioned command in Chapter 2 and verify that Inspector shows its usage. A successful local DLL build and a successful npm registry fetch check different dependencies. [Return to Chapter 2](#ch-2) · [Return to the first Inspector call](#ch-3)

<a id="stdio-waits"></a>

## The foreground server appears to do nothing

After the Chapter 4 launch command, the server waits for one UTF-8 JSON object and its terminating newline on standard input. Submit the discovery line with Enter and look for the reply with `id: 1`. If your shell printed a new prompt before you submitted anything, inspect the server’s diagnostic output and check the DLL path and configured root from the lab root. [Return to Chapter 4](#ch-4)

<a id="stdout-diagnostics"></a>

## Replies are mixed with diagnostic text

Every child stdout line on the stdio transport must be a protocol message. Check the child `Program.cs` and move any diagnostic output to standard error. Rebuild and replay the discovery request with stdout and stderr captured separately. Parse the reply file as newline-delimited JSON and inspect `server.err` independently. For a tool call, a text content block is part of the JSON result and stays on the protocol channel. [Return to Chapter 3](#ch-3) · [Return to Chapter 4](#ch-4) · [Stdio transport](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/stdio)

<a id="postman-agent"></a>

## Postman cannot start a local stdio process

In Postman Web, confirm that you selected the connected Desktop Agent and that it is running on the same machine as the fixture. A cloud agent does not have the workstation’s local fixture or dotnet executable. Check the exact paths by running the same command in the workstation terminal. After a successful local launch, reconnect via the Web request and verify that the Tools catalog contains `search_api`. [Return to Chapter 5](#ch-5) · [Desktop Agent downloads](https://www.postman.com/downloads/postman-agent/)

<a id="postman-target"></a>

## The CLI cannot find a target

If `postman mcp` reports a missing target, give it the full stdio launch command after `--command` and enable `--allow-stdio`. Execute the printed no-spaces example from the lab root. If the working directory contains spaces, enter it first and use relative DLL and root arguments without spaces. CLI 1.97.2 refused a spaced launch argument even when given as a separate value after `--` in the Linux replay. First verify `tools list` returns the expected catalog, then run the call. [Return to Chapter 5](#ch-5) · [Postman CLI MCP](https://learning.postman.com/docs/postman-cli/postman-cli-mcp)
