---
name: create-programming-tutorials
description: Create, revise, and inspect substantial programming tutorials, practical books, courses, and worked instructional guides. Also discuss, design, compare, and critically analyze learning progressions, instructional sequencing, prerequisites, scaffolding, practice, and assessment quality. Use for technology-independent instructional production or progression analysis; adapt to the audience and requested depth without imposing a particular language, framework, project, publisher, or delivery platform.
---

# Programming Tutorials and Learning Progressions

## Route to the requested work

- For **creation**, establish the instructional contract, design the progression, produce the requested material, inspect incrementally, and verify delivery.
- For **revision or review**, read the current material, preserve its identity and authorized scope, identify specific defects, and apply repairs only when revision is requested. An analysis request alone does not authorize rewriting or publication. For upgrades, regenerated editions, or hosted replacements, use [the edition update and release workflow](references/edition-updates.md).
- For **discussion or comparison**, answer the actual pedagogical question, make its terms explicit, and analyze alternatives. Do not generate an unsolicited course, files, or a full production checklist for a bounded question.
- For **progression analysis**, use [the progression analysis method](references/progression-analysis.md). Distinguish a planned instructional sequence from a hypothesized or empirically supported account of learner development. Respect the user's terminology while stating the meaning used; do not require a research study just to propose a useful course sequence.

Keep this skill independent of subject technology. Select implementation, build, document, site, diagram, and storage workflows appropriate to the actual task; do not embed one runtime, application architecture, testing framework, host, publisher, or toolchain as the general method.

## Establish the instructional contract

Read the user's requirements, relevant project instructions and current source material first. Recover existing work through its authoritative owner when necessary. Reuse established decisions and do not ask for information already available.

Identify audience and prior capability; learning goals expressed as observable performances; prerequisites and entry diagnostics; scope and exclusions; constraints; required depth; practice/assessment expectations; delivery medium; accessibility needs; and completion criteria. Ask for genuinely blocking information early while progressing with independent work. Label proposed choices and unresolved items rather than inventing facts about the learner.

Distinguish professional experience from familiarity with the subject. Do not explain every elementary construct to an experienced audience, and do not assume that experience supplies prerequisites in an unfamiliar domain. Honor an explicit request for exhaustive, book-level instruction: do not substitute a summary, collection of cards, or downloadable implementation for that instruction. Scale a short tutorial or conceptual discussion to its requested scope.

For a substantial hands-on course, give readers a linked prerequisites chapter or section. Derive it from the actual exercises, place required setup before first use, and give each independently prepared tool an observable readiness check. Use [the prerequisites and readiness workflow](references/prerequisites-and-readiness.md) to choose and reconcile versions, write installation and sign-in procedures, and verify the reader's starting state.

Use the [reusable planning and review templates](assets/templates.md) as adaptable authoring aids. Maintain a working requirement-to-content-to-evidence record for substantial work; do not force internal production records into the learner's reading flow.

## Design the progression before filling chapters

Define the final performance, evidence that would demonstrate it, and the capabilities required to reach it. Identify dependencies and plausible intermediate capability states. Separate the reader's understanding, the application's feature state, and the environment's configured state: advancement in one does not prove advancement in the others.

For each meaningful increment, state the entry capability/artifact, newly introduced ideas, prerequisite support, learner activity, resulting artifact, observation or assessment, feedback/recovery route, and exit capability. Justify the sequence in terms of learning and diagnostic value rather than source-file order or a list of APIs. Permit branching, revisiting, and multiple routes when justified; do not force every subject into one linear ladder.

Give the learner an early coherent, observable success where the subject allows it. Do not front-load unrelated architecture or tooling before the first meaningful operation. Introduce necessary background before its first use; defer machinery until it solves an explained problem. Keep the central learning goal distinguishable from incidental application work. When learners need to build both sides of an interface, teach a minimal working counterpart soon after the first observable operation. Return to it when the completed counterpart can demonstrate the final contract.

Control how many unfamiliar ideas change together. Use worked examples, prediction, tracing, explanation, modification, debugging, and increasingly independent construction where appropriate. Explain why support is introduced or withdrawn. Treat named pedagogical methods as options with contextual evidence, not mandatory universal sequences. Consult [research foundations and limits](references/research-foundations.md) when making scholarly claims.

