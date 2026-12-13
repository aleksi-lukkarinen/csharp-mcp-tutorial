using System.Text.Json;
using ModelContextProtocol;
using ModelContextProtocol.Client;
using ModelContextProtocol.Protocol;

bool manual;
string path;
string nameContains;
IClientTransport transport;

if (args is ["--manual", var manualPath, var manualFragment])
{
    manual = true;
    path = manualPath;
    nameContains = manualFragment;
    // The human reads requests on the terminal and types replies back into it.
    transport = new StreamClientTransport(
        serverInput: Console.OpenStandardOutput(),
        serverOutput: Console.OpenStandardInput());
}
else if (args is [var serverDll, var root, var assemblyPath, var fragment])
{
    manual = false;
    path = assemblyPath;
    nameContains = fragment;
    transport = new StdioClientTransport(new StdioClientTransportOptions
    {
        Command = "dotnet",
        Arguments = [serverDll, "--root", root],
        WorkingDirectory = Environment.CurrentDirectory,
        InheritEnvironmentVariables = false,
        EnvironmentVariables = StdioClientTransportOptions.GetDefaultEnvironmentVariables(),
        StandardErrorLines = line => Console.Error.WriteLine($"Server stderr | {line}")
    });
}
else
{
    Console.Error.WriteLine("Usage: Client <server-dll> <root> <assembly-path> <nameContains>");
    Console.Error.WriteLine("       Client --manual <assembly-path> <nameContains>");
    return 2;
}

// In manual mode stdout displays outgoing frames only; keep interpretation on stderr.
TextWriter display = manual ? Console.Error : Console.Out;
TimeSpan operationTimeout = TimeSpan.FromSeconds(manual ? 60 : 30);
using var timeout = new CancellationTokenSource(operationTimeout);
CancellationToken cancellation = timeout.Token;

try
{
    var options = new McpClientOptions
    {
        ClientInfo = new Implementation { Name = "assembly-inspector-client", Version = "0.1.0" },
        ProtocolVersion = "2026-07-28"
    };
    if (manual)
    {
        // Allow time to paste the discovery reply before the default five-second probe deadline.
        options.DiscoverProbeTimeout = operationTimeout;
    }

    McpClient client = await McpClient.CreateAsync(transport, options, cancellationToken: cancellation);
    int status;
    await using (client)
    {
        Console.Error.WriteLine($"Protocol: {client.NegotiatedProtocolVersion}");
        var tools = await client.ListToolsAsync(cancellationToken: cancellation);
        display.WriteLine($"Tools: {string.Join(", ", tools.Select(tool => tool.Name))}");
        McpClientTool tool = tools.SingleOrDefault(tool => tool.Name == "search_api")
            ?? throw new McpException("The server did not advertise search_api.");

        // Pass named arguments from the advertised schema, just as in the handwritten request.
        var arguments = new Dictionary<string, object?>
        {
            ["path"] = path,
            ["nameContains"] = nameContains
        };
        CallToolResult result = await client.CallToolAsync(tool.Name, arguments, cancellationToken: cancellation);
        status = PrintResult(result, display);
    }

    if (manual)
    {
        // There is no child process exit to inspect in the manual exercise.
        return status;
    }

    // Disposing the client closes the child's stdin. Completion records the actual process exit.
    if (await client.Completion is not StdioClientCompletionDetails { ExitCode: int exitCode })
    {
        Console.Error.WriteLine("The server exit code was unavailable.");
        return 1;
    }

    Console.Error.WriteLine($"Server exit code: {exitCode}");
    return exitCode == 0 ? status : 1;
}
catch (OperationCanceledException) when (timeout.IsCancellationRequested)
{
    Console.Error.WriteLine("The MCP operation timed out.");
    return 1;
}
catch (Exception error) when (error is McpException or IOException or JsonException)
{
    Console.Error.WriteLine(error.Message);
    return 1;
}

static int PrintResult(CallToolResult result, TextWriter display)
{
    if (result.IsError == true)
    {
        foreach (TextContentBlock item in result.Content.OfType<TextContentBlock>())
        {
            Console.Error.WriteLine(item.Text);
        }

        return 1;
    }

    SearchResult data = result.StructuredContent?.Deserialize<SearchResult>(JsonSerializerOptions.Web)
        ?? throw new JsonException("The tool did not return a structured search result.");
    if (data.Declarations.Length == 0)
    {
        display.WriteLine("No declarations.");
    }

    foreach (ApiDeclaration declaration in data.Declarations)
    {
        display.WriteLine($"{declaration.DeclaringType}: {declaration.Signature}");
    }

    return 0;
}

internal sealed record SearchResult(ApiDeclaration[] Declarations);
internal sealed record ApiDeclaration(string DeclaringType, string Name, string Signature);
