using ModelContextProtocol;
using ModelContextProtocol.Client;
using ModelContextProtocol.Protocol;

public static class CancelDemo
{
    public static async Task<int> Run(McpClient client)
    {
        using var limit = new CancellationTokenSource(TimeSpan.FromMinutes(2));
        using var stopA = CancellationTokenSource.CreateLinkedTokenSource(limit.Token);
        var updates = new ScanUpdates();
        var a = client.CallToolAsync("scan_api", new Dictionary<string, object?>
        {
            ["mode"] = "hold", ["nameContains"] = "ReadAsync"
        }, updates, new RequestOptions { ProgressToken = new ProgressToken("scan-a") }, stopA.Token).AsTask();

        if (await Task.WhenAny(a, updates.First.Task) == a)
        {
            await a;
            return 1;
        }
        var b = client.CallToolAsync("scan_api", new Dictionary<string, object?>
        {
            ["mode"] = "brief", ["nameContains"] = "NoSuchMember"
        }, cancellationToken: limit.Token);
        stopA.Cancel();
        try
        {
            await a;
            return 1;
        }
        catch (OperationCanceledException) when (!limit.IsCancellationRequested)
        {
            Console.Error.WriteLine("A: client stopped waiting");
        }

        var receipt = await client.CallToolAsync("scan_outcome", cancellationToken: limit.Token);
        var other = await b;
        if (receipt.IsError == true || other.IsError == true) return 1;
        var evidence = receipt.StructuredContent!.Value;
        Console.WriteLine($"A: {evidence.GetRawText()}");
        Console.WriteLine($"B: {other.StructuredContent?.GetRawText()}");
        if (!evidence.GetProperty("cancelled").GetBoolean()) return 1;

        var retry = await client.CallToolAsync("scan_api", new Dictionary<string, object?>
        {
            ["mode"] = "brief", ["nameContains"] = "ReadAsync"
        }, cancellationToken: limit.Token);
        if (retry.IsError == true) return 1;
        Console.WriteLine($"Retry: {retry.StructuredContent?.GetRawText()}");
        return 0;
    }
}
