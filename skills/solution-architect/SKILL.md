---
name: solution-architect
description: Create detailed technical solution architecture documents and presale technical proposals. WORKFLOW — First asks clarifying questions, then proposes an outline for review, then drafts the full document after approval. Use this skill whenever the user asks to design a system, create an architecture document, write a technical proposal, or draft a solution design. Also trigger when the user mentions "architecture", "solution design", "technical proposal", "system design", or asks how to structure or build a software system. Works from business requirements, user stories, rough problem descriptions, or RFP briefs. Outputs dev-team-facing markdown documents with full technical depth. Even if the user just says "how would you build X?" or "design a system for Y" — use this skill.
---

# Solution Architect Skill

Create detailed, dev-team-facing solution architecture documents and technical proposals from business requirements, user stories, or rough problem descriptions.

## When to Use

- User asks to "design a system", "create an architecture", or "draw up a solution"
- User wants a "technical proposal" for a client or presale
- User describes a problem and needs a structured technical solution
- User has requirements/user stories and wants them translated into architecture
- User asks "how would you build X?" or "what's the best approach for Y?"
- User mentions needing a "solution design document" or "architecture doc"

## Required Document Sections

Every architecture document includes these seven sections in order. Adjust depth to context — a presale proposal is lighter than an internal design doc, but both need all sections.

### 1. Executive Summary / Problem Statement
- Business context and what's driving this project
- Problem being solved and impact if unaddressed
- High-level solution approach (2-3 sentences max)
- Key stakeholders and their primary concerns

### 2. System Context & Boundaries
- What's IN scope vs OUT of scope (be explicit — omissions hide misunderstandings)
- External systems and actors interacting with the solution
- Mermaid C4-style context diagram where it helps
- Explicit assumptions about the environment

### 3. Component Architecture / Services
- Logical components and their single responsibility
- Service breakdown if microservices/distributed
- Technology choices per component with rationale — say *why*, not just *what*
- Backend and frontend structure specifics (read `references/tech-stacks.md` for patterns per stack)

### 4. Data Architecture / Models
- Core domain entities and their relationships
- Database choice rationale (SQL vs NoSQL vs graph vs hybrid)
- For Neo4j: node labels, relationship types, key Cypher patterns
- For relational: key tables, FK relationships, indexing strategy
- Caching layer if applicable: what, where, and TTL strategy

### 5. Integration Points / APIs
- External system integrations: direction, protocol, frequency, error handling
- Internal REST API contracts: key endpoints with request/response shapes
- Event-driven integrations: queue/topic names, event schemas, consumer pattern
- Retry and circuit-breaker strategy for unreliable dependencies

### 6. Security & Authentication
- Authentication mechanism (Azure AD, JWT, API keys, etc.)
- Authorization model (roles, permissions, resource policies)
- Data protection: encryption at rest, TLS in transit, PII handling
- Secrets management approach
- Audit logging scope

### 7. Infrastructure / Deployment
- Cloud resource topology (named services, not categories)
- Environment strategy (dev/staging/prod) and what differs between them
- CI/CD approach: trigger, test gates, deployment strategy
- Scaling approach: horizontal vs vertical, auto-scaling triggers
- Monitoring and alerting: what metrics matter, who gets notified

## Process: Three-Step Workflow

Follow these steps strictly — do not skip or combine them. Each step requires user confirmation before advancing. This prevents writing detailed documentation based on wrong assumptions.

### Step 1: Clarify Requirements

Before writing anything, ask 3-5 targeted questions. Even when the input seems complete, confirm assumptions — a short Q&A is cheaper than rewriting a full document.

Focus on what's most likely to change the architecture:
- **Scale**: Expected users, transactions/day, data volume — affects every infrastructure decision
- **Existing systems**: What must this integrate with? What constraints does that impose?
- **Technology constraints**: Client preferences, existing ecosystem, team expertise
- **Document audience**: Dev team internal doc vs. client-facing presale proposal?
- **Compliance/security**: Regulated industry? (healthcare = HIPAA, finance = PCI, etc.)
- **Greenfield vs. brownfield**: New system or extending something existing?
- **Budget/timeline signal**: Any hard constraints that rule out certain approaches?

