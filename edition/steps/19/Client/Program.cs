using ModelContextProtocol.Client;
using Serilog;
using Serilog.Events;

Console.InputEncoding = new System.Text.UTF8Encoding(false);
Console.OutputEncoding = new System.Text.UTF8Encoding(false);
using var log = new LoggerConfiguration()
    .WriteTo.Console(standardErrorFromLevel: LogEventLevel.Verbose,
        outputTemplate: "{Message:lj}{NewLine}")
    .CreateLogger();

// One executable and five separate arguments, all relative to this workspace.
var start = new StdioClientTransportOptions
{
    Command = "dotnet",
    Arguments = ["Server/bin/Debug/net10.0/Server.dll", "--root", "fixtures", "--root", "copies"],
    WorkingDirectory = Environment.CurrentDirectory,
    StandardErrorLines = line => log.Information("Server | {Line}", line)
};
var manual = args is ["--manual"];
using var limit = new CancellationTokenSource();
if (manual)
{
    limit.CancelAfter(TimeSpan.FromMinutes(3));
}

var options = new McpClientOptions
{
    ProtocolVersion = "2026-07-28",
    InitializationTimeout = TimeSpan.FromMinutes(3),
    DiscoverProbeTimeout = TimeSpan.FromMinutes(3)
};
var choiceDemo = new ChoiceDemo();
var session = args is ["--session", ..];
if (session || args is ["ask", _] and not ["ask", "incapable"])
{
    choiceDemo.Configure(options);
}
IClientTransport transport = manual ? new HandTransport(limit) : new StdioClientTransport(start);
var display = manual ? Console.Error : Console.Out;
try
{
    await using var client = await McpClient.CreateAsync(transport, options, cancellationToken: limit.Token);
    log.Information("Revision {Revision}", client.NegotiatedProtocolVersion);

    if (!session) return await Dispatch(client, args);

    while (true)
    {
        Console.Error.Write("atlas> ");
        string? line = Console.ReadLine();
        if (line is null || line.Trim() == "quit") return 0;
        if (string.IsNullOrWhiteSpace(line)) continue;
        string[] words = line.StartsWith("label ", StringComparison.Ordinal)
            ? ["label", line[6..]] : line.Split(' ', StringSplitOptions.RemoveEmptyEntries);
        try
        {
            int status = await Dispatch(client, words);
            Console.Error.WriteLine($"Status {status}");
        }
        catch (ModelContextProtocol.McpProtocolException ex)
        {
            Console.Error.WriteLine($"Protocol error {(int)ex.ErrorCode}. Status 2");
        }
        catch (InvalidDataException)
        {
            Console.Error.WriteLine("Check the operation and report capacity. Status 1");
        }
    }
}
catch (ModelContextProtocol.McpProtocolException ex)
{
    log.Error("Protocol error {Code}: {Message}", (int)ex.ErrorCode, ex.Message);
    return 2;
}
catch (OperationCanceledException) when (limit.IsCancellationRequested)
{
    log.Error("No matching reply before the deadline.");
    return 3;
}

catch (InvalidDataException)
{
    log.Error("Check the result and report capacity.");
    return 1;
}

