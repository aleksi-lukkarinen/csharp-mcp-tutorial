using ModelContextProtocol.Client;
using ModelContextProtocol.Protocol;

public sealed class ReportCache(McpClient client, Func<TimeSpan> clock)
{
    private string[]? uris;
    private TimeSpan freshUntil;
    public int Fetches { get; private set; }

    public void Invalidate() => uris = null;

    public async Task<int> Count(CancellationToken token)
    {
        if (uris is not null && clock() < freshUntil) return uris.Length;

        var entries = new List<string>();
        var expires = TimeSpan.MaxValue;
        string? cursor = null;
        int requests = 0;
        do
        {
            if (++requests > 6) throw new InvalidDataException("Too many resource pages.");
            var page = await client.ListResourcesAsync(
                new ListResourcesRequestParams { Cursor = cursor }, token);
            var ttl = page.CacheScope == CacheScope.Private && page.TimeToLive is { } hint &&
                hint > TimeSpan.Zero ? hint : TimeSpan.Zero;
            var until = clock() + ttl;
            if (until < expires) expires = until;
            entries.AddRange(page.Resources.Select(r => r.Uri));
            cursor = page.NextCursor;
        } while (cursor is not null);

        uris = entries.ToArray();
        freshUntil = expires;
        Fetches++;
        return uris.Length;
    }

    public static async Task<int> Run(McpClient client, CancellationToken token)
    {
        var now = TimeSpan.Zero;
        var cache = new ReportCache(client, () => now);
        await ReportDemo.Save(client, "ReadAsync");
        int first = await cache.Count(token);
        await ReportDemo.Save(client, "NoSuchMember");
        now = TimeSpan.FromSeconds(4);
        int warm = await cache.Count(token);
        now = TimeSpan.FromSeconds(5);
        int expired = await cache.Count(token);
        Console.WriteLine($"At 0, 4, 5 seconds: {first}, {warm}, {expired}. Fetches: {cache.Fetches}");
        return warm == first && expired == first + 1 && cache.Fetches == 2 ? 0 : 1;
    }
}
