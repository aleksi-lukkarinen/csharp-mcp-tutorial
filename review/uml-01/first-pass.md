# Independent reading of the agent harness revision

I returned as a separate AI instructional reviewer. This was a targeted recheck of the differences between uml-07 and uml-08. I retained my own prior review for unchanged lessons. I compared the extracted pages and checked that all 56 files in the new ZIP matched the extraction.

## Who handles the proposal?

Before the first diagram, Chapter 1 now describes the input builder and the agent harness separately. The builder assembles the material for the model. The agent harness prepares that input with the builder, checks whether an action is allowed and arranges an approved call. That gives me a reason to follow the fifth arrow all the way to its destination.

At 1120 × 760 in expanded Light view I saw the LLM’s proposal cross the Input Builder column and end at Agent Harness. The step still says permission is required. At step 6 the builder has the declarations. Only at step 7 does the model receive them. The six-item input now supports a statement about the second parameter. The shortened history keeps a count and loses the parameter lists.

In the combined example, I read Agent Harness, MCP Client, Assembly Inspector, Inference Service, Hosted Search and LLM from left to right. At step 12 the inference service has returned the documentation lookup and its answer. The agent harness receives the request for permission to inspect the DLL. The LLM has the definition and still lacks the signatures. A refusal would stop the local call. The app associates an authorized proposal with the MCP client’s request number. The separate response ID can help the service recover earlier items during continuation.

## How the distinction carries into Chapter 21

The host is the application in which the user works. The agent harness manages the turn and the MCP client talks to the server. The LLM provider supplies the inference service. The comparison asks me to record the harness, provider and policy separately from the product build and evidence of execution. This matters when two sessions show the same editor and model. I still need to check which tools were available, which action was approved and which operation actually ran. The host can obtain a model response through its inference API without a server asking the client for generation through MCP Sampling.

## Evidence and recommendation

I checked all 44 steps of the three affected diagrams against their standalone transcripts in Chromium on Linux. I verified the participant order and numbering, and checked that continuing from an earlier response identified two recovered items for the local example and four for the combined example. I also checked the new labels and the direction of the proposal on the separate Introduction page. The reading pages use consistent terminology for the agent harness.

I checked all 105 section citations against the new inventory and updated the affected decisions. I recommend human editorial review. This review used a local test origin and covered instructional text and browser behavior. It does not establish native Windows workflows, physical-device behavior, external product operation, application execution or human learning.
