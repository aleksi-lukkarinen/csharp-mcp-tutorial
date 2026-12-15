using System.Text.Json.Nodes;
using ModelContextProtocol;
using ModelContextProtocol.Protocol;

public sealed class MatchEvents
{
    public const string Extension = "io.modelcontextprotocol/events";
    public const string Name = "matches.counted";

    public static JsonNode List() => JsonNode.Parse("""
        {
          "resultType": "complete",
          "events": [{
            "name": "matches.counted",
            "description": "A ReadAsync count was computed for Atlas.",
            "delivery": ["poll"],
            "inputSchema": {
              "type": "object", "properties": {}, "additionalProperties": false
            },
            "payloadSchema": {
              "type": "object", "required": ["count"],
              "properties": {"count": {"type": "integer", "minimum": 0}}
            }
          }]
        }
        """)!;

    private readonly Lock gate = new();
    private string current = Guid.NewGuid().ToString("N");
    private string? previous;
    private DateTimeOffset when;
    private int count;

    public void Record(int matches)
    {
        if (matches < 0) throw new ArgumentOutOfRangeException(nameof(matches));
        lock (gate)
        {
            previous = current;
            current = Guid.NewGuid().ToString("N");
            when = DateTimeOffset.UtcNow;
            count = matches;
        }
    }

    public JsonNode Poll(JsonNode? input)
    {
        if (input is not JsonObject args ||
            args["name"]?.GetValueKind() != System.Text.Json.JsonValueKind.String ||
            args.ContainsKey("arguments") && args["arguments"] is not JsonObject { Count: 0 } ||
            args["cursor"] is { } c && c.GetValueKind() != System.Text.Json.JsonValueKind.String)
        {
            throw new McpProtocolException("Check the subscription.", McpErrorCode.InvalidParams);
        }
        if (args["name"]!.GetValue<string>() != Name)
            throw new McpProtocolException("Unknown event.", (McpErrorCode)(-32023));
        var cursor = args["cursor"]?.GetValue<string>();
        var age = Limit(args, "maxAgeMs", 0);
        _ = Limit(args, "maxEvents", 1);

        lock (gate)
        {
            var events = new JsonArray();
            bool gap = cursor != null && cursor != current && cursor != previous;
            if (previous != null && cursor != null && cursor != current)
            {
                if (age != null && (DateTimeOffset.UtcNow - when).TotalMilliseconds > age)
                    gap = true;
                else
                    events.Add(new JsonObject
                    {
                        ["eventId"] = current,
                        ["name"] = Name,
                        ["timestamp"] = when,
                        ["data"] = new JsonObject { ["count"] = count },
                        ["cursor"] = current
                    });
            }
            return new JsonObject
            {
                ["resultType"] = "complete", ["events"] = events,
                ["cursor"] = current, ["truncated"] = gap,
                ["hasMore"] = false, ["nextPollMs"] = 1000
            };
        }
    }

    private static long? Limit(JsonObject args, string key, long minimum)
    {
        if (!args.TryGetPropertyValue(key, out var node)) return null;
        if (node is JsonValue value && value.TryGetValue<long>(out var n) && n >= minimum)
            return n;
        throw new McpProtocolException("Check the poll limits.", McpErrorCode.InvalidParams);
    }
}
