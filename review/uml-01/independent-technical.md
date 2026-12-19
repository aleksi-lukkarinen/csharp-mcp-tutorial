# Independent technical review of the sequence diagrams

**UML 08 passed the targeted review.** I found no technical blocker. The 56 ZIP entries matched the extracted reading copy and its inventory. The ZIP SHA-256 was `c1f34f7b93cfe0823cf590e97e86cfaba6aae11eb38d4a92dcb041e3922a320f`.

## Agent Harness in UML 08

Both readers define the agent harness before the first diagram. The explanation agrees with the later section on host capabilities. The harness coordinates the work, checks permission and routes results. The input builder assembles the input.

- In the first example, the LLM sends its proposal to the harness at step 5. The builder receives the approved result at 6. The LLM first receives the signatures at 7.
- The combined sequence runs from Agent Harness through MCP Client, Assembly Inspector, Inference Service and Hosted Search to LLM. The provider handles the reference search. The inference service returns the local proposal to the harness at 12. The harness authorizes one inspection at 13 after checking the user’s decision. The client calls the inspector at 14. The shorter example follows the same order at 8–10.
- All three changed diagrams retained their 15 participant positions, 13 connections, 29 execution ranges and 40 notes. I checked 616 states across 44 steps and inspected light and dark screenshots. The longer name fit its headings and notes. No moving label obscured it. Both continuation options restored the same five and eight items. The affected pages retained their links, and local targets resolved.

## Broader checks on UML 07

The ten diagram chapters and continuous reader shared 13 diagrams and 102 steps. I checked 1,428 chapter states, all 51 participant positions, 38 map connections, 88 execution ranges and 80 notes. The previous call and response codes were gone. Rows, controls and slider descriptions used ordinary numbers from 1. “Definition” cleared “Last inference” throughout the sampled return at step 9. The interrupted worker write left the store inactive. The replacement resumed at step 8.

The light and dark views, zoom, expansion and continuation controls worked in the tested scenarios. Small overviews benefit from zoom. I used Playwright 1.62.0 with headless Chromium 156.0.8078.79 on Linux, intercepted loopback requests and a 390 × 844 phone emulation on UML 07. The current personal programming tutorial guidance and repository edition rules were available. External destinations, physical devices, Windows, other browsers and editorial acceptance were outside this check.
