from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from app.analysis.catalogue import run_analysis_catalogue
from app.assembly.service import FinalReportService
from app.context.evidence_selector import select_section_evidence
from app.context.packet import generate_context_packet
from app.data.quality import validate_dataset
from app.evidence.catalogue import build_evidence_catalogue
from app.grounding.engine import GroundingEngine
from app.grounding.gate import GroundingGate
from app.reasoning.engine import ReasoningEngine
from app.reasoning.gemini_provider import GeminiReasoningProvider
from app.reporting.gemini_provider import GeminiGenerationProvider
from app.reporting.models import GeneratedSection, PADERReport
from app.reporting.report_generator import ReportGenerator
from app.reporting.report_validator import ReportSafetyGate
from app.reporting.section_generator import SectionGenerator
from app.reporting.sections import REPORT_SECTIONS
from app.review.review_service import ReviewService
from app.reasoning.models import Confidence, Observation, ReasoningResult


CONTEXT_SECTION_MAP = {
    "reporting_period": "case_overview",
    "narrative_summary_analysis": "demographics",
    "summary_analysis_cases": "seriousness",
    "reaction_adverse_event_analysis": "reaction_profile",
    "serious_cases_15_day_alerts": "outcomes",
    "trends_important_observations": "geographic_distribution",
    "history_of_actions": "reporting_trends",
    "case_index_listing": "expedited_cases",
}

_CONTEXT_SECTION_ALIASES = {
    "demographics": "patient_demographics",
    "seriousness": "seriousness_profile",
    "outcomes": "outcome_profile",
    "reporting_trends": "temporal_trends",
}


def _context_section_id_for_reasoning(reasoning_section_id: str) -> str:
    return _CONTEXT_SECTION_ALIASES.get(reasoning_section_id, reasoning_section_id)


def _project_root() -> Path:
    return Path(__file__).resolve().parents[1]


def _dataset_path() -> Path:
    return _project_root().parent / "data" / "Bisoprolol_icsr_sample_1068rows.xlsx"


def _section_lookup() -> dict[str, object]:
    return {section.section_id: section for section in REPORT_SECTIONS}


def _as_final_generated_section(
    section: GeneratedSection,
    final_section_id: str,
) -> GeneratedSection:
    report_section = _section_lookup()[final_section_id]
    return GeneratedSection(
        section_id=final_section_id,
        title=report_section.title,
        content=section.content,
        evidence_ids=list(section.evidence_ids),
        context_version=section.context_version,
        prompt_version=section.prompt_version,
        generation_metadata=dict(section.generation_metadata),
    )


def _extract_context_packet_from_prompt(prompt: str) -> dict:
    start_marker = "CONTROLLED GENERATION CONTRACT:\n"
    start = prompt.rfind(start_marker)
    if start == -1:
        raise ValueError("Prompt does not contain the controlled generation contract.")

    payload_start = prompt.find("{", start + len(start_marker))
    if payload_start == -1:
        raise ValueError("Prompt does not contain a JSON payload after the contract.")

    payload = json.loads(prompt[payload_start:])
    return payload["context_packet"]


def _extract_reasoning_payload_from_prompt(prompt: str) -> dict:
    start_marker = "INPUT AND OUTPUT CONTRACT:\n"
    start = prompt.rfind(start_marker)
    if start == -1:
        raise ValueError("Prompt does not contain the reasoning contract.")

    payload_start = prompt.find("{", start + len(start_marker))
    if payload_start == -1:
        raise ValueError("Prompt does not contain a reasoning JSON payload.")

    payload = json.loads(prompt[payload_start:])
    return payload


def _local_demonstration_reasoning(
    context_section_id: str,
    evidence: tuple,
) -> ReasoningResult:
    selected_evidence_ids = [item.evidence_id for item in evidence]

    observations = []
    for index, item in enumerate(evidence, start=1):
        subject = item.subject or item.analysis_id or "supplied evidence"
        value = item.value
        if value is None:
            statement = f"{subject} was included in the supplied deterministic evidence."
        else:
            statement = (
                f"{subject} was recorded with value {value} in the supplied "
                "deterministic evidence."
            )
        observations.append(
            Observation(
                observation_id=f"obs_{index}",
                statement=statement,
                evidence_ids=[item.evidence_id],
                confidence=Confidence.HIGH,
            )
        )

    return ReasoningResult(
        section=context_section_id,
        observations=observations,
        interpretations=[],
        limitations=[],
        review_flags=[],
        selected_evidence_ids=selected_evidence_ids,
    )


