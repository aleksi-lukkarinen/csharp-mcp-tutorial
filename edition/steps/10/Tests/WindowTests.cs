using Microsoft.VisualStudio.TestTools.UnitTesting;

[TestClass]
public sealed class WindowTests
{
    [TestMethod]
    public void EachReportNeedsAnotherTwoSeconds()
    {
        var elapsed = TimeSpan.Zero;
        var window = new ReportWindow(() => elapsed);
        Assert.IsFalse(window.Due());
        elapsed = TimeSpan.FromMilliseconds(1999);
        Assert.IsFalse(window.Due());
        elapsed = TimeSpan.FromSeconds(2);
        Assert.IsTrue(window.Due());
        Assert.IsFalse(window.Due());
        elapsed = TimeSpan.FromSeconds(4);
        Assert.IsTrue(window.Due());
    }
}
