using Inspection;
using ModelContextProtocol;
using Serilog;

public sealed record SearchResult(IReadOnlyList<ApiDeclaration> Declarations);
public sealed record Candidates(IReadOnlyList<string> Paths);
public sealed record SelectedAssembly(string Path, AssemblyIdentity Identity);

public sealed class SearchTools(IAssemblyStore store, ILogger log)
{
    private static void Validate(string fragment)
    {
        if (string.IsNullOrWhiteSpace(fragment) || fragment.Length > 80)
        {
            throw new McpException("Use a nonblank fragment of at most 80 characters.");
        }
    }

    public Candidates FindAssemblies(string nameContains)
    {
        Validate(nameContains);
        var matches = store.List().Where(path =>
            Path.GetFileName(path).Contains(nameContains, StringComparison.OrdinalIgnoreCase));
        return new(matches.Take(DirectoryStore.Limit).ToArray());
    }

    public SelectedAssembly InspectAssembly(string path)
    {
        using var assembly = store.OpenRead(path);
        var identity = AssemblyMetadata.ReadIdentity(assembly);
        return new(path, identity);
    }

    public SearchResult SearchApi(string path, string nameContains)
    {
        Validate(nameContains);
        log.Information("Starting search_api");
        using var assembly = store.OpenRead(path);
        var declarations = AssemblyMetadata.Search(assembly, nameContains);
        if (declarations.Count > DirectoryStore.Limit)
        {
            throw new McpException("Narrow the search.");
        }
        log.Information("Matches: {Count}", declarations.Count);
        return new(declarations);
    }
}
