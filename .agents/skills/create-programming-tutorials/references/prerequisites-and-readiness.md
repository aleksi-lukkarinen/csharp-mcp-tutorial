# Prerequisites and readiness checks

## Inventory the actual learner routes

Trace every required and optional exercise from its starting artifact through its last check. Read the prose, commands, UI actions, configuration, setup scripts, and download instructions. Record each independently prepared dependency and where it is first used. Include the operating environment and architecture, runtimes and shells, package managers, editor workloads or extensions, local helpers, client variants, required access or entitlements, and companion utilities when the exercise uses them. An editor, desktop app, browser service, local helper, and CLI can have separate installation and access requirements.

Separate setup needed to start, setup needed for later chapters, and tools needed for optional routes. Document a book-building or verification tool as a reader prerequisite only for a route where the reader runs it. Identify libraries restored by the project manager and components fetched on first use. Record the project pins and the restore or first-run check. If automatic preparation takes substantial time or requires a first-run decision, give the reader an early command or action that completes it. Reserve standalone installation steps for dependencies the reader actually prepares. Place recurring setup in a linked prerequisites section and link back to the relevant subsection at first use.

## Choose defensible version baselines

Use the reader's supplied versions or supported organizational baseline when instructed. Where the choice is open, check a current compatible stable release in official release notes, repositories, registries, or installer metadata and record the check date. Distinguish the course minimum, exact pin, version observed on a workstation, vendor-supported range, and version actually executed. Label a minimum chosen for the course as a course requirement. Use compatibility evidence to describe which other versions support the documented workflow.

In the learner-facing inventory, give the version or supported channel, relevant platform, first use, and readiness check. Where versions are tied together, check the runtime, package manager, executable, extension, and target versions together. For a continuously deployed service or a managed desktop build, state the observed interface or release channel and provide an observable check. When an exact installer is available and the course pins it, give its reproducible selection method. When the official source offers a moving installer, explain how to read the version that was actually installed.

## Pair installation with a readiness check

For tools the audience is expected to know, give the course minimum, how to identify the active installation, and the course-specific features or workload it needs. Use official setup links for general installation. For additional course-specific tools, give the installer or package route, platform choice, operation order, required configuration, and the first observable success. Say whether to use the same shell session or open a new one. Name the working directory and any prerequisite variable or file.

Distinguish the terminal application from the shell that interprets the listing. When an alternate terminal can open the same shell, tell readers which profile or executable to select and how to check its version when that matters. For Windows Command Prompt and PowerShell procedures, include the matching Windows Terminal profile as an option. Distinguish PowerShell 7 from Windows PowerShell where the lesson requires a specific version.

First confirm the intended executable, active interpreter, or client opens and reports the expected version. Then verify the smallest operation that exercises the dependency the lesson actually needs. Use a shipped checkpoint, supplied sample, or small temporary fixture so the check can run before the learner writes the application. Provide the download and extraction step if the example depends on it. State the expected output and what it establishes. When a check fails, let the reader identify the stage that failed, such as command discovery, dependency restore, process launch, account access, or the application response. Tell them when to close a temporary process or return to the main exercise.

## Cover sign-in and execution location where relevant

State separately what the reader installs, where the exercise runs, and which identity and permissions it requires. Include any account creation, invitation, subscription entitlement, or organization policy that affects the exercise. Start the documented sign-in from the appropriate client. For corporate single sign-on, explain which account, instance or tenant to select, what happens in the browser, and what confirms success back in the client. If the product offers different sign-ins for a personal account, an organization account, and a managed enterprise instance, describe the branches that the tutorial actually supports. Explain a documented fallback only where it helps readers continue.

For a download or sign-in hostname that can reasonably look unfamiliar, give the exact official hostname and link to the vendor page that directs readers there. Make that check available before the reader signs in. Keep private URLs, account details, session identifiers, credentials, and identity-provider metadata out of examples and screenshots.

## Rehearse setup as a reader would

Start from the downloadable or documented starting state. Check installed versions, paths and working directories, first-run downloads, and what the readiness command actually exercises. Check both command syntax in the stated shell and a representative real operation when available. Treat a preloaded cache or a substitute launcher as a limit on installation evidence. Label live sign-in, platform-specific UI, and vendor documentation checks according to what was observed.

During revisions, compare the prerequisite table with every affected procedure, test, screenshot, help route, and offline copy. Preserve earlier evidence with its original version and date. Give a specific fix or a verified alternative where a changed dependency breaks the documented route.
