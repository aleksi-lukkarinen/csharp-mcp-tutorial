using System.Text.RegularExpressions;
using ModelContextProtocol;
using ModelContextProtocol.Server;

public sealed record CatalogChange(int Revision, string Action, string Name);

public sealed class PracticeCatalog
{
    private readonly SearchTools search;
    private readonly bool canEdit;
    public ToolPages Pages { get; }

    public PracticeCatalog(SearchTools search, bool canEdit)
    {
        this.search = search;
        this.canEdit = canEdit;
        List<McpServerTool> initial =
        [
            new Probe("lab_type", "Reader").Bind(search),
            new Probe("lab_none", "NoSuchMember").Bind(search)
        ];
        if (canEdit)
        {
            initial.Add(McpServerTool.Create(Edit, new()
            {
                Name = "edit_catalog",
                Description = "Add or remove a local practice preset for this process.",
                UseStructuredContent = true
            }));
        }
        Pages = new ToolPages(initial, pageSize: 2);
    }

    public CatalogChange Edit(string action, string name, string member = "")
    {
        if (!canEdit) throw new McpException("Editing disabled.");
        if (name is null || !Regex.IsMatch(name, @"\Alab_[a-z]{1,12}\z")
            || name is "lab_type" or "lab_none")
            throw new McpException("Use a new practice name.");

        McpServerTool? addition = action switch
        {
            "add" when member is "ReadAsync" or "Reader" or "NoSuchMember"
                => new Probe(name, member).Bind(search),
            "remove" when member == "" => null,
            _ => throw new McpException("Check the action and member.")
        };
        return new(Pages.Change(name, addition), action, name);
    }
}
