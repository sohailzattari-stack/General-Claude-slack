import os
from dotenv import load_dotenv

load_dotenv()

SLACK_BOT_TOKEN = os.environ["SLACK_BOT_TOKEN"]
SLACK_APP_TOKEN = os.environ["SLACK_APP_TOKEN"]
SLACK_SIGNING_SECRET = os.environ["SLACK_SIGNING_SECRET"]
ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]

# Models: use Opus for deep review tasks, Sonnet for classification/report formatting
REVIEW_MODEL = "claude-opus-4-7"
FAST_MODEL = "claude-sonnet-4-6"

# Supported file MIME types
SUPPORTED_MIMETYPES = {"application/pdf", "image/png", "image/jpeg", "image/jpg"}

# Max tokens per review agent call
MAX_REVIEW_TOKENS = 8192
MAX_REPORT_TOKENS = 4096
