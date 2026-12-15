using System.Diagnostics;
using System.IO.Pipelines;
using System.Text;
using System.Text.Json;
using Microsoft.VisualStudio.TestTools.UnitTesting;
using ModelContextProtocol;
using ModelContextProtocol.Client;
using ModelContextProtocol.Protocol;
using ModelContextProtocol.Server;

[TestClass]
public sealed class PeerTests
{
    private static McpClientOptions Options() => new() { ProtocolVersion = "2026-07-28" };

    [TestMethod]
    public async Task ReverseCompletionsKeepTheirOwnIds()
    {
        using var limit = new CancellationTokenSource(TimeSpan.FromSeconds(15));
        var stop = limit.Token;
        var arrived = new TaskCompletionSource(TaskCreationOptions.RunContinuationsAsynchronously);
        var release = new TaskCompletionSource(TaskCreationOptions.RunContinuationsAsynchronously);
        async Task<string> Echo(string word)
        {
            if (word == "Åbo")
            {
                arrived.SetResult();
                await release.Task.WaitAsync(stop);
            }
            return word;
        }

        var requests = new Pipe();
        var replies = new Pipe();
        var serverSide = new StreamServerTransport(requests.Reader.AsStream(),
            replies.Writer.AsStream(), "memory");
        var clientSide = new StreamClientTransport(requests.Writer.AsStream(), replies.Reader.AsStream());
        await using var server = McpServer.Create(serverSide, new McpServerOptions
        {
            ServerInfo = new() { Name = "memory", Version = "1" },
            ToolCollection = [McpServerTool.Create(Echo, new() { Name = "echo" })]
        });
        var running = server.RunAsync(stop);
        await using (var client = await McpClient.CreateAsync(clientSide, Options(), cancellationToken: stop))
        {
            async Task<string> Send(string word)
            {
                var response = await client.CallToolAsync("echo", new Dictionary<string, object?>
                    { ["word"] = word }, cancellationToken: stop);
                return ((TextContentBlock)response.Content.Single()).Text;
            }

            var first = Send("Åbo");
            await arrived.Task.WaitAsync(stop);
            Assert.AreEqual("東京", await Send("東京"));
            Assert.IsFalse(first.IsCompleted);
            release.SetResult();
            Assert.AreEqual("Åbo", await first);
        }
        await requests.Writer.CompleteAsync(); // EOF on the server’s input stream.
        await running.WaitAsync(stop);
    }

    [TestMethod]
    public async Task BrokenReplyCannotCreateAClient()
    {
        using var limit = new CancellationTokenSource(TimeSpan.FromSeconds(10));
        var replies = new Pipe();
        var requests = new Pipe();
        var side = new StreamClientTransport(requests.Writer.AsStream(), replies.Reader.AsStream());
        var opening = McpClient.CreateAsync(side, Options(), cancellationToken: limit.Token);
        using var reader = new StreamReader(requests.Reader.AsStream());
        Assert.IsNotNull(await reader.ReadLineAsync(limit.Token));
        await replies.Writer.WriteAsync(Encoding.UTF8.GetBytes("{broken\n"), limit.Token);
        await replies.Writer.CompleteAsync();
        try
        {
            await using var unexpected = await opening;
            Assert.Fail("The faulty peer never supplied capabilities.");
        }
        catch (Exception ex) when (ex is McpException or IOException or JsonException)
        {
            Assert.IsFalse(limit.IsCancellationRequested);
        }
    }

    [TestMethod]
    public async Task ChildCanDrainDiagnosticsAndExit()
    {
        // From Tests/bin/Debug/net10.0, go back to the workspace.
        var start = new ProcessStartInfo("dotnet")
        {
            WorkingDirectory = Path.GetFullPath("../../../..", AppContext.BaseDirectory),
            ArgumentList = { "Server/bin/Debug/net10.0/Server.dll", "--pressure" },
            UseShellExecute = false,
            RedirectStandardInput = true,
            RedirectStandardOutput = true,
            RedirectStandardError = true
        };
        using var child = Process.Start(start) ?? throw new InvalidOperationException();
        using var limit = new CancellationTokenSource(TimeSpan.FromSeconds(15));
        var diagnostics = child.StandardError.ReadToEndAsync();
        try
        {
            // Send one request. Keep the stream open until we have the reply.
            const string request = """{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{}},"name":"search_api","arguments":{"path":"fixtures/Atlas.dll","nameContains":"ReadAsync"}}}""";
            await child.StandardInput.WriteLineAsync(request);
            await child.StandardInput.FlushAsync();
            var line = await child.StandardOutput.ReadLineAsync(limit.Token);
            Assert.IsNotNull(line);
            using var reply = JsonDocument.Parse(line);
            var root = reply.RootElement;
            Assert.AreEqual(3, root.GetProperty("id").GetInt32());
            var rows = root.GetProperty("result").GetProperty("structuredContent")
                .GetProperty("declarations");
            Assert.AreEqual(2, rows.GetArrayLength());

            child.StandardInput.Close();
            await child.WaitForExitAsync(limit.Token);
            Assert.AreEqual(0, child.ExitCode);
            var text = await diagnostics;
            Assert.IsTrue(text.Length > 256 * 1024);
            StringAssert.Contains(text, "Matches: 2");
        }
        finally
        {
            if (!child.HasExited)
            {
                child.Kill();
                await child.WaitForExitAsync();
            }
        }
    }

    [TestMethod]
    public void RecheckSizeAfterListing()
    {
        var root = Directory.CreateTempSubdirectory("Atlas-");
        string file = Path.Combine(root.FullName, "sample.dll");
        try
        {
            File.WriteAllBytes(file, [42]);
            var store = new DirectoryStore([root.FullName]);
            string key = store.List().Single();
            using (var output = File.OpenWrite(file)) output.SetLength(4 * 1024 * 1024 + 1);
            Assert.ThrowsExactly<McpException>(() => store.OpenRead(key));
            Assert.ThrowsExactly<IOException>(() => new DirectoryStore([root.FullName]));
        }
        finally
        {
            File.Delete(file);
            root.Delete();
        }
    }
}
