using System.Runtime.InteropServices;
using System.Text;
using Microsoft.Win32.SafeHandles;

namespace Inspection;

internal static class NativePaths
{
    private const int LinuxPathOnly = 0x200000;
    private const int LinuxNonBlocking = 0x800;
    private const int LinuxCloseOnExec = 0x80000;
    private const int LinuxEmptyPath = 0x1000;
    private const uint LinuxStatType = 1;
    private const int TypeMask = 0xF000;
    private const int RegularFile = 0x8000;
    private const int Directory = 0x4000;

    public static SafeFileHandle OpenRoot(string path)
    {
        if (OperatingSystem.IsWindows())
        {
            const uint readAttributes = 0x80;
            const uint shareReadWrite = 3;
            const uint openExisting = 3;
            const uint backupSemantics = 0x02000000;
            SafeFileHandle handle = CreateFileW(path, readAttributes, shareReadWrite,
                IntPtr.Zero, openExisting, backupSemantics, IntPtr.Zero);
            if (handle.IsInvalid || !GetFileInformationByHandleEx(handle, 0, out FileBasicInfo info, 40) ||
                (info.Attributes & 0x10) == 0)
            {
                handle.Dispose();
                throw new IOException("Unable to open the configured assembly directory.");
            }

            return handle;
        }

        return OpenLinux(path, LinuxPathOnly, Directory);
    }

    public static SafeFileHandle OpenFile(string path)
    {
        if (OperatingSystem.IsWindows())
        {
            SafeFileHandle handle = File.OpenHandle(path, FileMode.Open, FileAccess.Read, FileShare.Read);
            if (GetFileType(handle) != 1)
            {
                handle.Dispose();
                throw new UnauthorizedAccessException("The selected DLL must be a regular file.");
            }

            return handle;
        }

        // A FIFO can otherwise block before the policy can inspect the opened object.
        return OpenLinux(path, LinuxNonBlocking, RegularFile);
    }

    public static string GetFinalPath(SafeFileHandle handle)
    {
        if (OperatingSystem.IsWindows())
        {
            uint needed = GetFinalPathNameByHandleW(handle, null, 0, 0);
            if (needed == 0 || needed > 32768)
            {
                throw new UnauthorizedAccessException("The final DLL path could not be verified.");
            }

            var path = new StringBuilder((int)needed);
            uint written = GetFinalPathNameByHandleW(handle, path, needed, 0);
            if (written == 0 || written >= needed)
            {
                throw new UnauthorizedAccessException("The final DLL path could not be verified.");
            }

            string final = path.ToString();
            if (!final.StartsWith(@"\\?\", StringComparison.Ordinal) || final.Length < 7)
            {
                throw new UnauthorizedAccessException("The selected filesystem must be a local drive.");
            }

            // Volume names reported for remote paths start with UNC, so they fail the drive root check.
            RequireLocalDrive(final[4..7]);
            return Path.TrimEndingDirectorySeparator(final);
        }

        string? link = new FileInfo(GetDescriptorPath(handle)).LinkTarget;
        if (link is null || !Path.IsPathFullyQualified(link) || link.EndsWith(" (deleted)", StringComparison.Ordinal))
        {
            throw new UnauthorizedAccessException("The final DLL path could not be verified.");
        }

        return Path.TrimEndingDirectorySeparator(link);
    }

    public static string GetDescriptorPath(SafeFileHandle handle) =>
        $"/proc/self/fd/{handle.DangerousGetHandle().ToInt64()}";

    public static void RequireLocalDrive(string root)
    {
        if (root.Length != 3 || !char.IsAsciiLetter(root[0]) || root[1] != ':' || root[2] != '\\' ||
            GetDriveTypeW(root) is not (2 or 3 or 5 or 6))
        {
            throw new UnauthorizedAccessException("The selected filesystem must be a local drive.");
        }
    }

    private static SafeFileHandle OpenLinux(string path, int flags, int expectedType)
    {
        if (!OperatingSystem.IsLinux())
        {
            throw new PlatformNotSupportedException("The assembly path policy requires Windows or Linux.");
        }

        int fd = open(path, flags | LinuxCloseOnExec);
        if (fd < 0)
        {
            int error = Marshal.GetLastPInvokeError();
            throw error is 1 or 13
                ? new UnauthorizedAccessException("The selected filesystem path could not be opened.")
                : new IOException($"The selected filesystem path could not be opened (errno {error}).");
        }

        var handle = new SafeFileHandle((IntPtr)fd, ownsHandle: true);
        try
        {
            if (statx(fd, "", LinuxEmptyPath, LinuxStatType, out Statx info) != 0 ||
                (info.Mask & LinuxStatType) == 0 || (info.Mode & TypeMask) != expectedType)
            {
                throw new UnauthorizedAccessException("The opened filesystem object has an unexpected type.");
            }

            if (fstatfs(fd, out StatFs filesystem) != 0 || !IsLocalFilesystem(filesystem.Type))
            {
                throw new UnauthorizedAccessException("The selected filesystem could not be verified as local.");
            }

            return handle;
        }
        catch
        {
            handle.Dispose();
            throw;
        }
    }

    // Allow known local filesystem formats. Unidentified filesystems fail closed.
    private static bool IsLocalFilesystem(nint type) => unchecked((uint)type) is
        0xEF53 or       // ext2, ext3, ext4
        0x58465342 or   // XFS
        0x9123683E or   // Btrfs
        0x794C7630 or   // OverlayFS
        0x01021994 or   // tmpfs
        0x858458F6 or   // ramfs
        0x2FC12FC1 or   // ZFS
        0x73717368 or   // SquashFS
        0x4D44 or       // FAT
        0x2011BAB0 or   // exFAT
        0x5346544E;     // NTFS

    [StructLayout(LayoutKind.Explicit, Size = 256)]
    private struct StatFs
    {
        [FieldOffset(0)] public nint Type;
    }

    [StructLayout(LayoutKind.Explicit, Size = 256)]
    private struct Statx
    {
        [FieldOffset(0)] public uint Mask;
        [FieldOffset(28)] public ushort Mode;
    }

    [StructLayout(LayoutKind.Explicit, Size = 40)]
    private struct FileBasicInfo
    {
        [FieldOffset(32)] public uint Attributes;
    }

    [DllImport("libc", SetLastError = true)]
    private static extern int open([MarshalAs(UnmanagedType.LPUTF8Str)] string path, int flags);

    [DllImport("libc", SetLastError = true)]
    private static extern int statx(int fd, [MarshalAs(UnmanagedType.LPUTF8Str)] string path,
        int flags, uint mask, out Statx info);

    [DllImport("libc", SetLastError = true)]
    private static extern int fstatfs(int fd, out StatFs filesystem);

    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, ExactSpelling = true)]
    private static extern uint GetDriveTypeW(string root);

    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, ExactSpelling = true, SetLastError = true)]
    private static extern SafeFileHandle CreateFileW(string path, uint access, uint share,
        IntPtr security, uint disposition, uint flags, IntPtr template);

    [DllImport("kernel32.dll", SetLastError = true)]
    [return: MarshalAs(UnmanagedType.Bool)]
    private static extern bool GetFileInformationByHandleEx(SafeFileHandle handle,
        int infoClass, out FileBasicInfo info, uint size);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern uint GetFileType(SafeFileHandle handle);

    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, ExactSpelling = true, SetLastError = true)]
    private static extern uint GetFinalPathNameByHandleW(SafeFileHandle handle,
        StringBuilder? path, uint size, uint flags);
}
