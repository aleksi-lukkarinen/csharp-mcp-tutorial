using Microsoft.VisualStudio.TestTools.UnitTesting;
using ModelContextProtocol;

public sealed class MemoryStore(Dictionary<string, byte[]> files) : IAssemblyStore
{
    public IReadOnlyList<string> List() => files.Keys.Order(StringComparer.Ordinal).ToArray();

    public Stream OpenRead(string path) => files.TryGetValue(path, out var bytes)
        ? new MemoryStream(bytes, writable: false)
        : throw new McpException("Choose a listed assembly.");
}

[TestClass]
public sealed class StoreTests
{
    [TestMethod]
    public void ListedNamesAreSortedAndTheKeyIsExact()
    {
        IAssemblyStore store = new MemoryStore(new()
        {
            ["fixtures/Atlas.dll"] = [42],
            ["copies/Atlas.dll"] = [7]
        });
        Assert.AreEqual("copies/Atlas.dll", store.List()[0]);
        Assert.ThrowsExactly<McpException>(() => store.OpenRead("fixtures-other/Atlas.dll"));
        using var first = store.OpenRead("copies/Atlas.dll");
        using var second = store.OpenRead("fixtures/Atlas.dll");
        Assert.AreEqual(7, first.ReadByte());
        Assert.AreEqual(42, second.ReadByte());
    }
}
