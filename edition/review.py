"""Bind a separate instructional review to the exact reading copy and rerun execution."""
import argparse
import json
from pathlib import Path
from .assets import data, digest, require
from .verify import verify
from .replay import run

GOALS = {
    "preface": ("scope",),
    "audience": ("starting-point",),
    "reading-guide": ("three-workspaces",),
    "companions": ("recovery",),
    "prerequisites": ("find-active-tool", "update-or-install", "corporate-sign-in", "readiness",
                      "terminal-and-three-verified-profiles", "managed-deployment"),
    "managed-install": ("denial-and-resume",),
    "introduction": ("purpose-and-roles", "context-before-inference", "harness-and-provider",
                     "retrieval-and-memory", "isolation-and-cost", "limits-of-evidence", "route-through-book"),
    "json-rpc": ("correlate-replies", "result-or-error", "notification"),
    "mcp": ("schema-and-call", "capabilities", "stdio-and-lifetime", "other-primitives"),
    "first-server": ("project-creation", "metadata-call", "allowed-data", "registration",
                     "inspector-call", "visual-studio-debugger", "vs-code-debugger", "changed-case",
                     "command-prompt-runs", "powershell-7-runs", "git-bash-runs"),
    "handwritten-requests": ("foreground-and-framing", "compose-from-list", "typed-id",
                             "revision-and-recovery", "process-test-limits"),
    "first-client": ("launch-and-ownership", "catalog-and-call", "debug-both-peers",
                     "postman-cli", "postman-web-and-agent"),
    "handwritten-replies": ("transport-and-streams", "follow-emitted-ids", "fabricated-evidence",
                            "schema-projection", "error-or-timeout", "restore-real-peer"),
    "finding-assemblies": ("keys-and-identities", "refusal-and-recovery"),
    "progress": ("opt-in-and-timing", "observable-work"),
    "cancellation": ("correlate-and-cancel", "verify-survival"),
    "tracing": ("separate-observations", "stdout-failure"),
    "failures": ("distinguish-outcomes", "coverage-and-retry"),
    "resources": ("lost-reply-and-retry", "uri-and-lifetime", "embedded-and-linked"),
    "prompts": ("arguments-and-completion", "provenance-and-consent"),
    "elicitation": ("representations-and-constraints", "continuations-and-capabilities", "decision-or-no-answer"),
    "changes": ("paging-and-revision", "caching-and-subscriptions"),
    "package-history": ("scope-and-target", "missing-versus-absent"),
    "diagnostic-client": ("session-and-command", "test-boundaries", "debug-the-regression"),
    "host-capabilities": ("host-evidence", "app-and-events"),
    "transport": ("http-equivalence", "transport-and-identity"),
    "identity": ("independent-decisions", "synthetic-service", "protected-resource-decisions"),
    "dynamic-tools": ("catalog-revision", "stale-and-refused"),
    "discovery": ("compare-discovery", "measurement-limits"),
    "advanced-shells": ("equivalent-transcripts", "decision-and-failure"),
    "tasks": ("request-and-task-lifetimes", "capability-and-fallback", "checkpoint-and-reconnect",
              "input-and-cancellation", "recovery-limits"),
    "multiple-servers": ("origins-and-contracts", "grant-and-private-cache", "disconnect-and-evidence"),
    "security": ("process-boundaries", "controlled-server", "actual-host-observation", "risk-and-mitigation"),
    "code-mode": ("execution-boundaries", "compare-evidence", "interruption-and-budget"),
}


def template(checksum):
    return {"inventory_sha256":checksum, "author":"", "reviewer":"", "decision":"pending",
            "limits":[], "unresolved_blockers":[], "observations":[
                {"page":p, "goal":g, "section":"", "passage":"", "question_or_action":"",
                 "answer_and_evidence":"", "outside_knowledge":"", "decision":"pending"}
                for p, goals in GOALS.items() for g in goals]}


def norm(s):
    return " ".join(s.split())


def assess(record,docs,checksum):
    require(record["inventory_sha256"]==checksum, "Review is for another edition")
    require(record["decision"]=="recommend review" and record["unresolved_blockers"]==[],
            "Unresolved instructional decision")
    author=record["author"].strip()
    reviewer=record["reviewer"].strip()
    require(bool(author and reviewer and author.casefold()!=reviewer.casefold()),
            "Identify separate author and reviewer roles")
    required={(p,g) for p,goals in GOALS.items() for g in goals}
    for entry in record["observations"]:
        key=(entry["page"],entry["goal"])
        require(key in required, "Unknown or duplicated review goal")
        required.remove(key)
        for field in ("section","passage","question_or_action","answer_and_evidence","outside_knowledge"):
            require(norm(entry[field]),"Incomplete review field "+str(key)+" "+field)
        require(entry["decision"]=="supported", "Instruction missing for "+str(key))
        doc=docs[key[0]+".html"]
        heading=doc.get_element_by_id(entry["section"])
        require(heading.tag=="h2","Cite a section heading ID")
        paragraphs=[]
        for s in heading.itersiblings():
            if s.tag=="h2":
                break
            paragraphs.append(s.text_content())
        require(norm(entry["passage"]) in norm(" ".join(paragraphs)), "Unsupported citation "+str(key))
    require(not required,"Missing assessment "+str(required))


def main(candidate,record,draft,evidence=None):
    site=candidate/"site"
    docs=verify(site,candidate/"reading-copy.zip")
    checksum=digest(site/"inventory.json")
    if draft:
        with record.open("x",encoding="utf-8") as file:
            json.dump(template(checksum),file,indent=2,ensure_ascii=False)
        return
    require(data(site/"inventory.json")["mode"]=="review", "A partial proof cannot pass")
    assess(data(record),docs,checksum)
    require(run(candidate,evidence=evidence), "Real server check required")
    print("Record and evidence locations checked. Human assessment pending. Publication disabled.")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("candidate",type=Path)
    cli.add_argument("record",type=Path)
    cli.add_argument("--template",action="store_true")
    cli.add_argument("--evidence",type=Path,help="New directory for both direct reconstruction reports")
    args=cli.parse_args()
    main(args.candidate,args.record,args.template,args.evidence)
