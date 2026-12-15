using System.Text.Json.Nodes;
using ModelContextProtocol;
using ModelContextProtocol.Client;
using ModelContextProtocol.Protocol;

public static class ExhibitDemo
{
    private const string Extension = "io.modelcontextprotocol/events";
    private const string Name = "matches.counted";

    public static async Task<int> Run(string mode)
    {
        using var limit = new CancellationTokenSource(TimeSpan.FromSeconds(30));
        var token = limit.Token;
        var transport = new StdioClientTransport(new()
        {
            Command = "dotnet",
            Arguments = ["Server/bin/Debug/net10.0/Server.dll", "--exhibit"],
            WorkingDirectory = Environment.CurrentDirectory
        });
        var options = new McpClientOptions { ProtocolVersion = "2026-07-28" };
        await using var client = await McpClient.CreateAsync(transport, options,
            cancellationToken: token);

        var tool = (await client.ListToolsAsync(cancellationToken: token)).Single().ProtocolTool;
        if (tool.Name != "show_matches" || tool.Meta?["ui"] != null) return 1;
        const string uri = "ui://atlas/matches";
        var read = await client.ReadResourceAsync(uri, cancellationToken: token);
        if (read.Contents.Single() is not TextResourceContents page ||
            page.MimeType != "text/html;profile=mcp-app" || page.Uri != uri) return 1;
        Console.WriteLine($"View: {uri} ({page.MimeType})");

        if (client.ServerCapabilities.Extensions?.ContainsKey(Extension) != true) return 1;
        var list = await Request(client, "events/list", new(), token);
        var descriptor = list["events"]!.AsArray().Single()!;
        if (descriptor["name"]?.ToString() != Name ||
            descriptor["delivery"]?[0]?.ToString() != "poll") return 1;

        var arguments = new JsonObject();
        if (mode == "invalid") arguments["extra"] = true;
        var poll = new JsonObject { ["name"] = Name, ["arguments"] = arguments };
        var first = await Request(client, "events/poll", poll, token);
        if (first["events"]!.AsArray().Count != 0 || first["cursor"] == null) return 1;
        poll["cursor"] = first["cursor"]!.GetValue<string>();
        Console.WriteLine("Initial events: 0");

        int count = 0;
        int calls = mode == "gap" ? 2 : 1;
        for (int i = 0; i < calls; i++)
        {
            var result = await client.CallToolAsync(tool.Name, cancellationToken: token);
            if (result.IsError == true) return 1;
            Console.WriteLine(((TextContentBlock)result.Content.Single()).Text);
            count = result.StructuredContent!.Value.GetProperty("count").GetInt32();
        }

        int wait = first["nextPollMs"]!.GetValue<int>();
        await Task.Delay(Math.Clamp(wait, 1000, 10000), token);
        var next = await Request(client, "events/poll", poll, token);
        var item = next["events"]!.AsArray().Single()!;
        int delivered = item["data"]!["count"]!.GetValue<int>();
        bool gap = next["truncated"]!.GetValue<bool>();
        Console.WriteLine($"Matches in event: {delivered}, gap: {gap}");
        return count == 2 && delivered == count && item["name"]?.ToString() == Name &&
            gap == (mode == "gap") ? 0 : 1;
    }

    private static async Task<JsonNode> Request(McpClient client, string method,
        JsonObject parameters, CancellationToken token)
    {
        parameters["_meta"] = new JsonObject
        {
            ["io.modelcontextprotocol/protocolVersion"] = client.NegotiatedProtocolVersion,
            ["io.modelcontextprotocol/clientCapabilities"] = new JsonObject
            {
                ["extensions"] = new JsonObject { [Extension] = new JsonObject() }
            }
        };
        var response = await client.SendRequestAsync(new JsonRpcRequest
        {
            Id = new RequestId(Guid.NewGuid().ToString("N")),
            Method = method, Params = parameters
        }, token);
        return response.Result ?? throw new InvalidDataException("Missing extension reply.");
    }
}
