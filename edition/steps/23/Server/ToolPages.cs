using System.Collections.Immutable;
using ModelContextProtocol;
using ModelContextProtocol.Protocol;
using ModelContextProtocol.Server;

// A descriptor supplies data to one reviewed implementation.
public sealed record Probe(string Name, string Member)
{
    public McpServerTool Bind(SearchTools search)
    {
        SearchResult Run(string path) => search.SearchApi(path, Member);

        return McpServerTool.Create(Run, new()
        {
            Name = Name,
            Description = $"Find {Member} declarations in an admitted assembly.",
            UseStructuredContent = true
        });
    }
}

public sealed class ToolPages
{
    private sealed record Revision(int Number, string Key, ImmutableArray<Tool> Items);
    private readonly McpServerPrimitiveCollection<McpServerTool> live = [];
    private readonly object gate = new();
    private readonly int size;
    private Revision current;

    public ToolPages(IEnumerable<McpServerTool> initial, int pageSize)
    {
        ArgumentOutOfRangeException.ThrowIfNegativeOrZero(pageSize);
        size = pageSize;
        foreach (var item in initial) live.Add(item);
        current = Capture(1);
    }

    private Revision Capture(int number) => new(number, Guid.NewGuid().ToString("N"),
        live.Select(t => t.ProtocolTool).OrderBy(t => t.Name, StringComparer.Ordinal).ToImmutableArray());

    public ListToolsResult Page(string? cursor)
    {
        Revision view;
        lock (gate) view = current;

        int start = 0;
        if (cursor is not null)
        {
            start = size;
            while (start < view.Items.Length && cursor != $"{view.Key}-{start}")
                start += size;
            if (start >= view.Items.Length)
                throw new McpProtocolException("Restart the list.", McpErrorCode.InvalidParams);
        }
        int end = Math.Min(start + size, view.Items.Length);
        return new()
        {
            Tools = view.Items[start..end].ToArray(),
            NextCursor = end < view.Items.Length ? $"{view.Key}-{end}" : null
        };
    }

    public void Attach(McpServerOptions options)
    {
        options.ToolCollection = live;
        options.Filters.Request.ListToolsFilters.Add(next => (request, token) =>
            ValueTask.FromResult(Page(request.Params?.Cursor)));
    }

    public int Change(string name, McpServerTool? addition)
    {
        lock (gate)
        {
            using var batch = live.DeferChangedEvents();
            if (addition is not null)
            {
                if (live.Count >= 12 || !live.TryAdd(addition))
                    throw new McpException("Full catalog or duplicate name.");
            }
            else if (!live.TryGetPrimitive(name, out var item) || !live.Remove(item))
            {
                throw new McpException("Unknown tool.");
            }
            current = Capture(current.Number + 1);
            return current.Number;
        }
    }
}
