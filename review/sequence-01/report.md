# Assembly Inspector · Review of the interactive diagrams

**19 December 2026** · [Open the review](README.md) · [Reading ZIP](reading-copy.zip) · [Verification excerpts](checks.txt) · [Digests](SHA256SUMS.txt)

**Ready for the owner’s editorial review.** This copy is unpublished. The [independent reader](first-pass.md) recommended review after checking [105 instructional decisions](editorial.json) against the final [inventory](inventory.json). The [separate technical reviewer](independent-technical.md) reproduced the alignment and history bugs and checked the repairs. Neither review establishes how a human learner will interpret the course.

## What to look for

1. In Chapter 3, stop after the tool definition arrives. The client now has the contract. The server has yet to search the assembly. Advancing one row sends the first search request. The client stays on the left when the server replies. The active arrow, progress marks and receiving operation identify where the interaction stands.
2. In Chapter 1, watch the six participants in the combined loop. At step 15 the MCP client has the declarations. At step 16 the result joins the application’s history. At step 18 the model first receives that evidence. The two counts can differ even though every participant has behaved correctly.
3. At a lost connection, distinguish interruption from a delivered refusal. Check the outcome text before deciding whether work happened. A missing acknowledgment can leave a completed write uncertain to its caller.
4. Pause a message in transit. Rotate the screen or switch between **Stacked** and **Side by side**. The map and explanation move to use the space. The participant order stays fixed. Select **Auto** to restore automatic layout.

The player uses inline SVG and the same events as the printed transcript. It needs no external assets, hosted service or inference account. The explanatory animations illustrate the lesson. They do not capture hidden provider logic or a live model’s reasoning.

## Version and review history

The [source increment](https://github.com/aleksi-lukkarinen/csharp-mcp-tutorial/commit/ddecc14d2d18361ebd38ef11dee06ceb46f7dbd6) follows the [earlier reading copy](../four-parts-01/README.md). It revises the player, diagrams, chapter guidance and checks. The current personal programming-tutorial guidance was available and used privately alongside the edition rules and repository reader controls. A separate GPT-6.3-Astra author at extra high reasoning effort handled the narrative and continuity pass. The coordinating agent implemented the player and assembled the evidence. Two additional agents reviewed instruction and technical behavior independently.

The review folder is named `sequence-01`. The candidate numbers in the review notes identify successive builds within that revision.

- Candidate 02 exposed a singular label error, an offset pulse on paired arrows and movement away from a selected row during reflow.
- Candidate 03 fixed those defects. Browser history could still restore stale controls after navigating between chapters.
- Candidate 04 reconciles the saved layout and controls when a page returns. It supplies the ZIP, screenshots, silent recordings, editorial assessment and execution results in this folder. The reviewer rechecked the affected examples. An isolated build from the tracked source reproduced the ZIP byte for byte.

## Checks on candidate 04

The test host ran Debian GNU/Linux 13 on x86-64, Python 3.12.14, .NET SDK 10.0.405, Playwright 1.62.0 and headless Chromium 156.0.8078.79. The replays invoked .NET directly on Linux. See the [authoring workflow](../../edition/WORK.md) for reproduction. Each run used a fresh destination.

| Check | Observation |
| --- | --- |
| Baseline and verifier | The seven-project baseline built with zero warnings and errors. All 11 baseline tests and 27 edition tests passed. The verifier rejected 33 intentionally damaged copies, including a changed destination and a false successful delivery. |
| Separate files and single-file reader | The ZIP contains 56 files. Chromium opened 37 titles from the contents and followed 32 Next and Previous pairs with scripts on and off. The isolated reader passed 1,097 local links and 21 embedded download links. The browser checked 15 downloads over loopback and 765 Copy payloads. |
| Page layouts | All 38 pages passed 228 checks across two viewport widths and three text sizes. In a separate touch simulation at 360 CSS pixels, every page stayed within the viewport and all 13 players advanced and stepped back. |
| Message behavior | The tests followed 102 events in 13 diagrams in both reading modes. They checked fixed actors, arrow direction, interrupted events, receiver activity, completion and the two ways to continue a response. Six time samples per event checked emission, travel, processing and removal. Playback, speed, pause, replay, keyboard input, reduced motion and a paused resize passed. |
| Responsive layout | The combined loop passed 42 combinations of viewport, layout and expansion. A further 162 expanded views covered three diagrams and 18 window sizes, from 280 pixels wide through 3,440. The latter checks measure panel heights and horizontal overflow. They cannot establish comfortable reading at every size. |
| Remembered choice | All 13 diagrams received each choice through Contents, with storage available and denied. The separate reviewer repeated nine history reproductions and 12 Back and Forward traversals. The active row, step picker, time slider and accessible step description agreed. |
| Print and offline use | A4 PDF text from all ten illustrated chapters contained all 102 step titles, payloads and explanations. Script-free transcripts remained available. The optional reader worked with neighboring files denied. |
| Continuity | Compared with the previous review, all 765 listing bodies and targets, 1,253 bookmark destinations, 299 section headings and 15 companion downloads agree. The 252 reference uses match the [previous live audit of 200 URLs](../four-parts-01/technical/external-links.csv). This revision compared addresses offline. |
| Recordings | A controlled browser clock sampled the actual player at 1.5×. The clips contain 480 and 1,600 frames at 24 frames per second. Both decoded completely. Phone and tablet images use browser viewport emulation. |

## Technical evidence

- The [copy route](runs/direct-copy.json) and [download route](runs/direct-download.json) start in independent empty workspaces with the supplied fixture and the chosen helper route. They cover discovery, a match, no matches, refusal, recovery, eight typed exchanges, four manual reply cases and seven schema projections. Both recorded the same 218 subsequent trials through the capstone. The 25 final chapter tests and 28 capstone tests passed on each route. The real server was restored.
- The [final comparison project](assembly-inspector-final.zip) is the copy inside the reader. The archive checks built and tested the comparison projects and checked usage errors, schemas and real stdio exchanges. The [live protocol pairs](messages/protocol.json), [additional exchanges](messages/exchanges.json) and [dependencies](messages/dependencies.json) contain only the sample data and package identities.
- From the repository root, `python review/sequence-01/compare.py` checks the retained files offline against both inventories and the prior direct runs. It requires lxml. With Playwright and Chromium available, `python review/sequence-01/layout_check.py` repeats the expanded views and navigation through Contents directly from this ZIP. Both scripts leave the book unchanged.

## Remaining checks

- The longest sequence uses small labels in a narrow overview. **Expand**, **Zoom in**, the active step text and the full transcript give alternatives for close reading. Local-file storage varies by browser. Same-folder chapter links carry only the layout choice on local files or when storage is denied. Opening a separate file directly may use its own saved setting. The player remembers the layout, with no promise to resume playback on reopening.
- Browser policy blocked direct file URLs. The automated checks used local origins and loopback. A Firefox test browser download returned HTTP 403. Other engines, opening the extracted files directly on Windows or Android, physical phones, assistive technologies and real printers remain unverified.
- The [native Windows checklist](../four-parts-01/windows-review.md) and [per-shell worksheet](../four-parts-01/windows.csv) still apply to the unchanged exercises. Command Prompt, PowerShell 7 and Git Bash on Windows, managed installations, both IDEs, live assistant interfaces and host-specific permissions need their own observations. Earlier Linux shell and optional Postman results remain [separately identified](../four-parts-01/runs/README.md). This run did not repeat those optional clients.
- Live inference, paid assistants, OAuth consent, OS sandbox enforcement and human learner observations remain outside these checks. No merge, publication or editorial approval has taken place.
