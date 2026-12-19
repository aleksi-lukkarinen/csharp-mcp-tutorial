using ModelContextProtocol;
using ModelContextProtocol.Protocol;
using ModelContextProtocol.Server;

if (args is not ["reader" or "visitor"]) return 2;
var catalog = new ReferenceCatalog(args[0] == "reader");
var options = new McpServerOptions
{
    ServerInfo = new() { Name = "atlas-reference", Version = "1.0" },
    ToolCollection =
    [
        McpServerTool.Create(catalog.Lookup, new()
        {
            Name = "search_api", UseStructuredContent = true,
            Description = "Read the training publisher’s reference entry for a version."
        }),
        McpServerTool.Create(catalog.Withdraw, new()
        {
            Name = "withdraw", Description = "End reference access for this practice child."
        })
    ]
};

options.Filters.Request.ListToolsFilters.Add(next => async (request, token) =>
{
    var page = await next(request, token);
    page.CacheScope = CacheScope.Private;
    page.TimeToLive = TimeSpan.FromMinutes(2);
    if (!catalog.Allowed) page.Tools = [];
    return page;
});
await using var peer = McpServer.Create(new StdioServerTransport(options), options);
await peer.RunAsync();
return 0;

sealed record Entry(string Package, string Version, string Framework, string Member, string Signature);

sealed class ReferenceCatalog(bool allow)
{
    private volatile bool allowed = allow;
    public bool Allowed => allowed;

    public string Withdraw()
    {
        allowed = false;
        return "Access ended";
    }

    public Entry Lookup(string package, string version, string framework, string member)
    {
        if (!allowed) throw new McpException("Reference access ended.");
        if ((package, version, framework, member) !=
            ("Atlas", "1.1.0", "net10.0", "Atlas.Reader.ReadAsync"))
            throw new McpException("No reference for this selection.");
        return new(package, version, framework, member, "ReadAsync(string, CancellationToken)");
    }
}
