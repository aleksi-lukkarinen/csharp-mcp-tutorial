using Microsoft.VisualStudio.TestTools.UnitTesting;

[TestClass]
public sealed class TraceTests
{
    [TestMethod]
    public void OnlyThePublicLabelsPassUnchanged()
    {
        Assert.AreEqual("fixtures/Atlas.dll", TracedSearch.PublicPath("fixtures/Atlas.dll"));
        Assert.AreEqual("[other]", TracedSearch.PublicPath("fixtures-other/Atlas.dll"));
        Assert.AreEqual("[other]", TracedSearch.PublicPath("fixtures/Atlas.dll\nextra"));
        Assert.AreEqual("[other]", TracedSearch.PublicName("private-example"));
        Assert.AreEqual("ReadAsync", TracedSearch.PublicName("ReadAsync"));
    }
}
