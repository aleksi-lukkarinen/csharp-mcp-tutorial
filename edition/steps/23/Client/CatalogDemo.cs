using System.Text.Json.Nodes;
using System.Threading.Channels;
using ModelContextProtocol;
using ModelContextProtocol.Client;
using ModelContextProtocol.Protocol;

public static class CatalogDemo
{
    public static async Task<int> Run(McpClient client, CancellationToken stop)
    {
        using var watch = CancellationTokenSource.CreateLinkedTokenSource(stop);
        watch.CancelAfter(TimeSpan.FromSeconds(15));
        var token = watch.Token;
        var id = Guid.NewGuid().ToString("N");
        var events = Channel.CreateUnbounded<string>();

        ValueTask Record(JsonRpcNotification note, CancellationToken ct)
        {
            var data = note.Params;
            if (data?["_meta"]?["io.modelcontextprotocol/subscriptionId"]?.ToString() == id)
            {
                if (note.Method == NotificationMethods.ToolListChangedNotification)
                    events.Writer.TryWrite("changed");
                else if (data?["notifications"]?["toolsListChanged"]?.GetValue<bool>() == true)
                    events.Writer.TryWrite("ready");
            }
            return ValueTask.CompletedTask;
        }

        await using var ack = client.RegisterNotificationHandler(
            NotificationMethods.SubscriptionsAcknowledgedNotification, Record);
        await using var changed = client.RegisterNotificationHandler(
            NotificationMethods.ToolListChangedNotification, Record);
        var request = new JsonRpcRequest
        {
            Id = new RequestId(id),
            Method = RequestMethods.SubscriptionsListen,
            Params = new JsonObject
            {
                ["notifications"] = new JsonObject { ["toolsListChanged"] = true },
                ["_meta"] = new JsonObject
                {
                    ["io.modelcontextprotocol/protocolVersion"] = "2026-07-28",
                    ["io.modelcontextprotocol/clientCapabilities"] = new JsonObject()
                }
            }
        };
        var listening = client.SendRequestAsync(request, token);

        try
        {
            if (await events.Reader.ReadAsync(token) != "ready") return 1;
            var first = await client.ListToolsAsync(new ListToolsRequestParams(), token);
            if (first.NextCursor == null || !first.Tools.Any(t => t.Name == "edit_catalog"))
                return 1;
            Console.WriteLine($"First page: {string.Join(", ", first.Tools.Select(t => t.Name))}");

            async Task<bool> Edit(string action)
            {
                var fields = new Dictionary<string, object?> { ["action"] = action, ["name"] = "lab_reader" };
                if (action == "add") fields["member"] = "ReadAsync";
                var result = await client.CallToolAsync("edit_catalog", fields, cancellationToken: token);
                if (result.IsError == true || await events.Reader.ReadAsync(token) != "changed")
                    return false;
                int revision = result.StructuredContent!.Value.GetProperty("revision").GetInt32();
                var fresh = await client.ListToolsAsync(cancellationToken: token);
                Console.WriteLine($"Change received. Revision {revision}, tools {fresh.Count}");
                return fresh.Any(t => t.Name == "lab_reader") == (action == "add");
            }

            if (!await Edit("add")) return 1;
            try
            {
                var old = new ListToolsRequestParams { Cursor = first.NextCursor };
                await client.ListToolsAsync(old, token);
                return 1;
            }
            catch (McpProtocolException e) when (e.ErrorCode == McpErrorCode.InvalidParams)
            {
                Console.WriteLine("Old cursor refused (-32602)");
            }

            var input = new Dictionary<string, object?> { ["path"] = "fixtures/Atlas.dll" };
            var outside = new Dictionary<string, object?> { ["path"] = "fixtures-other/Atlas.dll" };
            var responses = await Task.WhenAll(
                client.CallToolAsync("lab_reader", input, cancellationToken: token).AsTask(),
                client.CallToolAsync("lab_reader", outside, cancellationToken: token).AsTask());
            var answer = responses[0];
            if (answer.IsError == true || responses[1].IsError != true) return 1;
            Console.WriteLine("Outside path refused.");
            var rows = answer.StructuredContent!.Value.GetProperty("declarations");
            foreach (var row in rows.EnumerateArray())
                Console.WriteLine(row.GetProperty("signature").GetString());
            if (rows.GetArrayLength() != 2 || !await Edit("remove")) return 1;

            try
            {
                await client.CallToolAsync("lab_reader", input, cancellationToken: token);
                return 1;
            }
            catch (McpProtocolException e) when (e.ErrorCode == McpErrorCode.InvalidParams)
            {
                Console.WriteLine("Removed name refused (-32602)");
                return 0;
            }
        }
        catch (OperationCanceledException) when (!stop.IsCancellationRequested)
        {
            Console.Error.WriteLine("Catalog check timed out.");
            return 3;
        }
        finally
        {
            watch.Cancel();
            try { await listening; }
            catch (OperationCanceledException) when (token.IsCancellationRequested) { }
        }
    }
}
