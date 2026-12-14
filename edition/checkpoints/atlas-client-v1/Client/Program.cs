using ModelContextProtocol.Client;
using Serilog;
using Serilog.Events;

using var log = new LoggerConfiguration()
    .WriteTo.Console(standardErrorFromLevel: LogEventLevel.Verbose,
        outputTemplate: "{Message:lj}{NewLine}")
    .CreateLogger();

// One executable and three separate arguments, all relative to this workspace.
var start = new StdioClientTransportOptions
{
    Command = "dotnet",
    Arguments = ["Server/bin/Debug/net10.0/Server.dll", "--root", "fixtures"],
    WorkingDirectory = Environment.CurrentDirectory,
    StandardErrorLines = line => log.Information("Server | {Line}", line)
};
var options = new McpClientOptions { ProtocolVersion = "2026-07-28" };
var transport = new StdioClientTransport(start);
await using var client = await McpClient.CreateAsync(transport, options);
log.Information("Revision {Revision}", client.NegotiatedProtocolVersion);

var tools = await client.ListToolsAsync();
var search = tools.Single(tool => tool.Name == "search_api");
log.Information("Tool {Name}", search.Name);
// These values become the two properties of the tool's arguments object.
var fragment = args.Length == 0 ? "ReadAsync" : args[0];
var path = args.Length < 2 ? "fixtures/Atlas.dll" : args[1];
var values = new Dictionary<string, object?>
{
    ["path"] = path,
    ["nameContains"] = fragment
};
var reply = await client.CallToolAsync(search.Name, values);
if (reply.IsError == true)
{
    log.Error("Tool failed for {Path}", path);
    return 1;
}

// Count the structured records once, even if a text rendering is also present.
var result = reply.StructuredContent ?? throw new InvalidDataException("Missing result");
var rows = result.GetProperty("declarations");
Console.WriteLine($"Matches: {rows.GetArrayLength()}");
foreach (var row in rows.EnumerateArray())
{
    Console.WriteLine(row.GetProperty("signature").GetString());
}
return 0;
