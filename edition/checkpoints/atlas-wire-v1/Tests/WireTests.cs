using Microsoft.VisualStudio.TestTools.UnitTesting;
using System.Diagnostics;
using System.Text.Json;

[TestClass]
public sealed class WireTests
{
    [TestMethod]
    public async Task SearchReturnsTwoDeclarationsOverStdio()
    {
        // From Tests/bin/Debug/net10.0, go back to the workspace.
        var start = new ProcessStartInfo("dotnet")
        {
            WorkingDirectory = Path.GetFullPath("../../../..", AppContext.BaseDirectory),
            ArgumentList = { "Server/bin/Debug/net10.0/Server.dll", "--root", "fixtures" },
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
            StringAssert.Contains(await diagnostics, "Matches: 2");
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
}
