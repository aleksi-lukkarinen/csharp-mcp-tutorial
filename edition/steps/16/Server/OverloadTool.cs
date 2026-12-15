using System.Text.Json;
using Inspection;
using ModelContextProtocol;
using ModelContextProtocol.Protocol;
using ModelContextProtocol.Server;
using Serilog;

public sealed class PendingChoice(TimeProvider clock)
{
    // One question at a time for one local user. A new question replaces the old one.
    private sealed record Ticket(string Id, string Mode, DateTimeOffset Until);
    private Ticket? current;

    public string Begin(string mode, TimeSpan lifetime)
    {
        var ticket = new Ticket(Guid.NewGuid().ToString("N"), mode, clock.GetUtcNow() + lifetime);
        Interlocked.Exchange(ref current, ticket);
        return ticket.Id;
    }

    public void Take(string id, string mode)
    {
        var ticket = Volatile.Read(ref current);
        if (ticket is null || ticket.Id != id || ticket.Mode != mode ||
            Interlocked.CompareExchange(ref current, null, ticket) != ticket)
        {
            throw new McpException("Unknown continuation.");
        }
        if (clock.GetUtcNow() >= ticket.Until)
        {
            throw new McpException("Choice expired.");
        }
    }
}

public sealed class OverloadTool(IAssemblyStore store, ILogger log)
{
    private readonly PendingChoice pending = new(TimeProvider.System);

    public string Resolve(RequestContext<CallToolRequestParams> request, string mode)
    {
        if (mode is not ("choice" or "survey" or "url" or "expired" or "confirm"))
        {
            throw new McpException("Unknown question.");
        }
        var server = request.Server;
        var support = server.ClientCapabilities?.Elicitation;
        var input = request.Params!;
        var name = server.ClientInfo?.Name;
        var host = name is "Client" or "mcp-inspector" ? name : "other";
        var id = request.JsonRpcRequest.Id.Id is long number ? number.ToString() : "other";
        log.Information("resolve_overload {Host} {Mode} id {Id} revision {Revision} retry {Retry}",
            host, mode, id,
            server.NegotiatedProtocolVersion, input.RequestState != null);
        if (!server.IsMrtrSupported)
            throw new McpException("Use the 2026-07-28 revision.");
        if (mode == "url" ? support?.Url is null : support?.Form is null)
        {
            throw new MissingRequiredClientCapabilityException(new ClientCapabilities
            {
                Elicitation = mode == "url" ? new() { Url = new() } : new() { Form = new() }
            }, "Required elicitation mode unavailable.");
        }

        if (input.RequestState is null)
        {
            if (input.InputResponses != null)
            {
                throw new McpException("Missing continuation.");
            }
            var lifetime = mode == "expired" ? TimeSpan.Zero : TimeSpan.FromMinutes(5);
            var questions = new Dictionary<string, InputRequest>
            {
                ["overload"] = InputRequest.ForElicitation(OverloadQuestions.Create(mode))
            };
            throw new InputRequiredException(questions, pending.Begin(mode, lifetime));
        }

        pending.Take(input.RequestState, mode);
        if (input.InputResponses is not { Count: 1 } replies ||
            !replies.TryGetValue("overload", out var response))
        {
            throw new McpException("Missing answer.");
        }
        var answer = response.Deserialize(InputResponse.ElicitResultJsonTypeInfo);
        if (answer?.Action is "cancel" or "decline")
        {
            log.Information("Choice outcome {Action}", answer.Action);
            return "No selection: " + answer.Action;
        }
        if (answer?.Action != "accept" || mode == "url")
        {
            throw new McpException("No verified choice.");
        }
        if (mode == "confirm")
        {
            log.Information("Empty form confirmed");
            return "Confirmed empty form.";
        }
        var wantsToken = WantsToken(answer);
        using var stream = store.OpenRead("fixtures/Atlas.dll");
        var signature = AssemblyMetadata.Search(stream, "ReadAsync")
            .Single(d => d.DeclaringType == "Atlas.Reader" && d.Name == "ReadAsync" &&
                d.Signature.Contains("System.Threading.CancellationToken") == wantsToken)
            .Signature;
        log.Information("Choice resolved");
        return signature;
    }

    public static bool WantsToken(ElicitResult answer)
    {
        if (answer.Content?.TryGetValue("choice", out var field) == true &&
            field.ValueKind == JsonValueKind.String && field.GetString() is "path" or "token")
        {
            return field.GetString() == "token";
        }
        throw new McpException("Choose path or token.");
    }
}
