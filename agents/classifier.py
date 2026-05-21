"""
Sheet Classifier Agent.
Identifies which drawing type a PDF belongs to using fast model + filename hints.
Returns one of the SHEET_CHECKLISTS keys or 'unknown'.
"""
import json
import logging

import anthropic

from checklist.data import SHEET_CHECKLISTS, classify_sheet_type
from config import FAST_MODEL
from utils.file_handler import build_document_content

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """\
You are a Civil 3D drawing classifier for wellfield engineering drawings.

Identify the sheet type from the drawing content and return a JSON object with:
{
  "sheet_type": "<one of: cover_page | title_block | w1001 | w1002 | w1101 | w1301 | unknown>",
  "confidence": "<high | medium | low>",
  "reasoning": "<one sentence>"
}

Sheet type definitions:
- cover_page: Project cover/index sheet
- title_block: Focus on title block metadata only (rarely the primary sheet type)
- w1001: Pre-Construction / Existing Conditions plan
- w1002: Proposed System Layout plan
- w1101: Plan & Profile sheet (pipeline, laterals, headers)
- w1301: Detail sheet (standard construction details)
- unknown: Cannot determine

Respond ONLY with the JSON object, no markdown.
"""


class SheetClassifier:
    def __init__(self, client: anthropic.Anthropic):
        self.client = client

    def classify(self, file_id: str | None, file_bytes: bytes | None, filename: str) -> str:
        # Try filename heuristic first
        heuristic = classify_sheet_type(filename)
        if heuristic != "unknown":
            logger.info("Classified %s as %s via filename heuristic", filename, heuristic)
            return heuristic

        # Ask the model
        doc = build_document_content(file_id, file_bytes, filename)
        try:
            response = self.client.messages.create(
                model=FAST_MODEL,
                max_tokens=256,
                system=SYSTEM_PROMPT,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            doc,
                            {"type": "text", "text": f"Classify this drawing. Filename: {filename}"},
                        ],
                    }
                ],
                betas=["files-api-2025-04-14"] if file_id else [],
            )
            raw = response.content[0].text.strip()
            data = json.loads(raw)
            sheet_type = data.get("sheet_type", "unknown")
            if sheet_type not in SHEET_CHECKLISTS and sheet_type != "unknown":
                sheet_type = "unknown"
            logger.info("Classified %s as %s (confidence: %s)", filename, sheet_type, data.get("confidence"))
            return sheet_type
        except Exception as exc:
            logger.warning("Classification failed for %s: %s", filename, exc)
            return "unknown"
