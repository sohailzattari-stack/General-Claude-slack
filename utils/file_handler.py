"""
Handles downloading files from Slack and uploading them to the Anthropic Files API.
"""
import base64
import io
import logging
from typing import Optional

import anthropic
import requests

from config import SLACK_BOT_TOKEN

logger = logging.getLogger(__name__)


def download_slack_file(url: str) -> bytes:
    """Download a file from Slack using bot token auth."""
    response = requests.get(
        url,
        headers={"Authorization": f"Bearer {SLACK_BOT_TOKEN}"},
        timeout=60,
    )
    response.raise_for_status()
    return response.content


def upload_to_anthropic(client: anthropic.Anthropic, file_bytes: bytes, filename: str, mime_type: str = "application/pdf") -> str:
    """
    Upload file to Anthropic Files API. Returns the file_id.
    Falls back to base64 encoding if upload fails.
    """
    try:
        file_obj = client.beta.files.upload(
            file=(filename, io.BytesIO(file_bytes), mime_type),
        )
        logger.info("Uploaded %s to Anthropic Files API: %s", filename, file_obj.id)
        return file_obj.id
    except Exception as exc:
        logger.warning("Files API upload failed (%s), will use base64 fallback: %s", filename, exc)
        return None


def delete_anthropic_file(client: anthropic.Anthropic, file_id: str) -> None:
    """Delete a file from Anthropic Files API (best-effort cleanup)."""
    try:
        client.beta.files.delete(file_id)
        logger.info("Deleted Anthropic file %s", file_id)
    except Exception as exc:
        logger.warning("Could not delete Anthropic file %s: %s", file_id, exc)


def build_document_content(file_id: Optional[str], file_bytes: Optional[bytes], filename: str, mime_type: str = "application/pdf") -> dict:
    """
    Build a Claude API document/image content block.
    Prefers Files API (file_id), falls back to base64.
    """
    if file_id:
        return {
            "type": "document",
            "source": {
                "type": "file",
                "file_id": file_id,
            },
            "title": filename,
        }

    # Base64 fallback
    encoded = base64.standard_b64encode(file_bytes).decode("utf-8")
    if mime_type == "application/pdf":
        return {
            "type": "document",
            "source": {
                "type": "base64",
                "media_type": "application/pdf",
                "data": encoded,
            },
            "title": filename,
        }
    # Image fallback (PNG/JPEG)
    return {
        "type": "image",
        "source": {
            "type": "base64",
            "media_type": mime_type,
            "data": encoded,
        },
    }
