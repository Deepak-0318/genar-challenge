# Version 1 Architecture

The Version 1 layer is intentionally a configuration and reuse layer around the existing deterministic pipeline. It does not create a separate reporting engine or duplicate the Phase 1-9 logic.

## Architecture

The engine remains one shared implementation:

RAW DATA
↓
DETERMINISTIC ANALYSIS
↓
ANALYSIS CATALOGUE / EVIDENCE
↓
LLM REASONING
↓
SELECTED EVIDENCE / CONTEXT PACKET
↓
CONTROLLED GENERATION
↓
GROUNDING VALIDATION
↓
HUMAN REVIEW
↓
FINAL ASSEMBLY
↓
EVALUATION

## Report-type configuration

Report types are defined by configuration objects rather than by separate engine classes. The common engine consumes a report configuration, required sections, analysis dependencies, evidence scopes, metric requirements, prompt versions, and version metadata.

## PADER mapping

PADER uses the existing required section ordering and deterministic analysis catalogue. The configuration for the current project is intentionally aligned with the established PADER sections and evidence catalogue.

## Future report types

Future configurations such as PSUR, PBRER, and DSUR are defined as configuration placeholders. They do not claim full regulatory completeness and remain explicit placeholders for future extension.

## Version tracking

Version 1 explicitly keeps the following traceable:

- dataset_version
- analysis_version
- prompt_version
- model_version

These remain metadata in the configuration objects, not hard-coded business logic.

## Evidence traceability

Evidence remains traceable through the existing evidence catalogue and grounding rules. Claims still resolve back to specific evidence IDs and source fields.

## Evaluation configuration

Version 1 also centralizes evaluation requirements per report type, allowing the same evaluation framework to be reused for one report, many reports, or a large batch.
