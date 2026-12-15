using ModelContextProtocol.Client;
using Serilog;

public static class TraceDemo
{
    public static async Task<int> Run(McpClient client, ILogger log, CancellationToken stop)
    {
        var args = new Dictionary<string, object?>
        {
            ["path"] = "fixtures/Atlas.dll",
            ["nameContains"] = "ReadAsync"
        };
        log.Information("Client requesting search_api for the public example");
        var reply = await client.CallToolAsync("search_api", args, cancellationToken: stop);
        if (reply.IsError == true) return 1;

        var rows = reply.StructuredContent!.Value.GetProperty("declarations");
        log.Information("Client received {Count} declarations", rows.GetArrayLength());
        foreach (var row in rows.EnumerateArray())
        {
            Console.WriteLine(row.GetProperty("declaringType").GetString());
            Console.WriteLine(row.GetProperty("signature").GetString());
        }
        return 0;
    }
}
