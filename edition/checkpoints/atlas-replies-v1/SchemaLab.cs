using System.Text.Json.Nodes;

// The two string properties from the printed tools/list response.
var schema = JsonNode.Parse("""
    {"type":"object","properties":{"path":{"type":"string"},
    "nameContains":{"type":"string"}},"required":["path","nameContains"]}
    """)!.AsObject();
var projected = schema.DeepClone().AsObject();
projected.Remove("required");
var restored = projected.DeepClone().AsObject();
restored["required"] = schema["required"]!.DeepClone();
// Check only this contract's object, presence and string constraints.
static bool Fits(JsonObject contract, JsonObject input)
{
    if (contract["required"] is JsonArray keys &&
        keys.Any(k => !input.ContainsKey(k!.GetValue<string>()))) return false;
    return contract["properties"]!.AsObject().All(p =>
        !input.TryGetPropertyValue(p.Key, out var value) ||
        (p.Value!["type"]!.GetValue<string>() == "string" &&
         value is JsonValue scalar && scalar.TryGetValue<string>(out _)));
}

const string file = "fixtures/Atlas.dll";
var normal = new JsonObject { ["path"] = file, ["nameContains"] = "ReadAsync" };
foreach (var name in new[] { "normal", "missing name", "missing path", "number", "null", "outside", "zero matches" })
{
    var input = normal.DeepClone().AsObject();
    switch (name)
    {
        case "missing name": input.Remove("nameContains"); break;
        case "missing path": input.Remove("path"); break;
        case "number": input["nameContains"] = 12; break;
        case "outside": input["path"] = "outside/Atlas.dll"; break;
        case "null": input["nameContains"] = null; break;
        case "zero matches": input["nameContains"] = "NoSuchMember"; break;
    }
    var verdicts = new[] { schema, projected, restored }.Select(c => Fits(c, input) ? "Y" : "N");
    Console.WriteLine($"{name} | {string.Join(" ", verdicts)}");
}
