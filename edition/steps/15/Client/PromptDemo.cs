using ModelContextProtocol.Client;
using ModelContextProtocol.Protocol;

public static class PromptDemo
{
    public static async Task<int> Run(McpClient client, string prefix)
    {
        var prompt = (await client.ListPromptsAsync()).Single(p => p.Name == "explain_api_change");
        var reference = new PromptReference { Name = prompt.Name };
        var names = await client.CompleteAsync(reference, "member", prefix);
        if (names.Completion.Values.Count == 0)
        {
            Console.WriteLine("No suggestions. No prompt requested.");
            return 0;
        }
        var member = names.Completion.Values.First();
        Console.WriteLine($"Suggestion: {member}");

        var link = await ReportDemo.Save(client, member);
        var template = (await client.ListResourceTemplatesAsync()).Single();
        var reports = new ResourceTemplateReference { Uri = template.UriTemplate };
        var ids = await client.CompleteAsync(reports, "id", "");
        Console.WriteLine($"Report IDs: {string.Join(", ", ids.Completion.Values)}");
        Console.WriteLine(await ReportDemo.Read(client, link.Uri));

        var result = await client.GetPromptAsync(prompt.Name,
            new Dictionary<string, object?> { ["member"] = member });
        foreach (var message in result.Messages)
        {
            var block = (TextContentBlock)message.Content;
            Console.WriteLine($"{message.Role} | {block.Text}");
        }
        return 0;
    }
}
