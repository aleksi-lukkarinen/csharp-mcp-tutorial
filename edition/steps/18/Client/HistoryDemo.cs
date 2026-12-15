using ModelContextProtocol.Client;
using System.Text.Json;

public static class HistoryDemo
{
    public static async Task<int> Run(McpClient client, string[] command, CancellationToken stop)
    {
        bool one = command[0] == "decide";
        var version = command[1];
        if (one && version is not ("1.0.0" or "1.1.0" or "1.2.0" or "1.3.0"))
            return Emit("invalid", "failed", 2);

        var inputs = new Dictionary<string, object?>
        {
            ["package"] = one ? "Atlas" : command[1],
            ["framework"] = one ? "net10.0" : command[2]
        };
        var answer = await client.CallToolAsync("find_api_in_cached_versions", inputs,
            cancellationToken: stop);
        if (answer.IsError == true || answer.StructuredContent is not JsonElement report)
            return Emit(one ? version : "series", "failed", 2);

        if (!one)
        {
            Console.WriteLine(report.GetRawText());
            return report.GetProperty("complete").GetBoolean() ? 0 : 4;
        }

        foreach (var row in report.GetProperty("rows").EnumerateArray())
        {
            if (row.GetProperty("version").GetString() != version) continue;
            if (!row.GetProperty("complete").GetBoolean()) break;
            return row.GetProperty("status").GetString() switch
            {
                "found" => Emit(version, "found", 0),
                "absent" => Emit(version, "absent", 1),
                _ => Emit(version, "failed", 2)
            };
        }
        return Emit(version, "inconclusive", 4);
    }

    private static int Emit(string version, string decision, int code)
    {
        Console.WriteLine(JsonSerializer.Serialize(new { version, decision }));
        return code;
    }
}
