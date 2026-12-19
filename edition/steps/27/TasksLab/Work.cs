using ModelContextProtocol.Client;
using ModelContextProtocol.Extensions.Tasks;
using ModelContextProtocol.Protocol;
using System.Diagnostics;
using System.Text.Json;

sealed partial class Reader
{
    const string Ticket = "TasksLab/resume.txt";

    async Task Work(string id, string mode, McpClient? close = null)
    {
        var setup = new ProcessStartInfo("dotnet")
        {
            ArgumentList = { App, "worker", mode }, UseShellExecute = false,
            RedirectStandardInput = true, RedirectStandardOutput = true
        };
        using var child = Process.Start(setup)!;
        try
        {
            if (await child.StandardOutput.ReadLineAsync(stop) != "ready")
                throw new InvalidDataException("Worker launch failed.");
            if (close != null)
            {
                await close.DisposeAsync(); // Disconnect before allowing the first scan.
                Console.WriteLine("MCP connection closed. Releasing worker.");
            }
            await child.StandardInput.WriteLineAsync(id);
            child.StandardInput.Close();
            await child.WaitForExitAsync(stop);
            if (child.ExitCode != (mode == "interrupt" ? 17 : 0))
                throw new InvalidDataException("Unexpected worker exit.");
        }
        finally
        {
            child.StandardInput.Close();
        }
    }

    async Task<GetTaskResult> Inspect(McpClient client, string id)
    {
        var state = await client.GetTaskAsync(id, stop);
        if (state.TaskId != id) throw new InvalidDataException("Wrong handle.");
        Console.WriteLine($"{state.Status} | created {state.CreatedAt:O}");
        if (state is InputRequiredTaskResult pending)
        {
            if (pending.InputRequests == null) throw new InvalidDataException();
            var question = pending.InputRequests.Single();
            var form = question.Value.ElicitationParams;
            if (question.Key != "compare" || form?.Mode != "form" ||
                form.Message != Scan.Question || form.RequestedSchema?.Properties.Count != 0)
                throw new InvalidDataException("Unexpected question.");
            Console.WriteLine(form.Message);
        }
        await Wait(state.PollIntervalMs);
        return state;
    }

    async Task Answer(McpClient client, string id, string action)
    {
        if (await Inspect(client, id) is not InputRequiredTaskResult)
            throw new InvalidDataException("No outstanding request.");
        var answer = new ElicitResult { Action = action };
        if (action == "accept") answer.Content = new Dictionary<string, JsonElement>();
        await client.UpdateTaskAsync(new()
        {
            TaskId = id,
            InputResponses = new Dictionary<string, InputResponse>
            {
                ["compare"] = InputResponse.FromElicitResult(answer)
            }
        }, stop);
    }

    async Task Finish(McpClient client, string id, int expected)
    {
        GetTaskResult state;
        do { state = await Inspect(client, id); }
        while (state is WorkingTaskResult);
        if (state is not CompletedTaskResult done ||
            (done.Result.TryGetProperty("isError", out var flag) && flag.GetBoolean()))
            throw new InvalidDataException("No successful report.");
        Show(done.Result.GetProperty("structuredContent"), expected);
    }

    public async Task Run(string operation)
    {
        await using var client = await Connect();
        if (operation == "submit")
        {
            string handle = await Start(client, Guid.NewGuid());
            if (handle == "") throw new InvalidDataException("No task created.");
            File.WriteAllText(Ticket, handle);
            await Work(handle, "first", client);
            Console.WriteLine("First checkpoint saved.");
            return;
        }

        string id = File.ReadAllText(Ticket);
        switch (operation)
        {
            case "status":
                await Inspect(client, id);
                break;
            case "accept":
                await Answer(client, id, operation);
                if (await Inspect(client, id) is not WorkingTaskResult) throw new InvalidDataException();
                break;
            case "interrupt":
                await Work(id, "interrupt");
                if (await Inspect(client, id) is not WorkingTaskResult) throw new InvalidDataException();
                Console.WriteLine("Exit 17 before commit. Still working.");
                break;
            case "resume":
                await Task.WhenAll(Work(id, "finish"), Finish(client, id, 2));
                Console.WriteLine("Two targets. The history is still incomplete.");
                break;
            default:
                throw new ArgumentException("Choose a printed trial.");
        }
    }
}
