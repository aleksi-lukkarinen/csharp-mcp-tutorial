using ModelContextProtocol.Protocol;
using ModelContextProtocol.Server;

public static class ReportLifetime
{
    public static void Attach(McpServerOptions options)
    {
        options.Filters.Request.ListResourcesFilters.Insert(0, next => async (request, token) =>
        {
            var page = await next(request, token);
            page.TimeToLive = TimeSpan.FromSeconds(5);
            page.CacheScope = CacheScope.Private;
            return page;
        });
    }
}
