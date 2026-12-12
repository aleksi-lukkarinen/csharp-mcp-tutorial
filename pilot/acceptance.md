# Pilot acceptance and measurement

The pilot tests whether an Astra editor and two Sol authors can produce one reproducible book-quality increment. It covers the first tool and the short adjacent exercises that show it working from raw messages and a C# client. The seed contains the approved plan, instructions and SDK settings. The implementation team produces the fixtures, articles and runnable solution.

| Check | Evidence |
|---|---|
| Authoring and review method | Record the repository commit and the path used for `$create-programming-tutorials`. For Chapters 3–5, record the prerequisite, reader action and evidence of the intended learning. The reviewer reports a reconstructable step or a specific gap with its chapter location, and records the result of replaying any correction. An agent replay establishes that the instructions are executable. A prediction or explanation exercise gives the reader a way to assess understanding. |
| Reader starting point | Separate commit with locally buildable redistributable fixture, supplied adapter and root access policy. Record the exact full signatures of both ReadAsync overloads from the fixture source. |
| First server | From the starting commit, the printed steps build the Chapter 3 server. The first manual exercise appears immediately after the first successful build. Inspector lists search_api and exposes path and nameContains. A live call returns the two expected declarations. |
| Absence and access refusal | An unmatched fragment succeeds with an empty result. A DLL outside all configured roots is refused. Record the actual contract, error shape, and channel. Exercise sibling-prefix and link cases with the supplied policy, and identify which native cases were run on Windows. Do not infer native filesystem enforcement from a fake. |
| Raw exchange | Submit a request using the target revision to the real Chapter 3 binary. Verify the protocol metadata, response ID and exact result. Preserve sanitized raw frames separately from diagnostics. Rehearse the reader’s commands in cmd.exe, PowerShell 7 and Git Bash on Windows. |
| C# client | Build the Chapter 5 client separately and start the real server over stdio. Discover and invoke search_api, compare its result with the raw and Inspector cases, and verify process exit. Clearly distinguish stderr from stdout. |
| Tests | MSTest/MTP discovers and executes nonzero tests. Run at least one hermetic domain test with an in-memory stream or fake and one child-process integration test. Label any tests using real files. Build a fixture independently of the expected result. Fail a check that returns zero tests. |
| Debugging | In Visual Studio and VS Code Editor, record versions, breakpoint location, process, argument values and observed return. Use Inspector Web for the human exercise and Inspector CLI for automation. Separate any Windows/Postman Chapter 5 rehearsal from cloud runs. |
| Reader progression | The tutorial author and Astra each attempt the printed lab from START in separate checkouts. Commands, files, expected output and UI steps have enough context to execute. Highlight/comment code, cite official sources and keep chapter transitions coherent. Fix and replay any exercise that required unpublished information. |

## What to record

Record UTC start/end and wall time, worker identities and models where exposed, test names/counts, commit IDs, links to evidence, review rounds and the defects that required rework. Capture plan usage or credits before and after if visible. Record whether other activity contributed to the same period. An account-wide percentage or estimate is not a measured per-task credit count. Prefer an explicit “unavailable” to an inferred amount.

Record one of **pass**, **fail**, or **pending** for each case. Link a transcript, test log or redacted GUI capture to each pass. For a GUI or native shell, include platform, version and actual surface. Keep authenticated Inspector URLs and other session secrets out of all captures.

**Cloud pilot passes** when the implementation, tests, automated protocol checks and independent replay pass and the handoff identifies any Windows items still pending. **Ready to publish the pilot chapters** additionally requires named Windows/GUI procedures to have been exercised and corrected on the promised surfaces. **Economics** are judged separately. A single mixed-model run measures its own cost and rework; a controlled Astra-only run from the same seed is needed to measure savings.
