using Microsoft.VisualStudio.TestTools.UnitTesting;
using Inspection;

[TestClass]
public sealed class HistoryTests
{
    [TestMethod]
    public void GapDoesNotBecomeACompleteNegative()
    {
        AssetFact[] facts =
        [
            new("1.0.0", "a", null, "found", true),
            new("1.1.0", "b", null, "found", true),
            new("1.2.0", "c", null, "unobserved", false),
            new("1.3.0", "d", null, "absent", true)
        ];
        Assert.IsFalse(History.Summarize("net10.0", facts).Complete);
        facts[2] = facts[2] with { Status = "absent", Complete = true };
        Assert.IsTrue(History.Summarize("net10.0", facts).Complete);
        var item = new ApiDeclaration("Atlas.Reader", "ReadAsync", History.Target);
        Assert.IsTrue(History.Matches(item));
        Assert.IsFalse(History.Matches(item with { DeclaringType = "Other.Reader" }));
    }
}
