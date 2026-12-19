# Revised textbook edition

The [current review copy](review/uml-01/README.md) contains 27 chapters, an optional Code Mode capstone and 13 animated interactions with participant maps, UML sequence diagrams and a choice of light or dark themes. Download the [unpublished reading ZIP](review/uml-01/reading-copy.zip), extract the whole folder and open `index.html`. The [review report](review/uml-01/report.md) records the checks and remaining platform limits.

The preceding [animated review](review/sequence-01/README.md) and [four-part review](review/four-parts-01/README.md) remain available with their evidence.

Use the [current plan](edition/PLAN.md) and [authoring workflow](edition/WORK.md). The text below records the previous pilot. Its chapter order, starter and publisher are historical.

---

# Run the Assembly Inspector tutorial pilot

This repository seed contains the approved course plan, SDK selection, project instructions, two ready-to-paste prompts and an acceptance checklist. It is designed for a new private tutorial repository. The pilot produces the first runnable lesson and its two short follow-on exercises.

## 1. Put the seed in a repository

1. On GitHub, create a private repository such as `mcp-assembly-inspector-tutorial`. Initialize it with a README to create the default branch. The repository will hold the tutorial, its fixture source, chapter checkpoints and evidence.
2. Extract the pilot ZIP on your computer. On the repository page, select **Add file**, then **Upload files**. Drag the extracted **contents** into the upload area, keeping the `course` and `pilot` directory structure. Commit the change. The supplied README may replace the new placeholder. Alternatively, copy the contents into a local clone, commit and push.
3. Include the top-level `.agents` folder, which some file pickers hide. It contains the complete authoring and review skill. Use Git from a local clone if the browser upload omits it. Check in the files as normal repository content. After staging or committing, run `git ls-files -- .agents/skills/create-programming-tutorials`. This edition lists 14 files, including `SKILL.md`, the references and the reader-controls script. Verify on the pushed branch that `.agents/skills/create-programming-tutorials/SKILL.md`, the root `AGENTS.md`, `global.json` and the course plan are present.

**Already imported the previous kit?** Copy `.agents/skills/create-programming-tutorials/` into the repository. Apply the changes to `AGENTS.md`, `README.md`, `pilot/01-environment.txt`, `pilot/02-coordinator.txt` and `pilot/acceptance.md`, preserving your existing edits. Commit and push, then start a fresh task on that commit. The course plan and SDK pin are identical in both kits. When updating the personal skill later, refresh the repository copy deliberately and record the new commit so the pilot remains reproducible.

## 2. Create and verify a reusable environment

1. In ChatGPT on the web or in the desktop app, start a new task. Choose **Work in > Cloud**, open **Select environment**, then choose **Create environment**. The settings route is **Settings > Codex Cloud > Environments > Create environment**. On Android you can start a task in an already published environment from Codex.
2. Select the repository created above. Connect GitHub if prompted and grant access to this repository. Select **Get started**. Use `mcp-assembly-inspector-pilot` as the environment name and keep sharing private for the pilot.
3. Under the public internet settings, a suitable starting point is package-manager access enabled, full public internet access off, with specific additional hosts for official runtime downloads and reference material. Use the actual host shown in a failed download to determine what needs to be allowed. The Codex repository connection supplies repository access separately. This fixture requires public feeds only.
4. Open `pilot/01-environment.txt` and paste its contents into the environment setup conversation. Review the proposed install configuration and the report. Require a real package restore, successful compilation, and exactly one passing test in the temporary probe. Read the recorded package versions. The target MTP version is 2.5.3. Inspector's version command must return 2.19.0.
5. Select **Publish**. This publishes the prepared Cloud environment. On **Environment published**, select **Start a new task**. Confirm that the published environment is selected. Ask it to repeat the probe from a fresh shell and print the repository commit ID. A successful setup-only run does not demonstrate the tools are available to subsequent tasks. For a persistent setup error, edit the environment, repair, republish and start a fresh task.

## 3. Start the pilot

In the fresh task, try this before starting the workers: “Use $create-programming-tutorials from this repository. Open its progression and editorial references. Give the entry capability, reader action and observable result for Chapter 3, and name the files you used.” Check that it resolved the repository copy. If the name does not resolve, verify the checked-out commit and read the full skill by its repository path. That fallback also works in a worker brief.

