using System.Text.Json;
using ModelContextProtocol;
using ModelContextProtocol.Client;
using ModelContextProtocol.Protocol;

if (args is not [var serverDll, var root, var path, var nameContains])
{
    Console.Error.WriteLine("Usage: Client <server-dll> <root> <assembly-path> <nameContains>");
    return 2;
}

using var timeout = new CancellationTokenSource(TimeSpan.FromSeconds(30));
CancellationToken cancellation = timeout.Token;

var transport = new StdioClientTransport(new StdioClientTransportOptions
{
    Command = "dotnet",
    Arguments = [serverDll, "--root", root],
    WorkingDirectory = Environment.CurrentDirectory,
    InheritEnvironmentVariables = false,
    EnvironmentVariables = StdioClientTransportOptions.GetDefaultEnvironmentVariables(),
    StandardErrorLines = line => Console.Error.WriteLine($"Server stderr | {line}")
});

try
{
    var options = new McpClientOptions
    {
        ClientInfo = new Implementation { Name = "assembly-inspector-client", Version = "0.1.0" },
        ProtocolVersion = "2026-07-28"
    };
    McpClient client = await McpClient.CreateAsync(transport, options, cancellationToken: cancellation);
    int status;
    await using (client)
    {
        Console.Error.WriteLine($"Protocol: {client.NegotiatedProtocolVersion}");
        var tools = await client.ListToolsAsync(cancellationToken: cancellation);
        Console.WriteLine($"Tools: {string.Join(", ", tools.Select(tool => tool.Name))}");
        McpClientTool tool = tools.SingleOrDefault(tool => tool.Name == "search_api")
            ?? throw new McpException("The server did not advertise search_api.");

        // Pass named arguments from the advertised schema, just as in the handwritten request.
        var arguments = new Dictionary<string, object?>
        {
            ["path"] = path,
            ["nameContains"] = nameContains
        };
        CallToolResult result = await client.CallToolAsync(tool.Name, arguments, cancellationToken: cancellation);
        status = PrintResult(result);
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

static int PrintResult(CallToolResult result)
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
        Console.WriteLine("No declarations.");
    }

    foreach (ApiDeclaration declaration in data.Declarations)
    {
        Console.WriteLine($"{declaration.DeclaringType}: {declaration.Signature}");
    }

    return 0;
}

internal sealed record SearchResult(ApiDeclaration[] Declarations);
internal sealed record ApiDeclaration(string DeclaringType, string Name, string Signature);
