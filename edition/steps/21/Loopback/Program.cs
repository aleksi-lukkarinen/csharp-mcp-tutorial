using System.Net;
using System.Text.Json;
using System.Text.Json.Nodes;
using ModelContextProtocol.Protocol;
using ModelContextProtocol.Server;
using Serilog;
using Serilog.Events;

const string revision = "2026-07-28";
const string host = "127.0.0.1:5187";
using var log = new LoggerConfiguration()
    .WriteTo.Console(standardErrorFromLevel: LogEventLevel.Verbose,
        outputTemplate: "{Message:lj}{NewLine}")
    .CreateLogger();
var store = new PublicSample(new DirectoryStore(["fixtures"]));
var search = new TracedSearch(new SearchTools(store, log), log);
var builder = WebApplication.CreateSlimBuilder();
builder.Configuration.Sources.Clear();
builder.Logging.ClearProviders();
builder.WebHost.ConfigureKestrel(server =>
{
    server.Listen(IPAddress.Loopback, 5187);
    server.Limits.MaxRequestBodySize = 16384;
});
var app = builder.Build();
app.Use(async (context, next) =>
{
    var req = context.Request;
    if (req.Host.Value != host ||
        (req.Headers.ContainsKey("Origin") && req.Headers.Origin != $"http://{host}"))
    {
        context.Response.StatusCode = 403;
        return;
    }
    await next(context);
});

app.MapPost("/mcp", async context =>
{
    var req = context.Request;
    var res = context.Response;
    var token = context.RequestAborted;
    if (!req.HasJsonContentType())
    {
        res.StatusCode = 415;
        return;
    }
    JsonRpcRequest? message;
    try
    {
        message = await JsonSerializer.DeserializeAsync<JsonRpcMessage>(
            req.Body, cancellationToken: token) as JsonRpcRequest;
    }
    catch (JsonException)
    {
        res.StatusCode = 400;
        return;
    }
    if (message is null || message.Params is not JsonObject fields)
    {
        res.StatusCode = 400;
        return;
    }
    async Task Reject(int status, int code, string reason, object? data = null)
    {
        res.StatusCode = status;
        await res.WriteAsJsonAsync(new
        {
            jsonrpc = "2.0", id = message.Id.Id,
            error = new { code, message = reason, data }
        }, token);
    }

    var headers = req.Headers;
    static string? ReadString(JsonNode? node) =>
        node is JsonValue value && value.TryGetValue<string>(out var text) ? text : null;
    string? version = ReadString((fields["_meta"] as JsonObject)?[MetaKeys.ProtocolVersion]);
    var method = message.Method;
    string? key = method switch
    {
        "tools/call" or "prompts/get" => "name",
        "resources/read" => "uri",
        _ => null
    };
    var name = key is null ? null : ReadString(fields[key]);
    var sent = headers["Mcp-Name"];
    if (string.IsNullOrEmpty(version) || headers["MCP-Protocol-Version"] != version ||
        headers["Mcp-Method"] != method || (key is not null &&
            (string.IsNullOrEmpty(name) || sent.Count != 1 ||
             McpHeaderEncoder.DecodeValue(sent.ToString()) != name)))
    {
        await Reject(400, -32020, "Verify metadata and headers.");
        return;
    }
    if (version != revision)
    {
        await Reject(400, -32022, "Unsupported revision.",
            new { supported = new[] { revision }, requested = version });
        return;
    }
    if (method is not ("server/discover" or "tools/list" or "tools/call" or "subscriptions/listen"))
    {
        await Reject(404, -32601, "Method unavailable here.");
        return;
    }
    log.Information("POST /mcp | {Method} | {Version} | {Name}",
        method, version, name == "search_api" ? name : "-");

    var options = new McpServerOptions
    {
        ServerInfo = new() { Name = "atlas-local-demo", Version = "1.0.0" },
        ToolCollection =
        [
            McpServerTool.Create(search.Run, new()
            {
                Name = "search_api", UseStructuredContent = true,
                Description = "Check declarations in the public Atlas sample."
            })
        ]
    };
    await using var transport = new StreamableHttpServerTransport { Stateless = true };
    await using var server = McpServer.Create(transport, options);
    using var stop = CancellationTokenSource.CreateLinkedTokenSource(token);
    var serving = server.RunAsync(stop.Token);
    try
    {
        res.ContentType = "text/event-stream";
        res.Headers["X-Accel-Buffering"] = "no";
        await transport.HandlePostRequestAsync(message, res.Body, token);
    }
    finally
    {
        stop.Cancel();
        try { await serving; }
        catch (OperationCanceledException) when (stop.IsCancellationRequested) { }
    }
});

await app.StartAsync();
log.Information("Ready on http://127.0.0.1:5187/mcp");
await app.WaitForShutdownAsync();

sealed class PublicSample(IAssemblyStore store) : IAssemblyStore
{
    public IReadOnlyList<string> List() => ["fixtures/Atlas.dll"];
    public Stream OpenRead(string path) => path == "fixtures/Atlas.dll"
        ? store.OpenRead(path)
        : throw new ModelContextProtocol.McpException("Only the public sample is available.");
}
