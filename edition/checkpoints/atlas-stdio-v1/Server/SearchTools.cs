using Inspection;
using ModelContextProtocol;
using Serilog;

// Preserve the declaring type, name and signature for every match.
public sealed record SearchResult(IReadOnlyList<ApiDeclaration> Declarations);
public sealed class SearchTools(SampleAccess access, ILogger log)
{
    public SearchResult SearchApi(string path, string nameContains)
    {
        if (string.IsNullOrWhiteSpace(nameContains))
        {
            throw new McpException("Supply a name fragment.");
        }
        log.Information("Starting search_api");
        using var assembly = access.OpenRead(path);
        var declarations = AssemblyMetadata.Search(assembly, nameContains);
        log.Information("Matches: {Count}", declarations.Count);
        var result = new SearchResult(declarations);
        return result;
    }
}
