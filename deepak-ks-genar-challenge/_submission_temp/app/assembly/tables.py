from __future__ import annotations

from collections import OrderedDict


def _normalize_table_rows(rows: list[dict]) -> list[dict]:
    return [dict(row) for row in rows]


def build_summary_case_table(report, evidence: list[dict] | None = None) -> list[dict]:
    rows = []
    for section in (
        report.summary_analysis_cases,
        report.narrative_summary_analysis,
    ):
        if section.evidence_ids:
            rows.append(
                {
                    "section_id": section.section_id,
                    "title": section.title,
                    "evidence_ids": ", ".join(section.evidence_ids),
                    "content": section.content,
                }
            )
    return _normalize_table_rows(rows)


def build_reaction_table(report, evidence: list[dict] | None = None) -> list[dict]:
    rows = []
    section = report.reaction_adverse_event_analysis
    rows.append(
        {
            "section_id": section.section_id,
            "title": section.title,
            "evidence_ids": ", ".join(section.evidence_ids),
            "content": section.content,
        }
    )
    return _normalize_table_rows(rows)


def build_country_table(report, evidence: list[dict] | None = None) -> list[dict]:
    rows = []
    if not report.summary_analysis_cases.evidence_ids:
        return rows
    rows.append(
        {
            "section_id": report.summary_analysis_cases.section_id,
            "title": report.summary_analysis_cases.title,
            "evidence_ids": ", ".join(report.summary_analysis_cases.evidence_ids),
            "content": report.summary_analysis_cases.content,
        }
    )
    return _normalize_table_rows(rows)


def build_case_index_table(report, evidence: list[dict] | None = None) -> list[dict]:
    case_index = report.case_index_listing
    if not case_index.evidence_ids:
        return [{"section_id": case_index.section_id, "title": case_index.title, "status": "not available"}]
    return [{
        "section_id": case_index.section_id,
        "title": case_index.title,
        "evidence_ids": ", ".join(case_index.evidence_ids),
        "content": case_index.content,
    }]


def render_markdown_table(headers: list[str], rows: list[dict]) -> str:
    lines = []
    lines.append("| " + " | ".join(headers) + " |")
    lines.append("| " + " | ".join(["---"] * len(headers)) + " |")
    for row in rows:
        values = [str(row.get(column, "")) for column in headers]
        lines.append("| " + " | ".join(values) + " |")
    return "\n".join(lines)
