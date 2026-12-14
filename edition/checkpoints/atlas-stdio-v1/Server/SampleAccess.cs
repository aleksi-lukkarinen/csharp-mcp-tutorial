using ModelContextProtocol;

// Keep the trusted bytes separate from the caller's choice of name.
public sealed class SampleAccess(byte[] sample)
{
    public Stream OpenRead(string path)
    {
        if (path != "fixtures/Atlas.dll")
        {
            throw new McpException("Only fixtures/Atlas.dll is permitted.");
        }
        // Each call gets its own position in the same read-only sample.
        return new MemoryStream(sample, writable: false);
    }
}
