# Verifying the book on a managed Windows workstation

All entries on this page await a Windows run. The [command checklist](windows.csv) tracks each exercise separately for Command Prompt, PowerShell 7 and Git Bash. This page covers the shared setup, installer decisions, GUI exercises and host permissions. Use the book’s instructions for the actual procedure. Keep identifying information, corporate addresses, session URLs and approval records off the branch.

## Installation decisions in Prerequisites

Begin on the desktop with Installed apps, Start, Terminal About and System About. Record OS build, architecture, approved channel, candidate and active version, action, result and successful check after any change. Try these conditions on appropriately provisioned test machines. Never set up the adverse cases by disabling a control.

| Initial condition | Evidence to collect |
| --- | --- |
| Store blocked, existing supported installations | Keep the working installations. Show all three tabs in stable Terminal. Record which program and version actually start in each tab. |
| Product missing or too old, organization manages it | Find the right catalog item or request deployment. Check its components and architecture. Return to the original check under the usual user account. |
| Store unavailable, direct installation allowed | Test the approved signed Terminal bundle, App Installer dependency handling, update through the same channel and the new About version. Check PowerShell via the allowed bundle or LTS MSI. Verify Git for Windows and the Git Bash profile. |
| App Installer unavailable or a dependency absent | Verify the reader can identify the missing component, request a complete deployment, and return after IT action. |
| BeyondTrust or equivalent requests approval | Follow the organization’s specific request flow. Check the stated product, publisher and operation. Test both a permitted action and an outstanding request without assuming approval. |
| Credentials required, request denied, or launch blocked after deployment | Stop at the blocked step. Identify installer, application launch, debugger attachment or child process as separate operations. Test the support handoff and a subsequent authorized retry using a standard account. |
| Only the runtime is present, wrong SDK selected or package access blocked | Check SDK 10.0.405, the pinned workspace, runtime, NuGet access and actual build. Check npm registry access, versioned Inspector, local browser connection and permission to launch the server independently. |

