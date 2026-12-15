using System.Text.Json;
using Microsoft.VisualStudio.TestTools.UnitTesting;
using ModelContextProtocol;
using ModelContextProtocol.Protocol;

[TestClass]
public sealed class ChoiceTests
{
    [TestMethod]
    public void StateMatchesOneQuestionOnceAndCanExpire()
    {
        var pending = new PendingChoice(TimeProvider.System);
        var ticketId = pending.Begin("choice", TimeSpan.FromMinutes(5));
        Assert.ThrowsExactly<McpException>(() => pending.Take("wrong", "choice"));
        Assert.ThrowsExactly<McpException>(() => pending.Take(ticketId, "survey"));
        pending.Take(ticketId, "choice");
        Assert.ThrowsExactly<McpException>(() => pending.Take(ticketId, "choice"));

        var stale = pending.Begin("choice", TimeSpan.Zero);
        var failure = Assert.ThrowsExactly<McpException>(() => pending.Take(stale, "choice"));
        Assert.AreEqual("Choice expired.", failure.Message);
    }

    [TestMethod]
    public void SelectByValueRatherThanDisplayLabel()
    {
        var fields = new Dictionary<string, JsonElement>();
        var reply = new ElicitResult { Action = "accept", Content = fields };
        fields["choice"] = JsonSerializer.SerializeToElement("Path only");
        Assert.ThrowsExactly<McpException>(() => OverloadTool.WantsToken(reply));
        fields["choice"] = JsonSerializer.SerializeToElement("path");
        Assert.IsFalse(OverloadTool.WantsToken(reply));
        fields["choice"] = JsonSerializer.SerializeToElement("token");
        Assert.IsTrue(OverloadTool.WantsToken(reply));
    }
}
