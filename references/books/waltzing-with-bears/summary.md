# Book Summary: Waltzing with Bears

**Author**: Tom DeMarco & Timothy Lister
**Slug**: `waltzing-with-bears`
**Converted**: 2026-03-02
**Source**: `inputs/books/Tom DeMarco, Timothy Lister - Waltzing With Bears_ Managing Risk on Software Projects (2003, Dorset House) - libgen.li.pdf`

---

## Elevator Pitch

A short, sharp argument that software project managers have a moral and professional obligation to acknowledge risk rather than wish it away. DeMarco and Lister show why "positive thinking" about impossible schedules is a form of ethical failure, and give practical tools — risk diagrams, Monte Carlo simulation, a five-risk taxonomy — for managing uncertainty honestly. Essential reading for anyone who has ever committed to a delivery date they didn't believe in.

## Core Thesis

Believing in a schedule or budget you have no evidence for is unethical. Risk management is the discipline of only believing what you have a right to believe — and communicating uncertainty honestly to stakeholders instead of hiding it behind a single optimistic date.

---

## Key Concepts

### The Ethics of Belief

Drawn from the 1876 essay by William Kingdon Clifford: you are morally responsible for what you choose to believe, not just what you do. A shipowner who talks himself into believing his unseaworthy ship is safe — and the ship sinks — is guilty even if he was sincere. Software managers who commit to impossible schedules are in exactly the same position. Risk management is "the business of believing only what you have a right to believe."
*(Prologue)*

### Risk Management Is Project Management for Adults

Explicit acknowledgment of bad things that can happen — and planning for them — is a mark of maturity. The industry's fixation on "maturity" as technical proficiency (CMM levels) has distracted from the more important kind: the grown-up willingness to face unpleasant realities. The opposite of risk management is crisis management.
*(Chapter 2)*

### Running Toward Risk

Projects with no risk deliver no value — that's why they weren't done years ago. Risk and benefit always travel together. Companies that avoid risk cede competitive advantage to those who embrace it. Charette's Risk Escalator: the risks a company takes speed up the environment for all competitors; refusing to take risks means being shaped by someone else's agenda.
*(Chapter 1)*

### The Five Core Risks of Software Projects

Five risks account for most of the deviation between plan and actual on software projects. They are largely independent of developer performance:

| # | Risk | Typical Impact |
|---|---|---|
| 1 | **Schedule Flaw** | Plans built on wishful thinking overrun by 30–80%; even careful sizing carries ~15% flaw |
| 2 | **Requirements Inflation** | ~1% growth per month; a 2-year project should plan for ~25% more scope than initially specified |
| 3 | **Employee Turnover** | Loss of key staff at predictable industry rates; mitigate by slight overstaffing and apprentice roles |
| 4 | **Specification Breakdown** | Specs fail to keep pace with domain change; requirements diverge from reality mid-project |
| 5 | **Poor Productivity** | The only performance-dependent risk; the other four happen regardless of how hard the team works |

*(Chapter 13)*

### Risk Diagrams (Uncertainty Diagrams)

Replace single-point estimates with probability distributions. A risk diagram shows the range of possible outcomes (e.g., delivery dates) on the horizontal axis and their relative likelihood on the vertical. Instead of "we'll be done in October," you say: "there's a 50% chance we'll be done by October, a 75% chance by December, and a 90% chance by February." Stakeholders see the full picture and can make informed trade-offs.
*(Chapters 8, 11)*

### N-Based Scheduling and the Commit/Goal Split

**N** = the most optimistic technically feasible date. Most teams commit to N as both their goal and their delivery date. This is wrong on both counts:

- N is a terrible commit date because it's nearly unreachable
- N is a terrible goal because nobody wants to work toward something impossible

The healthier equation: **Schedule (commit date) > Goal (stretch target) > N**

Setting commit dates beyond N — based on risk diagrams — makes "early delivery" legal again, restoring stakeholder trust over time.
*(Chapter 10)*