async Task<int> Dispatch(McpClient client, string[] args)
{
    if (args is ["label", var label])
    {
        if (label.Length > 80 || label.Any(char.IsControl)) return 2;
        Console.WriteLine(label);
        return 0;
    }
    if (args is ["race"]) return await ParallelChecks.Pair(client);
    if (args is ["deadline"]) return await ParallelChecks.Deadline(client);
    if (args is ["save", var member])
    {
        Console.WriteLine((await ReportDemo.Save(client, member)).Uri);
        return 0;
    }
    if (args is ["read", var uri] && uri.StartsWith("atlas://", StringComparison.Ordinal))
    {
        var resource = await client.ReadResourceAsync(uri);
        foreach (var item in resource.Contents)
        {
            if (item is ModelContextProtocol.Protocol.TextResourceContents text)
                Console.WriteLine(text.Text);
            else if (item is ModelContextProtocol.Protocol.BlobResourceContents blob)
                Console.WriteLine($"Binary resource: {blob.DecodedData.Length} bytes");
        }
        return 0;
    }
    if (session && args is ["reports" or "missing" or "pages" or "cache" or "watch"]
        or ["ask", "incapable"])
    {
        Console.Error.WriteLine("Use a fresh one-shot invocation for this exercise.");
        return 2;
    }
    if (args is ["find" or "inspect", var value])
    {
        var find = args[0] == "find";
        var operation = find ? "find_assemblies" : "inspect_assembly";
        var parameters = new Dictionary<string, object?>
        {
            [find ? "nameContains" : "path"] = value
        };
        var answer = await client.CallToolAsync(operation, parameters, cancellationToken: limit.Token);
        if (answer.IsError == true)
        {
            log.Error("Tool failed for {Operation}", operation);
            return 1;
        }
        Console.WriteLine(answer.StructuredContent?.GetRawText()
            ?? throw new InvalidDataException("Missing result"));
        return 0;
    }

    if (args is ["progress", var pace])
    {
        return await ProgressDemo.Run(client, pace);
    }
    if (args is ["cancel"])
    {
        return await CancelDemo.Run(client);
    }
    if (args is ["trace"])
    {
        return await TraceDemo.Run(client, log, limit.Token);
    }
    if (args is ["audit", var trial])
    {
        return await AuditDemo.Run(client, trial, limit.Token);
    }
    if (args is ["retry", "ordinary" or "guarded"]) return await RetryDemo.Run(client, args[1] == "guarded");
    if (args is ["reports" or "missing" or "forbidden"])
    {
        return await ReportDemo.Run(client, args[0]);
    }
    if (args is ["prompts", var prefix])
    {
        return await PromptDemo.Run(client, prefix);
    }
    if (args is ["ask", var choiceTrial])
    {
        return await choiceDemo.Run(client, choiceTrial);
    }
    if (args is ["pages" or "bad-cursor"]) return await PageDemo.Run(client, args[0] == "bad-cursor");
    if (args is ["cache"]) return await ReportCache.Run(client, limit.Token);
    if (args is ["watch"]) return await ReportWatch.Run(client, limit.Token);
    if (args is ["history", _, _] or ["decide", _])
        return await HistoryDemo.Run(client, args, limit.Token);
    var tools = await client.ListToolsAsync(cancellationToken: limit.Token);
    if (args.Length > 2 || (session && args[0] is not ("ReadAsync" or "NoSuchMember" or "Reader")))
    {
        Console.Error.WriteLine("Check the command and arguments.");
        return 2;
    }
    var search = tools.SingleOrDefault(tool => tool.Name == "search_api");
    if (search is null)
    {
        Console.Error.WriteLine("search_api unavailable in this catalog.");
        return 2;
    }
    log.Information("Tool {Name}", search.Name);

    // These values become the two properties of the tool's arguments object.
    var fragment = manual || args.Length == 0 ? "ReadAsync" : args[0];
    var path = args.Length < 2 ? "fixtures/Atlas.dll" : args[1];
    var values = new Dictionary<string, object?>
    {
        ["path"] = path,
        ["nameContains"] = fragment
    };
    var reply = await client.CallToolAsync(search.Name, values, cancellationToken: limit.Token);
    if (reply.IsError == true)
    {
        log.Error("Tool failed for search_api");
        return 1;
    }

    // Count the structured records once, even if a text rendering is also present.
    var result = reply.StructuredContent ?? throw new InvalidDataException("Missing result");
    var rows = result.GetProperty("declarations");
    display.WriteLine($"Matches: {rows.GetArrayLength()}");
    foreach (var row in rows.EnumerateArray())
    {
        display.WriteLine(row.GetProperty("signature").GetString());
    }
    return 0;
}