Pick the 3-5 most blocking questions. Wait for answers before proceeding.

### Step 2: Propose an Outline

After clarification, share a brief outline — not the full document. This is a checkpoint to validate direction and surface major decisions before investing in detailed prose.

The outline should show:
- Proposed sections with 1-2 bullets each on what you'll cover
- Key architectural decisions you're leaning toward, with brief rationale
- Explicit assumptions you'll be making
- Areas where multiple valid options exist (flag for discussion)

Use this format:

```
## Proposed Outline: [System Name]

**1. Executive Summary**
- Problem: [one line]
- Approach: [one line]

**2. System Context**
- In scope: [list]
- Out of scope: [list]

**3. Component Architecture**
- Leaning toward: [e.g., monolith first — here's why...]
- Components: [list with one-liner each]

**4. Data Architecture**
- DB choice: [choice + rationale]
- Key entities: [list]

...

**Key Decisions to Confirm:**
- [ ] Option A vs B — recommend A because [reason]

**Assumptions:**
- [assumption 1]
- [assumption 2]

Ready to proceed, or any adjustments needed?
```

Wait for approval or feedback before drafting the full document.

### Step 3: Draft Full Architecture

Once the outline is approved, write the complete document using the seven sections. Where requirements are incomplete:

- State explicit assumptions in `> **Assumption:** ...` callout blocks
- Mark open decisions: `[TBD: description of what needs deciding]`
- For major decisions with multiple valid options, present 2-3 options in a comparison table, then state your recommendation and why

End the document with an "Open Questions / Next Steps" section if anything remains unresolved.

## Writing Guidelines

**Depth**: Write for senior developers and technical leads. Be specific — name the Azure service, the library, the table. "Use a cache" is useless; "Use Azure Cache for Redis with a 15-minute sliding TTL for user session data" is useful.

**Rationale**: Explain *why* decisions were made. "We chose PostgreSQL because the domain has complex relational queries and the team has strong familiarity" beats "We chose PostgreSQL."

**Ambiguity**: Be transparent about unknowns rather than silently filling them in.

**Diagrams**: Use Mermaid where a diagram communicates better than prose — C4 context diagrams, component graphs, sequence diagrams for complex flows.

```mermaid
graph TD
    A[React SPA] --> B[.NET API Gateway]
    B --> C[Auth — Azure AD]
    B --> D[Core Service]
    D --> E[(Neo4j)]
    D --> F[(Azure SQL)]
```

## Output Format

Output as Markdown (.md) with:
- `H1` for document title
- `H2` for the seven main sections
- `H3` for subsections
- Code blocks for endpoints, queries, config snippets
- Tables for option comparisons
- Callout blocks for assumptions and risks:

```markdown
> **Assumption:** Client has an existing Azure AD tenant we can federate with.

> **Risk:** Neo4j cluster sizing depends on data volume; recommend a load test before production sizing.
```

## Presale Mode

When creating a client-facing presale proposal rather than an internal design doc:

1. Lead with business value — connect technical choices to client outcomes
2. Keep jargon accessible — define acronyms, explain non-obvious choices
3. Add a phased delivery section: MVP → Phase 2 → Future enhancements
4. Include a risks/mitigations table (shows rigor without hiding problems)
5. Add "Why This Approach" positioning — how the proposed stack fits their ecosystem

Presale document structure:
```
# Technical Proposal: [Project Name]

## Business Context & Objectives
## Proposed Solution Overview
## Technical Architecture (condensed)
## Delivery Approach & Phases
## Technology Choices & Rationale
## Risks & Mitigations
## Team & Expertise Alignment
```

## Reference Files

Read these when you need detailed options or platform-specific patterns:

- `references/tech-stacks.md` — Full backend/frontend/cloud/database options with when to use each, default stack recommendations
- `references/patterns.md` — Cloud services quick reference table, backend and frontend coding patterns per stack
