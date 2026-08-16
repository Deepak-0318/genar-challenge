# GenAR Challenge — System Architecture

## 1. Overview

This project implements a controlled AI-assisted pharmacovigilance reporting pipeline.

The system transforms an ICSR safety dataset into a structured PADER-style report while separating:

- deterministic data analysis
- machine-readable evidence generation
- LLM-based reasoning
- controlled context construction
- report generation
- grounding validation
- human review
- final report assembly

The core design principle is:

> Deterministic Python is authoritative for numerical facts; LLMs are used for controlled reasoning and language generation.

---

## 2. High-Level Architecture

```text
                    RAW ICSR DATASET
                           │
                           ▼
                  ┌─────────────────┐
                  │ Dataset Loading  │
                  │ & Validation     │
                  └────────┬────────┘
                           │
                           ▼
                  ┌─────────────────┐
                  │ Deterministic   │
                  │ Analysis Layer  │
                  └────────┬────────┘
                           │
                           ▼
                  ┌─────────────────┐
                  │ Evidence        │
                  │ Catalogue       │
                  └────────┬────────┘
                           │
                           ▼
                  ┌─────────────────┐
                  │ Reasoning Layer │
                  │                 │
                  │ Evidence Select │
                  │ LLM Reasoning   │
                  │ Validation      │
                  └────────┬────────┘
                           │
                           ▼
                  ┌─────────────────┐
                  │ Context Packet  │
                  │                 │
                  │ Evidence        │
                  │ Observations    │
                  │ Interpretations │
                  │ Limitations     │
                  │ Review Flags    │
                  └────────┬────────┘
                           │
                           ▼
                  ┌─────────────────┐
                  │ Section         │
                  │ Generation      │
                  └────────┬────────┘
                           │
                           ▼
                  ┌─────────────────┐
                  │ Report Safety   │
                  │ Validation      │
                  └────────┬────────┘
                           │
                           ▼
                  ┌─────────────────┐
                  │ Grounding       │
                  │ Validation      │
                  └────────┬────────┘
                           │
                           ▼
                  ┌─────────────────┐
                  │ Human Review    │
                  │ Workflow        │
                  └────────┬────────┘
                           │
                           ▼
                  ┌─────────────────┐
                  │ Final Report    │
                  │ Assembly        │
                  └────────┬────────┘
                           │
                           ▼
                    PADER REPORT