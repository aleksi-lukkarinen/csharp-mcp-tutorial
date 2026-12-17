# External reference verification

**17 December update.** [Open the latest reading copy](../navigation-01/README.md) for a contents page that opens each chapter in its own file. The results below describe the earlier ZIP.

16 December 2026 UTC · [Corrected reading ZIP](reading-copy.zip) · [Results by URL](external-links.csv) · [Original results and replacements](original.csv) · [Checksums](SHA256SUMS.txt)

**All 216 citations in the corrected copy reached their intended destinations.** Extract the ZIP and open **index.html** in a browser. Use **chapters.html** for the separate pages. This is an unpublished update to the [full review](../full-01/report.md). The editor’s decision remains open.

## What readers will see

| Chapters | Finding and correction |
| --- | --- |
| 1 and 7 | The npm website returned a Cloudflare denial twice. Both Postman CLI citations now open the official npm registry’s JSON record for version 1.97.2. Its package name, version, command and Windows x64 dependency matched. The installation instructions stay the same. |
| 5 | The old console sink repository redirected to an archive. The new link opens the explanation of `standardErrorFromLevel` on line 48 of the source at the commit recorded in Serilog.Sinks.Console 6.1.2. |
| 7 | The VS Code debugging page loaded, but the section address was missing a hyphen. The corrected link selects **Multi-target debugging**. |
| 9, 10, 11 and 16 | Five API references defaulted to .NET 11. The links now select the book’s .NET 10 documentation. Two citations to PEReader now share one URL. |
| 25 | The Bash manual now opens directly at `mapfile`. GNU returned intermittent 503 responses during preparation. The final request succeeded. |

## Checks and boundaries

The original ZIP at [f5f790e](https://github.com/aleksi-lukkarinen/csharp-mcp-tutorial/commit/f5f790e6c5bbcf6f8244386fb4db86ed51530405) contained 173 distinct external URLs. I checked the chapter attribution and occurrence counts against both forms of the book. After the network settings took effect, 172 URLs returned HTTP 200, including the page with the missing section. The remaining URL was the blocked npm website. The original worksheet records the last result for each URL, with the replacement where it changed.

A fresh pass over the corrected ZIP found 172 distinct URLs. HTTPS GET requests with certificate verification fetched 166 distinct documents, sharing the response when only the fragment differed. All returned HTTP 200. Twenty URLs redirected, including the Edge download page. The worksheets omit tracking parameters from that final destination. I checked the resulting titles against the citations and examined the npm metadata separately. No account or login was used.

All 17 fragment links were checked against the returned content. Chromium 156 selected all six ordinary HTML targets with remote scripts disabled on the captured responses. Four GitHub headings had matching generated IDs and permalinks. All seven GitHub line links fell within the referenced source files, and I checked the cited lines. These checks cover destination content. GitHub’s live scrolling behavior, account access and corporate browser policies can vary.

An independent reviewer checked all ten changed citations across eight chapters, including fresh requests to all nine revised URLs. The two archives have the same 46 entries. A byte comparison after substituting just those link destinations matched every entry apart from the regenerated inventory. Its hashes were checked against every included file. Prose, code, styles, sample files and projects are unchanged.

The edition verifier, protocol worksheets and Chromium checks passed again, including 928 internal links, 19 embedded downloads, 13 separate downloads, 673 Copy payloads and 186 layouts. Browser tests used a local origin. This follow-up covers references and reader regressions. The [earlier instructional assessment and reconstruction evidence](../full-01/README.md) remain tied to the original inventory. Native Windows, application and human review limits still apply.
