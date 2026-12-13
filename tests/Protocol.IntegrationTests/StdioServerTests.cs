using System.Diagnostics;
using System.Reflection;
using System.Text;
using System.Text.Json;
using Microsoft.VisualStudio.TestTools.UnitTesting;

namespace Protocol.IntegrationTests;

[TestClass]
[TestCategory("ChildProcess")]
public sealed class StdioServerTests
{
    [TestMethod]
    public async Task DiscoversCallsAndExitsOverModernStdio()
    {
        using var timeout = new CancellationTokenSource(TimeSpan.FromSeconds(30));
        CancellationToken cancellation = timeout.Token;
        string repository = Path.GetFullPath("../../../../..", AppContext.BaseDirectory);
        string configuration = typeof(StdioServerTests).Assembly
            .GetCustomAttribute<AssemblyConfigurationAttribute>()!.Configuration;
        string build = Path.Combine("bin", configuration, "net10.0");
        string server = Path.Combine(repository, "src", "Server", build, "Server.dll");
        string atlas = Path.Combine(repository, "fixtures", "Atlas", build, "Atlas.dll");

        DirectoryInfo temp = Directory.CreateTempSubdirectory("assembly inspector fixtures ");
        try
        {
            string root = temp.CreateSubdirectory("allowed").FullName;
            string secondRoot = temp.CreateSubdirectory("also allowed").FullName;
            string allowed = Path.Combine(root, "Atlas.dll");
            string alsoAllowed = Path.Combine(secondRoot, "Atlas.dll");
            string outside = Path.Combine(temp.FullName, "Atlas.dll");
            File.Copy(atlas, allowed);
            File.Copy(atlas, alsoAllowed);
            File.Copy(atlas, outside);

            var start = new ProcessStartInfo(Environment.GetEnvironmentVariable("DOTNET_HOST_PATH") ?? "dotnet")
            {
                RedirectStandardInput = true,
                RedirectStandardOutput = true,
                RedirectStandardError = true,
                StandardInputEncoding = new UTF8Encoding(encoderShouldEmitUTF8Identifier: false),
                StandardOutputEncoding = Encoding.UTF8,
                StandardErrorEncoding = Encoding.UTF8,
                UseShellExecute = false,
                WorkingDirectory = repository
            };
            start.ArgumentList.Add(server);
            start.ArgumentList.Add("--root");
            start.ArgumentList.Add(root);
            start.ArgumentList.Add("--root");
            start.ArgumentList.Add(secondRoot);

            using Process child = Process.Start(start) ?? throw new InvalidOperationException("Failed to start server.");
            try
            {
                Task<string> stderr = child.StandardError.ReadToEndAsync(cancellation);
                JsonElement list = await Exchange(child, 1, "tools/list", cancellation);
                JsonElement tools = list.GetProperty("tools");
                CollectionAssert.AreEquivalent(new[] { "search_api", "find_assemblies", "inspect_assembly" },
                    tools.EnumerateArray().Select(tool => tool.GetProperty("name").GetString()).ToArray());
                JsonElement searchTool = tools.EnumerateArray().Single(tool => tool.GetProperty("name").GetString() == "search_api");
                JsonElement schema = searchTool.GetProperty("inputSchema");
                foreach (string field in new[] { "path", "nameContains" })
                {
                    Assert.AreEqual("string", schema.GetProperty("properties").GetProperty(field).GetProperty("type").GetString());
                    Assert.IsTrue(schema.GetProperty("required").EnumerateArray().Any(item => item.GetString() == field));
                }

                JsonElement found = await Exchange(child, 2, "tools/call", cancellation, allowed, "ReadAsync");
                JsonElement declarations = found.GetProperty("structuredContent").GetProperty("declarations");
                Assert.AreEqual(2, declarations.GetArrayLength());
                string[] expected =
                [
                    "System.Threading.Tasks.Task<System.String> ReadAsync(System.String path)",
                    "System.Threading.Tasks.Task<System.String> ReadAsync(System.String path, System.Threading.CancellationToken cancellationToken)"
                ];
                CollectionAssert.AreEqual(expected, declarations.EnumerateArray()
                    .Select(item => item.GetProperty("signature").GetString()).ToArray());
                foreach (JsonElement declaration in declarations.EnumerateArray())
                {
                    Assert.AreEqual("Atlas.Reader", declaration.GetProperty("declaringType").GetString());
                    Assert.AreEqual("ReadAsync", declaration.GetProperty("name").GetString());
                }

                JsonElement empty = await Exchange(child, 3, "tools/call", cancellation, allowed, "NoSuchApi");
                Assert.AreEqual(0, empty.GetProperty("structuredContent").GetProperty("declarations").GetArrayLength());
                Assert.IsFalse(empty.TryGetProperty("isError", out JsonElement emptyError) && emptyError.GetBoolean());

                JsonElement refused = await Exchange(child, 4, "tools/call", cancellation, outside, "ReadAsync");
                Assert.IsTrue(refused.GetProperty("isError").GetBoolean());
                Assert.IsFalse(refused.TryGetProperty("structuredContent", out _));
                StringAssert.Contains(refused.GetProperty("content")[0].GetProperty("text").GetString(),
                    "Assembly access was refused.");

                JsonElement discovery = await Exchange(child, 5, "tools/call", cancellation,
                    fragment: "Atlas", tool: "find_assemblies");
                JsonElement candidates = discovery.GetProperty("structuredContent").GetProperty("assemblies");
                Assert.AreEqual(2, candidates.GetArrayLength());
                Assert.AreEqual(allowed, candidates[0].GetProperty("path").GetString());
                Assert.AreEqual(alsoAllowed, candidates[1].GetProperty("path").GetString());
                Assert.AreEqual(".NETCoreApp,Version=v10.0", candidates[1].GetProperty("targetFramework").GetString());

                JsonElement inspection = await Exchange(child, 6, "tools/call", cancellation,
                    path: alsoAllowed, tool: "inspect_assembly");
                JsonElement report = inspection.GetProperty("structuredContent");
                Assert.AreEqual("Atlas", report.GetProperty("assembly").GetProperty("name").GetString());
                Assert.AreEqual(2, report.GetProperty("declarations").EnumerateArray()
                    .Count(item => item.GetProperty("name").GetString() == "ReadAsync"));

                child.StandardInput.Close();
                Assert.AreEqual("", await child.StandardOutput.ReadToEndAsync(cancellation));
                await child.WaitForExitAsync(cancellation);
                Assert.AreEqual(0, child.ExitCode);
                StringAssert.Contains(await stderr, "Assembly Inspector is listening on stdio.");
            }
            finally
            {
                if (!child.HasExited)
                {
                    child.Kill(entireProcessTree: true);
                    await child.WaitForExitAsync();
                }
            }
        }
        finally
        {
            temp.Delete(recursive: true);
        }
    }

