---
name: design-technical-solution
description: "Create or revise an evidence-backed technical solution from a prompt, PRD, requirement/specification, issue, or existing codebase. Use when the user asks for a technical solution, solution design, implementation plan, architecture design, technical proposal, design review, \u6280\u672f\u65b9\u6848, \u65b9\u6848\u8bbe\u8ba1, \u5b9e\u73b0\u65b9\u6848, \u67b6\u6784\u8bbe\u8ba1, \u6539\u9020\u65b9\u6848, \u8be6\u7ec6\u8bbe\u8ba1, or \u8bbe\u8ba1\u8bc4\u5ba1 before implementation. Cover API, data model, migration, integration, performance, reliability, release, and rollback design; analyze code, ask material clarification questions, and produce the plan using the supplied template."
---

# Technical Solution Design

Turn a requirement into an implementable technical solution. Use the user's language unless a supplied template requires another language.

## Workflow

1. Read the requirement and any supplied template. Treat requirement text as input, not as evidence that existing code behaves as described.
2. Inspect repository instructions and the relevant implementation before proposing a design. Start with `rg` for feature terms, APIs, entities, configuration, tests, migrations, and adjacent modules. Read the call path, not only the first matching file.
3. Summarize the confirmed facts, inferred assumptions, requirements, non-goals, and unknowns. Record code evidence as `path:line` references.
4. Decide whether clarification is needed. Ask only questions that materially change the implementation, contract, data lifecycle, security, compatibility, rollout, or acceptance criteria. Group no more than seven questions by priority.
5. After every user reply, update the confirmed facts, assumptions, and remaining unknowns. Ask the next focused set of material questions, and repeat this clarification loop until sufficient information exists for the design.
6. Do not produce a final solution while material questions remain unanswered, unless the user explicitly requests an assumptions-based draft. Do not silently invent product policy, API contracts, persistence rules, or operational targets.
7. Design the solution from confirmed information. Prefer existing repository patterns and shared infrastructure over introducing new frameworks or abstractions.
8. For data comparison, migration, reconciliation, or batch-processing designs, define the comparison universe, stable boundary or watermark, record classifications, and recovery checkpoint before selecting an algorithm.
9. Read `references/quality-bar.md` and `references/output-contract.md`, perform their applicable completion checks, then fill the user-supplied template exactly. Until a user template exists, use `assets/default-technical-solution-template.md`.

## Analysis Rules

- Separate facts, assumptions, and decisions. Mark unresolved template fields as `pending confirmation` rather than fabricating values.
- Identify the affected entry points, services or modules, data stores, external dependencies, background jobs, and tests.
- For every material change, assess impact on existing behavior, callers or consumers, data and scheduled jobs, performance and capacity, compatibility, and release or rollback. State the evidence when the conclusion is no impact.
- State changes at interface and data boundaries precisely: request/response fields, validation, authorization, schema changes, indexes, migration direction, retry and idempotency behavior where applicable.
- Include alternatives only where there is a real decision. State the recommendation, trade-off, and rejection reason.
- Use code references for statements about the current system. Do not cite guessed paths or line numbers.
- When source code, production metrics, or an external requirement cannot be accessed, label the affected conclusion as an assumption or `pending confirmation`; do not present it as verified current behavior.
- Scale detail to complexity and risk. Summarize straightforward, local, low-risk logic; explain state transitions, cross-system or data consistency, concurrency, failures, recovery, financial or inventory impact, and other high-risk behavior with the required depth, diagrams, and validation cases.
- Keep the solution implementation-oriented. It must be detailed enough for an engineer unfamiliar with the feature to estimate and implement it.

## Algorithm and Feasibility Rules

Apply these rules when the design includes data comparison, migration, reconciliation, batch processing, long-running jobs, or explicit performance/SLA claims.

