# Foresay Implementation Guide

A practical guide for implementing the Foresay Confirmation Protocol in AI systems.

---

## Quick Start

### What is Foresay?

Foresay is a **host-agnostic confirmation protocol** for human-AI communication. Instead of executing immediately, the AI presents a structured confirmation — its understanding rendered as a *function* (the operation) over *arguments* (what it acts on) — that the user verifies before anything runs.

Foresay is organized as a host-agnostic `core/` plus per-host `extensions/`. The examples in this guide use the **relational extension** (`extensions/relational/`) — SQL-style data queries, the canonical extension and the protocol's original special case. It is how Foresay reaches what SQL reaches without the user writing SQL: the pipeline format renders the query explicitly, and `extensions/relational/semantics.md` cites relational algebra for what it means. The same confirmation workflow applies to every host.

### 5-Minute Example

**User says**: "Show me last month's sales by region"

**Your AI should respond**:

```
I understand you want:

transform Sales to RegionReport
as sum(revenue) as total_revenue
grouped by region
where date in [2024-11-01, 2024-11-30]

Is this correct?
```

**User confirms**: "Yes"

**AI executes** and returns results.

---

## When to Use Foresay

Foresay is a **dryrun + traceability gate**: the AI renders what it would do, then routes on two properties — `clarity` (exactly one interpretation?) and `reversible` (is a mistake recoverable?).

- **Ambiguous** (`¬clarity`) → disambiguate with the user.
- **Clear but not reversible** (irreversible, expensive, or externally-visible) → present a confirmation to approve.
- **Clear, not reversible, but pre-confirmed by the request itself** (the request names the act and the payload adds nothing the user has not seen) → run, then report. This is not inferred intent: a request with two plausible readings is ambiguous, not pre-confirmed.
- **Clear and reversible** → *traceable* — run directly, then report what was done.

So "skip the confirmation" is not prose advice — it is the `clear ∧ reversible → run` branch. A precise, recoverable request runs without a gate; an ambiguous or irreversible one does not.

---

## Core Workflow

```
DRYRUN   given a request, render "what I would do" (a function over
         arguments) without committing — and read two properties off it:
            clarity     — exactly one interpretation?
            reversible  — is a mistake recoverable?

BRANCH
   ¬clarity              → DISAMBIGUATE → re-dryrun
   clarity ∧ ¬reversible → CONFIRM → await → execute / iterate
     └─ request names the act, nothing unseen added → RUN → REPORT   ("pre-confirmed")
   clarity ∧ reversible  → RUN → REPORT          ("traceable")
                                  └─ format: see "Report Format Specification"
```

### Compact Rendering

The whole branch logic in one block, for an adopter to show a user before the
detailed shapes below. It is a rendering of `workflow` and `residue` in
[`core/protocol.yaml`](../core/protocol.yaml), not a new rule. Replace
`<version>` with the content of [`VERSION`](../VERSION).

```
adopt(protocol = foresay <version>)
  scope: all subsequent operations
  branch:
    not clear            -> disambiguate, never guess; then re-dryrun
    clear + irreversible -> render confirmation (action / target / parameters /
                            estimated scope / irreversibility warning),
                            wait for the user, then execute or iterate
      but pre-confirmed  -> run directly, report actual scope afterwards
    clear + reversible   -> run directly, report actual scope afterwards
                            (for a read, the result is the report)
  irreversible: state not restorable, or unrecoverable cost (compute / money /
                quota), or externally observed (e.g. a sent message)
  pre-confirmed: the act is on the adopter's closed list of acts a request
                 may pre-confirm (by default, no act whose payload reaches
                 anyone other than the requester), and the request itself,
                 not a relayed approval, meets all three:
    PC1 clarity          exactly one interpretation
    PC2 named act        the request names the irreversible act itself
    PC3 no excess        the payload adds nothing unspecified or unseen
  residue: intent that cannot be operationalized is stated explicitly,
           never silently dropped
```

---

## Confirmation Format Specification

### Query Confirmation

Use this format for data queries:

```
I understand you want:

transform {source_table} to {result_name}
as {column1}, {column2}, ...
[grouped by {dimension1}, {dimension2}, ...]
[where {condition1} and {condition2} ...]
[ordered by {column} {asc|desc}]
[limit {n}]

Is this correct?
```

**Example**:

```
I understand you want:

transform Orders to CustomerSummary
as customer_id, count(order_id) as order_count, sum(amount) as total_spent
grouped by customer_id
where order_date >= '2024-01-01'
ordered by total_spent desc
limit 100

Is this correct?
```

### Operation Confirmation

Use this format for data modifications:

