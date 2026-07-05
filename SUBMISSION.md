# Suggested Submission

## Title

Public Evidence Adjudicator: reusable GenLayer primitive for agent dispute resolution

## Notes / Description

Public Evidence Adjudicator is a standalone GenLayer Intelligent Contract for resolving agent, bounty, grant, and service disputes from public evidence. A claimant opens a case with acceptance criteria, a respondent address, and an evidence URL. Validators fetch the evidence, ask an LLM for constrained JSON, then accept the leader result only when an independent validator agrees on the ruling, source availability, and a bounded confidence band. The contract stores clear case state in GenLayer storage types, rejects malformed LLM output, treats public evidence as untrusted prompt-injection surface, and keeps prose reasoning out of equivalence checks. It is designed as a reusable adjudication primitive rather than a one-off demo.

## Evidence URL

Use the GitHub repository URL after publishing this folder.

