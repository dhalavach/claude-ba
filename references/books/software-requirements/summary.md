# Book Summary: Software Requirements, Third Edition

**Author**: Karl Wiegers and Joy Beatty
**Slug**: `software-requirements`
**Converted**: 2026-03-02
**Source**: `inputs/books/1. Software Requirements (eng) - K.Wigers, J. Beatty - 2013.pdf`

---

## Elevator Pitch

*Software Requirements, 3rd Edition* is the definitive reference for business analysts, requirements engineers, and anyone involved in defining what a software system must do. It covers the entire lifecycle of requirements — from elicitation through management — with practical techniques, templates, real case studies, and a companion self-assessment. Whether you're working on an agile sprint or a waterfall project, building a new system or enhancing an existing one, this book gives you a toolkit of 50+ proven practices you can adapt to your situation.

## Core Thesis

Poor requirements are the single largest source of software project failure, accounting for 40–50% of all defects; the solution is not a single methodology but a disciplined, iterative process of elicitation, analysis, specification, validation, and management, applied collaboratively by business analysts and stakeholders throughout the project lifecycle.

---

## Key Concepts

### Requirements Hierarchy

Requirements exist at four levels: **Business requirements** (the "why" — business objectives and measurable outcomes), **User requirements** (what users need to accomplish — use cases or user stories), **Functional requirements** (specific system behaviors — the "shall" statements), and **Nonfunctional requirements / quality attributes** (performance, security, usability, reliability, etc.). Confusing these levels is a leading cause of scope creep and missed expectations.
*(Chapter 1: "The Essential Software Requirement")*

### Requirements Development Lifecycle

Requirements development is an iterative, not linear, process with four interwoven activities: **Elicitation** (discovering what stakeholders need), **Analysis** (classifying, modeling, and resolving conflicts), **Specification** (writing and diagramming the requirements), and **Validation** (confirming completeness and correctness). Teams cycle through these activities for each release or sprint — not once at project start.
*(Chapter 3: "Good Practices for Requirements Engineering")*

### Business Analyst Role

The BA is the communication hub between customers, users, and the development team. Core tasks include: identifying stakeholders and user classes, facilitating elicitation, analyzing and modeling requirements, writing the specification, managing requirements changes, and tracing requirements to business objectives. The BA role may be filled by a specialist or shared across team members; on agile projects, the product owner often performs many of these functions.
*(Chapter 4: "The Business Analyst")*

### Voice of the User / Product Champions

Not all user input is equal. BAs must identify distinct **user classes** (groups with different needs, frequencies of use, or expertise levels) and select **product champions** — representative users who have authority to speak for their class, participate in elicitation, and accept/reject functionality on behalf of their peers. Overlooking a user class almost always results in unmet needs discovered after deployment.
*(Chapter 6: "Finding the Voice of the User")*

### Requirements Elicitation Techniques

No single technique is sufficient. The book catalogues 12+ techniques: interviews (structured and unstructured), **facilitated workshops** (JAD-style sessions — highest value per hour), focus groups, observation / contextual inquiry, questionnaires, document analysis, examination of problem reports, and prototyping. Effective BAs combine techniques based on the type of requirement being explored and the stakeholders available.
*(Chapter 7: "Requirements Elicitation")*

### Use Cases and User Stories

**Use cases** describe sequences of interactions between an actor and the system to achieve a goal; they capture main success flows and alternative/error flows. **User stories** (agile shorthand: "As a [role], I want [goal] so that [benefit]") express the same intent at a higher level; they need acceptance criteria to be implementation-ready. Both are complementary; use cases provide detail, user stories provide prioritizable units for backlog management.
*(Chapter 8: "Understanding User Requirements")*

### Characteristics of Excellent Requirements

Individual requirements must be: **Complete**, **Correct**, **Feasible**, **Necessary**, **Prioritized**, **Unambiguous**, **Verifiable**, and **Consistent**. The requirements set as a whole must also be complete and ranked by priority. The most damaging defect is ambiguity — multiple stakeholders silently interpret a requirement differently and never discover the discrepancy until delivery.
*(Chapter 11: "Writing Excellent Requirements")*

