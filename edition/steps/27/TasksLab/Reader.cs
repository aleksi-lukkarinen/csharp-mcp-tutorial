using ModelContextProtocol.Client;
using ModelContextProtocol.Extensions.Tasks;
using ModelContextProtocol.Protocol;
using System.Text.Json;

sealed partial class Reader(CancellationToken stop)
{
    static readonly string App = typeof(Reader).Assembly.Location;

    async Task<McpClient> Connect(string profile = "usual")
    {
        var transport = new StdioClientTransport(new()
        {
            Command = "dotnet", Arguments = [App, "peer", profile],
            WorkingDirectory = Environment.CurrentDirectory,
            StandardErrorLines = Console.Error.WriteLine
        });
        var options = new McpClientOptions
        {
            ProtocolVersion = "2026-07-28",
            Capabilities = new()
            {
                Extensions = Peer.Extensions(),
                Elicitation = profile == "quick" ? null : new() { Form = new() }
            }
        };
        return await McpClient.CreateAsync(transport, options, cancellationToken: stop);
    }

    async Task<string> Start(McpClient client, Guid intent, string framework = "net10.0")
    {
        var listed = await client.ListToolsAsync(cancellationToken: stop);
        if (listed.Single().Name != Peer.ToolName ||
            client.ServerCapabilities.Extensions?.ContainsKey(TasksProtocol.ExtensionId) != true)
            throw new InvalidDataException("Check the server and capabilities.");

        var response = await client.CallToolAsTaskAsync(new()
        {
            Name = Peer.ToolName,
            Arguments = new Dictionary<string, JsonElement>
            {
                ["operation"] = JsonSerializer.SerializeToElement(intent),
                ["framework"] = JsonSerializer.SerializeToElement(framework)
            }
        }, stop);
        if (response.IsTask)
        {
            var handle = response.TaskCreated!;
            await Wait(handle.PollIntervalMs);
            return handle.TaskId;
        }
        var result = response.Result!;
        if (result.IsError == true) throw new InvalidDataException("Inspection failed.");
        Show(result.StructuredContent!.Value, 1);
        return "";
    }

    Task Wait(long? interval) => Task.Delay(TimeSpan.FromMilliseconds(interval ?? 1000), stop);

    static void Show(JsonElement evidence, int expected)
    {
        var reports = evidence.Deserialize<Series[]>(JsonSerializerOptions.Web)!;
        if (reports.Length != expected) throw new InvalidDataException();
        for (int i = 0; i < reports.Length; i++)
        {
            var report = reports[i];
            if (report.Framework != (i == 0 ? "net10.0" : "net9.0") ||
                report.Signature != History.Target || report.Package != "Atlas" ||
                !report.Rows.Select(r => r.Version).SequenceEqual(["1.0.0","1.1.0","1.2.0","1.3.0"]))
                throw new InvalidDataException("Unexpected comparison.");
            var summary = string.Join(", ", report.Rows.Select(row => row.Status));
            Console.WriteLine($"{report.Framework} | {summary}");
            var pattern = report.Framework == "net10.0"
                ? "found, found, unobserved, absent"
                : "target unavailable, target unavailable, unobserved, target unavailable";
            if (report.Complete || summary != pattern) throw new InvalidDataException();
        }
    }

    public async Task Quick()
    {
        await using var client = await Connect("quick");
        if (await Start(client, Guid.NewGuid()) != "") throw new InvalidDataException();
    }
}
