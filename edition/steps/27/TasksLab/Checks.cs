using ModelContextProtocol;
using ModelContextProtocol.Extensions.Tasks;

sealed partial class Reader
{
    static async Task Refusal(Func<Task> call)
    {
        try { await call(); }
        catch (McpProtocolException ex) when (ex.ErrorCode == McpErrorCode.InvalidParams)
        {
            return;
        }
        throw new InvalidDataException("Expected a refusal.");
    }

    public async Task Checks()
    {
        var key = Guid.NewGuid();
        string original;
        await using (var first = await Connect())
            original = await Start(first, key);
        await using var client = await Connect();
        string same = await Start(client, key);
        if (original.Length == 0 || same != original) throw new InvalidDataException();
        await Refusal(() => Start(client, key, "net9.0"));
        Console.WriteLine("Replayed one intent. Rejected changed input.");

        foreach (var profile in new[] { "guest", "future" })
        {
            await using var other = await Connect(profile);
            await Refusal(() => other.GetTaskAsync(original, stop).AsTask());
            await Refusal(() => other.CancelTaskAsync(original, stop).AsTask());
        }
        Console.WriteLine("Denied other reader and expired handle.");

        await client.CancelTaskAsync(original, stop);
        await Work(original, "finish");
        if (await Inspect(client, original) is not CancelledTaskResult)
            throw new InvalidDataException("Unexpected cancellation outcome.");

        string fault = await Start(client, Guid.NewGuid());
        await Work(fault, "fault");
        if (await Inspect(client, fault) is not FailedTaskResult failed ||
            failed.Error.GetProperty("code").GetInt32() != -32603)
            throw new InvalidDataException("Expected internal error.");

        string changed = await Start(client, Guid.NewGuid());
        await Work(changed, "changed");
        if (await Inspect(client, changed) is not CompletedTaskResult error ||
            !error.Result.GetProperty("isError").GetBoolean())
            throw new InvalidDataException("Expected a completed tool error.");
        Console.WriteLine("Changed input produced a tool error.");

        string last = await Start(client, Guid.NewGuid());
        await Work(last, "first");
        await Answer(client, last, "decline");
        await client.CancelTaskAsync(last, stop);
        await Finish(client, last, 1);
        Console.WriteLine("Cancelled before work. Fault recorded. Completed won the late race.");
    }
}
