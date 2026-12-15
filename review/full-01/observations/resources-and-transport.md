# Protocol lab observations

Linux x64 with .NET SDK 10.0.405, MCP Core 2.4.1 and revision 2026-07-28. Temporary working copies used the Chapter 8 comparison project and staged the new increments. These development runs supplement the rendered replay. No native Windows shells, GUI IDEs, paid hosts, interactive assistants, managed account, private HTTP deployment, sign-in or Postman Web with Desktop Agent were exercised here. Inspector Web means a local Inspector 2.19.0 session in automated Chromium on Linux. Postman here means CLI 1.97.2 on Linux with no sign-in. Registration, local policy and native command spelling remain Windows checks.

## 14

- C# reports exited 0 with matching SHA-256, atlas://reports/{id}, atlas://reports/1 and both declarations. The text in the read agreed with embedded content. In fresh children missing and forbidden exited 2 with protocol error -32602. An isolated build with 9 and 14 passed 4 tests, including the independent shelves and fifth-report limit.
- Inspector showed the Guide and fingerprint media, rejected template id 1 before a save, then showed both the report link and the two signatures after save_report. List updated and Refresh brought the resource count to three. A stale error remained visible after Refresh until a different item was selected and Report 1 read afresh.
- Postman CLI launched six separate children. Resources list, two fixed reads and save_report succeeded with status 0. The snapshot URI in a new child failed with status 1 and the unavailable message. The private key failed with status 1 and the CLI label resource_not_found. The latter does not establish server dispatch.

## 15

- C# prompt prefixes Re, No and Z returned status 0. Compiler and test checks through the prompt components passed. The direct get rejects incomplete arguments even though a completion offers a longer choice.
- Inspector's member field offered ReadAsync for Re. Get Prompt showed the user role and the overload containing CancellationToken. The report template suggested 1 after the save and the report read succeeded in the same process.
- Postman CLI list and gets for ReadAsync and NoSuchMember returned 0. Getting Re returned 1 and -32602.

## 17

- C# pages showed Fingerprint and Guide, Report 1 and Report 2, then five entries on a fresh traversal. The invented cursor returned 2 and -32602. Counts at 0, 4 and 5 simulated seconds were 3, 3 and 4 for two fetches. The subscription was acknowledged before the second save. List changed at zero simulated seconds from 3 to 4. All three positive clients returned 0.
- In a disposable staged copy with Chapters 9, 14, 15 and 17, omitting only cache.Invalidate() made the watch client return 1 and the freshness test fail. The test runner reported 6 passed, 1 failed, status 2. Restoring that line and rebuilding gave 7 passed, status 0.
- Inspector Web showed subscriptions/listen pending and notifications/subscriptions/acknowledged, then notifications/resources/list_changed carrying the same ID. In the staged paging build, Refresh showed three items. The read-only launch reported Failed to save pagination setting when Paginated was toggled. The page-boundary claims rely on the C# calls and test.

## 21

- Staging through Chapter 17 plus the 21 increment built both the solution and the separate Loopback project with zero warnings and errors, and all 13 staged tests passed. The C# Streamable HTTP client made separate discover, list and call POSTs to the loopback peer. Three fresh processes produced counts 2, 0 and 2, all status 0, while the listener's process stayed alive. A standalone listener stopped on SIGINT with exit 0. A call with no listener then exited 2.
- Inspector Web showed the 2026-07-28 card, search_api and both declarations, then an empty declarations array for NoSuchMember. Network showed POST 200 for both calls. Postman CLI with --no-login returned the same arrays and status 0 for each call.
- A separate local sender with the synthetic atlas-reader-demo identity confirmed status 200 and a text/event-stream event whose decoded result contained the two signatures shown in the lesson. A mismatched name header produced 400 and -32020. A disallowed Origin produced 403 with no body. A consistently unsupported revision produced 400 and -32022. The unknown method produced 404 and -32601. Only public argument values and normalized trace fields are shown. There was no login or token exchange. The protected HTTPS flow is a separate paper exercise.

A further combined check using edition.course.state(21) as it stood during the integration session included the Chapter 18 variant files and Chapter 19 dispatch. Both builds had zero warnings and errors, all 16 tests passed and the ten selected stdio commands kept their expected statuses. The three HTTP calls again returned 2, 0 and 2 declarations and the listener stopped on SIGINT.

A cross-check while later chapters were in development included the catalog and discovery increments. The concurrent reply test timed out on the earlier peer implementation during shutdown. Incorporating the explicit end of the request pipe from the Chapter 19 author and rebuilding yielded 25 passed, zero failed or skipped. The ten Chapter 14, 15 and 17 stdio modes above retained their expected statuses. This staging run was a compatibility check while the other increments were evolving.

The tagged C# SDK resource and server implementation files and tagged prompt and completion specification sources were reachable from their official repositories. Direct requests to modelcontextprotocol.io were blocked by the test network. The public website pages themselves were not observed.
