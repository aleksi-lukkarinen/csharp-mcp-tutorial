namespace Inspection;

// The scanner depends on an admitted directory snapshot and a readable, admitted file stream.
public interface IAssemblyTree
{
    IReadOnlyList<string> Roots { get; }
    DirectorySnapshot ListChildren(string path, int maxEntries);
    Stream OpenRead(string path);
}

public sealed record AssemblyTreeEntry(string Path, bool IsDirectory);
public sealed record DirectorySnapshot(IReadOnlyList<AssemblyTreeEntry> Entries, bool Complete);
public sealed record AssemblyIdentity(string Name, string AssemblyVersion, string? TargetFramework);
public sealed record AssemblyCandidate(string Path, string Name, string AssemblyVersion, string? TargetFramework);
public sealed record AssemblySearchResult(
    IReadOnlyList<AssemblyCandidate> Assemblies, bool Complete, string? Reason, int AssembliesInspected, int RootCount);
public sealed record AssemblyInspectionResult(
    AssemblyCandidate Assembly, IReadOnlyList<ApiDeclaration> Declarations, bool Complete, string? Reason);

public sealed class AssemblyScanner(IAssemblyTree tree)
{
    private const int MaxResults = 50;
    private const int MaxDeclarations = 100;
    private const int MaxEntriesPerDirectory = 256;
    private const int MaxEntriesVisited = 4096;
    private const int MaxDepth = 32;

    public AssemblySearchResult Find(string nameContains)
    {
        ArgumentException.ThrowIfNullOrWhiteSpace(nameContains);
        var matches = new List<AssemblyCandidate>();
        var pending = new Stack<(AssemblyTreeEntry Entry, int Depth)>();
        IReadOnlyList<string> roots = tree.Roots;
        foreach (string root in roots.Reverse())
        {
            pending.Push((new AssemblyTreeEntry(root, IsDirectory: true), 0));
        }

        int visited = 0;
        int inspected = 0;
        while (pending.TryPop(out var next))
        {
            if (++visited > MaxEntriesVisited || next.Depth > MaxDepth)
            {
                return Finish("work_limit");
            }

            string path = next.Entry.Path;
            if (next.Entry.IsDirectory)
            {
                DirectorySnapshot children = tree.ListChildren(path, MaxEntriesPerDirectory);
                if (!children.Complete)
                {
                    return Finish("work_limit");
                }

                foreach (AssemblyTreeEntry child in children.Entries.OrderByDescending(entry => entry.Path, StringComparer.Ordinal))
                {
                    pending.Push((child, next.Depth + 1));
                }

                continue;
            }

            if (!string.Equals(Path.GetExtension(path), ".dll", StringComparison.OrdinalIgnoreCase) ||
                !Path.GetFileNameWithoutExtension(path).Contains(nameContains, StringComparison.OrdinalIgnoreCase))
            {
                continue;
            }

            if (matches.Count == MaxResults)
            {
                return Finish("result_limit");
            }

            using Stream assembly = tree.OpenRead(path);
            matches.Add(Identify(path, assembly));
            inspected++;
        }

        return Finish(null);

        AssemblySearchResult Finish(string? reason) => new(matches, reason is null, reason, inspected, roots.Count);
    }

    public AssemblyInspectionResult Inspect(string path)
    {
        string fullPath = Path.GetFullPath(path);
        using Stream assembly = tree.OpenRead(fullPath);
        AssemblyCandidate identity = Identify(fullPath, assembly);
        assembly.Position = 0;
        IReadOnlyList<ApiDeclaration> declarations = AssemblyMetadata.Search(assembly, "");
        bool complete = declarations.Count <= MaxDeclarations;
        return new(identity, declarations.Take(MaxDeclarations).ToArray(), complete, complete ? null : "result_limit");
    }

    private static AssemblyCandidate Identify(string path, Stream assembly)
    {
        AssemblyIdentity identity = AssemblyMetadata.ReadIdentity(assembly);
        return new(path, identity.Name, identity.AssemblyVersion, identity.TargetFramework);
    }
}
