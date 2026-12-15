using System.Text.Json;
using ModelContextProtocol.Client;
using ModelContextProtocol.Protocol;

public sealed class ChoiceDemo
{
    private string trial = "";

    public void Configure(McpClientOptions options)
    {
        options.Capabilities ??= new();
        options.Capabilities.Elicitation = new() { Form = new(), Url = new() };
        options.Handlers.ElicitationHandler = Answer;
    }

    public async Task<int> Run(McpClient client, string scenario)
    {
        trial = scenario;
        var mode = trial switch
        {
            "survey" or "confirm" or "url" or "expired" => trial,
            "accept" or "decline" or "cancel" or "interactive" or "broken" or "incapable" => "choice",
            _ => null
        };
        try
        {
            if (mode == null)
            {
                Console.Error.WriteLine("Unknown choice trial.");
                return 2;
            }
            var result = await client.CallToolAsync("resolve_overload",
                new Dictionary<string, object?> { ["mode"] = mode });
            Console.WriteLine(result.Content.OfType<TextContentBlock>().Single().Text);
            return result.IsError == true ? 1 : 0;
        }
        finally
        {
            trial = "";
        }
    }

    private async ValueTask<ElicitResult> Answer(ElicitRequestParams? question, CancellationToken stop)
    {
        ArgumentNullException.ThrowIfNull(question);
        Console.Error.WriteLine($"assembly-inspector | {question.Mode} | {question.Message}");
        if (question.Mode == "url")
        {
            Console.Error.WriteLine($"Target: {question.Url}. Cancelling without navigation.");
            return new() { Action = "cancel" };
        }

        var fields = question.RequestedSchema!.Properties;
        foreach (var (name, field) in fields)
        {
            Console.Error.WriteLine($"{name} {JsonSerializer.Serialize(field)}");
        }
        if (trial is "decline" or "cancel")
        {
            return new() { Action = trial };
        }
        if (trial == "confirm" && fields.Count == 0)
        {
            return new() { Action = "accept", Content = new Dictionary<string, JsonElement>() };
        }
        if (trial is not ("accept" or "survey" or "interactive" or "expired" or "broken") ||
            !fields.ContainsKey("choice"))
        {
            return new() { Action = "cancel" };
        }

        string? value = trial == "broken" ? "missing" : "token";
        if (trial == "interactive")
        {
            Console.Error.WriteLine("Type path, token, decline or cancel.");
            value = await Console.In.ReadLineAsync(stop);
            if (value is not ("path" or "token"))
            {
                return new() { Action = value == "decline" ? "decline" : "cancel" };
            }
        }
        var data = new Dictionary<string, JsonElement>
        {
            ["choice"] = JsonSerializer.SerializeToElement(value)
        };
        if (trial == "survey")
        {
            var examples = JsonSerializer.SerializeToElement(new
            {
                note = "Atlas", mail = "demo@example.invalid", link = "https://atlas.invalid/info",
                day = "2026-07-28", instant = "2026-07-28T12:00:00Z",
                limit = 2, weight = 1, details = true, style = "short",
                columns = new[] { "type", "args" }, copies = new[] { "a", "b" }
            });
            foreach (var item in examples.EnumerateObject())
            {
                data.Add(item.Name, item.Value);
            }
        }
        return new() { Action = "accept", Content = data };
    }
}
