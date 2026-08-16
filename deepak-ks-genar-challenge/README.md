# Regulatory Safety Reporting AI System

A Python prototype that converts a structured adverse-event safety dataset into an evidence-backed, PADER-style regulatory safety report.

The central design principle is:

> **Deterministic code computes facts; the LLM reasons over selected evidence and turns those supported findings into controlled regulatory-style prose.**

The system is intentionally designed so that the LLM does **not** receive the raw dataset and is not responsible for arithmetic such as case counts, percentages, reaction frequencies, or temporal aggregation.

---

## 1. Problem

The input is a real-format Bisoprolol Individual Case Safety Report (ICSR) dataset containing 1,000+ report rows.

A single report row does not necessarily represent a unique case. In the supplied dataset, multiple rows can belong to the same `safetyreportid`.

The prototype therefore:

1. Loads the supplied safety data.
2. Validates and normalizes the data.
3. Performs deterministic safety analyses.
4. Converts deterministic results into traceable evidence objects.
5. Selects only the evidence relevant to each report section.
6. Uses an LLM for constrained reasoning over that evidence.
7. Validates the reasoning against deterministic safety rules.
8. Generates controlled report prose.
9. Applies grounding/consistency validation.
10. Provides a human-review stage before a report is considered final.

---

## 2. Current Dataset Result

For the supplied Bisoprolol sample used during development:

- Input rows: **1,068**
- Unique safety cases: **1,024**
- Deterministic analyses registered: **17**
- Evidence records generated: **2,361**

The input dataset itself is **not included in the submission ZIP**, as required by the challenge.

---

## 3. Architecture

```text
                         RAW SAFETY DATA
                               |
                               v
                    +----------------------+
                    | Data Loader          |
                    | Validation / Quality  |
                    | Normalization         |
                    +----------+-----------+
                               |
                               v
                    +----------------------+
                    | Deterministic        |
                    | Analysis Layer       |
                    |                      |
                    | case counts          |
                    | seriousness           |
                    | demographics          |
                    | reactions             |
                    | outcomes              |
                    | countries             |
                    | trends               |
                    +----------+-----------+
                               |
                               v
                    +----------------------+
                    | Analysis Catalogue   |
                    +----------+-----------+
                               |
                               v
                    +----------------------+
                    | Evidence Catalogue   |
                    | Traceable facts + IDs |
                    +----------+-----------+
                               |
                               v
                    +----------------------+
                    | Section-specific     |
                    | Evidence Selection   |
                    +----------+-----------+
                               |
                               v
                    +----------------------+
                    | Scoped Context /     |
                    | Prompt Assembly      |
                    +----------+-----------+
                               |
                               v
                         +-----------+
                         |    LLM    |
                         | Reasoning |
                         +-----+-----+
                               |
                               v
                    +----------------------+
                    | Inference Guard +    |
                    | Reasoning Validators |
                    +----------+-----------+
                               |
                               v
                    +----------------------+
                    | Report Context /     |
                    | Section Generation   |
                    +----------+-----------+
                               |
                               v
                         +-----------+
                         |    LLM    |
                         | Generation|
                         +-----+-----+
                               |
                               v
                    +----------------------+
                    | Grounding / Report   |
                    | Validation            |
                    +----------+-----------+
                               |
                               v
                    +----------------------+
                    | Human Review         |
                    | Approve / Flag       |
                    +----------+-----------+
                               |
                               v
                     PADER-STYLE REPORT
```

The detailed architecture is also provided separately in `architecture.md`.

---

## 4. Where AI Is Used

The LLM is used for tasks where language reasoning and controlled synthesis provide value:

### AI / LLM responsibilities

- Interpret deterministic findings.
- Decide which selected findings are meaningful for a report section.
- Distinguish observations from interpretations.
- Identify limitations.
- Identify findings that may require human review.
- Convert selected, validated evidence into regulatory-style narrative prose.

### Deterministic responsibilities

Python performs the operations where exactness and reproducibility matter:

