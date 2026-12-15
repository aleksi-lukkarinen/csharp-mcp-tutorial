using ModelContextProtocol;
using ModelContextProtocol.Server;

public sealed record Candidate(string Id, string Member, int Revision);
public sealed record Suggestions(IReadOnlyList<Candidate> Items);

public sealed class ProbeIndex(SearchTools search)
{
    private const int Revision = 1;
    private readonly Probe[] publicRows = Enumerable.Range(1, 500)
        .Select(i => new Probe($"op_{i:D3}", i == 317 ? "ReadAsync" : $"Read{i:D3}"))
        .ToArray();

    // A real descriptor excluded from both public presentations.
    private readonly Probe restricted = new("op_000", "ReadAsync");

    public Suggestions Find(string query)
    {
        if (string.IsNullOrWhiteSpace(query) || query.Length > 80)
            throw new McpException("Supply a short member name.");
        return new(publicRows.Where(p => p.Member.Equals(query, StringComparison.Ordinal))
            .Select(p => new Candidate(p.Name, p.Member, Revision)).ToArray());
    }

    public SearchResult Invoke(string id, int revision, string path)
    {
        if (revision != Revision) throw new McpException("Search again.");
        var selected = id == restricted.Name ? restricted : publicRows.FirstOrDefault(p => p.Name == id);
        if (selected is null || selected == restricted)
            throw new McpException("Operation unavailable.");
        return search.SearchApi(path, selected.Member);
    }

    public ToolPages Present(bool eager)
    {
        if (eager) return new ToolPages(publicRows.Select(p => p.Bind(search)), 50);

        var find = McpServerTool.Create(Find, new()
        {
            Name = "search_operations", UseStructuredContent = true,
            Description = "Find permitted operations by exact member name."
        });
        var invoke = McpServerTool.Create(Invoke, new()
        {
            Name = "invoke_operation", UseStructuredContent = true,
            Description = "Run a selected operation using its id, revision and admitted path."
        });
        return new ToolPages([find, invoke], 50);
    }
}
