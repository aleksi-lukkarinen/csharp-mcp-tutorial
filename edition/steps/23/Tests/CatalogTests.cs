using Microsoft.VisualStudio.TestTools.UnitTesting;
using ModelContextProtocol;
using Serilog;

[TestClass]
public sealed class CatalogTests
{
    [TestMethod]
    public void OnlyApprovedChangesInvalidateTheCursor()
    {
        using var log = new LoggerConfiguration().CreateLogger();
        var search = new SearchTools(new MemoryStore([]), log);
        var readOnly = new PracticeCatalog(search, false);
        Assert.ThrowsExactly<McpException>(() => readOnly.Edit("add", "lab_reader", "ReadAsync"));

        var editor = new PracticeCatalog(search, true);
        string? cursor = editor.Pages.Page(null).NextCursor;
        Assert.IsNotNull(cursor);
        Assert.ThrowsExactly<McpException>(() => editor.Edit("add", "lab_reader", "arbitrary"));
        Assert.ThrowsExactly<McpException>(() => editor.Edit("remove", "lab_type"));
        Assert.AreEqual("lab_type", editor.Pages.Page(cursor).Tools.Single().Name);

        editor.Edit("add", "lab_reader", "ReadAsync");
        Assert.ThrowsExactly<McpProtocolException>(() => editor.Pages.Page(cursor));
        Assert.ThrowsExactly<McpException>(() => editor.Edit("add", "lab_reader", "ReadAsync"));
        Assert.AreEqual(3, editor.Edit("remove", "lab_reader").Revision);
    }

    [TestMethod]
    public async Task DuplicateEditorsCannotBothWin()
    {
        using var log = new LoggerConfiguration().CreateLogger();
        var editor = new PracticeCatalog(new SearchTools(new MemoryStore([]), log), true);
        bool Add()
        {
            try { editor.Edit("add", "lab_reader", "ReadAsync"); return true; }
            catch (McpException) { return false; }
        }
        var results = await Task.WhenAll(Task.Run(Add), Task.Run(Add));
        Assert.AreEqual(1, results.Count(ok => ok));
    }
}
