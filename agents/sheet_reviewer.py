"""
Sheet-Specific Reviewer Agent.
Applies the checklist section matching the detected sheet type,
plus the universal title block checklist.
"""
import json
import logging

import anthropic

from checklist.data import SHEET_CHECKLISTS, get_checklist_text
from config import REVIEW_MODEL, MAX_REVIEW_TOKENS
from utils.file_handler import build_document_content

logger = logging.getLogger(__name__)


def _build_system_prompt(sheet_type: str) -> str:
    checklist_text = get_checklist_text(sheet_type)
    sheet_label = SHEET_CHECKLISTS.get(sheet_type, {}).get("label", sheet_type)
    return f"""\
You are a senior Civil 3D drafting QA/QC reviewer specialising in wellfield engineering drawings.

Sheet type being reviewed: {sheet_label}

Apply EVERY item in the checklist below to the provided drawing:

{checklist_text}

For EACH checklist item respond with one of:
  pass    – clearly satisfactory
  fail    – clear issue detected
  warning – possible issue or partially satisfactory
  na      – not applicable to this drawing

Return ONLY a JSON array split into two keys:
{{
  "sheet_review": [
    {{ "item": "<text>", "status": "<pass|fail|warning|na>", "detail": "<observation>" }}
  ],
  "title_block_review": [
    {{ "item": "<text>", "status": "<pass|fail|warning|na>", "detail": "<observation>" }}
  ]
}}

Be specific. Reference exact locations on the drawing when possible (e.g. top-right corner, profile section).
"""


class SheetReviewer:
    def __init__(self, client: anthropic.Anthropic):
        self.client = client

    def review(self, file_id: str | None, file_bytes: bytes | None, filename: str, sheet_type: str) -> dict:
        if sheet_type == "unknown":
            logger.info("Sheet type unknown for %s; applying generic review", filename)
            sheet_type = "w1002"  # fallback to most common

        system_prompt = _build_system_prompt(sheet_type)
        doc = build_document_content(file_id, file_bytes, filename)

        try:
            response = self.client.messages.create(
                model=REVIEW_MODEL,
                max_tokens=MAX_REVIEW_TOKENS,
                system=[
                    {
                        "type": "text",
                        "text": system_prompt,
                        "cache_control": {"type": "ephemeral"},
                    }
                ],
                messages=[
                    {
                        "role": "user",
                        "content": [
                            doc,
                            {
                                "type": "text",
                                "text": (
                                    f"Perform the sheet-specific and title block QA/QC review.\n"
                                    f"Filename: {filename}\n"
                                    "Return the JSON object with sheet_review and title_block_review arrays."
                                ),
                            },
                        ],
                    }
                ],
                betas=["files-api-2025-04-14", "prompt-caching-2024-07-31"] if file_id else ["prompt-caching-2024-07-31"],
            )
            data = json.loads(response.content[0].text.strip())
            logger.info("Sheet review complete for %s (%s)", filename, sheet_type)
            return {
                "sheet_review": data.get("sheet_review", []),
                "title_block_review": data.get("title_block_review", []),
            }
        except Exception as exc:
            logger.error("Sheet review failed for %s: %s", filename, exc)
            return {
                "sheet_review": [{"item": "Sheet review", "status": "warning", "detail": f"Review failed: {exc}"}],
                "title_block_review": [],
            }
