using ModelContextProtocol;
using ModelContextProtocol.Client;
using ModelContextProtocol.Protocol;

public sealed class ScanUpdates : IProgress<ProgressNotificationValue>
{
    public TaskCompletionSource First { get; } =
        new(TaskCreationOptions.RunContinuationsAsynchronously);

    public void Report(ProgressNotificationValue value)
    {
        Console.Error.WriteLine($"Update {value.Progress}/{value.Total} | {value.Message}");
        First.TrySetResult();
    }
}

public static class ProgressDemo
{
    public static async Task<int> Run(McpClient client, string mode)
    {
        using var limit = new CancellationTokenSource(TimeSpan.FromMinutes(2));
        var updates = new ScanUpdates();
        var data = new Dictionary<string, object?>
        {
            ["nameContains"] = "ReadAsync",
            ["mode"] = mode == "silent" ? "long" : mode
        };
        bool optIn = mode != "silent";
        var request = new RequestOptions();
        if (optIn) request.ProgressToken = new ProgressToken("pair-1");
        var scan = client.CallToolAsync("scan_api", data, optIn ? updates : null,
            request, limit.Token).AsTask();

        if (mode == "hold")
        {
            if (await Task.WhenAny(scan, updates.First.Task) == scan)
            {
                await scan; // Observe any launch or transport exception.
                return 1;
            }
            var resume = await client.CallToolAsync("resume_scan", cancellationToken: limit.Token);
            if (resume.IsError == true) return 1;
        }
        var result = await scan;
        if (result.IsError == true) return 1;
        Console.WriteLine(result.StructuredContent?.GetRawText());
        return 0;
    }
}
