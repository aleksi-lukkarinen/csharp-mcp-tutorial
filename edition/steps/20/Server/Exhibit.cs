using System.Text.Json;
using System.Text.Json.Nodes;
using Inspection;
using ModelContextProtocol.Protocol;
using ModelContextProtocol.Server;

public static class Exhibit
{
    public static async Task<int> Run()
    {
        var store = new DirectoryStore(["fixtures"]);
        var events = new MatchEvents();

        CallToolResult Show()
        {
            using var input = store.OpenRead("fixtures/Atlas.dll");
            int count = AssemblyMetadata.Search(input, "ReadAsync").Count;
            events.Record(count);
            return new()
            {
                Content = [new TextContentBlock { Text = $"ReadAsync matches: {count}" }],
                StructuredContent = JsonSerializer.SerializeToElement(new { count })
            };
        }

        McpServerTool Describe(bool app) => McpServerTool.Create(Show, new()
        {
            Name = "show_matches",
            Description = "Count public ReadAsync matches in Atlas.dll.",
            Meta = app ? new JsonObject
            {
                ["ui"] = new JsonObject { ["resourceUri"] = MatchView.Uri }
            } : null
        });
        var plain = Describe(false);
        var linked = Describe(true);
        var options = new McpServerOptions
        {
            ServerInfo = new() { Name = "atlas-exhibit", Version = "1.0.0" },
            ToolCollection = [plain],
            ResourceCollection =
            [
                McpServerResource.Create(() => MatchView.Html, new()
                {
                    Name = "Atlas count", UriTemplate = MatchView.Uri, MimeType = MatchView.Type
                })
            ],
            Capabilities = new()
            {
                Extensions = new Dictionary<string, object>
                {
                    [MatchEvents.Extension] = new JsonObject()
                }
            }
        };

        options.Filters.Request.ListToolsFilters.Add(next => (request, token) =>
        {
            var extensions = request.Server.ClientCapabilities?.Extensions;
            if (extensions != null && extensions.TryGetValue("io.modelcontextprotocol/ui", out var ui)
                && JsonSerializer.SerializeToNode(ui) is JsonObject settings
                && settings["mimeTypes"] is JsonArray types
                && types.Any(t => t?.ToString() == MatchView.Type))
            {
                return ValueTask.FromResult(new ListToolsResult { Tools = [linked.ProtocolTool] });
            }
            return next(request, token);
        });

#pragma warning disable MCPEXP002
        options.RequestHandlers =
        [
            new()
            {
                Method = "events/list",
                Handler = (_, _) => ValueTask.FromResult<JsonNode?>(MatchEvents.List())
            },
            new()
            {
                Method = "events/poll",
                Handler = (context, _) => ValueTask.FromResult<JsonNode?>(events.Poll(context.Params))
            }
        ];
#pragma warning restore MCPEXP002
        await using var server = McpServer.Create(new StdioServerTransport(options), options);
        await server.RunAsync();
        return 0;
    }
}