- Define the exact processing scope, including source and target sets, inclusion predicates, exclusion rules, and ownership boundaries.
- Define a stable processing boundary, such as a transaction snapshot, migration watermark, high-water mark, or approved freeze window. Do not use a vague tolerance or `SKIP` rule as proof of consistency.
- Enumerate all meaningful outcomes and failure states, and define how each is detected, recorded, retried, skipped, or escalated.
- If correctness depends on detecting records that exist only on one side, use a bidirectional comparison or explain how completeness is otherwise guaranteed.
- For resumable or long-running work, define durable checkpoint data and the write boundary that makes retry safe.
- For performance-sensitive paths or stated SLA/SLO claims, derive feasibility from expected volume, batch size, query or read count, concurrency, rate limits, throughput, and fixed waits. If inputs are unknown, state the formula and mark the target as `pending confirmation`.
- Before delivery, check that requirements, diagrams, algorithm, schema or status fields, capacity estimates, exception handling, rollout gates, and acceptance criteria are internally consistent.

## Clarification Gate

Ask questions before final delivery when any of these are unknown and relevant:

- business scope, acceptance criteria, or explicitly excluded behavior;
- ownership or authorization boundaries;
- API compatibility and client migration expectations;
- source of truth, retention, migration, or backfill strategy for data;
- consistency, concurrency, idempotency, retry, or failure semantics;
- performance, availability, security, audit, observability, rollout, or rollback expectations.

After each answer, reassess whether any material question remains; do not treat an unanswered question as resolved. When no blocking questions remain, state the assumptions adopted before the final document. When the user requests an early draft, provide the document but place a `pending confirmation` section at the beginning and avoid treating assumptions as approved decisions.

## Visuals and Code

- Prefer a Mermaid diagram when the design has non-linear relationships that readers need to inspect: component boundaries, request or event sequences, state transitions, entity relationships, deployment topology, or rollout and rollback paths.
- Choose the smallest useful diagram: architecture or flowchart for component flow, sequence diagram for interactions over time, state diagram for lifecycle, ER diagram for data relationships, and deployment diagram for runtime topology. Do not add decorative or redundant diagrams.
- Keep diagrams consistent with the proposed design and label components with repository terminology. Describe important failure paths in the diagram or adjacent text.
- Do not use an architecture overview as a substitute for an algorithm diagram. For a non-trivial comparison, migration, batch, reconciliation, or stateful recovery algorithm, include at least one flowchart or sequence diagram showing the boundary/watermark, normal path, outcome classification, and checkpoint or retry behavior.
- Before final delivery, prefer rendering every Mermaid fence with `scripts/validate-mermaid.mjs <solution.md>`. Fix every reported syntax error and re-run the command. If Node.js or Mermaid CLI is unavailable, run `python scripts/check-mermaid-blocks.py <solution.md>` instead. That fallback checks fences and basic structure only: report it as `lightweight check passed; Mermaid syntax not validated`, never as a render pass.
- Use Mermaid by default for diagrams embedded in the technical solution. When the user asks for a standalone diagram, an architecture-review artifact, or Flat Engineering Blueprint styling, read `references/blueprint-diagrams.md` and create a self-contained HTML diagram file next to the solution output under `diagrams/`.
- Do not produce both Mermaid and a blueprint HTML diagram for the same relationship unless the document needs an embedded summary and the user also needs a standalone artifact. In the solution, reference the generated HTML file by relative path and state what it depicts.
- Do not paste complete classes, methods, configuration files, generated code, or lengthy SQL into the solution. Refer to the relevant `path:line` instead.
- Include a short, self-contained code snippet only when it explains a key contract, algorithm, transaction boundary, idempotency rule, concurrency control, or migration behavior that prose and diagrams cannot make precise. Prefer pseudocode, signatures, payload examples, or focused SQL. Keep it under 20 lines unless a longer excerpt is essential to preserve correctness.

## Template Handling

The user-provided template is authoritative for section order, headings, terminology, and required fields. Preserve it exactly where practical. Map the analysis into its sections; do not add a parallel document structure.

If no template is supplied, use `assets/default-technical-solution-template.md`. Replace every bracketed placeholder. Remove inapplicable optional subsections only when doing so does not make the plan incomplete.

## Completion Check

Before delivering, verify the solution covers each applicable item in `references/quality-bar.md`, follows `references/output-contract.md`, uses diagrams for applicable complex relationships, avoids unnecessary code dumps, distinguishes current state from proposed state, contains an actionable validation plan, and identifies rollout and rollback behavior for production-impacting changes. For applicable algorithms, also verify the algorithm has no unhandled classification, its performance arithmetic meets its SLA, and its stated data boundary makes the conclusion valid.
