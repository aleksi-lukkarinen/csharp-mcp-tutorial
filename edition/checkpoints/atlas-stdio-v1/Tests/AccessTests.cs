using Microsoft.VisualStudio.TestTools.UnitTesting;
using ModelContextProtocol;

[TestClass]
public sealed class AccessTests
{
    [TestMethod]
    public void SameFilenameOutsideSampleIsRefused()
    {
        // One known byte is enough to observe this access decision.
        var access = new SampleAccess([42]);
        Assert.ThrowsExactly<McpException>(() => access.OpenRead("outside/Atlas.dll"));
        using var allowed = access.OpenRead("fixtures/Atlas.dll");
        Assert.AreEqual(42, allowed.ReadByte());
    }
}
