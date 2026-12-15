# Independent reading of Chapters 9–13

This is an instructional assessment of the thirteen-chapter reading proof. I read the visible pages in order and used my reconstructed Chapter 8 files as the starting point. I copied visible edits into a fresh path with a space, used the supplied public Atlas and kept the wrong sibling on disk. I did not use a comparison project, an answer key or author replay metadata to supply edits.

## What the two reading formats showed

I read the separate chapters and blocked every request except the single index for the second route. In Chromium at 355 CSS pixels, the contents and Next links reached all five chapter targets at 300% text with scripts enabled and at default size with scripts off. All 119 visible listings from the separate pages were present in the combined text. Neither run needed an additional page request. The embedded DLL, C# helper, checksum file and earlier Chapter 8 project downloaded with bytes identical to their corresponding files in the extracted folder.

## What I could predict, build and check

**9 · Finding and Identifying Assemblies Under Permitted Roots.** Sections 9.1–9.3 separate a candidate’s logical key, its declared identity and the project’s actual reference. Listings 9.1–9.10 explain why exact keys exclude the existing sibling. I expected ordinal order despite supplying fixtures first. Listing 9.18 returned copies/Atlas.dll before fixtures/Atlas.dll. Listings 9.19–9.20 showed Atlas, 1.0.0.0 and .NETCoreApp,Version=v10.0 under different paths. The two admitted searches found two records apiece. The sibling gave status 1 and no count, while a missing filename returned an empty list and status 0. Three tests passed. Listing 9.27 distinguishes stream selection inside the fake. It does not show which physical object an operating system opened. Equal identity fields alone would not justify skipping an independently obtained second file.

**10 · Reporting Progress During a Search.** Sections 10.1–10.3 make the unit of progress explicit. I predicted four occurrences of two distinct signatures, regardless of updates. I inserted Listing 10.7 before server creation and 10.13 before the ordinary catalog lookup. Listings 10.16–10.19 each returned two files, four matches and exit 0. Only long and hold emitted an update. Each described the copies key, one completed file and two occurrences. Four tests passed, including the clock boundary. A callback establishes delivery after the first read. The pending gate is installed before that read, so observing an incomplete gate alone cannot prove how long the server actually waited.

**11 · Cancelling One Request and Keeping the Server Usable.** Sections 11.1–11.3 distinguish the request ID from the token that routed progress. I built the observer from Listings 11.2–11.5 and the client from 11.8–11.11. I expected the cancelled wait to tell me only about the client. Listing 11.14 also returned a receipt for numeric request 2 with cancelled true and the same process number as the server startup line. B returned two files and zero matches. The retry returned two and four. That print order cannot establish the finishing order. In contrast, the test in 11.15–11.18 requires B’s response before sending cancellation for A, then checks the receipt’s ID and process and obtains a response after late cancellation of B. Five tests passed. Listing 11.21 still produced four matches on ordinary release.

**12 · Tracing an Assistant’s Tool Call.** Section 12.1 gives each observation a distinct job. A proposal card can precede approval, a handler stop can precede serialization, and even a correct tool result can be summarized inaccurately. Listings 12.1–12.13 let me trace the direct call independently. The explicit trace used request 2, the catalog-first search used 3, and the same PID appeared in each launch and its own trace. The Reader trial concealed the fragment as [other] but printed Atlas.Reader. The sibling logged failure with no match count. In a separate disposable copy I inserted Listing 12.20. As predicted in §12.2, the build passed but the wire test saw an S at byte zero on the reply stream. Five tests passed, one failed and the test runner exited 2.

Removing just that line restored six passes. The original workspace’s trace still returned both records.

**13 · Handling Failures and Incomplete Results.** Sections 13.1–13.2 distinguish invalid input from an interrupted search. Listings 13.1–13.4 track both selected and completed files. I expected some successful tool exchanges to leave the developer’s question unanswered. The nine runs in 13.12–13.20 returned, in order, 0, 0, 1, 2, 1, 4, 4, 5 and 0. The unknown tool produced protocol error −32602. The read failure left two rows and one completed file before fixtures/Atlas.dll. The cut kept one row but no completed files because even the first path, copies/Atlas.dll, still had an unreported match. The cancelled call did not acquire the retry’s coverage. Only the final unrestricted call restored four rows and complete status. Listings 13.21–13.23 added a third in-memory file and checked that just two opens had been attempted when the second failed. All seven tests passed.

## Changed cases

I sent more calls over one local stdio connection using the earlier wire format and the resulting Chapter 13 server.

- I expected a root name to yield no filename hits. Searching for copies returned zero. Looking up copies/atlas.dll failed, then copies/Atlas.dll succeeded. The comparison is on the listed key.
- I expected no cancellation receipt before a held scan. The server refused scan_outcome as expected.
- A string request ID and readASYNC yielded two matches while the log displayed [text] and [other]. This separates case-insensitive lookup from exact matching against the logging allowlist.
- I predicted the exact four-row limit would be complete. At limits 4, 3, 2 and 1 the numbers of fully covered files were 2, 1, 1 and 0 respectively. The last three reports were truncated.
- With NoSuchMember and a forced second read failure I predicted an empty row array and incomplete coverage. That was the result. Retrying without the failure also gave an empty array, now with both files complete. Only the second result supports absence within this selection.

## Editorial findings and limits

The sequence was reconstructible without supplying any missing source edit. “Prove that a third file stayed unopened” in Chapter 13 is especially effective because the new test rules out an explanation left open by the two-file trial.

- Chapter 10, “Compare four calls and reconcile the numbers”, after Listing 10.19. The false-to-true probe establishes release of the gate. The progress notification precedes the await, so the client can request release before the server reaches the wait. Narrow the inference or add a controlled stop at the wait to demonstrate that distinction.
- Chapter 9 after Listing 9.29 and Chapter 10 before the Inspector comparison. Print or link the exact two-root Inspector launch where the reader returns to the Chapter 5 procedure. Its original invocation had only one root.
- Listing 12.2 prints “Call 1 returned 1 declarations” in the Reader case. A separate count field would read naturally for all values.
- The immediate status reminders are useful, though a second identical sentence below each short command makes the cases in Chapter 13 harder to compare. Consider a compact case table with one prominent status instruction for that run.

The separate pages also retained their section, next and contents links without document-wide overflow at 320 CSS pixels, with scripts disabled at default text size and with 300% text enabled. These observations cover the thirteen-chapter proof served on Linux over isolated loopback in Chromium. A managed browser policy prevented a direct local-file trial. I ran .NET 10 in GNU Bash and reconstructed the code from visible reader text. This assessment does not establish Windows extraction, Command Prompt, PowerShell, Git Bash on Windows, physical touch behavior, IDE debugging or any external client or account workflow. The final edition needs a fresh navigation and content check.
