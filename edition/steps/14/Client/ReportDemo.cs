using System.Security.Cryptography;
using ModelContextProtocol.Client;
using ModelContextProtocol.Protocol;

public static class ReportDemo
{
    public static async Task<string> Read(McpClient client, string uri)
    {
        var result = await client.ReadResourceAsync(uri);
        return ((TextResourceContents)result.Contents.Single()).Text;
    }

    public static async Task<ResourceLinkBlock> Save(McpClient client, string member)
    {
        var result = await client.CallToolAsync("save_report",
            new Dictionary<string, object?> { ["member"] = member });
        if (result.IsError == true) throw new InvalidDataException("Report not saved.");
        var link = result.Content.OfType<ResourceLinkBlock>().Single();
        var copy = result.Content.OfType<EmbeddedResourceBlock>().Single();
        if (copy.Resource is not TextResourceContents embedded ||
            embedded.Uri != link.Uri || embedded.Text != await Read(client, link.Uri))
            throw new InvalidDataException("Report differs from embedded copy.");
        return link;
    }

    public static async Task<int> Run(McpClient client, string mode)
    {
        if (mode != "reports")
        {
            string target = mode == "missing" ? "atlas://reports/1" : "atlas://private/1";
            Console.WriteLine(await Read(client, target));
            return 1; // An unexpected success in this fresh-child exercise.
        }

        string guide = await Read(client, "atlas://guide");
        var hash = await client.ReadResourceAsync("atlas://digest");
        var blob = (BlobResourceContents)hash.Contents.Single();
        var expected = SHA256.HashData(System.Text.Encoding.UTF8.GetBytes(guide));
        if (!expected.SequenceEqual(blob.DecodedData.ToArray()))
            throw new InvalidDataException("Guide digest differs.");
        Console.WriteLine($"{guide} Digest verified.");

        var template = (await client.ListResourceTemplatesAsync()).Single();
        Console.WriteLine(template.UriTemplate);
        var link = await Save(client, "ReadAsync");
        Console.WriteLine(link.Uri);
        Console.WriteLine(await Read(client, link.Uri));
        return 0;
    }
}
