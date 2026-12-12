# Editorial and verification gates

Use these gates as evidence questions, not a numerical score. Apply them incrementally, repair defects, and revisit affected earlier material. A later gate cannot compensate for failure at an earlier one.

## Gate 1: Requirements and progression

- Are audience, prerequisites, goals, depth, and deliverables grounded in supplied requirements?
- Can each stage name a capability change and its instructional justification?
- Are prerequisites supported before use, with manageable transitions and meaningful practice?
- Does each installed or separately accessed dependency have a first-use location, supported version or channel, and a readiness check appropriate to its role?
- Does an early coherent operation appear when feasible, without losing necessary background?
- Are proposed routes and effectiveness claims distinguished from observed learner evidence?

## Gate 2: Reconstruction from the reading flow

Start from the stated previous checkpoint. Read only learner-facing material and declared prerequisites. Identify every required edit, file, command, configuration, input, tool action, and interpretation. Record any essential information obtained only from hidden final code or author knowledge. Use the rendered copy the learner reads. Check that its visible or copied code preserves meaningful whitespace, punctuation, quoting, and line boundaries. Test assembly instructions for incremental excerpts in their stated context.

Classify missing instructions as instructional defects even when the downloaded solution works. Repair them in the body. Label excerpts accurately and supply complete context or complete files where reconstruction otherwise fails. Avoid calling a fragment "compilable" when it omits necessary scopes/imports/setup.

Replay setup from the stated shell and directory with only resources a reader receives or is told to install. Verify that a setup check can use a supplied fixture before implementation begins. When starting from a prepared cache or signed-in account, record the preparation that the replay assumes.

## Gate 3: Observation and reasoning

For each new feature, verify that an exercise can expose it. Establish the required inspectable state, trigger, values/breakpoints, output, and explanation of deviations. Give reproducible failure/slow-state preparation where needed. Separate requesting an action, observing its dispatch, and establishing its effect. Give each exercise a concrete way to see the behavior it introduces. If the chosen host hides that behavior, retain a diagnostic route that makes it observable and explain what each route establishes.

For concurrent or asynchronous examples, synchronize tests on the event that establishes the required state. A scheduler delay or an independent response is a completion signal only when the contract guarantees the dependency. Use timeouts to bound failures. If a timing failure surfaces, retain the failure evidence, repair the invariant or the test's synchronization, and repeat the affected checks under relevant scheduling conditions.

Require learners to interpret evidence, not merely press Run. Include appropriately supported explanation, prediction, modification, diagnosis, and independent application. Do not use a successful copied program as sufficient evidence of understanding.

## Gate 4: Technical and source verification

Use authoritative technical sources with applicable versions and current compatibility information. Inspect actual implementation artifacts. Record conflicts and changes of behavior rather than joining mutually incompatible examples. Use research sources for educational claims and document the scope of accessible evidence.

Build the actual target and exercises from the checkpoints readers use. Run the authored executable examples and meaningful success and failure cases when tools allow. Record each checked entry point, its source state, environment, commands, exits, test counts, warnings, and scope. Treat an expected error or nonzero exit as a passing check only when it matches the documented contract. Distinguish an actual host or subprocess run from an in-process check and a documentation-backed procedure.

If a wrapper fails before starting the intended build or test, identify the failing layer. Use a supported direct entry point for the same built artifact if it is available, and record the wrapper failure and direct run separately. Treat an environment-specific invocation as an optional route unless it belongs to the reader's actual prerequisites. Each alternate compilation, static review, or simulated run supports claims about the boundary it exercised.

## Gate 5: Language and academic structure

Read each introduction and closing together, then read the body continuously. Check prerequisite transitions, accurate references to previous/following states, terminology, causal explanation, sentence structure, articles, tense, punctuation, and ambiguous referents.

Use a hierarchy appropriate to the format, with clear purpose, background, developed explanation, worked procedures, exercises/evidence, recap, and references. Academic rigor does not require inflating a practical book into an unrelated research-paper template. Avoid padding, false precision, empty conclusions, and unsupported generalization. Word count is diagnostic, not a quality certificate.

## Gate 6: Presentation and accessibility

Inspect actual rendering, not only markup. Check heading hierarchy, line length, font sizing, colors/contrast, code highlighting and comments, listing captions, keyboard focus, tables, navigation, and linked contents. Keep essential prose/code visible. Convey changes through labels or annotations as well as color.

Test requested desktop, narrow-screen, offline, and print experiences where available. Compare text flow at the supported size bounds, including the navigation, tables and long listings. Keep long code within its own scroll container where appropriate and check that copied code matches the displayed listing. Verify that reader preferences carry across chapter navigation when the format supports it. Use authorized reference works for general conventions without copying protected content or distinctive designs. Keep technical implementation details out of learner UI unless they help the task.

For HTML, verify the default [reader resizing contract](reader-resizing.md): relative typography; native zoom allowed; header selector and default-off pinch switch; persistence and blocked-storage fallback; text reflow and stable reading position; gesture cancellation and final-finger release outside the reading area; ordinary scrolling and restored native zoom when off. Separate static inspection, simulated gesture checks, rendered-browser inspection and physical-device evidence. Do not report Android Edge pinch behavior as verified by DOM stubs or a narrow desktop viewport alone.

## Gate 7: Consistency and delivery

Verify authoritative code, excerpts, complete files, intermediate checkpoints, final artifacts, and downloadable files agree. Generate repeated listings from canonical source when practical. Compare the rendered listing against that source and the file readers receive. Check that links and anchors resolve, downloads are their advertised archive format, offline navigation works, and required files are present.

For a runnable archive, extract the exact candidate intended for delivery into a fresh directory. Follow the documented setup and representative build, test, and run commands there. Include optional commands in the evidence only if exercised. If this check reveals a defect, repair the canonical source or instructions, rebuild the deliverable, and repeat the affected checks on the replacement candidate. Confirm the released or saved payload matches that candidate.

For HTML, Markdown, images, sounds, and other rendered/media deliverables, check the main skill's download-delivery rules: make a supported download link primary, retain any required inline image, verify the saved file identity, and do not mislabel a source/editor preview as a download. Check available response metadata when possible; do not claim a successful mobile click/download without observing it. State an unavailable download route and any original-file archive fallback plainly.

Exclude credentials, private data, unrelated files, accidental fixtures, dependency caches, and generated build trees unless specifically required. Preserve artifact identity, existing audience, and authorized sharing. Use the relevant delivery/storage skill instead of assuming every tutorial is a public website.

Re-check all completion notices after final execution. Historical verification statements must not contradict the current edition. Give separate status for instructional/editorial inspection, source/execution validation, presentation/delivery, and learner-outcome evidence.

## Independent review protocol

Choose a representative nontrivial increment, including a dependency-sensitive edit or debugging exercise. Supply a clean starting checkpoint, declared prerequisites, and learner-facing instructions. Give the reviewer a realistic reconstruction task without the author's diagnosis or expected defects. Hide the finished implementation for the first attempt unless its consultation is part of the actual learning design.

Record where the reviewer needed unstated information, could not locate an edit, misinterpreted an observation, or could complete steps without demonstrating the intended reasoning. Correct the source instruction and retest the affected path. Use a different or parallel surface when helpful, but do not expose one evaluation's answer to the next.

Report who/what performed the check and its limits. An agent can expose reconstruction defects; it is not a substitute for evidence from intended human learners or a guarantee of retention and transfer. If independent review is unavailable, perform and label an author-led reconstruction and retain the remaining uncertainty.
