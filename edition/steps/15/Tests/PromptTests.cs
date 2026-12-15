using Microsoft.VisualStudio.TestTools.UnitTesting;
using ModelContextProtocol;
using ModelContextProtocol.Protocol;

[TestClass]
public sealed class PromptTests
{
    [TestMethod]
    public void CompletionIsScopedByReferenceAndArgument()
    {
        var store = new MemoryStore(new());
        var service = new ApiPrompts(store, new ReportShelf(store));
        var target = new PromptReference { Name = ApiPrompts.Name };
        Assert.AreEqual("ReadAsync", service.Suggest(target, "member", "re").Completion.Values.Single());
        Assert.IsEmpty(service.Suggest(target, "member", "Z").Completion.Values);
        Assert.ThrowsExactly<McpProtocolException>(() => service.Suggest(target, "id", "1"));
        Assert.ThrowsExactly<McpProtocolException>(() => service.Get(new() { Name = ApiPrompts.Name }));
    }
}
