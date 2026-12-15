using System.Diagnostics;
using System.Text.Json;
using Microsoft.VisualStudio.TestTools.UnitTesting;

[TestClass]
public sealed class StopTests
{
    [TestMethod]
    public async Task CancelOneActiveScanThenIgnoreLateCancellation()
    {
        var start = new ProcessStartInfo("dotnet")
        {
            WorkingDirectory = Path.GetFullPath("../../../..", AppContext.BaseDirectory),
            ArgumentList = { "Server/bin/Debug/net10.0/Server.dll",
                "--root", "fixtures", "--root", "copies" },
            UseShellExecute = false,
            RedirectStandardInput = true,
            RedirectStandardOutput = true,
            RedirectStandardError = true
        };
        using var child = Process.Start(start) ?? throw new InvalidOperationException();
        using var limit = new CancellationTokenSource(TimeSpan.FromSeconds(20));
        var errors = child.StandardError.ReadToEndAsync();
        child.StandardInput.AutoFlush = true;

        async Task Call(int id, string name, object arguments, string? progress = null)
        {
            var meta = new Dictionary<string, object>
            {
                ["io.modelcontextprotocol/protocolVersion"] = "2026-07-28",
                ["io.modelcontextprotocol/clientCapabilities"] = new { }
            };
            if (progress != null) meta.Add("progressToken", progress);
            var message = new { jsonrpc = "2.0", id, method = "tools/call",
                @params = new { _meta = meta, name, arguments } };
            await child.StandardInput.WriteLineAsync(JsonSerializer.Serialize(message));
        }

        Task Cancel(int requestId) => child.StandardInput.WriteLineAsync(JsonSerializer.Serialize(
            new { jsonrpc = "2.0", method = "notifications/cancelled", @params = new { requestId } }));

        async Task<JsonElement> Read()
        {
            var line = await child.StandardOutput.ReadLineAsync(limit.Token);
            Assert.IsNotNull(line);
            return JsonSerializer.Deserialize<JsonElement>(line);
        }

        try
        {
            await Call(41, "scan_api", new { nameContains = "ReadAsync", mode = "hold" }, "scan-a");
            var update = await Read();
            Assert.AreEqual("notifications/progress", update.GetProperty("method").GetString());
            Assert.AreEqual("scan-a", update.GetProperty("params").GetProperty("progressToken").GetString());

            var brief = new { nameContains = "NoSuchMember", mode = "brief" };
            await Call(42, "scan_api", brief);
            var b = await Read();
            Assert.AreEqual(42, b.GetProperty("id").GetInt32());
            Assert.AreEqual(0, b.GetProperty("result").GetProperty("structuredContent")
                .GetProperty("matches").GetInt32());

            await Cancel(41);
            await Call(43, "scan_outcome", new { });
            var report = await Read();
            Assert.AreEqual(43, report.GetProperty("id").GetInt32());
            var receipt = report.GetProperty("result").GetProperty("structuredContent");
            Assert.IsTrue(receipt.GetProperty("cancelled").GetBoolean());
            Assert.AreEqual("41", receipt.GetProperty("request").GetString());
            Assert.IsTrue(receipt.GetProperty("numeric").GetBoolean());
            Assert.AreEqual(child.Id, receipt.GetProperty("process").GetInt32());

            // Deliberately simulate a late packet for the already completed B.
            await Cancel(42);
            await Call(44, "scan_api", new { nameContains = "ReadAsync", mode = "brief" });
            var again = await Read();
            Assert.AreEqual(44, again.GetProperty("id").GetInt32());
            Assert.AreEqual(4, again.GetProperty("result").GetProperty("structuredContent")
                .GetProperty("matches").GetInt32());

            child.StandardInput.Close();
            await child.WaitForExitAsync(limit.Token);
            Assert.AreEqual(0, child.ExitCode);
            await errors;
        }
        finally
        {
            if (!child.HasExited) child.Kill();
        }
    }
}
