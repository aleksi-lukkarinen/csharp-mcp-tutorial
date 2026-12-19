# Assembly Inspector · Review of the participant maps and sequence diagrams

**19 December 2026** · [Reading copy](reading-copy.zip) · [Examples and recordings](README.md) · [Check excerpts](checks.txt) · [Digests](SHA256SUMS.txt)

**Awaiting the owner’s editorial decision.** The [independent reader](first-pass.md) recommended review. The [assessment](editorial.json) binds 105 decisions to this [inventory](inventory.json). The [separate technical review](independent-technical.md) describes the checks performed on successive builds. Human comprehension, accessibility and publication approval remain separate questions.

## What changed

**Identify who runs each part.** The agent harness is the software that manages the agent’s work. In this example it runs inside the local application. The combined map groups the inference service, hosted documentation search and large language model under **LLM provider**. The Introduction explains how one company can offer both an assistant and the service, and how two companies can share the work. The server-selection example labels its two distinct sources **Two MCP servers**.

**Follow the connections.** Each of the 13 maps draws one connection for each pair of participants that exchange messages in that example. The agent harness reaches Assembly Inspector through its MCP client. The inference service contacts the LLM and can use hosted search. The LLM never reads the DLL. Each participant has a fixed illustration and name. The inspector examines a file marked DLL under a magnifier. Hosted search looks through a reference book.

**Read the sequence.** The combined lifelines run from left to right in this order.

1. Agent Harness
2. MCP Client
3. Assembly Inspector
4. Inference Service
5. Hosted Search
6. LLM

The diagram follows UML conventions for an interaction frame, participant headers, dashed lifelines, execution bars, synchronous and asynchronous arrows, signals and replies. The number beside each arrow gives the step. The selector, counter and heading use the same unpadded numbers. Arrows can cross unrelated lifelines. Only the endpoint receives the message.

**Understand the message.** All 102 steps explain what is being sent and why it matters. At [step 12](chain-light.png) the inference service returns the documentation query and answer, then asks the app to inspect a file. The proposed search has yet to run. At [step 18](chain-dark-evidence.png) the LLM first receives the two declarations. Where a request number helps the reader match out-of-order replies, the sentence explains which calculation it identifies.

A folded note explains the receiving action where space permits. The same action appears in the text panel for all steps. An interruption stops short of the receiving lifeline. A refusal reaches the participant enforcing the rule. Time is ordinal. Routine returns and internal work can be omitted. We use the lost-message symbol to illustrate interrupted delivery, a lost connection and an uncommitted update. These are teaching diagrams. A request to the OMG UML 2.5.1 specification PDF returned HTTP 403, so a fresh normative comparison could not be completed. No formal UML conformance assessment is claimed.

**Choose the appearance.** Light is the default even on a dark desktop. Dark changes the whole visualization, including the toolbar, slider, artwork, diagram, labels, payload, context list, explanation and transcript. The rest of the book retains its own typography and colors. Layout and theme are separate settings. Both use browser storage when possible. The reader also carries the two choices on same-folder chapter links for local files and when storage is denied. A separately reopened file may use its own setting. Playback position is local to each diagram.

## Review and repairs

