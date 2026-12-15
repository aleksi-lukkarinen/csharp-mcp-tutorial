using Inspection;
using ModelContextProtocol;

public sealed record AuditHit(string Path, string Signature);
public sealed record AuditReport(string Status, int Completed, int Selected,
    IReadOnlyList<AuditHit> Rows, string? StoppedAt);

public sealed class FailSecond(IAssemblyStore inner) : IAssemblyStore
{
    public int Attempts { get; private set; }

    public IReadOnlyList<string> List() => inner.List();

    public Stream OpenRead(string path)
    {
        if (++Attempts == 2) throw new IOException("Controlled read failure.");
        return inner.OpenRead(path);
    }
}

public sealed class AuditTools(IAssemblyStore store)
{
    public AuditReport Audit(string nameContains, int take, bool failSecond, CancellationToken stop)
    {
        if (string.IsNullOrWhiteSpace(nameContains) || nameContains.Length > 80 ||
            take is < 1 or > DirectoryStore.Limit)
        {
            throw new McpException("Use a nonblank fragment and a row limit from 1 to 32.");
        }
        IAssemblyStore source = failSecond ? new FailSecond(store) : store;
        return Collect(source, ["copies/Atlas.dll", "fixtures/Atlas.dll"], take,
            stream => AssemblyMetadata.Search(stream, nameContains), stop);
    }

    public static AuditReport Collect(IAssemblyStore source, IReadOnlyList<string> paths, int take,
        Func<Stream, IReadOnlyList<ApiDeclaration>> read, CancellationToken stop)
    {
        var rows = new List<AuditHit>();
        int completed = 0;
        foreach (var path in paths)
        {
            stop.ThrowIfCancellationRequested();
            try
            {
                using var stream = source.OpenRead(path);
                var declarations = read(stream);
                foreach (var item in declarations)
                {
                    if (rows.Count == take)
                    {
                        return new("truncated", completed, paths.Count, rows, path);
                    }
                    rows.Add(new(path, item.Signature));
                }
                completed++;
            }
            catch (Exception ex) when (ex is IOException or BadImageFormatException
                or UnauthorizedAccessException or McpException)
            {
                return new("read-error", completed, paths.Count, rows, path);
            }
        }
        return new("complete", completed, paths.Count, rows, null);
    }
}
