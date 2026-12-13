using System.ComponentModel;
using System.Text.Json;
using Inspection;
using ModelContextProtocol;
using ModelContextProtocol.Protocol;
using ModelContextProtocol.Server;
using Serilog;
using Serilog.Events;

// The transport owns stdout. Route every Serilog message to stderr, including startup diagnostics.
using var log = new LoggerConfiguration()
    .WriteTo.Console(standardErrorFromLevel: LogEventLevel.Verbose)
    .CreateLogger();

if (args is not ["--root", var root])
{
    log.Error("Usage: Server --root <assembly-directory>");
    return 2;
}

AssemblyAccess access;
try
{
    access = new AssemblyAccess([root]);
}
catch (Exception error) when (error is ArgumentException or IOException or UnauthorizedAccessException or PlatformNotSupportedException)
{
    log.Error("The assembly root could not be opened.");
    return 2;
}

// The SDK derives the input schema from the handler parameters and the output schema from its return type.
var search = McpServerTool.Create(SearchApi, new McpServerToolCreateOptions
{
    Name = "search_api",
    Description = "Find public declarations by name in a DLL inside the configured root.",
    SerializerOptions = JsonSerializerOptions.Web,
    UseStructuredContent = true
});

var options = new McpServerOptions
{
    ServerInfo = new Implementation { Name = "assembly-inspector", Version = "0.1.0" },
    ToolCollection = [search]
};

await using McpServer server = McpServer.Create(new StdioServerTransport(options), options);
log.Information("Assembly Inspector is listening on stdio.");
await server.RunAsync();
return 0;

SearchResult SearchApi(
    [Description("Path to a .NET DLL inside the configured root. Relative paths use the server working directory.")]
    string path,
    [Description("Case-insensitive fragment of a public type or method name.")]
    string nameContains)
{
    try
    {
        using FileStream assembly = access.OpenRead(path);
        IReadOnlyList<ApiDeclaration> declarations = AssemblyMetadata.Search(assembly, nameContains);
        return new SearchResult(declarations);
    }
    catch (UnauthorizedAccessException)
    {
        throw new McpException("Assembly access was refused. Select a DLL under the configured root.");
    }
    catch (IOException)
    {
        throw new McpException("The selected DLL could not be opened or read.");
    }
    catch (BadImageFormatException)
    {
        throw new McpException("The selected DLL does not contain readable .NET assembly metadata.");
    }
    catch (ArgumentException)
    {
        throw new McpException("Provide a valid DLL path and a nonempty nameContains fragment.");
    }
}

public sealed record SearchResult(IReadOnlyList<ApiDeclaration> Declarations);
