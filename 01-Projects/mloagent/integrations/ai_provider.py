from typing import Optional
from abc import ABC, abstractmethod
import httpx
from loguru import logger


class AIProvider(ABC):
    @abstractmethod
    async def chat(self, message: str, system_prompt: Optional[str] = None) -> str:
        pass


class OpenAIProvider(AIProvider):
    def __init__(self, api_key: str, model: str = "gpt-4"):
        self.api_key = api_key
        self.model = model
        self.api_url = "https://api.openai.com/v1/chat/completions"

    async def chat(self, message: str, system_prompt: Optional[str] = None) -> str:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": message})

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.api_url,
                    headers=headers,
                    json={"model": self.model, "messages": messages},
                    timeout=60.0,
                )
                if response.status_code == 200:
                    return response.json()["choices"][0]["message"]["content"]
                else:
                    logger.error(f"OpenAI error: {response.text}")
                    return f"Error: {response.status_code}"
        except Exception as e:
            logger.error(f"OpenAI exception: {e}")
            return f"Error: {str(e)}"


class ClaudeProvider(AIProvider):
    def __init__(self, api_key: str, model: str = "claude-3-opus-20240229"):
        self.api_key = api_key
        self.model = model
        self.api_url = "https://api.anthropic.com/v1/messages"

    async def chat(self, message: str, system_prompt: Optional[str] = None) -> str:
        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        }
        body = {
            "model": self.model,
            "messages": [{"role": "user", "content": message}],
            "max_tokens": 1024,
        }
        if system_prompt:
            body["system"] = system_prompt

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.api_url,
                    headers=headers,
                    json=body,
                    timeout=60.0,
                )
                if response.status_code == 200:
                    return response.json()["content"][0]["text"]
                else:
                    logger.error(f"Claude error: {response.text}")
                    return f"Error: {response.status_code}"
        except Exception as e:
            logger.error(f"Claude exception: {e}")
            return f"Error: {str(e)}"


class MockAIProvider(AIProvider):
    async def chat(self, message: str, system_prompt: Optional[str] = None) -> str:
        return f"[Mock AI] Получил: {message[:50]}..."


class OllamaProvider(AIProvider):
    def __init__(self, model: str = "llama3", base_url: str = "http://localhost:11434"):
        self.model = model
        self.base_url = base_url

    async def chat(self, message: str, system_prompt: Optional[str] = None) -> str:
        body = {
            "model": self.model,
            "messages": [],
            "stream": False,
        }
        if system_prompt:
            body["messages"].append({"role": "system", "content": system_prompt})
        body["messages"].append({"role": "user", "content": message})

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/api/chat",
                    json=body,
                    timeout=120.0,
                )
                if response.status_code == 200:
                    return response.json()["message"]["content"]
                else:
                    logger.error(f"Ollama error: {response.text}")
                    return f"Error: {response.status_code}"
        except Exception as e:
            logger.error(f"Ollama exception: {e}")
            return f"Error: {str(e)}\nУбедись что Ollama запущен: ollama serve"


class OpenRouterProvider(AIProvider):
    def __init__(self, api_key: str, model: str = "google/gemini-flash-1.5-8b"):
        self.api_key = api_key or "sk-or-v1-default"
        self.model = model
        self.api_url = "https://openrouter.ai/api/v1/chat/completions"

    async def chat(self, message: str, system_prompt: Optional[str] = None) -> str:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://mloagent.local",
            "X-Title": "MLO Agent",
        }
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": message})

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.api_url,
                    headers=headers,
                    json={
                        "model": self.model,
                        "messages": messages,
                    },
                    timeout=60.0,
                )
                if response.status_code == 200:
                    return response.json()["choices"][0]["message"]["content"]
                else:
                    logger.error(f"OpenRouter error: {response.text}")
                    return f"Error: {response.status_code}"
        except Exception as e:
            logger.error(f"OpenRouter exception: {e}")
            return f"Error: {str(e)}"


def create_provider(provider_type: str, api_key: Optional[str] = None, **kwargs) -> AIProvider:
    if provider_type == "openai":
        return OpenAIProvider(api_key or "", kwargs.get("model", "gpt-4"))
    elif provider_type == "claude":
        return ClaudeProvider(api_key or "", kwargs.get("model", "claude-3-opus-20240229"))
    elif provider_type == "ollama":
        return OllamaProvider(
            model=kwargs.get("model", "llama3"),
            base_url=kwargs.get("base_url", "http://localhost:11434")
        )
    elif provider_type == "openrouter":
        return OpenRouterProvider(
            api_key or "",
            kwargs.get("model", "google/gemini-flash-1.5-8b")
        )
    elif provider_type == "mock":
        return MockAIProvider()
    logger.warning(f"Unknown provider: {provider_type}, using mock")
    return MockAIProvider()