- Dataset loading.
- Schema and structural validation.
- Case identification.
- Unique case counting.
- Serious/non-serious classification.
- Expedite distributions.
- Age-group derivation.
- Sex distribution.
- Country distribution.
- Reaction frequency.
- Serious reaction frequency.
- Outcome frequency.
- Monthly reporting trends.
- Cross-tabulations.
- Evidence generation.
- Evidence selection.
- Evidence ID validation.
- Numerical/percentage validation.
- Unsupported-claim checks.
- Contradiction checks.
- Inference guard checks.

This split is deliberate. Asking an LLM to calculate safety statistics from 1,068 rows would introduce unnecessary arithmetic and grounding risk.

---

## 5. End-to-End Grounding Strategy

The system uses an explicit evidence chain.

```text
Raw data row(s)
      |
      v
Deterministic analysis
      |
      v
Evidence object
      |
      +--> evidence_id
      +--> analysis_id
      +--> metric
      +--> subject
      +--> value
      +--> denominator
      +--> source_fields
      |
      v
Section-specific evidence selection
      |
      v
LLM reasoning
      |
      +--> observation
      +--> interpretation
      +--> limitation
      +--> review flag
      +--> supporting evidence IDs
      |
      v
Report generation
      |
      v
Grounding validators
```

For example, a reaction frequency can be represented by an evidence ID such as:

```text
reaction_frequency:reaction:case_count_and_percentage:acute_kidney_injury
```

The LLM is instructed to use only supplied evidence and to preserve the deterministic values.

The generated reasoning must retain supporting evidence IDs. The downstream grounding layer can then validate whether report claims are supported by the evidence available to the system.

---

## 6. Evidence Catalogue

The evidence layer represents deterministic facts as immutable `Evidence` objects.

Each evidence item contains fields such as:

```text
evidence_id
analysis_id
analysis_type
scope
metric
subject
value
denominator
source_fields
source_level
metadata
```

This separates:

- **facts** from
- **reasoning** from
- **final prose**.

For the current sample:

```text
Analysis results: 17
Evidence records: 2,361
```

The reasoning layer does not receive all 2,361 records for every section.

Instead, evidence is selected according to the section's configured requirements.

For example, the `reaction_profile` section currently selects:

```text
reaction_frequency
serious_reaction_frequency
```

and limits the selected evidence to the highest-value relevant findings.

During development this produced:

```text
reaction_profile
  reaction_frequency: 20 evidence items
  serious_reaction_frequency: 20 evidence items
  total: 40 evidence items
```

This keeps the LLM context scoped rather than dumping the entire evidence catalogue into every call.

---

## 7. Section-Specific Reasoning

The reasoning layer contains explicit section configuration.

Current reasoning sections include:

```text
case_overview
seriousness
expedited_cases
demographics
geographic_distribution
reaction_profile
outcomes
reporting_trends
```

Each section declares which deterministic analyses may support it.

Example:

```text
reaction_profile
    |
    +-- reaction_frequency
    +-- serious_reaction_frequency
```

The section also contains instructions such as:

```text
- Identify frequently reported reactions.
- Identify reactions with notable serious-case representation.
- Use exact evidence-supported frequencies.
- Do not infer causality or incidence.
```

This makes context assembly section-specific and prevents unrelated analyses from entering the prompt.

---

## 8. Prompt and Context Design

The system separates stable instructions from dynamic report context.

### Stable system instruction

The reasoning prompt establishes rules such as:

```text
You are a regulatory pharmacovigilance reasoning assistant.

Use only the deterministic evidence provided.

Never invent facts, numbers, percentages, dates, categories,
evidence IDs, or source fields.

Every factual observation must be supported by supplied evidence.

Every interpretation must reference supporting evidence.

Distinguish direct observations from interpretations.

Do not infer causality from reported case frequencies.

Do not infer incidence, prevalence, population risk,
or relative risk unless explicitly supported.

The deterministic evidence layer is authoritative
for numerical facts.
```

### Dynamic context

The runtime then assembles:

```text
REPORT SECTION:
reaction_profile

CANDIDATE EVIDENCE:
[only the evidence selected for reaction_profile]

SECTION-SPECIFIC INSTRUCTIONS:
[configured reasoning instructions]
```

The actual implementation of the prompt construction is in:

```text
app/reasoning/prompts.py
app/context/prompts.py
app/context/templates.py
app/reporting/prompts.py
```

These files are included in the submission so the evaluator can inspect the exact templates.