[Illustrated diagrams](https://github.com/aleksi-lukkarinen/csharp-mcp-tutorial/commit/03c85dca23d478d2aeb0f4f987b33e46e8eaebc6), [revised explanations](https://github.com/aleksi-lukkarinen/csharp-mcp-tutorial/commit/cba9501c4a0af113497f458a2330996551854cb6) and [consistent agent harness terminology](https://github.com/aleksi-lukkarinen/csharp-mcp-tutorial/commit/65c9966998d3093bfcfee48b28b798c279b58e2d) follow the [earlier sequence review](../sequence-01/README.md).

The current personal programming-tutorial guidance was available and used privately alongside the edition guidance and the repository reader controls. GPT-6.3-Astra at extra high reasoning effort edited the diagram messages and teaching narrative. The coordinating agent implemented the diagrams, revised labels and role explanations, and handled tests and packaging. Two other AI agents reviewed the rendered material independently.

1. Early checks found long captions touching execution bars and a security example with an unrelated participant in the path. The current spacing and connector routes keep them apart.
2. The last inference used to compare its input with a history that already included the final answer. The current explanation checks the delivered evidence. A proposal sent to the harness and a write to an output pipe use one-way arrows.
3. The worker in Chapter 20 previously had a continuous execution bar while stopped. Both readers show a gap at steps 5 and 6. The interruption at 7 leaves the database unchanged. A new worker resumes at 8.
4. Context operations and kinds of evidence now have their own fields. Editing a sentence no longer decides whether the LLM has received the signatures. The text panel, history, numbered transcript and printed version use the same plain-language descriptions.
5. The moving definition once obscured the beginning of the inference note. The revised label clears the note on its return. The technical reviewer checked 1,428 states across the 102 steps at this point.
6. Build 08 defines the agent harness before the first illustration and uses the same name in Chapter 21. The independent reviewers revisited the three affected diagrams. The technical reviewer checked 616 states across their 44 steps. Both recordings and all ten screenshots come from the final reading files. An isolated rebuild of the tracked source reproduced the final ZIP byte for byte.

## Evidence and scope

The test host ran Debian GNU/Linux 13 on x86-64, Python 3.12.14, .NET SDK 10.0.405, Playwright 1.62.0 and headless Chromium 156.0.8078.79. See the [authoring workflow](../../edition/WORK.md) and [sanitized excerpts](checks.txt). Each replay used a fresh workspace.

| Check | Result |
| --- | --- |
| Solution and edition | Seven baseline projects built with zero warnings and errors. All 11 baseline and 29 edition tests passed. The verifier rejected 36 intentionally damaged copies, including changed notation, a wrong destination and a false successful delivery. |
| Diagrams | The tests followed 102 events in 13 diagrams and both readers. They checked fixed participants, 38 relationships, 88 execution bars, arrowheads, dashed replies, travel, receipt, loss, pause, replay, speed, keyboard control and reduced motion. A receiving action appears in the text for every event. There are 80 additional in-diagram notes. |
| Context bars | The [counter check](context_check.py) read the labels, colored blocks, scale and history length at 44 steps in both themes and both readers. The [worked example](README.md#read-the-two-bars) explains why the values can differ. |
| Color and state | The lowest sampled text contrast ratios were 5.74 to 1 in Light and 7.18 to 1 in Dark. These are measurements of rendered control, message and arrow-label colors. They do not constitute an accessibility certification. Both choices survived navigation, reload and theme changes during paused playback. With storage blocked, the book’s links carried both settings. |
| Layout | The combined loop passed 42 layout and expansion combinations. Another 162 expanded views per theme covered three examples, 18 window sizes and all three layouts. The short and wide windows included 1,920 × 475. These checks cover panel dimensions and overflow. |
| Reading and print | All 38 pages passed 228 width and text-size combinations. Chromium followed 37 titles and returns and 32 previous and next pairs with scripts on and off. The standalone reader passed 1,097 local links and 21 embedded download links. Browser checks included 15 downloads over loopback and 765 Copy payloads. A4 PDF text contained all 102 step titles, payloads and explanations. |
| Folder names and links | The extra layout run used a nested folder with spaces, `C#`, an ampersand and accented letters. With storage blocked, we exercised the click handler on all 40 HTML files, including the compatibility and standalone readers. We built Windows file URLs as strings and checked 4,729 local paths and fragments against the ZIP. All 3,189 links between HTML files carried the settings. All 526 web and embedded data links retained their original targets. |
| Prior review | All 765 listing texts and targets, 1,253 bookmark destinations, 299 section headings and 15 companion downloads agree with the earlier reading copy. The 252 reference uses match the [earlier live audit of 200 URLs](../four-parts-01/technical/external-links.csv). This comparison was offline. |
| Replay | The [copy](runs/direct-copy.json) and [download](runs/direct-download.json) routes both reached the capstone and restored the real server. Both matched the previous direct runs, including six client checks, eight typed exchanges, four manual reply cases, seven schema projections and 218 subsequent trials per route. All 25 final chapter tests and 28 capstone tests passed on each route. |
| Companion projects | The unchanged comparison projects were checked in build 03. Their bytes match the final build 08 downloads, including the [final project](assembly-inspector-final.zip). Checks covered real stdio exchanges, schema validation, expected failures and project tests. See [protocol](messages/protocol.json), [exchanges](messages/exchanges.json) and [dependencies](messages/dependencies.json). |
| Recordings | A controlled browser clock sampled the actual player at 1.5×. Both H.264 recordings decoded completely at 24 frames per second. Phone and tablet screenshots use simulated viewports. |

Use `python review/uml-01/compare.py` from the repository root to recheck the reader, inventories, earlier reference list and preserved replay records offline with lxml. With Playwright and Chromium available, `python review/uml-01/layout_check.py` tests the ZIP directly. It intercepts page requests locally. Neither script publishes or changes the book.

## Remaining verification

- The combined overview has small labels on narrow phones. Expand, zoom and pan for close reading, or use the action panel and transcript. Chromium returned `ERR_BLOCKED_BY_ADMINISTRATOR` when opening the extracted index directly with scripts enabled and disabled. The navigation tests used local origins and loopback. Native Windows and Android file opening, physical touch, other rendering engines, assistive technologies and real printing remain unverified.
- The [Windows checklist](../four-parts-01/windows-review.md) and [per-shell worksheet](../four-parts-01/windows.csv) apply to the unchanged exercises. Direct Linux replay cannot verify Command Prompt, PowerShell 7 or Git Bash on Windows, managed installations, either IDE’s debugging UI or client-specific permissions. Earlier Linux shell and Postman checks remain [separate evidence](../four-parts-01/runs/README.md).
- No live inference endpoint, paid assistant, browser consent or operating-system sandbox was exercised in this revision. The examples distinguish illustrative internals from observable application behavior. The previous editions and publication remain intact.