## Produce reconstructable instruction

Make connected explanatory prose the primary medium of a substantial tutorial. Explain background, mechanisms, choices, consequences, and trade-offs where they matter. Use lists for genuine procedures, tables for comparisons, and callouts for specific supplementary points; do not fragment the main explanation into decorative boxes.

Open each chapter or major lesson by connecting the achieved state to the current problem, surveying the work ahead, and explaining its contribution to the learning goals and application. Close with a substantive recap of capability and evidence, the artifact's current state, any remaining limitations, and the next justified step. Supply linked global and local contents where the medium and length warrant them.

For every edit, identify the starting checkpoint, project/file, exact insertion or replacement location, and intended effect. For every UI procedure, name the application and relevant window/control, values to enter, action, expected observation, and likely deviations. Use documented version-specific labels; acknowledge wording variation or unavailable UI verification instead of inventing controls or screenshots.

When a known issue calls for a separate remedy, keep the lesson's normal sequence intact. Link the specific symptom in a compact, visually secondary **Common issues** note near the affected step. Give the remedy enough context to stand alone, including the affected environment, exact symptom, steps, a success check, and a return link where the reader can resume.

Show necessary code within the reading flow, using language-appropriate highlighting, useful comments, numbered captions, and clear file locations. Distinguish complete compilable files, replacements, excerpts, pseudocode, commands, and expected output. Explain significant operations before or after their listing. Identify changed lines when useful, without relying on color alone. Keep an authoritative source for each code artifact and derive repeated listings from it when practical.

Ensure the reader can reconstruct and understand the increment from the tutorial and its stated prerequisites. Use downloads as recovery checkpoints and comparisons, not as repositories of unexplained essential steps. Do not omit required edits merely because the final source happens to compile.

## Teach observation, testing, and debugging alongside implementation

Introduce a manual execution/testing/debugging exercise as soon as meaningful functionality exists. After each substantial feature, target the exercise at the new behavior: prepare inspectable state, state a question, identify the trigger and observation point, predict the result, execute, interpret, and explain recovery.

Supply controlled inputs, environment setup, time/control seams, or other bounded fixtures when reproducibility requires them. Do not ask readers to discover an incidental slow operation, timing race, permission anomaly, or failure accidentally. Keep demonstration-only delays and failure injection explicitly separate from production behavior and deterministic automated tests.

Include automated checks appropriate to the subject and goals, with assertions about meaningful contracts rather than implementation restatements. Define the tested boundary and external dependencies. Treat application fixture restrictions, build/runtime I/O, process integration, host presentation, and user understanding as separate concerns. Rotate client/debugging tools only when requested or pedagogically justified; tool switching is not inherently progress.

When teaching the same task through a GUI and a CLI or through multiple clients, reuse the fixture, inputs, and expected application results. Repeat the relevant success, edge, failure, and recovery cases in each route. Explain where the evidence differs, such as recovery within a persistent connection versus recovery across separate process launches.

## Ground technical claims and educational claims separately

Verify technical behavior against authoritative current documentation, specifications, release notes, source, and the actual tested artifacts. Record applicable versions, environment, and retrieval dates when material. Explain obsolete material or conflicts instead of blending incompatible eras. Cite sources near the explanation they support; a bibliography alone does not substantiate individual claims.

Use relevant primary research for claims about learning effectiveness. State studied populations, tasks, measures, and limits of transfer. Separate research findings, design heuristics, direct observations, and untested proposals. Do not infer learner mastery from a working artifact or infer educational superiority from expert preference, word count, or successful compilation.

Borrow general teaching and typesetting conventions from authorized exemplars when useful, while writing original material. Do not copy publisher prose, code, screenshots, or distinctive layouts. Do not assert examination of unavailable reference works.

## Make HTML tutorials resizable by default

For HTML tutorials and tutorial sites, include scalable typography and the reusable [reader controls](references/reader-resizing.md) by default, unless the user explicitly requests otherwise. Use a body size of `1rem` (normally 16 CSS pixels), relative screen font sizes throughout, and unrestricted native browser zoom. Keep text readable and reflowing within the viewport.

