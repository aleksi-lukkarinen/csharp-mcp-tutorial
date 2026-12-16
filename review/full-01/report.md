# Editorial review report

**16 December follow-up.** The [corrected reading ZIP and external link checks](../references-01/README.md) resolve the earlier network limits. This record and its files describe the original copy.

15 December 2026 · [Reading copy](reading-copy.zip) · [Final comparison project](assembly-inspector-final.zip) · [Checksums](SHA256SUMS.txt)

**Ready for the owner’s editorial review.** This unpublished copy contains 25 numbered chapters, the optional Code Mode capstone and four troubleshooting pages. No site was deployed. The original book and both earlier review folders remain available.

## Provenance and review responsibilities

The [opening baseline](../opening-01/baseline.md) records the initial checkout discrepancy, the verified `7af1504` branch tip and the first technical checks. The [eight-chapter report](../communication-01/report.md) records the next milestone, including approved installation alternatives. The complete-course continuation began at `ebf91496efe76fc74f0eeb72a7b796cc376dfb56` after confirming the remote review ref, branch, clean tree, tracked instructions and edition entry point. The requested starting commit is an ancestor. Work remained on `course/textbook-review`, with ordinary pushes and remote readback. The owner extended scope through the end of the course. The stop remains human editorial review.

The current personal tutorial guidance was available privately. The tracked edition instructions and supporting reader controls were also available. The primary author and continuity editor was assigned GPT-6.3 Astra with xhigh effort. Technical contributors supplied and tested the practical work. A separate instructional reviewer started from extracted reading copies and reconstructed the lessons using visible instructions. The [82 observations](editorial.json) cite the final inventory, sections, passages, questions, evidence and limits. “Recommend review” is an agent assessment. Understanding by students and editorial approval remain open.

The four reading reports preserve the sequence of findings and repairs. The reviewer challenged the inference of a paused scan, the distinction between question keys and continuations, the protocol response to a missing client capability, and the difference between a general HTTP rule and the restricted teaching listener.

| Reading report | Independent check |
| --- | --- |
| [Chapters 9–13](reading/group1.md) | Wrong sibling, changed budgets, a deliberate stdout defect, surviving cancellation and partial evidence |
| [Chapters 14–18](reading/group2.md) | Save and reconnect, completion, consumed ticket, missing capability, subscription, mismatched and unavailable assets |
| [Chapters 19–22](reading/group3.md) | Interpreter lifetime, deliberate regression, independent HTTP requests and synthetic downstream checks |
| [Chapters 23–25 and Code Mode](reading/group4.md) | Changing revisions, discovery order, script refusal, returned evidence, interruption and final navigation |

## What changed in the reader

Opening the previous index away from its sibling files reproduced missing styling, a wall of continuation links and unusable local destinations. The default `index.html` now embeds styles, controls, illustrations, the book and its downloads. Local reading uses ordinary fragment links. Extracting the full ZIP also provides `chapters.html` and individual HTML pages, each with its own styles and controls. A script-blocking viewer can still follow the reading sequence. A viewer that strips HTML, blocks downloads or disallows file access may require the extracted files in an approved browser.

