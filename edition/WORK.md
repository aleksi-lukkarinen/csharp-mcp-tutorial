# Producing the full review copy

## What exists

START.md records the original five-chapter assignment. After the opening sample and the continuation through Chapter 8 the owner requested the complete unpublished course, including the optional Code Mode capstone. Preserve review/opening-01 and review/communication-01. The current review covers five unnumbered front-matter pages, 27 numbered chapters, the optional capstone and four separate troubleshooting pages.

The order in manifest.json controls the published numbers. The stage field is a stable authoring key. Stages 2–19 feed Chapters 1–18, stage 25 feeds Chapter 19 and stage 27 feeds Chapter 20. Stages 20–24 feed Chapters 21–25. Stages 28 and 29 feed Chapters 26 and 27. Stage 26 holds the capstone. Use course.progression rather than comparing stage numbers to infer predecessors.

The older pilot paths, commit IDs, captures and test projects remain intact. They are references for authors. The public plan in PLAN.md governs this edition. The original book and original test project cannot act as the reader’s workspace. This edition uses one ordered manifest, single-page sources and an independent output directory. It does not publish to any site.

## Check the tools in the author’s Cloud task

Work at the repository root. Read the applicable instructions. Confirm the working tree, remote, selected commit and publication branch. Repository branch names and local task branch names can differ. Keep work on the authorized review branch.

~~~text
git status --short --branch
git rev-parse HEAD
dotnet --list-sdks
dotnet --version
python --version
python -c "import lxml, pygments"
~~~

The project pins .NET SDK 10.0.405. A successful inventory does not establish a successful build. Use a fresh shell and verify the actual executable and version before repairing the environment. Keep the project's global.json. The author scripts require Python 3.10+ and the packages in edition/requirements.txt. If the Python dependencies are absent, use a temporary virtual environment and the approved package sources. In a Linux shell use the following commands. On Windows activate a virtual environment using its Scripts folder or call its Python executable directly.

~~~text
python -m venv .venv
. .venv/bin/activate
python -m pip install -r edition/requirements.txt
~~~

Existing compatible tools need no reinstall. A real SDK server also needs an approved NuGet feed or an already populated cache. Identify missing packages accurately. Do not weaken network policy or alter the target to disguise a failure. No author dependencies are reader prerequisites.

## Produce a partial proof

Run each command from the repository root. Choose a new artifact name for each build. The builder refuses to replace existing directories. Execute only code you trust. Reconstruction runs the code printed in the book under your account, without isolation.

~~~text
python -m unittest edition.tests -v
python -m edition.build --name proof-01
python -m edition.verify artifacts/proof-01
python -m edition.mutations artifacts/proof-01
python -m edition.replay artifacts/proof-01
~~~

The code creates artifacts/proof-01/site/index.html and artifacts/proof-01/reading-copy.zip. Extract the whole ZIP and open index.html. Its contents link directly to the individual chapter and troubleshooting files. Keep the extracted folder together. Every page includes its own styles and controls. The optional continuous reader is single-file.html. It embeds all chapters and downloads. Keep chapters.html as a compatible copy of the contents for older links. A proof is intentionally labeled on every page. The default tests exercise a simulated protocol peer, including failures. Once the practical chapter has been integrated, a proof can also replay its full construction. A proof still cannot pass the human-review gate. Only replay of a reader-built server can count as an SDK integration check.

The author-side asset generator builds fixtures/Atlas in isolation with the pinned SDK and no package feeds. It generates one self-contained metadata file from the existing Inspection sources. If the sources change, inspect the consolidation, rebuild and test. No student builds or references Atlas. The fixture’s redistribution notice and SHA-256 values accompany the two files. The helper is included once as a listing in Chapter 4. The remaining original inspection sources are excluded.

## Verify the protocol examples and rendering

