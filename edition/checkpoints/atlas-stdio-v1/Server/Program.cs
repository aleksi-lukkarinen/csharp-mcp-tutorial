using ModelContextProtocol.Server;
using Serilog;
using Serilog.Events;

// Keep standard output available to the MCP transport.
using var log = new LoggerConfiguration()
    .WriteTo.Console(standardErrorFromLevel: LogEventLevel.Verbose,
        outputTemplate: "{Message:lj}{NewLine}")
    .CreateLogger();
if (args.Length != 2 || args[0] != "--root" || string.IsNullOrWhiteSpace(args[1]))
{
    log.Error("Expected --root followed by the trusted sample directory.");
    return 2;
}

// Read only the operator's known sample, once for this process.
var sample = File.ReadAllBytes(Path.Combine(args[1], "Atlas.dll"));
var access = new SampleAccess(sample);
var tools = new SearchTools(access, log);
var tool = McpServerTool.Create(tools.SearchApi, new McpServerToolCreateOptions
{
    Name = "search_api",
    Description = "Find public declarations by name in a permitted assembly.",
    UseStructuredContent = true
});
var options = new McpServerOptions
{
    ServerInfo = new() { Name = "assembly-inspector", Version = "1.0.0" },
    ToolCollection = [tool]
};
await using var server = McpServer.Create(new StdioServerTransport(options), options);
log.Information("Assembly Inspector PID {Pid}", Environment.ProcessId);
await server.RunAsync();
return 0;
