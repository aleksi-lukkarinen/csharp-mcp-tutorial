namespace Atlas;

public sealed class Reader
{
    public Task<string> ReadAsync(string path) => ReadAsync(path, CancellationToken.None);

    public Task<string> ReadAsync(string path, CancellationToken cancellationToken) =>
        File.ReadAllTextAsync(path, cancellationToken);
}