Obtain the exact [official schema](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/2026-07-28/schema/2026-07-28/schema.json) using Download raw file, or the GitHub connector, and save it outside edition/ as artifacts/schema.json. The optional schema check requires jsonschema 4.18 or newer within version 4. It checks the SHA-256 of that source. Do not bypass a hash difference. Check for an added BOM, an HTML download or a different revision. The script checks Chapter 2’s arithmetic, typed IDs and notification examples and six Chapter 3 request and response pairs. It validates the unknown method only as a JSON-RPC envelope, then validates the specific error. It checks the other methods against their named schemas and compares the positive example with Atlas. It does not certify SDK conformance.

The browser check requires the Python playwright package and a Chromium executable. Prefer the installed, approved version. Pass its path with --chromium if auto-discovery finds the wrong executable. Log versions. The browser check uses a locally fulfilled origin and an offline file. Test the live target and any physical mobile device separately. Storage behavior when pages are opened using file URLs varies by browser. If a browser policy blocks file URLs, preserve that failure and add a run with `--local-origin-only`. That separate check supplies all page bytes locally, including for the JavaScript-disabled reading path. It leaves file navigation pending. The browser check also tests keyboard and blocked-storage behavior and generates an A4 print stream per page. For actual download clicks it serves the verified directory on a temporary loopback port and compares each filename and payload.

~~~text
python -m edition.schema artifacts/proof-01 artifacts/schema.json
python -m edition.browser artifacts/proof-01
~~~

If these optional tools are unavailable, record the missing checks, their risk and exact next action. Complete root-level and native tests in their appropriate environments. They are separate from empty-folder reconstruction. Check that the generated content and any screenshots match the current version of each product and contain no confidential material.

## Editing the manuscript

Each chapter or remedy has one XML-compatible HTML body fragment under edition/pages, enclosed in a div. Use stable IDs on every h2 and meaningful names on listings. Use ordinary paragraphs, ordered steps where appropriate, and explained answers in details elements if the reader should attempt a question first. XML-escape reserved characters or enclose code in CDATA. Use a figure with a caption for images after extending the inventory to include any local assets. Use genuine, authorized captures. Keep the manifest’s entry, goal, tools, activity and summary consistent with the body.

The publisher creates headings, linked local contents, navigation, copy buttons and the full Introduction map. Only titles in the global contents are links. A remedy record in extras must have one or more exact return_to links. Match historical anchors by topic using aliases. The default index and the compatibility copy support old bookmarks, including section and listing links from the former continuous index. With JavaScript disabled a targeted bookmark shows a continuation link. Other fragment links work directly. Audit all historical section and listing bookmarks against the original pages before a broader release. Do not silently drop one or send it to the same number with a new meaning.

Every execution step is in the printed page. The author adds an action attribute to the relevant listing. Preserve the prose preceding and following it. Explain all locations and decisions visibly. The program can replay the metadata even if the explanation is deficient, which is why there is a separate independent review.

| Action | Meaning |
| --- | --- |
| read or omitted | Display only. Required for theory. Validates JSON syntax for listings marked json. |
| mkdir | Show the literal mkdir command. |
| command | A single trusted dotnet command shown to the reader. |
| fixture | Place the data at the exact printed path. |
| helper | Use the canonical metadata reader. Test copy and download separately. |
| write, replace, append | Create, replace or append printed text in the named file. No implicit directories. |
| before, after | Two consecutive excerpts with the same file. Replace the exact, unique old excerpt with the new one. |
| run | Launch the local example and check count and signatures. |
| stdout, stderr | Show and verify the exact expected text for the preceding command. |
| serve | End of Chapter 4. Launch the reader-built SDK server and exercise the real protocol. |
| raw, send | Chapter 5. Keep the server running for the eight one-line inputs. Compare each reply with its expanded listing. |
| client | Launch the new client and check its stdout, stderr and exit code at the printed stage. |
| postman | Match the exact local operation and arguments. Only --postman runs the optional CLI. |
| manual, answer | Start the Chapter 7 client anew for each case. Respond to each emitted request using the printed lines and verify the deadline and exit. |

A read-only comparison listing can set join="open search print" to concatenate named excerpts. Use this only when the printed order matches the completed file. The assembled comparison is never replayed as a hidden solution.