Place a **Text size** selector (75%–300%) and an optional **Pinch adjusts text** switch in the header. Include the switch by default but initialize its mode **off** for a new reader. Remember both choices per tutorial when storage is available. When enabled, use two-finger pinching in the reading area to resize text and reflow prose while keeping the reading-column width responsive to the viewport; preserve single-finger scrolling and the reader's position. Turning the switch off restores ordinary browser pinch behavior in that area.

Read [reader resizing and integration](references/reader-resizing.md) before implementing or revising an HTML delivery. Reuse the bundled HTML/CSS/JavaScript and behavior checks, adapting integration identifiers, preference namespace and visual theme as needed while preserving the behavior contract. Do not replace the component with a CSS transform or claim that relative units alone turn native pinch zoom into text reflow. For PDF, Word, slides and plain chat responses, apply the medium's supported accessibility features; do not invent HTML controls there.

## Deliver rendered documents and media as downloads

- Deliver HTML, Markdown, images, audio, video, PDFs, Office documents, and archives with a **download link**, unless the user explicitly requests a plain-text/source view. Apply this to companion files as well as the main artifact. Keep required inline images visible and provide a separate download link for each original.
- Save through the authorized file workflow first and retain the exact returned file identity. Use the host-supported file attachment/download mechanism, following current link-format requirements. Do not turn an internal Library API endpoint into a user-facing download link: on 2026-11-15 the user reported that this approach in ChatGPT Android failed with "Cross-site file URL requests are not allowed." A route mentioned in tool documentation is not proof that the chat client can open it. Do not reuse that failed route for this client without new evidence of support.
- Do not present an editor/source-preview link as a download, or try to change its behavior by relabeling it, adding an invented query parameter, or adding an HTML `download` attribute to a Markdown link. Preserve the original filename, extension, bytes, and access policy; do not expose signed transfer URLs or credentials.
- Validate file identity and archive integrity before delivery; distinguish a created attachment from a click/download actually observed in the user's client. If the original file opens as source text or a direct route is blocked, provide an ordinary downloadable ZIP attachment containing the original file with its filename and bytes preserved, and explain extraction briefly. State any remaining client limitation instead of promising an untested result. Do not bypass cross-site protection with proxies, invented URL variants, exposed signed transfer links, or public publication.

## Inspect each increment, then inspect the whole

Apply [the editorial and verification gates](references/editorial-and-validation.md) during production. Compare the increment to requirements, trace prerequisites and edits, check source/listing consistency, inspect explanations and observations, and repair defects before building further dependent instruction. Revisit earlier notices and navigation when later work changes their accuracy.

Perform substantive editing for continuity, terminology, grammar, punctuation, transitions, introductions, summaries, and precise expected-versus-observed language. Check professional hierarchy, line length, code readability, accessible contrast, keyboard/navigation behavior, responsive layouts, and offline/print use as appropriate. Respect the user's visualization restrictions and use applicable diagram skills when needed; never replace a requested rendered visual with diagram source.

Run normal supported build/test/execution routes appropriate to the project. Record exact inputs, commands, versions, exits, test counts, warnings, and limits. Label alternative compilation or simulated execution as supplemental evidence. Preserve failures and unexecuted checks; do not call an environment impossible without reasonable supported investigation, or promise background continuation after returning.

For substantial tutorials, reconstruct a representative nontrivial increment from the final rendered instructions and declared prerequisites. Verify the final download from a clean extraction when it is a runnable deliverable. Apply the scope and evidence distinctions in [the editorial gates](references/editorial-and-validation.md). Prefer an independent reviewer with a clean starting artifact when available; disclose if reconstruction was author-performed or simulated. Assess understanding separately through prediction/explanation/transfer tasks. Do not treat an agent reconstruction as human learning-outcome evidence. If using independent agents, provide raw material and a realistic task without expected findings or your diagnosis.

Before delivery, check the full chain of requirements, progression, instruction, artifacts, execution, editorial review, and delivery. Verify links, anchors, source inclusions, checkpoint consistency, archive format and contents, and the final accessible artifact. Preserve existing artifact identity and sharing policy; publish only within the authorized scope through the relevant workflow. State exactly which gates passed and which remain limited. Do not let a polished appearance or passing structural checklist conceal a substantive teaching defect.
