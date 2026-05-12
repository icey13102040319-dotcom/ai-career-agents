"""LLM client — supports DeepSeek and OpenAI API."""
import os
import httpx
from dotenv import load_dotenv

load_dotenv()

PROVIDER = os.getenv("LLM_PROVIDER", "deepseek")

if PROVIDER == "openai":
    API_KEY = os.getenv("OPENAI_API_KEY")
    BASE_URL = "https://api.openai.com/v1"
    MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
else:
    API_KEY = os.getenv("DEEPSEEK_API_KEY")
    BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
    MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")


async def chat(messages: list, temperature: float = 0.3, max_tokens: int = 4096) -> str:
    """Send a chat completion request and return the response text."""
    if not API_KEY:
        raise RuntimeError(
            f"LLM API key not set. Please configure {PROVIDER.upper()}_API_KEY in .env"
        )
    async with httpx.AsyncClient(timeout=60) as client:
        resp = await client.post(
            f"{BASE_URL}/chat/completions",
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": MODEL,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
            },
        )
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"]
