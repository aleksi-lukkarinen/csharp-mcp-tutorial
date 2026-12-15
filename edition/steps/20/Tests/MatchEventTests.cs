using System.Text.Json.Nodes;
using Microsoft.VisualStudio.TestTools.UnitTesting;
using ModelContextProtocol;

[TestClass]
public sealed class MatchEventTests
{
    [TestMethod]
    public void TheSameCursorReplaysTheSameOccurrenceUntilItFallsBehind()
    {
        var feed = new MatchEvents();
        var request = new JsonObject { ["name"] = MatchEvents.Name };
        request["cursor"] = feed.Poll(request)["cursor"]!.GetValue<string>();
        feed.Record(2);
        var first = feed.Poll(request);
        var replay = feed.Poll(request);
        Assert.IsTrue(JsonNode.DeepEquals(first, replay));
        Assert.IsFalse(first["truncated"]!.GetValue<bool>());
        Assert.AreEqual(2, first["events"]![0]!["data"]!["count"]!.GetValue<int>());

        feed.Record(2);
        var skipped = feed.Poll(request);
        Assert.IsTrue(skipped["truncated"]!.GetValue<bool>());
        Assert.AreNotEqual(first["cursor"]!.ToString(), skipped["cursor"]!.ToString());
        request["cursor"] = skipped["cursor"]!.GetValue<string>();
        Assert.AreEqual(0, feed.Poll(request)["events"]!.AsArray().Count);
    }

    [TestMethod]
    public void UnknownArgumentsAreRejected()
    {
        var request = new JsonObject
        {
            ["name"] = MatchEvents.Name,
            ["arguments"] = new JsonObject { ["extra"] = true }
        };
        var error = Assert.ThrowsExactly<McpProtocolException>(() => new MatchEvents().Poll(request));
        Assert.AreEqual(McpErrorCode.InvalidParams, error.ErrorCode);
    }
}