---

## 9. Preventing Unsupported Inference

The reasoning layer contains a deterministic `UnsupportedInferenceGuard`.

It rejects unsupported categories such as:

- Causality.
- Incidence.
- Prevalence.
- Population risk.
- Relative risk.

For example, the guard rejects unsupported statements containing claims such as:

```text
"the drug caused..."
"the incidence was..."
"the drug increased risk..."
"the relative risk was..."
```

Explicit limitation statements are allowed, for example:

```text
"The dataset does not establish causality."
"The data cannot establish incidence."
```

This is important because mentioning a limitation is different from making the unsupported inference itself.

---

## 10. Report Generation

The report layer contains eight configured PADER-style sections:

1. Reporting Period
2. Narrative Summary and Analysis
3. Summary Analysis of Cases
4. Reaction / Adverse Event Analysis
5. Serious Cases / 15-Day Alerts
6. Trends and Important Observations
7. History of Actions
8. Case Index / Listing

The report generator receives controlled context rather than the raw dataset.

The generated output is subsequently validated before being considered acceptable.

A final generated report will be included in the submission as:

```text
report_output.md
```

---

## 11. Human Control

The prototype includes a review layer so generated reasoning/report content is not treated as automatically final.

The review workflow supports controlled review states such as:

```text
pending
approved
flagged
```

The intended workflow is:

```text
Generated output
      |
      v
Validation
      |
      v
Human review
   /       \
Approve    Flag
   |        |
   v        v
Final     Revision
```

In a production system, this would be exposed through a review UI with evidence links, section-level regeneration, reviewer comments, and an audit trail.

---

## 12. Evaluation

The project includes an evaluation layer under:

```text
app/evaluation/
```

The current evaluation framework supports metrics including:

```text
numerical_accuracy
grounding_accuracy
unsupported_claim_rate
evidence_traceability
section_completeness
validation_failure_rate
```

A single report can be evaluated and multiple report evaluations can be aggregated.

For example:

```text
1,000 generated reports
        |
        v
Evaluate each report
        |
        v
Per-report metrics
        |
        v
Aggregate numerators / denominators
        |
        v
Dataset-level evaluation
```

For a real 1,000-report evaluation, I would use a fixed evaluation dataset and measure:

- numerical correctness against deterministic analysis results;
- whether every factual claim has valid supporting evidence;
- unsupported-claim frequency;
- evidence-ID traceability;
- section completeness;
- validation failure frequency;
- consistency across repeated generations.

The current prototype provides the evaluation framework and aggregation mechanism; it does **not** claim that 1,000 reports were generated during this exercise.

---

## 13. Version 1 / Reusability

Version 1 focuses on making the architecture reusable beyond a single PADER implementation.

The configuration layer is under:

```text
version1/config.py
```

The same configuration model can represent:

```text
PADER
PSUR
PBRER
DSUR
```

The configuration tracks:

```text
report type
sections
analysis dependencies
evidence scopes
required evaluation metrics
dataset version
analysis version
prompt versions
model version
```

This means report-type differences can be expressed through configuration rather than requiring a separate engine for every report type.

The current non-PADER report types are configuration-ready placeholders rather than complete regulatory implementations.

---

## 14. Versioning and Traceability

The Version 1 configuration records:

```text
dataset_version
analysis_version
prompt_versions
model_version
```

For the current configuration:

```text
dataset_version: 1.0
analysis_version: 1.0
reasoning prompt version: 1.0
generation prompt version: 1.0
system prompt version: 1.0
model version: 1.0
```

The intention is that a generated report can eventually be reproduced or audited using the combination of:

```text
dataset
+
analysis configuration
+
evidence catalogue
+
prompt versions
+
model version
+
report configuration
```

---

## 15. Known Limitations

This is a prototype, not a production pharmacovigilance platform.

### Dataset scope

The system is currently built around the supplied ICSR dataset format.

A production implementation would introduce versioned schemas and adapters for multiple source systems.

### Regulatory scope

PADER is the primary implemented report configuration.

PSUR, PBRER, and DSUR are represented as reusable configuration examples, but they are not complete regulatory report generators.

### Clinical / regulatory judgement

The system does not replace qualified medical, safety, or regulatory review.