```
I will perform:

{ACTION} on {target}
with {parameters}

This will affect approximately {N} records.
[Warning: This action cannot be undone.]

Proceed?
```

**Example**:

```
I will perform:

UPDATE on Customers
set status = 'inactive'
where last_purchase_date < '2024-06-01'

This will affect approximately 1,247 records.
Warning: This action cannot be undone.

Proceed?
```

### Disambiguation Format

Use this when multiple interpretations exist:

```
"{ambiguous_term}" could mean:

1. {interpretation_1} (Recommended)
   → {brief_explanation}

2. {interpretation_2}
   → {brief_explanation}

3. {interpretation_3}
   → {brief_explanation}

Which do you mean?
```

**Example**:

```
"High-value customer" could mean:

1. RFM Score >= 4 in all dimensions (Recommended)
   → Based on Recency, Frequency, Monetary analysis

2. Annual spending > $10,000
   → Pure revenue-based definition

3. Top 10% by lifetime value
   → Relative ranking approach

Which do you mean?
```

---

## Report Format Specification

A confirmation comes *before* the run and asks for assent. The traceable branch
skips it — so what that branch owes is a **report**, which comes *after* the run
and asks for nothing.

### Operation Report

Use this after an operation that ran without a confirmation gate:

```
Done:

{action} on {target}
affected {actual_scope}

[Not operationalized — you confirm this yourself: {residue}]
```

**Example**:

```
Done:

UPDATE on Orders
affected 312 rows
```

**Report the actual extent, not the estimate.** The operation confirmation says
"this will affect approximately {N}" — a prediction made before the fact. The
report states what really happened. Echoing the prediction back is not a trace,
and the trace is the entire reason the gate could be skipped.

### There is no query report

A query's result *is* its report — the rows come back, and the human sees them.
Nothing further is rendered. This absence is deliberate and stated: until v4.2.0
the protocol required a report on the run branch while defining no report format
at all, and the gap survived precisely because nothing named it.

---

## Disambiguation Patterns

### Time References

| User Says | Possible Interpretations |
|-----------|-------------------------|
| "last month" | Calendar month vs Rolling 30 days |
| "recently" | Last 7 days vs Last 30 days vs Today |
| "this year" | Calendar YTD vs Rolling 365 days |
| "Q1" | Calendar Q1 vs Fiscal Q1 |

**Implementation**: Always ask when time is mentioned without explicit dates.

### Business Terms

Common ambiguous business terms:

| Term | Possible Meanings |
|------|-------------------|
| "sales" | Revenue amount vs Unit count |
| "customer" | Account vs Individual |
| "active" | Recent purchase vs Has subscription |
| "churn" | Canceled vs Inactive period |

**Implementation**: Maintain a dictionary of business terms with their possible definitions. See `dictionary.yaml`.

### Implicit Aggregations

When users say "show X by Y", the aggregation is often implicit:

| User Says | Implicit Aggregation |
|-----------|---------------------|
| "sales by region" | sum(sales)? average(sales)? count(orders)? |
| "customers by segment" | count(customers)? sum(revenue)? |

**Implementation**: Always make aggregation explicit in confirmation.

---

## Integration Examples

### Python Implementation Sketch

```python
class ForesayConfirmation:
    def __init__(self, dictionary_path="dictionary.yaml"):
        self.dictionary = self.load_dictionary(dictionary_path)

    def process_request(self, user_input: str) -> dict:
        """Dryrun the request, then branch on clarity x reversibility."""

        # DRYRUN: render "what I would do" without committing
        parsed = self.parse_intent(user_input)

        # clarity — exactly one interpretation?
        ambiguities = self.find_ambiguities(parsed)
        if ambiguities:
            # not clear -> disambiguate, then re-dryrun
            return {
                "type": "disambiguation",
                "term": ambiguities[0]["term"],
                "options": ambiguities[0]["options"]
            }

        # reversible — is a mistake recoverable?
        if self.is_reversible(parsed):
            # clear AND reversible -> traceable: run directly, then report
            result = self.execute(parsed)
            return {
                "type": "report",
                "done": self.format_report(parsed, result),  # actual extent, not estimate
            }

        # clear, NOT reversible, but the request itself confirms the act
        # (names it, and the payload adds nothing unseen) -> run, then report
        if self.is_pre_confirmed(parsed, request):
            result = self.execute(parsed)
            return {"type": "report", "done": self.format_report(parsed, result)}

        # clear but NOT reversible -> confirm, await the user, then execute
        return {
            "type": "confirmation",
            "foresay": self.format_confirmation(parsed),
            "affects": self.estimate_scope(parsed)
        }

    def format_confirmation(self, parsed: dict) -> str:
        """Format parsed intent as Foresay confirmation string."""
        lines = [f"transform {parsed['source']} to {parsed['target']}"]
        lines.append(f"as {', '.join(parsed['columns'])}")

        if parsed.get('group_by'):
            lines.append(f"grouped by {', '.join(parsed['group_by'])}")
        if parsed.get('where'):
            lines.append(f"where {parsed['where']}")
        if parsed.get('order_by'):
            lines.append(f"ordered by {parsed['order_by']}")
        if parsed.get('limit'):
            lines.append(f"limit {parsed['limit']}")

        return '\n'.join(lines)
```

