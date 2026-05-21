"""
Civil 3D Drawing QA/QC Review Slack Bot.

Usage:
  Upload one PDF to get a full QA/QC review.
  Upload two PDFs to trigger a redline comparison review.
  Mention keywords like "redline", "compare", "revised" to force redline mode.

Setup:
  1. Copy .env.example to .env and fill in credentials.
  2. pip install -r requirements.txt
  3. python app.py
"""
import logging

from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler

from agents.orchestrator import DrawingReviewOrchestrator
from config import SLACK_BOT_TOKEN, SLACK_APP_TOKEN, SUPPORTED_MIMETYPES
from utils.slack_formatter import build_ack_blocks, build_error_blocks

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)-8s %(name)s – %(message)s",
)
logger = logging.getLogger(__name__)

app = App(token=SLACK_BOT_TOKEN)
orchestrator = DrawingReviewOrchestrator()


# ── Event handler ─────────────────────────────────────────────────────────────

@app.event("message")
def handle_message(event: dict, say, client):
    """Handle any message event; only act when PDF/image files are attached."""
    files = event.get("files", [])
    if not files:
        return

    supported_files = [f for f in files if f.get("mimetype") in SUPPORTED_MIMETYPES]
    if not supported_files:
        return

    thread_ts = event.get("thread_ts") or event.get("ts")
    channel = event["channel"]
    user_message = event.get("text", "")

    file_names = [f["name"] for f in supported_files]

    # Acknowledge immediately
    say(
        channel=channel,
        thread_ts=thread_ts,
        blocks=build_ack_blocks(file_names, mode=_infer_mode_label(user_message, supported_files)),
        text=f"Starting QA/QC review of {', '.join(file_names)}...",
    )

    # Run the review pipeline
    try:
        mode, pages = orchestrator.review_drawings(
            pdf_files=supported_files,
            slack_client=client,
            user_message=user_message,
        )
        for i, page_blocks in enumerate(pages):
            say(
                channel=channel,
                thread_ts=thread_ts,
                blocks=page_blocks,
                text=f"QA/QC Review Report (page {i + 1}/{len(pages)})",
            )
    except Exception as exc:
        logger.exception("Review pipeline crashed: %s", exc)
        say(
            channel=channel,
            thread_ts=thread_ts,
            blocks=build_error_blocks(str(exc)),
            text="An error occurred during the drawing review.",
        )


@app.event("file_shared")
def handle_file_shared(event, logger):
    """Acknowledge file_shared events (actual handling is in message events)."""
    logger.debug("file_shared event: %s", event)


# ── Help message ──────────────────────────────────────────────────────────────

@app.message("help")
def handle_help(message, say):
    say(
        thread_ts=message["ts"],
        text=(
            "*Civil 3D Drawing QA/QC Review Bot*\n\n"
            "*How to use:*\n"
            "• Upload *1 PDF* → Full QA/QC review against the Wellfield Drawings checklist\n"
            "• Upload *2 PDFs* → Redline comparison (first = marked-up, second = revised)\n"
            "  Include words like 'redline', 'compare', or 'revised' to confirm redline mode\n\n"
            "*What gets reviewed:*\n"
            "• Global checks (typos, symbols, lineweights, annotations)\n"
            "• Sheet-specific checks (Cover, W1001, W1002, W1101, W1301)\n"
            "• Title block verification\n"
            "• Redline implementation status (Correctly/Partially/Not Implemented)\n"
            "• Unintended change detection\n"
        ),
    )


# ── Utilities ─────────────────────────────────────────────────────────────────

def _infer_mode_label(user_message: str, files: list[dict]) -> str:
    if len(files) >= 2:
        msg_lower = user_message.lower()
        if any(kw in msg_lower for kw in ["redline", "compare", "revised"]):
            return "redline"
        return "redline"
    return "single"


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    logger.info("Starting Civil 3D Drawing QA/QC Review Bot (Socket Mode)...")
    handler = SocketModeHandler(app, SLACK_APP_TOKEN)
    handler.start()