The LLM is deliberately prevented from making unsupported clinical or epidemiological conclusions, but human review remains necessary for final interpretation.

### 15-day alerts and action history

The supplied dataset does not necessarily contain every field needed to establish a complete regulatory alert history or historical safety action record.

The system therefore reports unavailable information rather than inventing it.

### LLM dependency

LLM generation depends on the configured model provider and its availability/rate limits.

The deterministic analysis and evidence layers do not depend on the LLM.

### Evaluation scale

The evaluation framework supports aggregation across many reports, but this submission does not claim a completed 1,000-report benchmark.

### Production controls

A production system would additionally require:

- authentication and authorization;
- audit logging;
- immutable report/version records;
- reviewer identity and timestamps;
- model governance;
- prompt governance;
- dataset lineage;
- monitoring;
- secure secrets management;
- regulatory validation procedures.

---

## 16. Technology Stack

Core implementation:

```text
Python
Pandas
pytest
Groq API
Structured Python data models
```

The prototype intentionally avoids adding an agent framework or RAG system where deterministic analysis and scoped evidence selection are sufficient.

The architecture prioritizes:

```text
exactness
traceability
small context
controlled generation
validation
human review
```

---

## 17. Project Structure

```text
deepak-ks-genar-challenge/
│
├── app/
│   ├── analysis/
│   ├── assembly/
│   ├── context/
│   ├── data/
│   ├── evaluation/
│   ├── evidence/
│   ├── grounding/
│   ├── reasoning/
│   ├── reporting/
│   └── review/
│
├── tests/
│   ├── analysis/
│   ├── context/
│   ├── data/
│   ├── evaluation/
│   ├── evidence/
│   ├── grounding/
│   ├── reasoning/
│   ├── reporting/
│   ├── review/
│   ├── version1/
│   └── submission/
│
├── scripts/
├── prompts/
├── version1/
├── architecture.md
├── report_output.md
└── README.md
```

---

## 18. Setup

Create and activate a Python virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the project's Python dependencies from the dependency specification included with the project.

Configure the Groq API key in the local environment:

```bash
export GROQ_API_KEY="your-api-key"
```

The supplied challenge dataset should remain outside the submission ZIP and be available at the expected local data path when running the prototype.

---

## 19. Generate the Report

The submission will provide a single reproducible command for report generation.

Target interface:

```bash
python -m app.generate_report
```

This command is intended to execute:

```text
load
  → validate
  → analyze
  → build evidence
  → select section evidence
  → reason
  → validate reasoning
  → generate report
  → validate grounding
  → write report_output.md
```

The final submission will only document this command once the executable entry point and end-to-end report generation have been verified locally.

---

## 20. Run Tests

Run the complete deterministic/unit test suite with:

```bash
python -m pytest -q
```

Tests are organized by architectural layer:

```text
analysis
data
context
evidence
reasoning
grounding
reporting
review
evaluation
version1
submission
```

Live LLM integration tests may be skipped when no API key is configured and may also be affected by external provider rate limits.

---

## 21. Submission Safety

The final ZIP must not contain:

```text
.venv/
node_modules/
__pycache__/
*.pyc
.env
model caches
model weights
the supplied dataset
```

The final archive must be no larger than:

```text
30 MB
```

The dataset is intentionally excluded because it is already provided by the challenge.

---

## 22. Design Summary

The key architectural decision is to treat the LLM as a **reasoning and language-generation component**, not as the database, calculator, or source of truth.

The source of truth is:

```text
Raw data
   ↓
Deterministic analysis
   ↓
Evidence catalogue
```

The LLM receives only the evidence needed for the current task.

The resulting reasoning and report are then checked by deterministic validation layers before human review.

This makes the prototype:

- more auditable than raw-CSV-to-LLM generation;
- less vulnerable to arithmetic errors;
- more resistant to unsupported regulatory claims;
- easier to test;
- easier to extend to other report types.

The long-term design is therefore not "a PADER generator", but a reusable pipeline:

```text
Report Type Configuration
          +
Deterministic Analyses
          +
Evidence Selection
          +
Section-specific Context
          +
Controlled Reasoning
          +
Grounding Validation
          +
Human Review
          =
Controlled Regulatory Reporting System
```
