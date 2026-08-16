from app.grounding.claim_extractor import (
    ClaimExtractor,
)
from app.grounding.models import ClaimType
from app.reporting.models import (
    GeneratedSection,
    PADERReport,
)


def make_section(
    section_id: str,
    content: str,
    evidence_ids=None,
):
    return GeneratedSection(
        section_id=section_id,
        title=section_id.replace("_", " ").title(),
        content=content,
        evidence_ids=evidence_ids or [],
        context_version="1.0",
        prompt_version="1.0",
    )


def make_report(sections):
    section_map = {
        section.section_id: section
        for section in sections
    }

    def get(section_id):
        return section_map.get(
            section_id,
            make_section(
                section_id,
                "Information was not available.",
            ),
        )

    return PADERReport(
        report_id="report_001",
        reporting_period=get(
            "reporting_period"
        ),
        narrative_summary_analysis=get(
            "narrative_summary_analysis"
        ),
        summary_analysis_cases=get(
            "summary_analysis_cases"
        ),
        reaction_adverse_event_analysis=get(
            "reaction_adverse_event_analysis"
        ),
        serious_cases_15_day_alerts=get(
            "serious_cases_15_day_alerts"
        ),
        trends_important_observations=get(
            "trends_important_observations"
        ),
        history_of_actions=get(
            "history_of_actions"
        ),
        case_index_listing=get(
            "case_index_listing"
        ),
    )


def test_extract_case_count():
    section = make_section(
        "reaction_adverse_event_analysis",
        "Acute kidney injury was reported in 80 cases.",
        ["evidence_001"],
    )

    claims = ClaimExtractor().extract_from_section(
        section
    )

    assert any(
        claim.claim_type == ClaimType.CASE_COUNT
        and claim.value == 80
        for claim in claims
    )


def test_extract_percentage():
    section = make_section(
        "summary_analysis_cases",
        "The United States accounted for 25% of cases.",
        ["evidence_001"],
    )

    claims = ClaimExtractor().extract_from_section(
        section
    )

    assert any(
        claim.claim_type == ClaimType.PERCENTAGE
        and claim.value == "25%"
        for claim in claims
    )


def test_extract_number():
    section = make_section(
        "summary_analysis_cases",
        "A total of 125 reports were received.",
        ["evidence_001"],
    )

    claims = ClaimExtractor().extract_from_section(
        section
    )

    assert any(
        claim.claim_type == ClaimType.CASE_COUNT
        and claim.value == 125
        for claim in claims
    )


def test_extract_reaction():
    section = make_section(
        "reaction_adverse_event_analysis",
        "Acute kidney injury was reported in the dataset.",
        ["evidence_001"],
    )

    claims = ClaimExtractor().extract_from_section(
        section
    )

    assert any(
        claim.claim_type == ClaimType.REACTION
        and claim.value == "acute kidney injury"
        for claim in claims
    )


def test_extract_country():
    section = make_section(
        "summary_analysis_cases",
        "Most reports came from the United States.",
        ["evidence_001"],
    )

    claims = ClaimExtractor().extract_from_section(
        section
    )

    assert any(
        claim.claim_type == ClaimType.COUNTRY
        and claim.value == "United States"
        for claim in claims
    )


def test_extract_date():
    section = make_section(
        "reporting_period",
        "The reporting period ended on 2026-06-30.",
        ["evidence_001"],
    )

    claims = ClaimExtractor().extract_from_section(
        section
    )

    assert any(
        claim.claim_type == ClaimType.DATE
        and claim.value == "2026-06-30"
        for claim in claims
    )


def test_extract_evidence_id():
    evidence_id = (
        "reaction_frequency:reaction:"
        "case_count:acute_kidney_injury"
    )

    section = make_section(
        "reaction_adverse_event_analysis",
        f"The finding is supported by {evidence_id}.",
        [evidence_id],
    )

    claims = ClaimExtractor().extract_from_section(
        section
    )

    assert any(
        claim.claim_type == ClaimType.EVIDENCE_ID
        and claim.value == evidence_id
        for claim in claims
    )


def test_extract_general_fact():
    section = make_section(
        "history_of_actions",
        "No regulatory action was reported.",
        ["evidence_001"],
    )

    claims = ClaimExtractor().extract_from_section(
        section
    )

    assert any(
        claim.claim_type == ClaimType.GENERAL_FACT
        for claim in claims
    )


def test_multiple_claim_types_from_one_sentence():
    section = make_section(
        "summary_analysis_cases",
        "The United States reported 80 cases, representing 25% of cases.",
        ["evidence_001"],
    )

    claims = ClaimExtractor().extract_from_section(
        section
    )

    claim_types = {
        claim.claim_type
        for claim in claims
    }

    assert ClaimType.CASE_COUNT in claim_types
    assert ClaimType.PERCENTAGE in claim_types
    assert ClaimType.COUNTRY in claim_types


def test_section_id_is_preserved():
    section = make_section(
        "trends_important_observations",
        "A total of 12 cases were reported.",
        ["evidence_001"],
    )

    claims = ClaimExtractor().extract_from_section(
        section
    )

    assert claims

    assert all(
        claim.section_id
        == "trends_important_observations"
        for claim in claims
    )


def test_claim_ids_are_deterministic():
    section = make_section(
        "summary_analysis_cases",
        "80 cases were reported.",
        ["evidence_001"],
    )

    extractor = ClaimExtractor()

    first = extractor.extract_from_section(
        section
    )

    second = extractor.extract_from_section(
        section
    )

    assert [
        claim.claim_id
        for claim in first
    ] == [
        claim.claim_id
        for claim in second
    ]


def test_empty_section_returns_no_claims():
    section = make_section(
        "summary_analysis_cases",
        " ",
    )

    claims = ClaimExtractor().extract_from_section(
        section
    )

    assert claims == []

def test_report_extraction_covers_all_sections():
    sections = [
        make_section(
            section_id,
            "80 cases were reported.",
            ["evidence_001"],
        )
        for section_id in (
            "reporting_period",
            "narrative_summary_analysis",
            "summary_analysis_cases",
            "reaction_adverse_event_analysis",
            "serious_cases_15_day_alerts",
            "trends_important_observations",
            "history_of_actions",
            "case_index_listing",
        )
    ]

    report = make_report(sections)

    claims = ClaimExtractor().extract(report)

    assert len(claims) == 8

    assert {
        claim.section_id
        for claim in claims
    } == {
        section.section_id
        for section in sections
    }


def test_evidence_ids_are_propagated():
    section = make_section(
        "summary_analysis_cases",
        "80 cases were reported.",
        ["evidence_001", "evidence_002"],
    )

    claims = ClaimExtractor().extract_from_section(
        section
    )

    assert claims

    for claim in claims:
        assert claim.evidence_ids == [
            "evidence_001",
            "evidence_002",
        ]