The [download at the first archive commit](https://github.com/aleksi-lukkarinen/csharp-mcp-tutorial/raw/52b809e235f34d0434e9870ba7487fe3f83772f5/review/full-01/reading-copy.zip) returned HTTP 200 and 1,756,820 bytes. They matched the candidate byte for byte. [Extraction, inventory comparison and the protocol worksheet checks](checks/github-download.txt) passed again. The final project in this folder is the same ZIP embedded in the book and supplied beside the HTML pages.

| Check | Observation |
| --- | --- |
| Local links and resources | The 31 individually addressable pages contained 1,007 local links. The standalone reader resolved 928 fragment links including 128 bookmark continuations, plus 19 embedded download links. No duplicate or unresolved targets. The inventory covers every separate file. |
| Isolated reader | With every other request blocked, Chromium reached every chapter and troubleshooting page and returned to contents, with scripts enabled and disabled. All three illustrations loaded. The independent reviewer also followed Next through the capstone. |
| Copy and downloads | All 673 Copy buttons supplied their exact displayed code to an instrumented clipboard. With the API unavailable, the selected metadata helper retained its final newline. All 13 downloads from the separate contents and all 19 embedded download links matched their intended bytes. |
| [Browser](checks/reader.txt) | Chromium 156.0.8078.79 on Debian 13. All 186 layout combinations passed at 360 and 1280 CSS pixels with 75%, 100% and 300% text. Keyboard resizing, disabled storage, Back, old bookmarks, direct page entry on a local origin, no-script navigation and generation of individual A4 print streams passed. Physical print quality remains open. |
| Readability | Three syntax colors were darkened after the first contrast check. All 66 sampled text style and background combinations reached at least 4.5 to 1. The repository reader-control harness passed 15 checks. |
| Touch emulation | A 393 by 873 CSS pixel viewport reached the [contents](browser/toc-mobile.png) and [Chapter 16](browser/elicitation-mobile.png) by touch. An emulated two-finger gesture changed text to [170 percent](browser/elicitation-scaled.png). Rotation, 320-pixel width, Back, reload and restoring the default succeeded. These images show the textbook in Chromium. |
| External references | [All 173 distinct HTTPS addresses](external-links.csv) were tried. GET after redirects reached 62 responses with status 200, including three NuGet pages whose HEAD probes returned 404. The network proxy denied 111 connections even on retry. Remote subsection anchors and account-dependent content are unverified. |
| Failure controls | 23 verifier tests passed. All [19 damaged candidates](checks/negative.txt) were rejected. A blank assessment and a proof submitted to the review command both failed as expected. |

Direct file navigation to the standalone reader, separate contents and elicitation page returned `ERR_BLOCKED_BY_ADMINISTRATOR` under the installed Chromium policy. The local-origin, loopback and network-isolated checks do not settle file permissions on another computer. The physical phone, Android app viewer, native desktop browsers, assistive technology and actual Windows printing remain open.

## Reconstruction and technical evidence

Debian Linux x64, .NET SDK 10.0.405, C# SDK Core 2.4.1, MCP revision 2026-07-28, Python 3.12.14, GNU Bash 5.2.37, PowerShell 7.7.1, Node 26.15.0, MCP Inspector 2.19.0 and Postman CLI 1.97.2. The [project dependencies](sdk/dependencies.json) identify resolved packages. The two supplied Chapter 5 inputs were the distributed DLL and the self-contained C# helper. Chapter 18 later adds a public example data set. No author project supplied a reader edit.

| Execution | Evidence and scope |
| --- | --- |
| Direct | [Copy](runs/direct-copy.json) and [download](runs/direct-download.json) from two empty directories on the final inventory. The review command checked the 82 decisions and quotations, then replayed Chapters 5 through the capstone. |
| GNU Bash on Linux | [Copy](runs/bash-copy.json) and [download](runs/bash-download.json), including Postman CLI. |
| PowerShell 7 on Linux | [Copy](runs/pwsh-copy.json) and [download](runs/pwsh-download.json), including Postman CLI. |
| SDK server and client | [First server exchanges](sdk/protocol.json) and [Chapters 6–8](sdk/exchanges.json). First search returned both declarations, the changed input returned none and the separate wrong-root copy failed. The live schema check validated 12 frames, the tool’s advertised input and structured output, and a successful retry. |
| [Comparison archives](checks/archives.txt) | All eight extracted projects compiled and passed their tests. The totals at Chapters 5, 6, 7, 8, 13, 18, 22 and Code Mode were 1, 2, 2, 2, 7, 14, 21 and 28. Both separate Loopback builds passed. All nine nested ZIPs passed integrity checks, including the Chapter 18 data archive. |
| Final client | [Bash](final-client/bash.json) and [PowerShell](final-client/pwsh.json) each passed 75 checks against the integrated project. Each included an independent loopback build, HTTP results 2, 0, 2 and a stopped listener, session recovery, the earlier one-shot commands and two orders of the capstone comparison. |
| Shell scripts | Fresh paths containing spaces and Å, five decisions per shell, independent streams, JSON processing, preserved prior outputs, a missing program, EOF and deadline. See the [final script checks](checks/scripts.txt) and [earlier focused trials](observations/scans-and-scripts.md). |

The first shell pair used copies of the verified Chapter 15 source and input files to resume after the elicitation correction. The other pair kept each empty-folder reconstruction together through the entire course. All 673 listing IDs, actions, filenames, code bodies, captions and run expectations used in these trials were checked against the final extraction. Changes to the final headings, contrast, bookmarks and explanatory text left the exercises and all 13 auxiliary downloads byte-identical to the complete proof. Each recorded reconstruction includes 185 build, test and invocation checks from Chapter 9 onward. The recorded markers are selected observations. The separate instructional and feature checks go beyond matching a substring.

## Findings worth examining in the book

- **Elicitation.** Section 16.11 separates a visible reply box from proof of the request or the permitted length. The 12-field comparison, empty confirmation and URL request distinguish controls from wire values. [Client observations](observations/questions.md) separate Inspector Web, Inspector terminal, the C# client, Postman CLI and source-based VS Code information. Compare the public exchanges for [accept](elicitation/accept.json), [survey](elicitation/survey.json), [confirm](elicitation/confirm.json) and [URL cancellation](elicitation/url.json). Opaque continuation values were replaced after correlation. A client missing the required capability received −32021 with the required form or URL capability. No private screenshot is included.
- **Transport and presentation.** [Protocol trials](observations/resources-and-transport.md) include completion, lifetimes and HTTP failure cases. [Apps and Events](observations/apps-and-events.md) record the live Inspector view and poll results. A separate test parent supplied a limited rendering comparison. The course’s protected HTTP flow is a paper trace.
- **Discovery.** [Catalog checks](catalog/results.md) include [runtime messages](catalog/catalog-wire.jsonl), [page sizes](catalog/pages.csv), [session reuse](catalog/sessions.csv) and [timings](catalog/timings.csv). Both modes found the same operation and signatures. Fewer list bytes alone imply no claim about model context, token savings or cost.
- **Code Mode.** Both routes returned identical version rows. Four separate calls and one composed call each examined four positions. The outcome was found, found, unobserved, absent. The excessive plan, disallowed step, controlled cancellation and limited output retained 0, 2, 2 and 1 rows. Timings depend on the machine and the order. The bounded evaluator accepts typed requests and has no general-purpose script environment.

## Open verification

The [native worksheet](windows.csv) has 415 pending entries per shell, covering Command Prompt, PowerShell 7 and Git Bash on Windows. The [desktop and application checklist](windows-review.md) includes Windows Terminal, Store-blocked installations, managed elevation including BeyondTrust, both IDEs, actual client registrations and UI, Postman Web with Desktop Agent, assistant accounts, live model behavior and device checks. No Windows run is inferred from Linux. No credentials, account-specific records, private skill content or workstation paths were used as review evidence.

The [authoring workflow](../../edition/WORK.md) and [review criteria](../../edition/REVIEW.md) describe reproduction. Stop here for the owner’s editorial decision.
