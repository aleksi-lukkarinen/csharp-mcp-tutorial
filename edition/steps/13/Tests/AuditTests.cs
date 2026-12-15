using Inspection;
using Microsoft.VisualStudio.TestTools.UnitTesting;

[TestClass]
public sealed class AuditTests
{
    [TestMethod]
    public void FailureStopsBeforeTheThirdFile()
    {
        IAssemblyStore tree = new MemoryStore(new()
        {
            ["a.dll"] = [1], ["b.dll"] = [2], ["c.dll"] = [3]
        });
        var broken = new FailSecond(tree);
        var report = AuditTools.Collect(broken, tree.List(), 10, Read, CancellationToken.None);
        Assert.AreEqual("read-error", report.Status);
        Assert.AreEqual(1, report.Completed);
        Assert.AreEqual("b.dll", report.StoppedAt);
        Assert.AreEqual(2, broken.Attempts);
        Assert.AreEqual("1", report.Rows.Single().Signature);

        var full = AuditTools.Collect(tree, tree.List(), 3, Read, CancellationToken.None);
        Assert.AreEqual("complete", full.Status);
        Assert.AreEqual(3, full.Completed);
        var cut = AuditTools.Collect(tree, tree.List(), 2, Read, CancellationToken.None);
        Assert.AreEqual("truncated", cut.Status);
        Assert.AreEqual(2, cut.Completed);
        Assert.AreEqual("c.dll", cut.StoppedAt);
    }

    private static IReadOnlyList<ApiDeclaration> Read(Stream stream) =>
        [new("Example", "Example", stream.ReadByte().ToString())];
}
