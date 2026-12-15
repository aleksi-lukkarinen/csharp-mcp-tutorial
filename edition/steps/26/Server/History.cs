using Inspection;
using ModelContextProtocol;

public sealed record AssetFact(string Version, string Path, AssemblyIdentity? Identity,
    string Status, bool Complete);
public sealed record Series(string Package, string Framework, string Signature,
    IReadOnlyList<AssetFact> Rows, bool Complete);

public sealed class History(IAssemblyStore store)
{
    public const string Target = "System.Threading.Tasks.Task<System.String> " +
        "ReadAsync(System.String path, System.Threading.CancellationToken cancellationToken)";

    public static bool Matches(ApiDeclaration item) =>
        item.DeclaringType == "Atlas.Reader" && item.Name == "ReadAsync" && item.Signature == Target;

    public static Series Summarize(string framework, IReadOnlyList<AssetFact> rows) =>
        new("Atlas", framework, Target, rows, rows.Count == 4 && rows.All(r => r.Complete));

    public Series Find(string package, string framework)
    {
        if (package != "Atlas" || framework is not ("net10.0" or "net9.0"))
            throw new McpException("Choose Atlas and a training target.");

        var rows = new List<AssetFact>();
        foreach (var version in new[] { "1.0.0", "1.1.0", "1.2.0", "1.3.0" })
        {
            var row = Inspect(version, framework);
            rows.Add(row);
            if (row.Status == "unreadable") break;
        }
        return Summarize(framework, rows);
    }

    public static bool Permitted(string version) =>
        version is "1.0.0" or "1.1.0" or "1.2.0" or "1.3.0";

    public AssetFact Inspect(string version, string framework)
    {
        if (!Permitted(version) || framework is not ("net10.0" or "net9.0"))
            throw new McpException("Choose a training version and target.");
        var admitted = store.List();
        var folder = $"fixtures/cache/atlas/{version}/";
        var asset = $"{folder}lib/{framework}/Atlas.dll";
        if (!admitted.Contains(asset, StringComparer.Ordinal))
        {
            bool other = admitted.Any(p => p.StartsWith(folder, StringComparison.Ordinal));
            return new(version, asset, null, other ? "target unavailable" : "unobserved", false);
        }

        try
        {
            using var input = store.OpenRead(asset);
            var identity = AssemblyMetadata.ReadIdentity(input);
            var expected = framework == "net10.0" ? ".NETCoreApp,Version=v10.0" : ".NETCoreApp,Version=v9.0";
            if (identity.Name != "Atlas" || identity.TargetFramework != expected)
            {
                return new(version, asset, identity, "different asset", false);
            }

            input.Position = 0;
            var methods = AssemblyMetadata.Search(input, "ReadAsync");
            var status = methods.Any(Matches) ? "found" : "absent";
            return new(version, asset, identity, status, true);
        }
        catch (Exception ex) when (ex is IOException or BadImageFormatException or McpException)
        {
            return new(version, asset, null, "unreadable", false);
        }
    }
}
