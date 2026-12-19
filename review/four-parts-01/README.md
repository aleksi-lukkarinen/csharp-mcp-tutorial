# Assembly Inspector · Four-part review edition

[Download the reading copy](reading-copy.zip) · [Read the verification report](report.md) · [Check file digests](SHA256SUMS.txt)

This unpublished copy includes the five front-matter pages, 27 numbered chapters, the optional Code Mode capstone and four troubleshooting guides. The editorial decision is open.

## Open the book

1. Download `reading-copy.zip`. In GitHub’s file view, use **Download raw file**. Extract the entire ZIP into a new folder.
2. Open **index.html** in a browser. Select a chapter to open its own HTML file. The address and the browser’s Back button follow the chosen chapter. Keep the extracted folder together for links to other chapters and downloads.
3. For a reader that accepts only one HTML file, use **single-file.html**. It contains the same book, styles, diagrams and downloads. A preview pane may restrict scripts, links or saving files. The text and diagram transcripts remain readable with scripts off.

## Try a diagram

In Chapter 1, find **A hosted lookup followed by a local MCP call**. Choose step 13, **Review the proposed arguments**. Follow the call to Atlas using **Next**. Notice when the application receives the result and when the model first sees it. Select **Compare continuing by response ID** to inspect what crosses the network in the other continuation. Use **Back** to revisit a step or **Play** to run the sequence.

![At step 13 the application has seven items in its history. The model has so far seen six.](loop.png)

At this point the seventh item is the model’s proposed call. The last inference used six items. The application still has to dispatch the approved call and receive its result before it can request another inference.

[Contents](index.png) · [Narrow display](phone.png)

## Work through the examples

Start with **Prerequisites**. Use Windows Terminal to keep Command Prompt, PowerShell 7 and Git Bash open. Give each shell its own work area. Install workstation products once. The managed-device instructions include alternatives when the Microsoft Store or elevation is restricted.

Start practical work in an empty folder in each shell. Use the supplied Atlas fixture and either copy or download the helper as directed. The [completed source archive](assembly-inspector-final.zip) is included in the book for comparison and recovery. Its main solution is `Inspector.slnx`. The later `TasksLab`, `Loopback`, `Reference` and `Witness` projects each have their own project file and build separately.

The [Windows worksheet](windows.csv) and [host checks](windows-review.md) distinguish pending observations from the recorded Linux results. Please keep real usernames, tokens, private paths and company data out of observations.
