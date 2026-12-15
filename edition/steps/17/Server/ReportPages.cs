using ModelContextProtocol;
using ModelContextProtocol.Protocol;
using ModelContextProtocol.Server;

public sealed class ReportPages
{
    private readonly Dictionary<string, ListResourcesResult> saved = new();
    private readonly Queue<string> order = new();
    private readonly Lock gate = new();

    public ListResourcesResult First(IEnumerable<Resource> entries)
    {
        // Prepare the last page first so its predecessor can point to it.
        var chunks = entries.OrderBy(item => item.Uri, StringComparer.Ordinal).Chunk(2).ToArray();
        if (chunks.Length == 0) return new();
        lock (gate)
        {
            string? next = null;
            for (int i = chunks.Length - 1; i > 0; i--)
            {
                string key = Guid.NewGuid().ToString("N");
                saved.Add(key, new() { Resources = chunks[i], NextCursor = next });
                order.Enqueue(key);
                if (order.Count > 16) saved.Remove(order.Dequeue());
                next = key;
            }
            return new() { Resources = chunks[0], NextCursor = next };
        }
    }

    public ListResourcesResult Continue(string cursor)
    {
        lock (gate)
        {
            if (!saved.TryGetValue(cursor, out var page))
                throw new McpProtocolException("Restart the resource list.", McpErrorCode.InvalidParams);
            return new() { Resources = page.Resources, NextCursor = page.NextCursor };
        }
    }

    public void Attach(McpServerOptions options)
    {
        options.Filters.Request.ListResourcesFilters.Add(next => async (request, token) =>
        {
            if (request.Params?.Cursor is string key) return Continue(key);
            var all = await next(request, token);
            return First(all.Resources);
        });
    }
}
