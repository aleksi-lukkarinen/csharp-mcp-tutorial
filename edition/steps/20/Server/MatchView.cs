public static class MatchView
{
    public const string Uri = "ui://atlas/matches";
    public const string Type = "text/html;profile=mcp-app";
    public const string Html = """
        <!doctype html>
        <html lang="en">
        <head>
          <meta charset="utf-8">
          <title>Atlas count</title>
          <style>
            :root { color-scheme: light dark; font: 1rem/1.5 system-ui; }
            body { border-inline-start: .35rem solid #138478; padding: 1rem; }
            output { font-size: 1.4rem; font-weight: bold; }
            summary { cursor: pointer; }
          </style>
        </head>
        <body>
          <output>Waiting for the ReadAsync count…</output>
          <details>
            <summary>What is counted?</summary>
            Public declarations matching ReadAsync in Atlas.dll. No code ran from that DLL.
          </details>
          <script>
            const out = document.querySelector("output");
            const send = body => parent.postMessage({jsonrpc: "2.0", ...body}, "*");
            let ready = false;
            addEventListener("message", event => {
              const m = event.data;
              if (event.source !== parent || m?.jsonrpc !== "2.0") return;
              if (!ready && m.id === 1 && m.result?.protocolVersion === "2026-01-26") {
                ready = true;
                send({method: "ui/notifications/initialized", params: {}});
              } else if (ready && m.method === "ui/notifications/tool-result") {
                const n = m.params?.structuredContent?.count;
                out.textContent = !m.params?.isError && Number.isSafeInteger(n) && n >= 0
                  ? "ReadAsync matches: " + n : "Count unavailable";
              } else if (m.method === "ui/resource-teardown") {
                ready = false;
                send({id: m.id, result: {}});
              }
            });
            send({id: 1, method: "ui/initialize", params: {
              protocolVersion: "2026-01-26",
              appInfo: {name: "atlas-count", version: "1.0.0"},
              appCapabilities: {availableDisplayModes: ["inline"]}
            }});
          </script>
        </body>
        </html>
        """;
}
