using System.Globalization;
using ModelContextProtocol.Protocol;
using ModelContextProtocol.Server;
using Serilog;

public sealed class TracedSearch(SearchTools tools, ILogger log)
{
    private long next;

    public static string PublicPath(string path) => path switch
    {
        "fixtures/Atlas.dll" or "copies/Atlas.dll" => path,
        _ => "[other]"
    };

    public static string PublicName(string name) =>
        name is "ReadAsync" or "NoSuchMember" ? name : "[other]";

    public SearchResult Run(string path, string nameContains,
        RequestContext<CallToolRequestParams> request)
    {
        var call = Interlocked.Increment(ref next);
        var id = request.JsonRpcRequest.Id.Id is long number
            ? number.ToString(CultureInfo.InvariantCulture) : "[text]";
        log.Information("PID {Pid} call {Call} request {Id} search_api path {Path} name {Name}",
            Environment.ProcessId, call, id, PublicPath(path), PublicName(nameContains));
        try
        {
            var result = tools.SearchApi(path, nameContains);
            log.Information("Call {Call} returned, declarations = {Count}", call, result.Declarations.Count);
            return result;
        }
        catch
        {
            log.Warning("Call {Call} failed before return", call);
            throw;
        }
    }
}
