using Microsoft.VisualStudio.TestTools.UnitTesting;

namespace Inspection.Tests;

[TestClass]
public sealed class AssemblyMetadataTests
{
    [TestMethod]
    public void ReadAsyncReturnsTwoDeclaredOverloads()
    {
        using Stream atlas = GetAtlas();
        ApiDeclaration[] expected =
        [
            new("Atlas.Reader", "ReadAsync", "System.Threading.Tasks.Task<System.String> ReadAsync(System.String path)"),
            new("Atlas.Reader", "ReadAsync", "System.Threading.Tasks.Task<System.String> ReadAsync(System.String path, System.Threading.CancellationToken cancellationToken)")
        ];

        CollectionAssert.AreEqual(expected, AssemblyMetadata.Search(atlas, "readasync").ToArray());
        Assert.IsTrue(atlas.CanRead);
    }

    [TestMethod]
    public void UnmatchedFragmentReturnsSuccessfulEmptyList()
    {
        using Stream atlas = GetAtlas();

        Assert.IsEmpty(AssemblyMetadata.Search(atlas, "NoSuchApi"));
    }

    [TestMethod]
    public void MalformedBytesAreRejected()
    {
        using var bytes = new MemoryStream([1, 2, 3]);

        Assert.ThrowsExactly<BadImageFormatException>(() => AssemblyMetadata.Search(bytes, "ReadAsync"));
    }

    private static Stream GetAtlas() =>
        typeof(AssemblyMetadataTests).Assembly.GetManifestResourceStream("Atlas.dll")
        ?? throw new InvalidOperationException("The built Atlas fixture was not embedded.");
}
