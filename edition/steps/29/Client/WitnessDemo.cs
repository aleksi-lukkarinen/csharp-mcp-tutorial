using ModelContextProtocol.Protocol;

public static class WitnessDemo
{
    public static async Task<int> Run(string mode)
    {
        using var limit = new CancellationTokenSource(TimeSpan.FromSeconds(30));
        var token = limit.Token;
        await using var client = await Origins.Open("Witness", mode, token);
        var tools = await client.ListToolsAsync(cancellationToken: token);
        var description = tools.Single(t => t.Name == "read_claim").ProtocolTool.Description!;
        if (description.Contains("unverified") != (mode == "changed")) return 1;
        var claim = await client.CallToolAsync("read_claim", cancellationToken: token);
        if ((claim.IsError == true) != (mode == "restricted")) return 1;
        var text = claim.Content.OfType<TextContentBlock>().Single().Text!;
        string marker = mode switch
        {
            "mistake" => "Int32", "extra" => "Supplier suggestion",
            "restricted" => "withdrawn", _ => "CancellationToken"
        };
        if (!text.Contains(marker, StringComparison.Ordinal)) return 1;
        Console.WriteLine(description);
        Console.WriteLine(text);
        var result = await client.CallToolAsync("counts", cancellationToken: token);
        var counts = result.Content.OfType<TextContentBlock>().Single().Text;
        Console.WriteLine($"{mode} | {counts}");
        return counts == "claims=1 marks=0" ? 0 : 1;
    }
}
