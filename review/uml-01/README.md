# Assembly Inspector · Follow the message

[Download the review ZIP](reading-copy.zip) · [Verification report](report.md) · [File digests](SHA256SUMS.txt)

Download `reading-copy.zip` using **Download raw file** in GitHub’s file view. Extract the entire ZIP into a new folder. Open **index.html** in a browser to reach the 27 chapters, front matter, troubleshooting guides and optional Code Mode capstone. Every chapter has its own file. Keep the extracted folder together. The optional **single-file.html** contains the same book and downloads.

## See the combined loop

[Watch in Light · 67 seconds](chain.mp4) · [Compare Dark](chain-dark.png) · [Inspect the last inference](chain-dark-evidence.png)

In the Introduction, find **How a documentation search and a local inspection answer two questions**. Choose step 12, **Ask the app for approval**. The inference service has a definition of a cancellation token. Can it also tell which overloads this particular copy of Atlas contains?

![At step 12 the inference service asks the app for approval. A second branch leads from the app to the MCP client and Assembly Inspector. The LLM has the definition and still needs the signatures.](chain-light.png)

The **LLM provider** runs the inference service, hosted search and large language model in this example. The **Agent Harness** runs inside the local app. It checks the proposal and asks the MCP client to search the DLL only after approval. In the sequence diagram, follow the reply from the inference service back to the app. It crosses the inspector’s lifeline. Neither the inspector nor the MCP client has received a search request at this point.

Step 14 carries the path. At step 15 the MCP client receives two signatures. Step 16 adds the result to the application’s history. Watch the two counts as the message reaches the LLM at step 18. Return to step 17 and select **Compare continuing by response ID**. Which items does the service retrieve from the earlier response? Which does the app send again?

## Read the two bars

**Logical context** counts the items in the example’s working history. **Last model input** counts the items the LLM received at its most recent invocation. A tool description and a long answer each occupy one colored block, even if they take very different numbers of tokens. The gray blocks give both bars the same scale, which here runs to nine items. They tell you nothing about the space left in the LLM’s context window.

| After step | Logical context | Last model input | What changed? |
| --- | ---: | ---: | --- |
| 6 | 4 | 4 | The LLM received one instruction, two tool descriptions and the user’s question. |
| 10 | 6 | 6 | The next input also contained the proposed documentation lookup and its result. |
| [12](chain-light.png) | 7 | 6 | The LLM proposed inspecting Atlas. The proposal was its output. The service has now passed it to the agent harness. |
| 15 | 7 | 6 | The MCP client has the declarations. They have yet to enter the history. |
| 16 | 8 | 6 | The agent harness recorded both declarations together as one inspection result. |
| 17 | 8 | 6 | The inference service received the result. The LLM has yet to run again. |
| [18](chain-dark-evidence.png) | 8 | 8 | The new input includes the inspection proposal and result. |
| 20 | 9 | 8 | The app has the final answer. Producing the answer did not require a fourth invocation. |

Try the earlier example **What fits in the next model input?** At its final step, the application shortens the history to an instruction and a summary. The bars read **2 and 6**. Shortening a future input cannot change what the LLM already received.

## Distinguish a description from a search

[Watch in Dark · 20 seconds](discover.mp4) · [Compare Light](discover-light.png)

Open Chapter 3, **How MCP Works**, and find **What does a tool description tell the client?** Steps 3 and 4 give the client a tool definition. Only step 5 enters the search handler. A single reply at step 6 contains both declarations.

![The selected client request follows its horizontal arrow to the server. Separate execution bars distinguish the three server operations.](discover-dark.png)

## Choose how to read

- **Light** is the initial theme. Use the moon to switch to **Dark** and the sun to return to **Light**. The drawing, sequence, notes, legend, transcript, controls and expanded view change together.
- **Auto** adapts to width, height and text size. **Stacked** and **Side by side** override it. The two settings apply across diagrams. Browser storage remembers them where allowed. With local files or blocked storage, use the book’s links to carry both settings to another chapter. Opening a separate file directly may use its own settings.
- Select an arrow or a step to examine the corresponding action. Drag the slider to pause a message in transit. Choose **Expand**, **Zoom in** and pan inside the diagram for close inspection. **Fit** restores the overview. **Close** or Escape returns to the chapter.
- The full transcript works with scripts disabled and appears in print. Both silent recordings show the player at 1.5×. The clips and screenshots are separate from the interactive reading ZIP.

[Portrait phone](discover-390.png) · [Landscape phone](chain-844.png) · [Tablet](chain-1024.png) · [Overview on a narrow phone](chain-390.png) · [Interrupted worker in Chapter 20](tasks-light.png)

This copy is unpublished and awaits human editorial review. The [previous review](../sequence-01/README.md) and its evidence remain available.
