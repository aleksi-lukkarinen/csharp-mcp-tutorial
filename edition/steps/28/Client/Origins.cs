using ModelContextProtocol.Client;
using ModelContextProtocol.Protocol;

public static class Origins
{
    private const string Name = "search_api";

    public static Task<McpClient> Open(string project, string profile, CancellationToken stop)
    {
        var transport = new StdioClientTransport(new()
        {
            Command = "dotnet", WorkingDirectory = Environment.CurrentDirectory,
            Arguments = [$"{project}/bin/Debug/net10.0/{project}.dll", profile],
            StandardErrorLines = Console.Error.WriteLine
        });
        return McpClient.CreateAsync(transport, new McpClientOptions
            { ProtocolVersion = "2026-07-28" }, cancellationToken: stop);
    }

    public static async Task<int> Run(McpClient binary, string mode)
    {
        using var limit = new CancellationTokenSource(TimeSpan.FromSeconds(45));
        var stop = limit.Token;
        var local = (await binary.ListToolsAsync(cancellationToken: stop))
            .Single(t => t.Name == Name).ProtocolTool;
        var routes = new Dictionary<(string Source, string Name), McpClient>
        {
            [("assembly", Name)] = binary
        };
        var parameters = new Dictionary<string, object?>
        {
            ["package"] = "Atlas", ["version"] = "1.1.0",
            ["framework"] = "net10.0", ["member"] = "Atlas.Reader.ReadAsync"
        };

        await using (var reference = await Open("Reference", "reader", stop))
        {
            var list = await reference.ListToolsAsync(new ListToolsRequestParams(), stop);
            var remote = list.Tools.Single(t => t.Name == Name);
            routes.Add(("reference", Name), reference);
            if (Pick(routes, "", Name) != null ||
                !local.InputSchema.GetProperty("properties").TryGetProperty("path", out _) ||
                !remote.InputSchema.GetProperty("properties").TryGetProperty("version", out _))
                return 1;
            Console.WriteLine("Bare search_api refused. Two contracts.");

            var selected = Pick(routes, "reference", Name)!;
            var answer = await selected.CallToolAsync(Name, parameters, cancellationToken: stop);
            if (answer.IsError == true) return 1;
            var doc = answer.StructuredContent!.Value;
            if (doc.GetProperty("version").GetString() != "1.1.0" ||
                doc.GetProperty("signature").GetString() != "ReadAsync(string, CancellationToken)")
                return 1;
            Console.WriteLine("reference 1.1.0 | documented with token");
            if (mode == "permissions" && !await CheckPolicy(reference, list, parameters, stop))
                return 1;
            if (mode != "disconnect" && !await Inspect(Pick(routes, "assembly", Name)!, stop))
                return 1;
            routes.Remove(("reference", Name));
        }

        if (mode == "disconnect")
        {
            if (Pick(routes, "reference", Name) != null ||
                !await Inspect(Pick(routes, "assembly", Name)!, stop)) return 1;
            Console.WriteLine("Reference offline. Assembly still available.");
        }
        return 0;
    }

    static McpClient? Pick(Dictionary<(string, string), McpClient> routes, string source, string name)
        => routes.GetValueOrDefault((source, name));

    static async Task<bool> Inspect(McpClient client, CancellationToken stop)
    {
        foreach (var version in new[] { "1.1.0", "1.3.0" })
        {
            var input = new Dictionary<string, object?>
            {
                ["path"] = $"fixtures/cache/atlas/{version}/lib/net10.0/Atlas.dll",
                ["nameContains"] = "ReadAsync"
            };
            var reply = await client.CallToolAsync(Name, input, cancellationToken: stop);
            if (reply.IsError == true) return false;
            var rows = reply.StructuredContent!.Value.GetProperty("declarations");
            bool token = rows.EnumerateArray().Any(r =>
                r.GetProperty("declaringType").GetString() == "Atlas.Reader" &&
                r.GetProperty("signature").GetString() ==
                "System.Threading.Tasks.Task<System.String> ReadAsync(System.String path, System.Threading.CancellationToken cancellationToken)");
            if (rows.GetArrayLength() != (version == "1.1.0" ? 2 : 1) || token != (version == "1.1.0"))
                return false;
            Console.WriteLine($"assembly {version} | token={token}");
        }
        return true;
    }

    static async Task<bool> CheckPolicy(McpClient reader, ListToolsResult original,
        Dictionary<string, object?> input, CancellationToken stop)
    {
        // One origin, one method, no parameters. Separate connection and grant.
        var cache = new Dictionary<(McpClient, string), ListToolsResult>
        {
            [(reader, "reader")] = original
        };
        if (original.CacheScope != CacheScope.Private || original.TimeToLive != TimeSpan.FromMinutes(2))
            return false;
        await using var visitor = await Open("Reference", "visitor", stop);
        if (cache.ContainsKey((visitor, "visitor"))) return false;
        cache[(visitor, "visitor")] = await visitor.ListToolsAsync(new ListToolsRequestParams(), stop);
        if (cache[(visitor, "visitor")].Tools.Count != 0 ||
            (await visitor.CallToolAsync(Name, input, cancellationToken: stop)).IsError != true)
            return false;
        if ((await reader.CallToolAsync("withdraw", cancellationToken: stop)).IsError == true)
            return false;
        // Simulate a stale button while a previously fresh copy still lists the tool.
        if (!original.Tools.Any(t => t.Name == Name) ||
            (await reader.CallToolAsync(Name, input, cancellationToken: stop)).IsError != true)
            return false;
        cache.Remove((reader, "reader"));
        if ((await reader.ListToolsAsync(new ListToolsRequestParams(), stop)).Tools.Count != 0)
            return false;
        Console.WriteLine("Private lists isolated. Visitor and stale call refused.");
        return true;
    }
}
