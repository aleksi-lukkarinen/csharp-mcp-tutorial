using System.Diagnostics;
using System.Text.Json;
using ModelContextProtocol.Client;

public static class ComparePlans
{
    public static async Task<int> Run(McpClient client, string[] command, CancellationToken stop)
    {
        bool separate = command[0] == "separate";
        var versions = new List<string> { "1.0.0", "1.1.0", "1.2.0", "1.3.0" };
        string mode = "normal";
        if (command.Length == 2)
        {
            switch (command[1])
            {
                case "over-budget": versions.Add("1.0.0"); break;
                case "denied": versions[2] = "other"; break;
                case "cancelled": mode = "cancel-after-two"; break;
                case "limited": mode = "one-row"; break;
                default: return 2;
            }
        }

        int calls = 0;
        var rows = new List<JsonElement>();
        var trace = new List<string>();
        string reason = "";
        string? signature = null;
        var watch = Stopwatch.StartNew();
        for (int i = 0; i < (separate ? versions.Count : 1); ++i)
        {
            var input = new Dictionary<string, object?>();
            if (separate) input["version"] = versions[i];
            else
            {
                input["steps"] = versions.Select(version => new { version }).ToArray();
                input["mode"] = mode;
            }
            calls++;
            var result = await client.CallToolAsync(separate ? "inspect_version" : "compose_history",
                input, cancellationToken: stop);
            if (result.IsError == true || result.StructuredContent is not JsonElement report)
            {
                reason = "tool failure";
                break;
            }
            string? target = report.GetProperty("signature").GetString();
            if (target == null || (signature != null && target != signature))
                throw new InvalidDataException("Changed question.");
            signature = target;
            rows.AddRange(report.GetProperty("rows").EnumerateArray());
            foreach (var item in report.GetProperty("audit").EnumerateArray())
                trace.Add(item.GetString()!);
            reason = report.GetProperty("stop").GetString()!;
            if (reason != "finished") break;
        }
        watch.Stop();
        foreach (var entry in trace) Console.Error.WriteLine($"Audit {entry}");
        Console.WriteLine(JsonSerializer.Serialize(new
        {
            calls, milliseconds = watch.Elapsed.TotalMilliseconds,
            framework = "net10.0", signature, rows, stop = reason
        }));
        return reason == "finished" && rows.Count == versions.Count ? 0 : 4;
    }
}
