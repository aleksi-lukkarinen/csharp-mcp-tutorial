using System.Diagnostics;
using Microsoft.VisualStudio.TestTools.UnitTesting;

[TestClass]
public sealed class FreshnessTests
{
    [TestMethod]
    public async Task ExpiryAndNotificationEachCauseAnotherFetch()
    {
        foreach (var mode in new[] { "cache", "watch" })
        {
            var start = new ProcessStartInfo("dotnet")
            {
                WorkingDirectory = Path.GetFullPath("../../../..", AppContext.BaseDirectory),
                ArgumentList = { "Client/bin/Debug/net10.0/Client.dll", mode },
                UseShellExecute = false, RedirectStandardOutput = true, RedirectStandardError = true
            };
            using var child = Process.Start(start) ?? throw new InvalidOperationException();
            var output = child.StandardOutput.ReadToEndAsync();
            var log = child.StandardError.ReadToEndAsync();
            using var limit = new CancellationTokenSource(TimeSpan.FromSeconds(30));
            try
            {
                await child.WaitForExitAsync(limit.Token);
                Assert.AreEqual(0, child.ExitCode, await log);
                StringAssert.Contains(await output, mode == "cache" ? "3, 3, 4" : "3 to 4");
            }
            finally
            {
                if (!child.HasExited) child.Kill(entireProcessTree: true);
            }
        }
    }
}
