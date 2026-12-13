using System.IO.Enumeration;
using Microsoft.Win32.SafeHandles;

namespace Inspection;

// An application policy shared by all assembly reads. Paths are relative to the process cwd.
public sealed class AssemblyAccess : IAssemblyTree
{
    private readonly Root[] _roots;
    private static StringComparison LexicalComparison => OperatingSystem.IsWindows()
        ? StringComparison.OrdinalIgnoreCase
        : StringComparison.Ordinal;

    public AssemblyAccess(IEnumerable<string> roots)
    {
        ArgumentNullException.ThrowIfNull(roots);
        _roots = roots.Select(path =>
        {
            string fullPath = Normalize(path);
            using SafeFileHandle handle = NativePaths.OpenRoot(fullPath);
            return new Root(fullPath, NativePaths.GetFinalPath(handle));
        }).ToArray();

        if (_roots.Length == 0)
        {
            throw new ArgumentException("Configure at least one assembly root.", nameof(roots));
        }
    }

    public IReadOnlyList<string> Roots => Array.AsReadOnly(_roots.Select(root => root.Requested).ToArray());

    Stream IAssemblyTree.OpenRead(string path) => OpenRead(path);

    public FileStream OpenRead(string path)
    {
        string requested = Normalize(path);
        if (!string.Equals(Path.GetExtension(requested), ".dll", StringComparison.OrdinalIgnoreCase) ||
            !_roots.Any(root => IsChild(root.Requested, requested, LexicalComparison)))
        {
            throw Refused();
        }

        SafeFileHandle handle = NativePaths.OpenFile(requested);
        try
        {
            // Validate the name of the opened object. Read from this handle even if the request path changes.
            string final = NativePaths.GetFinalPath(handle);
            if (!string.Equals(Path.GetExtension(final), ".dll", StringComparison.OrdinalIgnoreCase) ||
                !_roots.Any(root => IsChild(root.Final, final, StringComparison.Ordinal)))
            {
                throw Refused();
            }

            return new FileStream(handle, FileAccess.Read);
        }
        catch
        {
            handle.Dispose();
            throw;
        }
    }

    public DirectorySnapshot ListChildren(string path, int maxEntries)
    {
        ArgumentOutOfRangeException.ThrowIfGreaterThan((uint)(maxEntries - 1), 9_999u);
        string requested = Normalize(path);
        if (!_roots.Any(root => IsAtOrUnder(root.Requested, requested, LexicalComparison)))
        {
            throw Refused();
        }

        using SafeFileHandle handle = NativePaths.OpenRoot(requested);
        string final = NativePaths.GetFinalPath(handle);
        if (!_roots.Any(root => IsAtOrUnder(root.Final, final, StringComparison.Ordinal)))
        {
            throw Refused();
        }

        // Scan one directory per call. Revalidate each child before descending or reading it.
        string enumerationPath = OperatingSystem.IsLinux() ? NativePaths.GetDescriptorPath(handle) : final;
        var options = new EnumerationOptions
        {
            AttributesToSkip = FileAttributes.ReparsePoint,
            IgnoreInaccessible = false
        };
        var entries = new FileSystemEnumerable<AssemblyTreeEntry>(enumerationPath,
            (ref FileSystemEntry entry) => new(Path.Combine(requested, entry.FileName.ToString()), entry.IsDirectory),
            options).Take(maxEntries + 1).ToArray();

        // A partial directory listing would depend on the filesystem's enumeration order.
        return entries.Length > maxEntries
            ? new DirectorySnapshot([], Complete: false)
            : new DirectorySnapshot(entries.OrderBy(entry => entry.Path, StringComparer.Ordinal).ToArray(), Complete: true);
    }

    private static bool IsAtOrUnder(string root, string path, StringComparison comparison) =>
        string.Equals(root, path, comparison) || IsChild(root, path, comparison);

    private static string Normalize(string path)
    {
        ArgumentException.ThrowIfNullOrWhiteSpace(path);
        if (OperatingSystem.IsWindows())
        {
            string windowsPath = path.Replace('/', '\\');
            if (windowsPath.StartsWith(@"\\?\", StringComparison.Ordinal) ||
                windowsPath.StartsWith(@"\\.\", StringComparison.Ordinal))
            {
                throw Refused();
            }
        }

        string fullPath = Path.GetFullPath(path);
        if (OperatingSystem.IsWindows())
        {
            string root = Path.GetPathRoot(fullPath)!;
            if (fullPath[root.Length..].Contains(':'))
            {
                // A Windows alternate data stream is outside the assembly-file contract.
                throw Refused();
            }

            NativePaths.RequireLocalDrive(root);
        }

        return Path.TrimEndingDirectorySeparator(fullPath);
    }

    private static bool IsChild(string root, string path, StringComparison comparison)
    {
        string prefix = Path.EndsInDirectorySeparator(root) ? root : root + Path.DirectorySeparatorChar;
        return path.StartsWith(prefix, comparison) && path.Length > prefix.Length;
    }

    private static UnauthorizedAccessException Refused() =>
        new("The selected path is outside the configured assembly roots or has an unsupported form.");

    private sealed record Root(string Requested, string Final);
}