Example for authoring only.

~~~html
<listing id="old-name" action="before" file="Server/Program.cs" lang="csharp" caption="Locate this line in Server/Program.cs">var name = "read";</listing>
<listing id="new-name" action="after" file="Server/Program.cs" lang="csharp" caption="Replace that line in Server/Program.cs">var name = "ReadAsync";</listing>
~~~

The verifier supports simple relative paths using forward slashes and single-line commands. The temporary workspace itself contains spaces. Add explicit support with tests for more complex command syntax. Avoid hidden preparatory commands and avoid arbitrary shell evaluation. Explain a changed contract before updating a verifier. Use the existing author checkpoints only for comparison. Keep the authored SDK project and code progressive, isolated from the pilot.

## Rehearse the full review copy

Work in small commits. Allow drafts to keep failing the review gate until all the requirements are satisfied. Integrate the server in the actual Chapter 4 instructions. For this preview, the tool uses the two arguments in Chapter 3. Give it a tiny, public-data-only implementation first. For example, admit only the sample’s logical path, read its trusted bytes at startup and open an independent memory stream per call. Never open an arbitrary caller-supplied path. Make this a teaching phase. The general --root policy comes in Chapter 8. An equivalent restricted implementation is acceptable. Keep the fixture’s logical path consistent across readers, probes and host launch directories.

At the end of the construction sequence provide one serve action, such as the following. Introduce any options in the preceding prose. Explain that this launch line is the executable and arguments for Inspector or a diagnostic client, not a way to send a request by itself.

~~~html
<listing action="serve" id="start-mcp" caption="Server command from the workspace">dotnet Server/bin/Debug/net10.0/Server.dll --root fixtures</listing>
~~~

The only test command in the replay grammar is `dotnet test --project Tests/Tests.csproj`. Both routes require its successful exit before the serve step. The verifier sends six requests one at a time, keeping stdin open until each reply. It tests a real copy of Atlas outside the authorized directory, successful absence, recovery in the same child and clean shutdown. This tests the offered operation, not all aspects of filesystem security. Preserve later native platform tests. Require real SDK execution separately from any simulated peer. Record restored package names and the single directly referenced MCP SDK package from the reconstructed server.

For comparison at the end of Chapter 4, the review build packages a fixed allowlist from `edition/checkpoints/atlas-stdio-v1` with the newly generated helper, fixture and redistribution terms. This reference was captured after running the proof’s printed edits. Each new checkpoint needs a separate ID. Compare the reconstructed source after execution, normalizing UTF-8 BOM and line endings on project files. The helper is an exact UTF-8 byte comparison including its final LF. Never copy a reference file into a replay. As a separate check, extract the comparison ZIP to another empty directory, build its solution and run its test and stdio cases. The review ZIP and its comparison archive have stable file ordering and timestamps.

The next three comparison projects inherit the preceding source files and add only the named changes from edition/checkpoints. The downloads are self-contained. The reconstruction compares the exact files only after executing the work for the corresponding chapter. A separate archive check extracts each download into a different folder and exercises it. The Chapter 5 test assumes the default Debug target layout. Use the printed test command from each root.

The authoring files for Chapters 8–27 and the capstone are split between pages/ and steps/. Each chapter body has one practice element. Its matching steps/NN/lab.html is the ordered practical lesson. NN is the stable stage field, including 26 for the capstone. A source element prints the next lines up to an optional inclusive end line. Its next occurrence continues from there. Omit end on the final part. Every included file must be exhausted exactly once. A named insertion uses the unique visible anchor in course.SNIPPETS. Each printed instruction tells the reader where it goes. The archive follows the same edits. Recovery projects follow Chapters 12, 17, 20, 23 and 27, and the optional capstone. The final project also contains the separate TasksLab, Loopback, Reference and Witness projects and scripts. Its batch file uses CRLF. Other scripts use LF.

