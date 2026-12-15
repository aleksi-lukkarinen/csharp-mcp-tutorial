using ModelContextProtocol.Client;
using ModelContextProtocol.Protocol;

public static class PageDemo
{
    public static async Task<int> Run(McpClient client, bool invalid)
    {
        if (invalid)
        {
            await client.ListResourcesAsync(new ListResourcesRequestParams { Cursor = "invalid" });
            return 1; // A fabricated cursor must fail.
        }

        await ReportDemo.Save(client, "ReadAsync");
        await ReportDemo.Save(client, "NoSuchMember");
        var first = await client.ListResourcesAsync(new ListResourcesRequestParams());
        Console.WriteLine($"First: {string.Join(", ", first.Resources.Select(r => r.Name))}");
        if (first.NextCursor is null) return 1;

        var added = await ReportDemo.Save(client, "ReadAsync");
        var second = await client.ListResourcesAsync(
            new ListResourcesRequestParams { Cursor = first.NextCursor });
        Console.WriteLine($"Second: {string.Join(", ", second.Resources.Select(r => r.Name))}");
        var fresh = await client.ListResourcesAsync();
        Console.WriteLine($"New list: {fresh.Count} entries");
        return second.NextCursor is null && second.Resources.Count == 2 &&
            second.Resources.All(r => r.Uri != added.Uri) &&
            fresh.Any(r => r.Uri == added.Uri) ? 0 : 1;
    }
}