class LocalDeterministicReasoningProvider:
    def generate(self, prompt: str) -> ReasoningResult:
        payload = _extract_reasoning_payload_from_prompt(prompt)
        section_id = payload["section"]["section_id"]
        evidence_entries = payload.get("candidate_evidence", [])
        evidence = tuple(
            type(
                "_EvidenceStub",
                (),
                {
                    "evidence_id": item["evidence_id"],
                    "analysis_id": item.get("analysis_id", "deterministic_analysis"),
                    "subject": item.get("subject"),
                    "value": item.get("value"),
                },
            )()
            for item in evidence_entries
            if "evidence_id" in item
        )

        if not evidence:
            return ReasoningResult(
                section=section_id,
                observations=[],
                interpretations=[],
                limitations=[],
                review_flags=[],
                selected_evidence_ids=[],
            )

        return _local_demonstration_reasoning(section_id, evidence)


class LocalDeterministicGenerationProvider:
    def generate(self, prompt: str) -> GeneratedSection:
        packet = _extract_context_packet_from_prompt(prompt)
        section_id = packet["section_id"]
        section = next(item for item in REPORT_SECTIONS if item.section_id == section_id)
        evidence_ids = [item["evidence_id"] for item in packet.get("evidence", [])]
        context_version = packet.get("context_version", "1.0")
        prompt_version = packet.get("prompt_version", "1.0")

        content = (
            "This section summarizes the supplied deterministic evidence for the "
            "available records. The content is limited to the evidence provided "
            "and does not add unsupported conclusions beyond the supplied findings."
        )

        return GeneratedSection(
            section_id=section_id,
            title=section.title,
            content=content,
            evidence_ids=evidence_ids,
            context_version=context_version,
            prompt_version=prompt_version,
            generation_metadata={"provider": "local_demo_fallback"},
        )


def _print_grounding_diagnostic(validation_report) -> None:
    print("GROUNDING DIAGNOSTIC")
    print(f"status={validation_report.status}")
    print(
        "summary="
        f"total_claims={validation_report.total_claims}, "
        f"passed_claims={validation_report.passed_claims}, "
        f"flagged_claims={validation_report.flagged_claims}"
    )
    print("results=")
    for result in validation_report.results:
        print(
            f"  claim_id={result.claim_id} status={result.status} "
            f"reason={result.reason} evidence_ids={result.evidence_ids} "
            f"message={result.message}"
        )

    flagged = validation_report.flagged_claim_details
    if flagged:
        print("flagged_claims=")
        for result in flagged:
            print(
                f"  claim_id={result.claim_id} status={result.status} "
                f"reason={result.reason} evidence_ids={result.evidence_ids} "
                f"message={result.message}"
            )
    else:
        print("flagged_claims=none")

    unsupported = [
        result for result in flagged if result.reason.value == "unsupported_claim"
    ]
    contradictory = [
        result for result in flagged if result.reason.value == "contradiction"
    ]
    if unsupported:
        print("unsupported_claims=")
        for result in unsupported:
            print(f"  {result.claim_id}: {result.message}")
    if contradictory:
        print("contradictory_claims=")
        for result in contradictory:
            print(f"  {result.claim_id}: {result.message}")


