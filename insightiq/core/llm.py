from __future__ import annotations
import httpx
from insightiq.core.config import settings

class LLMUnavailable(RuntimeError): pass

class OpenAICompatibleGateway:
    """Optional OpenAI-compatible gateway (e.g. Groq or a compatible local server).
    No provider is required for deterministic demo analytics.
    """
    def __init__(self, base_url=None, api_key=None, model=None, timeout=None):
        self.base_url = (base_url or settings.llm_base_url or "").rstrip("/")
        self.api_key = api_key or settings.llm_api_key
        self.model = model or settings.llm_model
        self.timeout = timeout or settings.llm_timeout_seconds

    @property
    def configured(self):
        return bool(self.base_url and self.model)

    async def complete(self, messages: list[dict], temperature: float = 0.0) -> str:
        if not self.configured:
            raise LLMUnavailable("No LLM provider configured. Set LLM_BASE_URL and LLM_MODEL.")
        headers = {"Content-Type": "application/json"}
        if self.api_key: headers["Authorization"] = f"Bearer {self.api_key}"
        url = self.base_url if self.base_url.endswith("/chat/completions") else self.base_url + "/chat/completions"
        payload = {"model": self.model, "messages": messages, "temperature": temperature}
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(url, headers=headers, json=payload)
                response.raise_for_status()
                return response.json()["choices"][0]["message"]["content"]
        except (httpx.HTTPError, KeyError, IndexError) as exc:
            raise LLMUnavailable(f"LLM request failed: {exc}") from exc
