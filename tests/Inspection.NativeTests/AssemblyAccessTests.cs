using System.Diagnostics;
using Microsoft.VisualStudio.TestTools.UnitTesting;

namespace Inspection.NativeTests;

[TestClass]
[TestCategory("NativeFilesystem")]
public sealed class AssemblyAccessTests
{
    [TestMethod]
    public void ReadsAllowedFilesUnderBothRoots()
    {
        using var fixture = new Files();
        var access = new AssemblyAccess([fixture.First, fixture.Second]);
        string first = fixture.Write(fixture.First, 1);
        string second = fixture.Write(fixture.Second, 2);

        using FileStream firstHandle = access.OpenRead(first);
        using FileStream secondHandle = access.OpenRead(second);

        Assert.AreEqual(1, firstHandle.ReadByte());
        Assert.AreEqual(2, secondHandle.ReadByte());
    }

    [TestMethod]
    public void RefusesSiblingPrefixAndOtherOutsideRoots()
    {
        using var fixture = new Files();
        var access = new AssemblyAccess([fixture.First]);

        Assert.ThrowsExactly<UnauthorizedAccessException>(() =>
            access.OpenRead(fixture.Write(fixture.Sibling, 3)));
        Assert.ThrowsExactly<UnauthorizedAccessException>(() =>
            access.OpenRead(fixture.Write(fixture.Second, 4)));
    }

    [TestMethod]
    public void RefusesLinkToOutsideDirectory()
    {
        using var fixture = new Files();
        var access = new AssemblyAccess([fixture.First]);
        fixture.Write(fixture.Second, 5);
        string inside = fixture.Write(fixture.First, 8);
        string link = Path.Combine(fixture.First, "outside");

        if (OperatingSystem.IsWindows())
        {
            // A directory junction does not require the symlink privilege.
            var start = new ProcessStartInfo("cmd.exe") { UseShellExecute = false };
            start.ArgumentList.Add("/d");
            start.ArgumentList.Add("/c");
            start.ArgumentList.Add("mklink");
            start.ArgumentList.Add("/J");
            start.ArgumentList.Add(link);
            start.ArgumentList.Add(fixture.Second);
            using Process process = Process.Start(start)!;
            Assert.IsTrue(process.WaitForExit(10_000), "Creating the test junction timed out.");
            Assert.AreEqual(0, process.ExitCode, "The test junction was not created.");
        }
        else
        {
            Directory.CreateSymbolicLink(link, fixture.Second);
        }

        try
        {
            Assert.ThrowsExactly<UnauthorizedAccessException>(() => access.OpenRead(Path.Combine(link, "Test.dll")));
            Assert.ThrowsExactly<UnauthorizedAccessException>(() => access.ListChildren(link, maxEntries: 10));
            CollectionAssert.AreEqual(new[] { inside }, access.ListChildren(fixture.First, maxEntries: 10).Entries.Select(entry => entry.Path).ToArray());
        }
        finally
        {
            Directory.Delete(link);
        }
    }

    [TestMethod]
    public void ReadsBytesFromTheAdmittedHandle()
    {
        if (!OperatingSystem.IsLinux())
        {
            Assert.Inconclusive("Linux allows replacing the name of the open file for this check.");
        }

        using var fixture = new Files();
        var access = new AssemblyAccess([fixture.First]);
        string path = fixture.Write(fixture.First, 6);
        using FileStream handle = access.OpenRead(path);

        File.Move(path, Path.Combine(fixture.First, "original.dll"));
        fixture.Write(fixture.First, 7);

        Assert.AreEqual(6, handle.ReadByte());
        using FileStream replacement = access.OpenRead(path);
        Assert.AreEqual(7, replacement.ReadByte());
    }

    private sealed class Files : IDisposable
    {
        private readonly string _directory = Directory.CreateTempSubdirectory("inspector-").FullName;

        public string First => Directory.CreateDirectory(Path.Combine(_directory, "root")).FullName;
        public string Second => Directory.CreateDirectory(Path.Combine(_directory, "other")).FullName;
        public string Sibling => Directory.CreateDirectory(Path.Combine(_directory, "root-sibling")).FullName;

        public string Write(string directory, byte value)
        {
            string path = Path.Combine(directory, "Test.dll");
            File.WriteAllBytes(path, [value]);
            return path;
        }

        public void Dispose() => Directory.Delete(_directory, recursive: true);
    }
}
