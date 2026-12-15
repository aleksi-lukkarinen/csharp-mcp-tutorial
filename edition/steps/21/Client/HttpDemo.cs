using ModelContextProtocol.Client;

public static class HttpDemo
{
    public static async Task<int> Run(string fragment)
    {
        using var timeout = new CancellationTokenSource(TimeSpan.FromSeconds(15));
        var token = timeout.Token;
        var target = new HttpClientTransportOptions
        {
            Endpoint = new Uri("http://127.0.0.1:5187/mcp"),
            TransportMode = HttpTransportMode.StreamableHttp
        };
        using var local = new HttpClient(new HttpClientHandler
        {
            AllowAutoRedirect = false,
            UseCookies = false
        });
        await using var transport = new HttpClientTransport(target, local);
        var options = new McpClientOptions
        {
            ProtocolVersion = "2026-07-28",
            ClientInfo = new() { Name = "atlas-reader-demo", Version = "1.0.0" }
        };
        await using var client = await McpClient.CreateAsync(transport, options,
            cancellationToken: token);
        var tools = await client.ListToolsAsync(cancellationToken: token);
        var search = tools.Single(item => item.Name == "search_api");
        var result = await client.CallToolAsync(search.Name, new Dictionary<string, object?>
        {
            ["path"] = "fixtures/Atlas.dll", ["nameContains"] = fragment
        }, cancellationToken: token);
        if (result.IsError == true) return 1;
        var rows = result.StructuredContent!.Value.GetProperty("declarations");
        Console.WriteLine($"HTTP matches: {rows.GetArrayLength()}");
        foreach (var row in rows.EnumerateArray())
            Console.WriteLine(row.GetProperty("signature").GetString());
        return 0;
    }
}
