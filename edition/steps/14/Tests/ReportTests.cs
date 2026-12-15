using Microsoft.VisualStudio.TestTools.UnitTesting;
using ModelContextProtocol;
using ModelContextProtocol.Protocol;

[TestClass]
public sealed class ReportTests
{
    [TestMethod]
    public void ANewShelfDoesNotInheritPublishedReports()
    {
        var file = Path.Combine(AppContext.BaseDirectory, "../../../../fixtures/Atlas.dll");
        var store = new MemoryStore(new() { ["fixtures/Atlas.dll"] = File.ReadAllBytes(file) });
        var first = new ReportShelf(store);
        var result = first.Save("ReadAsync");
        var link = result.Content.OfType<ResourceLinkBlock>().Single();
        Assert.AreEqual("atlas://reports/1", link.Uri);
        Assert.AreEqual(3, first.Published.Count);
        Assert.AreEqual(2, new ReportShelf(store).Published.Count);
        for (int i = 0; i < 3; i++) first.Save("NoSuchMember");
        Assert.ThrowsExactly<McpException>(() => first.Save("ReadAsync"));
        Assert.AreEqual(6, first.Published.Count);
    }
}
