using ModelContextProtocol;
using ModelContextProtocol.Extensions.Tasks;
using ModelContextProtocol.Protocol;
using ModelContextProtocol.Server;
using System.Text.Json;
using System.Text.Json.Nodes;

sealed class Peer(Ledger db)
{
    public const string ToolName = "inspect_targets";
    public static Dictionary<string, object> Extensions() =>
        new() { [TasksProtocol.ExtensionId] = JsonSerializer.SerializeToElement(new { }) };

    private static readonly Tool Definition = new()
    {
        Name = ToolName,
        Description = "Check Atlas for a target. Offer a second check after net10.0.",
        InputSchema = JsonSerializer.SerializeToElement(new
        {
            type = "object", additionalProperties = false,
            properties = new
            {
                operation = new { type = "string", format = "uuid" },
                framework = new { type = "string", @enum = new[] { "net10.0", "net9.0" } }
            },
            required = new[] { "operation", "framework" }
        })
    };

    static McpProtocolException Invalid() =>
        new("Check the operation, task or input.", McpErrorCode.InvalidParams);

    static bool Supports(McpServer server) =>
        server.NegotiatedProtocolVersion == "2026-07-28" &&
        server.ClientCapabilities?.Extensions?.ContainsKey(TasksProtocol.ExtensionId) == true;

#pragma warning disable MCPEXP002
    ResultOrAlternate<CallToolResult> Start(RequestContext<CallToolRequestParams> request)
    {
        if (request.Params is not { Name: ToolName, Arguments: { Count: 2 } args } ||
            !args.TryGetValue("operation", out var key) || key.ValueKind != JsonValueKind.String ||
            !key.TryGetGuid(out var intent) ||
            !args.TryGetValue("framework", out var target) || target.ValueKind != JsonValueKind.String ||
            target.GetString() is not ("net10.0" or "net9.0"))
            throw Invalid();

        string framework = target.GetString()!;
        if (!Supports(request.Server) || request.Server.ClientCapabilities?.Elicitation?.Form == null)
        {
            var history = new History(new DirectoryStore(["fixtures"]));
            return new CallToolResult
            {
                Content = [new TextContentBlock { Text = "One target checked." }],
                StructuredContent = JsonSerializer.SerializeToElement(
                    new[] { history.Find("Atlas", framework) }, JsonSerializerOptions.Web)
            };
        }

        Job job;
        try { job = db.Edit(intent.ToString(), framework: framework); }
        catch (ArgumentException) { throw Invalid(); }
        var handle = new CreateTaskResult
        {
            TaskId = job.Id, CreatedAt = job.Created, LastUpdatedAt = job.Updated,
            TimeToLive = TimeSpan.FromMilliseconds(Job.Lifetime), PollIntervalMs = Job.Poll,
            Status = job.State == "input_required" ? McpTaskStatus.InputRequired :
                Enum.Parse<McpTaskStatus>(job.State, ignoreCase: true)
        };
        return ResultOrAlternate<CallToolResult>.FromAlternate(handle,
            McpTasksJsonContext.Default.CreateTaskResult);
    }

#pragma warning restore MCPEXP002
    static JsonNode View(Job job)
    {
        var result = JsonSerializer.SerializeToNode(new
        {
            resultType = "complete", taskId = job.Id, status = job.State,
            createdAt = job.Created, lastUpdatedAt = job.Updated,
            ttlMs = Job.Lifetime, pollIntervalMs = Job.Poll
        })!;
        if (job.State == "input_required")
            result["inputRequests"] = JsonSerializer.SerializeToNode(new
            {
                compare = new
                {
                    method = "elicitation/create",
                    @params = new
                    {
                        mode = "form", message = Scan.Question,
                        requestedSchema = new { type = "object", properties = new { } }
                    }
                }
            });
        if (job.State == "completed")
            result["result"] = JsonSerializer.SerializeToNode(new
            {
                resultType = "complete", isError = job.Changed,
                content = new[] { new { type = "text", text = job.Changed
                    ? "Training data changed. Start again." : "Read the per-target rows." } },
                structuredContent = job.Changed ? [] : job.Reports
            }, JsonSerializerOptions.Web);
        if (job.State == "failed")
            result["error"] = JsonSerializer.SerializeToNode(
                new { code = -32603, message = "Internal worker fault." });
        return result;
    }

    JsonNode Manage(string method, RequestContext<JsonNode?> request)
    {
        if (!Supports(request.Server))
            throw new MissingRequiredClientCapabilityException(new() { Extensions = Extensions() },
                "Declare Tasks for this request.");
        if (request.Params?["taskId"] is not JsonValue id || !id.TryGetValue<string>(out var key))
            throw Invalid();
        try
        {
            if (method == "tasks/get") return View(db.Edit(key));
            db.Edit(key, job =>
            {
                if (job.State is not ("working" or "input_required")) return;
                if (method == "tasks/cancel") job.State = "cancelled";
                else if (job.State == "input_required" &&
                    request.Params["inputResponses"]?["compare"] is JsonObject answer)
                {
                    job.State = answer["action"]?.ToString() switch
                    {
                        "accept" => "working",
                        "decline" => "completed",
                        "cancel" => "cancelled",
                        _ => throw Invalid()
                    };
                }
                else return;
                job.Updated = DateTimeOffset.UtcNow;
            });
            return new JsonObject { ["resultType"] = "complete" };
        }
        catch (ArgumentException) { throw Invalid(); }
    }

    // These SDK registration hooks are also evaluation-only.
#pragma warning disable MCPEXP002
    McpServerRequestHandler Method(string method) => new()
    {
        Method = method, RoutingNameParameter = "taskId",
        Handler = (r, _) => ValueTask.FromResult<JsonNode?>(Manage(method, r))
    };

    public async Task Serve()
    {
        var options = new McpServerOptions
        {
            ServerInfo = new() { Name = "atlas-tasks", Version = "1" },
            Capabilities = new() { Extensions = Extensions() },
            Handlers =
            {
                ListToolsHandler = (_, _) =>
                    ValueTask.FromResult(new ListToolsResult { Tools = [Definition] }),
                CallToolWithAlternateHandler = (r, _) => ValueTask.FromResult(Start(r))
            },
            RequestHandlers = [Method("tasks/get"), Method("tasks/update"), Method("tasks/cancel")]
        };
        await using var server = McpServer.Create(new StdioServerTransport(options), options);
        await server.RunAsync();
    }
#pragma warning restore MCPEXP002
}