The build and run elements generate visible commands. A project-build names a separate project. A project-run names its DLL. When adding an intermediate step, give it a unique bookmark attribute to preserve the earlier listing URLs. Reproduction checks the rendered stage-write, stage-append, stage-replace and stage-insert contents in order. It executes stage-build, stage-loopback, stage-project, stage-test and stage-run, then compares source and fixture bytes with each available recovery archive. The Chapter 8 directory copies and Chapter 17 extraction are the file operations demonstrated in the book. Later command checks require a printed exit and output marker. A matching marker alone cannot establish that every row is correct. Compare both signatures, version rows, incomplete evidence and auditable stop reasons separately.

Use the inventory and the visible exercises to track checks outside automatic reconstruction. These include optional clients, sessions with typed input, manual script comparisons, the loopback listener itself, application windows, native path behavior and both IDEs. For the finished client, repeat the earlier calls and negative controls with a fresh process per trial and the same three workspaces. Recheck the two scripts on Unix as additional evidence. Keep platform limits explicit.

Mark each finished unit and each remedy ready in manifest.json. A review build rejects omitted or unfinished units. The human reviewer and agent reviewer should see the exact final bytes. Run the checks on the candidate and keep its edition-specific ID consistent.

~~~text
python -m edition.build --mode review --name four-parts-01
python -m edition.verify artifacts/four-parts-01
python -m edition.mutations artifacts/four-parts-01
python -m edition.replay artifacts/four-parts-01 --evidence artifacts/four-parts-01/direct
python -m edition.schema artifacts/four-parts-01 artifacts/schema.json
python -m edition.check_archive artifacts/four-parts-01 artifacts/schema.json --evidence artifacts/four-parts-01/messages
python -m edition.browser artifacts/four-parts-01
python -m edition.motion_test artifacts/four-parts-01
python -m edition.review artifacts/four-parts-01 artifacts/four-parts-01/editorial.json --template
~~~

An animation element selects a trace in motion.py. Each event supplies its visible transcript and playback state. Keep every trace in exactly one reading chapter. In storyboard.py assign each actor a stable column and add a short label, the receiving operation and its outcome for every event. Map ports to their owning processes. Distinguish replies, interrupted paths and refusals. When reviewing a lost connection, ask who actually received the message.

Use a short verb phrase on each arrow. In the detail panel and transcript, say what the sender asks for or returns and why the recipient cares. When a lesson needs an identifier, explain what it identifies in the same step. Keep playback state in the context and item attributes so that editing a sentence cannot change what the LLM receives.

Put the user or the application on the left of the sequence and the LLM on the right. Group other participants by who uses them and when they first take part. Spell out large language model before the first illustration. Name each group precisely, such as LLM provider or two MCP servers. The combined example reads Agent Harness, MCP Client, Assembly Inspector, Inference Service, Hosted Search and LLM. Number steps from 1 without padding.

Place the participants in motion.js to reflect the connections in the transcript. Pick a recognizable illustration for each role and keep the full participant name on the map and its UML lifeline. In interaction.py, give each execution its first and last step, counted from one. Split the bar if that work stops and resumes. Check both endpoints of every reply. A notification and a write to an output pipe can carry useful information without being replies to the receiving participant.

Use motion_test on a fresh extraction. Watch the message emerge, travel and clear the receiving end. Check a reply in the opposite direction and confirm that the actors held their positions. Pause a message in transit. Change layouts, resize the window, turn a phone and compare the pulse with the selected arrow. Test Light and Dark with Auto, Stacked and Side by side in both reading modes, across chapters, in the enlarged view and with storage unavailable. Check the context count at each inference and try both continuation modes. Verify keyboard input, reduced motion and the transcript in print and with scripts off. Check prior fragment identifiers against the preceding review ZIP before distributing a new one.

To check the downloaded bytes independently, extract reading-copy.zip to a fresh candidate directory under site/ with a copy of the exact ZIP beside site/. Run verify, schema, browser, replay and check_archive on this extracted candidate. Use fresh destinations for evidence. Direct replay checks both helper routes. The optional CLI check runs the installed Postman executable against the local server. It never uses an account or a saved request. For example, on a Unix author host with GNU Bash and PowerShell 7 installed, run the following from the repository root.

