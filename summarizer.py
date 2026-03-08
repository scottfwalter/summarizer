import base64
import json
import logging
import os
import re

import anthropic

logger = logging.getLogger(__name__)

PROMPT = """\
Summarize this document in 2-3 paragraphs and generate up to 5 descriptive tags.

Tags must be:
- Lowercase and hyphenated (e.g. "project-management", "quarterly-report")
- Specific and meaningful — never use generic terms like "document", "file", or "text"
- A mix of topic tags (subject matter) and one type tag (what kind of document it is)

Respond with JSON only, no markdown fencing:
{"summary": "...", "tags": ["tag1", "tag2"]}\
"""


def summarize(content: dict, model: str) -> tuple:
    """Call the appropriate AI API and return (summary, tags).

    Args:
        content: {"type": "bytes", "data": bytes} for PDFs,
                 {"type": "text", "data": str} for everything else
        model: Model ID — prefix "gemini-" routes to Gemini, else Anthropic

    Returns:
        Tuple of (summary_str, tags_list)
    """
    if _is_gemini(model):
        raw = _summarize_gemini(content, model)
    else:
        raw = _summarize_anthropic(content, model)
    return _parse_response(raw)


def _parse_response(raw: str) -> tuple:
    """Extract summary and tags from the JSON response.

    Falls back gracefully if the model doesn't return valid JSON.
    """
    # Strip accidental markdown code fences
    cleaned = re.sub(r"^```[a-z]*\n?", "", raw.strip(), flags=re.MULTILINE)
    cleaned = re.sub(r"```$", "", cleaned.strip())
    try:
        data = json.loads(cleaned)
        summary = str(data.get("summary", "")).strip()
        raw_tags = data.get("tags", [])
        tags = [str(t).strip() for t in raw_tags if str(t).strip()][:5]
        return summary, tags
    except (json.JSONDecodeError, AttributeError):
        logger.warning("Could not parse JSON from model response; using raw text as summary")
        return raw.strip(), []


def _is_gemini(model: str) -> bool:
    return model.startswith("gemini")


# ---------------------------------------------------------------------------
# Anthropic
# ---------------------------------------------------------------------------

def _summarize_anthropic(content: dict, model: str) -> str:
    client = anthropic.Anthropic()
    if content["type"] == "bytes":
        message = _anthropic_pdf(client, content["data"], model)
    else:
        message = _anthropic_text(client, content["data"], model)
    return message.content[0].text


def _anthropic_pdf(client: anthropic.Anthropic, pdf_bytes: bytes, model: str) -> object:
    encoded = base64.standard_b64encode(pdf_bytes).decode("utf-8")
    return client.messages.create(
        model=model,
        max_tokens=1024,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "document",
                        "source": {
                            "type": "base64",
                            "media_type": "application/pdf",
                            "data": encoded,
                        },
                    },
                    {"type": "text", "text": PROMPT},
                ],
            }
        ],
    )


def _anthropic_text(client: anthropic.Anthropic, text: str, model: str) -> object:
    if len(text) > 100_000:
        text = text[:100_000] + "\n\n[... document truncated for summarization ...]"
    return client.messages.create(
        model=model,
        max_tokens=1024,
        messages=[{"role": "user", "content": f"{PROMPT}\n\n---\n\n{text}"}],
    )


# ---------------------------------------------------------------------------
# Gemini
# ---------------------------------------------------------------------------

def _summarize_gemini(content: dict, model: str) -> str:
    from google import genai
    from google.genai import types

    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)

    if content["type"] == "bytes":
        response = _gemini_pdf(client, content["data"], model)
    else:
        response = _gemini_text(client, content["data"], model)

    return response.text


def _gemini_pdf(client, pdf_bytes: bytes, model: str) -> object:
    from google.genai import types

    encoded = base64.standard_b64encode(pdf_bytes).decode("utf-8")
    return client.models.generate_content(
        model=model,
        contents=[
            types.Part.from_bytes(data=pdf_bytes, mime_type="application/pdf"),
            PROMPT,
        ],
    )


def _gemini_text(client, text: str, model: str) -> object:
    if len(text) > 100_000:
        text = text[:100_000] + "\n\n[... document truncated for summarization ...]"
    return client.models.generate_content(
        model=model,
        contents=f"{PROMPT}\n\n---\n\n{text}",
    )
