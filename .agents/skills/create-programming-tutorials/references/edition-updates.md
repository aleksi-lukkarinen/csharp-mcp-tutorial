# Revising and releasing a tutorial edition

Use this workflow when a baseline changes, an existing tutorial is regenerated, or a hosted edition is replaced. Use the portions that apply to the request. Keep the reader's intended performance, required depth, and published scope explicit.

## Inventory the edition and its dependencies

Recover the canonical manuscript, implementation, checkpoint projects, fixtures, supporting assets, publication configuration, verification records, and current download. Use the authoritative source and actual delivered edition to establish what readers have. Keep the editable sources distinct from the rendered site and downloadable bundle.

Identify the baseline components that can change independently. Typical components include the language and runtime target, build tools, protocol or file format, libraries, test runner, manual hosts, and authoring tools. Check compatibility and current releases against primary sources. For a moving target such as the latest release, document when it was checked and which release channel the edition uses. Record the versions selected for publication and the versions that actually ran. Record relevant resolved dependencies when those affect reproducibility. Check that a framework or package is used as intended by inspecting the project declaration and execution evidence.

## Carry changes through the teaching progression

Review each affected stage against its intended learner performance. Update prerequisite instructions, code, imports, arguments, package references, outputs, environment variables, launch targets, screenshots, exercise fixtures, and troubleshooting claims wherever the baseline affects them. Update earlier checkpoint projects and later examples that reuse the same feature, including alternate clients. Check the home page, chapter summaries, linked references, download documentation, and edition labels alongside the main prose.

Check the new baseline against the reader's installation and readiness steps before replaying the affected exercises. For a reader-reported issue, record the affected product, version, environment, symptom and observed workaround. Distinguish a reproduced observation from a vendor-confirmed diagnosis, and state separately what a screenshot, command result, or successful published deployment establishes.

Use version-specific official documentation or source for behavior that changed. When a dependency fixes a problem previously handled by the example, verify the new behavior before removing the workaround. Revise the rationale, earlier checkpoints, final program, tests, and exercises together. Explain which older behavior or recipe is historical and why readers on the current baseline can follow the revised path. Exercise each compatibility route that the new edition claims to support when tools allow. Preserve useful historical evidence with its edition and scope.

Verify each revised increment through its learner-facing flow. Keep complete code available at the point it matters. Reconstruct a representative sequence of incremental edits from the rendered instructions, using the declared starting state. Check a normal invocation and its expected observation with the rebuilt artifact. Repair omissions where the learner encounters them.

## Release the candidate you verified

Identify the code, manuscript, and generated output for the release candidate. Derive listings from canonical files where practical and compare visible, copied, and downloadable code where those representations are provided. Treat project versions, expected outputs, capability statements, and source links as consistency checks across the pages and package. Keep the normal runner, actual host exercises, in-process tests, simulated observations, and manual procedures distinct in the verification record.

Use the final download as a learner would. Check the archive's structure, integrity, required files, offline links, and extraction into a clean location. Replay the documented build and test path for a substantial runnable course. Preserve any failure from this replay and repeat the affected evidence after a repair. Rebuild and re-verify the actual release candidate before publishing. Record its exact identity or digest when the same file is served, saved, and supplied in more than one place.

Treat the hosting package and learner download as separate deliverables when the platform uses different formats. Check that the package used for a hosted release contains the exact intended download and correct chapter files. After publication or saving, use the platform's confirmed deployment, file identity, or a verified download to establish what was delivered. Limit claims about browser, mobile, sign-in, and offline behavior to surfaces actually checked.

## Update or replace a hosted edition

Prefer updating the existing site in place. Verify its live identity, address, title, access policy, current edition, and usable authoring sources. Check the page titles and descriptions in the generated content and the separate description or metadata fields managed by the host. Edit each requested field through a supported operation and verify what the host reports. If a field cannot be edited, tell the user which field is blocked. A content deployment alone establishes only the content change.

If replacement is needed, determine whether the current address can be retained before changing anything that could release it. Ask the user to decide if the replacement may require a new address. When replacement is authorized, prepare and verify it before retiring the original where the service permits. Preserve the intended audience and confirm the new live address, title, description, chapter content, and download. Preserve the editable manuscript, source, build and test configuration, teaching checkpoints, assets, and useful verification materials in a durable location that survives retirement.

Ask before every permanent tutorial-site deletion. At the irreversible step, identify the exact site by its address or slug as well as its displayed title. State which hosted versions and site data the action will remove, and identify the verified replacement and preserved authoring material when applicable. Obtain confirmation for that deletion at the time of the action. Verify the outcome for the original site and the continuing availability of the replacement. Use supported owner authentication and keep credentials out of the release record.