1. Before work, note UTC time and capture the usage dashboard if it exposes a useful baseline. Identify the selected environment, branch and input commit.
2. In the new Cloud task, select GPT-6.3 Astra in the model control if offered. Use Standard speed for comparable runs. Open `pilot/02-coordinator.txt` and paste its contents as a single instruction. The prompt explicitly assigns implementation and tutorial authorship to GPT-6.2 Sol and acceptance to Astra. Independently verify the worker assignments in agent activity when the client exposes them.
3. If this surface cannot assign or show the worker models, preserve that limitation in the record. To run a controlled alternative, open explicit Sol tasks from the same environment and select each model in the picker. Paste the corresponding author paragraph from the coordinator prompt together with the common instructions from AGENTS.md and the acceptance document. Give the tutorial author the implementation branch and exact START/server commit IDs when ready. Each top-level Cloud task has its own workspace, so push or export intermediate changes before another task needs them. Use a separate Astra task on the integrated branch for acceptance. Label this a manually coordinated run.
4. Ask for the START, Chapter 3 server and Chapter 5 client commits, actual fixture signatures, exact tool arguments, a clean-checkout replay, and the evidence table. Obtain a draft pull request or exportable change containing the work before closing the task. The seed contains no finished tutorial implementation.

## 4. Complete the Windows reader check

Use the reviewed branch on a Windows machine with the named tools. Checkout the START commit in a separate directory and read the draft text from another checkout or browser so later source cannot silently supply missing steps. Follow the prose from the starting state. Reuse the same fixture and pass the same DLL path to every host.

| Exercise | Action and evidence |
|---|---|
| Verify the workstation | From the root run `dotnet --version`, `node --version` and `npx --yes @modelcontextprotocol/inspector@2.19.0 --version`. Record the IDE, shell, Inspector and extension versions. In Windows PowerShell or PowerShell 7, `npx.cmd` is the executable shim alternative if local policy blocks `npx.ps1`. |
| Call the first tool | Follow the printed Chapter 3 command for Inspector Web. Connect it to the built server over STDIO with the documented project fixture root. List tools, call `search_api` with that DLL path and `ReadAsync`, then with a fragment absent from the source. Save the two signatures and the successful empty result. |
| Hit a breakpoint | Set a breakpoint at the tool handler. Launch under the debugger or attach to the Inspector-started server process as specified in the chapter. Issue the same call. Inspect path, nameContains and the returned declarations, then repeat in the other IDE. Record the exact UI path and process for each. |
| Run the manual exchange | Open Windows Terminal and select each of Command Prompt, PowerShell 7 and Git Bash (or launch the corresponding shell directly). Follow the shell-specific Chapter 4 exercise. Capture the request, response ID, two signatures, stderr and process exit separately. |
| Use the C# client | Follow the Chapter 5 C# instructions. Inspect discovery and the two results. When validating all of Chapter 5, use the same DLL, fragment and server launch settings in Postman Web with its Desktop Agent and in the Postman CLI as well. |

Send Astra a small evidence table with surface, version, action, result and a redacted transcript or screenshot. Ask it to correct the draft and rerun affected checks. Treat “documented”, “executed on Cloud” and “executed on Windows” as distinct observations.

## 5. Decide whether to proceed

Use `pilot/acceptance.md`. Record the duration, actual credits or allowance data visible, number and kind of corrections, successful independent reproductions and outstanding Windows checks. If cost comparison matters, repeat from the same seed with one Astra agent and the same acceptance tests, speed and scope. Judge the quality of the resulting chapter as well as elapsed time and usage.

## Sources

- [OpenAI: Build skills and repository discovery](https://learn.chatgpt.com/docs/build-skills)

- [OpenAI: Cloud environments](https://learn.chatgpt.com/docs/environments/cloud-environments)
- [OpenAI: Subagents and model selection](https://learn.chatgpt.com/docs/agent-configuration/subagents)
- [OpenAI: Repository instructions](https://learn.chatgpt.com/docs/agent-configuration/agents-md)
- [OpenAI: Codex pricing and usage dashboard](https://learn.chatgpt.com/docs/pricing)
- [GitHub: Add files to a repository](https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository)
- [MCP: Current protocol version](https://modelcontextprotocol.io/specification/versioning)
- [MCP: Protocol release 2026-07-28](https://github.com/modelcontextprotocol/modelcontextprotocol/releases/tag/2026-07-28)
- [MCP: Official C# SDK release 2.4.1](https://github.com/modelcontextprotocol/csharp-sdk/releases/tag/v2.4.1)
- [MCP: Inspector manual](https://modelcontextprotocol.io/docs/2026-07-28/tools/inspector)
- [MCP: Inspector 2.19.0](https://github.com/modelcontextprotocol/inspector/releases/tag/2.19.0)
- [Microsoft: .NET 10 SDK](https://dotnet.microsoft.com/en-us/download/dotnet/10.0)
- [Microsoft: MSTest.Sdk and Microsoft.Testing.Platform](https://learn.microsoft.com/en-us/dotnet/core/testing/unit-testing-mstest-sdk)
- [Microsoft: dotnet test in MTP mode](https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-test-mtp)
- [Node.js: 26.15.0 release](https://nodejs.org/en/blog/release/v26.15.0)