    private static async Task<JsonElement> Exchange(Process child, int id, string method,
        CancellationToken cancellation, string? path = null, string? fragment = null, string tool = "search_api")
    {
        var parameters = new Dictionary<string, object>
        {
            ["_meta"] = new Dictionary<string, object>
            {
                ["io.modelcontextprotocol/protocolVersion"] = "2026-07-28",
                ["io.modelcontextprotocol/clientInfo"] = new { name = "raw-integration-test", version = "1.0" },
                ["io.modelcontextprotocol/clientCapabilities"] = new { }
            }
        };
        if (method == "tools/call")
        {
            var arguments = new Dictionary<string, string>();
            if (path is not null)
            {
                arguments["path"] = path;
            }
            if (fragment is not null)
            {
                arguments["nameContains"] = fragment;
            }
            parameters["name"] = tool;
            parameters["arguments"] = arguments;
        }

        string request = JsonSerializer.Serialize(new { jsonrpc = "2.0", id, method, @params = parameters });
        await child.StandardInput.WriteLineAsync(request.AsMemory(), cancellation);
        await child.StandardInput.FlushAsync(cancellation);
        string? response = await child.StandardOutput.ReadLineAsync(cancellation);
        Assert.IsNotNull(response);

        using JsonDocument document = JsonDocument.Parse(response);
        JsonElement envelope = document.RootElement;
        Assert.AreEqual("2.0", envelope.GetProperty("jsonrpc").GetString());
        Assert.AreEqual(id, envelope.GetProperty("id").GetInt32());
        JsonElement result = envelope.GetProperty("result");
        Assert.AreEqual("complete", result.GetProperty("resultType").GetString());
        JsonElement server = result.GetProperty("_meta").GetProperty("io.modelcontextprotocol/serverInfo");
        Assert.AreEqual("assembly-inspector", server.GetProperty("name").GetString());
        Assert.AreEqual("0.1.0", server.GetProperty("version").GetString());
        return result.Clone();
    }
}
