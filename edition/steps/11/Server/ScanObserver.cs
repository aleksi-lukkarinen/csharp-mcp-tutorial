using ModelContextProtocol;
using ModelContextProtocol.Protocol;
using ModelContextProtocol.Server;

public sealed record ScanReceipt(bool Cancelled, int Process, string Request, bool Numeric);

public sealed class ScanObserver(ScanTools scans)
{
    private readonly object sync = new();
    private TaskCompletionSource<ScanReceipt>? latest;

    public async Task<ScanCount> Observe(string nameContains, string mode,
        McpServer server, RequestContext<CallToolRequestParams> request, CancellationToken stop)
    {
        if (mode != "hold")
        {
            return await scans.ScanApi(nameContains, mode, server, request, stop);
        }
        var completion = new TaskCompletionSource<ScanReceipt>(
            TaskCreationOptions.RunContinuationsAsynchronously);
        lock (sync)
        {
            if (latest is not null && !latest.Task.IsCompleted)
                throw new McpException("Another held scan is active.");
            latest = completion;
        }

        bool cancelled = false;
        try
        {
            return await scans.ScanApi(nameContains, mode, server, request, stop);
        }
        catch (OperationCanceledException) when (stop.IsCancellationRequested)
        {
            cancelled = true;
            throw;
        }
        finally
        {
            var id = request.JsonRpcRequest.Id;
            completion.SetResult(new(cancelled, Environment.ProcessId, id.ToString(), id.Id is long));
        }
    }

    public Task<ScanReceipt> Outcome(CancellationToken stop)
    {
        lock (sync)
        {
            if (latest is null) throw new McpException("No held scan in this process.");
            return latest.Task.WaitAsync(TimeSpan.FromMinutes(2), stop);
        }
    }
}
