using Microsoft.VisualStudio.TestTools.UnitTesting;
using ModelContextProtocol;
using Serilog;

[TestClass]
public sealed class ProbeIndexTests
{
    [TestMethod]
    public void BothCatalogsExcludeTheRestrictedDescriptor()
    {
        using var log = new LoggerConfiguration().CreateLogger();
        var index = new ProbeIndex(new SearchTools(new MemoryStore([]), log));
        var match = index.Find("ReadAsync").Items.Single();
        Assert.AreEqual("op_317", match.Id);
        Assert.IsEmpty(index.Find("Read317").Items);
        var pages = index.Present(true);
        var names = new HashSet<string>();
        string? cursor = null;
        do
        {
            var page = pages.Page(cursor);
            Assert.HasCount(50, page.Tools);
            foreach (var tool in page.Tools) Assert.IsTrue(names.Add(tool.Name));
            cursor = page.NextCursor;
        } while (cursor is not null);

        Assert.HasCount(500, names);
        Assert.IsTrue(names.Contains(match.Id));
        Assert.IsFalse(names.Contains("op_000"));
        Assert.HasCount(2, index.Present(false).Page(null).Tools);
    }

    [TestMethod]
    public void DenialPrecedesFileAccess()
    {
        using var log = new LoggerConfiguration().CreateLogger();
        var index = new ProbeIndex(new SearchTools(new NeverOpen(), log));
        foreach (var (id, revision) in new[] { ("op_317", 0), ("op_999", 1), ("op_000", 1) })
            Assert.ThrowsExactly<McpException>(() => index.Invoke(id, revision, "fixtures/Atlas.dll"));
    }

    private sealed class NeverOpen : IAssemblyStore
    {
        public IReadOnlyList<string> List() => [];
        public Stream OpenRead(string path) => throw new InvalidOperationException("Unexpected file access.");
    }
}
