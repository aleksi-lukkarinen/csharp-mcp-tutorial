using ModelContextProtocol.Protocol;
using Q = ModelContextProtocol.Protocol.ElicitRequestParams;

public static class OverloadQuestions
{
    public static Q Create(string mode)
    {
        if (mode == "url")
        {
            return new Q
            {
                Mode = "url", Url = "https://atlas.invalid/preview",
                Message = "Training only. Check the host. Cancel without opening."
            };
        }

        if (mode == "confirm")
        {
            return new Q
            {
                Mode = "form", Message = "End the example without selecting an overload?",
                RequestedSchema = new() { Properties = new Dictionary<string, Q.PrimitiveSchemaDefinition>() }
            };
        }

        var fields = new Dictionary<string, Q.PrimitiveSchemaDefinition>
        {
            ["choice"] = new Q.TitledSingleSelectEnumSchema
            {
                Title = "ReadAsync overload",
                OneOf = [
                    new() { Const = "path", Title = "Path only" },
                    new() { Const = "token", Title = "Path and cancellation token" }
                ]
            }
        };
        if (mode == "survey")
        {
            AddExamples(fields);
        }
        return new Q
        {
            Mode = "form",
            Message = "Choose one Atlas overload. Use only example data in optional fields.",
            RequestedSchema = new() { Properties = fields, Required = ["choice"] }
        };
    }

    private static void AddExamples(IDictionary<string, Q.PrimitiveSchemaDefinition> fields)
    {
        fields["note"] = new Q.StringSchema
        {
            Title = "Public label", Description = "Two to eight characters",
            MinLength = 2, MaxLength = 8, Default = "Atlas"
        };
        fields["mail"] = new Q.StringSchema { Format = "email", Title = "Example email" };
        fields["link"] = new Q.StringSchema { Format = "uri", Title = "Example URI" };
        fields["day"] = new Q.StringSchema { Format = "date", Title = "Review day" };
        fields["instant"] = new Q.StringSchema { Format = "date-time", Title = "Review instant" };
        fields["limit"] = new Q.NumberSchema
        {
            Type = "integer", Minimum = 1, Maximum = 3, Default = 2
        };
        fields["weight"] = new Q.NumberSchema { Type = "number", Minimum = 0, Maximum = 2 };
        fields["details"] = new Q.BooleanSchema { Default = false };
        fields["style"] = new Q.UntitledSingleSelectEnumSchema { Enum = ["short", "full"] };
        fields["columns"] = new Q.UntitledMultiSelectEnumSchema
        {
            MinItems = 1, MaxItems = 2,
            Items = new() { Enum = ["type", "method", "args"] }
        };
        fields["copies"] = new Q.TitledMultiSelectEnumSchema
        {
            MinItems = 1, MaxItems = 2,
            Items = new()
            {
                AnyOf = [
                    new() { Const = "a", Title = "Original" },
                    new() { Const = "b", Title = "Duplicate" }
                ]
            }
        };
    }
}
