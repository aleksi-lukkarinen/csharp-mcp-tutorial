using ModelContextProtocol.Client;
using ModelContextProtocol.Protocol;

public static class IdentityDemo
{
    public static async Task<int> Compare(McpClient client, string trial, CancellationToken stop)
    {
        var result = await client.CallToolAsync("lookup_note", cancellationToken: stop);
        if (result.IsError == true) return 1;
        string note = ((TextContentBlock)result.Content.Single()).Text;
        string expected = trial switch
        {
            "missing" => "missing",
            "invalid" => "rejected",
            _ => "accepted: compare both declarations"
        };
        if (note != expected) return 1;

        foreach (var path in new[] { "fixtures/Atlas.dll", "fixtures-other/Atlas.dll" })
        {
            var answer = await client.CallToolAsync("search_api", new Dictionary<string, object?>
            {
                ["path"] = path, ["nameContains"] = "ReadAsync"
            }, cancellationToken: stop);
            if (path == "fixtures/Atlas.dll")
            {
                if (answer.IsError == true ||
                    answer.StructuredContent?.GetProperty("declarations").GetArrayLength() != 2)
                    return 1;
            }
            else if (answer.IsError != true ||
                !answer.Content.OfType<TextContentBlock>().Any(t =>
                    t.Text.Contains("Choose a listed assembly.", StringComparison.Ordinal)))
                return 1;
        }
        Console.WriteLine($"{note} | public 2 | sibling refused");
        return 0;
    }
}
