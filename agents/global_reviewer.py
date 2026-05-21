"""
Global Reviewer Agent.
Applies the global QA/QC checklist (typos, symbols, lineweights, etc.)
to any drawing regardless of sheet type.
"""
import json
import logging

import anthropic

from checklist.data import GLOBAL_CHECKS
from config import REVIEW_MODEL, MAX_REVIEW_TOKENS
from utils.file_handler import build_document_content

logger = logging.getLogger(__name__)

_CHECKLIST_TEXT = "\n".join(f"- {item}" for item in GLOBAL_CHECKS)

SYSTEM_PROMPT = f"""\
You are a senior Civil 3D drafting QA/QC reviewer specialising in wellfield engineering drawings.

Your task: perform a thorough global review of the provided drawing against every item in the checklist below.

=== GLOBAL REVIEW CHECKLIST ===
{_CHECKLIST_TEXT}

For EACH checklist item respond with one of:
  pass    – clearly satisfactory
  fail    – clear issue detected
  warning – possible issue or partially satisfactory
  na      – not applicable to this drawing

Return ONLY a JSON array. Each element:
{{
  "item": "<exact checklist item text>",
  "status": "<pass|fail|warning|na>",
  "detail": "<specific observation, or empty string if pass/na>"
}}

Be thorough and precise. Flag anything you cannot confidently verify as 'warning'.
"""


class GlobalReviewer:
    def __init__(self, client: anthropic.Anthropic):
        self.client = client

    def review(self, file_id: str | None, file_bytes: bytes | None, filename: str) -> list[dict]:
        doc = build_document_content(file_id, file_bytes, filename)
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
                            doc,
                            {
                                "type": "text",
                                "text": (
                                    f"Perform the global QA/QC review on this drawing. Filename: {filename}\n"
                                    "Return the JSON array of findings now."
                                ),
                            },
                        ],
                    }
                ],
                betas=["files-api-2025-04-14", "prompt-caching-2024-07-31"] if file_id else ["prompt-caching-2024-07-31"],
            )
            findings = json.loads(response.content[0].text.strip())
            logger.info("Global review complete for %s: %d findings", filename, len(findings))
            return findings
        except Exception as exc:
            logger.error("Global review failed for %s: %s", filename, exc)
            return [{"item": "Global review", "status": "warning", "detail": f"Review failed: {exc}"}]
