# Assembly Inspector · Interactive sequence diagrams

[Download the review ZIP](reading-copy.zip) · [Verification report](report.md) · [File digests](SHA256SUMS.txt)

This unpublished review contains the five front-matter pages, 27 numbered chapters, the optional Code Mode capstone and four troubleshooting guides. The [previous review](../four-parts-01/README.md) remains available.

## Open the book

Download `reading-copy.zip` using **Download raw file** on GitHub. Extract the whole ZIP to a fresh folder and open `index.html` in a browser. Each chapter opens in its own file. Keep the files together for navigation and downloads. The optional `single-file.html` has the same text, interactive diagrams and downloads for readers that accept only one file. Preview panes may block scripts or links.

## Watch a tool call

[Watch the six steps · 20 seconds](discover.mp4) · [Phone in portrait](discover-390.png)

In Chapter 3, **How MCP Works**, find **Describe a tool before invoking it**. Choose step 4, **Return the definition**. The client can name the required inputs. How many times has the search handler run? Play step 5 and watch for the server to process the request. Step 6 brings the first evidence back. The two declarations belong to a single call.

![The client and server stay over their lifelines. A request leaves the client on the highlighted row.](discover.png)

## Follow the evidence into the next model input

[Watch the combined loop · 67 seconds](chain.mp4) · [Phone in portrait](chain-390.png) · [Phone in landscape](chain-844.png) · [Tablet](chain-1024.png)

In Chapter 1, **Introduction**, find **A hosted lookup followed by a local MCP call**. Choose step 15 and advance to step 18. When can the application use the two signatures? When can the model use them? Check the two counts as the result arrives, joins the history and reaches the model. Select **Compare continuing by response ID** to see how the same evidence can reach the next inference with less history in the new request.

![A hosted search and a local inspection share a timeline. All six participants remain in view.](chain.png)

## Choose a layout once

**Auto** uses the available width, height and text size. Turn a phone sideways or use **Expand** for more room. Choose **Stacked** to follow the picture and explanation from top to bottom, or **Side by side** to compare panels. On narrow screens the wider arrangement scrolls horizontally within the diagram. Switch back to **Auto** at any time.

The choice applies to every diagram. The reader saves it in browser storage when available. When reading local files or when storage is blocked, follow the book’s own links to carry the choice between pages. Opening an unrelated file directly or reopening the book in a different browser can start with a different setting. Playback position belongs to the individual diagram.

Select a row to inspect a step. Drag the time slider to pause mid-message. **Zoom in** and pan inside the drawing for a closer look. **Fit** restores the whole sequence. **Close** or Escape returns to the chapter. Each diagram has a transcript with every operation, payload and consequence. It also works without scripts and in print.

The two silent clips show playback at 1.5×. The smaller screenshots are browser simulations in CSS pixels. The ZIP contains the interactive book. The clips and review evidence are separate downloads.
