using System.Diagnostics;
using System.Text.Json;
using ModelContextProtocol;
using ModelContextProtocol.Client;
using ModelContextProtocol.Protocol;

public static class DiscoveryDemo
{
    private static async Task<(List<Tool> Tools, int Pages, int Bytes)> List(McpClient client,
        CancellationToken token)
    {
        List<Tool> tools = [];
        int pages = 0, bytes = 0;
        string? cursor = null;
        do
        {
            if (++pages > 10) throw new InvalidDataException("Too many pages.");
            var request = new ListToolsRequestParams { Cursor = cursor };
            var page = await client.ListToolsAsync(request, token);
            bytes += JsonSerializer.SerializeToUtf8Bytes(page, McpJsonUtilities.DefaultOptions).Length;
            tools.AddRange(page.Tools);
            cursor = page.NextCursor;
        } while (cursor is not null);
        return (tools, pages, bytes);
    }

    public static async Task<int> Run(McpClient client, string mode, CancellationToken token)
    {
        const string query = "ReadAsync";
        const string path = "fixtures/Atlas.dll";
        foreach (var pass in new[] { "first", "repeat" })
        {
            var clock = Stopwatch.StartNew();
            var (tools, pages, bytes) = await List(client, token);
            var input = new Dictionary<string, object?> { ["path"] = path };
            string selected, target;
            int calls = 1;
            if (mode == "eager")
            {
                if (tools.Count != 500 || pages != 10) return 1;
                selected = tools.Single(t => t.Description == $"Find {query} declarations in an admitted assembly.").Name;
                target = selected;
            }
            else
            {
                if (tools.Count != 2 || pages != 1) return 1;
                var find = new Dictionary<string, object?> { ["query"] = query };
                var choices = await client.CallToolAsync("search_operations", find, cancellationToken: token);
                if (choices.IsError == true) return 1;
                var match = choices.StructuredContent!.Value.GetProperty("items").EnumerateArray().Single();
                selected = match.GetProperty("id").GetString()!;
                input["id"] = selected;
                input["revision"] = match.GetProperty("revision").GetInt32();
                target = "invoke_operation";
                calls++;
            }

            var reply = await client.CallToolAsync(target, input, cancellationToken: token);
            if (reply.IsError == true) return 1;
            var rows = reply.StructuredContent!.Value.GetProperty("declarations");
            clock.Stop();
            Console.WriteLine($"{mode} {pass}: pages={pages} tools={tools.Count} calls={calls} " +
                $"listBytes={bytes} ms={clock.Elapsed.TotalMilliseconds:F1}");
            Console.WriteLine($"Selected {selected}, matches={rows.GetArrayLength()}");
            foreach (var row in rows.EnumerateArray())
                Console.WriteLine(row.GetProperty("signature").GetString());
            if (selected != "op_317" || rows.GetArrayLength() != 2) return 1;
        }

        if (mode == "query")
        {
            foreach (var (id, revision) in new[] { ("op_317", 0), ("op_999", 1), ("op_000", 1) })
            {
                var invalid = new Dictionary<string, object?>
                    { ["id"] = id, ["revision"] = revision, ["path"] = path };
                var failure = await client.CallToolAsync("invoke_operation", invalid, cancellationToken: token);
                if (failure.IsError != true) return 1;
                Console.WriteLine($"Refused {id} revision {revision}");
            }
        }
        return 0;
    }
}
