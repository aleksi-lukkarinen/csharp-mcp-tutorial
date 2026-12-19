using ModelContextProtocol;
using ModelContextProtocol.Protocol;

// One owner and one shelf for the lifetime of this practice process.
public sealed class Receipts(ReportShelf shelf)
{
    private readonly Dictionary<string, (string Member, CallToolResult Reply)> saved = [];
    private readonly Lock gate = new();

    public CallToolResult Save(string member, string operation)
    {
        if (operation is not ("A" or "B")) throw new McpException("Choose A or B.");
        lock (gate)
        {
            if (saved.TryGetValue(operation, out var previous))
            {
                if (previous.Member != member) throw new McpException("Intention changed.");
                return previous.Reply;
            }
            var reply = shelf.Save(member);
            saved.Add(operation, (member, reply));
            return reply;
        }
    }
}
