using Microsoft.VisualStudio.TestTools.UnitTesting;

namespace Inspection.Tests;

[TestClass]
public sealed class AssemblyScannerTests
{
    [TestMethod]
    public void FindsSameNamedAssembliesInConfiguredRootOrder()
    {
        var tree = new FixtureTree();
        var scanner = new AssemblyScanner(tree);

        AssemblySearchResult result = scanner.Find("atlas");

        Assert.IsTrue(result.Complete);
        Assert.IsNull(result.Reason);
        Assert.AreEqual(2, result.AssembliesInspected);
        Assert.AreEqual(2, result.RootCount);
        CollectionAssert.AreEqual(new[] { tree.FirstAtlas, tree.SecondAtlas },
            result.Assemblies.Select(assembly => assembly.Path).ToArray());
        Assert.IsTrue(result.Assemblies.All(assembly => assembly.Name == "Atlas"));
        Assert.IsTrue(result.Assemblies.All(assembly => assembly.AssemblyVersion == "1.0.0.0"));
        Assert.IsTrue(result.Assemblies.All(assembly => assembly.TargetFramework == ".NETCoreApp,Version=v10.0"));
    }

    [TestMethod]
    public void InspectsOnlyTheSelectedAssemblyAndKeepsTheHandleForBothReads()
    {
        var tree = new FixtureTree();
        var scanner = new AssemblyScanner(tree);

        AssemblyInspectionResult result = scanner.Inspect(tree.SecondAtlas);

        Assert.AreEqual(tree.SecondAtlas, result.Assembly.Path);
        Assert.IsTrue(result.Complete);
        Assert.AreEqual(2, result.Declarations.Count(item => item.Name == "ReadAsync"));
        CollectionAssert.AreEqual(new[] { tree.SecondAtlas }, tree.Opened.ToArray());
    }

    [TestMethod]
    public void DirectoryLimitReturnsIncompleteRatherThanAbsence()
    {
        var tree = new FixtureTree { Truncated = true };
        var scanner = new AssemblyScanner(tree);

        AssemblySearchResult result = scanner.Find("atlas");

        Assert.IsFalse(result.Complete);
        Assert.AreEqual("work_limit", result.Reason);
        Assert.IsEmpty(result.Assemblies);
        Assert.IsEmpty(tree.Opened);
    }

    private sealed class FixtureTree : IAssemblyTree
    {
        private readonly string _first = Path.GetFullPath("fixture-one");
        private readonly string _second = Path.GetFullPath("fixture-two");

        public string FirstAtlas => Path.Combine(_first, "Atlas.dll");
        public string SecondAtlas => Path.Combine(_second, "Atlas.dll");
        public IReadOnlyList<string> Roots => [_first, _second];
        public List<string> Opened { get; } = [];
        public bool Truncated { get; init; }

        public DirectorySnapshot ListChildren(string path, int maxEntries) => Truncated
            ? new([], Complete: false)
            : new([new(Path.Combine(path, "Atlas.dll"), IsDirectory: false)], Complete: true);

        public Stream OpenRead(string path)
        {
            Opened.Add(path);
            return typeof(AssemblyScannerTests).Assembly.GetManifestResourceStream("Atlas.dll")
                ?? throw new InvalidOperationException("The built Atlas fixture was not embedded.");
        }
    }
}
