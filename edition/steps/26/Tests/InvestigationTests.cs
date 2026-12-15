using Microsoft.VisualStudio.TestTools.UnitTesting;
using ModelContextProtocol;
using Serilog;

[TestClass]
public sealed class InvestigationTests
{
    private static Investigation Empty() => new(new History(new MemoryStore(new())), Log.Logger);

    [TestMethod]
    public void OneAndManyUseTheSamePolicy()
    {
        var tool = Empty();
        var one = tool.One("1.2.0", default);
        var many = tool.Compose([new("1.2.0"), new("other")], "normal", default);
        Assert.AreEqual(one.Rows.Single(), many.Rows.Single());
        Assert.AreEqual("unobserved", one.Rows.Single().Status);
        Assert.AreEqual("denied", many.Stop);
        Assert.AreEqual("denied", tool.One("other", default).Stop);
        Assert.AreEqual("Stop denied", many.Audit.Last());
        Assert.ThrowsExactly<McpException>(() =>
            new History(new MemoryStore(new())).Inspect("other", "net10.0"));
    }

    [TestMethod]
    public void StepAndRowLimitsStopAtDifferentTimes()
    {
        var tool = Empty();
        var step = new InspectStep("1.0.0");
        var tooMany = tool.Compose([step, step, step, step, step], "normal", default);
        Assert.AreEqual("step limit", tooMany.Stop);
        Assert.AreEqual(0, tooMany.Rows.Count);
        Assert.AreEqual(1, tooMany.Audit.Count);
        var limited = tool.Compose([step, step], "one-row", default);
        Assert.AreEqual("row limit", limited.Stop);
        Assert.AreEqual(1, limited.Rows.Count);
    }

    [TestMethod]
    public void InterruptedWorkRemainsVisible()
    {
        var tool = Empty();
        InspectStep[] steps = [new("1.0.0"), new("1.1.0"), new("1.2.0")];
        var cancelled = tool.Compose(steps, "cancel-after-two", default);
        Assert.AreEqual("cancelled", cancelled.Stop);
        Assert.AreEqual(2, cancelled.Rows.Count);
        Assert.AreEqual("Stop cancelled", cancelled.Audit.Last());
        var stopped = tool.Compose(steps, "normal", new CancellationToken(true));
        Assert.AreEqual(0, stopped.Rows.Count);
        Assert.AreEqual("cancelled", stopped.Stop);
    }
}
