using System.Diagnostics;
using Inspection;
using ModelContextProtocol;
using ModelContextProtocol.Protocol;
using ModelContextProtocol.Server;

public sealed class ReportWindow(Func<TimeSpan> elapsed)
{
    private TimeSpan previous;

    public bool Due()
    {
        var now = elapsed();
        if (now - previous < TimeSpan.FromSeconds(2)) return false;
        previous = now;
        return true;
    }
}

public sealed record ScanCount(int Files, int Matches);

public sealed class ScanTools(IAssemblyStore store)
{
    private TaskCompletionSource? pending;

    public string Resume()
    {
        var gate = Volatile.Read(ref pending);
        if (gate is null || !gate.TrySetResult()) throw new McpException("No paused scan.");
        return "Resumed";
    }

    public async Task<ScanCount> ScanApi(string nameContains, string mode,
        McpServer server, RequestContext<CallToolRequestParams> request, CancellationToken stop)
    {
        if (string.IsNullOrWhiteSpace(nameContains) || nameContains.Length > 80 ||
            mode is not ("live" or "brief" or "long" or "hold"))
        {
            throw new McpException("Supply a fragment and live, brief, long or hold.");
        }

        // Scan the original pair even after more data arrives in the sample tree.
        string[] paths = ["copies/Atlas.dll", "fixtures/Atlas.dll"];
        var clock = Stopwatch.StartNew();
        var window = new ReportWindow(() => mode switch
        {
            "live" => clock.Elapsed,
            "brief" => TimeSpan.Zero,
            _ => TimeSpan.FromSeconds(2)
        });
        int files = 0, matches = 0;
        var gate = new TaskCompletionSource(TaskCreationOptions.RunContinuationsAsynchronously);
        if (mode == "hold" && Interlocked.CompareExchange(ref pending, gate, null) is not null)
        {
            throw new McpException("Another held scan is active.");
        }

        try
        {
            foreach (var path in paths)
            {
                stop.ThrowIfCancellationRequested();
                using (var stream = store.OpenRead(path))
                {
                    matches += AssemblyMetadata.Search(stream, nameContains).Count;
                }
                files++;

                if (request.Params?.ProgressToken is { } token && window.Due())
                {
                    var value = new ProgressNotificationValue
                    {
                        Progress = files, Total = paths.Length,
                        Message = $"{path} | files {files} | matches {matches}"
                    };
                    await server.NotifyProgressAsync(token, value, cancellationToken: stop);
                }

                if (files == 1 && mode == "hold")
                {
                    await gate.Task.WaitAsync(TimeSpan.FromMinutes(2), stop);
                }
            }
            return new(files, matches);
        }
        finally
        {
            if (mode == "hold") Interlocked.CompareExchange(ref pending, null, gate);
        }
    }
}
