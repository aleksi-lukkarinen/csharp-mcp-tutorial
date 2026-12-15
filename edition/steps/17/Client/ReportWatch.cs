using System.Text.Json.Nodes;
using System.Threading.Channels;
using ModelContextProtocol.Client;
using ModelContextProtocol.Protocol;

public static class ReportWatch
{
    public static async Task<int> Run(McpClient client, CancellationToken stop)
    {
        using var lifetime = CancellationTokenSource.CreateLinkedTokenSource(stop);
        lifetime.CancelAfter(TimeSpan.FromSeconds(20));
        var token = lifetime.Token;
        var cache = new ReportCache(client, () => TimeSpan.Zero);
        await ReportDemo.Save(client, "ReadAsync");
        int before = await cache.Count(token);

        string id = Guid.NewGuid().ToString("N");
        var events = Channel.CreateUnbounded<string>();
        ValueTask Record(JsonRpcNotification note, CancellationToken cancellation)
        {
            var data = note.Params;
            if (data?["_meta"]?["io.modelcontextprotocol/subscriptionId"]?.ToString() == id)
            {
                if (note.Method == NotificationMethods.ResourceListChangedNotification)
                    events.Writer.TryWrite("changed");
                else if (data?["notifications"]?["resourcesListChanged"]?.GetValue<bool>() == true)
                    events.Writer.TryWrite("ready");
                else
                    events.Writer.TryWrite("unavailable");
            }
            return ValueTask.CompletedTask;
        }

        await using var ack = client.RegisterNotificationHandler(
            NotificationMethods.SubscriptionsAcknowledgedNotification, Record);
        await using var change = client.RegisterNotificationHandler(
            NotificationMethods.ResourceListChangedNotification, Record);
        var request = new JsonRpcRequest
        {
            Id = new RequestId(id),
            Method = RequestMethods.SubscriptionsListen,
            Params = new JsonObject
            {
                ["_meta"] = new JsonObject
                {
                    ["io.modelcontextprotocol/protocolVersion"] = "2026-07-28",
                    ["io.modelcontextprotocol/clientCapabilities"] = new JsonObject()
                },
                ["notifications"] = new JsonObject { ["resourcesListChanged"] = true }
            }
        };
        var listen = client.SendRequestAsync(request, token);
        try
        {
            if (await events.Reader.ReadAsync(token) != "ready") return 1;
            Console.WriteLine($"Acknowledged {id}");
            await ReportDemo.Save(client, "NoSuchMember");
            if (await events.Reader.ReadAsync(token) != "changed") return 1;
            cache.Invalidate();
            int after = await cache.Count(token);
            Console.WriteLine($"List changed at 0 seconds: {before} to {after}");
            return after == before + 1 ? 0 : 1;
        }
        catch (OperationCanceledException) when (!stop.IsCancellationRequested)
        {
            Console.Error.WriteLine("No confirmed update before the deadline.");
            return 3;
        }
        finally
        {
            lifetime.Cancel();
            try { await listen; }
            catch (OperationCanceledException) when (token.IsCancellationRequested) { }
        }
    }
}
