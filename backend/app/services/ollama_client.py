import httpx
from ..config import settings


class OllamaClient:
    """Optional local Ollama LLM client with deterministic status checks and safe fallbacks."""

    async def get_status(self) -> dict:
        if not settings.OLLAMA_ENABLED:
            return {
                "enabled": False,
                "available": False,
                "base_url": settings.OLLAMA_BASE_URL,
                "configured_model": settings.OLLAMA_MODEL,
                "models": [],
                "mode": "rule_based_nlp",
                "message": "Ollama disabled by configuration; using local NLP & rule-based engine.",
            }
        try:
            async with httpx.AsyncClient(timeout=2.5) as client:
                resp = await client.get(f"{settings.OLLAMA_BASE_URL}/api/tags")
                if resp.status_code == 200:
                    data = resp.json()
                    models = [m.get("name", "") for m in data.get("models", []) if m.get("name")]
                    return {
                        "enabled": True,
                        "available": True,
                        "base_url": settings.OLLAMA_BASE_URL,
                        "configured_model": settings.OLLAMA_MODEL,
                        "models": models,
                        "mode": "ollama_hybrid",
                        "message": f"Connected to local Ollama ({len(models)} model(s) detected).",
                    }
        except Exception:
            pass
        return {
            "enabled": True,
            "available": False,
            "base_url": settings.OLLAMA_BASE_URL,
            "configured_model": settings.OLLAMA_MODEL,
            "models": [],
            "mode": "rule_based_nlp",
            "message": "Ollama not running locally; active rule-based & TF-IDF NLP fallback engine.",
        }

    async def generate(self, prompt: str, system_prompt: str = "", model: str | None = None) -> tuple[str | None, bool]:
        """Return (response_text, used_ollama). Returns (None, False) if Ollama is unavailable."""
        if not settings.OLLAMA_ENABLED:
            return None, False
        status = await self.get_status()
        if not status["available"]:
            return None, False

        chosen_model = model or settings.OLLAMA_MODEL
        models = status.get("models", [])
        if models and chosen_model not in models:
            # Pick first matching prefix or first installed model
            matching = [m for m in models if m.startswith(chosen_model.split(":")[0])]
            chosen_model = matching[0] if matching else models[0]

        payload = {
            "model": chosen_model,
            "prompt": prompt,
            "system": system_prompt,
            "stream": False,
            "options": {"temperature": 0.4, "num_predict": 600},
        }
        try:
            async with httpx.AsyncClient(timeout=settings.OLLAMA_TIMEOUT_SECONDS) as client:
                resp = await client.post(f"{settings.OLLAMA_BASE_URL}/api/generate", json=payload)
                if resp.status_code == 200:
                    text = (resp.json().get("response") or "").strip()
                    if text:
                        return text, True
        except Exception:
            pass
        return None, False


ollama_client = OllamaClient()

