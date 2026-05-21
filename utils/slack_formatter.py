"""
Format QA/QC review findings as Slack Block Kit messages.
Slack blocks have a 50-block limit per call; we split if needed.
"""
from datetime import datetime
from typing import Any

STATUS_EMOJI = {
    "pass": "🟢",
    "fail": "🔴",
    "warning": "🟡",
    "na": "⚫",
    "unknown": "⬜",
    "correctly_implemented": "✅",
    "partially_implemented": "🟡",
    "not_implemented": "❌",
    "unclear": "❓",
}

MAX_TEXT_LENGTH = 2900  # leave headroom below Slack's 3000-char block limit


def _truncate(text: str, limit: int = MAX_TEXT_LENGTH) -> str:
    if len(text) <= limit:
        return text
    return text[: limit - 3] + "..."


def _section(text: str) -> dict:
    return {"type": "section", "text": {"type": "mrkdwn", "text": _truncate(text)}}


def _header(text: str) -> dict:
    return {"type": "header", "text": {"type": "plain_text", "text": text, "emoji": True}}


def _divider() -> dict:
    return {"type": "divider"}


def _context(text: str) -> dict:
    return {"type": "context", "elements": [{"type": "mrkdwn", "text": _truncate(text)}]}


def build_ack_blocks(file_names: list[str], mode: str) -> list[dict]:
    names = ", ".join(f"`{n}`" for n in file_names)
    mode_label = "Redline Comparison Review" if mode == "redline" else "Full QA/QC Review"
    return [
        _header(f"Drawing {mode_label} Started"),
        _section(f"*Files received:* {names}\n_Running multi-agent analysis — this may take a minute..._"),
    ]


def build_report_blocks(report: dict) -> list[list[dict]]:
    """
    Convert a review report dict into a list of Slack block lists.
    Returns multiple pages (each ≤50 blocks) to handle long reports.
    """
    blocks: list[dict] = []
    now = datetime.now().strftime("%Y-%m-%d %H:%M UTC")

    # ── Header ──────────────────────────────────────────────────────────────
    sheet_label = report.get("sheet_label", "Drawing")
    filename = report.get("filename", "")
    blocks.append(_header(f"QA/QC Review: {sheet_label}"))
    blocks.append(_context(f"File: `{filename}` | Reviewed: {now}"))
    blocks.append(_divider())

    # ── Summary counters ─────────────────────────────────────────────────────
    summary = report.get("summary", {})
    counts = summary.get("counts", {})
    count_text = "  ".join(
        f"{STATUS_EMOJI.get(k, '⬜')} *{v} {k.capitalize()}*" for k, v in counts.items() if v > 0
    )
    if count_text:
        blocks.append(_section(count_text))

    # Critical issues first
    critical = report.get("critical_issues", [])
    if critical:
        blocks.append(_section("*🚨 Critical Issues*"))
        for issue in critical:
            blocks.append(_section(f"• {issue}"))
        blocks.append(_divider())

    # ── Global Review ────────────────────────────────────────────────────────
    global_findings = report.get("global_review", [])
    if global_findings:
        blocks.append(_section("*🌐 Global Review*"))
        blocks += _render_findings(global_findings)
        blocks.append(_divider())

    # ── Sheet-Specific Review ────────────────────────────────────────────────
    sheet_findings = report.get("sheet_review", [])
    if sheet_findings:
        blocks.append(_section("*📄 Sheet-Specific Review*"))
        blocks += _render_findings(sheet_findings)
        blocks.append(_divider())

    # ── Title Block Review ───────────────────────────────────────────────────
    title_block_findings = report.get("title_block_review", [])
    if title_block_findings:
        blocks.append(_section("*🏷 Title Block Review*"))
        blocks += _render_findings(title_block_findings)
        blocks.append(_divider())

    # ── Redline Review ───────────────────────────────────────────────────────
    redline_findings = report.get("redline_review", [])
    if redline_findings:
        blocks.append(_section("*✏️ Redline Implementation Review*"))
        blocks += _render_redline_findings(redline_findings)
        blocks.append(_divider())

    # ── Unintended Changes ────────────────────────────────────────────────────
    unintended = report.get("unintended_changes", [])
    if unintended:
        blocks.append(_section("*⚠️ Unintended Changes Detected*"))
        for change in unintended:
            blocks.append(_section(f"• {change}"))
        blocks.append(_divider())

    # ── Overall summary note ─────────────────────────────────────────────────
    overall = summary.get("text", "")
    if overall:
        blocks.append(_section(f"*Summary:* {overall}"))

    # ── Paginate ─────────────────────────────────────────────────────────────
    return _paginate(blocks)


def _render_findings(findings: list[dict]) -> list[dict]:
    result = []
    for f in findings:
        status = f.get("status", "unknown").lower().replace(" ", "_")
        emoji = STATUS_EMOJI.get(status, "⬜")
        item = f.get("item", "")
        detail = f.get("detail", "")
        text = f"{emoji} *{item}*"
        if detail:
            text += f"\n   ↳ _{detail}_"
        result.append(_section(text))
    return result


def _render_redline_findings(findings: list[dict]) -> list[dict]:
    result = []
    for f in findings:
        raw_status = f.get("status", "unclear")
        # Normalise
        normalised = raw_status.lower().replace(" ", "_").replace("/", "_")
        emoji = STATUS_EMOJI.get(normalised, "❓")
        markup = f.get("markup", "")
        detail = f.get("detail", "")
        text = f"{emoji} *{markup}* — _{raw_status}_"
        if detail:
            text += f"\n   ↳ {detail}"
        result.append(_section(text))
    return result


def _paginate(blocks: list[dict], page_size: int = 49) -> list[list[dict]]:
    """Split block list into pages of ≤ page_size blocks."""
    pages = []
    for i in range(0, len(blocks), page_size):
        pages.append(blocks[i : i + page_size])
    return pages or [[_section("No findings to display.")]]


def build_error_blocks(error: str, filename: str = "") -> list[dict]:
    label = f" for `{filename}`" if filename else ""
    return [
        _header("QA/QC Review Error"),
        _section(f"An error occurred during review{label}:\n```{error}```"),
    ]