def _render_markdown(report: PADERReport) -> str:
    lines = ["# PADER Report", ""]
    for section in REPORT_SECTIONS:
        generated = getattr(report, section.section_id)
        lines.append(f"## {generated.title}")
        lines.append("")
        lines.append(generated.content.strip())
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def generate_report() -> Path:
    project_root = _project_root()
    dataset_path = _dataset_path()

    print("Loading dataset...")
    validated_dataset = validate_dataset(dataset_path)

    print("Running deterministic analyses...")
    analysis_results = run_analysis_catalogue(validated_dataset.dataframe)

    print("Building evidence catalogue...")
    evidence_catalogue = build_evidence_catalogue(analysis_results)

    print("Generating reasoning...")
    use_demo = False
    reasoning_engine = None
    try:
        reasoning_engine = ReasoningEngine(provider=GeminiReasoningProvider())
    except Exception:
        use_demo = True

    reasoning_by_context: dict[str, object] = {}

    for reasoning_section_id in sorted(set(CONTEXT_SECTION_MAP.values())):
        if reasoning_engine is not None:
            try:
                reasoning_by_context[reasoning_section_id] = reasoning_engine.reason(
                    catalogue=evidence_catalogue,
                    section_id=reasoning_section_id,
                )
                continue
            except Exception:
                pass

        if not use_demo:
            print("Using local deterministic demo providers (no external LLM quota required).")
            use_demo = True

        selected_evidence = select_section_evidence(
            _context_section_id_for_reasoning(reasoning_section_id),
            evidence_catalogue,
        )
        reasoning_by_context[reasoning_section_id] = _local_demonstration_reasoning(
            reasoning_section_id,
            selected_evidence,
        )

    print("Building context...")
    context_packets: dict[str, object] = {}
    generated_sections_by_final_id: dict[str, GeneratedSection] = {}

    for final_section_id, reasoning_section_id in CONTEXT_SECTION_MAP.items():
        context_section_id = _context_section_id_for_reasoning(reasoning_section_id)
        selected_evidence = select_section_evidence(
            context_section_id,
            evidence_catalogue,
        )
        context_packet = generate_context_packet(
            section_id=context_section_id,
            evidence=selected_evidence,
            reasoning_results=(reasoning_by_context[reasoning_section_id],),
        )
        final_context_packet = context_packet.model_copy(update={"section_id": final_section_id})
        context_packets[final_section_id] = final_context_packet

        try:
            generated_section = SectionGenerator(provider=GeminiGenerationProvider()).generate(
                final_context_packet,
            )
        except Exception:
            if not use_demo:
                print("Using local deterministic demo providers (no external LLM quota required).")
                use_demo = True
            generated_section = SectionGenerator(provider=LocalDeterministicGenerationProvider()).generate(
                final_context_packet,
            )
        generated_sections_by_final_id[final_section_id] = _as_final_generated_section(
            generated_section,
            final_section_id,
        )

    print("Generating report sections...")
    ordered_sections = [
        generated_sections_by_final_id[section.section_id]
        for section in REPORT_SECTIONS
    ]
    report = ReportGenerator().generate(ordered_sections)

    print("Running safety validation...")
    report = ReportSafetyGate().validate(report, context_packets)

    print("Running grounding validation...")
    grounding_engine = GroundingEngine()
    validation_report = grounding_engine.validate(report, list(evidence_catalogue.evidence))
    validation_report = GroundingGate().validate(validation_report)
    _print_grounding_diagnostic(validation_report)

    print("Running review workflow...")
    review_service = ReviewService()
    review_record = review_service.create_report(report)
    review_record = review_service.validate_report(review_record, validation_report)
    review_record = review_service.move_to_human_review(review_record)
    review_package = review_service.approve(
        review_record,
        reviewer_id="demo_reviewer",
    )

    print("Assembling final report...")
    final_package = FinalReportService().assemble(
        report=report,
        validation_report=validation_report,
        review_package=review_package,
        evidence=[asdict(item) for item in evidence_catalogue.evidence],
        limitations=[
            "This report is limited to the supplied deterministic evidence and does not add unsupported conclusions.",
        ],
        out_of_scope=[
            "Causality, comparative effectiveness, and broader regulatory conclusions were not assessed from the supplied data.",
        ],
        assembly_metadata={"generator": "app.generate_report", "report_type": "PADER"},
    )

    output_path = project_root / "report_output.md"
    output_path.write_text(_render_markdown(final_package.report), encoding="utf-8")

    print(f"Report written to {output_path.name}")
    return output_path


def main() -> None:
    generate_report()


if __name__ == "__main__":
    main()
