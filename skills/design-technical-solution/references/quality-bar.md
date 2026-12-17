# Technical Solution Quality Bar

Use this as a completion checklist. Include only items applicable to the change, but explicitly state why an important category is not applicable.

## Scope and Evidence

- Objective, user value, acceptance criteria, scope, and non-goals are explicit.
- Current behavior and affected components cite verified source paths and lines.
- Assumptions, open decisions, and dependencies are visible.
- Each material change identifies its impact on existing behavior, callers/consumers, data and scheduled jobs, performance/capacity, compatibility, and release/rollback; a no-impact conclusion cites its basis.

## Design

- Module responsibilities and end-to-end request or event flow are clear.
- Complex component, interaction, state, data, or deployment relationships use the smallest suitable diagram; the diagram matches the proposed design.
- Public and internal contracts define inputs, outputs, validation, errors, and compatibility.
- Data changes define ownership, schema, indexes, migration or backfill, retention, and rollback where relevant.
- Authorization, tenant isolation, sensitive-data handling, and audit requirements are addressed where relevant.
- Transactions, concurrency, retries, idempotency, ordering, and partial failure behavior are addressed where relevant.
- Ordinary low-risk paths are concise; high-risk state changes, cross-system or data consistency, concurrency, failures, recovery, financial or inventory impact have proportionate detail, diagrams, and validation cases.

## Algorithm and Data Integrity (Applicable to comparison, migration, batch, or reconciliation work)

- Define the source and target data universe for every mode, including filters, ownership, and any mutual-exclusivity rule between targets.
- Define a stable boundary for the conclusion: snapshot, migration watermark, high-water mark, or approved freeze window. `SKIP` and tolerance rules must state their scope and cannot silently turn unknown data into a pass.
- Define and handle every result category needed by the acceptance criteria: match, source missing, target extra, duplicate across targets, field mismatch, boundary-excluded, timeout, and terminal failure.
- Compare both directions when the plan claims that the target contains no extra records.
- Persist enough checkpoint state to resume safely, and define the checkpoint write boundary.
- Show the algorithm with a flowchart or sequence diagram when its control flow, modes, or recovery behavior are non-trivial. An architecture overview alone is insufficient.
- Prefer rendering every Mermaid code block with the bundled validator before delivery. Treat parser or renderer errors as release blockers. When renderer dependencies are unavailable, run the bundled Python lightweight checker and report that Mermaid syntax remains unvalidated.

## Feasibility and Consistency

- Derive performance commitments from record count, access pattern, batches, parallelism, rate limits, and fixed waits. The calculation and stated SLA agree.
- Cross-check requirements, diagrams, algorithm, persistence model, exception handling, capacity estimate, acceptance criteria, and rollout gate. Every declared status or result type has an algorithmic producer and a documented disposition.
- Claims about current code, schemas, routing, or production metrics have verified `path:line` evidence; otherwise they are labeled as assumptions or pending confirmation.

## Delivery

- The final technical solution is written to the required Markdown file and delivered as a file link, not only pasted into chat.

- Alternatives identify a recommendation and meaningful trade-offs.
- Code excerpts are short and only clarify a key contract or hard implementation rule; source locations replace implementation dumps.
- Tests cover normal behavior, validation, key edge cases, regression risk, and integration boundaries.
- Metrics, logs, traces, alerts, and operational ownership are specified where production behavior changes.
- Rollout, feature flags, compatibility period, monitoring, and rollback are specified where deployment risk exists.
- Risks, mitigations, and unresolved items have an owner or decision point.