### Nonfunctional Requirements (Quality Attributes)

Quality attributes — performance, security, availability, usability, scalability, maintainability, portability, and compliance — are the most frequently under-specified requirements and the most expensive to retrofit. Each quality attribute should be expressed as a measurable criterion ("The system shall respond to 95% of queries in under 2 seconds under peak load") rather than a vague adjective ("fast"). Failing to specify NFRs early is a major risk factor for architectural failure.
*(Chapter 14: "Beyond Functionality")*

### Requirements Prioritization

Prioritization (also called *requirements triage*) is an ongoing, collaborative activity — not a one-time exercise. The recommended approach weighs each requirement on three dimensions: **Business value** (to customers), **Cost** (estimated implementation effort), and **Risk** (technical and business uncertainty). Simple categorical schemes (Must/Should/Could/Won't — MoSCoW; or High/Medium/Low) are useful; the book also presents a spreadsheet-based analytical prioritization model. All projects should re-prioritize whenever new requirements emerge or conditions change.
*(Chapter 16: "First Things First: Setting Requirement Priorities")*

### Requirements Traceability

Traceability links requirements to their sources (business objectives, regulations, stakeholder input) and to downstream artifacts (design elements, code, test cases). A **Requirements Traceability Matrix (RTM)** enables impact analysis ("if this requirement changes, what else is affected?"), coverage verification (are all requirements tested?), and scope control. Traceability is expensive to maintain but essential on regulated, safety-critical, or complex multi-team projects.
*(Chapter 29: "Links in the Requirements Chain")*

### Requirements Management

After requirements are baselined, **change management** takes over: all proposed changes go through a **Change Control Board (CCB)** that assesses impact before approval. Key practices: version control of requirement documents, maintaining a change history, tracking requirement status (proposed → approved → implemented → verified), and communicating change decisions to all stakeholders. Uncontrolled changes are the primary driver of scope creep.
*(Chapter 27–28: "Requirements Management Practices" / "Change Happens")*

---

## Frameworks & Models

### Requirements Development Process Framework (Figure 3-2)

A 17-step process (not strictly sequential) for any project:
1. Define project vision and scope
2. Identify user classes and their characteristics
3. Select product champions from each user class
4. Establish core team of stakeholders
5. Identify use cases or user requirements
6. Hold elicitation workshops
7. Analyze elicited information
8. Allocate requirements to subsystems
9. Negotiate priorities
10. Create or update prototypes
11. Analyze feasibility
12. Review the specification
13. Define acceptance criteria
14. Specify data requirements
15. Specify nonfunctional requirements
16. Walk through the requirements with stakeholders
17. Baseline the approved requirements

On agile projects, steps 1–7 map to release/iteration planning; steps 8–17 are performed within each sprint cycle.

### Good Practices Taxonomy (Table 3-1)

50+ practices grouped into 7 categories: **Elicitation**, **Analysis**, **Specification**, **Validation**, **Requirements Management**, **Knowledge** (training, glossary, domain education), and **Project Management** (planning, estimation, risk management). The BA selects applicable practices per project; not all practices are suitable for every context.

### Requirements Hierarchy (The "Wedding Cake" Model)

```
Business Requirements       ← vision & scope document
    ↓ derives
User Requirements           ← use cases / user stories
    ↓ derives
Functional Requirements     ← SRS / backlog items with acceptance criteria
    ↓ constrains
Nonfunctional Requirements  ← quality attribute specifications
```

---

## Anti-Patterns (What the Author Warns Against)

- **Implied functionality**: Assuming the developer "just knows" what's needed without stating it explicitly. The cause of the majority of requirements defects.
- **Ambiguous requirements**: Words like "user-friendly," "fast," "flexible," or "support" without measurable definitions. Silently read differently by every stakeholder.
- **Gold plating**: Developers adding unrequested features they believe users will love. Wastes time and can destabilize the architecture.
- **Requirement inversion**: Specifying solutions instead of problems (telling the developer *how* to build, not *what* to build). Constrains design unnecessarily.
- **Overlooked stakeholders**: Failing to identify all user classes, especially indirect users (support staff, auditors, regulators) whose needs surface only after deployment.
- **Pure waterfall with no feedback loop**: Attempting to fully specify requirements before any design or development begins, assuming requirements are stable. Almost always results in late-project surprises.
- **Scope creep by neglect**: Accepting requirement changes informally without a change control process. The fastest path to blown timelines.
- **All requirements equal priority**: When everything is "critical," the project manager cannot make intelligent trade-off decisions during schedule pressure.
- **BA as sole requirements author**: Requirements created by a BA in isolation, without active stakeholder participation and review, are almost always incomplete and incorrect.

---

## Top Takeaways for Business Analysts

1. **Requirements exist at multiple levels — keep them separate.** Mixing business goals, user tasks, and functional behaviors in a single list causes confusion, scope creep, and traceability gaps. Always trace functional requirements up to the user requirement and business objective that justify them.

2. **Elicitation is never "just interviewing people."** Combine interviews with workshops, observation, prototypes, and document analysis. Workshops (facilitated JAD-style sessions) deliver the highest insight per hour because they surface conflicts and shared understanding that individual interviews miss entirely.

3. **Ambiguity is the enemy — review requirements with multiple perspectives.** Having a single person review requirements almost never catches ambiguity; it takes reviewers from different roles (developer, tester, business user) reading the same requirement and discussing it to discover that they imagined different behaviors.

4. **Prioritize from day one and re-prioritize continuously.** Use value/cost/risk as the three axes. Even simple MoSCoW prioritization gives the project manager the tools to negotiate scope under pressure — without it, every change request becomes a crisis.

5. **Specify nonfunctional requirements as measurable criteria, not adjectives.** "The system shall be fast" is useless. "The system shall respond to 95% of search queries within 2 seconds under a load of 500 concurrent users" is testable, traceable, and architecturally meaningful. NFRs left vague become the source of post-deployment complaints.

6. **Requirements management is not optional — it is how you control scope.** A baseline + change control board + traceability matrix is the minimum viable requirements governance structure for any project larger than a few weeks. Without it, the requirements set drifts silently until delivery.

---

## Notable Quotes

> "Errors introduced during requirements activities account for 40 to 50 percent of all defects found in a software product." — p. 5 (Ch. 1)

> "The goal of requirements development is to accumulate a set of requirements that are *good enough* to allow your team to proceed with design and construction of the next portion of the product at an acceptable level of risk." — p. xxviii (Introduction)

> "Without excellent requirements, software is like a box of chocolates: you never know what you're going to get." — p. 549 (Epilogue)

> "You're going to get the customer input eventually; it's far cheaper to reach this understanding before you build the product than after delivery." — p. 22 (Ch. 1)

---

## What This Book Is NOT About

- **Project management methodology** — the book is about requirements, not Agile/Scrum/SAFe ceremonies or project tracking
- **Software architecture or design** — requirements feed into architecture, but the book stops at the requirements/design boundary
- **Business process reengineering** — it describes how to capture business rules and processes, not how to redesign them
- **Detailed UX/UI design** — it covers prototyping as an elicitation tool, not interaction design as a discipline
- **Testing methodology** — acceptance criteria and test cases are mentioned, but test planning and QA processes are out of scope

---

## Confidence & Coverage Notes

Reading strategy: full Introduction and Epilogue, full Chapter 1 (requirements fundamentals), full Chapter 3 (good practices framework), full Chapter 11 (writing requirements), key sections of Chapters 7, 8, 14, 16, 20, 27–29. Table of contents and chapter summaries reviewed for all 32 chapters. Coverage is comprehensive for the core concepts; Part III (project-class-specific chapters 21–26) is summarized at the concept level without chapter-by-chapter detail. Confidence: **High** — 90%+ of the book's key frameworks and recommendations are represented.
