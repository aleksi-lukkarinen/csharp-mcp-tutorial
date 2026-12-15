using ModelContextProtocol;
using ModelContextProtocol.Client;

public static class AuditDemo
{
    public static async Task<int> Run(McpClient client, string trial, CancellationToken stop)
    {
        if (trial == "cancel")
        {
            if (await CancelDemo.Run(client) != 0) return 1;
            Console.Error.WriteLine("Original investigation cancelled");
            return 5;
        }

        string name = "audit_assemblies";
        var args = new Dictionary<string, object?>
        {
            ["nameContains"] = trial == "empty" ? "NoSuchMember" : "ReadAsync",
            ["take"] = trial switch { "invalid" => 0, "cut" => 1, _ => 32 },
            ["failSecond"] = trial == "read"
        };
        if (trial == "refused")
        {
            name = "search_api";
            args = new() { ["path"] = "fixtures-other/Atlas.dll", ["nameContains"] = "ReadAsync" };
        }
        else if (trial == "protocol")
        {
            name = "missing_tool";
            args = new();
        }
        else if (trial is not ("full" or "empty" or "invalid" or "cut" or "read"))
        {
            Console.Error.WriteLine("Unknown audit case");
            return 1;
        }

        try
        {
            var reply = await client.CallToolAsync(name, args, cancellationToken: stop);
            if (reply.IsError == true)
            {
                Console.Error.WriteLine("Tool error");
                return 1;
            }
            var report = reply.StructuredContent!.Value;
            Console.WriteLine(report.GetRawText());
            return report.GetProperty("status").GetString() == "complete" ? 0 : 4;
        }
        catch (McpProtocolException ex)
        {
            Console.Error.WriteLine($"Protocol error {(int)ex.ErrorCode}");
            return 2;
        }
    }
}
