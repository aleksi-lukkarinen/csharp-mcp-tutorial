# Assembly Inspector production

The approved [plan](course/assembly-inspector-course-plan.html) remains the contract. Work proceeds on `course/production` from `e515c91a700767a9fe68e2b646fdb5f6417fbdb4` (local `work`, verified `origin/main` and HEAD, https://github.com/aleksi-lukkarinen/csharp-mcp-tutorial.git). The original seed and its pilot instructions remain historical. No merge to main.

**START** builds the public fixture, supplied adapter and local file policy. Run `dotnet build Inspector.slnx` then `dotnet test --solution Inspector.slnx --no-build --output Detailed`. START is 5cc2a23. The single search tool now passes all eight tests. Next add the minimal client. See [production evidence](evidence/README.md).