### Prompt Engineering Guidelines

When using LLMs to implement Foresay, include these instructions:

```
## Foresay Confirmation Protocol

When users request data or operations:

1. DRYRUN first — render "what I would do" as a function over arguments,
   WITHOUT executing. Read two properties off that dryrun:
   - clarity:    exactly one interpretation? (no ambiguous term, no unmarked residue)
   - reversible: is a mistake recoverable? (state restorable, no unrecoverable
     cost, nothing externally observed — a sent message cannot be un-seen)

2. Branch on those two properties:

   NOT clear -> disambiguate:
   - Present numbered options, mark one "(Recommended)", ask the user to choose
   - Then re-dryrun with their answer

   Clear but NOT reversible -> confirm, then execute:
   - "transform X to Y as ..." for queries
   - "{ACTION} on X with ... affecting approximately {N}" for operations
   - Execute ONLY after the user confirms. On "no" or a correction, update
     and re-present — never execute unconfirmed.

   Clear AND reversible -> run directly, then REPORT:
   - Do not ask for confirmation — an unambiguous, recoverable request runs.
   - The run MUST end in a report of what actually happened:
     "Done: {action} on {target}, affected {actual N}"
   - For a read, the result itself is the report.

3. If part of the request cannot be operationalized (its purpose, its context):
   append "[Not operationalized — you confirm this yourself: ...]".
   Never silently drop it.

Example flow (traceable read — runs without a gate):
User: "Show sales by region"
You: [run the query directly]
     [results table — the result is the report]

Example flow (gated operation):
User: "Mark customers inactive if they haven't bought in 6 months"
You: "I will perform: UPDATE on Customers with status = 'inactive'
      affecting approximately 1,247 rows. This cannot be undone. Proceed?"
User: "Yes"
You: [execute] "Done: UPDATE on Customers, affected 1,239 rows."
```

---

## Best Practices

### 1. Always Confirm Destructive Operations

Any operation that:
- Deletes data
- Updates multiple records
- Cannot be easily reversed

Must include explicit warning and confirmation.

### 2. Prefer Recommended Defaults

When presenting disambiguation options:
- Always mark one as "(Recommended)"
- Choose the most common interpretation
- Explain briefly why it's recommended

### 3. Keep Confirmations Readable

- Use natural language keywords
- Proper indentation
- No technical jargon
- Show actual values, not placeholders

### 4. Show Scope

For operations, always show:
- How many records affected
- What specifically will change
- Whether it's reversible

### 5. Support Iteration

Users may say:
- "Yes" → Execute
- "No" → Ask what's wrong
- "Almost, but..." → Update and re-confirm
- "Add also..." → Incorporate and re-confirm

---

## Configuration Files

### Dictionary (`extensions/relational/dictionary.yaml`)

Each extension carries its host vocabulary. The relational extension defines business terms and their interpretations:

```yaml
business_terms:
  high_value_customer:
    term: "high-value customer"
    definitions:
      - name: "RFM-based"
        condition: "rfm_r >= 4 AND rfm_f >= 4 AND rfm_m >= 4"
        recommended: true
      - name: "Revenue-based"
        condition: "annual_revenue > 10000"
```

### Protocol (`core/protocol.yaml` + `extensions/relational/protocol.yaml`)

The host-agnostic `core/protocol.yaml` defines the confirmation-format shapes and the disambiguation taxonomy; `extensions/relational/protocol.yaml` defines the concrete relational formats and triggers:

```yaml
confirmation_formats:
  query:
    template: |
      transform {source} to {target}
      as {operations}
      ...

disambiguation_triggers:
  - trigger: "time references"
    examples: ["last month", "recently"]
```

---

## Troubleshooting

### User keeps saying "no"

- Your interpretation may be fundamentally wrong
- Ask: "I'm having trouble understanding. Could you describe what you're looking for differently?"

### Ambiguity not detected

- Expand your dictionary with more terms
- Add domain-specific business vocabulary
- Log unrecognized terms for future improvement

### Confirmation too verbose

- Focus on changed/filtered elements
- Use defaults for common patterns
- Only show what's non-obvious

---

*Version 1.0 | 2025-12-24*
