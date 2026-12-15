using System.Security.Cryptography;
using Inspection;
using ModelContextProtocol;
using ModelContextProtocol.Protocol;
using ModelContextProtocol.Server;

public sealed class ReportShelf(IAssemblyStore store)
{
    public const string Pattern = "atlas://reports/{id}";
    public const string Guide = "Read the declaration before inferring behavior.";
    private readonly Lock gate = new();
    private int count;

    public McpServerResourceCollection Published { get; } =
    [
        McpServerResource.Create(() => Guide, new()
        {
            Name = "Guide", UriTemplate = "atlas://guide", MimeType = "text/plain"
        }),
        McpServerResource.Create(GuideHash, new()
        {
            Name = "Fingerprint", UriTemplate = "atlas://digest",
            MimeType = "application/octet-stream"
        })
    ];

    private static ReadResourceResult GuideHash()
    {
        byte[] bytes = System.Text.Encoding.UTF8.GetBytes(Guide);
        return new()
        {
            Contents = [BlobResourceContents.FromBytes(
                SHA256.HashData(bytes), "atlas://digest", "application/octet-stream")]
        };
    }

    public CallToolResult Save(string member)
    {
        if (member is not ("ReadAsync" or "NoSuchMember"))
            throw new McpException("Choose ReadAsync or NoSuchMember.");
        using var input = store.OpenRead("fixtures/Atlas.dll");
        var rows = AssemblyMetadata.Search(input, member);
        if (rows.Count > DirectoryStore.Limit)
            throw new McpException("Too many declarations for one report.");
        var text = $"fixtures/Atlas.dll | {member} | {rows.Count} matches\n"
            + string.Join("\n", rows.Select(row => row.Signature));
        if (text.Length > 4096) throw new McpException("Report too long.");

        lock (gate)
        {
            if (count >= 4) throw new McpException("Report shelf full.");
            var name = $"Report {count + 1}";
            var uri = $"atlas://reports/{count + 1}";
            Published.Add(McpServerResource.Create(() => text, new()
            {
                Name = name, UriTemplate = uri, MimeType = "text/plain"
            }));
            count++;
            return new CallToolResult
            {
                Content =
                [
                    new ResourceLinkBlock { Name = name, Uri = uri, MimeType = "text/plain" },
                    new EmbeddedResourceBlock
                    {
                        Annotations = new() { Audience = [Role.User], Priority = 0.8f },
                        Resource = new TextResourceContents
                        {
                            Uri = uri, MimeType = "text/plain", Text = text
                        }
                    }
                ]
            };
        }
    }

    public static void Register(McpServerOptions options, ReportShelf shelf)
    {
        options.ResourceCollection = shelf.Published;
        options.Handlers.ListResourceTemplatesHandler = (_, _) =>
            ValueTask.FromResult(new ListResourceTemplatesResult
            {
                ResourceTemplates =
                [
                    new ResourceTemplate
                    {
                        UriTemplate = Pattern, Name = "Saved report", MimeType = "text/plain"
                    }
                ]
            });
        options.Handlers.ReadResourceHandler = (_, _) =>
            throw new McpProtocolException("Resource unavailable.", McpErrorCode.InvalidParams);
        options.ToolCollection!.Add(McpServerTool.Create(shelf.Save, new()
        {
            Name = "save_report", Description = "Keep one Atlas search in this process."
        }));
    }
}
