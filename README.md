# Public Evidence Adjudicator

A standalone GenLayer Intelligent Contract primitive for resolving agent, bounty,
grant, and service disputes from public evidence.

The contract is intentionally contract-only. It is designed for the GenLayer
**Intelligent Contracts** contribution category, where reviewers look for clear
state design, meaningful consensus logic, reusable primitives, and tests rather
than a full application shell.

## What it does

`PublicEvidenceAdjudicator` lets a claimant open a case with:

- a human-readable obligation or acceptance criteria
- a respondent address
- one public evidence URL
- a stable case id chosen by the caller

Anyone can then call `adjudicate(case_id)`. GenLayer validators fetch the public
evidence, ask an LLM for a constrained JSON ruling, and accept the leader result
only if an independent validator reaches the same ruling, source-availability
status, and a nearby confidence score.

Possible rulings:

- `FULFILLED`
- `BREACHED`
- `INCONCLUSIVE`

## Why this uses GenLayer

This is not a deterministic storage demo. It depends on judgment over messy
public evidence: bounty deliverables, grant milestones, agent commitments, and
service-level promises often require interpreting natural-language criteria
against web-accessible facts. GenLayer's value here is consensus over meaning,
not exact bytes.

## Consensus design

The nondeterministic work is isolated inside `leader_fn`:

1. Fetch public evidence with `gl.nondet.web.get`.
2. Ask an LLM for strict JSON via `gl.nondet.exec_prompt(..., response_format="json")`.
3. Normalize aliases and validate output shape.

The validator function:

- rejects non-`gl.vm.Return` leader results
- rejects malformed reports
- re-runs the same evidence and LLM workflow independently
- requires exact agreement on `ruling`
- requires exact agreement on whether the source was available
- allows only a bounded confidence difference
- ignores prose differences in `reason`

This follows GenLayer's recommended pattern for LLM/web results: use custom
`run_nondet_unsafe` validation rather than `strict_eq` on inherently variable
outputs.

## Project layout

```text
contracts/
  public_evidence_adjudicator.py
tests/
  direct/
    test_public_evidence_adjudicator.py
tools/
  static_checks.py
gltest.config.yaml
requirements.txt
SUBMISSION.md
```

## Run locally

Install the GenLayer developer tools:

```bash
pip install -r requirements.txt
```

Run the contract linter:

```bash
genvm-lint check contracts/public_evidence_adjudicator.py --json
```

Run direct-mode tests:

```bash
pytest tests/direct/ -v
```

Run the lightweight local static checks without GenLayer packages:

```bash
python tools/static_checks.py
```

## Deployment path

After lint and direct tests pass, validate with a GenLayer runtime:

```bash
glsim --port 4000 --validators 5
gltest tests/integration/ -v -s
```

For Studio or testnet deployment, use the current GenLayer CLI docs and inspect
the deployed schema before wiring any frontend or backend integration.