The non-Store examples were checked against public release records. [Terminal 1.25.3131.0](https://github.com/microsoft/terminal/releases/tag/v1.25.3131.0) provides the stable MSIX bundle. Its [package manifest](https://github.com/microsoft/winget-pkgs/blob/master/manifests/m/Microsoft/WindowsTerminal/1.25.3131.0/Microsoft.WindowsTerminal.installer.yaml) identifies a XAML dependency. [PowerShell 7.7.1](https://github.com/PowerShell/PowerShell/releases/tag/v7.7.1) provides a bundle and lacks an MSI. [7.6.11 LTS](https://github.com/PowerShell/PowerShell/releases/tag/v7.6.11) has x64 and Arm64 MSI assets. [Git for Windows 2.56.1.windows.2](https://github.com/git-for-windows/git/releases/tag/v2.56.1.windows.2) lists separate executable installers. File availability does not establish trust, permission, installation or execution on a particular workstation.

Install or update a product once, then verify availability in each fresh profile. Test the listed approved Postman CLI channels separately where applicable, including the npm distribution’s explicit postman.cmd spelling. Check WinGet availability and the approved community source for Claude Code separately from the Store. Install or upgrade once only if needed. Recheck the version, account entitlement and actual features. The version offered by a catalog can lag the vendor.

## Exercises and applications

- **Prerequisites and Chapter 4.** Check both editor installation paths, workloads, profiles and extensions. Repeat both helper routes in fresh CmdLab, PwshLab and BashLab folders. Confirm full file hashes, working directories, local search and absence, both IDEs’ local launches, stepping and the changed search. Start Inspector for each shell. Recheck listing, both results, refusal and recovery in one child. Match the PID, attach, observe both breakpoints, inspect logs, detach and verify test discovery and debugging.
- **Chapter 5.** Confirm Windows Terminal pastes exactly one physical line into the waiting program. Check the two ID types, results, errors and recovery. Verify end-of-input handling in each profile and distinguish a manual interruption from EOF. Run both tests and repeat the new test in both editors.
- **Chapter 6.** With Visual Studio and VS Code, check the working directory, client and child IDs, simultaneous debugging, changed search, return value, structured result, log views and profile restoration. In Postman Web verify the authorized workspace, actual Desktop Agent and revision. Try each supported single-field launch format separately. Record the accepted form and actual field labels, tool listing, two matches, empty array, refusal, recovery and disconnect. Check the Cloud Agent restriction separately. Keep the Desktop App 12.38.6 incident as a report about that build.
- **Chapter 7.** Complete all four fresh manual exchanges in each Terminal profile. Compare the observed IDs before replying. Verify the deadline with input still open. In both editors inspect the original and invented signatures at the transport and display breakpoints. Restore ordinary launches and verify the actual result.
- **Account-based comparisons.** Verify only approved sign-ins, browser handoff, organization policies and entitlements. Check Visual Studio Chat, VS Code Agents and Editor, Copilot and Claude desktop and CLI configuration, practice registration, removal and reconnection behavior in their proper scopes. No account is needed to reproduce the local CLI comparison recorded here.

The automated Windows supplement is described in [WORK.md](../../edition/WORK.md). Its process pipes cannot establish what a reader saw or typed into Windows Terminal.

## Chapters 8–27 and the capstone

Use one Windows Terminal tab in each shell’s own practice folder. Run a trial again in a fresh process when its state would carry over. The rows for Chapters 9 onward follow the displayed listings. For a procedure covering multiple commands, the listing ID points to the exact inputs and the worked interpretation. A step within a session may report a command status independently of process exit. Repeat the required actions in the named editor or host even when the underlying equivalent command succeeds.

| Unit | Outstanding native or application check |
| --- | --- |
| 8 | Verify file hashes, ordinal keys, second root, sibling refusal, link and junction behavior and changes between enumeration and opening on the intended Windows file system. Use only a sanctioned test location. Inspect both Postman routes. |
| 9 | Inspect the clock threshold and gate at a breakpoint. Compare an enabled and a silent client. Record visible progress in the installed Inspector and supported host builds. |
| 10 | Observe the request ID, cancellation receipt and subsequent calls in a surviving child. Check the client cancel affordance and late delivery. |
| 11 | Confirm the active registrations, working directories, approval cards and separate host logs in Visual Studio and both VS Code surfaces. Debug the deliberate output fault in each disposable copy and retest after repair. Compare both deliberate stdout failures and both repairs in disposable copies. |
| 12 | In both IDEs inspect partial work on the failed second file, the budget cut and cancellation. Compare empty and incomplete evidence with both Postman routes and supported assistant hosts. |
| 13 | Compare resource URI, template, binary digest, embedded copy and linked target in the installed clients. Check what survives reconnecting. Attach before the first save. Check the ordinary and guarded retries, changed input and second intent. |
| 14 | Check suggestions for the changed prefix, refusal of invalid input, user approval of the prompt and the displayed roles in each available interface. |
| 15 | Inspect the Windows Inspector Web, TUI and CLI, Postman Web with Desktop Agent and CLI, Visual Studio, VS Code, Claude Code and Copilot CLI independently. Record version and revision before attempting a question. Check the 12 fields, blank confirmation, URL, omitted values, limits, labels, accept, decline, cancel, expiry, retry and missing capability. Distinguish an unavailable route from a control the host did display. |
| 16 | Check paging controls, cursor expiry, invalidation, subscriptions and the lifetime of the listener in each supported client. |
| 17 | Check all three file hashes, the unavailable framework, omitted version and exact overload against the C# client, Copilot app and CLI, Claude Desktop and Claude Code. |
| 18 | Repeat all tests in both IDEs and each shell. Confirm each breakpoint, the deliberately broken prefix, repair and rerun. Check native redirected UTF-8 streams, process shutdown and pressure. |
| 19 | Run the three native scripts. Check the batch file’s CRLF and status handling, the PowerShell policy, Git Bash quoting and path translation, accented input, early termination, invalid command, repeated directory, missing program and preservation of both streams. |
| 20 | Check the extension and native SQLite restore, all ten commands, task identity after a new process, interrupted transaction, refusal, cancellation and retention. Attach each IDE to the diagnostic process and inspect both target series. |
| 21 | Compare host, harness, model, active local or remote registration, policy, negotiated revision, supported extensions, rendered Apps view, event history and gap handling on the installed builds. |
| 22 | On an approved workstation run one listener at a time. Repeat 2, 0, 2 in the client. Verify the stopped listener, Inspector, CLI and Postman Web with Desktop Agent. The protected HTTP example is a paper trace. There was no live protected endpoint or browser consent trial. |
| 23 | Confirm identity and root decisions under the ordinary account. Verify child environment handling for the three synthetic cases, without logging any settings. Check all five policy decisions using only invented data. |
| 24 | Test both IDEs, Inspector and both Postman routes for changing catalogs, rights, stale names, paging and overlapping calls. |
| 25 | Check each Claude Code mode, including any deferral controls available in the approved installation. Track what the model saw separately from pages, repetitions and wire sizes. No token, context or cost numbers are assumed. |
| 26 | Confirm both client connections, distinct search_api inputs, isolated grants, refresh and disconnect. Check both debugger profiles and approved product labels and arguments. |
| 27 | Run all five Witness profiles and cross-check the fixture. Inspect the two debugger stops in their respective products. Keep each host’s visible proposals, policy decisions and counter evidence separate. Assess isolation with the environment owner. |
| Code Mode | Compare all four rows and audit events, stop controls, script recovery and IDE inspection after timers have ended. Recheck the whole final client with its ordinary and separate practice launches. |

## Offline reading

On the target Windows device extract the complete ZIP and open index.html in a browser. Try the separate chapters.html route. Check the same URLs with scripts disabled, a blocked clipboard, relative links and embedded downloads. Confirm the editor receives the last newline in the helper. Compare A4 printing with the screen, including long code, tables, closed answers and the images. Check keyboard reading order, an actual screen reader, physical touch, text resizing and the viewer used on the target phone. Mark viewer restrictions separately from a broken link in a browser.


On Windows and on an Android extraction, check the installed browser, local file permissions, reader controls and all diagrams with motion enabled and reduced. Try keyboard and touch, portrait and landscape, a fresh visit with scripts off, the old bookmarks and the optional continuous file. Compare both continuation choices and print a transcript. Do not change device policy for a demonstration.

The worksheet groups cases by chapter. Follow the chapter’s instructions for order and named files. Repeat the helper routes in new workspaces. Record distinct runs in separate copies of the worksheet. Keep screenshots, paths and identity details private. A blank entry stays pending.
