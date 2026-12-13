using System.ComponentModel;
using System.Text.Json;
using Inspection;
using ModelContextProtocol;
using ModelContextProtocol.Server;

internal sealed class ScanTools(AssemblyScanner scanner)
{
    public void Register(McpServerOptions options)
    {
        options.ToolCollection ??= [];
        options.ToolCollection.Add(McpServerTool.Create(FindAssemblies, new McpServerToolCreateOptions
        {
            Name = "find_assemblies",
            Description = "Find managed DLLs by file name under the configured roots.",
            SerializerOptions = JsonSerializerOptions.Web,
            UseStructuredContent = true
        }));
        options.ToolCollection.Add(McpServerTool.Create(InspectAssembly, new McpServerToolCreateOptions
        {
            Name = "inspect_assembly",
            Description = "Read assembly identity, target framework, and public declarations from one DLL.",
            SerializerOptions = JsonSerializerOptions.Web,
            UseStructuredContent = true
        }));
    }

    private AssemblySearchResult FindAssemblies(
        [Description("Case-insensitive fragment of the DLL file name.")] string nameContains) =>
        Read(() => scanner.Find(nameContains));

    private AssemblyInspectionResult InspectAssembly(
        [Description("Path to a .NET DLL inside a configured root.")] string path) =>
        Read(() => scanner.Inspect(path));

    private static T Read<T>(Func<T> operation)
    {
        try
        {
            return operation();
        }
        catch (UnauthorizedAccessException)
        {
            throw new McpException("Assembly access was refused. Select a DLL under a configured root.");
        }
        catch (IOException)
        {
            throw new McpException("A selected file or directory could not be opened or read.");
        }
        catch (BadImageFormatException)
        {
            throw new McpException("The selected DLL does not contain readable .NET assembly metadata.");
        }
        catch (ArgumentException)
        {
            throw new McpException("Provide a valid DLL path or a nonempty nameContains fragment.");
        }
    }
}
