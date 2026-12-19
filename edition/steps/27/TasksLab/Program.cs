using ModelContextProtocol.Extensions.Tasks;

if (args is ["memory"])
{
    var first = new InMemoryMcpTaskStore();
    var created = await first.CreateTaskAsync(default);
    var second = new InMemoryMcpTaskStore();
    if (await first.GetTaskAsync(created.TaskId, default) is null ||
        await second.GetTaskAsync(created.TaskId, default) is not null)
        throw new InvalidDataException();
    Console.WriteLine("Original store found it. New store did not.");
    return;
}

if (args is ["local"])
{
    var store = new Ledger("reader");
    var job = store.Edit(Guid.NewGuid().ToString(), framework: "net10.0");
    store.Edit(job.Id, item => Scan.Advance(item, false));
    var again = new Ledger("reader").Edit(job.Id);
    if (again.State != "input_required" || again.Reports.Single().Rows.Count != 4)
        throw new InvalidDataException();
    Console.WriteLine("Reopened one report with four rows.");
    return;
}

if (args is ["peer", var profile])
{
    var store = new Ledger(profile == "guest" ? "visitor" : "reader", profile == "future" ? 2 : 0);
    await new Peer(store).Serve();
    return;
}

using var deadline = new CancellationTokenSource(TimeSpan.FromMinutes(2));
var reader = new Reader(deadline.Token);
if (args is ["quick"])
{
    await reader.Quick();
    return;
}

if (args is ["worker", var mode])
{
    Console.WriteLine("ready");
    string id = Console.ReadLine() ?? throw new EndOfStreamException();
    new Ledger("reader").Edit(id, job =>
    {
        if (job.State != "working") return;
        try
        {
            if (mode == "fault") throw new InvalidOperationException();
            Scan.Advance(job, mode == "changed");
        }
        catch (Exception ex) when (ex is IOException or InvalidOperationException)
        {
            job.State = "failed";
            job.Updated = DateTimeOffset.UtcNow;
        }
    }, interrupt: mode == "interrupt");
    return;
}

if (args is ["submit" or "status" or "accept" or "interrupt" or "resume"])
{
    await reader.Run(args[0]);
    return;
}

if (args is ["checks"])
{
    await reader.Checks();
    return;
}
if (args is ["debug"])
{
    Console.Error.WriteLine($"Reader PID {Environment.ProcessId}. Attach and press Enter.");
    Console.ReadLine();
    await reader.Run("status");
    return;
}
throw new ArgumentException("Choose a printed trial.");
