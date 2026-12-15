using ModelContextProtocol.Server;
using Serilog;
using Serilog.Events;

using var log = new LoggerConfiguration()
    .WriteTo.Console(standardErrorFromLevel: LogEventLevel.Verbose,
        outputTemplate: "{Message:lj}{NewLine}")
    .CreateLogger();
var roots = new List<string>();
foreach (var pair in args.Chunk(2))
{
    if (pair.Length != 2 || pair[0] != "--root" || string.IsNullOrWhiteSpace(pair[1]))
    {
        log.Error("Use --root followed by a trusted sample folder.");
        return 2;
    }
    roots.Add(pair[1]);
}
if (roots.Count is < 1 or > 8)
{
    log.Error("Supply one to eight sample folders.");
    return 2;
}

IAssemblyStore store;
try
{
    store = new DirectoryStore(roots);
}
catch (Exception ex) when (ex is IOException or UnauthorizedAccessException or ArgumentException)
{
    log.Error("Check the trusted roots, entries and size limits.");
    return 2;
}

var tools = new SearchTools(store, log);
var options = new McpServerOptions
{
    ServerInfo = new() { Name = "assembly-inspector", Version = "1.0.0" },
    ToolCollection =
    [
        McpServerTool.Create(tools.SearchApi, new()
        {
            Name = "search_api", UseStructuredContent = true,
            Description = "Find public declarations in a listed assembly."
        }),
        McpServerTool.Create(tools.FindAssemblies, new()
        {
            Name = "find_assemblies", UseStructuredContent = true,
            Description = "Match a name fragment against listed DLL filenames."
        }),
        McpServerTool.Create(tools.InspectAssembly, new()
        {
            Name = "inspect_assembly", UseStructuredContent = true,
            Description = "Return the metadata identity of one listed assembly."
        })
    ]
};
await using var server = McpServer.Create(new StdioServerTransport(options), options);
log.Information("Assembly Inspector PID {Pid}", Environment.ProcessId);
await server.RunAsync();
return 0;
