using Microsoft.VisualStudio.TestTools.UnitTesting;

[TestClass]
public sealed class NoteTests
{
    [TestMethod]
    public void OnlyThePublicTestValueReleasesTheNote()
    {
        Assert.AreEqual("missing", new NoteService(null).Lookup());
        Assert.AreEqual("rejected", new NoteService("").Lookup());
        Assert.AreEqual("rejected", new NoteService("sample-refused").Lookup());
        Assert.AreEqual("accepted: compare both declarations", new NoteService("sample-accepted").Lookup());
    }
}
