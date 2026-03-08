import base64
import logging
import os

import anthropic

logger = logging.getLogger(__name__)

PROMPT = "Summarize this document in 2-3 paragraphs. Be concise and capture the key information."


def summarize(content: dict, model: str) -> str:
    """Call the appropriate AI API and return a summary string.

    Args:
        content: {"type": "bytes", "data": bytes} for PDFs,
                 {"type": "text", "data": str} for everything else
        model: Model ID — prefix "gemini-" routes to Gemini, else Anthropic
    """
    if _is_gemini(model):
        return _summarize_gemini(content, model)
    return _summarize_anthropic(content, model)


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