~~~text
python -m edition.replay artifacts/four-parts-01 --portable-shells --postman --evidence artifacts/four-parts-01/unix
~~~

These are supplemental Linux checks. They do not establish native Windows behavior. Keep the executable version and shell versions with the evidence. Check the actual Postman Web field and Desktop Agent separately. Matching the JSON options with a working absolute command only tests their argument values.

For a Windows npm distribution, check that the author's PATH resolves postman to the approved postman.cmd shim before selecting --postman. Replay then uses that spelling in all three shells. An executable distribution uses the ordinary postman command. Confirm the actual resolution in each tab too.

The optional check_archive command verifies the comparison download separately. It builds and tests the project, checks the missing-root error and validates live stdio traffic against the tagged schema and the tool’s own schemas. Its optional evidence directory must be new. Inspect the protocol pairs and package list before retaining them.

Follow REVIEW.md for the independent review. An empty template must fail. After review, run the following command. It checks decisions and supporting quotations and repeats both execution routes.

~~~text
python -m edition.review artifacts/four-parts-01 artifacts/four-parts-01/editorial.json --evidence artifacts/four-parts-01/review-replay
~~~

Use a new name after each repair. A changed inventory invalidates the editorial record. The inventory is a consistency check, not a signature, a security control or an automatic judgment of the writing. Do not assign success to a native host solely on the basis of a different client. Report every remaining limitation.

## Save a durable, reviewable result

The artifacts folder is ignored. Never rely on it as the sole copy of a deliverable. Once all required checks are complete, copy the exact ZIP, the final assembly-inspector-final.zip extracted from it and a sanitized review record into a new directory such as review/four-parts-01. Include a short report of verification results, exits, environments and remaining limitations. Preserve all earlier review copies and their evidence. Exclude credentials, environment dumps, account information and unrelated outputs. Verify its digest before and after the copy. Never force-add the whole artifacts folder.

On the authorized review branch commit the changed chapter sources, scripts, manifest, evidence and ZIP. Before each push verify the expected repository and compare the latest remote branch with the local history. Use a normal push to that branch only. Stop on divergence or denied access. Give the user a patch and exact recovery instructions if a push is blocked. Confirm the remote SHA and link directly to the pinned commit and review ZIP. GitHub may show raw HTML as source. Ask the owner to download the ZIP, extract it, and open index.html. Wait for human evaluation before further work.

## Limits of this infrastructure

Both modes handle the full course. Only review mode supplies the recovery projects. The proof still includes the public example version data. Neither builds a release or publishes a site. Content verification and reconstruction cannot establish how a person understands a lesson. Keep the final editorial decision with the owner.

## Checking the Windows command-line exercises

On Windows open the three required profiles and carry out the rendered steps as a reader, including both search terms. For each profile record the product versions, working folder, fixture digest, commands, observed signatures or count, exit status, and any discrepancy. Document the tab identity check and the Terminal version separately. If a target is unavailable, name it as outstanding. The portable reconstruction launches dotnet directly and cannot establish that an interpreter parsed a command correctly.

From a Windows checkout run the following command after building the reading copy. Substitute the actual candidate directory. The optional switch illustrated on the second line is part of an alternative invocation for a nonstandard Git installation.

    python -m edition.replay artifacts/sample --windows-shells
    python -m edition.replay artifacts/sample --windows-shells --git-bash "D:\Tools\Git\bin\bash.exe"

This mode builds one new workspace for every combination of helper route and native shell. It runs each printed construction command and both local searches through cmd.exe, pwsh.exe or the Git for Windows Bash launcher. It compares stdout, stderr and process exit with the chapter. File edits still come from the rendered listings. The Chapter 4 protocol probe starts the reconstructed DLL directly as a client would. The later requests and replies use a fresh process in the selected shell with separate pipes. The optional --postman switch adds the five CLI cases when that host is installed and approved. The reader's interactive Windows Terminal tabs, the installation UI, typing protocol messages and later scripts need their own checks. The ordinary replay without this option is a portable application check.
