using ModelContextProtocol.Client;
using ModelContextProtocol.Protocol;

public static class RetryDemo
{
    public static async Task<int> Run(McpClient client, bool guarded)
    {
        async Task<CallToolResult> Attempt(string key, string member = "ReadAsync")
        {
            var args = new Dictionary<string, object?> { ["member"] = member };
            if (guarded) args["operation"] = key;
            return await client.CallToolAsync(guarded ? "save_once" : "save_report", args);
        }

        // A test seam after delivery to the SDK but before the caller sees a receipt.
        async Task<string?> Deliver(bool suppress)
        {
            var result = await Attempt("A");
            if (result.IsError == true) throw new InvalidDataException();
            return suppress ? null : UriOf(result);
        }

        static string UriOf(CallToolResult r) => r.Content.OfType<ResourceLinkBlock>().Single().Uri;
        if (await Deliver(true) != null) return 1;
        string? retry = await Deliver(false);
        Console.WriteLine($"A after two attempts = {retry}");
        if (!guarded) return retry == "atlas://reports/2" ? 0 : 1;
        if (retry != "atlas://reports/1" || (await Attempt("A", "NoSuchMember")).IsError != true)
            return 1;
        string separate = UriOf(await Attempt("B"));
        Console.WriteLine($"Changed A refused. B = {separate}");
        return separate == "atlas://reports/2" ? 0 : 1;
    }
}
