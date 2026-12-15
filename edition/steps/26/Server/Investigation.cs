using System.Text.Json;
using Serilog;

public sealed record InspectStep(string Version);
public sealed record PlanResult(string Stop, string Signature, IReadOnlyList<AssetFact> Rows,
    IReadOnlyList<string> Audit);

public sealed class Investigation(History history, ILogger log)
{
    public PlanResult One(string version, CancellationToken stop) =>
        Evaluate([new(version)], "normal", stop);

    public PlanResult Compose(InspectStep[] steps, string mode, CancellationToken stop) =>
        Evaluate(steps, mode, stop);

    public PlanResult Evaluate(InspectStep[]? steps, string mode, CancellationToken stop)
    {
        var rows = new List<AssetFact>();
        var audit = new List<string>();
        var run = Guid.NewGuid();
        void Record(string message)
        {
            audit.Add(message);
            log.Information("Run {Run} {Event}", run, message);
        }
        PlanResult End(string reason)
        {
            Record($"Stop {reason}");
            return new(reason, History.Target, rows, audit);
        }
        if (steps is null || steps.Length is < 1 or > 4) return End("step limit");
        if (mode is not ("normal" or "cancel-after-two" or "one-row"))
            return End("invalid mode");

        using var timer = new CancellationTokenSource(TimeSpan.FromSeconds(5));
        using var exercise = new CancellationTokenSource();
        using var combined = CancellationTokenSource.CreateLinkedTokenSource(stop, timer.Token, exercise.Token);
        var token = combined.Token;
        int remaining = 4096;
        try
        {
            foreach (var step in steps)
            {
                token.ThrowIfCancellationRequested();
                if (step is null || !History.Permitted(step.Version)) return End("denied");
                if (mode == "one-row" && rows.Count == 1) return End("row limit");

                Record($"Try {step.Version}");
                var fact = history.Inspect(step.Version, "net10.0");
                Record($"{fact.Version} {fact.Status}");
                int size = JsonSerializer.SerializeToUtf8Bytes(fact).Length;
                if (size > remaining) return End("byte limit");
                remaining -= size;
                rows.Add(fact);
                if (fact.Status == "unreadable") return End("read failure");
                if (mode == "cancel-after-two" && rows.Count == 2) exercise.Cancel();
                token.ThrowIfCancellationRequested();
            }
            return End("finished");
        }
        catch (OperationCanceledException) when (token.IsCancellationRequested)
        {
            return End(timer.IsCancellationRequested ? "deadline" : "cancelled");
        }
        catch (Exception)
        {
            return End("unexpected failure");
        }
    }
}
