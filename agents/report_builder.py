"""
Report Builder Agent.
Aggregates all agent findings into a structured report dict
that the Slack formatter can render.
"""
import logging
from collections import Counter

from checklist.data import SHEET_CHECKLISTS

logger = logging.getLogger(__name__)

STATUS_ORDER = ["fail", "warning", "pass", "na"]


def _count_statuses(findings: list[dict]) -> Counter:
    return Counter(f.get("status", "unknown").lower() for f in findings)


def _extract_critical(findings: list[dict]) -> list[str]:
    """Pull out fail-status findings for the critical issues section."""
    critical = []
    for f in findings:
        if f.get("status", "").lower() == "fail":
            item = f.get("item") or f.get("markup", "")
            detail = f.get("detail", "")
            text = item
            if detail:
                text += f": {detail}"
            critical.append(text)
    return critical


def build_single_report(
    filename: str,
    sheet_type: str,
    global_findings: list[dict],
    sheet_findings: dict,
    redline_data: dict | None = None,
) -> dict:
    """
    Assemble a complete report dict from all agent outputs.
    Used for both single-drawing and redline review results.
    """
    sheet_label = SHEET_CHECKLISTS.get(sheet_type, {}).get("label", sheet_type or "Drawing")
    sheet_review = sheet_findings.get("sheet_review", [])
    title_block_review = sheet_findings.get("title_block_review", [])
    redline_review = redline_data.get("redline_findings", []) if redline_data else []
    unintended_changes = redline_data.get("unintended_changes", []) if redline_data else []

    all_findings = global_findings + sheet_review + title_block_review
    counts = _count_statuses(all_findings)
    critical = _extract_critical(all_findings)

    # Also flag 'not_implemented' and 'partially_implemented' redlines as critical
    for r in redline_review:
        status = r.get("status", "")
        if "Not Implemented" in status or "Partially" in status:
            markup = r.get("markup", "")
            detail = r.get("detail", "")
            critical.append(f"[Redline] {markup}: {detail}" if detail else f"[Redline] {markup} — {status}")

    summary_text = _generate_summary_text(counts, len(critical), redline_review, unintended_changes)

    return {
        "filename": filename,
        "sheet_label": sheet_label,
        "sheet_type": sheet_type,
        "global_review": global_findings,
        "sheet_review": sheet_review,
        "title_block_review": title_block_review,
        "redline_review": redline_review,
        "unintended_changes": unintended_changes,
        "critical_issues": critical,
        "summary": {
            "counts": dict(counts),
            "text": summary_text,
        },
    }


def _generate_summary_text(
    counts: Counter,
    critical_count: int,
    redline_findings: list[dict],
    unintended_changes: list[dict],
) -> str:
    parts = []
    if critical_count:
        parts.append(f"{critical_count} critical issue(s) require immediate attention.")
    else:
        parts.append("No critical issues detected.")

    not_impl = sum(
        1 for r in redline_findings if "Not Implemented" in r.get("status", "")
    )
    partial = sum(
        1 for r in redline_findings if "Partially" in r.get("status", "")
    )
    if redline_findings:
        parts.append(
            f"Redline review: {not_impl} not implemented, {partial} partially implemented."
        )
    if unintended_changes:
        parts.append(f"{len(unintended_changes)} unintended change(s) flagged.")

    return " ".join(parts)
