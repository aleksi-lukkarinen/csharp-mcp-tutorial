using ModelContextProtocol.Client;
using Serilog;
using Serilog.Events;

using var log = new LoggerConfiguration()
    .WriteTo.Console(standardErrorFromLevel: LogEventLevel.Verbose,
        outputTemplate: "{Message:lj}{NewLine}")
    .CreateLogger();

// One executable and five separate arguments, all relative to this workspace.
var start = new StdioClientTransportOptions
{
    Command = "dotnet",
    Arguments = ["Server/bin/Debug/net10.0/Server.dll", "--root", "fixtures", "--root", "copies"],
    WorkingDirectory = Environment.CurrentDirectory,
    StandardErrorLines = line => log.Information("Server | {Line}", line)
};
var manual = args is ["--manual"];
using var limit = new CancellationTokenSource();
if (manual)
{
    limit.CancelAfter(TimeSpan.FromMinutes(3));
}

var options = new McpClientOptions
{
    ProtocolVersion = "2026-07-28",
    InitializationTimeout = TimeSpan.FromMinutes(3),
    DiscoverProbeTimeout = TimeSpan.FromMinutes(3)
};
IClientTransport transport = manual ? new HandTransport(limit) : new StdioClientTransport(start);
var display = manual ? Console.Error : Console.Out;
try
{
    await using var client = await McpClient.CreateAsync(transport, options, cancellationToken: limit.Token);
    log.Information("Revision {Revision}", client.NegotiatedProtocolVersion);

    if (args is ["find" or "inspect", var value])
    {
        var find = args[0] == "find";
        var operation = find ? "find_assemblies" : "inspect_assembly";
        var parameters = new Dictionary<string, object?>
        {
            [find ? "nameContains" : "path"] = value
        };
        var answer = await client.CallToolAsync(operation, parameters, cancellationToken: limit.Token);
        if (answer.IsError == true)
        {
            log.Error("Tool failed for {Operation}", operation);
            return 1;
        }
        Console.WriteLine(answer.StructuredContent?.GetRawText()
            ?? throw new InvalidDataException("Missing result"));
        return 0;
    }

    var tools = await client.ListToolsAsync(cancellationToken: limit.Token);
    var search = tools.Single(tool => tool.Name == "search_api");
    log.Information("Tool {Name}", search.Name);

    // These values become the two properties of the tool's arguments object.
    var fragment = manual || args.Length == 0 ? "ReadAsync" : args[0];
    var path = args.Length < 2 ? "fixtures/Atlas.dll" : args[1];
    var values = new Dictionary<string, object?>
    {
        ["path"] = path,
        ["nameContains"] = fragment
    };
    var reply = await client.CallToolAsync(search.Name, values, cancellationToken: limit.Token);
    if (reply.IsError == true)
    {
        log.Error("Tool failed for search_api");
        return 1;
    }

    // Count the structured records once, even if a text rendering is also present.
    var result = reply.StructuredContent ?? throw new InvalidDataException("Missing result");
    var rows = result.GetProperty("declarations");
    display.WriteLine($"Matches: {rows.GetArrayLength()}");
    foreach (var row in rows.EnumerateArray())
    {
        display.WriteLine(row.GetProperty("signature").GetString());
    }
    return 0;
}
catch (ModelContextProtocol.McpProtocolException ex)
{
    log.Error("Protocol error {Code}: {Message}", (int)ex.ErrorCode, ex.Message);
    return 2;
}
catch (OperationCanceledException) when (limit.IsCancellationRequested)
{
    log.Error("No matching reply before the deadline.");
    return 3;
}