### Monte Carlo Simulation (RISKOLOGY)

To combine multiple uncertainties into an aggregate project risk diagram, the authors recommend Monte Carlo simulation. Each risk is expressed as a probability distribution; the simulator runs the project hundreds of times, sampling each distribution, and produces a composite delivery curve. The authors built a free Excel-based tool called RISKOLOGY for this purpose (systemsguild.com/riskology).
*(Chapter 12)*

### Mitigation vs. Contingency

- **Mitigation**: work done *before* a risk materializes to keep options open (e.g., building wider tunnels at DIA so baggage system delays don't halt the whole airport opening). Has a cost even if the risk never fires.
- **Contingency**: the plan executed *after* a risk materializes (e.g., activating the alternate baggage system).
- **Transition Indicator**: the earliest practical signal that a risk is about to materialize. Choose indicators that minimize false-positive cost while still allowing time to act.
*(Chapter 9)*

### The Risk Census — Make It Public

Document every managed risk with: name, number, transition indicator, probability, schedule/budget impact, contingency plan, and mitigation actions. Publish the census to all stakeholders. Public risk management prevents surprise, keeps all eyes on what matters, and exposes managers who overcommit by omitting core risks from their lists.
*(Chapter 10)*

---

## Anti-Patterns (What the Authors Warn Against)

- **Managing only the risks you have a plan for**: listing minor, controllable risks while ignoring the big, scary, uncontrollable ones (the DoD briefing example)
- **Committing to N**: treating the most optimistic date as both goal and delivery commitment
- **"Firm fixed deadlines"** that are actually arbitrary and negotiable — clarify real constraints before planning
- **Can-do positive thinking**: using optimism to stifle honest risk assessment ("bolstering belief")
- **Ignoring requirements inflation**: planning to deliver in the future exactly what stakeholders say they want today ("throwing the football to where the receiver used to be")

---

## Top Takeaways for Business Analysts

1. **Build requirements inflation into every estimate** — expect ~1% scope growth per month and plan for it explicitly rather than treating all change as a scope issue to be blamed on the client.

2. **Replace single-point estimates with ranges** — when asked "when will this be done?", answer with a risk diagram showing 50%/75%/90% confidence dates. A single date is a lie; a range is honest.

3. **"I don't know" = a risk to document** — every time you or a developer says "I don't know", ask: *what could I know about what I don't know?* Historical data, industry benchmarks, and past projects almost always yield useful probability information.

4. **Separate the commit date from the stretch goal** — present stakeholders with a realistic commit date (e.g., 75% confidence) and give the team a more ambitious internal goal. Making early delivery "legal" is the foundation of schedule credibility.

5. **Publish the risk census early** — sharing risks with stakeholders removes the "nobody told me" excuse and prevents the political disaster of a late-project surprise. Managers who hide risks look worse, not better, when they materialize.

---

## Notable Quotes

> "The business of believing only what you have a right to believe is called risk management." — Prologue, p. 4

> "If a project has no risks, don't do it." — Chapter 1, p. 9

> "Risk management is the process of thinking out corrective actions before a problem occurs, while it's still an abstraction. The opposite of risk management is crisis management." — Chapter 2

> "Considering only the rosy scenario and building it into the project plan is real kid stuff." — Chapter 2

---

## What This Book Is NOT About

- Agile or iterative methodology (though incrementalism is recommended for mitigation)
- Technical risk in code or architecture — the focus is exclusively on project/management risk
- Enterprise risk frameworks (no PMBOK, no ISO 31000 alignment)

---

## Confidence & Coverage Notes

Read in full via LlamaParse conversion of the 208-page PDF. All five parts covered. Chapters on Denver International Airport (DIA case study, Ch. 3), Value Quantification (Part IV), and the test for risk management success (Part V, Ch. 23) were skimmed at chapter-summary depth; core content (Parts I and III) read in detail. Deep reading available on request.
