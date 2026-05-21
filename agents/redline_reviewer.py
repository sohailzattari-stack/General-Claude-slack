"""
Redline Reviewer Agent.
Compares a marked-up (redlined) drawing with the revised drawing.
Classifies each markup as: Correctly Implemented, Partially Implemented,
Not Implemented, or Unclear / Requires Manual Review.
Also flags any unintended changes not referenced in redlines.
"""
import json
import logging

import anthropic

from checklist.data import REDLINE_REVIEW, UNINTENDED_CHANGE_TYPES
from config import REVIEW_MODEL, MAX_REVIEW_TOKENS
from utils.file_handler import build_document_content

logger = logging.getLogger(__name__)

_UNINTENDED_TEXT = "\n".join(f"- {t}" for t in UNINTENDED_CHANGE_TYPES)

SYSTEM_PROMPT = f"""\
You are a senior Civil 3D drafting QA/QC reviewer specialising in redline markup review.

You will receive TWO documents:
  Document 1 – the REDLINED (marked-up) drawing, showing what changes were requested.
  Document 2 – the REVISED drawing, which should implement those changes.

Your tasks:
1. Identify every redline markup in Document 1 (annotations, clouds, arrows, text notes).
2. For each markup, check Document 2 to determine if it was implemented.
3. Classify each markup as one of:
   - Correctly Implemented
   - Partially Implemented
   - Not Implemented
   - Unclear / Requires Manual Review
4. Also look for ANY unintended changes in Document 2 that were NOT requested in redlines.
   These include: {_UNINTENDED_TEXT}

Return ONLY a JSON object:
{{
  "redline_findings": [
    {{
      "markup": "<brief description of the redline markup>",
      "location": "<where on the drawing, e.g. title block, profile section, label at sta 1+200>",
      "status": "<Correctly Implemented|Partially Implemented|Not Implemented|Unclear / Requires Manual Review>",
      "detail": "<specific observation>"
    }}
  ],
  "unintended_changes": [
    "<description of each unintended change found>"
  ],
  "summary": "<2-3 sentence overall assessment>"
}}
"""


class RedlineReviewer:
    def __init__(self, client: anthropic.Anthropic):
        self.client = client

    def review(
        self,
        redlined_file_id: str | None,
        redlined_bytes: bytes | None,
        redlined_name: str,
        revised_file_id: str | None,
        revised_bytes: bytes | None,
        revised_name: str,
    ) -> dict:
        redlined_doc = build_document_content(redlined_file_id, redlined_bytes, redlined_name)
        revised_doc = build_document_content(revised_file_id, revised_bytes, revised_name)

        # Annotate which is which
        redlined_doc["title"] = f"REDLINED DRAWING: {redlined_name}"
        revised_doc["title"] = f"REVISED DRAWING: {revised_name}"

        beta_flags = []
        if redlined_file_id or revised_file_id:
            beta_flags.append("files-api-2025-04-14")
        beta_flags.append("prompt-caching-2024-07-31")

        try:
            response = self.client.messages.create(
                model=REVIEW_MODEL,
                max_tokens=MAX_REVIEW_TOKENS,
                system=[
                    {
                        "type": "text",
                        "text": SYSTEM_PROMPT,
                        "cache_control": {"type": "ephemeral"},
                    }
                ],
                messages=[
                    {
                        "role": "user",
                        "content": [
                            redlined_doc,
                            revised_doc,
                            {
                                "type": "text",
                                "text": (
                                    "Document 1 (redlined) is the marked-up drawing. "
                                    "Document 2 (revised) is the updated drawing. "
                                    "Perform the redline implementation review and return the JSON object."
                                ),
                            },
                        ],
                    }
                ],
                betas=beta_flags,
            )
            data = json.loads(response.content[0].text.strip())
            logger.info(
                "Redline review complete: %d markups, %d unintended changes",
                len(data.get("redline_findings", [])),
                len(data.get("unintended_changes", [])),
            )
            return data
        except Exception as exc:
            logger.error("Redline review failed: %s", exc)
            return {
                "redline_findings": [
                    {
                        "markup": "Redline review",
                        "location": "N/A",
                        "status": "Unclear / Requires Manual Review",
                        "detail": f"Review failed: {exc}",
                    }
                ],
                "unintended_changes": [],
                "summary": f"Review could not be completed: {exc}",
            }
