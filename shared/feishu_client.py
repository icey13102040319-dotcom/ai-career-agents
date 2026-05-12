"""Feishu / Lark wiki client — read project knowledge base documents."""
import os
import httpx
from dotenv import load_dotenv

load_dotenv()

APP_ID = os.getenv("FEISHU_APP_ID", "")
APP_SECRET = os.getenv("FEISHU_APP_SECRET", "")
SPACE_ID = os.getenv("FEISHU_WIKI_SPACE_ID", "")
KB_NODE_TOKEN = os.getenv("FEISHU_KNOWLEDGE_BASE_NODE", "")

_BASE = "https://open.feishu.cn"


async def _get_token() -> str:
    async with httpx.AsyncClient(timeout=15) as client:
        resp = await client.post(
            f"{_BASE}/open-apis/auth/v3/tenant_access_token/internal",
            json={"app_id": APP_ID, "app_secret": APP_SECRET},
        )
        resp.raise_for_status()
        return resp.json()["tenant_access_token"]


async def list_kb_projects() -> list[dict]:
    """List all project documents under the knowledge base node."""
    if not KB_NODE_TOKEN:
        return []
    token = await _get_token()
    async with httpx.AsyncClient(timeout=15) as client:
        resp = await client.get(
            f"{_BASE}/open-apis/wiki/v2/spaces/{SPACE_ID}/nodes/{KB_NODE_TOKEN}/children",
            headers={"Authorization": f"Bearer {token}"},
        )
        resp.raise_for_status()
        return resp.json().get("data", {}).get("items", [])


async def fetch_doc_content(doc_token: str) -> str:
    """Fetch a Feishu document as plain text."""
    token = await _get_token()
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.get(
            f"{_BASE}/open-apis/docx/v1/documents/{doc_token}/raw_content",
            headers={"Authorization": f"Bearer {token}"},
        )
        resp.raise_for_status()
        data = resp.json().get("data", {})
        blocks = data.get("blocks", [])
        lines = []
        for block in blocks:
            text = _extract_text(block)
            if text.strip():
                lines.append(text)
        return "\n\n".join(lines)


def _extract_text(block: dict) -> str:
    """Extract visible text from a docx block recursively."""
    parts = []
    for elem in block.get("text", {}).get("elements", []):
        if "text_run" in elem:
            parts.append(elem["text_run"].get("content", ""))
    for child in block.get("children", []):
        child_text = _extract_text(child)
        if child_text:
            parts.append(child_text)
    return "".join(parts)
