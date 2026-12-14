using ModelContextProtocol.Protocol;
using ModelContextProtocol.Client;
using System.Text.Json;
using System.Threading.Channels;

// A single connection with a human peer. Only one request at a time.
public sealed class HandTransport(CancellationTokenSource limit) : IClientTransport, ITransport
{
    private readonly Channel<JsonRpcMessage> inbox = Channel.CreateUnbounded<JsonRpcMessage>();
    public string Name => "Hand exchange";
    public string? SessionId => null;
    public ChannelReader<JsonRpcMessage> MessageReader => inbox.Reader;

    public Task<ITransport> ConnectAsync(CancellationToken cancellationToken = default)
        => Task.FromResult<ITransport>(this);

    public async Task SendMessageAsync(JsonRpcMessage message,
        CancellationToken cancellationToken = default)
    {
        Console.WriteLine(JsonSerializer.Serialize(message));
        if (message is not JsonRpcRequest request)
        {
            return; // A notification needs no reply.
        }

        Console.Error.WriteLine("Enter one reply line.");
        var line = await Task.Run(Console.ReadLine).WaitAsync(limit.Token);
        var reply = JsonSerializer.Deserialize<JsonRpcMessage>(line ?? throw new EndOfStreamException());
        if (reply is not (JsonRpcResponse or JsonRpcError))
        {
            throw new InvalidDataException("Expected a result or error.");
        }

        // Deliver even the mismatched reply. The SDK correlates it.
        await inbox.Writer.WriteAsync(reply, cancellationToken);
        if (!request.Id.Equals(((JsonRpcMessageWithId)reply).Id))
        {
            limit.CancelAfter(TimeSpan.FromSeconds(4));
        }
    }

    public ValueTask DisposeAsync()
    {
        inbox.Writer.TryComplete();
        return ValueTask.CompletedTask;
    }
}
