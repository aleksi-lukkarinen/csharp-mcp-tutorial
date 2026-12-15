using ModelContextProtocol;

public interface IAssemblyStore
{
    IReadOnlyList<string> List();
    Stream OpenRead(string path);
}

public sealed class DirectoryStore : IAssemblyStore
{
    public const int Limit = 32;
    private const int MaxBytes = 4 * 1024 * 1024;
    private readonly SortedDictionary<string, string> files = new(StringComparer.Ordinal);

    public DirectoryStore(IEnumerable<string> roots)
    {
        var labels = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        int entries = 0;
        foreach (var location in roots)
        {
            var root = new DirectoryInfo(location);
            if (root.Parent is null || !labels.Add(root.Name))
            {
                throw new IOException("Give each sample folder a distinct name.");
            }
            CheckDirectory(root);
            Visit(root, root.Name, 0);
        }

        void Visit(DirectoryInfo folder, string prefix, int depth)
        {
            if (depth > 8) throw new IOException("Sample tree too deep.");
            foreach (var entry in folder.EnumerateFileSystemInfos())
            {
                if (++entries > 160) throw new IOException("Too many entries.");
                CheckEntry(entry);
                var key = prefix + "/" + entry.Name;
                if (entry is DirectoryInfo sub)
                {
                    Visit(sub, key, depth + 1);
                }
                else if (entry.Extension.Equals(".dll", StringComparison.OrdinalIgnoreCase))
                {
                    if (files.Count == Limit) throw new IOException("Too many assemblies.");
                    if (((FileInfo)entry).Length > MaxBytes) throw new IOException("File too large.");
                    files.Add(key, entry.FullName);
                }
            }
        }
    }

    private static void CheckEntry(FileSystemInfo entry)
    {
        if ((entry.Attributes & FileAttributes.ReparsePoint) != 0)
        {
            throw new IOException("Linked entries are outside this exercise.");
        }
    }

    private static void CheckDirectory(DirectoryInfo? folder)
    {
        for (; folder is not null; folder = folder.Parent) CheckEntry(folder);
    }

    public IReadOnlyList<string> List() => files.Keys.ToArray();

    public Stream OpenRead(string path)
    {
        if (!files.TryGetValue(path, out var physical))
        {
            throw new McpException("Choose a listed assembly.");
        }
        try
        {
            var file = new FileInfo(physical);
            CheckDirectory(file.Directory);
            CheckEntry(file);
            var input = file.OpenRead();
            try
            {
                if (input.Length > MaxBytes) throw new IOException();
                return input;
            }
            catch
            {
                input.Dispose();
                throw;
            }
        }
        catch (Exception ex) when (ex is IOException or UnauthorizedAccessException)
        {
            throw new McpException("Cannot read the listed sample.");
        }
    }
}
