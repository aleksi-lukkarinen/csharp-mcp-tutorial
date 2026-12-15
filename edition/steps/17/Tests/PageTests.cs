using Microsoft.VisualStudio.TestTools.UnitTesting;
using ModelContextProtocol;
using ModelContextProtocol.Protocol;

[TestClass]
public sealed class PageTests
{
    [TestMethod]
    public void AContinuationStillDescribesTheOriginalList()
    {
        var index = new ReportPages();
        var rows = Enumerable.Range(1, 4)
            .Select(i => new Resource { Uri = $"atlas://reports/{i}", Name = $"Report {i}" })
            .ToList();
        var first = index.First(rows);
        Assert.IsNotNull(first.NextCursor);
        rows.Add(new() { Uri = "atlas://reports/5", Name = "Report 5" });
        var old = index.Continue(first.NextCursor);
        Assert.AreEqual(2, old.Resources.Count);
        Assert.IsNull(old.NextCursor);
        Assert.ThrowsExactly<McpProtocolException>(() => index.Continue("invalid"));
    }
}
