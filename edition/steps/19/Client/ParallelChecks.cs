using ModelContextProtocol.Client;

public static class ParallelChecks
{
    public static async Task<int> Pair(McpClient client)
    {
        using var limit = new CancellationTokenSource(TimeSpan.FromSeconds(15));
        async Task<int> Count(string name)
        {
            var result = await client.CallToolAsync("search_api", new Dictionary<string, object?>
            {
                ["path"] = "fixtures/Atlas.dll",
                ["nameContains"] = name
            }, cancellationToken: limit.Token);
            if (result.IsError == true) return -1;
            return result.StructuredContent?.GetProperty("declarations").GetArrayLength() ?? -1;
        }

        try
        {
            int[] counts = await Task.WhenAll(Count("ReadAsync"), Count("NoSuchMember"));
            Console.WriteLine($"ReadAsync={counts[0]} NoSuchMember={counts[1]}");
            return counts is [2, 0] ? 0 : 1;
        }
        catch (OperationCanceledException) when (limit.IsCancellationRequested)
        {
            return 3;
        }
    }

    public static async Task<int> Deadline(McpClient client)
    {
        using var limit = new CancellationTokenSource(TimeSpan.FromSeconds(1));
        try
        {
            await client.CallToolAsync("scan_api", new Dictionary<string, object?>
            {
                ["mode"] = "hold", ["nameContains"] = "ReadAsync"
            }, cancellationToken: limit.Token);
            return 1; // Even a quick tool error is not the expected timeout.
        }
        catch (OperationCanceledException) when (limit.IsCancellationRequested)
        {
            Console.Error.WriteLine("Local deadline reached.");
            return 3;
        }
    }
}
