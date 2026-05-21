"""
Drawing Review Orchestrator.
Coordinates the full multi-agent pipeline for QA/QC review of Civil 3D drawing PDFs.

Single drawing mode:  1 PDF → global + sheet + title block review → report
Redline mode:         2 PDFs → redline comparison + global + sheet review → report

Files uploaded to Anthropic Files API once and reused across all agents.
"""
import logging
from typing import Any

import anthropic

from agents.classifier import SheetClassifier
from agents.global_reviewer import GlobalReviewer
from agents.sheet_reviewer import SheetReviewer
from agents.redline_reviewer import RedlineReviewer
from agents.report_builder import build_single_report
from config import ANTHROPIC_API_KEY, SUPPORTED_MIMETYPES
from utils.file_handler import (
    download_slack_file,
    upload_to_anthropic,
    delete_anthropic_file,
    build_document_content,
)
from utils.slack_formatter import build_report_blocks, build_error_blocks

logger = logging.getLogger(__name__)


class DrawingReviewOrchestrator:
    def __init__(self):
        self.client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
        self.classifier = SheetClassifier(self.client)
        self.global_reviewer = GlobalReviewer(self.client)
        self.sheet_reviewer = SheetReviewer(self.client)
        self.redline_reviewer = RedlineReviewer(self.client)

    # ── Public entry point ────────────────────────────────────────────────────

    def review_drawings(
        self,
        pdf_files: list[dict],
        slack_client: Any,
        user_message: str = "",
    ) -> tuple[str, list[list[dict]]]:
        """
        Main entry point. Downloads Slack files, runs the review pipeline,
        and returns (review_mode, list_of_slack_block_pages).
        """
        uploaded: list[dict] = []  # {name, file_id, file_bytes, mime_type}

        try:
            # ── Download + upload all files ───────────────────────────────────
            for sf in pdf_files:
                name = sf.get("name", "drawing.pdf")
                mime = sf.get("mimetype", "application/pdf")
                if mime not in SUPPORTED_MIMETYPES:
                    logger.warning("Skipping unsupported MIME type %s for %s", mime, name)
                    continue

                url = sf.get("url_private_download") or sf.get("url_private")
                file_bytes = download_slack_file(url)

                file_id = upload_to_anthropic(self.client, file_bytes, name, mime)
                uploaded.append(
                    {
                        "name": name,
                        "mime": mime,
                        "file_id": file_id,
                        "file_bytes": file_bytes if not file_id else None,
                    }
                )

            if not uploaded:
                return "error", [[{"type": "section", "text": {"type": "mrkdwn", "text": "No supported files to review."}}]]

            # ── Determine review mode ─────────────────────────────────────────
            mode = _determine_mode(user_message, uploaded)

            if mode == "redline" and len(uploaded) >= 2:
                pages = self._run_redline_review(uploaded[0], uploaded[1])
            else:
                pages = []
                for file_info in uploaded:
                    drawing_pages = self._run_single_review(file_info)
                    pages.extend(drawing_pages)

            return mode, pages

        except Exception as exc:
            logger.exception("Orchestrator failed: %s", exc)
            name = pdf_files[0].get("name", "drawing") if pdf_files else "drawing"
            return "error", [build_error_blocks(str(exc), name)]

        finally:
            for info in uploaded:
                if info.get("file_id"):
                    delete_anthropic_file(self.client, info["file_id"])

    # ── Single drawing pipeline ───────────────────────────────────────────────

    def _run_single_review(self, file_info: dict) -> list[list[dict]]:
        name = file_info["name"]
        fid = file_info.get("file_id")
        fbytes = file_info.get("file_bytes")

        logger.info("Starting single review for %s", name)

        # Step 1: Classify sheet type
        sheet_type = self.classifier.classify(fid, fbytes, name)

        # Step 2: Global review (runs in parallel conceptually, sequential here)
        global_findings = self.global_reviewer.review(fid, fbytes, name)

        # Step 3: Sheet-specific + title block review
        sheet_findings = self.sheet_reviewer.review(fid, fbytes, name, sheet_type)

        # Step 4: Build report
        report = build_single_report(
            filename=name,
            sheet_type=sheet_type,
            global_findings=global_findings,
            sheet_findings=sheet_findings,
        )

        return build_report_blocks(report)

    # ── Redline pipeline ──────────────────────────────────────────────────────

    def _run_redline_review(self, redlined_info: dict, revised_info: dict) -> list[list[dict]]:
        r_name = redlined_info["name"]
        v_name = revised_info["name"]
        logger.info("Starting redline review: %s → %s", r_name, v_name)

        # Step 1: Classify the revised drawing
        sheet_type = self.classifier.classify(
            revised_info.get("file_id"), revised_info.get("file_bytes"), v_name
        )

        # Step 2: Redline comparison
        redline_data = self.redline_reviewer.review(
            redlined_file_id=redlined_info.get("file_id"),
            redlined_bytes=redlined_info.get("file_bytes"),
            redlined_name=r_name,
            revised_file_id=revised_info.get("file_id"),
            revised_bytes=revised_info.get("file_bytes"),
            revised_name=v_name,
        )

        # Step 3: Global review on revised drawing
        global_findings = self.global_reviewer.review(
            revised_info.get("file_id"), revised_info.get("file_bytes"), v_name
        )

        # Step 4: Sheet-specific review on revised drawing
        sheet_findings = self.sheet_reviewer.review(
            revised_info.get("file_id"), revised_info.get("file_bytes"), v_name, sheet_type
        )

        # Step 5: Build combined report
        report = build_single_report(
            filename=v_name,
            sheet_type=sheet_type,
            global_findings=global_findings,
            sheet_findings=sheet_findings,
            redline_data=redline_data,
        )
        report["redlined_filename"] = r_name

        return build_report_blocks(report)


# ── Helpers ───────────────────────────────────────────────────────────────────

def _determine_mode(user_message: str, uploaded: list[dict]) -> str:
    """Decide whether to run redline or single-drawing review."""
    if len(uploaded) < 2:
        return "single"

    msg_lower = user_message.lower()
    redline_keywords = ["redline", "revised", "markup", "compare", "before", "after", "changes"]
    if any(kw in msg_lower for kw in redline_keywords):
        return "redline"

    # Heuristic: if files have similar names (differ only in version/rev suffix) → redline
    if len(uploaded) == 2:
        a = uploaded[0]["name"].lower().rsplit(".", 1)[0]
        b = uploaded[1]["name"].lower().rsplit(".", 1)[0]
        # Remove trailing revision indicators like _rev1, _v2, -r02, _redline
        import re
        clean = lambda s: re.sub(r"[_\-](rev|r|v)\w*$", "", s)
        if clean(a) == clean(b) or abs(len(a) - len(b)) <= 4:
            return "redline"

    return "single"
